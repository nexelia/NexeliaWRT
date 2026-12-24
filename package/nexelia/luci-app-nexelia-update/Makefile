include $(TOPDIR)/rules.mk
PKG_NAME:=luci-app-nexelia-update
PKG_VERSION:=1.1.0
PKG_RELEASE:=1
PKG_LICENSE:=GPL-2.0-only
include $(INCLUDE_DIR)/package.mk

define Package/luci-app-nexelia-update
  SECTION:=luci
  CATEGORY:=LuCI
  SUBMENU:=3. Applications
  TITLE:=Signed online updates for NexeliaWRT AX50
  DEPENDS:=+luci-base +uclient-fetch +usign +fwtool +jsonfilter +jshn +ca-bundle
  PKGARCH:=all
endef

define Build/Compile
endef

define Package/luci-app-nexelia-update/install
	$(CP) ./files/. $(1)/
endef

$(eval $(call BuildPackage,luci-app-nexelia-update))
