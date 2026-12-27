# NexeliaWRT · AX50 v1 EU · Intel-MIPS 7.3.7 RTM.08

## Informacja o prawach do dystrybucji

**Prawa do publicznego udostępniania komponentów Wave600 i Ethernet PHY
w tym obrazie nadal wymagają potwierdzenia.** Zwróciliśmy się w tej sprawie
do TP-Link Polska i MaxLinear. Samo opublikowanie pliku ani brak odpowiedzi
producenta nie stanowią zgody. Nexelia nie udziela odbiorcy dodatkowych praw
do tych komponentów. Prosimy o sprawdzenie warunków przed pobraniem i użyciem.
Obraz przeznaczamy wyłącznie do zgodnego TP-Link Archer AX50 v1 EU.
Nie należy wyodrębniać i rozpowszechniać plików producentów na podstawie
licencji kodu OpenWrt.

## Distribution status

**The scope of permission to redistribute Wave600 and Ethernet PHY
firmware in this download has not been confirmed.** We asked TP-Link Poland
and MaxLinear for clarification. Neither availability here nor silence
from a vendor constitutes permission. This independent project is intended
only for the compatible TP-Link Archer AX50 v1 EU. Check the applicable terms
before downloading or using the image. Nexelia grants no additional rights
in third-party firmware. The open source licenses for host software do not
extend to these device programs.

## Authors and open source software

- [OpenWrt](https://openwrt.org/) and [LuCI](https://github.com/openwrt/luci)
  contributors, Linux contributors and the authors named in the package sources.
- [Mateusz Przybylski (mordesku)](https://github.com/mordesku/openwrt-tp-link-ax50)
  for the original AX50 port. [Christian Schmidbauer (grische)](https://github.com/grische/openwrt/tree/dc1c470282f76e7a9b49d971c8b89b2c80ccf591)
  and contributors for the Intel-MIPS base. Thanks to David Woodhouse for
  suggesting this target. Nexelia integrated and tested the AX50 configuration,
  including the wireless client, DirectConnect and recovery changes.
- Original copyright notices, SPDX tags, package licenses and source notices
  remain applicable. See `packages.tsv`, `notices/`, `LICENSES/` in the source
  root and the accompanying `-notices.tar.gz` archive. The APK license field is
  package metadata, not an exhaustive license analysis. For example, consult
  musl's COPYRIGHT for musl and the GCC Runtime Library Exception for the
  relevant GCC libraries. The GPL text is included in `notices/GPL-2.0`.
  The source packages include the code in its preferred form, patch sets,
  configuration, kernel and toolchain inputs for the open components.
- LuCI includes work by Steven Barth, Jo-Philipp Wich and contributors.
  See `notices/LuCI-LICENSE` and `notices/LuCI-NOTICE`. LuCI modifications
  for this release are in `luci.patch`. The PPP sources include software
  developed by the University of California, Berkeley and its contributors.
- The Nexelia product mark identifies the project. Its presence does not
  imply vendor or upstream endorsement. Product and company names belong
  to their respective owners. Software is provided without warranty to the
  extent allowed by the respective licenses and applicable law.

## Separate device firmware

**Wave600.** The nine files are identified in `wave600.sha256`. Eight match
the corresponding files we compared with [TP-Link EU 1.1.2](https://www.tp-link.com/pl/support/download/archer-ax50/).
The [PMF1 change](https://github.com/nexelia/NexeliaWRT/commit/4739e1b9dd73e74c5424e19bc4009fd8992bb32b)
affects `ap_ram_gen6_wrx_600_real_phy.bin`. Its SHA-256 in this release is
`c04dc4c750b2b8508c5a7f8d163540da053df26a4d7886c3b4b4e37adfe3fc86`.
The version from the stock comparison has SHA-256
`1e4054dc053101048f85dc8d285f7bddb9ec4a847f6195ec319ed9521c215b7c`.

The [Intel Wave family agreement](https://gitlab.com/prpl-foundation/intel/wave_bin/-/raw/ugw_8.4.2/fw/bin/LICENSE)
and the accompanying `notices/Intel-Wave-Appendix-A.txt` are provided for
reference and contain end-user terms for Intel-based products. Applicability
to these specific files, including the modification, remains unconfirmed.
Where applicable, the vendor terms apply to the vendor software only.
Do not treat the Linux driver license as a license to these files.

**Ethernet PHY.** The xRx500 program `lantiq/xrx500-phy-fw.bin` has SHA-256
`d8269703afd369c28a6aeeb65d2751334e38e2228816eda0bdb11c2475b0df33`.
The original [Lantiq notice](https://gitlab.com/prpl-foundation/intel/ltq_fw_phy_ip/-/raw/178c46f36e398ddc54748c61ddf1d537ddc319d1/LICENSE)
is preserved in the image and in `notices/xrx500-phy-fw.bin.LICENSE`. It
describes distribution of hardware carrying the software. We are seeking
clarification concerning this separate downloadable image.

The public build source package does not bundle either set of device
binaries. Its input hashes and build rules are supplied for authorized use.
For licensing questions, corrections or rights-holder contact, use the
[Nexelia project page](https://nexelia.pl/). Do not post private information
in public issues.
