ARCH:=mips
SUBTARGET:=xrx500
BOARDNAME:=XRX500 / GRX500
FEATURES+=nand ramdisk
# GRX500 kernel hard-disables MIPS16 (cpu_has_mips16=0). Userland built with
# -mips16 traps with SIGBUS, including BusyBox in the initramfs.
DISABLE_MIPS16:=1
CPU_TYPE:=interaptiv

DEFAULT_PACKAGES+=kmod-leds-gpio \
	kmod-gpio-button-hotplug \
	kmod-grx500-switch

define Target/Description
	Lantiq / Intel XRX500 / GRX500 (e.g. TP-Link Archer AX50 v1)
endef

# Experimental kernel port; generic patch stack still requires rebasing.
KERNEL_PATCHVER:=6.18

# Only the RAM image adopts the CPU0 boot guard armed before bootm.
INITRAMFS_EXTRA_FILES = $(GENERIC_PLATFORM_DIR)/image/initramfs-base-files.txt $(PLATFORM_DIR)/xrx500/initramfs-watchdog.txt
export AX50_WDT_FILE = $(PLATFORM_DIR)/xrx500/initramfs-watchdog.conf
