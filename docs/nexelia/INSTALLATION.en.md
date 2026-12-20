# Installing NexeliaWRT on Archer AX50 v1 EU

**Archived guide for a compatible bank-A updater.** Do not use for RC5 or RAM images. [Downloads](DOWNLOADS.md) · [RC5 status](RTM.md)

[Polski](INSTALLATION.md) · English

Download from [NexeliaWRT releases](https://github.com/nexelia/NexeliaWRT/releases).
Only **TP-Link Archer AX50 v1 EU** has been tested. Do not assume compatibility
with other revisions or similarly named models.

## Choose the correct file

The PAE release supplies **ax50-a-sysupgrade.bin**: a complete kernel/rootfs
upgrade in the custom `ax50-a-v1` format. This is the recommended upgrade file
for installations with the matching bank-A handler.

`kernel.uImage` and `rootfs.squashfs` are separate recovery/development
components, not individual LuCI upgrade files. The updater archive contains
platform support files, not a firmware image. This release does not provide
a stock-TP-Link factory-web image. The author-format fullimage container for [initial installation](FIRST-INSTALL.md)
is a separate format and must not be used as sysupgrade tars.

## Before flashing

1. Confirm the model and an existing compatible AX50 OpenWrt port booted
   from **bank A**, with `root=/dev/ubiblock0_1` in `/proc/cmdline`.
2. Keep off-device copies of your current configuration and recovery files.
   Use Ethernet and have a working recovery method ready. Serial SysRq and
   automatic bank failover have not been verified.
3. Verify `SHA256SUMS` for every downloaded file. Check the image hash again
   after transferring it to `/tmp` on the router.
4. The updater expects UBI volumes 0=kernelA, 1=rootfsA, 2=kernelB,
   3=rootfsB and 5=rootfs_data, with 126976-byte usable eraseblocks.
   This image requires 26 kernelA and 119 rootfsA blocks. The handler checks
   capacity and grows A if needed; it does not repartition bank B.

## If the custom handler is already installed

Transfer the image to `/tmp/ax50-a-sysupgrade.bin`, then run:

```sh
sysupgrade -b /tmp/nexelia-config-backup.tar.gz
# Download the backup to your computer before continuing.
sha256sum /tmp/ax50-a-sysupgrade.bin
sysupgrade -T /tmp/ax50-a-sysupgrade.bin
```

Compare the hash against the release checksums. If validation succeeds and
you have saved the backup, start the actual upgrade:

```sh
sysupgrade /tmp/ax50-a-sysupgrade.bin
```

Do not remove power during the update. The handler writes only A, verifies
kernel/rootfs readback and unchanged B, and restores configuration on a fresh
overlay. This is not an atomic or power-loss-safe update mechanism.

## Adding the handler to an earlier compatible OpenWrt port

Skip this section if validation already works with the matching handler.
It applies to the existing OpenWrt AX50 port, **not stock TP-Link firmware**.
Download and verify `ax50-updater-files.tar.gz` and extract it under
`/tmp/nexelia-updater` on the router. It contains only the two source files
from this project's bank-A updater proposal.

Perform a read-only layout check first:

```sh
mkdir -p /tmp/nexelia-updater
tar -xzf /tmp/ax50-updater-files.tar.gz -C /tmp/nexelia-updater
sh -c '. /tmp/nexelia-updater/usr/libexec/ax50-image-check; AX50_KERNEL_PEBS=26; AX50_ROOT_PEBS=119; ax50_check_layout'
```

Proceed only if that command exits successfully. Check that `ubiupdatevol`,
`ubirsvol`, `ubiblock`, `sha256sum`, `head`, `jsonfilter`, `fwtool` and `tar`
are available. Preserve existing handler files before replacing them:

```sh
backup_dir="/root/nexelia-updater-backup-$(date +%Y%m%d-%H%M%S)"
mkdir -m 700 "$backup_dir"
[ ! -f /lib/upgrade/platform.sh ] || cp /lib/upgrade/platform.sh "$backup_dir/platform.sh"
[ ! -f /usr/libexec/ax50-image-check ] || cp /usr/libexec/ax50-image-check "$backup_dir/ax50-image-check"
mkdir -p /lib/upgrade /usr/libexec
cp /tmp/nexelia-updater/usr/libexec/ax50-image-check /usr/libexec/ax50-image-check
chmod 755 /usr/libexec/ax50-image-check
cp /tmp/nexelia-updater/lib/upgrade/platform.sh /lib/upgrade/platform.sh
```

This changes updater files on the running filesystem; it does not flash
firmware. Then follow the validation/backup/upgrade steps above. Never use
`sysupgrade -F` to bypass a rejection. The included handler is the one tested
on our router; the manual bootstrap instructions are not a validation of
every previous port version. See [the updater design](../ax50/bank-a-sysupgrade.md).

## First boot and Wi-Fi client setup

An upgrade normally keeps existing settings. A clean boot uses the base
OpenWrt LAN configuration, normally `192.168.1.1`, login `root`, initially
without a password. Set your own root password with `passwd` or LuCI.
No Wi-Fi credentials, SSH host keys or device calibration are copied from
our router. Calibration is read from the receiving device on boot.

In LuCI, scan/join your uplink as a Wi-Fi client, use a DHCP uplink interface
in the WAN firewall zone, and keep Ethernet ports in LAN. Enter your own
SSID/key and choose WPA2 or WPA3/PMF as supported by your access point.
The tested use case is routed/NAT LAN, not a transparent Layer-2 bridge.

Hardware NAT is available but is **not forced on in the clean image**. To
enable the tested options on a suitable configuration:

```sh
uci set firewall.@defaults[0].flow_offloading=1
uci set firewall.@defaults[0].flow_offloading_hw=1
uci commit firewall
/etc/init.d/firewall reload
```

Test actual connectivity afterward. Use packages from the included signed
feed; do not install kmods from another kernel ABI. Known issues, including
unfinished HT40/VHT/HE support and an earlier 2.4 GHz timeout, are described in
[the earlier test report](STATUS.en.md).

## First installation from stock

Use the [original port's instructions](https://github.com/mordesku/openwrt-tp-link-ax50)
for your exact device and version. This release is not a universal stock-to-
OpenWrt procedure. Do not change the bootloader/partition layout using
instructions for a different router.
