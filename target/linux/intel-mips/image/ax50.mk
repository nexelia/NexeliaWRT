# A/B v2 payload for the current AX50 upgrade helpers.
define Build/ax50-ab-sysupgrade
	$(STAGING_DIR_HOST)/bin/python3 $(TOPDIR)/scripts/ax50-pack-sysupgrade.py \
		--kernel $(IMAGE_KERNEL) --rootfs $(IMAGE_ROOTFS) --output $@
endef
# SPDX-License-Identifier: GPL-2.0-only
define Device/tplink_archer-ax50-v1
  DEVICE_VENDOR := TP-Link
  DEVICE_PACKAGES := kmod-dsa-lantiq-gswip-xrx500 ethtool iperf3
  DEVICE_PACKAGES += kmod-wave600-wifi wpad-basic-openssl iw iwinfo wifi-scripts wireless-regdb wpa-cli hostapd-utils kmod-usb-net-cdc-ether kmod-usb-net-huawei-cdc-ncm kmod-usb-net-qmi-wwan kmod-usb-serial-option kmod-usb-storage kmod-fs-ext4 kmod-fs-vfat usb-modeswitch comgt comgt-ncm chat uqmi
  DEVICE_MODEL := Archer AX50
  DEVICE_VARIANT := v1 EU (A/B candidate)
  UIMAGE_NAME := MIPS NexeliaWRT Linux-$(LINUX_VERSION)
  DEVICE_DTS := xrx500_tplink_archer-ax50-v1
  DEVICE_DTS_DIR := $(TOPDIR)/target/linux/intel-mips/dts
  KERNEL_LOADADDR := 0xa0020000
  KERNEL_ENTRY := 0xa0020000
  KERNEL_INITRAMFS := kernel-bin | append-dtb | uImage none
  IMAGES := sysupgrade.bin
  IMAGE/sysupgrade.bin := ax50-ab-sysupgrade | append-metadata
  KERNEL_INSTALL := 1
  KERNEL := kernel-bin | append-dtb | lzma -d18 | uImage lzma
  SUPPORTED_DEVICES += tplink,archer-ax50-v1
  FILESYSTEMS := squashfs
endef
TARGET_DEVICES += tplink_archer-ax50-v1
