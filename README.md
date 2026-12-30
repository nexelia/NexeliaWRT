<p align="center">
  <img src="docs/nexelia/banner.png" alt="NexeliaWRT dla TP-Link Archer AX50 v1 EU" width="100%">
</p>

# NexeliaWRT — TP-Link Archer AX50 v1 EU

**[Polski](README.md) · [English](README.en.md)**

**NexeliaWRT** to rozwijany przez Nexelia wariant OpenWrt dla
**TP-Link Archer AX50 v1 EU**. Najważniejszy scenariusz:
**klient Wi-Fi → Internet po Ethernet LAN**, z kontrolą nad systemem,
dostępem root i możliwością dalszej rozbudowy.

Projekt bazuje na [porcie Mateusza „mordesku” Przybylskiego](https://github.com/mordesku/openwrt-tp-link-ax50)
i pracy społeczności [OpenWrt](https://openwrt.org/). NexeliaWRT jest niezależnym
wariantem rozwojowym. Nasze poprawki przekazujemy również do portu źródłowego.

## Najnowszy zestaw: RTM.08 + OWC.04 / instalator 0.2.1

**[Pobierz instalator Windows/Debian i obrazy](https://nexelia.pl/index.php?threads/nexeliawrt-rtm-08-instalator-ax50-dla-windows-i-debiana-por%C3%B3wnanie-z-owc-04.54/)** · **[Nexelia Git](https://git.nexelia.pl/nexelia/NexeliaWRT/releases/tag/ax50-rtm08-owc04-20261226)** · **[GitHub](https://github.com/nexelia/NexeliaWRT/releases/tag/ax50-rtm08-owc04-20261226)**

Wyłącznie **Archer AX50 v1 EU**. NexeliaWRT RTM.08: Intel-MIPS / Linux 7.3.7,
panel Orbit i podpisane aktualizacje online. OWC.04: eksperymentalny port
Lantiq / Linux 6.18.67 ze standardowym LuCI; to nie jest oficjalne wydanie OpenWrt.
Instalator pobiera tylko wybrany fullimage i zapisuje nieaktywny bank.
Do późniejszej aktualizacji użyj panelu lub właściwego podpisanego sysupgrade.

[Porównanie i rzeczywiste zrzuty](publication/rtm08/COMPARISON.md) ·
[Instrukcja](installer/README.md) · [Testy i ograniczenia](publication/rtm08/TESTS.md) ·
[Źródła](publication/rtm08/SOURCE.md) · [Licencje i odrębne bloby](publication/rtm08/NOTICE.md).
RTM.08 działa po OTA na naszym AX50. Pierwsze wgranie nowych kontenerów aplikacją
0.2.1 oraz pełny rozruch OWC.04 wymagają próby sprzętowej.

## Zobacz działający router i dołącz do testów

![Panel NexeliaWRT na fizycznym Archer AX50 v1 EU](publication/rtm08/site/img/nexelia-rtm08-overview-ax50-20261227.jpg)

Powyżej rzeczywisty RTM.08 na naszym AX50, z odczytami urządzenia.
[Forum i pobieranie](https://nexelia.pl/index.php?threads/54/) ·
[Zgłoś wynik testu](https://github.com/nexelia/NexeliaWRT/issues/new?template=firmware-test.yml) ·
[Materiały PL/EN dla społeczności](publication/community/README.md).

**W przygotowaniu:** cztery warianty na Linux 7.3.11 — Intel-MIPS i Lantiq,
każdy jako NexeliaWRT lub OWC. Planujemy migrację obecnych użytkowników
przez aktualizator, z kontrolą zgodności. To nie jest jeszcze gotowe wydanie;
aktualne pliki i zakres testów znajdują się w sekcji pobierania powyżej.

## Intel-MIPS 7.3.7 · RC5 przyjęte jako lokalne RTM

20 grudnia przyjęliśmy **`2026.12.19-rc5`** do codziennej pracy na naszym
AX50 v1 EU w banku A. Zebraliśmy 425 pomiarów w dwóch seriach.

**[Pełny RC5 w Nexelia Git](https://git.nexelia.pl/nexelia/NexeliaWRT/releases/tag/ax50-v1-intel-mips-7.3.7-rc5) · [Wydanie na GitHubie](https://github.com/nexelia/NexeliaWRT/releases/tag/ax50-v1-intel-mips-7.3.7-rc5)**

Podpisany obraz ma 10 005 314 B. Jest przeznaczony dla zgodnego systemu
w banku A. **Nie wgrywaj go przez fabryczny panel TP-Link.** Wciąż czekamy
na potwierdzenie praw do dystrybucji Wave600 i Ethernet PHY. Przed pobraniem
sprawdź [informację o licencjach](https://git.nexelia.pl/nexelia/NexeliaWRT/src/tag/ax50-v1-intel-mips-7.3.7-rc5/release/ax50-rc5/NOTICE.md).

[Wyniki i ograniczenia RC5](docs/nexelia/RTM.md) · [Pliki i sumy](docs/nexelia/DOWNLOADS.md) · [Budowanie z tagu Intel-MIPS](https://github.com/nexelia/NexeliaWRT/blob/ax50-v1-intel-mips-7.3.7-rc5/release/ax50-rc5/BUILD.md)

[Pierwsza instalacja i wyniki prób](docs/nexelia/FIRST-INSTALL.md) · [Sprawdź plik offline](docs/nexelia/ax50-check.html) — pobierz plik HTML i otwórz go w przeglądarce.

## Publiczne obrazy do testów

**[Automatyczne kompilacje do RAM w Nexelia Git](https://git.nexelia.pl/nexelia/NexeliaWRT/builds/)** są dostępne bez logowania.
Wybierz gałąź lub commit, pobierz obraz i sprawdź jego sumę SHA-256.
Te kompilacje nie zawierają firmware Wave600 i Ethernet PHY, więc Wi-Fi
i porty Ethernet mogą nie działać. **Nie zapisuj obrazu RAM do pamięci flash.**

**[Lantiq Beta 2 do testów w RAM](https://github.com/nexelia/NexeliaWRT/releases/tag/nexelia-ax50-beta2-ram-20261215)** obejmuje Linux 7.3.7 i 6.18.67.
Uruchamiaj te obrazy wyłącznie przez UART i TFTP. **Nie zapisuj ich do pamięci flash.**
W [opisie wydania](https://github.com/nexelia/NexeliaWRT/releases/tag/nexelia-ax50-beta2-ram-20261215) znajdziesz instrukcje i wyniki testów na AX50 v1 EU.

[Kod w Nexelia Git](https://git.nexelia.pl/nexelia/NexeliaWRT) · [GitHub](https://github.com/nexelia/NexeliaWRT)
· [Historia wydań](docs/nexelia/RELEASES.md)
· [Tryby klienta i WAN/LAN](docs/nexelia/CLIENT-MODES.md)
· [HT40/VHT80/HE](docs/nexelia/STA-WIDE-CHANNELS.md)
· [Testy HT20](docs/nexelia/HT20-VALIDATION.md)
· [Wyniki testów](docs/ax50/next-functions-validation.md)
· [Instalacja](docs/nexelia/INSTALLATION.md)
· [Plan prac](docs/nexelia/ROADMAP.md)
· [Pełna lista zadań](docs/nexelia/TODO.md)
· [Wydajność i akceleracja](docs/nexelia/PERFORMANCE.md)

## Co sprawdziliśmy we wcześniejszych wydaniach

| Obszar | Potwierdzony zakres |
| --- | --- |
| Klient Wi-Fi 2,4 i 5 GHz | WPA2 oraz WPA3 SAE/H2E z PMF; DHCP, NAT i rzeczywisty HTTPS z laptopa po kablu |
| Klient bez NAT | Relayd IPv4, DHCP od routera nadrzędnego; oba pasma, brak SNAT, potwierdzenie, automatyczny powrót i restart sprawdzone |
| Porty Ethernet | LAN1–4 oraz opcjonalny WAN jako piąty LAN: 1 Gb/s, DHCP, SSH i HTTPS |
| Adresy MAC | Wi-Fi z fabrycznego CIS, Ethernet z zachowanych danych producenta |
| Akceleracja routingu/NAT | Na obrazie HT20/PAE: TCP/UDP przez PAE, rzeczywiste trafienia i sprzątanie sesji; dalsze testy stabilności w toku |
| Odzyskiwanie połączenia | Usługa kontroli lokalnej bramy; kontrolowany test ponownego zestawienia połączenia |
| Temperatury | Odczyty SoC i radia przez hwmon/RPC/LuCI |
| USB | Huawei HiLink CDC Ethernet, DHCP i rzeczywista transmisja Internetu z aktywną SIM |
| Obsługa systemu | Diody, podpisane lokalne repozytorium APK, polskie tłumaczenia LuCI |
| Aktualizacja | Własny aktualizator banku A, kontrola obrazu i odczyt SHA256 po zapisie; bank B zachowany |

Wydanie **nexelia-ax50-20261204-client-relay** zawiera obraz sprawdzony na naszym
routerze, sumy SHA256, manifest oraz instrukcje PL/EN.
To aktualizacja dla zgodnego portu OpenWrt działającego w banku A;
nie jest plikiem do panelu fabrycznego TP-Link. Świeża instalacja nie zawiera
naszych ustawień Wi-Fi ani haseł — klienta i opcje offloadu konfiguruje użytkownik.

Obraz Beta 1 korzysta z **Linux 6.12.112**. Testy dotyczą łącznego obrazu;
poszczególne gałęzie PR nie były osobno wgrywane. Szczegóły i granice testów
opisuje [raport sprzętowy](docs/ax50/next-functions-validation.md).

## Co wymaga dopracowania

- HT40/VHT80/HE przekazują dane; wydajność i agregacja wymagają dalszej pracy. HE nie był szybszy od VHT w lokalnym teście.
- **AP 5 GHz** — po dołączeniu klienta może zaniknąć zarządzanie także po kablu; przyczyna otwarta.
- Fizyczny zanik i powrót nadrzędnego AP, wiele VAP/SSID, WAN jako uplink oraz VLAN-y i transfer port–port.
- IPv6 uplinku i delegacja prefiksu. Relayd jest pseudomostem IPv4, bez pełnego WDS, IPv6 i failover LTE klientów.
- Pozostałe tryby modemów oraz nośniki USB wymagają dalszych testów.
- Serial SysRq, reset/odtwarzanie konfiguracji i testy długiej stabilności.
- **NUT/UPS przez USB** oraz dodatki Nexelia — planowane, jeszcze niewdrożone.

## Instalacja i rozwój

Plik `ax50-a-sysupgrade.bin` wymaga naszego handlera `ax50-a-v1`.
Pełny `fullimage` jest innym formatem. Przed instalacją przeczytaj
[instrukcję NexeliaWRT](docs/nexelia/INSTALLATION.md) i
[dokumentację aktualizatora](docs/ax50/bank-a-sysupgrade.md).

Źródła firmware pozostają w standardowej strukturze OpenWrt. Główna gałąź
`nexelia-wrt` zawiera połączone poprawki i dokumentację; gałęzie `ax50-*` służą
do przeglądu zmian z autorem portu. Wydanie testowe wskazuje dokładny commit
źródeł i ABI — późniejsze zmiany prezentacji repozytorium nie zmieniają już
opublikowanych plików firmware.

- [Rozwój i przygotowanie kompilacji](docs/nexelia/DEVELOPMENT.md)
- [Zmiany przekazywane do portu źródłowego](docs/nexelia/UPSTREAM.md)
- [Oryginalny README OpenWrt](docs/ax50/OPENWRT_README.md)

## Jak wesprzeć projekt

W nowych kompilacjach z tej gałęzi odnośniki do kodu i wsparcia znajdziesz
w **LuCI → Status → NexeliaWRT**. Strona działa lokalnie i otwiera zewnętrzne
serwisy dopiero po kliknięciu. Wydane wcześniej obrazy pozostają bez zmian.

Masz AX50? [Opisz wynik testu](https://github.com/nexelia/NexeliaWRT/issues)
i podaj wersję sprzętu oraz użyty obraz. Usuń z opisu hasła i inne prywatne dane.

Jeśli NexeliaWRT Ci się przydaje, możesz [postawić kawę Nexelii](https://buycoffee.to/nexelia)
lub [wesprzeć projekt OpenWrt](https://openwrt.org/donate).

## Autorzy i licencja

NexeliaWRT: **[Nexelia](https://github.com/nexelia)** i współtwórcy.
Port sprzętowy AX50 i rozwój sterowników: **Mateusz „mordesku” Przybylski**.
System bazowy i ekosystem: **OpenWrt oraz autorzy poszczególnych pakietów**.

Zachowujemy historię, autorstwo i licencje źródeł. Podstawowe warunki projektu
OpenWrt określa [COPYING](COPYING); pozostałe licencje są w [LICENSES](LICENSES)
i źródłach pakietów.
