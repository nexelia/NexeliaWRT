# Nexelia AX50 / Linux 7.3.7 - experimental firmware

## Aktualny stan - 2026-12-09

Pełny NexeliaWRT7.3.7 został zbudowany i zainstalowany w bankuA TP-Link Archer AX50v1. Start z flasha oraz SSH z zachowaną tożsamością zostały potwierdzone. BankB pozostaje fabryczny, zweryfikowany sumami przed i po instalacji. Działają cztery VPE, watchdog procd, klient WPA3/SAE5GHz, Ethernet, modem Huawei HiLink, LuCI i statystyki. Oba pasma klienta przeszły wcześniej krótkie testy w RAM.

To nadal wersja eksperymentalna. Nie potwierdzono pełnej przepustowości ani długiej stabilności wszystkich funkcji. Pomiary i zakres testów: [WIFI-PERFORMANCE-20261209.md](WIFI-PERFORMANCE-20261209.md). Poprawki WMM i nowe narzędzia diagnostyczne przeszły kompilację i krótkie próby jako moduły/pakiet w RAM; pełny nowy obraz został zbudowany, zweryfikowany i zainstalowany w bankuA. Sumy obu częściA oraz niezmieniony bankB potwierdzono po restarcie.

## Current status - 2026-12-09

A complete NexeliaWRT7.3.7 image was built and installed in bankA of the TP-Link Archer AX50v1. Flash boot and pinned SSH identity were verified; factory bankB hashes remain unchanged. Four VPEs, procd watchdog, WPA3/SAE5GHz client, Ethernet, Huawei HiLink USB, LuCI and system statistics passed short checks. Both client bands also passed earlier RAM checks.

This remains experimental: full throughput and long-term stability of all modes are unproven. See [performance results](WIFI-PERFORMANCE-20261209.md). WMM fixes and aggregation diagnostics were compiled and tested temporarily; a complete image containing those newer changes has now been built, verified and installed in bankA. Both A payload hashes and unchanged bankB were confirmed after reboot.

## Historical source-preparation notes - 2026-12-05

The following text describes the earlier migration stage, before the hardware boot and installation above.


## PL

Cel: kompletny firmware NexeliaWRT dla TP-Link Archer AX50 v1 EU na najnowszym
OpenWrt, stabilnym Linuksie7.x i LuCI, z zachowaniem funkcji Beta1.
Nie powstał jeszcze obraz do instalacji i nie wykonano wdrożenia7.x.

Stan 2026-12-05:
- Sprawdzono398 łat kolejno z zerowym fuzz; dodano następnie poprawkę303 dla pomocnika CFI. Aktywny stos ma399 łat.
- Przeniesiono integracje Wi-Fi, obsługę rdzeni/VMB i GIC, domeny IRQ,
  timery, MTD/partycje, MAP-E/FMR, filtr BPDU i synchronizację LED.
- Defconfig OpenWrt dla AX50/Linux7.3.7 przechodzi; wybrane LuCI i język polski.
- LuCI13c437d7501db0f35bd659294271a72b0b2d630f jest nadal aktualnym master.
- Buduje się oficjalny zestaw narzędzi OpenWrt z GCC15.3/binutils2.46.
- Diagnostyczna kompilacja starszym GCC14 wykryła usunięte API IRQ/timera
  i nowy typ64bit rejestru startowego; poprawiono wykryte miejsca.
  Próba ta ma niepełny starszy stos łat i nie jest obrazem do instalacji.

Nie należy utożsamiać przygotowania źródeł ze zbudowaniem firmware.
Następne etapy: pełna kompilacja, naprawy API sterowników i pakietów,
kontrola obrazu/banków i test sprzętowy. Działająca Beta1 pozostaje na routerze.

## EN

Work in progress toward complete NexeliaWRT for TP-Link Archer AX50 v1 EU
on current OpenWrt, Linux7.3.7 and current LuCI. No installable7.x image or
deployment exists yet. The398-patch stack passed sequential preparation with
zero fuzz; the additional CFI helper fix303 brings the active stack to399. This validates source preparation only, not compilation or boot.

GRX500 SMP/VMB was adapted to upstream cluster_boot_config; IRQ domains,
timer helpers and reset-vector log types were updated. The current netifd
MAC allocator is retained in Wave600 integration. MTD, partition nodes,
MAP-E/FMR, BPDU filtering and netdev LED locking were rebased.

The final GCC15.3 OpenWrt toolchain is building. An explicitly incomplete
diagnostic GCC14 build is being used to find platform API errors earlier;
its output must never be packaged or flashed.

## Scope and evidence

See KERNEL-7.3-SEQUENTIAL-AUDIT.json (current strict sequence),
KERNEL-7.3-CONTEXT-REBASE.json (earlier context changes),
KERNEL-7.3-UPSTREAM-ANCESTRY.json and KERNEL-7.3-RETIRED-BACKPORTS.json
(upstream inclusion evidence), KERNEL-7.3-GRX-SMP.md and
KERNEL-7.3-API-UPDATES.json. The old independent audit is historical.

KERNEL-7.3-NATIVE-BASELINE.json records source choices for AX50: keep
upstream socket diagnostics, compressed symbols and DMA-BUF implementations
instead of old OpenWrt size/module-splitting hacks. Unrelated display,
MediaTek PCS, Realtek PCI LED naming and Etron SPI-NAND patches are archived
outside the active stack. No hardware functionality is removed by those
device-specific exclusions. Optional DMA-BUF module-package compatibility
still requires review before publishing extra kernel-module repositories.

Source hardware support derives from Mateusz's AX50 port, Nexelia Beta1 and
upstream/vendor authors. Existing copyright headers remain. This is not a
clean-room driver implementation or an officially accepted OpenWrt port.
The public experimental branch uses complete snapshot history. Native WSL
branches retain official-upstream ancestry for future rebasing; do not send
snapshot history as an upstream pull request series.

## Image build integration

The normal image build now emits the A-only format required by the deployed
sysupgrade checker, with standard OpenWrt metadata appended. The packer
checks the uImage header/payload CRCs, platform/load addresses, squashfs
length and volume-size limits. Corruption/reproducibility checks passed.
The existing Beta1 payload packed by the new code passed sysupgrade -T on
the router, with no flash operation. This is format validation, not a Linux7
boot test. Version branding identifies NexeliaWRT and Archer AX50 v1 EU.

Official OpenWrt base was updated to60c7bca644dd0c7b74f3667f628f5598ee99c617
on2026-12-05; those three additional upstream commits affect Realtek boards.
UART accepted an executed marker and uname command in both directions;
the live router still runs6.12.112. BankB and the laptop Wi-Fi are preserved.

## 2026-12-05 compilation milestone

PL: Wszystkie400 aktywnych łat przechodzą kolejno z zerowym fuzz.
Diagnostyczna kompilacja pełnego jądra i modułów GCC14.3 zakończyła się
exit0, w tym Wave600, GRX500 datapath/DSA oraz tagger. Naprawiono również
NAPI, callbacki cfg80211, phylink, reset GPIO, limity stosu AP recovery,
NVMEM i odświeżanie nazw reserved-memory. To nadal nie test startu routera.
Zestaw narzędzi OpenWrt GCC15.3 jest gotowy. Następny etap: pełny obraz
OpenWrt z pakietami i tym zestawem narzędzi, potem weryfikacja i wdrożenie.

EN: All400 active patches pass strict sequential preparation. The complete
configured kernel and modules, including Wave600 and GRX500 datapath/DSA,
compiled with exit0 using the diagnostic GCC14.3 toolchain. This is not a
boot or firmware-image test. The normal OpenWrt GCC15.3 toolchain is now
ready for the full firmware build. See KERNEL-7.3-COMPILE-VALIDATION.json.
