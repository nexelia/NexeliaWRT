# Dystrybucja AX50: źródła, gotowe obrazy i wybór drogi instalacji

Każde wydanie ma podawać rewizję źródeł i gotowe pliki wraz z SHA-256.
Użytkownik wybiera metodę; opis nie może utożsamiać wszystkich formatów.

## Instalatory hosta

Dotychczasowe 0.2.1 pozostaje zachowane. Dostępne formaty:

- Debian amd64: istniejący DEB.
- Windows x64: istniejący EXE, zarówno w ZIP-ie, jak i osobno. Samodzielny
  EXE jest identyczny z plikiem z oryginalnego ZIP-a; SHA-256
  `f1ac864b96ae59535910e86f0b7dfeff1a82b9cb0f35382e188e07347003964b`.
- Inne współczesne Linuksy x86_64/glibc: `linux2` z launcherem Python/venv.
  Weryfikacja obejmuje Debian 13 lokalnie oraz Ubuntu 22.04/Python 3.10 i 3.13
  w zakończonym sukcesem runie 52970379289. Nie deklarujemy ARM/Alpine ani
  testów każdej dystrybucji. 22 oryginalne pliki źródeł/licencji są identyczne.

Paczka linux2 ma SHA-256
`ce8328ba26b66fdd8a63bfd4c73b0bc16d63f900d20db0bb39090f5ecb61da05`.
Pierwszy start pobiera zależności do prywatnego venv, kolejne używają tego
samego środowiska. Zmiany dotyczą opakowania i zależności hosta, nie silnika
instalacji. Starszą paczkę linux1 zachowano historycznie; zalecana jest linux2.

## Obrazy

- Podpisany sysupgrade: OTA przez panel właściwego kanału istniejącego firmware.
- First-install: kontener kernel/rootfs dotychczasowego instalatora.
- Składniki UART: osobny kernel i rootfs z manifestem źródłowego obrazu.
- Sonda/initramfs: tylko RAM, jeżeli jest osobno zbudowana i sprawdzona;
  nie traktować jej jako trwałego obrazu NAND.

RTM.10/OWC.06 obejmuje cztery warianty NexeliaWRT/OWC × Intel-MIPS/Lantiq
7.3.11. NexeliaWRT Intel-MIPS RTM.10 jest opublikowane i aktywne w swoim
kanale po fizycznej OTA i rzeczywistej migracji HA. Pozostałe trzy warianty
są eksperymentalne; ich kanałów stable nie przełączono. Raport i instrukcja:
`release/ax50-rtm10`. Pierwsza instalacja zachowanym 0.2.1/RTM.08, następnie OTA.

## UART

`release/ax50-uart` zawiera klienta konsoli i ekstraktor składników obrazu.
Testy ekstrakcji 4/4, złego SHA i istniejącego katalogu, także z python -O,
przeszły. Konsolę sprawdzono na atrapach: listowanie nie otwiera portu,
DTR/RTS są wyłączane przed open, brak automatycznych komend zapisu.
To nie jest potwierdzony automatyczny flasher. Aktualne stanowisko zgłasza
RX=0; nie wykonano na nim fizycznej instalacji nowych kandydatów przez UART.
Instrukcji U-Boot nie przenosić z historycznych sond RAM do trwałego zapisu.
