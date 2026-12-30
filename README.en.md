<p align="center">
  <img src="docs/nexelia/banner.png" alt="NexeliaWRT for TP-Link Archer AX50 v1 EU" width="100%">
</p>

# NexeliaWRT — TP-Link Archer AX50 v1 EU

**[Polski](README.md) · [English](README.en.md)**

**NexeliaWRT** is Nexelia's development variant of OpenWrt for the
**TP-Link Archer AX50 v1 EU**. Its primary use case is a **Wi-Fi client
uplink providing routed Internet access to Ethernet LAN**, with root access
and room for further development.

It builds on [Mateusz “mordesku” Przybylski's AX50 port](https://github.com/mordesku/openwrt-tp-link-ax50)
and the work of the [OpenWrt community](https://openwrt.org/). NexeliaWRT is
an independent development fork. Hardware and driver fixes are also submitted
upstream. It is not an official OpenWrt or TP-Link release.

## Latest download set: RTM.08 + OWC.04 / installer 0.2.1

**[Windows/Debian installer, images and comparison](https://nexelia.pl/index.php?threads/nexeliawrt-rtm-08-instalator-ax50-dla-windows-i-debiana-por%C3%B3wnanie-z-owc-04.54/)** · **[Nexelia Git release](https://git.nexelia.pl/nexelia/NexeliaWRT/releases/tag/ax50-rtm08-owc04-20261226)** · **[GitHub release](https://github.com/nexelia/NexeliaWRT/releases/tag/ax50-rtm08-owc04-20261226)**

For **Archer AX50 v1 EU only**. NexeliaWRT RTM.08: Intel-MIPS / Linux 7.3.7,
Orbit UI and signed OTA. OWC.04: experimental Lantiq / Linux 6.18.67 community
port with standard LuCI, not an official OpenWrt release. The installer downloads
only the selected first-install image and writes the inactive bank. Use the router
updater or matching signed sysupgrade for later updates.

RTM.08 boots on our physical AX50 after OTA. First installation of these new
containers using installer 0.2.1 and full OWC.04 hardware boot remain unverified.
Read the [test scope](publication/rtm08/TESTS.md),
[source information](publication/rtm08/SOURCE.md) and
[licensing notice](publication/rtm08/NOTICE.md), including the unconfirmed
redistribution scope for separate Wave600/PHY device firmware.

## See the real router and join testing

![NexeliaWRT running on a physical Archer AX50 v1 EU](publication/rtm08/site/img/nexelia-rtm08-overview-ax50-20261227.jpg)

Actual RTM.08 on our AX50, with readings from the device.
[Discussion and downloads](https://nexelia.pl/index.php?threads/54/) ·
[Report a test result](https://github.com/nexelia/NexeliaWRT/issues/new?template=firmware-test.yml) ·
[Community media kit, PL/EN](publication/community/README.md).

**In development:** four Linux 7.3.11 variants — Intel-MIPS and Lantiq,
each with NexeliaWRT or OWC. Existing-user migration through the updater
is planned with compatibility checks. This is not a finished release;
current downloads and validation limits are listed above.

## Intel-MIPS 7.3.7 · RC5 accepted as local RTM

On 20 December we accepted **`2026.12.19-rc5`** for daily use on our AX50 v1 EU
in bank A. We collected 425 samples in two runs.

**[Complete RC5 on Nexelia Git](https://git.nexelia.pl/nexelia/NexeliaWRT/releases/tag/ax50-v1-intel-mips-7.3.7-rc5) · [GitHub release](https://github.com/nexelia/NexeliaWRT/releases/tag/ax50-v1-intel-mips-7.3.7-rc5)**

The signed image is 10,005,314 bytes. It requires a compatible bank-A
installation. **Never upload it through a stock TP-Link UI.** Permission to
redistribute Wave600 and Ethernet PHY firmware remains unconfirmed. Read
the [licensing notice](https://git.nexelia.pl/nexelia/NexeliaWRT/src/tag/ax50-v1-intel-mips-7.3.7-rc5/release/ax50-rc5/NOTICE.md) before downloading.

[Results and limitations](docs/nexelia/RTM.md) · [Files and checksums](docs/nexelia/DOWNLOADS.md) · [Build from the Intel-MIPS tag](https://github.com/nexelia/NexeliaWRT/blob/ax50-v1-intel-mips-7.3.7-rc5/release/ax50-rc5/BUILD.md)

[First installation and test results](docs/nexelia/FIRST-INSTALL.md#english) · [Check a file offline](docs/nexelia/ax50-check.html) — download the HTML file and open it locally.

## Public test images

**[Automatic RAM builds on Nexelia Git](https://git.nexelia.pl/nexelia/NexeliaWRT/builds/)** are available without signing in.
Choose a branch or commit, download its image and verify the SHA-256 checksum.
These builds omit Wave600 and Ethernet PHY firmware, so Wi-Fi and Ethernet
ports may be unavailable. **Never flash a RAM image.**

**[Lantiq Beta 2 for RAM testing](https://github.com/nexelia/NexeliaWRT/releases/tag/nexelia-ax50-beta2-ram-20261215)** includes Linux 7.3.7 and 6.18.67.
Boot these images via UART and TFTP only. **Do not flash them.**
See the [release notes](https://github.com/nexelia/NexeliaWRT/releases/tag/nexelia-ax50-beta2-ram-20261215) for instructions and AX50 v1 EU test results.

[Source on Nexelia Git](https://git.nexelia.pl/nexelia/NexeliaWRT) · [GitHub](https://github.com/nexelia/NexeliaWRT)
· [Release history](docs/nexelia/RELEASES.md)
· [Client modes and WAN/LAN](docs/nexelia/CLIENT-MODES.md)
· [HT40/VHT80/HE](docs/nexelia/STA-WIDE-CHANNELS.md)
· [Installation](docs/nexelia/INSTALLATION.en.md)
· [Earlier hardware tests](docs/nexelia/STATUS.en.md)
· [PAE hardware validation](docs/ax50/pae-offload.md)
· [Bank-A updater design](docs/ax50/bank-a-sysupgrade.md)

## Features verified in earlier builds

| Area | Verified scope |
| --- | --- |
| 2.4/5 GHz Wi-Fi client | WPA2 and WPA3 SAE/H2E with PMF; DHCP, NAT and actual HTTPS forwarding to an Ethernet laptop |
| No-NAT client | IPv4 relayd with upstream DHCP; both bands, untranslated conntrack replies, confirmation, timed rollback and reboot paths verified |
| Ethernet ports | LAN1–4 and optional WAN as fifth LAN: 1 Gb/s, DHCP, SSH and HTTPS |
| Factory MACs | Radio addresses from factory CIS; Ethernet addresses from preserved vendor data |
| Hardware routing/NAT | PAE TCP/UDP forwarding, real hardware hits, session cleanup and isolation between two flowtables |
| Connection recovery | Local gateway health service and a controlled neighbor-failure recovery test |
| Temperatures | SoC/radio readings through hwmon, RPC and LuCI |
| USB | Huawei HiLink CDC Ethernet, DHCP and real cellular Internet with an active SIM |
| System support | LEDs, a signed local APK feed and Polish LuCI dictionaries; native English UI remains available |
| Updates | Custom bank-A updater with image checks, payload readback and bank-B preservation |

The Beta 1 image uses **Linux 6.12.112**. Test results apply to the combined
firmware; the split upstream PR branches have not independently been flashed.
The client-relay release provides the tested sysupgrade image, checksums,
manifest and Polish/English instructions. It requires the compatible bank-A
updater already installed. Users configure their own Wi-Fi uplink
and offload settings; no live network credentials are shipped.

## Known limitations

- HT40/VHT80/HE carry real data; aggregation and maximum throughput remain open.
  HE did not outperform VHT in the local test. PHY rate is not throughput.
- One initial 2.4 GHz hardware-offload transfer timed out after 2 MiB.
  Software and repeated hardware tests passed; the cause remains unresolved.
- AP5 can lose management connectivity after a station joins, including with
  a fresh module startup. It is not a validated working AP.
- Multiple VAPs/SSIDs, WAN uplink, VLAN isolation, port-to-port throughput, IPv6/PD, physical AP outage
  recovery and multi-day stability need more testing.
- HiLink cellular Internet passed. Other modem modes, storage and NUT/UPS
  remain to be tested or implemented. Relayd is IPv4 only, without transparent
  WDS, flow offload or LTE failover for relayed clients.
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

## Supporting the project

New builds from this branch include project links under **LuCI → Status → NexeliaWRT**.
The page works offline and opens external sites only when you follow a link.
Previously released images are unchanged.

Have an AX50? [Share your test results](https://github.com/nexelia/NexeliaWRT/issues)
with the hardware revision and image version. Remove passwords and other private details first.

If NexeliaWRT helps you, you can [buy Nexelia a coffee](https://buycoffee.to/nexelia)
or [support OpenWrt](https://openwrt.org/donate).

## Credits and licensing

NexeliaWRT: **[Nexelia](https://github.com/nexelia)** and contributors.
AX50 hardware port and driver development: **Mateusz “mordesku” Przybylski**.
Base operating system and packages: **OpenWrt and their respective authors**.

History, authorship and source licenses are preserved. See [COPYING](COPYING),
[LICENSES](LICENSES) and the individual package sources for applicable terms.
