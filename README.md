<p align="center">
  <img src="docs/nexelia/banner.svg" alt="NexeliaWRT dla TP-Link Archer AX50 v1 EU" width="100%">
</p>

# NexeliaWRT — TP-Link Archer AX50 v1 EU

**[Polski](README.md) · [English](README.en.md)**

**NexeliaWRT** to rozwijany przez Nexelia wariant OpenWrt dla
**TP-Link Archer AX50 v1 EU**. Najważniejszy scenariusz:
**klient Wi-Fi → Internet po Ethernet LAN**, z kontrolą nad systemem,
dostępem root i możliwością dalszej rozbudowy.

Projekt bazuje na [porcie Mateusza „mordesku” Przybylskiego](https://github.com/mordesku/openwrt-tp-link-ax50)
i pracy społeczności [OpenWrt](https://openwrt.org/). NexeliaWRT jest niezależnym
wariantem rozwojowym; nasze poprawki przekazujemy również do portu źródłowego.

**Status: wydanie testowe.** Podstawowe testy na AX50 przeszły, ale pełna
sprawność wszystkich funkcji i długotrwała stabilność nie są jeszcze potwierdzone.

**[Pobierz aktualny obraz testowy z HT20 i PAE](https://github.com/nexelia/NexeliaWRT/releases/tag/nexelia-ax50-20261204-ht20)**
· [Testy HT20](docs/nexelia/HT20-VALIDATION.md)
· [Wyniki testów](docs/ax50/next-functions-validation.md)
· [Instalacja](docs/nexelia/INSTALLATION.md)
· [Plan prac](docs/nexelia/ROADMAP.md)
· [Pełna lista zadań](docs/nexelia/TODO.md)
· [Wydajność i akceleracja](docs/nexelia/PERFORMANCE.md)

## Co już działa

| Obszar | Potwierdzony zakres |
| --- | --- |
| Klient Wi-Fi 2,4 i 5 GHz | WPA2 oraz WPA3 SAE/H2E z PMF; DHCP, NAT i rzeczywisty HTTPS z laptopa po kablu |
| Adresy MAC | Wi-Fi z fabrycznego CIS, Ethernet z zachowanych danych producenta |
| Akceleracja routingu/NAT | Na obrazie HT20/PAE: TCP/UDP przez PAE, rzeczywiste trafienia i sprzątanie sesji; dalsze testy stabilności w toku |
| Odzyskiwanie połączenia | Usługa kontroli lokalnej bramy; kontrolowany test ponownego zestawienia połączenia |
| Temperatury | Odczyty SoC i radia przez hwmon/RPC/LuCI |
| USB | Huawei HiLink wykrywany jako CDC Ethernet, DHCP i dostęp do modemu |
| Obsługa systemu | Diody, podpisane lokalne repozytorium APK, polskie tłumaczenia LuCI |
| Aktualizacja | Własny aktualizator banku A, kontrola obrazu i odczyt SHA256 po zapisie; bank B zachowany |

Wydanie **nexelia-ax50-20261204-ht20** zawiera obraz sprawdzony na naszym
routerze, sumy SHA256, pliki aktualizatora oraz instrukcje PL/EN.
To aktualizacja dla zgodnego portu OpenWrt działającego w banku A;
nie jest plikiem do panelu fabrycznego TP-Link. Świeża instalacja nie zawiera
naszych ustawień Wi-Fi ani haseł — klienta i opcje offloadu konfiguruje użytkownik.

Aktualny obraz korzysta z **Linux 6.12.112**. Testy dotyczą łącznego obrazu;
poszczególne gałęzie PR nie były osobno wgrywane. Szczegóły i granice testów
opisuje [raport sprzętowy](docs/ax50/next-functions-validation.md).

## Co wymaga dopracowania

- **HT20 działa na obu pasmach**, z MCS do 144,4 Mb/s; HT40/VHT/HE i analiza agregacji pozostają do dopracowania.
- **AP 5 GHz** — wcześniejszy eksperyment utracił dostęp do routera; przyczyna otwarta.
- Fizyczny zanik i powrót nadrzędnego AP, wiele VAP/SSID, wszystkie porty i VLAN-y.
- IPv6 uplinku i delegacja prefiksu; transmisja komórkowa LTE na rzeczywistej SIM.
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

## Autorzy i licencja

NexeliaWRT: **[Nexelia](https://github.com/nexelia)** i współtwórcy.
Port sprzętowy AX50 i rozwój sterowników: **Mateusz „mordesku” Przybylski**.
System bazowy i ekosystem: **OpenWrt oraz autorzy poszczególnych pakietów**.

Zachowujemy historię, autorstwo i licencje źródeł. Podstawowe warunki projektu
OpenWrt określa [COPYING](COPYING); pozostałe licencje są w [LICENSES](LICENSES)
i źródłach pakietów.
