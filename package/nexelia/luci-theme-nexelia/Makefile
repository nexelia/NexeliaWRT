include $(TOPDIR)/rules.mk
PKG_NAME:=luci-theme-nexelia
PKG_VERSION:=1.0.0
PKG_RELEASE:=1
PKG_LICENSE:=Apache-2.0
include $(INCLUDE_DIR)/package.mk

define Package/luci-theme-nexelia
  SECTION:=luci
  CATEGORY:=LuCI
  SUBMENU:=4. Themes
  TITLE:=Nexelia WRT Orbit interface
  DEPENDS:=+luci-theme-bootstrap +luci-base +rpcd +uci +iw +jshn
  PKGARCH:=all
endef

define Package/luci-theme-nexelia/conffiles
/etc/config/nexelia_devices
endef

define Build/Compile
endef

define Package/luci-theme-nexelia/install
	$(CP) ./files/. $(1)/
endef

$(eval $(call BuildPackage,luci-theme-nexelia))
