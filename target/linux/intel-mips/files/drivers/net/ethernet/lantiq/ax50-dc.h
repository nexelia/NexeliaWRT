/* SPDX-License-Identifier: GPL-2.0-only */
/* AX50 WAV654 DC_MODE_0 on the xRX500 conduit. Adapted from
 * GRX500 grx500-datapath.c and grx500-umt.c, Mateusz's port and Nexelia.
 * This board has two endpoints sharing one hardware ring set.
 */
#include <linux/grx500-dcdp.h>
#include <linux/hrtimer.h>
#include <net/cfg80211.h>

#define DC_CH DMA1TX_EXT_WLAN_PCIE_CLASS7
#define DC_PORT 4
#define DC_QUEUE 36
#define DC_DQM (0x10000 + DC_PORT * 0x1000)
#define DC_RING_LIMIT 2048

static DEFINE_MUTEX(dc_lock);
static struct grx500_dcdp_port dc_ports[2];
static struct xrx500_cbm *dc_priv;
static struct napi_struct __rcu *dc_napi;
static struct hrtimer dc_timer;
static void __iomem *dc_doorbell;
static u32 dc_last;
static atomic64_t dc_tx, dc_rx, dc_drop, dc_notify, dc_irq_count;

static int dc_stats_get(char *buf, const struct kernel_param *kp)
{
	struct xrx500_cbm *priv;
	int n;

	mutex_lock(&dc_lock);
	priv = dc_priv;
	n = scnprintf(buf, PAGE_SIZE,
		      "ep8=%d ep9=%d conduit=%s live=%d tx_queued=%lld rx_delivered=%lld dropped=%lld notified=%lld irq=%lld\n",
		      dc_ports[0].active, dc_ports[1].active,
		      priv ? priv->ndev->name : "-",
		      priv && READ_ONCE(priv->rx.active) && !READ_ONCE(priv->rx.aborted),
		      atomic64_read(&dc_tx), atomic64_read(&dc_rx),
		      atomic64_read(&dc_drop), atomic64_read(&dc_notify),
		      atomic64_read(&dc_irq_count));
	mutex_unlock(&dc_lock);
	return n;
}
static const struct kernel_param_ops dc_stats_ops = { .get = dc_stats_get };
module_param_cb(dc_stats, &dc_stats_ops, NULL, 0444);

/* Preserve the donor's timer-based UMT notification. DQPC counts
 * dequeues, not the current index into the 32-entry DQM window. */
static enum hrtimer_restart dc_tick(struct hrtimer *t)
{
	u32 cnt = cbm_r32(dc_priv->dqm, DC_DQM + 4);
	u32 n = min_t(u32, cnt - dc_last, 32);

	if (n) {
		__raw_writel(n, dc_doorbell);
		wmb();
		dc_last += n;
		atomic64_add(n, &dc_notify);
	}
	hrtimer_forward_now(t, ns_to_ktime(GRX500_DCDP_DEFAULT_UMT_US * NSEC_PER_USEC));
	return HRTIMER_RESTART;
}

/* The HDMA tasklet retains the handler. Keep it in built-in code, never
 * leave a pointer to module text or a released NAPI instance in HDMA. */
static int dc_irq(u32 chan, void *unused, int flags)
{
	struct napi_struct *napi;

	rcu_read_lock();
	napi = rcu_dereference(dc_napi);
	if (napi) {
		ltq_dma_chan_irq_disable(DC_CH);
		atomic64_inc(&dc_irq_count);
		napi_schedule(napi);
	}
	rcu_read_unlock();
	return 0;
}

void grx500_dc_set_napi(struct napi_struct *napi)
{
	rcu_assign_pointer(dc_napi, napi);
	if (!napi) {
		synchronize_rcu();
		ltq_dma_chan_irq_disable(DC_CH);
	} else {
		ltq_dma_chan_irq_enable(DC_CH);
	}
}
EXPORT_SYMBOL_GPL(grx500_dc_set_napi);

void grx500_dc_rearm(void)
{
	rcu_read_lock();
	if (rcu_dereference(dc_napi))
		ltq_dma_chan_irq_enable(DC_CH);
	rcu_read_unlock();
}
EXPORT_SYMBOL_GPL(grx500_dc_rearm);

static void dc_route(struct xrx500_cbm *p, u32 ep, u8 qid)
{
	u32 key;

	/* All class, flow and exception combinations for this EP only. */
	for (key = ep << 4; key < 0x4000; key += 256) {
		int i;

		for (i = 0; i < 16; i += 4)
			cbm_w32(p->qidt, key + i, qid * 0x01010101U);
	}
	wmb();
}

static int dc_start(struct xrx500_cbm *p, struct grx500_dcdp_port *port,
		    u32 dst, u32 entries)
{
	static const struct xrx500_cbm_egress wlan = {
		.dp_port = 8, .deq_port = DC_PORT, .tmu_qid = DC_QUEUE,
	};
	struct grx500_dcdp_ring *rx = &port->rx_out;
	u32 size, i, ctrl;
	int ret;

	ret = ltq_request_dma(DC_CH, "ax50-wave600");
	if (ret)
		return ret;
	ret = ltq_dma_chan_reset(DC_CH);
	if (ret)
		goto release;
	rx->entries = min_t(u32, entries, DC_RING_LIMIT);
	rx->entry_size = GRX500_DCDP_RING_DESC_SIZE;
	size = rx->entries * rx->entry_size;
	rx->virt = dma_alloc_coherent(p->dev, size, &rx->dma, GFP_KERNEL);
	if (!rx->virt) {
		ret = -ENOMEM;
		goto release;
	}
	rx->phys = rx->dma;
	memset(rx->virt, 0, size);
	dma_wmb();
	ret = ltq_dma_chan_desc_cfg(DC_CH, rx->dma, rx->entries);
	if (ret)
		goto free_ring;
	ret = ltq_dma_chan_pseudo_irq_handler_callback_cfg(DC_CH, dc_irq, NULL);
	if (ret)
		goto free_ring;
	dc_doorbell = ioremap(dst, sizeof(u32));
	if (!dc_doorbell) {
		ret = -ENOMEM;
		goto free_ring;
	}
	ret = xrx500_cbm_tmu_egress_path(p, &wlan);
	if (ret)
		goto unmap;
	ret = ltq_dma_chan_open(DC_CH);
	if (ret)
		goto unmap;

	port->dma_ctrl_id = DMA1TX;
	port->dma_cid = 7;
	port->dma_ch = DC_CH;
	port->dma_ch_open = true;
	port->tmu_port = DC_PORT;
	port->tmu_queue = DC_QUEUE;
	port->tx_in.phys = p->dc_dqm_pa + DC_DQM + 0x100;
	port->tx_in.virt = (void __force *)(p->dqm + DC_DQM + 0x100);
	port->tx_in.entries = 32;
	port->tx_in.entry_size = 16;
	port->tx_out.phys = p->dc_dqm_pa + DC_DQM + 0x80;
	port->tx_out.virt = (void __force *)(p->dqm + DC_DQM + 0x80);
	port->tx_out.entries = 32;
	port->tx_out.entry_size = 4;
	ctrl = cbm_r32(p->cbm, CBM_CTRL);
	cbm_w32(p->cbm, CBM_CTRL, (ctrl & ~GENMASK(23, 20)) | (8U << 20));
	cbm_w32(p->dqm, DC_DQM, 0);
	wmb();
	cbm_w32(p->dqm, DC_DQM + 0x30, 31);
	cbm_w32(p->dqm, DC_DQM + 0x38, 0);
	cbm_w32(p->dqm, DC_DQM + 4, 0);
	cbm_w32(p->dqm, DC_DQM + 0x34, 0);
	for (i = 0; i < 32 * 16; i += 4)
		cbm_w32(p->dqm, DC_DQM + 0x100 + i, 0);
	wmb();
	cbm_w32(p->dqm, DC_DQM, 0x107 | (DC_PORT << 16));
	wmb();
	dc_priv = p;
	dc_last = cbm_r32(p->dqm, DC_DQM + 4);
	hrtimer_setup(&dc_timer, dc_tick, CLOCK_MONOTONIC, HRTIMER_MODE_REL);
	hrtimer_start(&dc_timer, ns_to_ktime(GRX500_DCDP_DEFAULT_UMT_US * NSEC_PER_USEC),
		      HRTIMER_MODE_REL);
	return 0;
unmap:
	iounmap(dc_doorbell);
free_ring:
	ltq_dma_chan_desc_free(DC_CH);
	dma_free_coherent(p->dev, size, rx->virt, rx->dma);
release:
	ltq_free_dma(DC_CH);
	return ret;
}

int grx500_dcdp_register_radio(u32 ep, struct net_device *dev, u32 dst,
			       u32 entries, struct grx500_dcdp_port **out)
{
	struct grx500_dcdp_port *port;
	struct xrx500_cbm *p;
	int ret = -EPROBE_DEFER;

	if (!dst || !entries || !out || (ep != 8 && ep != 9) || !own_rx)
		return -EINVAL;
	guard(mutex)(&xrx500_cbm_lock);
	guard(mutex)(&dc_lock);
	port = &dc_ports[ep - 8];
	if (port->active)
		return -EBUSY;
	if (ep == 8) {
		list_for_each_entry(p, &xrx500_cbm_conduits, node) {
			if (_DMA_CONTROLLER(p->rx_chan) != DMA1RX)
				continue;
			ret = dc_start(p, port, dst, entries);
			break;
		}
		if (ret)
			return ret;
	} else {
		if (!dc_ports[0].active)
			return -ENODEV;
		port->shared_res = true;
		port->dma_ch = DC_CH;
		port->dma_cid = 7;
		port->dma_ctrl_id = DMA1TX;
		port->tmu_port = DC_PORT;
		port->tmu_queue = DC_QUEUE;
		port->rx_out = dc_ports[0].rx_out;
		port->tx_in = dc_ports[0].tx_in;
		port->tx_out = dc_ports[0].tx_out;
	}
	port->ep_id = ep;
	dc_route(dc_priv, ep, DC_QUEUE);
	WRITE_ONCE(port->active, true);
	*out = port;
	dev_info(dc_priv->dev, "AX50 DC_MODE_0 ep=%u DMA1TX:7 DQM4 Q36 via %s\n",
		 ep, dc_priv->ndev->name);
	return 0;
}
EXPORT_SYMBOL_GPL(grx500_dcdp_register_radio);

void grx500_dcdp_unregister_radio(struct grx500_dcdp_port *port)
{
	struct grx500_dcdp_ring *rx;
	struct xrx500_cbm *p;

	guard(mutex)(&dc_lock);
	if (!port || !port->active)
		return;
	p = dc_priv;
	WRITE_ONCE(port->active, false);
	dc_route(p, port->ep_id, 255);
	synchronize_net();
	if (port->shared_res) {
		memset(port, 0, sizeof(*port));
		return;
	}
	grx500_dc_set_napi(NULL);
	hrtimer_cancel(&dc_timer);
	ltq_dma_chan_close(DC_CH);
	cbm_w32(p->dqm, DC_DQM, 0);
	cbm_w32(p->cbm, CBM_CTRL, cbm_r32(p->cbm, CBM_CTRL) & ~GENMASK(23, 20));
	wmb();
	ltq_dma_chan_reset(DC_CH);
	ltq_dma_chan_desc_free(DC_CH);
	ltq_free_dma(DC_CH);
	rx = &port->rx_out;
	dma_free_coherent(p->dev, rx->entries * rx->entry_size, rx->virt, rx->dma);
	iounmap(dc_doorbell);
	dc_priv = NULL;
	memset(port, 0, sizeof(*port));
}
EXPORT_SYMBOL_GPL(grx500_dcdp_unregister_radio);

int grx500_dcdp_xmit(struct grx500_dcdp_port *port, u16 subif, struct sk_buff *skb)
{
	struct xrx500_cbm *p = READ_ONCE(dc_priv);
	u32 pa = 0, addr, off, len, dw3;
	unsigned long flags;
	u8 *buf;

	if (unlikely(!p || !READ_ONCE(port->active) || skb->len > 1536))
		goto drop;
	len = max_t(u32, skb->len, ETH_ZLEN);
	BUILD_BUG_ON(XRX500_CBM_TX_OFFSET + 1536 > XRX500_CBM_STD_SEG_SIZE);
	spin_lock_irqsave(&xrx500_cbm_tx_lock, flags);
	buf = xrx500_cbm_seg_get(p, 0, &pa);
	if (!buf)
		goto unlock;
	buf += XRX500_CBM_TX_OFFSET;
	if (skb_copy_bits(skb, 0, buf, skb->len)) {
		xrx500_cbm_seg_put(p, 0, pa);
		goto unlock;
	}
	memset(buf + skb->len, 0, len - skb->len);
	dma_cache_wback((unsigned long)buf, len);
	addr = pa + XRX500_CBM_TX_OFFSET;
	off = eqm_cpu_off(0, CBM_EQM_IGP_DESC0);
	dw3 = CBM_TXD_DW3_SOP | CBM_TXD_DW3_EOP |
	      ((addr & 7) << CBM_TXD_DW3_BYTE_OFF_SHIFT) | len;
	cbm_w32(p->eqm, off, subif);
	cbm_w32(p->eqm, off + 4, port->ep_id << CBM_TXD_DW1_EP_SHIFT);
	cbm_w32(p->eqm, off + 8, addr & ~7U);
	wmb();
	cbm_w32(p->eqm, off + 12, dw3);
	wmb();
	spin_unlock_irqrestore(&xrx500_cbm_tx_lock, flags);
	atomic64_inc(&dc_tx);
	dev_consume_skb_any(skb);
	return 0;
unlock:
	spin_unlock_irqrestore(&xrx500_cbm_tx_lock, flags);
drop:
	atomic64_inc(&dc_drop);
	dev_kfree_skb_any(skb);
	return -EIO;
}
EXPORT_SYMBOL_GPL(grx500_dcdp_xmit);

static struct net_device *dc_target(const struct ethhdr *eh, u32 len)
{
	struct net_device *sta = NULL;
	bool ambiguous = false;
	int i, j;

	for (i = 0; i < ARRAY_SIZE(dc_ports); i++) {
		struct grx500_dcdp_port *port = &dc_ports[i];

		if (!READ_ONCE(port->active))
			continue;
		for (j = 0; j < ARRAY_SIZE(port->netdevs); j++) {
			struct grx500_dcdp_netdev *e = &port->netdevs[j];
			struct net_device *nd = smp_load_acquire(&e->ndev);
			grx500_dcdp_rx_peer_fn peer;

			if (!nd || !netif_running(nd) || !netif_carrier_ok(nd))
				continue;
			peer = READ_ONCE(e->rx_peer);
			if ((peer && peer(nd, eh->h_source, len)) ||
			    ether_addr_equal(eh->h_dest, nd->dev_addr))
				return nd;
			if (nd->ieee80211_ptr &&
			    nd->ieee80211_ptr->iftype == NL80211_IFTYPE_STATION) {
				if (sta && sta != nd)
					ambiguous = true;
				sta = nd;
			}
		}
	}
	return ambiguous ? NULL : sta;
}

static void dc_receive(struct napi_struct *napi, const u8 *frame, u32 len)
{
	struct net_device *nd;
	struct sk_buff *skb;

	rcu_read_lock();
	nd = dc_target((const struct ethhdr *)frame, len);
	if (!nd)
		goto drop;
	skb = napi_alloc_skb(napi, len);
	if (!skb)
		goto drop;
	skb_put_data(skb, frame, len);
	skb->protocol = eth_type_trans(skb, nd);
	if (nd->pcpu_stat_type == NETDEV_PCPU_STAT_TSTATS)
		dev_sw_netstats_rx_add(nd, len);
	atomic64_inc(&dc_rx);
	napi_gro_receive(napi, skb);
	rcu_read_unlock();
	return;
drop:
	rcu_read_unlock();
	atomic64_inc(&dc_drop);
}
int grx500_dcdp_bind_peer_ops(struct grx500_dcdp_port *port,
			    struct net_device *ndev,
			    grx500_dcdp_get_subif_fn get_subif,
			    grx500_dcdp_rx_peer_fn rx_peer)
{
	int i, free_slot = -1;

	if (!port || !port->active || !ndev)
		return -EINVAL;

	mutex_lock(&dc_lock);
	for (i = 0; i < GRX500_DCDP_MAX_NETDEVS; i++) {
		if (port->netdevs[i].ndev == ndev) {
			port->netdevs[i].get_subif = get_subif;
			WRITE_ONCE(port->netdevs[i].rx_peer, rx_peer);
			mutex_unlock(&dc_lock);
			return 0;
		}
		if (free_slot < 0 && !port->netdevs[i].ndev)
			free_slot = i;
	}
	if (free_slot < 0) {
		mutex_unlock(&dc_lock);
		return -ENOSPC;
	}
	port->netdevs[free_slot].get_subif = get_subif;
	port->netdevs[free_slot].rx_peer = rx_peer;
	/* Publish both callbacks before NAPI can observe the device. */
	smp_store_release(&port->netdevs[free_slot].ndev, ndev);
	if (!port->dev)
		port->dev = ndev;
	mutex_unlock(&dc_lock);
	return 0;
}
EXPORT_SYMBOL_GPL(grx500_dcdp_bind_peer_ops);

void grx500_dcdp_unbind_netdev(struct net_device *ndev)
{
	int i, j;

	if (!ndev)
		return;

	mutex_lock(&dc_lock);
	for (i = 0; i < GRX500_DCDP_MAX_RADIOS; i++) {
		struct grx500_dcdp_port *p = &dc_ports[i];

		for (j = 0; j < GRX500_DCDP_MAX_NETDEVS; j++) {
			if (p->netdevs[j].ndev == ndev) {
				WRITE_ONCE(p->netdevs[j].ndev, NULL);
				WRITE_ONCE(p->netdevs[j].rx_peer, NULL);
				p->netdevs[j].get_subif = NULL;
			}
		}
		if (p->dev == ndev)
			p->dev = NULL;
	}
	mutex_unlock(&dc_lock);
	synchronize_net();
}
EXPORT_SYMBOL_GPL(grx500_dcdp_unbind_netdev);

