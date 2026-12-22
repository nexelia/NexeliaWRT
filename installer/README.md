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
AX50. The Debian and Windows GUIs passed image, hash, and simulated A/B tests.
The GUI with Paramiko passed read-only tests on the physical router. A full
stock-to-firmware write using the packaged GUI is pending. OWC.03 previously
booted with a preserved OpenWrt overlay that changed LAN to 192.168.77.1 and
disabled DHCP. A clean boot requires physical verification.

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
