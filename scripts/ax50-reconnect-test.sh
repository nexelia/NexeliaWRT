#!/bin/sh
# SPDX-License-Identifier: GPL-2.0-only
set -eu
dir=$(mktemp -d)
trap 'rm -rf "$dir"' EXIT
p=target/linux/intel-mips/xrx500/base-files/usr/libexec/ax50-reconnect
sh -n "$p"
sed -n '/^supplicant_control()/,/^check_all()/p' "$p" | sed -e '$d' \
 -e "s|/sys/class/net|$dir/net|g;s|/proc/uptime|$dir/uptime|g;s|/var/run|$dir|g" > "$dir/functions"
. "$dir/functions"
mkdir -p "$dir/net/wlan1/device"
ln -s /drivers/wave600_wifi "$dir/net/wlan1/device/driver"
statefile=$dir/ax50-reconnect.wlan1
actions=$dir/actions
dropsfile=$dir/net/wlan1/carrier_down_count
config_get() {
	case "$3" in
	mode) mode=sta ;;
	device) radio=radio1 ;;
	ifname) ifname=$configured ;;
	network) networks=wwan ;;
	esac
}
config_get_bool() { disabled=0; }
network_get_device() { dev=wlan1; }
network_get_gateway() { gateway=192.168.50.1; [ "$lease" = yes ]; }
logger() { :; }
ping() { [ "$reachable" = yes ]; }
ip() { echo '192.168.50.10 lladdr 00:11:22:33:44:55 REACHABLE'; }
wifi() { echo "wifi $*" >> "$actions"; }
ifup() { echo "ifup $*" >> "$actions"; }
ubus() {
	case "$*" in
	*STATUS*) [ "$link" != empty ] || return 1; echo "wpa_state=$link" ;;
	*REASSOCIATE*) echo "reassociate" >> "$actions"; echo "$reassoc" ;;
	*network.wireless*) echo runtime ;;
	*) return 1 ;;
	esac
}
jsonfilter() {
	read -r reply || { echo bad-input >> "$actions";return 1; }
	case "$2" in
	*.result) echo "$reply" ;;
	*.ifname) echo wlan1; if [ "$shared" = yes ]; then echo phy1-ap0;fi ;;
	*.config.mode) echo sta ;;
	*.section) echo test_sta ;;
	esac
}
reset_case() {
	link=SCANNING;lease=no;reachable=no;shared=no;configured=wlan1;reassoc=OK
	rm -f "$statefile"
	: > "$actions"
}
tick() {
	echo "$1.00 0.00" > "$dir/uptime"
	echo "$2" > "$dropsfile"
	check_station test_sta
}
expect() {
	if [ "$(cat "$actions")" != "$1" ];then
		echo "Expected [$1], got [$(cat "$actions")]" >&2;exit 1
	fi
}
reset_case
for t in 60 90 140 180 250 340 430 520;do tick "$t" 0;done
expect ''
reset_case
for t in 60 80 100 120 140;do tick "$t" "$((t / 10))";done
expect ''
tick 150 15
expect 'wifi up radio1'
tick 160 16
for t in 180 200 220 240 260;do tick "$t" "$((t / 10))";done
expect 'wifi up radio1'
for t in 380 400 420 440 460 480;do tick "$t" "$((t / 10))";done
expect 'wifi up radio1
wifi up radio1'
reset_case
shared=yes
for t in 60 80 100 120 140 160;do tick "$t" "$((t / 10))";done
expect ''
reset_case
configured=''
link=COMPLETED; lease=yes;reachable=yes
echo '5 0 failed' > "$statefile"
tick 160 10
grep -q ' healthy ' "$statefile"
expect ''
reset_case
link=empty
for t in 60 70 80 90 100;do tick "$t" 0;done
expect ''
tick 110 0
expect 'wifi up radio1'
reset_case
link=COMPLETED
for t in 60 70 80 90 100 110;do tick "$t" 0;done
expect 'ifup wwan'
reset_case
link=COMPLETED;lease=yes
for t in 100 110 120;do tick "$t" 0;done
expect 'reassociate'
reset_case
link=COMPLETED;lease=yes;reassoc=FAIL;shared=yes
for t in 100 110 120;do tick "$t" 0;done
expect 'reassociate'
reset_case
tick 60 12
tick 150 1
tick 160 2
expect ''
reset_case
link=COMPLETED;lease=yes;reassoc=FAIL
for t in 100 110 120;do tick "$t" 0;done
expect 'reassociate
wifi up radio1'
reset_case
tick 60 0
tick 120 6
tick 160 6
expect ''
reset_case
tick 60 0
link=COMPLETED;lease=yes;reachable=yes
tick 130 7
link=SCANNING;tick 160 10
expect ''
# Intentional role changes cause missed polls and large carrier jumps.
reset_case
tick 60 1
tick 115 5
tick 165 9
expect ''
reset_case
link=empty
for t in 60 70 80 90 100 150;do tick "$t" 0;done
expect ''
for t in 160 170 180 190 200;do tick "$t" 0;done
expect 'wifi up radio1'
# A sampling gap must not defeat the 300-second radio restart cooldown.
for t in 300 310 320 330 340 350;do tick "$t" 0;done
expect 'wifi up radio1'
echo 'AX50 reconnect scenarios passed'
