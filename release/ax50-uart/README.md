# AX50 v1 EU: UART, obrazy i wybór metody instalacji

## Pliki wydania

- `*-sysupgrade.bin`: podpisana aktualizacja istniejącego zgodnego firmware,
  przez jego panel lub sysupgrade. To nie jest surowy wsad całego NAND.
- `*-first-install.img`: kontener kernel + rootfs dotychczasowego instalatora
  pierwszego wgrania. Nie zawiera U-Boota, PHY ani kalibracji. Sama obecność
  tego pliku nie oznacza potwierdzonej instalacji poleceniem U-Boot przez UART.
- `kernel.bin` i `rootfs.squashfs`: osobne składniki przeznaczone wyłącznie
  dla dopasowanego loadera/procedury. Nie zapisuj ich pod zgadywane offsety.
- Initramfs/probe: osobny obraz startujący z RAM, jeżeli został dołączony
  i zweryfikowany dla wydania. Nie instaluj takiej sondy do flasha.

Użytkownik wybiera metodę; instrukcja i manifest muszą odpowiadać konkretnemu
plikowi i wydaniu. Nie zmieniaj banku ani nie kasuj UBI przed sprawdzeniem
nazw, pojemności i kopii. Zachowaj unikalne dane urządzenia.

## Konsola UART

`uart-console.py` jest klientem konsoli, nie automatycznym flasherem.
Obsługuje Linux i Windows z Pythonem 3.10+ oraz pyserial. Nie otwiera portu
przy `--list`, nie wysyła automatycznie komend i nie resetuje routera.
Po otwarciu próbuje wyłączyć linie DTR/RTS. Sam adapter i sterownik mogą
zmieniać stan linii przy otwieraniu; nie łącz DTR/RTS z resetem urządzenia.

```sh
python3 -m venv .venv-uart
.venv-uart/bin/python -m pip install -r requirements.txt
.venv-uart/bin/python uart-console.py --list
.venv-uart/bin/python uart-console.py --port /dev/ttyUSB0
```

Windows: użyj `.venv-uart\Scripts\python.exe`, a jako port podaj np. `COM3`.
Połączenie konsoli używane w dotychczasowych próbach AX50 to 115200, 8N1,
bez sterowania przepływem. Wyjście: Ctrl+]. Nie podłączaj zasilania adaptera
(VCC) do płyty routera. Sprawdź poziomy logiczne oraz piny swojej rewizji;
nie stosuj interfejsu RS-232 bez konwersji poziomów.

## Zakres potwierdzenia

Historyczne próby UART/TFTP potwierdzały start oddzielnych obrazów RAM dla
7.3.7 i 6.18.67. Nie przenosimy tego wyniku automatycznie na kandydatów 7.3.11.
W bieżącym stanowisku most UART raportuje RX=0. Nie wykonano instalacji
RTM.10/OWC.06 przez UART. Nie ma obecnie potwierdzonego automatycznego loadera
UART dla tych czterech kandydatów; nie publikujemy zgadywanej sekwencji zapisu.

Do czasu próby sprzętowej dostępna jest konsola oraz weryfikowane składniki
obrazu. Pełna instrukcja zapisu UART i automatyczny loader wymagają osobnego
potwierdzenia rozruchu, wyboru banku, zapisu i odczytu kontrolnego.

## Odtwarzanie osobnych składników z podpisanego OTA

Suma wejściowa musi pochodzić z niezależnie zaufanego manifestu wydania:

```sh
python3 extract.py WYBRANY-sysupgrade.bin --sha256 SUMA_Z_WYDANIA --output nowy-katalog
```

Skrypt nie łączy się z routerem i nie zapisuje flasha. Odrzuca inny model,
zmieniony kontener, nieoczekiwane ścieżki, dowiązania i niezgodne składniki.
Sprawdzenie podanego SHA nie zastępuje niezależnego zaufania do manifestu.
