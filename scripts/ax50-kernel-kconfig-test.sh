#!/bin/bash
set -euo pipefail
# Run only in an isolated checkout: this generates its OpenWrt .config.
repo=$(realpath "${1:?isolated OpenWrt checkout}")
qa=$(realpath "${2:?patch verification output directory}")
ow=$(realpath "${3:?OpenWrt tree with an existing MIPS toolchain}")
export ARCH=mips STAGING_DIR="$ow/staging_dir"
export CROSS_COMPILE="$ow/staging_dir/toolchain-mips_interaptiv_gcc-15.3.0_musl/bin/mips-openwrt-linux-musl-"
# Do not modify any existing build: all configuration lives in this fresh worktree.
cd "$repo"
for subtarget in xrx500 xrx200 xrx200_legacy xway ase falcon xway_legacy; do
 out="$qa/kconfig/$subtarget";mkdir -p "$out"
 printf 'CONFIG_TARGET_lantiq=y\nCONFIG_TARGET_lantiq_%s=y\nCONFIG_ALL_KMODS=y\n' "$subtarget" > .config
 env -u ARCH -u CROSS_COMPILE -u STAGING_DIR make -s defconfig >"$out/openwrt.log" 2>&1
 grep -qx "CONFIG_TARGET_lantiq_${subtarget}=y" .config
 grep -qx CONFIG_ALL_KMODS=y .config
 cp .config "$out/openwrt.config"
 scripts/package-metadata.pl kconfig tmp/.packageinfo .config 6.18 > "$out/override"
 scripts/kconfig.pl + + target/linux/generic/config-6.18 target/linux/lantiq/config-6.18 target/linux/lantiq/$subtarget/config-6.18 > "$out/target"
 awk '/^(#[[:space:]]+)?CONFIG_KERNEL/{sub("CONFIG_KERNEL_","CONFIG_");print}' .config >>"$out/target"
 printf '%s\n' '# CONFIG_KALLSYMS_ALL is not set' CONFIG_KALLSYMS_UNCOMPRESSED=y >>"$out/target"
 scripts/kconfig.pl 'm+' '+' "$out/target" /dev/null "$out/override" > "$out/.config"
 make -C "$qa/linux-6.18.67" O="$out" -s listnewconfig >"$out/new.log" 2>&1 </dev/null
 if grep -q '^CONFIG_' "$out/new.log";then echo "$subtarget unresolved symbols:";grep '^CONFIG_' "$out/new.log";exit 1;fi
 make -C "$qa/linux-6.18.67" O="$out" -s syncconfig >"$out/sync.log" 2>&1 </dev/null
 echo "PASS $subtarget all-kmods: no unanswered Kconfig choices"
done
