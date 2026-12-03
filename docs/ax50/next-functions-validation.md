# AX50 combined test build: 2026-12-03

Unofficial development build for Archer AX50 v1 EU, Linux 6.12.112.
Firmware source commit: `969844e5d5425629b23f807d98978855f503c100`.
Kernel ABI: `6458693b59685e81022e5ec7ae1cec28`.
This branch combines the six review branches with factory MACs, PMF/auth
flags, the local-gateway recovery service and the serial SysRq config option.
The release also includes a local signed matching-ABI package feed and Polish
LuCI dictionaries. These packaging additions are described in the release
manifest and are not proposed as upstream source defaults.

## Hardware checks

The combined image was installed in bank A using the custom A-only updater.
After reboot, kernel and rootfs payload readback matched the build exactly:

| Payload | Bytes checked | SHA256 |
| --- | ---: | --- |
| kernelA | 3266312 | `95a48027ceb83341c2bdd7be15bd9de823231d9162894baf8620591f956a2c7f` |
| rootfsA | 15024128 | `dbb3288845c6487273149a6d2371331d052ad44558590adde1cc281a40016300` |

rootfsA grew from 118 to 119 PEB. Both bank-B volume hashes remained unchanged.
Configuration and SSH host identity survived; SSH and the UART shell worked.
Bootloader, vendor data, calibration and bank B were not modified.

On this image:

- WPA3 SAE/H2E with required PMF completed on 5 GHz/channel 100 and
  2.4 GHz/channel 6. Each obtained DHCP and returned HTTPS 200 to a laptop
  connected through Ethernet LAN; returning to 5 GHz passed again.
- nl80211 reported authenticated, associated, authorized, WME and MFP flags.
- Factory CIS-derived Wi-Fi MACs and vendor-derived LAN/WAN MACs were active.
- `ax50-reconnect` was enabled and reported a healthy local gateway.
- The signed local APK index loaded successfully; Polish dictionaries were in ROM.
- Huawei 12d1:14dc enumerated as CDC Ethernet, acquired DHCP and a backup route.
  This does not establish working cellular Internet or NCM/QMI operation.
- Radio/SoC temperature inputs returned plausible live readings, around
  59–60 C and 54–56 C respectively.
- No Oops, BUG, APP_FATAL or kernel panic appeared in the inspected logread.

Earlier controlled checks on the previous kernel, with these relevant changes
loaded, established recovery after an intentionally incorrect gateway-neighbor
entry and WPA3 AP2.4 data forwarding while the other radio was a STA.
Those fault/AP tests were not repeated on this exact release. The neighbor
test is not a physical upstream-AP power-loss test. Split PR branches have
not independently been flashed.

## Open problems

- An AP5GHz experiment on the previous kernel lost management connectivity
  and needed a physical restart. Its experimental VAP cleanup code is excluded
  from this build; the cause remains unresolved. The lab AP is now disabled.
- Client traffic works but negotiated/reportable rates remain legacy
  (typically TX 48/54 Mb/s, RX 6 Mb/s). HT/VHT/HE throughput is not established.
  The failed HT experiment is excluded.
- Upstream IPv6 DHCPv6/PD is pending; no usable upstream IPv6 was supplied
  in this test network. IPv6 Internet forwarding is unverified.
- Serial SysRq is **not a verified recovery path**. Despite the config option
  and runtime `sysrq=1`, Break+h produced no SysRq help. The inspected Lantiq
  UART RX implementation lacks `uart_handle_break`/`uart_handle_sysrq_char`.
  The ordinary UART root shell does work in both directions.
- Multiple VAPs, all physical ports/VLANs, reset paths, long-duration stability,
  physical AP outage recovery and bank failover need further testing.

## Installation scope

`ax50-a-sysupgrade.bin` uses the custom `ax50-a-v1` handler from PR #7. It is
not suitable for unmodified alpha-5 or a generic OpenWrt sysupgrade handler.
The fullimage is a separate container in the author's format, not a sysupgrade
tar. Consult [bank-a-sysupgrade.md](bank-a-sysupgrade.md) before installation.
This is a test release, not an official alpha or a claim that all router
functions work. The original factory bank B is retained.
