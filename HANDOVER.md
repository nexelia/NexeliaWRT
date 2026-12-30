# AX50 — aktualizacja Linux 7.3.11

## Potwierdzony zakres: cztery warianty

Użytkownik zastąpił plan ośmiu wariantów decyzją: rozwijać Intel-MIPS
i Lantiq na 7.3.11, a następnie aktualizować obie bazy do nowszych jąder.
Na każdej bazie utrzymujemy NexeliaWRT i OWC. Linia 6.18 jest archiwalna.
Nie scalać obu portów w jeden obraz i nie publikować cross-port OTA bez
osobnego testu migracji. Kompilacja Intel-MIPS nadal trwa; ostatni etap
to toolchain/gcc/final. Brak gotowych nowych obrazów i testu fizycznego.

## Wynik kompilacji i nowe wymagania migracji

Pełna kompilacja Intel-MIPS zakończyła się kodem 0; build-kernel-set.sh
potwierdził wersję jądra i podpisy pakietów. Composer zatrzymał się przed
utworzeniem wydania: kernel 3379591 B przekracza mniejszy bank 3174400 B
o 205191 B. RTM.08 kernel ma 3067000 B, oba używają słownika LZMA 262144 B.
Nie podnosić limitu ani nie publikować tego wyniku jako zgodnego z A i B.
Log: compose-01.log w prywatnym katalogu roboczym. Katalog candidate-01
istnieje po przerwanym składaniu; kolejną próbę wykonać do nowego katalogu.

Użytkownik wymaga migracji obecnych użytkowników na nową linię. Zbadano
RTM.08 nexelia-update: stały adres kanału, podpisany NEXELIA-1, target
intel-mips/xrx500, produkt NexeliaWRT, numer RTM. Nowy kernel tej samej
bazy nie wymaga poluzowania kontroli; zachować istniejący punkt wejścia
OTA. Wymagania i macierz ścieżek: docs/AX50-MIGRATION-7311.md. Nie są
jeszcze wdrożoną ani fizycznie przetestowaną migracją OWC/cross-port.

Rozeznanie miejsc promocji i szkice PL/EN: publication/7311/OUTREACH.md.
Nie wysłano zewnętrznych postów ani wiadomości. Użytkownik prosił o szukanie
miejsc zwiększenia zasięgu; publikację konkretnych postów uzgodnić osobno.

Użytkownik zlecił aktualizację jądra i projektu. Wydanie kernel.org 7.3.11
z 23 grudnia 2026 potwierdzone w oficjalnym indeksie i ChangeLog.
Izolowana gałąź codex/ax50-kernel-7.3.11 bazuje na źródłach rzeczywiście
użytego Intel-MIPS RC5: tag ax50-v1-intel-mips-7.3.7-rc5,
commit 02389b361eef27eb168afffcda83b37e788904ac.

Publiczny RTM.08 i instalator 0.2.1 pozostają bieżącym wydaniem do czasu
walidacji następcy. Nie nadpisywać istniejących plików wydania. Nie flashować
routera ani nie zmieniać kanału stable w ramach przygotowania kompilacji.

Plan: docs/AX50-LINUX-7.3.11.md. Zachować panel Orbit, funkcje RTM.08,
OTA i format A/B v2. Kernel oraz wszystkie moduły muszą pochodzić z tej
samej nowej kompilacji; nie mieszać kmod z 7.3.7 i 7.3.11. Klucze istniejącej
serii są poza repozytorium i nie mogą trafiać do źródeł ani logów.

## Stan po odtworzeniu patchy

Archiwum 7.3.11 pobrano i sprawdzono SHA-256. Po zastąpieniu starego obejścia
tg3 pełne przygotowanie źródeł przeszło. Odświeżono 201 patchy narzędziem
quilt 0.69. Test verify-refresh.py używa dokładnych preimages quilt i porównuje
wyniki starych oraz nowych patchy; sprawdza identyczność wynikowych bajtów
oraz nakładanie nowych patchy bez fuzz i przesunięć.

Do profilu obrazu przeniesiono używane w wydaniu LZMA d18 i bieżący packer
A/B v2. Źródła czterech składników Nexelii przeniesiono z a9d900fae6.
Pełna kompilacja działa z istniejącymi kluczami serii poza repozytorium.
Katalog wyników: bin/targets/intel-mips/xrx500. To zestaw bazowy; docelowy
RTM.09 składa compose-rtm09.py z podpisanego RTM.08 i wszystkich 49 nowych
pakietów kernel/kmod. Skrypt nie był jeszcze wykonany na gotowych wynikach.
Nie publikować bazowego rootfs RC5 jako nowego RTM.09.

Prywatne logi i dane robocze: ~/.local/share/nexelia-ax50/kernel-7311/.
Sesja kompilacji: world.log; wyniki testu patchy: verify-refresh.log.
Nie dodawać untracked firmware/*.bin, version, version.date ani __pycache__
do Git. Publiczny stable i fizyczny router pozostają bez zmian.
