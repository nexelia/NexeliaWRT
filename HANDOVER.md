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

### 24 grudnia: CI Lantiq6.18 — naprawa zgłoszenia Build Kernel

Run51560524209 na tej gałęziHA zatrzymał się na odświeżaniu łatek oraz
interaktywnych wyborach Kconfig. Odświeżono40 łatek według artefaktuCI
(15 generic,25 lantiq); uzupełniono domyślne symboleGRX500 i wyłączono
nieużywanyRTL8723BS naxrx500. Porównanie całej serii636 łatek:
646 ścieżek identycznych, refresh idempotentny. Wszystkie7 konfiguracji
Lantiq all-kmods przechodzą listnewconfig i syncconfig bez wejścia.
Instrukcje i testy: docs/AX50-KERNEL-CI-20261224.md oraz dwa nowe skrypty.
Pełną kompilację uruchamia ponowny push na gałąźHA. Nie zmieniano routera
ani opublikowanych obrazówRTM.08. Nie deklarować wyniku pełnej kompilacji,
dopóki GitHub jej nie zakończy.
