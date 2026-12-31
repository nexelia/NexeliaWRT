# AX50 Lantiq — 7.3.11

Odtwarzanie drugiej bazy dla macierzy Intel-MIPS/Lantiq × NexeliaWRT/OWC.
Baza kodu: beta/ax50-7.3 abfbeb567c. Toolchain i feedy jako wejścia
z dotychczasowego drzewa OWC a3508f4; prywatnych konfiguracji nie kopiować.
Przenosimy odświeżone generic patche 7.3.11 z Intel-MIPS; lantiq patche
wymagają odrębnego sprawdzenia. Żaden wynik nie został przetestowany na AX50.
Nie zmieniać publicznego stable i nie wykonywać flashowania.

Generic 7.3.11 patches nałożyły się; lantiq prepare zakończone kodem 0.
Profil obrazu: packer A/B v2 z kontrolem CRC i marginesu rozpakowania,
LZMA d18 oraz wyłączone KALLSYMS jak w RTM. DTB nie narzuca banku:
CONFIG_MIPS_CMDLINE_FROM_BOOTLOADER=y. Base-files w drzewie beta są stare;
docelowy composer ma zachować działające A/B helpers z OWC.04, nie bazowy
rootfs beta. Nie publikować bazowego world image jako produktu końcowego.

## Przegląd Daybreak 2026-12-31
Potwierdzono cal_dump w obu skomponowanych wariantach Lantiq. Interfejs
DEVICE_ATTR_RO pozwalał odczyt 0444. Ograniczyć do roota (0400) z kontrolą
CAP_SYS_RAWIO, przed kolejnym skomponowaniem przebudować sterownik.
Obecny obraz pozostaje niezmieniony; brak deklaracji testu fizycznego.
