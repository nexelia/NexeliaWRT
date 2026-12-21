# NexeliaWRT — Wydania / Releases

TP-Link Archer AX50 v1 EU · [Pliki i sumy / Files and checksums](DOWNLOADS.md)

**[Intel-MIPS 7.3.7 RC5 · lokalne RTM / local RTM](RTM.md)** · 20.12.2026

Pełny, podpisany obraz dla zgodnego systemu w banku A udostępniliśmy
21 grudnia 2026 jako wydanie wstępne. Nie używaj fabrycznego panelu TP-Link.
Wciąż czekamy na potwierdzenie praw do dystrybucji Wave600 i Ethernet PHY.

The signed bank-A image was published as a prerelease on 21 December 2026.
Do not use the stock TP-Link UI. Wave600 and Ethernet PHY redistribution
rights remain unconfirmed.

[Nexelia Git](https://git.nexelia.pl/nexelia/NexeliaWRT/releases/tag/ax50-v1-intel-mips-7.3.7-rc5) · [GitHub](https://github.com/nexelia/NexeliaWRT/releases/tag/ax50-v1-intel-mips-7.3.7-rc5) · [Warunki / Notices](https://git.nexelia.pl/nexelia/NexeliaWRT/src/tag/ax50-v1-intel-mips-7.3.7-rc5/release/ax50-rc5/NOTICE.md) · [Źródła i budowanie / Source and build](https://github.com/nexelia/NexeliaWRT/blob/ax50-v1-intel-mips-7.3.7-rc5/release/ax50-rc5/BUILD.md)

## Publiczne wydania testowe / Public test releases

| Etap / Stage | Wydanie / Release | Rola / Purpose |
| --- | --- | --- |
| Alpha 1 | [Pierwsze wydanie / First release](https://github.com/nexelia/NexeliaWRT/releases/tag/next-functions-20261203) | Pierwsza baza rozwoju / Initial development baseline |
| Alpha 2 | [PAE, 03.12.2026](https://github.com/nexelia/NexeliaWRT/releases/tag/nexelia-ax50-20261203-pae) | Drugi etap, akceleracja / Second stage, offload |
| Alpha 3 | [HT20 + PAE, 04.12.2026](https://github.com/nexelia/NexeliaWRT/releases/tag/nexelia-ax50-20261204-ht20) | Trzeci etap, klient HT20 / Third stage, HT20 client |
| **Beta 1** | [Wydanie archiwalne / Previous release](https://github.com/nexelia/NexeliaWRT/releases/tag/nexelia-ax50-20261204-client-relay) | **Testy stabilności / Stability testing** |
| PMF1 | [7.3.7 · sysupgrade](https://github.com/nexelia/NexeliaWRT/releases/tag/ax50-v1-7.3.7-pmf1) | Zgodny bank A / Compatible bank A |
| **Lantiq Beta 2** | [Tylko RAM / RAM only](https://github.com/nexelia/NexeliaWRT/releases/tag/nexelia-ax50-beta2-ram-20261215) | Linux 7.3.7 i 6.18.67 · UART + TFTP |

## Polski

**Beta 2** służy wyłącznie do uruchamiania w RAM przez UART i TFTP.
Nie instaluj plików Beta 2 przez LuCI, sysupgrade, recovery ani panel producenta.
Wybierz [instrukcję dla Beta 2](https://github.com/nexelia/NexeliaWRT/releases/tag/nexelia-ax50-beta2-ram-20261215).
Poniższy opis obrazu zapisywanego w banku A dotyczy starszej **Beta 1**.

Beta 1 pozostaje wydaniem testowym: długotrwała stabilność nie jest jeszcze
potwierdzona. AP 5 GHz nadal może zawiesić router po dołączeniu klienta,
a relayd jest pseudomostem IPv4. Pełny zakres i ograniczenia są w
[opisie trybów](CLIENT-MODES.md) i [liście pozostałych prac](TODO.md).

## English

**Beta 2** is for UART and TFTP RAM boot only. Never install Beta 2 files
through LuCI, sysupgrade, recovery or the manufacturer's web interface.
Use the [Beta 2 instructions](https://github.com/nexelia/NexeliaWRT/releases/tag/nexelia-ax50-beta2-ram-20261215).
The bank A image described below belongs to **Beta 1**.

Beta 1 remains a prerelease. Long-term stability is not established. AP5 still
has a known hang after client association, and relayd is an IPv4 pseudo-bridge.
See [client modes](CLIENT-MODES.md) and [current status](STATUS.en.md) for scope.

## Obraz Beta 1 / Beta 1 image

- Source: `70e23097b167236e1fbb7ce6c1d43a904a80447c`
- File: `NexeliaWRT-AX50v1-EU-client-relay-20261204-sysupgrade.bin`
- SHA256: `0a3218fb910c76fad64af288b6a892725613b5f5e4ae905912c865a7af0bae3f`
- Bank A, Linux 6.12.112; instrukcje PL/EN są w wydaniu / PL/EN instructions are included in the release.
