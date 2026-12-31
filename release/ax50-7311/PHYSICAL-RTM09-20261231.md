# AX50 v1 EU: fizyczna aktualizacja RTM.08 → RTM.09

Test dotyczy wyłącznie **NexeliaWRT Intel-MIPS / Linux 7.3.11**, nie pozostałych
trzech wariantów. Użytkownik uruchomił OTA przez menu LuCI. Stable pozostał
RTM.08; testowy manifest był w oddzielnym katalogu `nexeliawrt/testing-7311`.
Po aktualizacji nowy updater wrócił do zwykłego kanału stabilnego.

## Przebieg i wynik

- Przed instalacją: kopia konfiguracji i czterech pełnych woluminów A/B,
  porównanie kopii z SHA256 odczytanym z urządzenia.
- Validator routera: podpis, model i allow_backup poprawne; sysupgrade -T exit0.
- Pierwsza próba: error=space przed zapisem. Ręczna kopia do wcześniejszego
  testu zajmowała 12244 KiB dodatkowego RAM/tmpfs. Po sprawdzeniu jej SHA256
  usunięto tylko tę kopię. MemAvailable 73356 → 86136 KiB. Nie obniżono progów.
- Ponowna próba: verifying → rechecking → installing → utrata łączności →
  powrót pod wcześniejszym adresem przez Wi-Fi. Przerwa trwała około 3–4 minut.
- System potwierdził `2026.12.31-RTM.09`, `uname -r = 7.3.11`, bank A,
  korzeń `/dev/ubiblock0_1`. Nie jest to system uruchomiony tylko w RAM.
- Prefiksy aktywnych woluminów kernel/root odczytane z NAND mają identyczne
  SHA256 jak komponenty zainstalowanego podpisanego obrazu.
- Oba pełne woluminy banku B mają identyczne SHA256 przed/po.
- Pliki konfiguracji network, wireless i ax50_home pozostały bajtowo zgodne.
  Zachowano dostęp SSH i adresy. Nie publikujemy konfiguracji ani kopii NAND.

SHA256 zainstalowanego sysupgrade:
`840fcc9638bfd8e0191b058062fba9944c23edb17723787895b60b28b32858da`.

## Kontrole po uruchomieniu

| Zakres | Wynik |
| --- | --- |
| CPU | 4 procesory logiczne |
| Flash | ECC failures=0, bad PEB=0, UBI ro_mode=0 |
| Jądro | Brak Kernel panic/Oops/BUG i wyszukiwanych błędów firmware w odczytanym dmesg |
| Sterownik | wave600_wifi i moduły datapath załadowane |
| DirectConnect | EP8/EP9 aktywne, live=1, dropped=0 w odczytanej próbce |
| Wi-Fi 5 GHz | Klient połączony, HE80; wpa_cli: SAE, CCMP, PMF=1, COMPLETED |
| Wi-Fi 2,4 GHz | AP aktywny; w tej próbie bez klienta, ruch klienta nieprzetestowany |
| Internet routera | Brama: 3/3 ping; DNS i HTTPS do repo poprawne |
| Panel backend | nexelia.dashboard i ax50.health zwracają rzeczywiste odczyty |
| OTA po restarcie | Podpisany stable pobrany; stan ahead, bo RTM.09 jest nowszy niż stable RTM.08 |
| Integracja HA | Ustawienia zachowane, lokalne wykonanie właściwego CGI zwraca 16 metryk JSON |

## Ograniczenia

Nie potwierdzono jeszcze odbioru nowych danych w samym HA: przeglądarka
wymaga zalogowania. Lokalna odpowiedź CGI nie dowodzi odczytu przez HA.
Nie testowano transferu LAN → Wi-Fi, ponieważ komputer jest przyłączony
przez ASUS, a porty Ethernet AX50 nie mają aktywnego kabla. Nie przełączano
komputera ani HA na inną sieć. Nie wykonano testu wydajności, długiego soak,
powtórnego restartu, migracji z czystej konfiguracji ani pozostałych profili.

UART nie ma potwierdzonego odbioru. Surowy CP2102 nie zwrócił danych;
dostępny ESPHome na konsoli sieciowej raportuje UART2 115201 baud, ok=1,
RX=0 i pustą historię. Nie ma śladu rozruchu UART do oceny. Nie odtworzono
wstecz konsoli z wyników SSH i nie wykonano przez UART zapisu/bootowania.

Widok RTM.09 nadal ma zgłoszony błąd znikania części karty po odświeżaniu.
Poprawka jest w źródłach następnego wydania, commit 1990db0546; przeszła
regresję i lokalny podgląd Chrome z atrapą RPC. Nie podmieniono RTM.09.

Pozytywny wynik tego jednego testu nie zamyka czerwonego CI ani wyników
Daybreak i nie aktywuje nowego stable. Wydanie czterech wariantów pozostaje
draft do dalszej weryfikacji.
