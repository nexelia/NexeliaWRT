# Przejście AX50 z Linux 7.3.7 na 7.3.11

## Zakres

Następca NexeliaWRT RTM.08 zachowuje obecny panel i funkcje, a aktualizuje
jądro Intel-MIPS, zgodne moduły i sterowniki. Wariant 6.18 pozostaje osobną
linią. Archiwalne wydania oraz ich sumy nie są zmieniane.

Linux 7.3.11: https://www.kernel.org/
ChangeLog: https://cdn.kernel.org/pub/linux/kernel/v7.x/ChangeLog-7.3.11
Archiwum: https://cdn.kernel.org/pub/linux/kernel/v7.x/linux-7.3.11.tar.xz
SHA-256 z oficjalnego sha256sums.asc:
8113b22d40f3b971283e134e5c666b3ad7f3874d9c1e9bbc0356ca3ff6cfc65e

## Kolejność

1. Odtworzyć przypiętą bazę Intel-MIPS i feedy użyte przez działający obraz.
2. Zaktualizować numer i hash jądra. Sprawdzić cały stos poprawek generic
   i intel-mips; naprawiać konflikty na podstawie kodu, bez wymuszania patchy.
3. Przebudować kernel, wszystkie jego moduły i sterowniki dla AX50.
4. Zintegrować bieżące źródła panelu, OTA i funkcji RTM.08. Nie wracać
   do starego interfejsu RC5 ani starego zapisu tylko do banku A.
5. Zbudować podpisany sysupgrade A/B v2 i fullimage do pierwszego wgrania.
   Sprawdzić komponenty, limity mniejszego banku, podpisy i zgodność ABI.
6. Wykonać testy programu, A/B na atrapach i uruchomienia możliwe w QEMU.
   Rozruch Malta nie stanowi testu płyty AX50 ani jej Wi-Fi/PHY.
7. Przygotować nową wersję kanału i katalogu instalatora. Publikować jako
   gotowe dopiero po odpowiednich testach; próbę fizyczną zaplanować osobno.

## Odtworzenie bazy

Źródło: tag ax50-v1-intel-mips-7.3.7-rc5, commit
02389b361eef27eb168afffcda83b37e788904ac. Przypięte feedy i skrypty
są w release/ax50-rc5/. Nie zastępować tej bazy aktualnym HEAD OpenWrt.
Do odtworzenia wejść służy prepare-code.sh; build.sh odtwarza historyczny
RC5 i jego końcowe porównania nie są testem nowego wydania.

Materiały podpisu i odrębne programy Wave600/PHY pozostają poza Git.
Dotychczasowe noty i autorstwo pozostają obowiązujące.

## Dostosowanie poprawek

Usunięto przestarzały pending-7.3/791-tg3-Fix-DMA-allocations-on-57766-devices.patch.
Od 7.3.8 kod upstream zawiera nowszą poprawkę tego samego problemu:
3814dc660178b3629454a9f3321cb8f73d9e1e8d (upstream
686b8dbcedf8773dc505f9f315a0551c0bca70a3), „tg3: Don't fail probe if 31-bit
coherent DMA mask is unsupported”. Sprawdzono rzeczywisty kod 7.3.11:
test_dma_mask dla BCM57766 i powrót do persist_dma_mask, gdy maska 31-bitowa
nie jest obsługiwana. Starego obejścia nie należy wymuszać na nowym kodzie.
