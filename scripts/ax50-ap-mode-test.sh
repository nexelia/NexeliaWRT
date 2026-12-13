#!/bin/sh
# SPDX-License-Identifier: GPL-2.0-only
set -eu
src=package/network/config/wifi-scripts/files-ucode/lib/netifd/wireless/mac80211.sh
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT
grep -Fq 'wave600_ap_mode(data.phy, config, data.interfaces);' "$src"
cat > "$tmp" <<'UC'
'use strict';
let driver = '/drivers/wave600_wifi', logged = 0;
const fs = { readlink: function(p) { return driver; } };
function log(message) { logged++; }
UC
sed -n '/^function wave600_ap_mode(/,/^}/p' "$src" >> "$tmp"
cat >> "$tmp" <<'UC'
function check(band, mode, expected, ifaces) {
	let cfg = {band, htmode: mode};
	let before = sprintf('%J', ifaces);
	logged = 0;
	wave600_ap_mode('phy1', cfg, ifaces);
	assert(cfg.htmode == expected);
	assert(logged == (mode == expected ? 0 : 1));
	assert(sprintf('%J', ifaces) == before);
}
let sta = {config: {mode:'sta', encryption:'sae', ieee80211w:2}};
let psk = {config: {mode:'ap', encryption:'psk2+ccmp'}};
for (let auth in ['sae','sae-mixed','sae+ccmp','sae-compat','psk3-mixed']) {
	let ap = {config: {mode:'ap', encryption:auth, ieee80211w:2}};
	for (let mode, expected in {HE20:'HT20', HE40:'VHT40', HE80:'VHT80', HE160:'VHT80'})
		check('5g', mode, expected, {first:psk, second:ap});
	check('2g', 'HE20', 'HE20', {ap});
	check('5g', 'VHT80', 'VHT80', {ap});
	check('5g', 'HE80', 'VHT80', {sta,ap});
	ap.config.disabled = '1';
	check('5g', 'HE80', 'HE80', {ap,sta});
}
check('5g', 'HE160', 'HE160', {sta});
check('5g', 'HE80', 'HE80', {sta,psk});
driver = '/drivers/other';
check('5g', 'HE80', 'HE80', {ap:{config:{mode:'ap',encryption:'sae'}}});
print("Wave600 SAE AP fallback tests passed\n");
UC
staging_dir/hostpkg/bin/ucode "$tmp"
