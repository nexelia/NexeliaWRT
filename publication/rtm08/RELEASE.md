NexeliaWRT RTM.08 i eksperymentalny OpenWrt OWC.04 dla **TP-Link Archer AX50 v1 EU**. Publiczny zestaw do testów pierwszej instalacji i późniejszych aktualizacji. Nie używaj na AX50 v2, AX53, AX55 ani innych modelach.

| Wariant | Baza | Stan |
|---|---|---|
| NexeliaWRT RTM.08 | Intel-MIPS, Linux 7.3.7 | Uruchomione na naszym AX50; panel Orbit, identyfikacja urządzeń, DirectConnect, HA i aktualizacje online. |
| OpenWrt OWC.04 | Lantiq, Linux 6.18.67 | Eksperymentalny port AX50; standardowy LuCI, aktualizator Nexelii i opcjonalne HA. To nie jest oficjalne wydanie OpenWrt. |

**Pierwsze wgranie:** instalator Windows x64 lub Debian 13 amd64 pobiera tylko wybrany plik `first-install.img`. Nie przesyłaj tego pliku jako zwykłej aktualizacji w fabrycznym panelu TP-Linka. Do późniejszej aktualizacji z działającego NexeliaWRT/OWC służy podpisany `sysupgrade.bin` i właściwy kanał aktualizacji w panelu. Obrazy nie zawierają konfiguracji naszej sieci, haseł ani kluczy SSH.

Instalator rozpoznaje aktywny bank i zapisuje nieaktywny, sprawdza odczyt danych oraz przełącza rozruch. U-Boot, firmware PHY i kalibracja nie są obiektami zapisu instalatora. Nie odłączaj zasilania; przed pracą zachowaj kopie. Błędna instalacja może uszkodzić urządzenie i wymagać UART do naprawy. Używasz na własne ryzyko; twórcy nie udzielają gwarancji zgodnie z odpowiednimi licencjami.

Zakres prób jest opisany w TESTS.md. RTM.08 działa po aktualizacji na fizycznym AX50. Mechanizm pierwszej instalacji przetestowano wcześniej sprzętowo z RTM.03/OWC.03. Nowe kontenery RTM.08/OWC.04 mają identyczne składniki jak odpowiadające im sysupgrade i przechodzą testy A/B na atrapach. Nie oznacza to pełnego testu fizycznej pierwszej instalacji nowymi spakowanymi aplikacjami. Pełny rozruch OWC.04 i pełne testy jego Wi-Fi/WAN pozostają do potwierdzenia.

Autorstwo: OpenWrt i LuCI contributors, Mateusz Przybylski (mordesku), Christian Schmidbauer (grische) i pozostali autorzy zachowani w źródłach. Nexelia odpowiada za własne poprawki, integrację, panel i pakiet wydania. Prawa do dalszej dystrybucji odrębnych blobów Wave600 i Ethernet PHY pozostają niepotwierdzone; szczegóły i odpowiednie noty w NOTICE.md. To niezależny projekt, bez poparcia TP-Linka ani projektu OpenWrt.

Projekt: [Nexelia](https://nexelia.pl/) · [Nexelia Git](https://git.nexelia.pl/nexelia/NexeliaWRT) · [Wsparcie rozwoju](https://buycoffee.to/nexelia).
