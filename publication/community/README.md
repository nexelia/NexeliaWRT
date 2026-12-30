# NexeliaWRT / OWC — materiały dla społeczności / community media kit

## Projekt w jednym zdaniu

PL: Społecznościowe oprogramowanie dla TP-Link Archer AX50 v1 EU oparte na
OpenWrt i porcie Mateusza Przybylskiego, z profilem NexeliaWRT (panel Orbit)
i eksperymentalnym OWC (standardowy LuCI).

EN: Community firmware for the TP-Link Archer AX50 v1 EU, based on OpenWrt
and Mateusz Przybylski’s port, with NexeliaWRT (Orbit UI) and experimental
OWC (standard LuCI) profiles.

To nie jest oficjalne wydanie OpenWrt ani TP-Linka. Zachowujemy autorstwo
upstream i noty licencyjne. Nexelia rozwija także inne projekty; ich wspólny
punkt wejścia to https://nexelia.pl/ . Ten materiał dotyczy WRT/OWC.

## Linki / links

- Dyskusja, instalator i instrukcje: https://nexelia.pl/index.php?threads/54/
- Źródła: https://github.com/nexelia/NexeliaWRT
- Własny Git: https://git.nexelia.pl/nexelia/NexeliaWRT
- Aktualny zestaw: https://github.com/nexelia/NexeliaWRT/releases/tag/ax50-rtm08-owc04-20261226
- Autor portu: https://github.com/mordesku/openwrt-tp-link-ax50
- Upstream: https://openwrt.org/

## Materiały wizualne / screenshots

- [Panel fizycznego AX50 z RTM.08](../rtm08/site/img/nexelia-rtm08-overview-ax50-20261227.jpg).
- [Porty fizycznego AX50 z RTM.08](../rtm08/site/img/nexelia-rtm08-ports-ax50-20261227.jpg).
- [OWC w środowisku testowym QEMU](../rtm08/site/img/owc04-overview-lab.jpg).

Zachowaj podpis zdjęcia: QEMU nie jest testem sterowników AX50. Nie podmieniaj
odczytów i nie przedstawiaj rendera jako działającego interfejsu urządzenia.

## Stan / status

RTM.08: fizyczny AX50, Intel-MIPS 7.3.7, panel Orbit i podpisane aktualizacje.
OWC.04: eksperymentalny Lantiq 6.18.67; pełny start i Wi-Fi/WAN wymagają testu.
Instalator 0.2.1: pakiety Windows/Debian, weryfikacja pobieranych obrazów.
Pierwsze wgranie obecnego zestawu wymaga dodatkowego testu fizycznego.
[Pełne wyniki](../rtm08/TESTS.md) · [Porównanie](../rtm08/COMPARISON.md) ·
[Licencje i odrębne firmware urządzeń](../rtm08/NOTICE.md).

W przygotowaniu: Intel-MIPS/Lantiq × NexeliaWRT/OWC na 7.3.11. Nie opisuj
tej serii jako gotowej. Nie podawaj niepotwierdzonych osiągów ani obsługi
innych rewizji AX50. Migracja istniejących użytkowników jest częścią prac.

## Krótki wpis PL

Rozwijamy NexeliaWRT dla TP-Link Archer AX50 v1 EU na bazie OpenWrt i portu
Mateusza Przybylskiego. Mamy panel Orbit, aktualizacje z repozytorium i
instalator dla Windows/Debiana. RTM.08 działa na naszym fizycznym AX50;
profil OWC ze standardowym LuCI ma osobno opisany eksperymentalny status.
Szukamy testerów dokładnie tej rewizji sprzętu i raportów LAN/WAN, Wi-Fi
oraz aktualizacji. Źródła, prawdziwe zrzuty i ograniczenia:
https://nexelia.pl/index.php?threads/54/

## Short English announcement

We are developing NexeliaWRT for the TP-Link Archer AX50 v1 EU, building
on OpenWrt and Mateusz Przybylski’s port. It includes the Orbit UI,
repository-based updates and a Windows/Debian installer. RTM.08 runs on
our physical AX50. The OWC profile keeps standard LuCI and has a separately
documented experimental status. We welcome reports from owners of the exact
supported revision. Source: https://github.com/nexelia/NexeliaWRT
Discussion and actual-device screenshots: https://nexelia.pl/index.php?threads/54/

## Kanały i stan publikacji

| Kanał | Materiał | Stan |
| --- | --- | --- |
| Nexelia forum i GitHub | Pobieranie, kod, testy, zrzuty, kontakt | publiczne |
| OpenWrt Community Builds | Techniczna prezentacja EN i miejsce dyskusji | zasady potwierdzone; brak zalogowanego konta |
| OpenLinksys / Projekty | Prezentacja PL i zaproszenie testerów | dział potwierdzony; brak zalogowanego konta |
| eko.one.pl | Pytanie o możliwość technicznej prezentacji | regulamin zabrania reklam; brak konta |

Źródła zasad: [OpenWrt](https://forum.openwrt.org/t/community-builds-projects-packages/60),
[eko.one.pl](https://eko.one.pl/forum/misc.php?action=rules),
[OpenLinksys Projekty](https://openlinksys.info/forum/viewforum.php?forum_id=38).
Wpisy kierujemy do pasujących miejsc, bez seryjnego powielania i udawania
niezależnej recenzji. Autor wpisu ujawnia swój związek z projektem.
