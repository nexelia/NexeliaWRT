#!/bin/sh
# SPDX-License-Identifier: GPL-2.0-only
set -eu
src=package/network/config/wifi-scripts/files-ucode/lib/netifd/wireless/mac80211.sh
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT
cat > "$tmp" <<'UC'
'use strict';
let driver = '../../../../bus/pci/drivers/wave600_wifi';
let active = 'Y', writes = 0, failures = 0;
const fs = {
	readlink: function(p) { return driver; },
	readfile: function(p) { return active + '\n'; },
	writefile: function(p, value) {
		assert(p == '/sys/module/wave600_wifi/parameters/sta_he160');
		writes++;
		active = value;
		return 1;
	}
};
function log(message) { failures++; }
UC
sed -n '/^function wave600_sta_width(/,/^}/p' "$src" >> "$tmp"
cat >> "$tmp" <<'UC'
wave600_sta_width('phy0', {band:'2g',htmode:'HE20'});
wave600_sta_width('phy1', {band:'5g'});
wave600_sta_width('phy1', {band:'5g',htmode:'HE160'});
assert(writes == 0);
wave600_sta_width('phy1', {band:'5g',htmode:'HE80'});
assert(active == 'N' && writes == 1);
wave600_sta_width('phy1', {band:'5g',htmode:'VHT80'});
assert(writes == 1);
wave600_sta_width('phy1', {band:'5g',htmode:'HE160'});
assert(active == 'Y' && writes == 2);
driver = '/drivers/other';
wave600_sta_width('phy1', {band:'5g',htmode:'HE80'});
assert(writes == 2 && failures == 0);
print("AX50 width test passed\n");
UC
staging_dir/hostpkg/bin/ucode "$tmp"
