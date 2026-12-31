# Walidacja serii 7.3.11

| Zakres | Wynik |
| --- | --- |
| Kernel Intel-MIPS / pakiety | pełny build; 49 pakietów kernel/kmod; podpisy i wspólne vermagic |
| Kernel Lantiq / pakiety | kernel i 53 pakiety kernel/kmod; podpisy i wspólne vermagic |
| Obrazy / 4 profile | podpisy, CRC, SHA-256, A/B v2 i limity mniejszych banków |
| Fullimage / 4 profile | sekcje identyczne z sysupgrade, CRC, rozmiary |
| Rootfs / 4 profile | QEMU MIPS HA, 16 odczytów, opt-in, filtrowanie źródła, wyłączenie |
| Panel / 4 profile | updater UI; właściwy produkt, port, motyw, kanał i istniejący klucz |
| Wspólny backend OTA | 10 testów, zapis zawsze atrapą |
| RTM.08 → RTM.09 Intel-MIPS | 4 testy starego klienta; A/B, pobranie i odrzucenia; zapis atrapą |
| OWC.04 → OWC.05 Lantiq | 5 testów po aliasie klucza; wykazana blokada przed naprawą; zapis atrapą |
| Poprawka OWC.04 | 6 scenariuszy strażnika, weryfikacja starego podpisu APK i instalacja aliasu w tymczasowym rootfs |

Każdy obraz ma validation.json z physical_boot_tested=false. Raporty nie
potwierdzają bootloadera, radia, Ethernet PHY, fizycznego zapisu NAND,
zachowania ustawień ani automatycznego rollbacku na rzeczywistym routerze.

Odtworzenie testów: AX50_HOST_TOOLS wskazuje staging_dir/host/bin;
python3 test-image-userspace.py OBRAZ...; python3 test-legacy-migration.py
STARY_SYSUPGRADE NOWY_SYSUPGRADE; python3 test-owc04-ota-compat.py
OWC04_SYSUPGRADE POPRAWKA_APK. Testy źródeł panelu/aktualizatora w scripts/.

Cztery stagingi OTA: weryfikacja rzeczywistych certyfikatów obrazów,
podpisów manifestów i not przeszła (ota-stage-02). Ucert musi mieć usign
w PATH. Bankowe symulacje instalatora: 5 scenariuszy na obraz, 20 łącznie.
Windows EXE: natywne CI 52870751919 success. Fizycznego flashowania nie było.
