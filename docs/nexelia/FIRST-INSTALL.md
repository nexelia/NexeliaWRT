# Archer AX50 v1 EU · pierwsza instalacja / first installation

[Polski](#polski) · [English](#english) · [RC5](RTM.md) · [Pliki / Downloads](DOWNLOADS.md)

## Polski

**Masz panel TP-Link? Nie wgrywaj pliku RC5.** Do pierwszej instalacji
bez UART potrzebny jest jeszcze sprawdzony sposób uruchomienia instalatora.
Na 21 grudnia 2026 nie mamy takiej ścieżki z fabrycznego AX50 v1 EU.
Jeśli zależy Ci na zawartości banku A, nie próbuj aktualizacji z B.

### Sprawdź plik bez podłączania routera

1. Na etykiecie urządzenia znajdź oznaczenia **Archer AX50**, **v1** i **EU**.
   Dla innego modelu, wersji lub regionu przerwij.
2. Pobierz [ax50-check.html](ax50-check.html) przyciskiem pobierania
   surowego pliku i otwórz zapisaną stronę w przeglądarce. Działa offline.
3. Wskaż rodzaj panelu i wybierz **jeden** plik. Jeśli widzisz LuCI,
   ale nie masz potwierdzenia banku A i obsługi `ax50-a-v1`, wybierz
   **Inny panel lub nie wiem**.

Strona sprawdza rozmiar i SHA-256 na podstawie listy sześciu plików. Dla RC5
przeglądarka dodatkowo [sprawdza podpis Ed25519](https://developer.mozilla.org/en-US/docs/Web/API/SubtleCrypto/verify)
dołączonej listy `SHA256SUMS` i porównuje sumę obrazu z właściwym wpisem.
Klucz publiczny usign `cccb68627c66a05a`, podpis i lista pochodzą z
[wydania RC5](https://github.com/nexelia/NexeliaWRT/releases/tag/ax50-v1-intel-mips-7.3.7-rc5).
Zaufanie do strony zależy od miejsca jej pobrania. Jeśli przeglądarka
nie może potwierdzić podpisu, zatrzymaj się.

Sprawdzenie listy nie obejmuje wewnętrznego podpisu obrazu. Przy aktualizacji
nadal trzeba potwierdzić ten podpis, model i aktywny bank. Strona niczego
nie instaluje, nie łączy się z routerem i nie wysyła plików. Schemat banków
przedstawia wynik emulacji dla wybranego systemu. Nie odczytuje stanu
Twojego urządzenia.

| Co masz | Co można zrobić |
| --- | --- |
| Fabryczny TP-Link lub zmodyfikowany B | Zostaw działający system. W emulatorze kontrola odrzuciła RC5. |
| Zgodny NexeliaWRT w A | Zrób kopię ustawień poza routerem. Użyj kabla LAN i kontroli aktualizacji w LuCI. Sprawdź podpis i model. Przerwij przy każdym ostrzeżeniu. Nie wymuszaj zapisu. |
| Dowolne inne OpenWrt | Najpierw potwierdź zgodność z aktualizatorem dla tego modelu. Nazwa systemu i wygląd LuCI nie wystarczą. |
| Beta 2 6.18.67 lub 7.3.7, profil [OpenWrt #27455](https://github.com/openwrt/openwrt/pull/27455) | Wyłącznie start w RAM. Tych obrazów nie wolno wgrywać do flash. |
| Plik TP-Link ZIP lub BIN | To wydanie producenta. Nie instaluje NexeliaWRT ani OpenWrt. |

### Aktualizacja sprawdzona z RC3 przez LuCI

**Tylko dla zgodnego NexeliaWRT w A.** Najpierw zapisz kopię ustawień poza
routerem. W LuCI przejdź do **System → Kopia zapasowa / Firmware**.
W angielskim interfejsie jest to **System → Backup / Flash Firmware**.
Wybierz **Wgraj obraz...** i porównaj wyświetloną sumę SHA-256 z
[podpisaną listą](DOWNLOADS.md). Jeśli pojawi się błąd lub ostrzeżenie,
wybierz **Anuluj**, nawet gdy przycisk **Kontynuuj** jest dostępny.

W emulatorze przeszliśmy z `2026.12.18-rc3` do `2026.12.19-rc5` w obu
wariantach. Domyślna opcja **Zachowaj ustawienia i bieżącą konfigurację**
przygotowuje kopię. **Odznaczenie jej usuwa konfigurację.** Po takim
zapisie trzeba skonfigurować router od nowa. Próba z testowym wpisem
nie gwarantuje przeniesienia wszystkich ustawień, pakietów lub usług.
Utrata zasilania podczas zapisu może unieruchomić router. Nie zakładaj
automatycznego powrotu do B.

### Co sprawdziliśmy 21 grudnia

Uruchomiliśmy oprogramowanie użytkowe MIPS z [paczki TP-Link EU 1.1.2
Build 20251022](https://www.tp-link.com/pl/support/download/archer-ax50/)
w [QEMU Malta](https://www.qemu.org/docs/master/system/target-mips.html).
Przeglądarka korzystała z oryginalnego panelu w odizolowanej sieci. NAND
128 MiB działała w pamięci, z sześcioma odtworzonymi wolumenami UBI.

- Panel po starcie z A i po starcie z B odrzucił RC5 (10 005 314 B)
  przy sprawdzaniu długości. Przed przyjęciem pliku producenta nie odnotowano
  operacji zapisu UBI. Wynik nie rozstrzyga, jak przebiegłyby dalsze kontrole.
- Ten sam panel przyjął oryginalny obraz. Z B zapisał jądro i system plików
  do A, a z A do B. Sprawdziliśmy odczyt wszystkich sześciu wolumenów.
  Kopia zmodyfikowanego B 1.1.4 przeszła osobne próby kontrolera pliku
  i wyboru banku. Pełny test WWW dotyczył wydania 1.1.2.
- Oba kontrolery pliku odrzuciły też obrazy RAM Beta 2 6.18.67 i 7.3.7.
  W czterech próbach nie zmienił się żaden z sześciu wolumenów. Obrazy
  podano wyłącznie do kontroli pliku. To osobne wydania od profilu
  z [OpenWrt #27455](https://github.com/openwrt/openwrt/pull/27455).
- Powtórzyliśmy próbę z pełnym RC5 w wirtualnym A i TP-Link 1.1.2 w B.
  Przed próbą porównaliśmy wszystkie bajty czterech wolumenów systemowych.
  Panel B odrzucił RC5, po czym aktualizacja plikiem producenta zastąpiła
  RC5 w A. Wszystkie cztery pozostałe wolumeny zachowały zawartość.
- W dziewięciu próbach kontroli pliku sprawdziliśmy 1.1.2 z A i B oraz
  kopię 1.1.4 z B. Każdy z tych wariantów odrzucił RC5 i lokalny obraz
  OpenWrt z PR #27455
  (`722af18`, 13 996 325 B). Oryginał TP-Link przeszedł kontrolę.
  Żaden z tych dziewięciu testów nie zmienił wolumenów. Strona rozpoznaje
  tylko tę konkretną kompilację z PR. Inne kompilacje mogą mieć inną sumę.
  W QEMU uruchomiliśmy programy z tego obrazu RAM na osobnym jądrze
  Malta 6.18.67. Nie sprawdziliśmy tu rozruchu jądra AX50 ani sieci na sprzęcie.
- W dwóch dodatkowych sesjach z panelem TP-Link 1.1.2, z A i z B,
  wybraliśmy kolejno RC5, obraz RAM z PR #27455 i oryginał. Dwa razy
  na sesję pojawiło się „Unable to upgrade”. Dziennik potwierdził obie
  odmowy. Pierwszy zapis nastąpił dopiero po przyjęciu oryginału.
  Osobno wydobyliśmy archiwum startowe z gotowego pliku z PR i powtórzyliśmy
  10 kontroli jego programów w QEMU. Wyniki były identyczne z testem
  wykonanym bezpośrednio z drzewa kompilacji.
- Na zgodnym RC3 w A polecenie `sysupgrade -T` przyjęło RC5 i odrzuciło
  obraz TP-Link. Kontrole podpisu i modelu przeszły. Aktualizator RC3
  zapisał nowe A i wyczyścił `rootfs_data`. Z nowego SquashFS uruchomiliśmy
  powłokę RC5. Odczyt B i `data_vol` pozostał zgodny z danymi początkowymi.
  Ten test obejmował świeże ustawienia.
- Osobno wykonaliśmy pełną aktualizację przez LuCI. RC3 uruchomiło się
  z wirtualnego rootfsA, a po zatwierdzeniu obrazu rzeczywiste `procd`
  i `sysupgrade` przeszły do pamięci RAM. Po zapisie odczyt 6 wolumenów
  był zgodny z próbą bezpośrednią. Plik TP-Link odrzucono i anulowano.
  Sprawdziliśmy też eksperymentalną zmianę formularza, która blokuje
  kontynuację po takiej odmowie. Zmiana nie jest częścią wydanego RC5.
- Przy domyślnej opcji LuCI sprawdziliśmy obecność archiwum na UBIFS
  i nagłówek gzip. W osobnej próbie `sysupgrade -b` z RC3 wykonał kopię.
  Po aktualizacji sprawdziliśmy zgodność archiwum bajt po bajcie, a
  `sysupgrade -r` z RC5 odtworzył fikcyjny wpis UCI. Plik spoza listy
  kopii się nie przeniósł. Odczyty pięciu wolumenów poza `rootfs_data`
  były takie same w wariantach z zachowaniem ustawień i bez niego.
- W kolejnym teście skrypt startowy RC5 `80_mount_root` automatycznie
  odtworzył ten wpis. Po zmianie wartości i ponownym zamontowaniu
  systemu z pustym `/tmp` pozostała nowa wartość. Sprawdziliśmy usunięcie
  archiwum i gotowość UBIFS. Malta nie ma diod AX50. Końcowa funkcja
  sterowania nimi i usługa `done` zwróciły kod 1. Te dwa cykle montowania
  nie obejmowały rzeczywistego restartu urządzenia.

### Kiedy instalator już działa w RAM

**Próba w emulatorze.** Nie ustaliliśmy, jak uruchomić instalator z panelu
TP-Link bez UART. W tej serii QEMU uruchomiło bezpośrednio środowisko
RAM. Odtworzyliśmy w nim sytuację po aktualizacji producenta, z dwiema
kopiami jądra i systemu plików 1.1.2 EU oraz fikcyjnymi danymi. Wirtualna
maszyna miała 224 MiB RAM. Przyjęliśmy sześć wolumenów i start z A.
Rozmiary na poszczególnych routerach mogą się różnić.

- Jądro RC5 ma 3 502 976 B. W tym układzie `kernelA` miał 25 bloków
  (3 174 400 B). Aktualizator rozszerzył go do 28 bloków, zapisał A
  i wyczyścił ustawienia. Z nowego systemu plików uruchomiliśmy powłokę.
  Pełne odczyty sześciu wolumenów były zgodne dla trzech metod zapisu.
  Sprawdziliśmy bezpośredni zapis, LuCI i polski kreator w QEMU.
  Jądro i system plików TP-Link w B oraz dane w `data_vol` pozostały bez zmian.
- W kreatorze plik producenta zatrzymał się przed wysłaniem. Plik
  testowy o rozmiarze RC5 miał inną sumę, więc zapis pozostał niedostępny.
  Anulowanie po poprawnej kontroli usunęło plik tymczasowy. Następnie
  powtórzyliśmy wybór i zatwierdziliśmy zapis w emulatorze.
  Kreator jest częścią laboratorium. Strona do sprawdzania plików
  udostępniona wyżej działa wyłącznie offline.
- Mając trzy wolne bloki, aktualizator ukończył zapis. Przy dwóch lub
  zerze odmówił przed pierwszą zmianą. Instalator testowy zatrzymał się
  też po anulowaniu, przy nieznanej nazwie wolumenu i po wykryciu
  danych innych niż przygotowany wzorzec.
- Przy oznaczeniu B lub braku ścieżki do aktywnego systemu aktualizator
  RC5 odmówił. W dwóch niezależnych kontrolach `sysupgrade -T` przy
  oznaczeniu A zwrócił 0, przy B zwrócił 1. Podpis i model przeszły
  kontrolę w obu przypadkach. RC5 obsługuje aktualizację wyłącznie w A.
  Nie uruchamialiśmy RC5 z B.

### Co uruchomiło się po instalacji w emulatorze

QEMU usuwa symulowaną pamięć NAND po wyłączeniu. W trzech nowych
maszynach odtworzyliśmy sześć wolumenów z plików wejściowych. Ich
rozmiary i sumy SHA-256 zgadzały się z odczytami po instalacji przez
kreator, przez LuCI i bezpośrednio z RAM. Oryginalny `/sbin/init`
uruchomił się z wirtualnego A na jądrze Malta 7.3.7.

- Bez kart sieciowych uruchomiły się usługi RC5. System utworzył
  zapisywalną warstwę UBIFS na `rootfs_data`. Pięć pozostałych
  wolumenów, w tym oba wolumeny B, zachowało swoje sumy.
- W osobnej próbie przeglądarka zalogowała się do LuCI i otworzyła
  widoki stanu oraz aktualizacji. Potwierdziliśmy sumy skryptów obu
  widoków. Na tej stronie nie przesyłaliśmy kolejnego obrazu.
- W odizolowanej sieci drugi gość MIPS otrzymał adres przez DHCP
  i trasę domyślną. Potwierdziliśmy dzierżawę na serwerze, odpowiedzi
  na ping oraz formularz logowania LuCI na kliencie.

Wyniki powtórzyły się na drugiej kompilacji jądra Malta. Pozostaje
do sprawdzenia rzeczywisty start jądra GRX500 z NAND po instalacji.

Nie zmieniaj rozmiarów wolumenów ani parametrów startowych na routerze
na podstawie tej symulacji. Obrazy RAM 6.18 oraz sonda diagnostyczna
pozostają poza procedurą zapisu.

Emulacja używa jądra Malta i testowej tożsamości sprzętu. Pakiet EU wybrał
domyślny profil 5553 (US). Jedno żądanie statusu panelu na sesję zakończyło
się HTTP 500. Nie emulowaliśmy kompletnego GRX500, rozruchu nowego jądra,
automatycznego powrotu do B ani zaniku zasilania. Fizyczny AX50 pozostał
bez zmian. [Odzyskiwanie TP-Link](https://www.tp-link.com/pl/support/faq/1482/)
opisuje użycie wydania producenta. Nie potwierdza instalacji RC5.
Archiwalny kontener Alpha 3 oparty na [porcie Mateusza Przybylskiego](https://github.com/mordesku/openwrt-tp-link-ax50)
również nie jest plikiem do fabrycznego panelu.

## English

**Using the TP-Link interface? Do not upload RC5.** As of 21 December 2026,
we have no verified first installation without UART from stock AX50 v1 EU.
If A must be preserved, do not start an update from B.

1. Check **Archer AX50**, **v1** and **EU** on the label. Stop if any differ.
2. Download the raw [ax50-check.html](ax50-check.html) file. Open your saved
   copy in a browser and select English. The page works offline.
3. Select the current interface and choose one file. If you have LuCI but
   cannot confirm active bank A and `ax50-a-v1` support, select **Other
   interface or unsure**.

The page compares size and SHA-256 against six known files. For RC5
it also [verifies the Ed25519 signature](https://developer.mozilla.org/en-US/docs/Web/API/SubtleCrypto/verify)
on the bundled `SHA256SUMS` and checks the relevant file entry. The usign
public key `cccb68627c66a05a`, list and signature come from the
[RC5 release](https://github.com/nexelia/NexeliaWRT/releases/tag/ax50-v1-intel-mips-7.3.7-rc5).
Use a copy of the page from a trusted source. Stop if your browser cannot
verify the signature.

The checklist covers the signed list. Verify the embedded image signature,
device and active bank separately during the update. The diagram shows
emulated behavior for your selection. This page sends nothing, never
contacts the router and cannot install an image. On a compatible bank-A
installation back up settings off-device, use Ethernet and check the upgrade in LuCI.
Stop on any warning. Never force a flash. Beta 2 images and the
[OpenWrt #27455](https://github.com/openwrt/openwrt/pull/27455) profile are
for RAM boot only. TP-Link ZIP and BIN files cannot install NexeliaWRT.

### Updating from compatible RC3 in LuCI

Back up settings off-device. Under **System → Backup / Flash Firmware**,
choose the image and compare the displayed SHA-256 with the
[signed list](DOWNLOADS.md). On any warning or error choose **Cancel**
even if the Continue button is available. In emulation we tested both
options from `2026.12.18-rc3` to `2026.12.19-rc5`. The **Keep settings**
checkbox is selected by default and requests a backup. **Clearing it
erases your configuration.** You will need to set up the router again
in that case. A test setting cannot establish compatibility for all
settings, packages and services. Power loss during a write can leave
the router unbootable. Do not rely on failover to B.

### Test scope on 21 December

- We ran the original MIPS userspace and web panel from [TP-Link EU 1.1.2
  Build 20251022](https://www.tp-link.com/pl/support/download/archer-ax50/)
  in isolated QEMU Malta guests with 128 MiB of simulated NAND and six UBI
  volumes. RC5 failed the length check from either bank before any UBI write.
  This result does not establish how later checks would behave.
- The panel accepted the original vendor image. Starting from B it wrote
  the kernel and root filesystem to A. Starting from A it wrote to B.
  All six volumes were read back. Separate file and bank selection tests
  used a modified 1.1.4 bank-B copy. The web tests used 1.1.2.
- Both file checkers rejected the Beta 2 6.18.67 and 7.3.7 RAM images.
  All six volumes stayed unchanged in all four checks. We only ran the
  file check. The Beta 2 releases are separate from the profile in
  [OpenWrt #27455](https://github.com/openwrt/openwrt/pull/27455).
- We repeated the web test with a full RC5 in virtual A and TP-Link 1.1.2
  in B. We compared every byte of the four firmware volumes before the test.
  The panel running from B rejected RC5. A subsequent vendor update replaced
  RC5 in A. The other four volumes retained their contents.
- In nine separate file checks, 1.1.2 on either bank and the 1.1.4 copy
  on B rejected RC5 and a local OpenWrt PR #27455 build (`722af18`,
  13,996,325 bytes). Each accepted the vendor file. No volumes changed.
  The checker recognizes that exact local build. Other builds may differ.
  The RAM image’s original init and user space ran in QEMU with a separate
  Malta 6.18.67 kernel. The AX50 kernel and physical network remain untested here.
- In two additional TP-Link 1.1.2 web sessions, starting from A and B,
  we selected RC5, the PR #27455 RAM image and the original vendor file
  in that order. Each session showed “Unable to upgrade” twice. The log
  confirmed both rejections. UBI writes began only after acceptance of
  the original. We also extracted the initial filesystem from the built
  PR image and repeated the ten QEMU checks of its programs. The results
  matched those from the build tree.
- On compatible RC3 in A, `sysupgrade -T` accepted RC5 and rejected TP-Link
  firmware. Native signature and board checks passed. The RC3 updater
  wrote A and cleared `rootfs_data`. A shell ran from the newly mounted RC5
  filesystem. B and `data_vol` were unchanged. This used fresh settings.
- A separate end-to-end LuCI run used RC3 on virtual rootfsA. The original
  `procd` and `sysupgrade` switched to RAM. All six volumes matched the
  direct test after writing. TP-Link firmware was rejected and cancelled.
  We also tested an experimental form that disables Continue on rejection.
  This change is separate from the published RC5.
- With LuCI defaults, the kernel confirmed a staged file with a gzip
  header on UBIFS. In a separate test RC3 made a `sysupgrade -b` backup.
  After the update we checked the archive byte for byte and used RC5
  `sysupgrade -r` to restore a synthetic UCI entry. A file outside the
  backup list was absent. All five volumes other than `rootfs_data`
  were identical with and without the backup.
- In another test the RC5 `80_mount_root` startup hook restored the test
  entry automatically. After changing the value and remounting with an
  empty `/tmp`, the new value persisted. We confirmed the archive was
  consumed and UBIFS was ready. Malta has no AX50 LEDs. The final LED
  function and the `done` service both returned 1. The two mount cycles
  did not include rebooting a physical device.

### Once an installer is already running in RAM

**Emulator test only.** We have no verified way to start an installer
from stock TP-Link without UART. QEMU launched the RAM environment directly.
We populated both virtual banks with the 1.1.2 EU kernel and filesystem
and used synthetic data volumes. This model assumes 224 MiB of RAM,
six volumes and an A boot context. Actual router layouts can differ.

- The RC5 kernel is 3,502,976 bytes. The emulated `kernelA` initially had
  25 blocks (3,174,400 bytes). The updater grew it to 28 blocks, wrote A
  and cleared the settings. A shell ran from the newly written filesystem.
  The direct update, LuCI and a Polish wizard in QEMU produced matching
  readback hashes for all six volumes. Both TP-Link volumes in B and
  `data_vol` remained unchanged.
- The wizard rejected the vendor image before upload and stopped a test
  file of the correct length with a different digest. Cancelling removed
  the staged file. We repeated file selection and confirmed the virtual
  write. The wizard is part of the lab. The public file checker above
  runs offline and has no write function.
- The write succeeded with exactly three free blocks. With two or zero,
  the updater stopped before writing. Our test installer also stopped on
  cancellation, an unknown volume name and unexpected settings data.
- RC5 declined the image in a B context and with an unspecified root.
  In two separate preflight runs `sysupgrade -T` returned 0 for A and
  1 for B. Signature and board checks passed in both. The RC5 updater
  only supports A. We did not boot RC5 from B.

### Starting RC5 after the simulated installation

The simulated NAND disappears when QEMU exits. In three fresh guests
we reconstructed six volumes from the inputs. Sizes and SHA-256 hashes
matched the readbacks from the wizard, LuCI and the direct RAM installer.
The original `/sbin/init` ran from virtual bank A on a Malta 7.3.7 kernel.

- RC5 services started without any network cards. The first boot created
  a writable UBIFS overlay on `rootfs_data`. The other five hashes,
  including both B volumes, stayed unchanged.
- In a separate test the browser logged in to LuCI and opened the status
  and firmware pages. Both view scripts matched the expected hashes.
  No further image was submitted in this session.
- A second MIPS guest on an isolated network obtained a DHCP lease and a
  default route. We confirmed the lease on the server and received ping
  replies and the LuCI login form on the client.

We repeated these results with a second build of the Malta kernel.
Booting the GRX500 kernel from physical NAND after installation remains
untested here.

Do not resize volumes or change boot settings on a router based on this
simulation. The 6.18 RAM builds and the read-only diagnostic probe remain
outside the write tests.

This lab used a Malta kernel and synthetic hardware identity. With no private
factory configuration the EU package used profile 5553 (US). One status
request per web session returned HTTP 500. Full GRX500 emulation, booting
the written kernel, failover and power loss were outside this test.
No physical router was changed. [TP-Link recovery](https://www.tp-link.com/pl/support/faq/1482/)
describes vendor firmware. The archived Alpha 3 container based on
[Mateusz Przybylski's port](https://github.com/mordesku/openwrt-tp-link-ax50)
is also unsuitable for a stock web upload.

## Testy strony / Page tests

From the repository root with Node.js supporting Web Crypto Ed25519, Playwright and Chromium available,
run `node docs/nexelia/tests/ax50-check.cjs`. Optionally set `CHROMIUM` to
the browser executable. Offline tests verify the signed manifest even
without a local firmware image. With `RC5` they also check file selection,
rejection, interrupted verification and unavailable Ed25519 support.
Provide any of these environment variables as absolute paths for more cases.

| Variable | Local file |
| --- | --- |
| `RC5` | Intel-MIPS 7.3.7 RC5 sysupgrade, also checked renamed and with a one-byte change |
| `VENDOR_ZIP`, `VENDOR_BIN` | EU 1.1.2 Build 20251022 original ZIP and extracted BIN |
| `RAM_618`, `RAM_737` | [Beta 2](DOWNLOADS.md) 6.18.67 and 7.3.7 RAM images |
| `RAM_PR` | Exact local OpenWrt #27455 build above, only for RAM, also checked with a misleading filename |
| `UNLISTED` | A different file, for example RC3 |
