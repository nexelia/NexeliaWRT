include $(TOPDIR)/rules.mk
include $(INCLUDE_DIR)/kernel.mk

PKG_NAME:=grx500-gic-watchdog
PKG_RELEASE:=1
PKG_LICENSE:=GPL-2.0-only

include $(INCLUDE_DIR)/package.mk

define KernelPackage/grx500-gic-watchdog
  SUBMENU:=Other modules
  TITLE:=GRX500 CPU0 GIC hardware watchdog
  DEPENDS:=@TARGET_lantiq_xrx500
  KCONFIG:=CONFIG_WATCHDOG=y CONFIG_WATCHDOG_CORE=y
  FILES:=$(PKG_BUILD_DIR)/grx500_gic_wdt.ko
  AUTOLOAD:=$(call AutoLoad,01,grx500_gic_wdt,1)
endef

define KernelPackage/grx500-gic-watchdog/description
  CPU0 GIC watchdog with a bounded hardware heartbeat and procd-compatible
  userspace timeout. Other firmware-owned VPE watchdogs remain unchanged.
endef

define Build/Compile
	$(KERNEL_MAKE) M="$(PKG_BUILD_DIR)" modules
endef

$(eval $(call KernelPackage,grx500-gic-watchdog))
