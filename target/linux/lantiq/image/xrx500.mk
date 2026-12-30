# Bank-A payload compatible with the deployed AX50 preflight/upgrade helper.
define Build/ax50-ab-sysupgrade
	$(STAGING_DIR_HOST)/bin/python3 $(TOPDIR)/scripts/ax50-pack-sysupgrade.py \
		--kernel $(IMAGE_KERNEL) --rootfs $(IMAGE_ROOTFS) --output $@
endef

define Device/NAND/xrx500
  BLOCKSIZE := 128k
  PAGESIZE := 2048
  SUBPAGESIZE := 2048
  FILESYSTEMS += ubifs
endef

define Device/tplink_archer-ax50-v1
  $(Device/NAND)
  FILESYSTEMS := squashfs
  IMAGES := sysupgrade.bin
  IMAGE/sysupgrade.bin := ax50-ab-sysupgrade | append-metadata
  DEVICE_VENDOR := TP-Link
  DEVICE_MODEL := Archer AX50
  DEVICE_VARIANT := v1
  DEVICE_DTS := grx500_tplink_archer-ax50-v1-slot-b
  UIMAGE_NAME := MIPS OpenWrt Linux-$(LINUX_VERSION)
  KERNEL_INSTALL := 1
  KERNEL_LOADADDR := 0xa0020000
  KERNEL_ENTRY := 0xa0020000
  # Production profile: 256KiB dictionary; packer verifies input/output overlap.
  KERNEL := kernel-bin | append-dtb | lzma -d18 | uImage lzma
  # Keep the RAM image inside the GRX500 boot watchdog window.
  KERNEL_INITRAMFS := kernel-bin | append-dtb | uImage none
  DEVICE_PACKAGES := kmod-wave600-wifi wpad-basic-openssl iw wireless-regdb \
	kmod-usb3 kmod-usb-ledtrig-usbport kmod-usb-dwc3 kmod-usb-net-cdc-ether usb-modeswitch
  DEVICE_PACKAGES += chat comgt comgt-ncm kmod-crypto-crc32c kmod-crypto-hash kmod-fs-ext4 kmod-fs-vfat kmod-lib-crc16 kmod-lib-crc32c kmod-nls-cp437 kmod-nls-iso8859-1 kmod-nls-utf8 kmod-scsi-core kmod-usb-net-huawei-cdc-ncm kmod-usb-serial kmod-usb-serial-option kmod-usb-serial-wwan kmod-usb-storage luci-proto-ncm luci-proto-qmi ucode-mod-math wifi-scripts kmod-grx500-gic-watchdog iperf3 wpa-cli
  SUPPORTED_DEVICES += tplink,archer-ax50-v1
endef
TARGET_DEVICES += tplink_archer-ax50-v1
