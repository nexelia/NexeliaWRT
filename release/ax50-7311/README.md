# AX50: Linux 7.3.11 — cztery warianty do testów

To zestaw kandydatów, nie potwierdzenie rozruchu na sprzęcie. Przeznaczenie:
wyłącznie Archer AX50 v1 EU. Publiczne kanały stable pozostają bez zmian.
Nie flashowano fizycznego routera podczas przygotowania tej serii.

| Baza | NexeliaWRT | OWC | Kernel | Zapas do limitu mniejszego banku |
| --- | --- | --- | ---: | ---: |
| Intel-MIPS | RTM.09 / Orbit | OWC.05 / standardowy LuCI | 3 074 079 B | 100 321 B |
| Lantiq | RTM.09 / Orbit | OWC.05 / standardowy LuCI | 2 906 510 B | 267 890 B |

Każdy profil ma podpisany sysupgrade i osobny kontener first-install.img.
Limity: kernel 25 × 126976 B, rootfs 119 × 126976 B. Oryginalny kernel
Intel-MIPS rósł przez przywrócone z RC5 KALLSYMS; zastosowano produkcyjne
ustawienie RTM bez zmiany funkcji i sterowników. Obie bazy zachowują własne
pakiety binarne i ABI, a wspólne składniki panelu są pakietami noarch.

## Instalacja i aktualizacja

- Pierwsze wgranie: instalator 0.3.0, wybór jednego z czterech wariantów.
  Program pobiera wybrany first-install.img. Szczegóły: installer/README.md.
- Działający NexeliaWRT RTM.08 Intel-MIPS: właściwy podpisany sysupgrade
  RTM.09 Intel-MIPS przez panel firmware. Po aktywacji nowego kanału stable
  tę samą wersję będzie można pobrać w dotychczasowym aktualizatorze online.
  Obecnie stable nie został przełączony na kandydata.
- Działający OWC.04 Lantiq: właściwy sysupgrade OWC.05 Lantiq przez panel
  firmware. OWC.04 ma dodatkowo błąd ścieżki do klucza aktualizatora online:
  oczekuje cccb68627c66a05a, podczas gdy jego zaufany klucz to ecf211b8430a9f3c.
  Pakiet ax50-owc04-ota-compat-1.0.0-r1.apk tworzy alias do istniejącego
  klucza. Jest podpisany dotychczasowym kluczem APK OWC.04. Nie dodaje obcego
  klucza i nie wyłącza sprawdzania podpisów. Przed instalacją sprawdza model,
  wersję OWC.04 i fingerprint. Inne systemy lub sprzeczny istniejący alias
  powodują odmowę instalacji. W panelu: System → Oprogramowanie → Prześlij
  pakiet, wybierz ten APK i zainstaluj. To naprawa istniejącego aktualizatora;
  samo jej zainstalowanie nie aktywuje jeszcze nowego stable na serwerze.
- NexeliaWRT ↔ OWC oraz Intel-MIPS ↔ Lantiq nie są automatyczną migracją.
  Nie podmieniaj kanału i nie wymuszaj odrzuconego obrazu. Przeniesienie
  konfiguracji między portami wymaga oddzielnego testu sieci.
- Historyczne Ultimate 1.1.3 bazujące na stock nie jest linią OTA RTM/OWC.

Przed aktualizacją pobierz kopię ustawień. Po restarcie sprawdź wersję,
LAN/WAN, DHCP, oba radia, AP/STA/relayd i integrację HA. Czysty system:
root, puste hasło; od razu ustaw własne. Zachowana konfiguracja może
zachować dotychczasowe hasło i adres. Nie używaj first-install.img jako
sysupgrade i nie wysyłaj tych obrazów do fabrycznego formularza TP-Linka.

## Co sprawdzono

- Intel-MIPS: pełny build i 49 spójnych pakietów kernel/kmod 7.3.11.
- Lantiq: kompilacja jądra i 53 pakietów kernel/kmod. Normalny kernel
  opakowany odtwarzalnym build-lantiq-kernel-image.py; raw i DTB identyczne
  z wynikami standardowego pipeline OpenWrt. Próba target/linux/install
  w niepełnym drzewie zatrzymała się na braku bazowego rootfs — nie jest
  opisywana jako udany world build Lantiq.
- Cztery obrazy: nagłówki/CRC, SHA-256, podpisy, limity obu banków, spójność
  modułów, brak starych katalogów /lib/modules i prywatnych ustawień.
- Cztery rootfs: HA uruchamiane przez QEMU user-mode z atrapami liczników,
  16 odczytów, kontrola źródła, opt-in klientów i wyłączenie. To test
  userspace, nie start jądra AX50 ani działanie fizycznych radii.
- Backend aktualizatora: 10 testów izolowanych. Interfejs: potwierdzenie,
  pobieranie bez instalacji i postęp według etapów. Dodatkowo wykresy,
  identyfikacja urządzeń, aliasy, polskie opisy i ACL/menu JSON.
- Stary klient RTM.08: oba banki, pobranie nowego obrazu i instalacja-atrapa;
  odrzucenie złego targetu, metadanych i uszkodzonego pliku.
- Stary OWC.04: te same testy protokołu po poprawce aliasu; wykazano odmowę
  oryginalnego klienta bez brakującego pliku klucza. Osobno testy strażnika
  poprawki i rzeczywista instalacja jej podpisanego APK w tymczasowym rootfs.

Do potwierdzenia na fizycznym AX50: rozruch każdego portu, LAN/WAN,
Wi-Fi, aktualizacja z zachowaniem konfiguracji oraz restart z A i B.
Nie obiecujemy automatycznego rollbacku bez testu konkretnego scenariusza.

## Budowanie i odtworzenie

Intel-MIPS: baza tagu ax50-v1-intel-mips-7.3.7-rc5, przypięte feedy i wejścia
w release/ax50-rc5, aktualizacja wersji/hasha i patchy w tej gałęzi.
Uruchom build-kernel-set.sh z katalogiem istniejących kluczy poza repo.
Lantiq: gałąź codex/ax50-lantiq-7.3.11, baza beta/ax50-7.3 abfbeb567c,
wejścia userspace OWC a3508f4, GCC 15.3.0 mips_interaptiv. Przygotowanie
7.3.11, target/linux/compile i package/kernel/linux/compile oraz moduły
zewnętrzne mają własne logi i wyniki. Nie używaj modułów Intel-MIPS w Lantiq.

compose-variants.py przyjmuje --build-tree, --base-image, --keys,
--output-dir (nowy katalog), --target intel-mips|lantiq,
--flavour nexeliawrt|owc i --version YYYY.MM.DD-RTM.09 lub -OWC.05.
Dla Lantiq można podać normalny --kernel-file z build-lantiq-kernel-image.py.
Bazowe rootfs są przypięte SHA-256: RTM.08 dla Intel-MIPS i OWC.04 dla Lantiq.
Wszystkie pakiety jądra są zastępowane nowym kompletem, z zachowaniem
produkcyjnych funkcji i dodaniem wspólnych aktualnych pakietów interfejsu.
Lantiq zachowuje dotychczasowy podpis całego obrazu i zaufanie OTA;
nowy zestaw APK ma dodatkowy publiczny klucz obecnego podpisującego Nexelii.
Klucze prywatne pozostają poza Git i poza archiwami wydania.

Następnie scripts/ax50-fullimage.py z gałęzi instalatora pakuje identyczne
sekcje do kontenera instalatora. Narzędzia testowe w tym katalogu wymagają
AX50_HOST_TOOLS wskazującego staging_dir/host/bin. Testy QEMU wymagają
qemu-mips oraz unshare/chroot działającego w przestrzeni użytkownika.

Źródła/autorzy/licencje OpenWrt, LuCI, portu Mateusza Przybylskiego i Nexelii
pozostają zachowane. Odrębne programy Wave600 i PHY: zachowaj wcześniejsze
noty publikacji RTM.08/OWC.04; nie przedstawiaj ich jako kodu Nexelii.
