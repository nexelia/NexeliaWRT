# AX50 first-install tester

Portable PyQt6 installer for TP-Link Archer AX50 v1 EU. Select NexeliaWRT
RTM.03 or experimental OpenWrt OWC.03. The program downloads only the selected
fullimage from the test release, checks SHA-256 and image structure, then offers
installation to the inactive bank.

The installer displays a device damage and data loss warning at startup. A
separate confirmation is required before writing. It preserves the other bank,
U-Boot program, GPHY and calibration data. A failed installation can still
require UART recovery. Use stable power and keep backups.

## Current validation

The CLI engine has physically installed RTM.03 and OWC.03 from stock on one
AX50. On 2026-12-22, the GUI worker from this source installed both images
from stock B into inactive A; kernel and rootfs read-back hashes matched.
RTM.03 booted. OWC.03 passed two clean boots with LAN DHCP at 192.168.1.1,
10/10 then 5/5 wired pings, LuCI login page, and separate WAN. The earlier
192.168.77.1 and disabled DHCP came from a preserved shared OpenWrt overlay.
The packaged Debian and Windows GUIs passed image, hash, and simulated A/B
tests. A full write using either packaged executable remains pending. OWC.03
is experimental; full Wi-Fi and WAN service tests remain pending.

The stock router regenerates the temporary Dropbear host key after config
restore. The installer does not pin that short-lived key as the OpenWrt host
identity. Persistent SSH host checks remain in use for normal OpenWrt access.

## Build

Use Python 3.13 and `requirements-build.txt`. Debian 13 amd64 builds with
`PYTHON=.venv/bin/python bash installer/build_debian.sh /tmp/ax50-build`.
Windows needs a native Windows build of `installer/app.py` using PyInstaller.
Images are download assets and are excluded from the executable.

## Attribution and notices

The engine builds on Mateusz Przybylski's AX50 fullimage flasher, OpenWrt,
and Nexelia changes. See `NOTICE.md` for authors, licenses, and the unresolved
redistribution status of Wave600 and Ethernet PHY components. This test
release is independent of TP-Link and the OpenWrt project.
