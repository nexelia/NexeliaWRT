# Cel: oficjalne wsparcie Archer AX50 v1 EU w OpenWrt

## Co oznacza ten cel

Chcemy doprowadzić port do przyjęcia w głównym projekcie OpenWrt, z obrazami
budowanymi przez jego infrastrukturę i udokumentowaną obsługą urządzenia.
Beta 1 jest naszą bazą sprzętową do dalszych prac. Nazwa wydania NexeliaWRT
nie stanowi przyjęcia portu przez OpenWrt; decyzję podejmują maintainerzy.

## Audyt 04.12.2026

Sprawdzono pełne, nietrunkowane drzewo `openwrt/openwrt` main
`e76bf17450cce9ce5cef69841834bf4dbe65840e`.
Nie znaleziono ścieżek z `archer-ax50`, `xrx500`, `grx500` ani `wave600`.
Konfiguracja Lantiq w tej gałęzi to `config-6.18`; nasz działający obraz
korzysta z Linux 6.12.112. Wynik wymaga ponownego sprawdzenia przed zgłoszeniem,
bo główne drzewo zmienia się niezależnie od naszego forka.

To oznacza prace nad platformą SoC, sterownikami i obrazami, a nie sam dodatek
DTS/profile dla kolejnego modelu. Nazwy plików są dowodem braku naszego portu
w badanej postaci, nie dowodem braku wszystkich pokrewnych mechanizmów sprzętu.

Źródła:

- [Oficjalne drzewo Lantiq w sprawdzonym commicie](https://github.com/openwrt/openwrt/tree/e76bf17450cce9ce5cef69841834bf4dbe65840e/target/linux/lantiq)
- [Oficjalny szablon zgłoszenia zmian](https://github.com/openwrt/openwrt/blob/main/.github/pull_request_template)
- [Kontrole formalne głównego repozytorium](https://github.com/openwrt/openwrt/blob/main/.github/formalities.json)
- [Zasady zgłaszania poprawek](https://openwrt.org/submitting-patches)

## Kolejność prac

Poniższe kryteria są naszym planem jakości i przygotowania portu. Nie są
obietnicą akceptacji ani oficjalną listą wymagań dla każdego urządzenia.

| Etap | Prace | Dowód ukończenia |
| --- | --- | --- |
| Beta 2: baza sprzętowa | Naprawić zawieszenie AP 5 GHz, sprawdzić AP 2,4/5 GHz, podstawowe kombinacje AP/STA i kontrolowane przeładowania. Usunąć rozbieżność między deklarowanymi a działającymi możliwościami VAP. | Powtarzalne testy DHCP i danych, logi bez fatal/panic, zachowany dostęp administracyjny. |
| Beta 2: sieć i izolacja | WAN jako uplink, VLAN/PVID i goście, IPv6/PD z odpowiednim upstreamem, firewall. Zmierzyć zwykłą ścieżkę i opcjonalne offloady. | Testy obu kierunków, separacji i rekonfiguracji. Zdefiniowany stabilny zestaw opcji domyślnych. |
| Beta: stabilność | Dłuższy ruch, zmiana kanału, rekey, zanik/powrót AP, restart i obciążenie, z licznikami błędów i temperaturami. | Datowany raport z konfiguracją i czasem testu, wyniki z kolejnych urządzeń, lista odtworzonych usterek. |
| RC: obrazy i odzyskiwanie | Świeża instalacja, sysupgrade z zachowaniem i bez zachowania konfiguracji, reset/failsafe oraz sprawdzona droga odzyskania. | Test sprzętowy opisanej metody instalacji i odzyskania; integralność B nie zastępuje testu jego uruchomienia. |
| RFC: platforma i sterowniki | Inwentaryzacja XRX500/GRX500, zegarów/resetów/IRQ, NAND, DSA/Ethernet, USB i Wave600. Sprawdzić API aktualnego main i uzgodnić bazę z maintainerami. | Przegląd zależności i pochodzenia kodu; budowa z czystego checkoutu, bez prywatnych plików SDK. |
| Zgłoszenie upstream | Uzgodnić zakres z Mateuszem i maintainerami; przygotować małe serie dla platformy, urządzenia, sterowników i pakietów. | Recenzja, poprawki po uwagach, przyjęcie zmian i potwierdzony build oficjalnej infrastruktury. |

Przegląd kierunku upstream warto rozpocząć wcześnie, przed dużą przebudową
sterowników. Pełne multi-SSID i maksymalna wydajność PAE są osobnymi zadaniami;
ich zakres w pierwszym zgłoszeniu trzeba uzgodnić. Każda reklamowana funkcja
musi odpowiadać rzeczywistej implementacji. Dodatki NUT/UPS i dalsza personalizacja
pozostają w planie Nexelia, obok przygotowania podstawowego portu.

## Przygotowanie techniczne zgłoszenia

- Oddzielić kod platformy od dodatków interfejsu Nexelia; zachować autorstwo
  Mateusza i pozostałych autorów oraz historię pochodzenia zmian.
- Sprawdzić licencje, źródła i metadane dystrybucji firmware; przygotować
  pakiety oraz pobieranie z kontrolą sum zamiast zależności od prywatnego SDK.
- Zebrać odtwarzalne konfiguracje budowy, CI i wyniki testów. Testów
  niewykonanych nie oznaczać jako zaliczone.
- Przed wysłaniem sprawdzić aktualne zasady docelowego repozytorium, format
  commitów, sign-off i wymagania ujawnienia użycia narzędzi AI tam, gdzie
  obowiązują. Podpis DCO wymaga świadomego poświadczenia przez człowieka.
- Poprawki do niezależnego oprogramowania, np. relayd, kierować również do
  jego właściwego upstreamu; PR w porcie Mateusza nie zastępuje tej ścieżki.

Nie deklarujemy terminu oficjalnego wydania. Możemy przyspieszać naprawy,
testy i przygotowanie serii, ale recenzja i cykl wydań OpenWrt są zewnętrzne.
W tym etapie wykonano audyt i aktualizację planu, bez zmiany firmware routera.

## English

The expanded objective is acceptance of Archer AX50 v1 EU support into OpenWrt
and builds from its infrastructure. Beta 1 remains our tested starting point.
The audited main tree has no paths for this AX50/XRX500/GRX500/Wave600 port and
uses Linux 6.18 for Lantiq, while our running build uses 6.12.112. This is a
platform/driver upstreaming effort, not merely a new board profile.

Our sequence is: fix AP stability and capability reporting; validate WAN,
VLAN/isolation and IPv6; collect longer stability results; verify installation
and recovery; audit provenance, packaging and clean builds; agree on an upstream
series with Mateusz and the relevant maintainers. Early direction review can
avoid unnecessary rewrites. Multi-VAP and maximum offload performance have their
own work items. Maintainers determine acceptance; no official-release deadline
is promised. This document records planning, not completed hardware tests.
