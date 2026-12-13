#!/bin/sh
# SPDX-License-Identifier: GPL-2.0-only
set -eu
src=package/network/config/wifi-scripts/files/usr/share/hostap/common.uc
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT
cat > "$tmp" <<'UC'
'use strict';
let driver = '../../../../bus/pci/drivers/wave600_wifi';
let active = 'Y', reuse = 'wlan0', current = 0, last, busy = false;
let iftypes = { sta: 2, ap: 3 };
let nl80211 = {
 const: { NL80211_CMD_SET_INTERFACE: 1, NL80211_CMD_NEW_INTERFACE: 2 },
 request: function(op, flags, req) {
  last = req;
  if (!busy && req['4addr'] != null)
   current = int(req['4addr']);
 },
 error: function() { return busy ? 'busy' : null; }
};
let rtnl = { request: function() { return true; } };
function readfile(path) { return path == '/sys/module/wave600_wifi/parameters/sta_4addr' ? active + '\n' : '0'; }
function readlink(path) { return driver; }
function basename(path) { return split(path, '/')[-1]; }
function wdev_remove(name) {}
function find_reusable_wdev(idx) { return reuse; }
function netdev_macaddr_set(name, mac) {}
UC
sed -n '/^function wdev_create(/,/^}/p' "$src" >> "$tmp"
cat >> "$tmp" <<'UC'
function configure(mode, enabled) {
 return wdev_create('phy0', 'wlan0', { mode, macaddr:'02:00:00:00:00:01', '4addr':enabled });
}
assert(configure('sta', true) == null && current == 1);
assert(configure('sta', false) == null && current == 0);
assert(last['4addr'] === 0);
busy = true;
assert(configure('sta', false) == 'busy');
busy = false;
configure('ap', false);
assert(last['4addr'] == null);
reuse = null;
configure('sta', false);
assert(last['4addr'] == null);
reuse = 'wlan0';
active = 'N';
configure('sta', false);
assert(last['4addr'] == null);
active = 'Y';
driver = '/drivers/other';
configure('sta', false);
assert(last['4addr'] == null);
print("AX50 reused WDS station test passed\n");
UC
staging_dir/hostpkg/bin/ucode "$tmp"
