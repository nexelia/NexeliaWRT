# NexeliaWRT 7.3.7 · Intel-MIPS · Archer AX50 v1 EU

[Pliki do pobrania / Downloads](DOWNLOADS.md) · [Archiwum / Archive](RELEASES.md)

## Polski

**20 grudnia 2026 przyjęliśmy RC5 jako lokalne RTM** na jednym AX50 v1 EU.
Router nadal zgłasza `2026.12.19-rc5`. Decyzja dotyczy dokładnie tego
podpisanego obrazu, który przeszedł testy w banku A. Nie wymaga ponownego
wgrywania firmware.

Sprawdziliśmy układ z klientem Wi-Fi 5 GHz z SAE, punktem dostępowym
2,4 GHz, relayd, DirectConnect i urządzeniami podłączonymi do LAN.
W dwóch seriach z 19 i 20 grudnia, obejmujących łącznie 35 godz. 15 min,
router, DirectConnect, LuCI i lokalna usługa w LAN przeszły
wszystkie 425 kontroli. Najwyższy odczyt temperatury wyniósł 72 °C.
Podczas obserwacji nie stwierdziliśmy restartu routera ani resetu radia.

Pomiędzy seriami była przerwa w pomiarach. Na obu sprawdzanych trasach
odnotowaliśmy pięć przekroczeń czasu odpowiedzi DNS. Cztery razy pominięto
przez to próbę HTTPS. Pierwsza seria nie spełniła pełnego kryterium
dostępu do internetu. Nadal obserwujemy DHCP i liczniki
utraconych pakietów. Nie sprawdziliśmy jeszcze fizycznego zaniku i powrotu
sieci nadrzędnej ani zachowania innych urządzeń.

### Dostępność i instalacja

- **RC5** ma 10 005 314 bajtów. Odczyt jądra i systemu plików z banku A
  zgadza się z zawartością podpisanego obrazu.
- [Nexelia Git](https://git.nexelia.pl/nexelia/NexeliaWRT/releases/tag/ax50-v1-intel-mips-7.3.7-rc5) i [GitHub](https://github.com/nexelia/NexeliaWRT/releases/tag/ax50-v1-intel-mips-7.3.7-rc5) udostępniają pełny obraz, oba podpisy,
  172 wpisy manifestu oraz archiwa źródeł i narzędzi. Kompilację odtwarza
  [osobny tag Intel-MIPS](https://github.com/nexelia/NexeliaWRT/blob/ax50-v1-intel-mips-7.3.7-rc5/release/ax50-rc5/BUILD.md) z odpowiednimi plikami urządzenia i kluczami.
  Odtworzyliśmy identyczny obraz z oryginalnymi kluczami. Przed pobraniem
  sprawdź [warunki dotyczące komponentów](https://git.nexelia.pl/nexelia/NexeliaWRT/src/tag/ax50-v1-intel-mips-7.3.7-rc5/release/ax50-rc5/NOTICE.md). Czekamy na potwierdzenie
  praw do dystrybucji firmware Wave600 i Ethernet PHY.
- Dostępna publicznie **Beta 2** to osobna wersja Lantiq do testów w RAM.
  **Nie zapisuj jej do pamięci flash.** RC2 był wcześniejszym kandydatem.
- W [emulowanym panelu TP-Link](FIRST-INSTALL.md) 1.1.2 obraz RC5
  został odrzucony przy kontroli długości. Po uruchomieniu z B zaakceptowany
  obraz producenta zastąpił A w emulatorze. Na sprzęcie nie podjęto tej próby.
  RC3 w zgodnym A przyjęło RC5 w osobnym teście wirtualnym.

## English

**On 20 December 2026 we accepted RC5 as our local RTM build** for one
AX50 v1 EU. The running image still reports `2026.12.19-rc5`. The decision
applies to the same signed image tested in bank A. No reflash is required.

We tested a 5 GHz SAE uplink, a 2.4 GHz access point, relayd, DirectConnect
and wired clients. Across two observation windows on 19–20 December
totalling 35 hours 15 minutes, all 425 checks of the router, DirectConnect,
LuCI and a local LAN service passed. The peak reading was 72 °C. We observed
no router reboot or radio reset. There was a gap between the two runs.

Five DNS timeouts occurred on both paths. Four HTTPS checks were skipped
as a result. The first run failed the full Internet access criterion.
DHCP and receive drop counters remain under observation. A physical Wi-Fi uplink outage
and recovery, as well as other units, still need testing.

### Availability and installation

- **RC5** is 10,005,314 bytes. The kernel and root filesystem read back
  from bank A match the signed image.
- [Nexelia Git](https://git.nexelia.pl/nexelia/NexeliaWRT/releases/tag/ax50-v1-intel-mips-7.3.7-rc5) and [GitHub](https://github.com/nexelia/NexeliaWRT/releases/tag/ax50-v1-intel-mips-7.3.7-rc5) carry the full image, both
  signatures, the 172-package manifest and source archives. Use the
  [dedicated Intel-MIPS tag](https://github.com/nexelia/NexeliaWRT/blob/ax50-v1-intel-mips-7.3.7-rc5/release/ax50-rc5/BUILD.md) with the required device firmware.
  The original keys reproduced an identical signed image. Redistribution
  rights for the Wave600 and Ethernet PHY programs remain unconfirmed.
  Review [the notices](https://git.nexelia.pl/nexelia/NexeliaWRT/src/tag/ax50-v1-intel-mips-7.3.7-rc5/release/ax50-rc5/NOTICE.md) before downloading.
- The public **Beta 2** is a separate Lantiq build for RAM boot only.
  **Do not flash it.** RC2 was an earlier release candidate.
- The [emulated TP-Link web interface](FIRST-INSTALL.md#english) 1.1.2
  rejected RC5 during the length check. Starting from B, an accepted vendor
  image replaced A in emulation. No hardware update was attempted.
  In a separate virtual test, compatible RC3 in A accepted RC5.

## SHA-256 · 2026.12.19-rc5

```text
27f479c52c7afe6130eeea475f341d044f95d8611a199fc1cc643c03b53a916c  AX50-v1-intel-mips-7.3.7-rc5-sysupgrade.bin
```
