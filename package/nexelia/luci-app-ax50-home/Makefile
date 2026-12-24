include $(TOPDIR)/rules.mk

PKG_NAME:=luci-app-ax50-home
PKG_VERSION:=1.0.0
PKG_RELEASE:=2
PKG_LICENSE:=GPL-2.0-only

include $(INCLUDE_DIR)/package.mk

define Package/luci-app-ax50-home
  SECTION:=luci
  CATEGORY:=LuCI
  SUBMENU:=3. Applications
  TITLE:=Home Assistant telemetry for Archer AX50
  DEPENDS:=+luci-base +uhttpd +uci +iw
  PKGARCH:=all
endef

define Package/luci-app-ax50-home/description
  Opt-in, read-only local telemetry for Home Assistant on the Archer AX50 v1.
endef

define Package/luci-app-ax50-home/conffiles
/etc/config/ax50_home
endef

define Build/Compile
endef

define Package/luci-app-ax50-home/install
	$(INSTALL_DIR) $(1)/etc/config $(1)/usr/share/luci/menu.d $(1)/usr/share/rpcd/acl.d
	$(INSTALL_DIR) $(1)/www/cgi-bin $(1)/www/luci-static/resources/view/system
	$(INSTALL_CONF) ./files/etc/config/ax50_home $(1)/etc/config/
	$(INSTALL_DATA) ./files/usr/share/luci/menu.d/*.json $(1)/usr/share/luci/menu.d/
	$(INSTALL_DATA) ./files/usr/share/rpcd/acl.d/*.json $(1)/usr/share/rpcd/acl.d/
	$(INSTALL_DATA) ./files/www/luci-static/resources/view/system/ax50_home.js $(1)/www/luci-static/resources/view/system/
	$(INSTALL_BIN) ./files/www/cgi-bin/nexelia-ax50 $(1)/www/cgi-bin/
endef

$(eval $(call BuildPackage,luci-app-ax50-home))
