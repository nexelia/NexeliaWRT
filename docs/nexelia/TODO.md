# NexeliaWRT — co pozostało do zrobienia

[Aktualny stan Intel-MIPS RC5](RTM.md) · [Publiczne pliki](DOWNLOADS.md)

Stan po testach 04.12.2026. **Naprawa** oznacza stwierdzony problem;
**weryfikacja** oznacza, że nie mamy jeszcze odpowiedniego testu.

| Priorytet | Zadanie | Stan / kryterium ukończenia |
| --- | --- | --- |
| 1 | Szybkie tryby klienta Wi-Fi | HT40/VHT80/HE80 oraz HE20 na 2,4 GHz przekazują dane. VHT80 poprawił jeden kierunek lokalnego TCP około 3,1×; HE nie był szybszy. Optymalizacja agregacji i wydajności nadal otwarta. |
| 1 | Programowe przyspieszenie routingu | Testy funkcjonalne wykonane; obecnie software/hardware offload włączony. Pozostaje porównanie wydajności i CPU na tych samych strumieniach. |
| 1 | Sprzętowy routing/NAT PAE | Uruchomione i sprawdzone TCP/UDP, rzeczywiste trafienia oraz sprzątanie/izolacja sesji. Dalej długie testy obu pasm i wyjaśnienie pojedynczego timeoutu na 2,4 GHz. |
| 1 | AP 5 GHz | Naprawa/diagnoza: po wcześniejszym eksperymencie danych zanikł dostęp administracyjny. Ustalić przyczynę i powtórzyć test z możliwością odzyskania. |
| 1 | Utrata i powrót nadrzędnego AP | Weryfikacja: sprawdzono kontrolowaną awarię sąsiada bramy. Potrzebny rzeczywisty zanik AP, powrót WPA3/DHCP i ciągły ruch po kablu. |
| 1 | Długa stabilność | Weryfikacja: wielogodzinny/wielodniowy ruch, restart/rekey AP, obciążenie i zmiana pasma bez utraty zarządzania. |
| 2 | Wiele VAP/SSID i pozostałe role Wi-Fi | Naprawa: reklamowane możliwości wykraczają poza statyczne netdevy. Pełny test AP+STA oraz izolacji gości. |
| 2 | Ethernet i VLAN | LAN1–4 i WAN jako piąty LAN sprawdzone: 1 Gb/s, DHCP, SSH, HTTPS. Pozostają WAN jako uplink, port-port, tagi/PVID i izolacja. |
| 2 | Telemetria | Usunięto niepotwierdzoną szerokość RX kopiowaną z TX. Pozostają per-peer AP, pełne liczniki ruchu omijającego CPU przez PAE, dropy i wskaźniki offloadu. PHY nie jest wynikiem transferu. |
| 2 | IPv6 | Weryfikacja na upstreamie z IPv6/PD: przydział prefiksu, RA/DHCPv6, DNS, ruch LAN i firewall. Obecny upstream nie dostarczył prefiksu. |
| 2 | USB i LTE | HiLink z aktywną SIM: HTTPS 8 MiB w dół / 4 MiB w górę, 16,42/26,94 Mb/s; trasę eth1 potwierdzają NAT i liczniki. Pozostają failover, nośniki oraz faktyczne NCM/QMI. |
| 2 | NUT / UPS | Implementacja i test z podłączonym UPS: wykrycie, odczyty, zdarzenia i zachowanie przy utracie zasilania. |
| 2 | Odzyskiwanie systemu | Serial SysRq wymaga obsługi w sterowniku UART. Sprawdzić przyciski/reset, pełny restore i ręczny start zmodyfikowanego B; jego integralność nie potwierdza bootowania. |
| 2 | Pakiety i aktualizacje | Lokalny podpisany feed działa; przygotować proces dodawania/odtwarzania pakietów i publikowania kolejnych zgodnych ABI. Szersze repo nie jest jeszcze gotową usługą aktualizacji. |
| 2 | Szersze testy zabezpieczeń | Wstępnie porty administracyjne od WAN odrzucone. Dalsza weryfikacja IPv6, VLAN/gości, rekonfiguracji reguł i zgodności z offloadem. |
| 3 | Pozostałe offloady Ethernet | SG/HW_CSUM/TSO są jawnie wyłączone. Sprawdzić deskryptory, poprawność i realną korzyść przed aktywacją. |

**Już sprawdzone:** klient WPA2/WPA3 2,4 i 5 GHz → Ethernet, PMF, fabryczne
MAC, podstawowe diody i temperatury, lokalny indeks APK, tłumaczenia PL,
USB HiLink/DHCP oraz rzeczywista aktualizacja A z odczytem kontrolnym.
Nie trzeba oznaczać ich ponownie jako niewdrożonych.

Szczegóły: [audyt wydajności](PERFORMANCE.md),
[raport obrazu testowego](../ax50/next-functions-validation.md),
[plan rozwoju](ROADMAP.md). Zachowaliśmy zmodyfikowany bank B. Obraz w wydaniu
`next-functions-20261203` nie zawiera poprawek PAE. Historyczny obraz trial-v3
z nimi udostępnia wydanie `nexelia-ax50-20261203-pae`; obraz z 4 grudnia opisano
poniżej. Szczegóły i ograniczenia pomiarów są w audycie.
Angielskie podsumowanie: [Hardware test archive](STATUS.en.md).

## Wyniki na sprzęcie (04.12.2026)

Bank A uruchomił źródła `70e2309` z HT40/VHT80/HE, relayd bez NAT i wyborem
piątego LAN, z poprawnym odczytem
kontrolnym kernela/rootfs i niezmienionym bankiem B. Oba pasma przeszły
testy danych i PAE. Relayd przeszedł DHCP/HTTPS bez SNAT na obu pasmach,
automatyczne cofnięcie i oba scenariusze restartu. Aktualne wydanie:
[client-relay](https://github.com/nexelia/NexeliaWRT/releases/tag/nexelia-ax50-20261204-client-relay).
Szczegóły: [szerokie kanały STA](STA-WIDE-CHANNELS.md).
