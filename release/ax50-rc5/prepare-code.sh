#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-only
# Fetch pinned Git inputs on the build host. No router operations.
set -euo pipefail
umask 022
export LC_ALL=C GIT_TERMINAL_PROMPT=0
test "$#" = 1 || { echo "usage: $0 PATH_TO_LICENSED_WAVE600_FILES" >&2; exit 2; }
a=$(realpath -- "$(dirname -- "$0")")
radio=$(realpath -- "$1")
cd "$a/../.."
case "$PWD" in *' '*) echo "Select a path without spaces" >&2; exit 2;; esac
for f in .config feeds feeds.conf package/feeds tmp bin build_dir staging_dir version version.date private-key.pem public-key.pem;do
 if [[ -e "$f" || -L "$f" ]]; then echo "Use a fresh checkout (found $f)" >&2;exit 1;fi
done
for tool in git python3 gawk sha256sum make tar; do command -v "$tool" >/dev/null;done
while read -r hash file;do
 [[ "$file" = target/linux/intel-mips/xrx500/base-files/lib/firmware/*.bin ]]
 f=$radio/$(basename -- "$file")
 test ! -e "$file" && test ! -L "$file"
 test -f "$f" && test ! -L "$f"
 test "$(sha256sum <"$f" | cut -d' ' -f1)" = "$hash"
done <"$a/wave600.sha256"
test "$(wc -l <"$a/wave600.sha256")" = 9
mkdir -p package/feeds/packages feeds
ln -s ../package feeds/base
function checkout_feed() {
 local where=$1 src=$2 rev=$3
 git init -q "$where"
 git -C "$where" -c http.followRedirects=false fetch --depth=1 --no-tags --no-recurse-submodules "$src" "$rev"
 git -C "$where" -c advice.detachedHead=false checkout -q --detach "$rev"
 test "$(git -C "$where" rev-parse HEAD)" = "$rev"
}
checkout_feed feeds/luci "${LUCI_GIT:-https://github.com/openwrt/luci.git}" 13c437d7501db0f35bd659294271a72b0b2d630f
git -C feeds/luci apply --index "$a/luci.patch"
test "$(git -C feeds/luci write-tree)" = 276d2181f926ba97ecb31a143edaee82f6e5ab29
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
checkout_feed "$work/packages" "${PACKAGES_GIT:-https://github.com/openwrt/packages.git}" f035d031fdb99a172d1975ad18f839ea3afa494f
git -C "$work/packages" archive HEAD net/cgi-io lang/lua/luasrcdiet | tar -xf - -C package/feeds/packages
mv package/feeds/packages/{net/cgi-io,lang/lua/luasrcdiet} package/feeds/packages/
cp "$a"/{version,version.date,feeds.conf} .
cp "$a/openwrt.config" .config
./scripts/feeds update -i luci
./scripts/feeds install luci luci-proto-relay
for pkg in luci-proto-qmi luci-proto-ncm;do
 test -f "feeds/luci/protocols/$pkg/Makefile"
 if ! test -L "package/feeds/luci/$pkg";then
  ln -s "../../../feeds/luci/protocols/$pkg" "package/feeds/luci/$pkg"
 fi
done
python3 - "$a/luci-links.json" <<'PY'
from pathlib import Path
import json,sys,os
links={str(p):os.readlink(p) for p in Path("package/feeds/luci").rglob("*") if p.is_symlink()}
if links!=json.load(open(sys.argv[1])):raise ValueError("Unexpected LuCI link layout")
PY
make defconfig
cmp .config "$a/openwrt.config"
make -j3 prereq
while read -r hash file;do install -Dm644 -- "$radio/$(basename -- "$file")" "$file";done <"$a/wave600.sha256"
sha256sum --strict --quiet -c "$a/wave600.sha256"
printf '%s\n' 'OpenWrt, LuCI, configuration and radio inputs verified'
