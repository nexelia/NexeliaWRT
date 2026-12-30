#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Build a coherent kernel/module set on the host. No router operations.
# The base rootfs is not the final RTM.09 release; preserve RTM.08 userspace
# and A/B v2 when composing the new release after this build succeeds.
set -euo pipefail
export LC_ALL=C
unset CPATH LIBRARY_PATH
umask 022
keydir=$(realpath "${1:?existing private signing directory}")
cd "$(dirname "$0")/../.."
test "$(id -u)" != 0
test ! -e private-key.pem && test ! -L private-key.pem
for key in key-build apk/private-key.pem; do
    test -f "$keydir/$key" && test ! -L "$keydir/$key"
    case $(stat -c %a "$keydir/$key") in 400|600) ;; *) exit 1 ;; esac
done
grep -q '^CONFIG_TARGET_intel_mips_xrx500_DEVICE_tplink_archer-ax50-v1=y$' .config
grep -q '^LINUX_VERSION-7.3 = .11$' target/linux/generic/kernel-7.3
# RC5 enabled KALLSYMS; production RTM disabled it to fit either bank.
# Restore that production profile, preserving drivers and user-facing features.
sed -i -e '/^CONFIG_KERNEL_KALLSYMS=/d' -e '/^# CONFIG_KERNEL_KALLSYMS is not set$/d' .config
cat release/ax50-7311/kernel-profile.config >> .config
make defconfig
sha256sum --strict --quiet -c release/ax50-rc5/wave600.sha256
if test ! -e public-key.pem; then
    install -m644 "$keydir/apk/public-key.pem" public-key.pem
fi
cmp public-key.pem "$keydir/apk/public-key.pem"
jobs=${JOBS:-12}
[[ "$jobs" =~ ^[1-9][0-9]*$ ]]
args=(COMMITCOUNT=2 'PKG_GITBRANCH=LuCI (no branch) branch'
    BUILD_KEY="$keydir/key-build"
    BUILD_KEY_APK_SEC="$keydir/apk/private-key.pem"
    BUILD_KEY_APK_PUB="$keydir/apk/public-key.pem")
make -j"$jobs" "${args[@]}" world
test ! -e private-key.pem
out=bin/targets/intel-mips/xrx500
test -s "$out"/*ax50-v1-squashfs-sysupgrade.bin
grep -Eq '^kernel - 7\.3\.11[~-]' "$out"/*ax50-v1.manifest
if grep -E '^kmod-.* - 7\.3\.7[~-]' "$out"/*ax50-v1.manifest; then
    echo 'Stale kernel modules in the new build' >&2
    exit 1
fi
find bin \( -name '*.apk' -o -name packages.adb \) -print0 |
    xargs -0 staging_dir/host/bin/apk --keys-dir "$PWD" verify
echo 'Kernel and package build verified; compose RTM.09 before distributing.'
