# NexeliaWRT · Archer AX50 v1 EU

[Stan RC5 / RC5 status](RTM.md) · [Historia wydań / Release history](RELEASES.md) · [SHA-256 · 56 plików / files](SHA256SUMS.archive)

**Intel-MIPS 7.3.7 RC5** jest lokalnym wydaniem RTM. Jego publiczny plik
czeka na weryfikację praw do dystrybucji i przygotowanie kompletu źródeł.
Żaden obraz z poniższej listy nie jest RC5 ani aktualizacją do panelu TP-Link.

**Intel-MIPS 7.3.7 RC5** is our local RTM build. Public distribution is pending
licensing checks and preparation of the corresponding sources. None of the
images below is RC5 or suitable for upload through the TP-Link web interface.

## Jak pobrać / How to download

Otwórz wydanie w pierwszej kolumnie i wybierz podaną nazwę w sekcji **Assets**.
Archiwa **Source code** zawierają kod. Załączniki poszczególnych wydań
są przechowywane na GitHubie. W obu repozytoriach znajdziesz ten sam spis.
Przed użyciem przeczytaj ograniczenia danego wydania i sprawdź SHA-256.

Open the release in the first column and select the listed file under **Assets**.
The **Source code** archives contain source files. GitHub hosts the assets.
Both repositories carry this index. Read the release notes and verify the
SHA-256 checksum before use.

**RAM** — Lantiq Beta 2, tylko UART i TFTP. **Nie zapisuj do flash.**
Boot via UART and TFTP only. **Do not flash.**

**A** — pełne obrazy aktualizacyjne do zgodnego systemu w banku A.
Sprawdź wymagany format dla danej wersji. Full upgrade images for a
compatible bank-A system. Check the required format for each version.

| Wydanie / Release | Tryb / Mode | Plik / File | Bajty / Bytes |
| --- | --- | --- | ---: |
| [Beta 2](https://github.com/nexelia/NexeliaWRT/releases/tag/nexelia-ax50-beta2-ram-20261215) | RAM | `NexeliaWRT-AX50-v1-EU-6.18.67-RAM.uImage` | 34 427 019 |
| [Beta 2](https://github.com/nexelia/NexeliaWRT/releases/tag/nexelia-ax50-beta2-ram-20261215) | RAM | `NexeliaWRT-AX50-v1-EU-7.3.7-RAM.uImage` | 34 825 419 |
| [PMF1](https://github.com/nexelia/NexeliaWRT/releases/tag/ax50-v1-7.3.7-pmf1) | A | `NexeliaWRT-AX50v1-7.3.7-pmf1-sysupgrade.bin` | 10 731 821 |
| [Beta 1](https://github.com/nexelia/NexeliaWRT/releases/tag/nexelia-ax50-20261204-client-relay) | A | `NexeliaWRT-AX50v1-EU-client-relay-20261204-sysupgrade.bin` | 18 309 370 |
| [Alpha 3](https://github.com/nexelia/NexeliaWRT/releases/tag/nexelia-ax50-20261204-ht20) | A | `ax50-a-sysupgrade.bin` | 18 309 370 |
| [Alpha 2](https://github.com/nexelia/NexeliaWRT/releases/tag/nexelia-ax50-20261203-pae) | A | `ax50-a-sysupgrade.bin` | 18 299 130 |
| [Alpha 1](https://github.com/nexelia/NexeliaWRT/releases/tag/next-functions-20261203) | A | `ax50-a-sysupgrade.bin` | 18 299 131 |

W grudniu 2026 pobraliśmy ponownie wszystkie 56 załączników sześciu wydań.
Ich rozmiary i sumy SHA-256 odpowiadały metadanym wydań na GitHubie.
W [spisie sum](SHA256SUMS.archive) przed nazwą pliku widnieje tag wydania,
bo różne wersje używają tej samej nazwy. Weryfikacja dotyczy integralności
plików. Zgodność z konkretnym urządzeniem wymaga osobnego sprawdzenia.

In December 2026 we downloaded all 56 assets from the six releases.
All sizes and SHA-256 checksums matched the GitHub release metadata.
The [checksum list](SHA256SUMS.archive) prefixes each name with its release
tag because filenames can repeat. File integrity and device compatibility
must be checked separately.
