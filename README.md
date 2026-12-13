# NexeliaWRT · TP-Link Archer AX50 v1 EU · Linux 6.18.67

**Kandydat do testów w RAM / RAM test candidate · 8bd1cdd7**

PL — Ta gałąź zawiera pełny port testowy oparty na OpenWrt. Na AX50
sprawdziliśmy klienta WPA3 HE80, LAN1 i cztery tryby punktu dostępowego
z Galaxy S25. Dla AP 5 GHz z WPA3 wybierz **VHT80**. Tryb HE z WPA3
na tym AP może spowodować restart. Pełny most WDS pozostaje niesprawdzony.
Obraz initramfs służy wyłącznie do startu w RAM. Nie wgrywaj go przez
panel TP-Link, LuCI ani sysupgrade.

EN — This branch contains a downstream OpenWrt test build. We checked
the WPA3 HE80 uplink, LAN1 and four AP modes with a Galaxy S25. Use
**VHT80** for a 5 GHz WPA3 AP. HE with WPA3 on that AP can reboot the
router. End-to-end WDS remains unverified. The initramfs image is for
RAM boot only. Never install it using TP-Link firmware update, LuCI
or sysupgrade.

[Wyniki i ograniczenia / Tests and limitations](docs/nexelia/AX50-BETA-TESTS.md)
· [4addr / WDS](docs/nexelia/AX50-4ADDR-LAB.md)
· [GitHub Actions](https://github.com/nexelia/NexeliaWRT/actions/runs/49076774021)

[PR #27455](https://github.com/openwrt/openwrt/pull/27455) obejmuje osobny
port rozruchowy bez Wi-Fi i sieci Ethernet w Linuksie. The upstream PR
is a separate boot-only series without Linux Wi-Fi or Ethernet support.

---

![OpenWrt logo](include/logo.png)

OpenWrt Project is a Linux operating system targeting embedded devices. Instead
of trying to create a single, static firmware, OpenWrt provides a fully
writable filesystem with package management. This frees you from the
application selection and configuration provided by the vendor and allows you
to customize the device through the use of packages to suit any application.
For developers, OpenWrt is the framework to build an application without having
to build a complete firmware around it; for users this means the ability for
full customization, to use the device in ways never envisioned.

Sunshine!

## Download

Built firmware images are available for many architectures and come with a
package selection to be used as WiFi home router. To quickly find a factory
image usable to migrate from a vendor stock firmware to OpenWrt, try the
*Firmware Selector*.

* [OpenWrt Firmware Selector](https://firmware-selector.openwrt.org/)

If your device is supported, please follow the **Info** link to see install
instructions or consult the support resources listed below.

##

An advanced user may require additional or specific package. (Toolchain, SDK, ...) For everything else than simple firmware download, try the wiki download page:

* [OpenWrt Wiki Download](https://openwrt.org/downloads)

## Development

To build your own firmware you need a GNU/Linux, BSD or macOS system (case
sensitive filesystem required). Cygwin is unsupported because of the lack of a
case sensitive file system.

### Requirements

You need the following tools to compile OpenWrt, the package names vary between
distributions. A complete list with distribution specific packages is found in
the [Build System Setup](https://openwrt.org/docs/guide-developer/build-system/install-buildsystem)
documentation.

```
binutils bzip2 diff find flex gawk gcc-6+ getopt grep install libc-dev libz-dev
make4.1+ perl python3.8+ rsync subversion unzip which
```

### Quickstart

1. Run `./scripts/feeds update -a` to obtain all the latest package definitions
   defined in feeds.conf / feeds.conf.default

2. Run `./scripts/feeds install -a` to install symlinks for all obtained
   packages into package/feeds/

3. Run `make menuconfig` to select your preferred configuration for the
   toolchain, target system & firmware packages.

4. Run `make` to build your firmware. This will download all sources, build the
   cross-compile toolchain and then cross-compile the GNU/Linux kernel & all chosen
   applications for your target system.

### Related Repositories

The main repository uses multiple sub-repositories to manage packages of
different categories. All packages are installed via the OpenWrt package
manager called `opkg`. If you're looking to develop the web interface or port
packages to OpenWrt, please find the fitting repository below.

* [LuCI Web Interface](https://github.com/openwrt/luci): Modern and modular
  interface to control the device via a web browser.

* [OpenWrt Packages](https://github.com/openwrt/packages): Community repository
  of ported packages.

* [OpenWrt Routing](https://github.com/openwrt/routing): Packages specifically
  focused on (mesh) routing.

* [OpenWrt Video](https://github.com/openwrt/video): Packages specifically
  focused on display servers and clients (Xorg and Wayland).

## Support Information

For a list of supported devices see the [OpenWrt Hardware Database](https://openwrt.org/supported_devices)

### Documentation

* [Quick Start Guide](https://openwrt.org/docs/guide-quick-start/start)
* [User Guide](https://openwrt.org/docs/guide-user/start)
* [Developer Documentation](https://openwrt.org/docs/guide-developer/start)
* [Technical Reference](https://openwrt.org/docs/techref/start)

### Support Community

* [Forum](https://forum.openwrt.org): For usage, projects, discussions and hardware advise.
* [Support Chat](https://webchat.oftc.net/#openwrt): Channel `#openwrt` on **oftc.net**.

### Developer Community

* [Bug Reports](https://bugs.openwrt.org): Report bugs in OpenWrt
* [Dev Mailing List](https://lists.openwrt.org/mailman/listinfo/openwrt-devel): Send patches
* [Dev Chat](https://webchat.oftc.net/#openwrt-devel): Channel `#openwrt-devel` on **oftc.net**.

## License

OpenWrt is licensed under GPL-2.0
