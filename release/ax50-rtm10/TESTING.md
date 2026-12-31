# RTM.10 — fizyczny test AX50 v1 EU, 31.12.2026

Zakres sprzętowy: **NexeliaWRT Intel-MIPS / Linux 7.3.11**, instalacja z
RTM.09 przez widoczny panel LuCI, z obrazu pobranego z osobnego podpisanego
kanału Nexelia Git. Nie jest to wynik testu pozostałych trzech wariantów.

Obraz: `NexeliaWRT-AX50-v1-EU-intel-mips-7.3.11-RTM.10-sysupgrade.bin`.
SHA-256: `a494ad4bf2438e293b25d37ea516783be810a3f54f811bbb313af3d70dbd8632`.

| Kontrola | Wynik |
| --- | --- |
| Przed zapisem | Prywatna kopia ustawień i czterech pełnych woluminów; SHA kopii zgodne z urządzeniem |
| Panel OTA | Pobierz → weryfikacja → osobne potwierdzenie instalacji i restartu |
| System po powrocie | RTM.10, Linux 7.3.11, bank A, root=/dev/ubiblock0_1 |
| Zapis flash | Prefiksy kernel/root odczytane z NAND zgodne z komponentami podpisanego obrazu |
| Bank B | Sumy obu pełnych woluminów identyczne przed i po |
| Konfiguracja | Identyczne sumy network, wireless, ax50_home, uhttpd oraz certyfikatu i klucza TLS |
| NAND/UBI | ECC failures=0 na 7 MTD, bad_peb_count=0, ro_mode=0 |
| Wi-Fi 5 GHz | Klient HE80, SAE, CCMP, PMF=1, COMPLETED |
| Wi-Fi 2,4 GHz | AP phy0-ap0 aktywny na kanale 6/20 MHz; bez osobnego klienta testowego |
| DirectConnect | dc_diag: oba radia up/carrier=1, qstop=0, drop=0 w odczytanej próbce |
| Internet routera | Brama 3/3 ping, DNS repo i pobranie HTTPS exit=0 |
| Aktualizator po restarcie | Rozpoznaje oczekiwane RTM.10; pasek zakończenia 100%; sprawdzanie kanału działa |
| Backend aktualizacji | 10/10 testów izolowanych; wszystkie zapisy flash w tych testach są atrapami |
| Zgodność RTM.08 → RTM.10 | 4 scenariusze przeszły, 1 nie dotyczy; oba banki w symulacji, odmowy złego targetu/metadanych/SHA |
| Cztery userspace | QEMU/MIPS 4/4: HA, UI, profile/kanały/klucze, menu/ACL i czyste ustawienia |

## Home Assistant — rzeczywista migracja

Przed OTA zainstalowano indywidualny certyfikat serwera (SAN IPv4, CA:FALSE)
i token integracji. Konfigurację HA oraz routera zachowano w prywatnych kopiach.
Nowy CGI sprawdzono najpierw pod osobną ścieżką, bez zmiany firmware.

HA po kontrolowanym restarcie załadował `nexelia_ax50_trust`. Istniejący REST
pozostał z `verify_ssl: true`, nagłówkiem `!secret` i tymi samymi 16 unique_id.
Po OTA potwierdzono z **serwera HA**, przez docelowy CGI zainstalowanego RTM.10:

- zweryfikowane HTTPS + poprawny token: 16 pól JSON;
- brak tokenu, zły token i HTTP: każda próba zakończona 403;
- 16 encji `sensor.ax50_*` dostępnych; uptime z nowego rozruchu, liczniki
  i pozostałe zmienne ponownie odświeżane w HA;
- certyfikat, token i ustawienia integracji przetrwały OTA.

Test lokalnego komponentu zaufania sprawdza prawdziwe TLS i odmowy dla
niezgodnego odcisku/adresu/nazwy, niezaufanego serwera i certyfikatu CA.
Nie przenoszono tokenów przeglądarki ani klucza prywatnego routera do HA.

## Granice wyniku

Nie wykonano testu przepustowości, ruchu klienta 2,4 GHz, przewodowego
LAN→Wi-Fi (porty AX50 nie miały kabla), rozruchu z banku B ani długiego soak.
Monitor UART pracował, ale RX=0: brak zapisu konsoli rozruchowej.
Wyniku SSH i odczytu NAND nie nazywamy wynikiem UART. Narzędzia UART
obejmują konsolę i wyodrębnianie komponentów, nie sprawdzony automatyczny flasher.

Pełna macierz pakietów x86/Malta ma odrębny status w Actions, run 52979333240.
Nie jest raportowana jako zielona przed zakończeniem. Test sprzętowy tego
obrazu i testy aktualizatora są oddzielnymi wynikami.

## Obserwacja po rozruchu

10 kolejnych próbek co około 30 s: sieć 10/10, zero wyszukiwanych
Kernel panic/Oops/BUG/APP_FATAL, uptime wzrósł 287 → 591 s. Po ponad
10 minutach od rozruchu HA Core **2026.12.2** nadal miał 16 dostępnych
encji; odczyt CGI uptime=604 s i późniejsza aktualizacja sensora uptime
potwierdziły ciągłość. To krótka obserwacja, a nie wielogodzinny soak.
