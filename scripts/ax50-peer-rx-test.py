#!/usr/bin/env python3
"""Exercise the actual GRX500 and Wave600 RX lookup functions with host stubs."""
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1] / "target/linux/lantiq/files/drivers/net"
wave = root / "wireless/intel/wave600"


def function(path, signature):
    source = path.read_text()
    start = source.index(signature)
    return source[start:source.index("\n}", start) + 2] + "\n"


source = r"""
#include <assert.h>
#include <stdint.h>
#include <stdbool.h>
#include <string.h>
typedef unsigned char u8;
typedef uint16_t u16;
#define GRX500_DCDP_MAX_RADIOS 2
#define GRX500_DCDP_MAX_NETDEVS 4
#define WAVE600_MAX_STATIONS 4
#define NL80211_IFTYPE_AP 3
#define READ_ONCE(x) (x)
#define WRITE_ONCE(x,y) ((x)=(y))
#define smp_load_acquire(x) (*(x))
#define spin_lock_bh(x) assert(++*(x)==1)
#define spin_unlock_bh(x) assert(--*(x)==0)
#define jiffies 1234
#define ether_addr_copy(d,s) memcpy(d,s,6)
#define ether_addr_equal(x,y) (!memcmp(x,y,6))
#define ktime_get_seconds() 10
#define dev_get_stats(n,s) ((void)(n))
struct wave600_station {
    bool valid, is_authorized;
    u8 mac[6];
    int sid, last_rx, connect_time, last_fw_tsf, last_fw_rx_time, signal, signal_avg;
    uint64_t dc_rx_bytes;
    unsigned int dc_rx_packets;
};
struct wireless_dev { int iftype; };
struct wave600_radio {
    struct wireless_dev *wdev_net;
    int peer_rx_lock, num_stations, sta_signal;
    struct wave600_station stations[4];
    void *ndev;
};
struct net_device { struct wave600_radio *radio; };
#define wave600_ndev_to_radio(dev) ((dev)->radio)
typedef bool (*grx500_dcdp_rx_peer_fn)(struct net_device *, const u8 *, unsigned int);
struct grx500_dcdp_netdev { struct net_device *ndev; grx500_dcdp_rx_peer_fn rx_peer; };
struct grx500_dcdp_port { bool active; struct grx500_dcdp_netdev netdevs[4]; };
struct grx500_datapath { struct grx500_dcdp_port dcdp_ports[2]; };
"""
for sig in ("struct wave600_station *wave600_find_sta(",
            "static struct wave600_station *wave600_add_sta_entry(",
            "static void wave600_del_sta_entry("):
    source += function(wave / "wave600_sta.c", sig)
source += function(wave / "wave600_dma.c", "static bool wave600_dcdp_rx_peer(")
source += function(root / "ethernet/grx500-datapath.c",
                   "static struct net_device *grx500_dcdp_rx_peer(")
source += r"""
int main(void)
{
    struct wireless_dev uplink = {2}, ap = {3};
    struct wave600_radio r0 = {.wdev_net=&uplink}, r1 = {.wdev_net=&ap};
    struct net_device sta = {&r0}, down = {&r1};
    struct grx500_datapath dp = {0};
    struct grx500_dcdp_port *ports = dp.dcdp_ports;
    ports[0].active = ports[1].active = true;
    ports[0].netdevs[0] = (struct grx500_dcdp_netdev){&sta, wave600_dcdp_rx_peer};
    ports[1].netdevs[1] = (struct grx500_dcdp_netdev){&down, wave600_dcdp_rx_peer};
    const u8 a[6]={2,1}, b[6]={2,2}, c[6]={2,3};
    struct wave600_station *u = wave600_add_sta_entry(&r0, a, 0);
    struct wave600_station *x = wave600_add_sta_entry(&r1, a, 1);
    struct wave600_station *y = wave600_add_sta_entry(&r1, b, 2);
    assert(!grx500_dcdp_rx_peer(&dp,c,152));
    assert(grx500_dcdp_rx_peer(&dp,a,1500)==&down);
    assert(grx500_dcdp_rx_peer(&dp,b,64)==&down);
    assert(!u->dc_rx_bytes && x->dc_rx_bytes==1500 && y->dc_rx_bytes==64);
    assert(x->dc_rx_packets==1 && x->last_rx==1234);
    x->dc_rx_bytes = UINT32_MAX;
    assert(grx500_dcdp_rx_peer(&dp,a,80)==&down);
    assert(x->dc_rx_bytes==UINT64_C(4294967375) && x->dc_rx_packets==2);
    wave600_del_sta_entry(&r1,a);
    assert(!grx500_dcdp_rx_peer(&dp,a,1500));
    assert(wave600_add_sta_entry(&r1,c,1)==x);
    assert(!x->dc_rx_bytes && !x->dc_rx_packets);
    ports[1].active=false;
    assert(!grx500_dcdp_rx_peer(&dp,c,512));
    ports[1].active=true;
    ports[1].netdevs[1].rx_peer=NULL;
    assert(!grx500_dcdp_rx_peer(&dp,c,512));
    assert(!x->dc_rx_bytes && !r0.peer_rx_lock && !r1.peer_rx_lock);
    return 0;
}
"""
with tempfile.TemporaryDirectory() as tmp:
    exe = Path(tmp) / "rx-test"
    subprocess.run(["cc", "-Wall", "-Wextra", "-Werror", "-std=c11",
                    "-fsanitize=undefined", "-fno-sanitize-recover=all",
                    "-x", "c", "-", "-o", str(exe)], input=source, text=True, check=True)
    subprocess.run([exe], check=True)
print("PASS: AP peer isolation, STA exclusion, 64-bit RX, slot reuse, inactive and unbound ports")
