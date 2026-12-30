include $(TOPDIR)/rules.mk
PKG_NAME:=luci-app-ax50-panel
PKG_VERSION:=1.0.0
PKG_RELEASE:=1
PKG_LICENSE:=GPL-2.0-only Apache-2.0
include $(INCLUDE_DIR)/package.mk

define Package/luci-app-ax50-panel
  SECTION:=luci
  CATEGORY:=LuCI
  SUBMENU:=3. Applications
  TITLE:=Nexelia AX50 localized configuration pages
  DEPENDS:=+luci-base
endef

define Build/Compile
endef

define Package/luci-app-ax50-panel/install
	$(CP) ./files/* $(1)/
endef

$(eval $(call BuildPackage,luci-app-ax50-panel))
