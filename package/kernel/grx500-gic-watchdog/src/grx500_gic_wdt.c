// SPDX-License-Identifier: GPL-2.0-only
/* GRX500 CPU0 GIC watchdog adaptation, Nexelia, 2026-12-09.
 * Register protocol: Lantiq 2012/2014/2015 grx500_wdt.c, distributed in
 * paldier/K3C ugw/target/linux/lantiq/patches-3.10/8019-GRX500-lantiq-wdt.patch.
 * Offset definitions: Linux v3.10 arch/mips/include/asm/gic.h.
 * CPU0-only ownership avoids modifying firmware-owned VPE watchdogs.
 */
#include <linux/module.h>
#include <linux/watchdog.h>
#include <linux/of_address.h>
#include <linux/clk.h>
#include <linux/io.h>
#include <linux/smp.h>
#include <linux/mutex.h>
#include <lantiq_soc.h>

#define WD_CONFIG 0x8090
#define WD_COUNT 0x8094
#define WD_INITIAL 0x8098
#define WD_START BIT(0)
#define WD_SCD BIT(1)
#define WD_NWAIT BIT(5)
#define RCU_WDT_EN 0x50

static void __iomem *gic;
static unsigned long rate;
static bool takeover;
module_param(takeover, bool, 0400);
MODULE_PARM_DESC(takeover, "Explicitly adopt CPU0 watchdog armed by the RAM boot guard");
static u32 initial_config, initial_reload;
static DEFINE_MUTEX(op_lock);
static struct watchdog_device wdt;
struct operation { unsigned int op; u32 value; };

static void cpu0_op(void *arg)
{
 struct operation *o = arg;
 switch (o->op) {
 case 0: /* start/reload, as in the vendor driver */
  __raw_writel(WD_SCD | WD_NWAIT, gic + WD_CONFIG);
  __raw_writel(o->value, gic + WD_INITIAL);
  wmb();
  __raw_writel(WD_SCD | WD_NWAIT | WD_START, gic + WD_CONFIG);
  break;
 case 1:
  __raw_writel(__raw_readl(gic + WD_CONFIG) & ~WD_START, gic + WD_CONFIG);
  break;
 case 2:
  o->value = __raw_readl(gic + WD_COUNT);
  break;
 case 3:
  initial_config = __raw_readl(gic + WD_CONFIG);
  initial_reload = __raw_readl(gic + WD_INITIAL);
  break;
 }
 wmb();
}

static int perform(unsigned int op, u32 *value)
{
 struct operation o = { op, *value };
 int ret;
 mutex_lock(&op_lock);
 ret = smp_call_function_single(0, cpu0_op, &o, 1);
 mutex_unlock(&op_lock);
 *value = o.value;
 return ret;
}
static int start(struct watchdog_device *w)
{
 /* The watchdog core maintains the short hardware countdown while the
  * userspace deadline remains compatible with procd (30s / 5s pings).
  * A CPU0 hard lock still stops those hardware keepalives.
  */
 u32 ticks = rate * min(w->timeout, w->max_hw_heartbeat_ms / 1000);
 /* Preserve reset enables belonging to other VPEs/firmware. */
 ltq_rcu_w32_mask(0, BIT(0), RCU_WDT_EN);
 return perform(0, &ticks);
}
static int stop(struct watchdog_device *w)
{
 u32 v = 0;
 return perform(1, &v);
}
static int set_timeout(struct watchdog_device *w, unsigned int t)
{
 w->timeout = t;
 return watchdog_active(w) ? start(w) : 0;
}
static unsigned int get_timeleft(struct watchdog_device *w)
{
 u32 v = 0;
 return perform(2, &v) ? 0 : v / rate;
}
static const struct watchdog_info info = {
 .identity = "GRX500 CPU0 GIC watchdog",
 .options = WDIOF_SETTIMEOUT | WDIOF_KEEPALIVEPING | WDIOF_MAGICCLOSE,
};
static const struct watchdog_ops ops = {
 .owner = THIS_MODULE, .start = start, .stop = stop, .ping = start,
 .set_timeout = set_timeout, .get_timeleft = get_timeleft,
};
static int __init init(void)
{
 struct device_node *np;
 struct resource res;
 struct clk *clk;
 u32 dummy = 0;
 int ret;
 if (!of_machine_is_compatible("lantiq,grx500") &&
     !of_machine_is_compatible("tplink,archer-ax50-v1"))
  return -ENODEV;
 np = of_find_compatible_node(NULL, NULL, "lantiq,gic-grx500");
 if (!np) return -ENODEV;
 ret = of_address_to_resource(np, 0, &res);
 of_node_put(np);
 if (ret) return ret;
 gic = ioremap(res.start, resource_size(&res));
 if (!gic) return -ENOMEM;
 clk = clk_get_sys("cpu", "cpu");
 if (IS_ERR(clk)) { ret = PTR_ERR(clk); goto unmap; }
 rate = clk_get_rate(clk);
 clk_put(clk);
 if (!rate || rate > U32_MAX) { ret = -EINVAL; goto unmap; }
 ret = perform(3, &dummy);
 if (ret) goto unmap;
 /* Never take over an already running watchdog silently. */
 if (initial_config & WD_START) {
  if (!takeover || initial_config != (WD_SCD | WD_NWAIT | WD_START) ||
      initial_reload != U32_MAX) {
   ret = -EBUSY;
   goto unmap;
  }
  /* Tell the watchdog core to maintain the boot countdown until procd opens it. */
  set_bit(WDOG_HW_RUNNING, &wdt.status);
 }
 wdt.info = &info; wdt.ops = &ops;
 wdt.min_timeout = 1; wdt.max_timeout = 3600;
 wdt.max_hw_heartbeat_ms = (U32_MAX / rate) * 1000;
 wdt.timeout = 30;
 ret = watchdog_register_device(&wdt);
 if (ret) goto unmap;
 pr_info("GRX500 GIC WDT registered, clock=%lu, hw_max_ms=%u, timeout=%u, config=%08x reload=%08x; explicit takeover=%d\n",
         rate, wdt.max_hw_heartbeat_ms, wdt.timeout, initial_config, initial_reload, takeover);
 return 0;
unmap:
 iounmap(gic);
 return ret;
}
static void __exit exit_driver(void)
{
 watchdog_unregister_device(&wdt);
 stop(&wdt);
 iounmap(gic);
}
module_init(init);
module_exit(exit_driver);
MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("GRX500 CPU0 GIC hardware watchdog RAM test driver");
