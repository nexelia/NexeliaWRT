# AX50 Linux 7.3.7 Wi-Fi performance investigation - 2026-12-09

Full firmware boots from bank A (squashfs + UBIFS), four CPU/VPEs, procd watchdog active; factory B hashes unchanged. Full d16 sysupgrade SHA256: 42c3e5f88c634038a1ad7f1811b2581b7ec3d61fb6dcf4d1af055f106306deed.

Bounded eight-second TCP tests to the same Windows implementation: Ethernet router endpoint 290.54 Mbps receive /262.70 Mbps send; WLAN via upstream AP 45.56/11.83 Mbps. WLAN peer is itself wireless, so results include shared airtime. Four TCP streams did not raise aggregate throughput (39.80/10.41 Mbps). Not a switch line-rate test. Prior NAT HTTPS tests21-22Mbps vs direct upstream117Mbps; CPU not saturated.

Corrected WMM default contention windows from ECW exponents to actual values: BE/BK15..1023, VI7..15, VO3..7. Vendor core_config.c copies mac80211 conf_tx cw_min/cw_max directly to UMI u16CWmin/u16CWmax. Module compiled and reloaded from tmpfs; WPA3 reconnect and watchdog pass. Single test42.83/9.33Mbps does NOT demonstrate a speed gain; do not advertise one.

Added read-only fw_aggregation sysfs diagnostic and corrected the unused UMI_MSDU_IN_AMSDU_CONFIG definition to include status/reserved bytes (vendor8-byte payload). Hardware GET commands return status0/BA1/AMSDU1 but BAwindow0 despite requested64; HT/VHT/HE MSDUs-per-AMSDU5/3/7. This is a diagnostic observation, not proof of disabled BA. Probe module43.57/10.49Mbps. Production flash module remains unchanged; source changes pending final integration.

Added CONFIG_HE_OVERRIDES to basic/full supplicant configs so per-network disable_he can be used for compatibility diagnosis. Build-j12 passed; temporary RAM bind of wpad tested. HE/VHT comparison still under investigation; do not claim a VHT result until stable association and address are verified. No credentials or calibration included in this document.


HE override hardware comparison completed after waiting for stable association and DHCP: VHT80 WPA3SAE45.85Mbps receive/14.17Mbps send, similar to HE. Earlier immediate post-association probes were invalid (association/DHCP still settling); do not classify those as VHT failures. HE restored and reconnect service restarted.

A diagnostic-only software-ring comparison failed: TX completion reported OWN stuck at descriptor0 and traffic was not usable. Restored known flash DirectConnect module and removed the experimental disable_directconnect switch from native sources. This does not prove that DirectConnect is the performance bottleneck. Software fallback needs separate repair. Do not ship the diagnostic module.


Restored original on-flash wave600 module after all temporary module tests; unmounted temporary wpad bind and SHA256 matches /rom/usr/sbin/wpad. Runtime HE mode and original client MAC ac:9a:96:f1:bb:21 restored, reconnect service active. An alternate local MAC produced47.32/11.38Mbps: no material gain; this does not exclude IP-based or general upstream policies.

Two8-second four-VPE affinity stress runs PASS on installed image; concurrent LAN ping20/20 with0-1ms, Internet3/3 afterwards, SoC sensor59.102C. These are short stress checks, not long-term certification. Requested a wired upstream iperf peer to remove the shared-WLAN measurement limitation.


Final integration: full make-j12world PASS, strict401-patch sequence PASS. New image fcaedeb63d3dc07fef26493a43427aec2f508c9e298ce4dccf6b2a2e68fdb91c was installed in bankA; both A payloads and unchanged factoryB hashes verified after pinned SSH returned. FourVPEs/watchdog/SAE5GHz/HuaweiHiLink/firewall/Internet pass short checks. WMM fixes and aggregation diagnostics are now persistent. Kernel+DTB functional bytes match the previously tested image; differences are two UTS date strings and embedded empty-initramfs CPIO mtimes. Root image excludes private keys/calibration/test programs. No throughput gain claim. A wired ASUS peer is physically unavailable; continue relative comparisons using the existing topology.
