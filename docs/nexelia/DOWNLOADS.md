# NexeliaWRT · Archer AX50 v1 EU

[Stan RC5 / RC5 status](RTM.md) · [Historia wydań / Release history](RELEASES.md) · [Archiwum / Archive · SHA-256 · 56](SHA256SUMS.archive)

[Pierwsza instalacja / First installation](FIRST-INSTALL.md) · [Sprawdź plik offline / Check a local file](ax50-check.html)

Pobierz plik HTML i otwórz go lokalnie. Dla RC5 sprawdza też podpis listy
sum. Podpis w samym obrazie należy potwierdzić przy aktualizacji.

Download the HTML file and open it locally. For RC5 it also verifies the
signed checksum list. Check the embedded image signature during the upgrade.

## Intel-MIPS 7.3.7 RC5 · lokalne RTM / local RTM

**Wyłącznie dla zgodnej instalacji w banku A na Archer AX50 v1 EU.**
Nie używaj panelu fabrycznego TP-Link. Wciąż czekamy na potwierdzenie praw
do dystrybucji zmienionego firmware Wave600 i Ethernet PHY. Przed pobraniem
przeczytaj [informację o licencjach](https://git.nexelia.pl/nexelia/NexeliaWRT/src/tag/ax50-v1-intel-mips-7.3.7-rc5/release/ax50-rc5/NOTICE.md).

**Compatible Archer AX50 v1 EU bank-A installations only.** Never upload
through a TP-Link stock UI. Permission to distribute the modified Wave600
and Ethernet PHY firmware remains unconfirmed. Read [the notices](https://github.com/nexelia/NexeliaWRT/blob/ax50-v1-intel-mips-7.3.7-rc5/release/ax50-rc5/NOTICE.md)
before downloading.

| Serwer / Host | Wydanie / Release | Źródła i kontrola / Source and verification |
| --- | --- | --- |
| Nexelia Git | [RC5 · 13 plików / files](https://git.nexelia.pl/nexelia/NexeliaWRT/releases/tag/ax50-v1-intel-mips-7.3.7-rc5) | [BUILD.md](https://git.nexelia.pl/nexelia/NexeliaWRT/src/tag/ax50-v1-intel-mips-7.3.7-rc5/release/ax50-rc5/BUILD.md) |
| GitHub | [RC5 · 13 plików / files](https://github.com/nexelia/NexeliaWRT/releases/tag/ax50-v1-intel-mips-7.3.7-rc5) | [BUILD.md](https://github.com/nexelia/NexeliaWRT/blob/ax50-v1-intel-mips-7.3.7-rc5/release/ax50-rc5/BUILD.md) |

**`AX50-v1-intel-mips-7.3.7-rc5-sysupgrade.bin`** · 10 005 314 B

SHA-256 `27f479c52c7afe6130eeea475f341d044f95d8611a199fc1cc643c03b53a916c`

Wybierz dokładnie powyższy plik w załącznikach wydania. Sprawdź podpis
obrazu i podpis `SHA256SUMS.sig` dla listy `SHA256SUMS`. Identyfikator
zaufanego klucza usign to `cccb68627c66a05a`. Wydanie zawiera również
archiwa źródeł, wykaz 172 pakietów, klucz publiczny i teksty licencji.

Select the exact filename above under release assets. Verify the embedded
image signature and the signed checksum list using the trusted usign key
`cccb68627c66a05a`. Both servers provide the same 13 files, including
the source archives, package list, public key and license notices.

## Automatyczne obrazy RAM / Automated RAM builds

**[Historia i pobieranie / Build history and downloads](https://git.nexelia.pl/nexelia/NexeliaWRT/builds/)** · [JSON](https://git.nexelia.pl/nexelia/NexeliaWRT/builds/status.json)

Po każdym pushu serwer kolejkuje nowy commit na końcu gałęzi. Ten sam
commit na kilku gałęziach korzysta ze wspólnego wyniku. Przycisk na górze
strony pobiera ostatni poprawny obraz z `nexelia-wrt`. W historii wybierz
gałąź lub commit i rozwiń **Pliki i źródła**, aby pobrać `SHA256SUMS`,
konfigurację, listę pakietów i źródła z tej samej kompilacji.

**Tylko do testów w RAM na AX50 v1 EU.** Kontrola plików nie potwierdza
rozruchu na sprzęcie. Brak firmware Wave600 i Ethernet PHY może uniemożliwić
pracę Wi-Fi i Ethernetu. Nie używaj panelu TP-Link ani `sysupgrade`.

After each push, the server queues the new branch tip. Multiple branches
pointing to the same commit share one result. The main download button
serves the last successful `nexelia-wrt` build. Filter the history by branch
or commit and expand **Pliki i źródła** for the matching `SHA256SUMS`,
build configuration, package manifest and sources.

**For RAM testing on the AX50 v1 EU only.** File checks do not confirm a
successful boot on hardware. Wi-Fi and Ethernet may be unavailable because
Wave600 and Ethernet PHY firmware are omitted. Never use the TP-Link web UI
or `sysupgrade` for these images.

## Sześć wcześniejszych wydań / Six earlier releases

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
