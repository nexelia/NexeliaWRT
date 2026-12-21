#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-only
# Isolated build only. No target access, flashing or key generation.
set -euo pipefail
export LC_ALL=C
unset CPATH LIBRARY_PATH
umask 022
test "$#" = 1 || { echo "usage: $0 PRIVATE_SIGNING_DIRECTORY" >&2; exit 2; }
a=$(realpath -- "$(dirname -- "$0")")
keydir=$(realpath -- "$1")
cd "$a/../.."
case "$keydir/" in "$PWD/"*|*' '*) echo 'Keep keys outside the build tree and avoid spaces' >&2;exit 1;;esac
test "$(id -u)" != 0
test ! -e private-key.pem && test ! -L private-key.pem || exit 1
for key in key-build apk/private-key.pem;do
 test -O "$keydir/$key" && test -f "$keydir/$key" && test ! -L "$keydir/$key" || exit 1
 case $(stat -c %a "$keydir/$key") in 400|600) ;; *) echo 'Private key permissions must be 0400 or 0600' >&2;exit 1;;esac
done
for key in key-build.ucert key-build.pub apk/public-key.pem;do test -s "$keydir/$key";done
openssl pkey -pubin -in "$keydir/apk/public-key.pem" -noout
test ! -L public-key.pem
if test ! -e public-key.pem;then install -m644 -- "$keydir/apk/public-key.pem" public-key.pem;fi
cmp "$keydir/apk/public-key.pem" public-key.pem
cmp "$a/openwrt.config" .config
sha256sum --strict --quiet -c "$a/wave600.sha256"
# Git records the executable bit but does not preserve this RC5 overlay mode.
test -f files/etc/init.d/ax50-dc && test ! -L files/etc/init.d/ax50-dc || exit 1
chmod 0775 files/etc/init.d/ax50-dc
if [[ -n ${AX50_NCURSES_USR:-} ]];then
 mkdir -p staging_dir/host/{include,lib}
 bash "$a/host-ncurses.sh" "$AX50_NCURSES_USR"
fi
jobs=${JOBS:-4}
[[ "$jobs" =~ ^[1-9][0-9]*$ ]] || exit 2
# Preserve the two version fields produced by the original shallow checkouts.
args=(COMMITCOUNT=2 'PKG_GITBRANCH=LuCI (no branch) branch' BUILD_KEY="$keydir/key-build"
 BUILD_KEY_APK_SEC="$keydir/apk/private-key.pem" BUILD_KEY_APK_PUB="$keydir/apk/public-key.pem")
make -j"$jobs" "${args[@]}" world
(cd dl && sha256sum --strict --quiet -c "$a/dl.sha256")
test ! -e private-key.pem
cmp public-key.pem build_dir/target-*/root-intel-mips/etc/apk/keys/public-key.pem
find bin \( -name '*.apk' -o -name packages.adb \) -print0 | xargs -0 staging_dir/host/bin/apk --keys-dir "$PWD" verify 2>&1 | awk '($NF=="OK"){good++;next}{bad++}END{print "verified packages and indices",good,"failed",bad+0;exit(bad!=0||good!=176)}'
out=bin/targets/intel-mips/xrx500
cmp "$a/firmware.manifest" "$out"/*ax50-v1.manifest
sha256sum "$out"/*ax50-v1-squashfs-sysupgrade.bin
