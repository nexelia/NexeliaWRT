#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-only
# Repackage signed RTM.07 with localized AX50 pages, device names and feed fixes.
# Does not flash the router; signing material stays outside the source tree.
set -euo pipefail
umask 022
ow=$(realpath "${1:?OpenWrt host tools tree}")
base=$(realpath "${2:?RTM.07 sysupgrade}")
dest=$(realpath -m "${3:?new output directory}")
keys=$(realpath "${4:?private signing directory}")
mkdir -m 700 "$dest"
work=$(mktemp -d "$dest/.work.XXXXXXXX")
trap 'rm -rf "$work"' EXIT
cd "$(dirname "$0")/.."
tools=$ow/staging_dir/host/bin
export PATH="/usr/bin:/bin:$PATH:$tools"
export SOURCE_DATE_EPOCH=1798105200
name=luci-app-ax50-home
pkg=$dest/$name-1.0.0-r2.apk
img=$dest/nexeliawrt-2026.12.24-rtm.08-intel-mips-xrx500-tplink_archer-ax50-v1-squashfs-sysupgrade.bin
verify() {
    "$tools/fwtool" -s "$work/cert" "$1"
    "$tools/fwtool" -s /dev/null -T "$1" > "$work/unsigned"
    "$tools/ucert" -V -m "$work/unsigned" -c "$work/cert" -p "$keys/key-build.pub"
}
verify "$base"
"$tools/fwtool" -i "$work/meta" "$base"
grep -q '2026.12.24-RTM.07' "$work/meta"
grep -q 'tplink,archer-ax50-v1' "$work/meta"
prefix=sysupgrade-tplink_archer-ax50-v1
tar -xOf "$base" "$prefix/kernel" > "$work/kernel"
tar -xOf "$base" "$prefix/root" > "$work/original"
root=$work/root
"$tools/unsquashfs4" -no-progress -no-xattrs -processors 4 -d "$root" -exclude-list dev/console ';' "$work/original"
test "$(cat "$root/etc/ax50-release")" = 2026.12.24-RTM.07
dir=$work/package
mkdir "$dir"
cp -R "package/nexelia/$name/files/." "$dir/"
find "$dir" -type d -exec chmod 755 {} +
find "$dir" -type f -exec chmod 644 {} +
chmod 755 "$dir/www/cgi-bin/nexelia-ax50"
chmod 600 "$dir/etc/config/ax50_home"
(
    cd "$dir"
    find . -type f -printf '/%P\n' | LC_ALL=C sort > "$work/list"
    mkdir -p lib/apk/packages
    mv "$work/list" "lib/apk/packages/$name.list"
    echo /etc/config/ax50_home > "lib/apk/packages/$name.conffiles"
    echo "/etc/config/ax50_home $(sha256sum etc/config/ax50_home | cut -d' ' -f1)" > "lib/apk/packages/$name.conffiles_static"
)
"$tools/fakeroot" -- sh -ec '
    chown -R 0:0 "$1"
    "$2/apk" mkpkg --info name:luci-app-ax50-home --info version:1.0.0-r2 --info arch:noarch \
        --info license:GPL-2.0-only --info "description:Home Assistant telemetry for Archer AX50" \
        --info "depends:luci-base uhttpd uci iw" --files "$1" --sign "$3/apk/private-key.pem" --output "$4"
    "$2/apk" --keys-dir "$5/etc/apk/keys" verify "$4"
    "$2/apk" --root "$5" --arch mips_24kc --no-network --no-scripts --no-logfile \
        --repositories-file /dev/null --keys-dir "$5/etc/apk/keys" add "$4"
' sh "$dir" "$tools" "$keys" "$pkg" "$root"
cp -R package/nexelia/luci-app-nexelia-update/files/. "$root/"
cp -R package/nexelia/luci-app-ax50-panel/files/. "$root/"
chmod 755 "$root/etc/uci-defaults/91-nexelia-package-feeds"
theme=$work/theme
mkdir "$theme"
cp -a package/nexelia/luci-theme-nexelia/files/. "$theme/"
find "$theme" -type d -exec chmod 755 {} +
find "$theme" -type f -exec chmod 644 {} +
chmod 755 "$theme"/usr/libexec/nexelia-metrics "$theme"/usr/libexec/rpcd/nexelia.dashboard "$theme"/etc/uci-defaults/90-nexelia-orbit
# Keep local package ownership records, including the versioned resource symlink.
(cd "$theme"; mkdir -p lib/apk/packages; echo /etc/config/nexelia_devices > lib/apk/packages/luci-theme-nexelia.conffiles; find . \( -type f -o -type l \) ! -path './lib/apk/*' -printf '/%P\n' | sort > lib/apk/packages/luci-theme-nexelia.list)
"$tools/fakeroot" -- sh -ec '
 chown -R 0:0 "$1"
 "$2/apk" mkpkg --info name:luci-theme-nexelia --info version:1.0.0-r3 --info arch:noarch --info license:Apache-2.0 --info "description:Nexelia WRT Orbit theme" --info "depends:luci-theme-bootstrap luci-base" --files "$1" --sign "$3/apk/private-key.pem" --output "$4"
 "$2/apk" --keys-dir "$5/etc/apk/keys" verify "$4"
 "$2/apk" --root "$5" --arch mips_24kc --no-network --no-scripts --no-logfile --repositories-file /dev/null --keys-dir "$5/etc/apk/keys" add "$4"
' sh "$theme" "$tools" "$keys" "$dest/luci-theme-nexelia-1.0.0-r3.apk" "$root"
sed -i 's/^luci-theme-nexelia><.*/luci-theme-nexelia/' "$root/etc/apk/world"
# Normalize installed web resources; HTTP must be able to read every view.
find "$root/www/luci-static" -type d -exec chmod 755 {} +
find "$root/www/luci-static" -type f -exec chmod 644 {} +
# Normalize the local file pin just like a package selected by the profile.
sed -i 's/^luci-app-ax50-home><.*/luci-app-ax50-home/' "$root/etc/apk/world"
rm -f "$root/lib/apk/db/lock"
sed -i 's/2026\.12\.24-RTM\.07/2026.12.24-RTM.08/g' "$work/meta" "$root"/etc/{banner,ax50-release,openwrt_release} "$root/usr/lib/os-release"
test "$(cat "$root/etc/ax50-release")" = 2026.12.24-RTM.08
grep -q 2026.12.24-RTM.08 "$work/meta"
"$tools/mksquashfs4" "$root" "$work/fs" -nopad -noappend -root-owned -comp xz \
    -Xpreset 9 -Xe -Xlc 0 -Xlp 2 -Xpb 2 -b 256k \
    -p '/dev/console c 600 0 0 5 1' -no-xattrs -block-readers 4 -small-readers 4 -processors 4 -no-progress
python3 -B "scripts/ax50-pack-sysupgrade.py" --kernel "$work/kernel" --rootfs "$work/fs" --output "$img"
"$tools/fwtool" -I "$work/meta" "$img"
cp "$keys/key-build.ucert" "$work/sign"
"$tools/usign" -S -m "$img" -s "$keys/key-build" -x "$work/sig"
"$tools/ucert" -A -c "$work/sign" -x "$work/sig" || test $? = 1
"$tools/fwtool" -S "$work/sign" "$img"
verify "$img"
python3 -B scripts/ax50-home-verify-rtm.py "$img"
tar -xOf "$img" "$prefix/kernel" | cmp - "$work/kernel"
tar -xOf "$img" "$prefix/root" | cmp - "$work/fs"
cd "$dest"
sha256sum *.bin *.apk > SHA256SUMS
