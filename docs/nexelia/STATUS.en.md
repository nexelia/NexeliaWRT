# Hardware test archive — 4 December 2026

[Intel-MIPS RC5 · local RTM](RTM.md) · [Public images](DOWNLOADS.md)

Bank A was updated to source `70e2309` with HT40/VHT80/HE, no-NAT relayd client
mode and a WAN/fifth-LAN selector. Kernel
and rootfs readback matched; bank B remained unchanged. Both client bands
passed actual data transfers and PAE hit/cleanup tests. The public HT20
release below is an earlier Alpha artifact. The [Beta 1 for stability testing](https://github.com/nexelia/NexeliaWRT/releases/tag/nexelia-ax50-20261204-client-relay)
is installed and hardware-readback verified.
See [wide-channel validation](STA-WIDE-CHANNELS.md) for measurements and limits.

All LAN1–4 ports and WAN-as-LAN passed 1 Gb/s, DHCP renewal, SSH and wired
HTTPS. The optional IPv4 relay profile passed upstream DHCP and no-SNAT HTTPS
on both bands, real timed rollback, confirmed reboot and unconfirmed-boot
recovery to routed mode. Details: [client profiles](CLIENT-MODES.md).
AP5, full WDS/IPv6 relay, VLAN isolation and long stability remain open.

Huawei HiLink cellular Internet with an active SIM also passed: 8 MiB HTTPS
download and 4 MiB upload, 16.42/26.94 Mb/s. Modem routing, NAT replies and
eth1 counters confirmed the path. Failover, storage media and actual NCM/QMI
devices remain unverified. No upstream IPv6 prefix is available here.

## Earlier HT20 development release

The 4 December release uses source `e39aaa47a39f6b1a84f34408c4b612993992707a`.
It was installed in bank A; kernel/rootfs readback matched and B was unchanged.
Both client bands passed DHCP and wired HTTPS download/upload after flashing.
HT20 MCS rates up to 144.4 Mb/s, repeated reassociation on both bands,
explicit disable_ht and hardware PAE forwarding were checked.
See [HT20 tests and limits](HT20-VALIDATION.md) and [initial installation](FIRST-INSTALL.md).
That release predates the HT40/VHT/HE work above. Physical AP outage recovery
and multi-day stability remain open.
The fullimage container was verified offline; this build's first installation
from unmodified TP-Link firmware has not been tested on hardware.

## Historical PAE release baseline

The following describes the earlier PAE baseline, not the current HE image.

This describes the PAE test release for Archer AX50 v1 EU, Linux 6.12.112.
Firmware source is `06a96e43706169abd3516e3e0c96fedfeb8288dd`, kernel ABI
`6458693b59685e81022e5ec7ae1cec28`. Tests apply to the combined image.

## Hardware validation

- Real bank-A update, matching rootfs readback, preserved configuration/SSH
  identity, and unchanged bank-B hashes.
- WPA3 SAE/H2E with PMF, DHCP and Ethernet HTTPS on both client bands.
- 5 GHz PAE: 32 MiB transfer completed, over 34,000 hardware packets and two
  sessions; zero sessions after flowtable removal.
- Repeated 2.4 GHz PAE: 8 MiB completed with hardware hits and correct cleanup.
  An earlier attempt timed out after 2 MiB; its cause is still open.
- Two tables: four sessions -> remove A -> two remain and B completes its
  32 MiB transfer -> remove B -> zero. UDP DNS: 12/12 replies with hardware hits.
- WAN admin TCP probes rejected; LAN SSH/HTTP available. Factory MACs,
  temperature readings, LEDs, the local signed APK feed and USB HiLink/DHCP
  were checked in the combined development work.

The short Internet tests measured roughly 19.7 Mb/s on 5 GHz and 9.9 Mb/s
on 2.4 GHz. These include the upstream Internet/server and diagnostic time;
they are not the router's maximum throughput or proof of a performance gain.

## Priorities

| Priority | Remaining work |
| --- | --- |
| 1 | Correct HT/VHT/HE negotiation, MCS/NSS, channel width and aggregation; verify actual traffic, not just displayed rates |
| 1 | Investigate the isolated 2.4 GHz timeout and run longer PAE/reconnection tests on both bands |
| 1 | Diagnose AP 5 GHz management loss and repeat controlled AP/data tests |
| 1 | Test real upstream AP loss/return and multi-day stability |
| 2 | Multiple VAPs/SSIDs, AP+STA combinations and guest isolation |
| 2 | All LAN ports, physical WAN, VLAN/PVID behavior and broader firewall checks |
| 2 | IPv6/PD using an upstream that actually supplies IPv6 |
| 2 | Cellular Internet with an active SIM, modem failover, storage and NCM/QMI devices |
| 2 | NUT/UPS support, reset/restore, manual bank-B boot and UART SysRq |
| 2 | Package/feed maintenance and complete hardware-offload traffic accounting |
| 3 | Validate checksum/segmentation offloads and optimize after correctness is established |

Failed HT and experimental VAP cleanup changes are excluded. Preserving bank B
does not establish automatic failover. No multi-day stability, full-speed Wi-Fi,
working cellular Internet, or complete router-functionality claim is made.
