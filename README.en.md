<p align="center">
  <img src="docs/nexelia/banner.en.svg" alt="NexeliaWRT for TP-Link Archer AX50 v1 EU" width="100%">
</p>

# NexeliaWRT — TP-Link Archer AX50 v1 EU

**[Polski](README.md) · [English](README.en.md)**

**NexeliaWRT** is Nexelia's development variant of OpenWrt for the
**TP-Link Archer AX50 v1 EU**. Its primary use case is a **Wi-Fi client
uplink providing routed Internet access to Ethernet LAN**, with root access
and room for further development.

It builds on [Mateusz “mordesku” Przybylski's AX50 port](https://github.com/mordesku/openwrt-tp-link-ax50)
and the work of the [OpenWrt community](https://openwrt.org/). NexeliaWRT is
an independent development fork; hardware and driver fixes are also submitted
upstream. It is not an official OpenWrt or TP-Link release.

**Status: test release.** Functional hardware checks have passed, but complete
router functionality and long-term stability have not been established.

**[Download the current HT20 + PAE test release](https://github.com/nexelia/NexeliaWRT/releases/tag/nexelia-ax50-20261204-ht20)**
· [Installation](docs/nexelia/INSTALLATION.en.md)
· [Current status and remaining work](docs/nexelia/STATUS.en.md)
· [PAE hardware validation](docs/ax50/pae-offload.md)
· [Bank-A updater design](docs/ax50/bank-a-sysupgrade.md)

## Verified functionality

| Area | Verified scope |
| --- | --- |
| 2.4/5 GHz Wi-Fi client | WPA2 and WPA3 SAE/H2E with PMF; DHCP, NAT and actual HTTPS forwarding to an Ethernet laptop |
| Factory MACs | Radio addresses from factory CIS; Ethernet addresses from preserved vendor data |
| Hardware routing/NAT | PAE TCP/UDP forwarding, real hardware hits, session cleanup and isolation between two flowtables |
| Connection recovery | Local gateway health service and a controlled neighbor-failure recovery test |
| Temperatures | SoC/radio readings through hwmon, RPC and LuCI |
| USB | Huawei HiLink CDC Ethernet enumeration, DHCP and modem access |
| System support | LEDs, a signed local APK feed and Polish LuCI dictionaries; native English UI remains available |
| Updates | Custom bank-A updater with image checks, payload readback and bank-B preservation |

The current image uses **Linux 6.12.112**. Test results apply to the combined
firmware; the split upstream PR branches have not independently been flashed.
The HT20/PAE release provides the tested kernel/rootfs, checksums, updater files
and Polish/English installation notes. Users configure their own Wi-Fi uplink
and offload settings; no live network credentials are shipped.

## Known limitations

- HT20 data works on both client bands, with MCS up to 144.4 Mb/s.
  HT40/VHT/HE and aggregation analysis remain open. Hardware NAT did not establish a higher
  Internet test result, which also includes the upstream connection/server.
- One initial 2.4 GHz hardware-offload transfer timed out after 2 MiB.
  Software and repeated hardware tests passed; the cause remains unresolved.
- A separate AP5GHz/VAP experiment lost management connectivity and required
  a physical restart. That experiment is excluded from this release.
- Multiple VAPs/SSIDs, all Ethernet ports/VLANs, IPv6/PD, physical AP outage
  recovery and multi-day stability need more testing.
- USB detection/DHCP does not prove working cellular Internet. Other modem
  modes, storage and NUT/UPS support remain to be tested or implemented.
- Serial SysRq and automatic bank failover are not established recovery paths.

## Installation and development

The supplied `ax50-a-sysupgrade.bin` uses the custom **ax50-a-v1** format.
It needs the matching platform handler on an existing compatible AX50
OpenWrt installation running **bank A**. It is **not a factory-web image**
and must not be forced through an incompatible updater.

Read [the installation guide](docs/nexelia/INSTALLATION.en.md) before flashing.
Existing bank B, bootloader and calibration are not written by this updater.
First installation from stock firmware is a separate procedure.

The `nexelia-wrt` branch combines Nexelia's changes and documentation;
`ax50-*` branches support review with the port author. The release identifies
its exact firmware source commit and kernel ABI. Documentation changes do
not rebuild already published firmware assets.

For source builds, use a case-sensitive Linux filesystem, install OpenWrt's
build prerequisites, update/install feeds and select Lantiq/xrx500 with the
Archer AX50 v1 EU profile in `make menuconfig`. `make -j6` can use six jobs.
Release assets include build configuration/provenance; a generic build does
not automatically reproduce the custom packaging or signed package feed.

- [Original OpenWrt README](docs/ax50/OPENWRT_README.md)
- [Upstream pull requests](docs/nexelia/UPSTREAM.md)
- [Detailed Polish development notes](docs/nexelia/DEVELOPMENT.md)

## Credits and licensing

NexeliaWRT: **[Nexelia](https://github.com/nexelia)** and contributors.
AX50 hardware port and driver development: **Mateusz “mordesku” Przybylski**.
Base operating system and packages: **OpenWrt and their respective authors**.

History, authorship and source licenses are preserved. See [COPYING](COPYING),
[LICENSES](LICENSES) and the individual package sources for applicable terms.
