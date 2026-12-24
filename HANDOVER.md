# Archer AX50 v1 EU — Home Assistant

## 24 grudnia 2026, przed zmianą

Punkt wyjścia to gałąź beta/ax50-6.18. W urządzeniu z czystym systemem
HA wykrył adres w DHCP, ale odczyt REST kończył się HTTP 404. Osobny
wpis OpenWrt ubus nie otrzymał dostępu do stacji. Lokalne obrazy OWC.02
i RTM.02 nie mają dodatkowego CGI ani dedykowanej reguły get_clients.
Nie zmieniono routera, instalacji HA, reguł dostępu ani banków.

Użytkownik wybrał plugin wbudowany w oprogramowanie z przełącznikiem.
Plan obejmuje domyślnie wyłączony dodatek LuCI, jeden dozwolony adres
serwera w sieci lokalnej i zachowanie ścieżki oraz 16 identyfikatorów HA.
Konfiguracja instalacji i materiały podpisujące pozostają poza Git.
Próby wykonujemy w odizolowanym środowisku bez wgrywania oprogramowania
do działającego punktu dostępowego. Obrazy testowe i publikacja stabilna
są osobnymi etapami.

## 24 grudnia 2026, gotowe do próby sprzętowej

Profil Archer AX50 v1 zawiera luci-app-ax50-home. Na czystym systemie
obie opcje są wyłączone. Plik /etc/config/ax50_home jest konfiguracją
pakietu. Przy zachowaniu konfiguracji aktualizacja może zachować włączenie.

### Obsługa

1. W LuCI otwórz System → Home Assistant. Wybierz Włącz integrację.
2. Podaj stały prywatny IPv4 serwera HA. Zapisz i zastosuj. Ustawienie
   obowiązuje dla kolejnych żądań bez restartu. Wyłączenie blokuje odczyt
   i pozostawia konfigurację. HA może nadal odpytywać wyłączony dodatek.
3. Istniejący REST może używać tej samej ścieżki /cgi-bin/nexelia-ax50.
   Przy nowej instalacji otwórz LuCI przez adres IPv4 routera, pobierz
   nexelia_ax50.yaml i umieść obok configuration.yaml. Element listy rest
   to `- !include nexelia_ax50.yaml`. Nie duplikuj istniejących wpisów.
   Sprawdź konfigurację i przeładuj integrację RESTful.
4. Opcjonalna lista stacji AP 2,4 GHz wymaga także atrybutu stations
   w sensor.ax50_clients. Zawiera MAC, sygnał i liczniki. W razie potrzeby
   zastąp stary plik eksportem z włączoną opcją. Nie zmieniono logowania
   do niezależnego ubus. Wyłączenie nie kasuje historii w HA.

Odczyt działa w zaufanej sieci lokalnej po HTTP. Filtr adresu źródłowego
nie uwierzytelnia kryptograficznie serwera. Nie przekierowuj portu do WAN.
Nieobecne interfejsy i czujniki mogą nie zwracać wartości. Pełny zestaw
zakłada łącze klienckie na radiu 1 oraz AP na radiu 0.

### Budowa i próby

Do zwykłej kompilacji użyj profilu tplink_archer-ax50-v1 z LuCI i sprawdź
CONFIG_PACKAGE_luci-app-ax50-home=y po make defconfig. Osobny skrypt
scripts/ax50-home-build.sh przyjmuje katalog gotowej kompilacji OWC.03
(z narzędziami, skryptami A/B v2 i materiałami do podpisu), jej podpisany
sysupgrade oraz nowy katalog wynikowy. Potrzebuje unsquashfs i Python 3.
Tworzy lokalny wariant testowy OWC.04 oraz pakiet APK dla OpenWrt.
Nie instaluj na fabrycznym TP-Linku. Przed instalacją sprawdź zgodność
wersji, formatu A/B i podpisów. Nie wymuszaj instalacji.

Weryfikacja OWC.04 zakończona pomyślnie. Podpis APK sprawdzony kluczami
z bazowego obrazu, podpisy obu obrazów zweryfikowane, kontrola A/B i
porównanie jądra 6.18.67 poprawne. Nie przeprowadzono pełnej kompilacji
od zera ani startu na urządzeniu. Do powtórzenia testów rozpakuj element
root z archiwum sysupgrade przy użyciu unsquashfs bez dev/console.

- scripts/ax50-home-test.py KATALOG_ROOTFS używa statycznego qemu-mips,
  unshare i chroot. Sprawdzono rzeczywiste UCI i BusyBox z obrazu oraz
  symulowane liczniki i iw, 16 wartości, filtrowanie i oba przełączniki.
- scripts/ax50-home-yaml.py KATALOG_ROOTFS [STARY_REST_YAML] wymaga
  Node.js, Jinja2 i PyYAML. Oba eksporty przeszły test, w tym brak danych
  i zgodność identyfikatorów oraz jednostek z Nexelia HOME.
- Pozostaje test LuCI na fizycznym AX50 oraz sprawdzenie bieżących odczytów
  w HA po włączeniu. Nie opublikowano OTA i nie wykonano flashowania.

## NexeliaWRT RTM.04 z Home Assistant i OTA — rozpoczęcie

Użytkownik zlecił wbudowanie dodatku OWC.04 również w NexeliaWRT i
przeprowadzenie aktualizacji online. AX50 nadal zgłasza RTM.03 w A.
SSH kluczem nexelia_ax50_rest działa. Kanał HTTPS stable.txt nie został
dotąd opublikowany (na OVH katalog kanału jest pusty). Przygotować
RTM.04 na bazie podpisanego RTM.03, zachować jądro i konfigurację,
zweryfikować podpis obrazów i pakietu oraz pobieranie z działającego
AX50. Instalację użytkownik chce wykonać z panelu pod prowadzeniem.
Nie uruchamiać zapisu NAND w ramach sprawdzenia/pobierania.

### RTM.04 gotowe do pobrania OTA

Obraz 2026.12.24-RTM.04, SHA-256
271d44c4210f9ef872b2dee82ab54e7e2261eeae83bd36ac3a24c0147dcc716e,
9575246 B. Podpisano istniejącym kluczem cccb68627c66a05a. Weryfikacja
ucert i APK poprawna; jądro identyczne z RTM.03, manifest ax50-ab-v2,
limity obu banków i sumy części poprawne. Skrypt budowy korzysta z
prywatnego katalogu podpisującego i narzędzi hosta istniejącej kompilacji.
Test QEMU MIPS rzeczywistych BusyBox/UCI obrazu: 16 odczytów, filtr
źródła, oba przełączniki PASS. Eksport YAML LuCI: PASS, oba warianty,
jednostki, identyfikatory, brakujące dane i walidacja adresów.
Fizyczny AX50 nadal RTM.03 A: validate_firmware_image valid=true,
allow_backup=true i poprawne podpisy; sysupgrade -T exit 0. Nie
wykonano flashowania ani restartu. Przygotowano podpisany kanał AB
do istniejącej ścieżki /updates/ax50-v1-eu/nexeliawrt. Aktualizator
w działającym obrazie zapisuje aktualny bank z RAM, zachowując drugi.
Podczas kontrolowanej aktualizacji użytkownik zachowuje konfigurację.
Nowy dodatek domyślnie wyłączony, aktywacja w System → Home Assistant.

### Kanał online uruchomiony i sprawdzony z AX50

Opublikowano podpisany RTM.04 pod dotychczasową ścieżką HTTPS na
git.nexelia.pl; stable.txt przełączono po obrazie. Katalog wersji zawiera
źródłową poprawkę, odnośniki do kodu, instrukcję i wyniki testów.
Dotychczasowe kanały były puste; nie zastępowano wcześniejszego obrazu.
AX50 wykrył available, pobrał plik przez swój rzeczywisty aktualizator,
zweryfikował go i zgłosił ready. Nadal /etc/ax50-release=RTM.03.
Nie uruchomiono install ani sysupgrade zapisującego NAND. Panel LuCI
otwarto w przeglądarce do samodzielnego logowania i instalacji.
Po restarcie wymagana kontrola RTM.04, usług sieciowych i dodatku HA.
Integracja wymaga włączenia i aktualnego prywatnego adresu HA.

## RTM.05 — panel aktualizacji: rozpoczęcie

Użytkownik zlecił listę zmian i opcje Sprawdź aktualizacje, Pobierz oraz
Pobierz i zaktualizuj. Przy drugiej opcji potwierdzenie nastąpi przed
pobraniem, a instalacja dopiero po poprawnej weryfikacji. Lista zmian
będzie podpisana istniejącym kluczem i związana z wersją i SHA obrazu.
RTM.04 pozostaje aktywnym kanałem; RTM.05 przygotować bez zmiany kanału
i bez zapisu routera. AX50 nadal RTM.03 przy rozpoczęciu.

### RTM.05 — zakończenie prób przed instalacją

Obraz 2026.12.24-RTM.05, 9575246 B, SHA-256
4529069ae98014574ab237497e3d5b127303ed4990e5e865209979930bd35dfb.
Jądro zachowano z RTM.04/RTM.03. Do rootfs włączono nowy panel i worker
weryfikujący podpisane opisy zmian powiązane z wersją i SHA obrazu.
Pobierz nie instaluje; upgrade po potwierdzeniu pobiera i instaluje
wyłącznie po pełnej weryfikacji. Pasek: fazy orientacyjne, realne bajty
pobierania, zapis i restart bez pozornego procentu.

Osiem testów odizolowanego workera PASS: A/B, pobierz bez zapisu,
pobierz+instaluj, uszkodzony obraz, odrzucenie walidacji, podpis opisu,
opis innego obrazu, rzeczywiste bajty i wykrycie przerwania. Wszystkie
operacje flash w tych testach są atrapami. Test UI Node PASS: przyciski,
potwierdzenie, rozdzielenie pobierania i instalacji, brak procentu
podczas zapisu. Status JSON sprawdzono rzeczywistym MIPS jshn/BusyBox
przez QEMU. Podpisy obrazu, APK i kanału oraz tożsamość plików rootfs
ze źródłami poprawne. Fizyczny AX50 uruchomił już RTM.04, następnie
zweryfikował RTM.05: valid=true, allow_backup=true, sysupgrade -T exit0.
Nie zapisano RTM.05 na NAND. Przygotowano nowy podpisany kanał z opisem.

### RTM.05 — publikacja i próba odczytu na sprzęcie

Kanał stable wskazuje RTM.05. RTM.04 został uruchomiony na AX50, jego
dotychczasowy aktualizator potwierdził available RTM.05. Nowy worker
RTM.05 uruchomiono tymczasowo z osobnym katalogiem /tmp, wyłącznie
w trybie check/status: prawidłowo odebrał i zweryfikował opis zmian
z publicznego serwera. Test wykrył brak twardych dowiązań plików notes
w głównym katalogu kanału; dodano je i poprawiono skrypt deploy.
Po poprawce rzeczywisty MIPS/jshn zwrócił pełny opis UTF-8.
Nie zmieniono zainstalowanych plików RTM.04 ani nie wykonano zapisu
RTM.05. Nowy panel będzie dostępny po aktualizacji do .05.

## RTM.06 Orbit — rozpoczęcie

Użytkownik zatwierdził cztery rendery całego panelu: Przegląd, Wi-Fi,
Aktualizacje, Home Assistant. Wdrażamy wspólny motyw wszystkich stron
Nexelia WRT oraz tę samą renderowaną sylwetkę AX50 z podglądu.
AX50 pracuje na RTM.05. Zbudować i sprawdzić motyw na rzeczywistych
formularzach LuCI, zachowując ACL, walidację, oryginalne autorstwo LuCI
i funkcje. Przygotować podpisane RTM.06 i opublikować OTA po testach.
Zapis firmware użytkownik wykonuje z panelu. Obecnych ustawień sieci
ani integracji HA nie zmieniać.

### RTM.06 — poprawki po uwagach i wynik testów

Motyw ma wspólny nagłówek, nawigację, formularze i tabele. Główny pulpit
pokazuje rzeczywiste statystyki, bez przykładowych wartości. Dodano
standardowe ikony SVG, podniesiono status pod routerem, użyto osobnej
renderowanej orbity za niezmienioną ilustracją routera. Wykresy mają
wygładzanie, gradientowe wypełnienie i punkty końcowe. Nie generować
kolejnych koncepcji; użytkownik oczekuje zgodności z zaakceptowanym
renderem i oszczędzania limitu.

W podglądzie wystąpiły dwa błędy: stare zasoby z cache przeglądarki
i HTTP403 widoku aktualizacji (plik0600). Naprawiono prawa wszystkich
zasobów web i wersjonowano ścieżkę zasobów przez symlink r06. Oryginalny
centralny szablon LuCI przywrócono; nie jest zmieniany w obrazie.
Podgląd testowy zmienił wyłącznie pliki motywu, UI i konfigurację LuCI.
Kopia poprzedniej konfiguracji i dwóch widoków jest prywatnie w
~/.local/share/nexelia-ax50/orbit-preview-before.tar. Nie zmieniano sieci
ani danych HA; root nadal RTM.05, bank A.

Testy na AX50: pulpit z rzeczywistymi pomiarami, HA, Wi-Fi, interfejsy,
system oraz przycisk Sprawdź aktualizacje. Aktualizator poprawnie
wyświetlił podpisane zmiany RTM.05. Układ HA sprawdzono przy390px,
bez poziomego przewijania i z pełną szerokością wejściaIPv4.
Zmian ustawień i przycisku instalacji nie zatwierdzano.

Testy automatyczne: Node dashboard PASS (pomiar, obliczanie transferu,
restart liczników, krzywe i gradienty), UI updater PASS, składnia JS i
powłoki PASS. QEMU MIPS dodatkuHA: 16 odczytów, filtr i przełączniki PASS;
oba eksporty YAML PASS. Podpisy pakietówHA/theme i firmware PASS,
porównanie wszystkich źródeł z rootfs oraz praw odczytu zasobów PASS.
Fizyczny walidator AX50: RTM.06 valid=true, allow_backup=true;
sysupgrade -T exit0. Kernel identyczny z bazowymRTM.05, układAB-v2.
Nie uruchomiono pełnego RTM.06 ani zapisu nowego obrazu na urządzeniu.

### RTM.06 opublikowane do kontrolowanej instalacji

Podpisany obraz ma12176206 B i SHA-256
e25226e38b2269f8fb4bee7b13bb8a949ffba57f67e73e63c22da46b94b79498.
KanałAB stable na git.nexelia.pl wskazuje2026.12.24-RTM.06. W katalogu
wersji są podpisane zmiany, źródłowa poprawka względemRTM.05, instrukcja,
NOTICE i ograniczenia prób. Obraz zweryfikowano na fizycznymAX50 przez
validate_firmware_image i sysupgrade -T, bez zapisu. Rzeczywisty
aktualizator RTM.05 pobrał podpisaną listę i rozpoczął pobieranieRTM.06.
Przed uznaniem rozruchu za potwierdzony sprawdzić wersję i usługi po
instalacji użytkownika. Nie uruchomiono samodzielnie install/reboot.

Ostatnia poprawka dotyczyła prawaodczytu zasobów aktualizatora i cache;
normalny formularz aktualizacji oraz Sprawdź aktualizacje działają.
Na390px potwierdzono ponownie brak rozwiniętych naraz podmenu, pełną
szerokość polaIPv4 oraz brak przewijania poziomego formularzaHA.

### 24 grudnia: korekta postępu aktualizacji po zgłoszeniu użytkownika

RTM.06 uruchomiony na fizycznym AX50, potwierdzony przez system.board/SSH.
Przed podmianą UI: status idle, brak aktywnej aktualizacji. Nowa gałąź
codex/ax50-rtm07-updater-layout. Zakres: wyłącznie widok aktualizatora,
CSS oraz semantyka raportowanego procentu; bez zmiany procedury zapisu.
Pobieranie liczone z bajtów 0–100; weryfikacja/zapis bez fikcyjnego procentu.
Kopia plików panelu przed wdrożeniem w /tmp/nexelia-updater-layout-before.tar.

Wdrożono trzy pliki poprawki bez restartu i zmian konfiguracji. Fizyczny
panel w Chrome pokazuje nowy nagłówek, kartę etapów i podpisany check.
Backend: 8 testów PASS; Node UI PASS, także zakończenie tylko po odczycie
oczekiwanej wersji. RTM.06 nadal oficjalnym obrazem; opublikowanych binariów
nie zmieniano. Poprawka źródłowa musi wejść do następnego obrazu (RTM.07).

### RTM.07 — ponawianie pobierania i wydanie poprawki

Użytkownik zgłosił błąd network po wcześniejszym sprawdzeniu UI. W chwili
odczytu router raportował już current. Osiem bezpośrednich pobrań HTTPS
oraz trzy kolejne pełne sprawdzenia kanału powiodły się; historycznej
przyczyny nie potwierdzono. Dodano do trzech prób w dotychczasowym
łącznym limicie czasu, bez zmiany TLS i kontroli podpisów. Testy: 10 PASS,
w tym chwilowy/trwały błąd sieci. Wersjonowane zasoby r07 odświeżają cache.
AdGuard Home omówiony jako osobny dodatek; nie jest częścią RTM.07.
W relayd wymaga wskazania AX50 jako DNS klientów; sam most nie filtruje DNS.

RTM.07 opublikowane w kanale stable na git.nexelia.pl. Obraz 12176206 B,
SHA-256 95d1dfd26ba521f0c61e168dc968c5def417961df1052e5cf118e4a224599423.
Źródła: commit72c733fb3a, poprawka doRTM.06 i opis testów przy wydaniu.
Fizyczny AX50: valid=true, allow_backup=true, sysupgrade -T exit0.
Z przycisku Pobierz w Chrome pobrano obraz z publicznego repo; backend
zakończył ready dla2026.12.24-RTM.07. Widoczna karta weryfikacji zgodna
z etapami; instalacji nie uruchamiano. Router nadalRTM.06, gotowy do
kliknięcia Zainstaluj aktualizację. Zachowane sieć i konfiguracjaHA.

### 24 grudnia: polskie formularze, pakiety i identyfikacja urządzeń

AX50 działa już na RTM.07. Użytkownik zgłosił brak tłumaczeń trzech stron,
niejasny opis AP, przyciski zapisu, powtórzenie menu i brak nazw urządzeń.
Repozytorium upstream intel-mips/xrx500 zwraca404 — target downstream;
nie należy podmieniać go na Lantiq. Poprawka usuwa dokładnie ten błędny feed,
zachowując działający ogólny base. Bez instalacji i podmiany pakietów.
5GHz jest aktywnym klientem do routera nadrzędnego; opis AP wyjaśnia to
bez uruchamiania drugiego AP i bez zmian sieci. Identyfikacja łączy nazwy
DHCP/DNS, producenta i własne nazwy w niezależnej konfiguracji; MAC prywatny
nie otrzymuje zgadywanego producenta. Źródło OUI i uwagi w OUI-SOURCE.md.

Poprawki działają na bieżącym RTM.07 w overlay. Kopia sprzed zmian:
~/.local/share/nexelia-ax50/panel-polish-before.tar (prywatna, poza Git).
Nowy widok nazw używa ściśle ograniczonego nexelia.dashboard.setname;
nie zatwierdza globalnych zmian UCI i nie zmienia DHCP. Początkowy test
wykrył brak możliwości commit z GUI; zastąpiono go dedykowanym setterem.
Stary delta testowy usunięty tylko dla nexelia_devices, bez zmian sieci.
Istniejącym sesjom administratora odświeżono wyłącznie uprawnienie setname.
Baza producentów40 538 prefiksów z Wireshark; pochodzenie/hasha wOUI-SOURCE.md.
Wersjonowane zasoby r08c zapobiegają starym widokom z cache. Chrome:
polskie3formularze i zakładka, jasny opis AP, dropdownzapisu, menu i alias
ESP32 po przeładowaniu PASS. Aktualizuj listy:928 pakietów, bez404.
Przygotowany scripts/ax50-home-build-rtm08.sh włącza poprawki do następnego
obrazu; RTM.08 jeszcze nie zbudowane ani opublikowane. Publiczny stableRTM.07
nie został podmieniony. Aktualizator i jądro bez zmian w tej poprawce panelu.

### RTM.08 — rozpoczęcie wydania

Użytkownik zlecił budowę, testy i publikację RTM.08 w kanale panelu.
Nie instalować samodzielnie: użytkownik wykona aktualizację przez panel.
Baza: podpisane RTM.07, kernel/sterowniki bez zmian, poprawki panelu249a2f6f01.
Zweryfikować nowy rootfs, podpisy, limity A/B, domyślne zasoby r08c,
konfigurację nazw urządzeń i walidację na fizycznym AX50. Po publikacji
pobrać obraz przez działający aktualizator, bez wywoływania install.

### RTM.08 opublikowane; zasada kolejnych wydań

Kanałstable:2026.12.24-RTM.08,12524366 B, SHA-256
 e351f8df3dc2fe3c02218f80bfa23c1c233b1f2f17d914f5132c36b4fb56d31d.
W katalogu wydania na git.nexelia.pl podpisany obraz/zmiany, poprawka źródeł,
pochodzenieOUI, instrukcja i wyniki testów. Źródła commit a9d900fae6.
Pobranie z przyciskuPobierz uruchomiono przed ostatnią wiadomością użytkownika;
aktualizator zakończył ready dlaRTM.08. Nie uruchomiono instalacji; system
nadalRTM.07. Usunięto tylko tymczasową kopię obrazu używaną do walidacji,
pozostawiając gotowy obraz aktualizatora.

Użytkownik doprecyzował: kolejne wydania tylko budować, testować i publikować.
Sprawdzenie aktualizacji, pobieranie oraz instalację z panelu wykonuje sam.
Nie klikać tych czynności ani nie uruchamiać ich przez CLI, chyba że wyraźnie
zleci test konkretnego kroku. Walidacja pliku i testy bez zapisu nadal w zakresie.
Pełnego rozruchuRTM.08 jeszcze nie potwierdzono — oczekuje na instalację użytkownika.
