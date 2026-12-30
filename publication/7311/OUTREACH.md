# Zasięg NexeliaWRT i OWC — materiały do publikacji

Status: rozeznanie i szkice. Nie wysłano wiadomości ani postów do zewnętrznych
społeczności. Nowe cztery warianty 7.3.11 są w przygotowaniu, nie gotowe.

## Kolejność i odbiorcy

1. eko.one.pl — polska społeczność OpenWrt, routerów i modyfikacji sprzętu:
   https://eko.one.pl/forum/ . Techniczny wątek AX50, lista testów, źródła,
   zdjęcia i zrzuty z fizycznego sprzętu. Regulamin oraz dział sprawdzić
   po zalogowaniu; odczyt bezpośredni forum jest okresowo blokowany.
2. OpenLinksys — istnieje dział Projekty użytkowników:
   https://openlinksys.info/forum/viewforum.php?forum_id=38 . Dobry materiał:
   działające AX50, porównanie Nexelia/OWC i zaproszenie testerów. Forum ma
   też dział OpenWrt; wybrać jeden wątek, nie powielać w kilku działach.
3. OpenWrt Forum — potencjalnie najlepiej dopasowany odbiorca zagraniczny:
   https://forum.openwrt.org/c/community-builds-projects-packages/11 .
   Bezpośredniego odczytu kategorii/reguł nie udało się potwierdzić przez
   narzędzie WWW; przed publikacją sprawdzić na żywo. Opisać projekt jako
   społecznościowy port, zachować autorstwo Mateusza i upstream OpenWrt.
4. Wykop — szersza polska publiczność:
   https://wykop.pl/faq/tresci-dodawanie-glosowanie . FAQ dopuszcza własne
   artykuły/linki, ale zastrzega niechęć do autopromocji. Proponowany materiał
   to historia uruchomienia AX50 i krótki pokaz panelu, z użytecznymi wynikami.
5. Debian Users Gang — dla szerszej marki Nexelia i współpracy z twórcami:
   https://dug.net.pl/kuznia_projektow/ . Serwis zaprasza do opisywania
   projektów związanych z Debianem/GNU-Linuksem/WiOO. WRT pokazać jako
   konkretny projekt Nexelii; Nexelia OS omawiać osobno na podstawie faktów.
6. Linuxiarze.pl — potencjalny kontakt redakcyjny dotyczący projektu:
   https://linuxiarze.pl/kontakt/ . Strona rozróżnia prośby o porady od
   współpracy. Najpierw propozycja krótkiego artykułu i faktyczne materiały,
   bez zakładania, że redakcja opublikuje zgłoszenie.

## Jeden punkt wejścia

Kierować do istniejącego forum Nexelia i repozytorium, nie zakładać nowej
osobnej strony. Wątek wydania: https://nexelia.pl/index.php?threads/54/
Źródła/wydania: https://github.com/nexelia/NexeliaWRT
Mirror: https://git.nexelia.pl/nexelia/NexeliaWRT
Na profilu i w opisie projektu używać wspólnej marki Nexelia, z odnośnikiem
https://nexelia.pl/ . W każdym wpisie zaznaczyć własny udział w projekcie.

## Co pokazać

- Prawdziwy zrzut panelu AX50, krótki film LAN/Wi-Fi i aktualizacji.
- NexeliaWRT: panel Orbit i dodatki; OWC: standardowy LuCI. Oba oparte
  o pracę upstream OpenWrt i port AX50; nie nazywać OWC oficjalnym wydaniem.
- Dokładny model/revizja, tabela funkcji z wynikiem i datą testu.
- Link do źródeł, autorzy, instrukcja instalacji/odzyskania, instalator,
  sumy, wydanie i lista znanych problemów. Nie utożsamiać zielonego CI
  z testem uruchomienia routera ani nie publikować niepotwierdzonych osiągów.
- Oddzielić status RTM.08 na fizycznym AX50 od OWC.04 i nowych 7.3.11.
- Nową serię reklamować jako gotową dopiero po testach czterech wariantów.

## Szkic PL — zaproszenie do testów obecnego projektu

Tytuł: NexeliaWRT dla TP-Link Archer AX50 v1 EU — panel Orbit i rozwój portu OpenWrt

Cześć! Współtworzymy NexeliaWRT dla Archer AX50 v1 EU. Chcemy pokazać
projekt właścicielom tego modelu i zebrać raporty od testerów. NexeliaWRT
łączy bazę OpenWrt i port AX50 z panelem Nexelia Orbit oraz aktualizacjami
z naszego repozytorium. Rozwijamy też profil OWC ze standardowym LuCI.
Zachowujemy autorstwo OpenWrt, Mateusza i pozostałych współtwórców.

RTM.08 działa na naszym fizycznym AX50. Status testów OWC jest opisany
oddzielnie w wydaniu — nie zakładamy identycznych wyników. Obecnie
przygotowujemy wspólną serię jądra 7.3.11 dla Intel-MIPS i Lantiq, po dwa
profile na bazę. Nowe obrazy nie są jeszcze gotowe do instalacji.

Materiały, źródła, zrzuty z urządzenia i ograniczenia:
https://nexelia.pl/index.php?threads/54/
https://github.com/nexelia/NexeliaWRT

Szukamy osób z dokładnie tą rewizją routera, które chcą pomóc w testach
LAN/WAN, Wi-Fi i aktualizacji. Prosimy podać wersję obrazu i rewizję sprzętu,
a w raportach usunąć hasła, MAC, SSID i inne prywatne dane. To projekt
społecznościowy, nie oficjalne wydanie OpenWrt ani firmware TP-Linka.

## Draft EN — technical introduction

Title: NexeliaWRT for the TP-Link Archer AX50 v1 EU — Orbit UI and community firmware development

We are developing NexeliaWRT for the Archer AX50 v1 EU, building on OpenWrt
and the AX50 port, with credit to Mateusz and upstream contributors.
NexeliaWRT adds the Orbit interface and repository-based updates; our OWC
profile keeps standard LuCI. Neither is an official OpenWrt release.

RTM.08 runs on our physical AX50. The OWC test status is documented
separately. We are preparing Linux 7.3.11 builds for both Intel-MIPS and
Lantiq, with both product profiles on each base. These new images are not
yet ready for installation. We will publish a tested migration path for
existing users along with the release.

Source and release notes: https://github.com/nexelia/NexeliaWRT
Project discussion and real-device screenshots:
https://nexelia.pl/index.php?threads/54/

We welcome reproducible test reports from owners of the exact supported
hardware revision. Please include the image version and remove private
network data from logs. Known limitations and recovery instructions belong
in the release notes; build success alone is not hardware validation.
