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

## Korekta konfiguracji przed kolejną kompilacją

Porównanie pełnego .config z RTM.03 (bazą obecnego userspace) ujawniło
jedną różnicę KERNEL/TARGET: CONFIG_KERNEL_KALLSYMS=y odziedziczone z RC5,
podczas gdy RTM wyłącza tę opcję. Przywracamy konfigurację RTM bez zmiany
funkcji i sterowników. Przebudować pełny spójny zestaw kernel/kmod, a nie
sam nagłówek obrazu. Użytkownik rozszerzył zlecenie o przygotowanie kanałów
promocji WRT/OWC; inne projekty przekazuje Nexeliuszowi.

## Intel-MIPS RTM.09 — kandydat zbudowany

Przywrócenie CONFIG_KERNEL_KALLSYMS=n z produkcyjnego RTM rozwiązało rozmiar.
Nowy kernel 3074079 B mieści się w 25 LEB, zapas 100321 B. Porównanie
wszystkich opcji KERNEL/TARGET z RTM.03 wykazało zero różnic. Nie wycięto
funkcji ani sterowników. build-kernel-set.sh odtwarza tę korektę jawnie.

compose-rtm09.py zakończył się poprawnie. Prywatne wyniki:
~/.local/share/nexelia-ax50/kernel-7311/rtm09-candidate-02/:
- NexeliaWRT-AX50-v1-EU-7.3.11-RTM.09-sysupgrade.bin, podpis sprawdzony.
- odpowiadający first-install.img, identyczne komponenty/CRC/SHA-256.
- validation.json: 49 pakietów kernel/kmod 7.3.11, spójny vermagic,
  rootfs 9452806 B, brak prywatnych ustawień, physical_boot_tested=false.
- profile-validation.json i fullimage-validation.json oraz SHA256SUMS.
Nie opublikowano obrazów ani kanału OTA. To jeden z czterech wariantów.
Lantiq: /home/nexelia/Projekty/ax50-lantiq-7311, gałąź codex/ax50-lantiq-7.3.11,
commit d7b80ca82c. Przygotowanie 7.3.11 przeszło, kompilacja uruchomiona,
log lantiq-compile.log w powyższym prywatnym katalogu. Zbieraj wynik przed
kolejną kompilacją. Brak jeszcze Lantiq OWC/Nexelia i Intel-MIPS OWC.

GitHub default branch i Nexelia Git mają media kit i formularz raportów,
commit 7f36f69874. Ustawiono homepage do istniejącego wątku 54 i tematy
repozytorium. Użytkownik ma konto na eko i GH; brak na pozostałych forach.
Istniejący wątek eko: viewtopic.php?id=25466, autor zohan85, post 335768.
Należy edytować ten wątek, nie tworzyć duplikatu. W listopadzie dotyczył
starszego firmware Ultimate 1.1.3 bazującego na stock; nie utożsamiać jego
instrukcji instalacji z nowymi obrazami OpenWrt. Logowanie w przeglądarce
wymaga użytkownika; nie podano/nie pobierano hasła. Treść uzupełnienia w
publication/community/EKO-UPDATE.bbcode w drzewie ax50-public-rtm08.

## Cztery warianty i migracja — kandydaci

compose-variants.py zbudował intel-nexeliawrt-02, intel-owc-02,
lantiq-nexeliawrt-02 i lantiq-owc-02 w prywatnym katalogu kernel-7311.
Każdy ma sysupgrade, first-install, validation.json i sumy. Wspólne noarch
pakiety UI z obecnych źródeł; OWC używa Bootstrap, Nexelia Orbit. APK oraz
FW podpisy zweryfikowane. Lantiq FW podpisany oryginalnym kluczem OWC
(ecf211b8430a9f3c), kopia prywatna poza repo. APK ma dodatkowy aktualny
klucz Nexelii; stare zaufanie nie jest usuwane.

Cztery rootfs przeszły test-image-userspace.py (QEMU HA, UI, branding,
kanał/target/klucz, czyste ustawienia). Wspólne backend/UI tests przeszły.
Stary RTM.08: 4 testy migracji, oba banki i odrzucenia. OWC.04 ma brak
oczekiwanej ścieżki klucza; naprawa podpisanym ax50-owc04-ota-compat APK
(alias do jego istniejącego klucza). Strażnik sprawdza model i wersję;
6 scenariuszy i instalacja APK w rootfs przeszły. Po poprawce 5 testów
starego klienta OWC przeszło. Fizycznego flashowania nie wykonano.

Normalny Lantiq kernel 2906510 B, zapas 267890 B; odtworzony skryptem
build-lantiq-kernel-image.py i porównany bajtowo. Nie używać artefaktu
initramfs jako kernela flash. target/linux/install przerwał brak root-lantiq;
normalny snapshot został wcześniej prawidłowo skopiowany i wykorzystany.
Nie przedstawiać tego jako udanego world build całego Lantiq.

Instalator 0.3.0: katalog czterech obrazów, układ 2x2, self-test 4 profili,
silnik bez zmian. Pakiet Debian budowany w installer-030, log
installer-030-build-02.log. Workflow Windows tylko ręczny, checkout github.sha,
nowy tag wydania ax50-7311-rtm09-owc05-20261231. Jeszcze nie uruchomiono CI
Windows ani nie opublikowano tego zestawu. Stable nadal RTM.08/OWC.04.

## Instalator Debian gotowy; publikacja testowa

installer-030-build-03.log zakończony kodem 0: źródła, GUI, pobieranie,
portable oraz skompilowany program przeszły testy wszystkich 4 obrazów.
Gotowy DEB 0.3.0 i program przenośny w installer-030. Test skompilowanej
aplikacji używał osobnego XDG_CACHE_HOME z rzeczywistymi zweryfikowanymi
obrazami, ponieważ nowe publiczne URL jeszcze nie istnieją.
Kolejny krok: prerelease ax50-7311-rtm09-owc05-20261231, komplet obrazów,
poprawka i źródła, następnie ręczny workflow Windows z dokładnego commita.
Nie ustawiać prerelease jako latest/stable i nie zmieniać dotychczasowego OTA.

## OTA obu produktów i Daybreak — 2026-12-31

Użytkownik zatwierdził zachowanie instalatora 0.2.1 i prowadzenie własnych
kanałów OTA również dla nieoficjalnego OWC. Kompilacje instalatora 0.3.0 są
wyłącznie dodatkowym eksperymentem, nie wymaganym zamiennikiem dla OTA.
Prerelease ax50-7311-rtm09-owc05-20261231 opublikowany na GitHub: cztery
warianty, oba formaty, źródła i poprawka OWC04. Windows CI 52870751919
zakończony sukcesem. Nowe firmware nie przeszło fizycznego rozruchu.
Stable NexeliaWRT pozostaje RTM.08. Staging czterech kanałów OTA przeszedł
podpisy obrazów/manifestów, po dodaniu katalogu usign do PATH ucert.
Wynik prywatny kernel-7311/ota-stage-02; bez kluczy w repozytorium.
Użytkownik zlecił skan publicznego NexeliaWRT w Daybreak, wybrał Xhigh.
Zgłoszenie i wynik wymagają potwierdzenia narzędziem; jeszcze nie wykonane.

Kanał OWC /openwrt/stable.txt wdrożony atomowo w wcześniej pustym katalogu
serwera. Zawiera istniejący OWC.04 z oryginalnym podpisem; publiczny HTTPS,
podpis manifestu, rozmiar i SHA256 obrazu sprawdzone. Manifest Nexelia
pozostał RTM.08, kontrola przed/po i odczyt publiczny zgodne.
Daybreak Xhigh uruchomiony: wfr_4c9181bf4700792a3f624259d106efa4fcfab9cbe38c707dbe8e6880bab38b0d,
commit aaf6100c04943761c3dd056b1f1832ae12aed0d2, status running.
To skan publicznego repozytorium, nie binarnego firmware ani fizycznego sprzętu.
GitHub prerelease ma 21 załączników (w tym Windows ZIP i osobną sumę ZIP).
Nexelia Git: trwa kopiowanie do draft release 123, log forge-release/stage.log.
Nie deklarować kopii opublikowanej przed zakończeniem check/publish.

Publikacja zakończona: Nexelia Git release 123 live, prerelease, 21 plików.
https://git.nexelia.pl/nexelia/NexeliaWRT/releases/tag/ax50-7311-rtm09-owc05-20261231
Wszystkie załączniki pobrano i porównano SHA256 po stronie serwera. Publiczne
API potwierdziło komplet nazw/rozmiarów i brak draft; pobrany przez publiczny
HTTPS pakiet kompatybilności ma właściwy SHA256. Zmieniono transport z wolnego
wysyłania dev02 na pobranie publicznych załączników GitHuba przez OVH,
wyłącznie po dokładnym rozmiarze/SHA256 i z ograniczeniem hostów przekierowań.
Stare załączniki i instalator 0.2.1 pozostają bez zmian. Daybreak przy ostatnim
odczycie nadal running, brak raportu. Nowych obrazów nie flashowano.

## Wstrzymanie publikacji i przygotowanie testu fizycznego — 2026-12-31

Po zgłoszeniu czerwonego CI cofnięto RTM.09/OWC.05 do draft na GitHub
oraz Nexelia Git (release 123), zachowano 21 plików. Stable RTM.08/OWC.04
pozostały bez zmian. CI nie jest zielone: Lantiq all-kmods pyta o nowy
NXPWIFI_SDIO; package/base-files ma globalny guard AX50 psujący all-packages
na innych targetach; ath11k mirror hash mismatch; osobne pobrania toolchaina
zrywały się curl18. Nie naprawiono jeszcze tych problemów.

Użytkownik następnie zlecił wgranie na fizyczny AX50 i test funkcji,
z korektą: instalacja przez repo i menu routera; UART wyłącznie do obserwacji.
Aktualny AX50: 192.168.1.231, NexeliaWRT RTM.08 Intel-MIPS / 7.3.7, bank A.
Komputer niezależnie przez ASUS AiMesh eno1 192.168.1.249; eno2 bez linku.
Kopia prywatna: kernel-7311/physical-20261231-105059 pod local share.
Cztery pełne UBI banków A/B porównane z SHA256 routera, plus config backup.
Rootfs B ma 27299840 B; pierwszy skrypt zgłosił assertion zbyt małego limitu
20 MB po zapisaniu całego pliku. Niezależna kontrola wszystkich czterech
pełnych plików potwierdziła zgodność, niczego nie flashowano.

Obraz intel-nexeliawrt-02/RTM.09 sysupgrade SHA256
840fcc9638bfd8e0191b058062fba9944c23edb17723787895b60b28b32858da
przesłano do /tmp/nexelia-7311-sysupgrade.bin. Rzeczywisty validator routera:
valid=true, podpis i device match true, allow_backup=true; sysupgrade -T exit0.
Nie używać instalatora fabrycznego ani Lantiq do tej aktualizacji.

Udostępniono wydzielony /nexeliawrt/testing-7311/stable.txt i związane pliki
na Nexelia Git; oficjalny stable nie został zmieniony. Na samym AX50 zmieniono
wyłącznie base URL w /usr/libexec/nexelia-update na testing-7311; oryginał
w prywatnej kopii. Weryfikacji podpisów/modelu nie zmieniono. Po flashu
nowy plik z obrazu ma standardowy stable URL. Check na routerze pokazał
available RTM.09, właściwy digest i rozmiar 12534601 B.

UART /dev/ttyUSB0 CP2102, 115200 8N1, user potwierdził podłączenie AX50,
ale nasłuch odebrał 0 bajtów, także po kontrolnym wyjściu konsoli routera.
Proces uart-monitor.py tylko zapisuje prywatny log; 20 minut, session38307.
Nie deklarować potwierdzonego UART dopóki rzeczywiście nie przyjdą dane.
Zadano pytanie o TX routera -> RX adaptera i GND, odpowiedź oczekiwana.
Chrome tab164485584: http://192.168.1.231/cgi-bin/luci/admin/system/nexelia_update,
formularz logowania; potrzebne zalogowanie użytkownika. Nie wysłano jeszcze
polecenia instalacji ani restartu. Dalszy etap: potwierdzić UART, panel,
pobrać przez UI, zweryfikować gotowość, zainstalować i sprawdzić sprzęt.

## OTA: brak pamięci i poprawka widoku do kolejnego RTM

Użytkownik zalogował się w Chrome i sam rozpoczął próbę OTA RTM.09.
Backend dotarł do verifying, po czym zwrócił error=space przed zapisem.
RTM.08 / 7.3.7 nadal działał. W /tmp została moja ręcznie przesłana kopia
nexelia-7311-sysupgrade.bin (12244 KiB); OTA tworzy drugą własną kopię.
Po sprawdzeniu jej SHA256 usunięto tylko tę zbędną kopię. MemAvailable
wzrósł 73356->86136 KiB, /tmp Available 82368->94612 KiB. Nie zmieniano
progów bezpieczeństwa ani nie zatrzymywano usług. Check ponownie available.
Użytkownik poinformowany, że może ponowić próbę przez panel. Sam nie klikam
instalacji równolegle z użytkownikiem. Monitoring tylko odczyt przez SSH
co15s, session39226, do15min. UART session38307 wciąż 0 bajtów.

Użytkownik zgłosił znikający nagłówek karty po sprawdzaniu aktualizacji;
przeznaczył poprawkę do następnego RTM. Browser miał treść w DOM/AX,
widoczne computed style i brak JS errors, lecz screenshot górę pustą.
Zmieniono źródło UI (nie router i nie artefakty RTM.09): nagłówek/status
pozostają zamontowane, lista zmian wymieniana tylko przy zmianie podpisanych
danych, reszta odświeżana w oddzielnych slotach. PKG_RELEASE update=2.
Test UI sprawdza zachowanie nagłówka i rozwiniętej listy przez10polli,
obsługę potwierdzenia, download-only i prawidłowe etapy paska; passed.
Lokalny podgląd w rzeczywistym Chrome z tym samym CSS i atrapą RPC:
po Check i sekwencji Download->Ready nagłówek, opis i rozwinięte details
pozostały widoczne na screenshotach. To test lokalny, nie wdrożenie.
Preview tab zamknięty. Serwer127.0.0.1:18094 session32242 można zatrzymać.
Nie budowano nowego RTM ani nie nadpisano istniejących obrazów.

## Fizyczne RTM.09 uruchomione — 2026-12-31

Użytkownik ponowił OTA po zwolnieniu /tmp. Read-only watcher zarejestrował
verifying 11:04:58, rechecking 11:05:14, installing 11:05:30, offline11:05:55,
RTM.09/7.3.11 online11:09:16. Bank A, rootfsA, config zachowany.
physical-verification.json: readback kernel/root z NAND zgodny z obrazem,
pełny bank B niezmieniony; network/wireless/ax50_home identyczne SHA256.
Raport publiczny PHYSICAL-RTM09-20261231.md zawiera zakres i ograniczenia.
SAE+PMF klient5GHz, AP2.4aktywny, DNS/HTTPS,4CPU, brak błędów ECC/UBI,
backendpanelu i16metrykCGI potwierdzone. Nie potwierdzono jeszcze HA entities.
HA Chrome tab164485595 na192.168.1.250:8123 pokazuje login. Nie czytać tokenów
z profilu przeglądarki/Kiosku. Potrzebne logowanie użytkownika do dalszego
sprawdzenia odbioru. Użytkownik wyjaśnił, że komputer nie korzysta z LAN
AX50: nie zmieniać mu sieci i nie twierdzić, że przetestowano Ethernet.

Most UART: dokumentacja Nexelia-UART-LAN wyjaśniła ESPHome API/state na
192.168.1.220. API/diag działa, UART2ok115201baud, lecz RX=0 i historia pusta.
Surowy portUSB także0B. Nie mam logu rozruchu. Monitor38307 zakończył się
po20min. Watcher39226 zakończył się po rozpoznaniu7.3.11. Preview32242
zakończony i tablokalny zamknięty. Nie wykonywano instalacji przez UART.

Daybreak runwfr_4c9181bf4700792a3f624259d106efa4fcfab9cbe38c707dbe8e6880bab38b0d
jest completed, zakończony00:51:56UTC na commicieaaf6100c04, warning=null.
Findingslist:5, next_cursor=null (3high,1medium,1low). Nie oznaczano fixed.
High: uwierzytelnianie klucza HTTP przy stocklogin, TOCTOUcacheobrazu,
nieautoryzowana powłoka LAN w pierwszej instalacji. Medium: HAtelemetria
polega wyłącznie naIPźródła. Low: nieograniczone parsowanie stockbackup.
To raport skanera do weryfikacji, nie potwierdzona czystość wydania.
Wydania testowe nadal draft, stablestare. UIzmianyźródłowe1990db0546pushed;
CIzostajeosobnąotwartąpracą, nie deklarować zielonego.

## Audyt wszystkich zgłoszeń — 2026-12-31
Sprawdzono komplet 18 zgłoszeń Daybreak względem czterech rozpakowanych
obrazów RTM.09/OWC.05. EAD, unetmsg, RADIUS i DEU są nieobecne.
Lantiq zawiera cal_dump (DEVICE_ATTR_RO); wymaga ograniczenia diagnostyki.
Instalator wymaga trwałej kopii zweryfikowanych bajtów, ograniczeń parsera
oraz usunięcia niezaufanego logowania i nieuwierzytelnionej konsoli.
HA wymaga skoordynowanego uwierzytelniania po obu stronach; nie zmieniać
obecnej działającej konfiguracji urządzenia. Publikacja następcy zablokowana
przed testami poprawek. RTM.09 na fizycznym AX50 pozostaje bez zmian.

Poprawki instalatora: 5f6b7156ef (niezmienna kopia obrazu) i 079883f5ca
(wymagane istniejące uwierzytelnione SSH; usunięto stock crypto/config/Telnet).
Usunięcie parsera eliminuje również nieograniczone rozpakowywanie kopii stock.
Testy GUI oraz 20 scenariuszy A/B i odmów, podmiany pliku i błędnego SHA przeszły.
HA: token Bearer przez rzeczywisty HTTPS, bez fallbacku, zachowane 16 encji.
Test izolowanego CGI MIPS przeszedł; prawdziwa migracja HA nadal niewykonana.
Procedura: docs/AX50-HA-AUTH-MIGRATION.md. Nie publikować przed migracją/testem.

Dodatkowe bramki wydania: kontrola faktycznej listy APK/rootfs, obowiązkowy
podpis sprawdzony przeciw poprawnemu, niepodpisanemu i zmienionemu obrazowi
(dla 4/4 starych kandydatów). Composer następcy RTM.10/OWC.06 wykonuje te
kontrole oraz porównuje kod/dane pakietu Lantiq z przebudowanym modułem,
który ma cal_dump 0400 i wywołanie kontroli capability. Normalne OTA ma
prywatny staging; zabezpieczono też atomowe tworzenie pliku failsafe handoff.
Nie zamknięto legacy stage2/preinit bez osobnej oceny. Pełna macierz 18
zgłoszeń: docs/AX50-SECURITY-REVIEW-20261231.md.

Cztery kandydaty RTM.10/OWC.06 skomponowane do prywatnych katalogów
kernel-7311/next-*-01. Każdy przeszedł signature valid/unsigned/modified,
QEMU MIPS HA (16 odczytów), UI aktualizatora i kontrole profilu/kanału.
Lantiq: sprawdzono 0400+capable w ELF i identyczność .text/.data nowego APK.
Dodatkowo usunięto AutoAddPolicy i StrictHostKeyChecking=no z instalatora;
wymagany znany wcześniej klucz hosta. Instalator 0.3.1 ma status kandydata;
workflow Windows zachowuje artefakt Actions, nie publikuje go w wydaniu.
Push GitHub obu gałęzi potwierdzony. Nexelia Git ls-remote wskazuje e54300408c
oraz 1a737b1afe; ręczny helper mirror miał timeout lokalnego API OVH mimo
obecności obu gałęzi. Nie wymuszać push ani restartu usługi.

Aktualizator: 10 testów backendu i test UI po zmianie źródeł przeszły.
Instalator 0.3.1: budowa DEB oraz natywny workflow Windows 52950367126
uruchomione. Ten workflow nie publikuje pliku wydania. Nie deklarować
zakończenia Windows ani faktycznego flashowania nowymi kandydatami.

## Wynik etapu audytu i kandydatów
18/18 zgłoszeń sklasyfikowano: 7 dotyczy nieobecnych składników, 6 wymagało
zmian w instalatorze/HA/diagnostyce Lantiq, 5 ma już zabezpieczenia lub
wcześniejsze poprawki narzędzi/ścieżki wydania. Nie zamknięto zgłoszeń Daybreak.

Windows 0.3.1: workflow 52950889306 zakończył się SUCCESS; source tests,
PyInstaller, test gotowego EXE i zapis ZIP w Actions przeszły. Pierwszy run
52950367126 wykazał wyłącznie nieprzenośny test uprawnień POSIX na Windows;
poprawiono test i ponownie zweryfikowano całość. Debian 0.3.1: pakiet zbudowany,
test gotowego programu ze zweryfikowanym cache lokalnym przeszedł. Artefakty
prywatne w security-review-20261231, bez instalowania do systemu użytkownika.

Źródła firmware kandydatów e54300408c; późniejsze commity dotyczą instalatora,
raportu i testów. Manifest 4 kandydatów: release/ax50-7311/SECURITY-CANDIDATES-20261231.json.
Publicznego stable i routera RTM.09 nie zmieniono. Przed publicznym wydaniem:
rzeczywista migracja HA/TLS, fizyczne sprawdzenie nowych kandydatów, domknięcie
pełnego CI i podmiana katalogu instalatora na zatwierdzone finalne obrazy.

## Korekta zakresu instalatora od użytkownika
Użytkownik nie akceptuje zastąpienia instalatora stock → NexeliaWRT wersją
wymagającą gotowego SSH. Kandydat 0.3.1 nie jest zatwierdzonym następcą
publicznego 0.2.1. Nie podmieniać publicznego instalatora ani usuwać
pozostałych funkcji. Poprawki cache/SHA i testy zachować osobno od zmiany
sposobu uzyskiwania dostępu. Docelową obsługę stock trzeba zweryfikować
przez autoryzowaną metodę instalacji. W tym kroku nie zmieniono silnika.
Pokazano rzeczywisty interfejs Qt z taga ax50-installer-0.2.1; sam podgląd
nie ładuje silnika dostępu do routera i nie łączy się z urządzeniem.

## Dystrybucja bez zmiany instalatora + CI 1990db0
Użytkownik polecił zachować istniejące instalatory i dodać trzeci format
uruchamiany na pozostałych Linuksach z terminala. Pakowanie dotyczy
niezmienionego publicznego 0.2.1, nie kandydata SSH-only. Przygotować
reprodukowalny launcher Python/venv z instrukcją, bez zmian app/engine.
Użytkownik wskazał failed packages run 52945184176 (1990db0): przejrzeć
faktyczne błędy x86/malta i kontrolować je przed następnym pushem.
Nie traktować końcowych błędów Check packages jako niezależnych przyczyn.

CI 1990db0: artefakt x86 potwierdzał globalną blokadę EAD w base-files;
poprawiono zakres wcześniej. Przegląd ujawnił też globalny wymóg kluczy AX50
przy instalacji base-files i globalny rygor podpisu w append-metadata.
Zawężono oba do produkcyjnych profili AX50, zachowując ich obowiązkowe
podpisy i kontrole składu. X86/Malta odzyskują standardowe zachowanie upstream.
Nowszy run e543004 x86 padł jeszcze przed budową (curl 18 przy manifestach
z toolchainem). Przygotowano przypiętą lokalną kopię upstream workflow,
jedno pobranie manifestu do pliku, TLS i ograniczone retry. Test z prawdziwym
TLS i celowo urwanym pierwszym transferem przeszedł. Downloader źródeł
ponawia każdy transfer z nowym plikiem i nowym SHA, nie dopisuje odpowiedzi.
Oryginalne archiwa Cypress/Murata zweryfikowano z istniejącymi hashami.
Dla Cypress tar po rozpakowaniu jest identyczny bajt w bajt; nowa kompresja
zstd daje dokładnie sumę ea834f... widzianą w CI. Nie zmieniono MIRROR_HASH.

Trzeci format instalatora 0.2.1: dodano odtwarzalne archiwum Linux x86_64
Python/venv (glibc >=2.34, Python >=3.10). SHA
6d8740ec6947aafc78dc2e95db89fdad8b5c1c7fc94caebee0d0483f0051881c.
22 oryginalne pliki źródeł/licencji zachowane identycznie. Próba świeżego
venv, importy i start okna Qt bez działań na routerze przeszły; dwukrotna
budowa daje identyczne archiwum. GitHub upload zakończony. Nexelia Git:
trzy nowe dodatki przesłano i każdy zweryfikowano przez pobranie; końcowe
odczytanie status miało timeout API. Stare DEB/EXE/katalogi bez podmiany.

Polityka wydania: źródła, gotowe OTA i osobne składniki/manual UART.
Dodano klienta konsoli UART oraz weryfikowane wyodrębnianie kernel/rootfs
z zaufanego SHA OTA. Testy konsoli na atrapach bez wysyłania komend przeszły.
Nie nazywać tego automatycznym flasherem UART. Diagnostyka ESP nadal RX=0;
fizyczna instalacja UART i instrukcja zapisu nowych kandydatów niepotwierdzone.

Lokalna kompilacja package/base-files z produkcyjnymi kluczami zakończona
kodem 0; przygotowanie obu pakietów firmware z oryginalnych archiwów także
kodem 0. Preflight profili/podpisów/niepełnego pobierania/TLS przechodzi,
actionlint nie zgłasza błędów. Do kosztownej macierzy CI dodano te kontrole
jako wymagane needs. Natywny rezultat nie zastępuje nowego pełnego runu GH.

Linux2: po teście Ubuntu zidentyfikowano zależność pycparser 3.12 od Pythona
>=3.11; dla Pythona 3.10 launcher wybiera 3.11. Dodano wymagane biblioteki
Qt do testu CI i rozszerzono --check o QtWidgets/QtGui. Obie macierze Python
3.10/3.13 na Ubuntu 22.04 przeszły, run 52970379289 SUCCESS. Linux2 źródła
instalatora nadal 22/22 niezmienione; SHA paczki ce8328ba...; publikacja GH
zakończona, Nexelia Git przyjąła i zweryfikowała trzy pliki (id 120, 36 assets).
Przygotowano też identyczny EXE z oryginalnego ZIP-a (SHA f1ac864b...), bez
przebudowy; upload GH i mirror w toku. Nowy packages run 52969967012:
preflight i setup x86/Malta SUCCESS, build/check obu platform w toku.

Domknięcie publikacji: Linux2 i osobny EXE są na GitHubie oraz Nexelia Git.
EXE na Nexelia Git przesłano istniejącym ograniczonym do NexeliaWRT tokenem
serwera; poświadczenie nie opuszczało OVH. Każdy nowy załącznik zweryfikowano
przez odczyt i SHA-256. Wydanie Forgejo id 120 ma 38 załączników. Wolny odczyt
listy wydań i Basic Auth powodował timeouty helpera; nie restartowano usług,
nie tworzono nowych poświadczeń i nie zmieniano uprawnień. GitHub ma opis
trzech formatów i bezpośrednie linki. Stare DEB, EXE z ZIP-a i obrazy zachowane.

CI po publikacji: run 52969967012 nie dotarł do kompilacji. x86 przerywał
pobieranie manifestu 10 140 505 B (curl 18/28); Malta dostała HTTP 500 przy
pobieraniu SDK. Dodano ograniczone próby HTTPS z wznawianiem związanym
z silnym ETag/Last-Modified i alternatywnym oficjalnym endpointem OpenWrt.
Kontrole GPG/SHA-256 pozostają wymagane. Lokalne testy rzeczywistego kroku
CI przez TLS: zerwany transfer, HTTP 500, zmiana ETag i wrapper mirror PASS.
Pełny preflight i actionlint PASS. Rzeczywisty transfer manifestu x86 po
120 s przerwał się przy 6 454 774 B, następnie wznowił i zakończył kodem 0,
plik ma 10 140 505 B. Nie jest to jeszcze potwierdzenie pełnej macierzy GH.
Nowy push zastępuje nieaktualny run; cancel-in-progress nie wyłącza testów.

Aktualizacja korespondencji 31.12: odpowiedź w istniejącym wątku NAND/Wave600
wysłana do Johna, Aleksandra i Davida, CC Christian i Martin; osobna odpowiedź
w istniejącym wątku do Mateusza. Zawierają źródła, raport fizycznego RTM.09,
publiczne RTM.08/OWC.04 i instalator 0.2.1 w trzech formatach, prośbę o testy
oraz życzenia noworoczne. Nagłówki SENT/thread/In-Reply-To potwierdzone.
Nie podano roboczego 7.3.11 jako publicznego pliku do pobrania.
Przegląd wykrył przestarzałe stwierdzenia dokumentacji o publikacji 7.3.11
i statusie kandydata instalatora. Aktualizuję opisy bez zmiany obrazów,
dotychczasowego instalatora ani kanałów OTA.
Ponowna kontrola w tym etapie: updater backend 10/10 PASS; cztery gotowe
RTM.10/OWC.06 userspace 4/4 PASS (QEMU MIPS HA, 16 metryk, opt-in, TLS/token,
UI aktualizatora, profile/kanały/klucze, menu/ACL i czyste ustawienia).
Pierwsze wywołanie userspace nie miało projektowego QEMU w PATH; po wczytaniu
istniejącego ~/Projekty/env.sh kontrola przeszła dla wszystkich czterech.
CI run 52974620367: Malta ponownie zatrzymała się przed kompilacją, gdy
57 MB toolchain nie ukończył pobierania w ośmiu próbach; zachowane logi
potwierdzają wznawianie. Nie obchodzono weryfikacji ani nie zmieniano hashy.
Brak nowego potwierdzonego błędu działania firmware w tym zestawie testów;
testy sprzętowe i migracja HA pozostają otwarte. Nie flashowano routera.

Nowy etap RTM.10: użytkownik zlecił poprawienie pobierania CI, fizyczną OTA
na AX50 i test działającej integracji HA przed publikacją. Stan routera:
RTM.09 / 7.3.11 / bank A, uptime 4 h, MemAvailable 90240 KiB, SSH dostępne.
HA 192.168.1.250:8123 odpowiada, przeglądarka wylogowana; poproszono tylko
o zalogowanie w otwartej karcie, bez hasła w czacie. Nie zmieniono routera.
CI: faktyczny transfer Malta 57 MB robi postęp, ale dotychczasowe 8×120 s
kończy się za wcześnie przy zaobserwowanej przepustowości. Wprowadzam
ograniczony całkowity budżet 45 min i do 32 prób z wznawianiem; zachowuję
TLS/GPG/SHA i odrzucanie zmienionego zasobu. Rozszerzam test >8 przerwań.
HA dostęp odzyskany bez użytkownika: Chrome ma sesję pod homeassistant.local,
nie IP. W istniejącym File editor można wykonać polecenia w kontenerze.
Odczyt Core API potwierdził 16 encji AX50 z aktualnymi danymi. Nie odczytano
ani nie kopiowano tokenów przeglądarki. Standardowy REST nie ma per-endpoint
CA: potrzebny jawnie przypięty certyfikat serwera. Przygotowuję mały komponent
HA dodający wyłącznie wskazany nie-CA certyfikat o zgodnym SHA do domyślnego
kontekstu TLS (weryfikacja nazwy i CERT_REQUIRED pozostają). To zachowuje
istniejący REST i identyfikatory encji; nie wyłącza TLS. Pierwszy test będzie
na osobnym CGI-probe, przed flashowaniem i zmianą publicznego stable.
Migracja HA przed flashowaniem: przygotowano indywidualny leaf (CA:FALSE,
SAN IP routera) i token wewnątrz HA; token przekazano na dev02 wyłącznie
przez TLS z niezależnie przypiętym odciskiem serwera tymczasowego. Sekrety
nie były wypisywane. Certyfikat i token skonfigurowano na routerze, nowy
CGI uruchomiono jako osobny probe. Próba z HA: 16 pól po weryfikowanym TLS,
brak/zły token 403. Core HA zrestartowany po uprzedzeniu; komponent zaufania
załadowany, 16 istniejących sensorów ma dane. Docelowy HTTPS REST reload 200.
Cztery pełne woluminy A/B zapisano prywatnie i porównano SHA z urządzeniem.
UART monitor działa, RX nadal 0; nie deklarować śladu rozruchu. Testowy kanał
RTM.10 jest wdrażany osobno od stable, przed fizyczną OTA. Żadnego flashowania
w tym etapie jeszcze nie wykonano.
RTM.10 zainstalowany przez widoczny panel LuCI z kanału testowego repo.
Po powrocie: 7.3.11, RTM.10, NAND bank A. Odczyty kernel/root zgodne z obrazem
SHA a494ad4b...; pełne bank B unchanged. Network/wireless/HA/uhttpd i oba
pliki TLS mają te same sumy. ECC=0 na 7 MTD, bad PEB=0, UBI ro_mode=0.
HA po OTA: HTTPS 16 pól; HTTP/brak tokenu/zły token 403; 16 encji dostępnych
z uptime nowego rozruchu. SAE+PMF/HE80 na 5GHz, AP 2.4GHz na phy0-ap0,
DNS/HTTPS repo i brama ping 3/3 poprawne. Trwa 10 próbek obserwacji po 30s.
Stary klient RTM.08 → RTM.10: 4 testy passed i 1 nie dotyczy, oba banki
w symulacji. UART RX0, bez potwierdzonego logu. Publiczny stable nadal RTM.08.
Zestaw wydania ma 4 signed OTA, 4 paczki surowych komponentów UART, raporty,
HA TLS ZIP i narzędzia konsoli/ekstrakcji; brak nowego first-install RTM.10.
Pierwsza instalacja zachowanym 0.2.1/RTM.08, następnie OTA, bez zmiany silnika.
CI run52979333240: Malta toolchain+GPG/SHA zakończone sukcesem, LLVM w toku;
x86 toolchain w toku. Nie ogłaszać całej macierzy jako success.
Brama sprzętowa RTM.10 Intel-MIPS zakończona: 10 próbek sieci 10/10, zero
kernel faults, uptime rosnący 287→591 s. HA Core 2026.12.2 po >10 min nadal
16 encji i świeży uptime=604 s z HTTPS. Strona aktualizacji po Sprawdź
zachowała nagłówek/listę; po instalacji rozpoznała oczekiwane RTM.10.
Przygotowano 21 plików wydania (116.1 MiB) wraz ze źródłami obu portów,
4 OTA i 4 UART parts, HA TLS i narzędziami, instrukcjami i SHA256SUMS.
Publikacja: tylko NexeliaWRT Intel-MIPS może być aktywowane jako stable;
pozostałe trzy warianty wyraźnie eksperymentalne, bez zmiany ich kanałów.
Pełna niezwiązana z AX50 macierz pakietów x86/Malta nadal w toku.
Publikacja zakończona: tag ax50-7311-rtm10-owc06-20261231, commit204753632f.
GitHub i Nexelia Git mają 21 publicznych załączników. GH API digest/rozmiary
21/21 zgodne, mirror odczytał i zweryfikował SHA wszystkich plików. Podpisany
stable NexeliaWRT Intel-MIPS przełączony atomowo na RTM.10; pozostałe kanały
bez zmian, poprzedni manifest zachowany. Anonimowy curl pobrał manifest i
cały obraz, usign i SHA poprawne. Python-urllib bez UA dostaje CF1010, lecz
istniejący UA instalatora Nexelia-AX50-Installer pobiera sumy HTTP200; nie
osłabiano WAF. Router ze zwykłego kanału raportuje current=RTM.10. Panel
po Sprawdź pokazuje najnowszą wersję i zachowuje nagłówek/listę.
CI52979333240: oba toolchainy i GPG/SHA przeszły; obecnie oba zadania pobierają
LLVM. Cała macierz nie jest jeszcze zakończona. Tymczasowe serwery parowania
i monitor UART zatrzymano; probe CGI zniknął przy OTA. HA dostęp i migracja
zapisane bez sekretów w lokalnej notatce zgodnie z żądaniem pamiętania dostępu.
