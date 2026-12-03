# Wydajność NexeliaWRT — audyt 03.12.2026

## Aktualizacja: sprzętowy NAT uruchomiony na obrazie testowym

Poniższy pierwszy audyt jest historycznym punktem odniesienia. Obecny obraz
na routerze zawiera poprawki `4936e53`, `5e3dc2b` i `06a96e4`:

- Poprawne wiązanie flowtable, wybór skojarzonego AP dla ruchu STA i odczyt
  rzeczywistych liczników PAE. Odczyty diagnostyczne nie zerują liczników.
- Sesje należą do konkretnego bloku flowtable. Przy jego odpięciu pozostałe
  wpisy są usuwane, bez kasowania sesji innej działającej tablicy.
- Obraz trial-v3 rzeczywiście wgrano do banku A; rootfs odczytany po zapisie
  ma SHA256 `ef9f025db664caae9c3d9ee3e82618b72987211e77de8d5d4b2f0c6f408fbbf8`.
  Obie sumy fabrycznego banku B pozostały bez zmian. Kernel/ABI bez zmiany.

Testy sprzętowe:

| Test | Wynik |
| --- | --- |
| TCP 5 GHz, 32 MiB | Całość odebrana, około 19,68 Mb/s; dwie sesje, HW_OFFLOAD, ponad 34 tys. pakietów PAE i poprawne usunięcie sesji |
| TCP 2,4 GHz, 8 MiB | Powtórna próba przeszła, około 9,89 Mb/s; hardware hits i ponad 8 tys. pakietów, po usunięciu tablicy zero sesji |
| Dwie niezależne tablice | Cztery sesje → po usunięciu A dwie, B nadal przesyła całe 32 MiB → po usunięciu B zero |
| UDP DNS | 12/12 poprawnych odpowiedzi, dwie sesje sprzętowe i 22 pakiety PAE |
| Administracja z WAN | TCP 22/23/53/80/443/8080 odrzucone; SSH/HTTP z LAN dostępne |

**Otwarte ograniczenie:** pierwsza próba hardware na 2,4 GHz zatrzymała się
po 2 MiB; software oraz powtórna próba hardware przeszły. Przyczyna tego
pojedynczego timeoutu nie została ustalona, więc nie deklarujemy pełnej
stabilności. Potrzebne dłuższe testy na obu pasmach.

HW offload jest aktywny w bieżącej konfiguracji routera z klientem 5 GHz.
Laptop korzysta normalnie z Ethernetu, z zachowanym połączeniem Wi-Fi.
Aktualny obraz trial-v3 jest udostępniony jako osobne wydanie testowe
`nexelia-ax50-20261203-pae`, z instrukcjami PL/EN i sumami SHA256.
Starsze `next-functions-20261203` zachowuje swoje pierwotne pliki.

Sama akceleracja nie zwiększyła wyniku internetowego testu. Pozostają do
naprawienia negocjacja szybkich trybów radia i agregacja. Pomiar Internetu
obejmuje też upstream i serwer; do ustalenia pełnego limitu potrzebny jest
lokalny test z drugim niezależnym hostem. Nie obiecujemy tu gigabita przez Wi-Fi.

## Co potwierdzono na routerze

Nie brakuje całej obsługi sprzętowej. Są aktywne CBM/TMU, DMA oraz
DirectConnect DC_MODE_0 między radiem a datapath. Diagnostyka zgłasza
`dcdp active=1`, aktywnego klienta i rosnące liczniki ruchu.
Port LAN1 zestawia **1000 Mb/s full duplex**.

Jednocześnie:

- Klient 5 GHz/kanał 100 raportuje legacy TX 48 Mb/s, a RX zmienia się
  między 6 i 54 Mb/s. Nie potwierdzono poprawnej negocjacji HT/VHT/HE.
- Nie ma aktywnej tablicy przepływów fw4. UCI nie ma włączonych opcji
  `flow_offloading` ani `flow_offloading_hw`.
- Sterowniki PAE i flowtable są obecne, ale `pae_bind`, `replace_ok`,
  `replace_err` i `hit` pozostają zerowe również po transferze.
  Nie jest to dowód uszkodzenia PAE: konfiguracja nie kieruje do niego przepływów.
- Datapath jawnie wyłącza SG, HW_CSUM i TSO na conduit. Ich brak to kolejny
  obszar do sprawdzenia; nie wolno zakładać, że wystarczy ustawić flagi,
  bez poprawnej obsługi deskryptorów i testów sum kontrolnych/segmentacji.

DirectConnect/DMA nie oznacza automatycznie działającego sprzętowego NAT.
Linux rozróżnia programowy fastpath `[OFFLOAD]` i sprzętowy `[HW_OFFLOAD]`:
[dokumentacja Netfilter flowtable](https://docs.kernel.org/networking/nf_flowtable.html).

## Krótki pomiar bazowy

Laptop był połączony z LAN1 i wymuszał źródłowy adres Ethernet. Nie zmieniano
radia, firewalla ani ustawień offloadu. Każdy pomiar pobrał 8 MiB:

| Ścieżka | Wynik | Średnie zajęcie CPU routera |
| --- | ---: | ---: |
| Router → laptop, tymczasowy HTTP w LAN | 162,71 Mb/s | 34,3% |
| Internet → klient Wi-Fi AX50 → laptop po kablu | 19,32 Mb/s | 8,5% |

To pojedyncze krótkie pomiary, z czasem zestawienia żądania. Pierwszy mierzy
również serwer HTTP i stos CPU, a nie przełączanie port-port. Drugi obejmuje
nadrzędny AP, łącze internetowe i serwer Cloudflare. Nie są to maksymalne
przepustowości sprzętu ani porównanie przed/po poprawce. Średnie CPU nie
wyklucza ograniczenia pojedynczego rdzenia/kolejki. Serwer testowy w LAN i
jego plik w RAM usunięto po pomiarze.

## Znaleziony błąd wiązania hardware flowtable

`wave600_ndo_setup_tc()` przekazuje `TC_SETUP_FT` do
`grx500_dcdp_setup_tc()`. Kernel 6.12 podaje tam `struct flow_block_offload`.
Dotychczasowy kod DCDP interpretował ten sam wskaźnik jako
`struct flow_cls_offload` i od razu próbował obsługiwać pojedynczą regułę.
To niewłaściwy etap oraz typ danych; włączenie hardware offloadu bez tej
poprawki może być niebezpieczne dla stabilności.

Przygotowana poprawka kieruje żądanie do istniejącej ścieżki
`grx500_setup_tc()`: ta obsługuje bind/unbind i refcount bloku, a reguły oraz
statystyki odbiera później callback `TC_SETUP_CLSFLOWER`.

**Stan: poprawka w źródłach, kompilacja przeszła, brak testu sprzętowego.**
Moduł zbudowano natywnym toolchainem MIPS dla bieżącego kernela, z sześcioma
zadaniami. Nie został załadowany ani dodany do wydania
`next-functions-20261203`; router nadal działa na poprzednim obrazie.
Nie ogłaszamy działającego hardware NAT ani poprawy transferu po tym patchu.

## Kolejność dalszych prac

1. Naprawić negocjację radia, szerokość kanału, MCS/NSS i agregację A-MPDU/BA.
   Wyższa liczba w `iw` musi iść w parze z DHCP i działającym transferem.
2. Porównać klasyczny routing z programowym flowtable na tych samych strumieniach.
3. Przetestować poprawione bind/unbind sprzętowego flowtable z konsolą UART
   i przygotowaną drogą odzyskania. Potwierdzić tworzenie/usuwanie sesji PAE,
   `HW_OFFLOAD`, trafienia i prawidłowy ruch w obie strony.
4. Oddzielnie sprawdzić LAN↔LAN, LAN↔WAN i LAN↔Wi-Fi: TCP/UDP w obie strony,
   różne rozmiary pakietów, pojedynczy i wiele strumieni. Mierzyć CPU per rdzeń,
   retransmisje, dropy i temperatury. Potrzebny drugi niezależny host w LAN/AP
   do lokalnego testu bez ograniczeń Internetu.
5. Przetestować zgodność z VLAN, PMF, IPv6, rekonfiguracją i wymianą peerów.
   Dopiero potem rozważyć dodatkowe offloady sum/segmentacji i ustawienia domyślne.
