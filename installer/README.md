# Status serii 7.3.11

Cztery obrazy są kandydatami: Intel-MIPS/Lantiq × NexeliaWRT/OWC.
Testy struktury, podpisów, ABI, aktualizatora i userspace nie potwierdzają
jeszcze rozruchu, Wi-Fi ani WAN tych obrazów na fizycznym AX50.
Dotychczasowe wydanie stabilne i kanały OTA nie zostały zastąpione.
Do aktualizacji istniejącego firmware użyj zgodnego sysupgrade i instrukcji
release/ax50-7311/README.md; instalator służy pierwszej instalacji.

# Nexelia AX50 Installer 0.3.0 (kandydat do testów)

Publiczny instalator do testów pierwszego wgrania **wyłącznie TP-Link Archer
AX50 v1 EU**. Windows x64: rozpakuj ZIP i uruchom NexeliaAX50.exe. Debian 13
amd64: zainstaluj lokalny DEB przez `sudo apt install ./nexelia-ax50-installer_0.3.0_amd64.deb`
i uruchom program z menu. Dostępny jest również sam przenośny plik programu
na Debiana. Nie trzeba instalować Pythona ani narzędzi SSH osobno. Router musi
już udostępniać autoryzowany dostęp SSH do konta `root`.

## Wybór

- **NexeliaWRT RTM.09**, Intel-MIPS lub Lantiq / Linux 7.3.11: panel Orbit po polsku,
  identyfikacja urządzeń, DirectConnect, opcjonalne Home Assistant i podpisane OTA.
- **OpenWrt OWC.05**, Intel-MIPS lub Lantiq / Linux 7.3.11: eksperymentalny port AX50,
  standardowy LuCI, aktualizator Nexelii i opcjonalne Home Assistant.
  To nie jest oficjalne wydanie projektu OpenWrt.

Program pobiera tylko wybrany obraz z Nexelia Git i weryfikuje SHA-256 oraz
jego strukturę. Obrazy nie są częścią pliku instalatora. Lista wydań i kopia
zapasowa pobierania: https://github.com/nexelia/NexeliaWRT/releases/tag/ax50-7311-rtm09-owc05-20261231

## Pierwsze wgranie

1. Sprawdź dokładny model i rewizję na obudowie. Zachowaj kopię ustawień
   i zapewnij stabilne zasilanie. Podłącz komputer do LAN routera kablem.
2. Wybierz system. Podaj adres routera i plik klucza prywatnego, który jest już
   autoryzowany dla konta `root` w działającym firmware. Niezmodyfikowany
   fabryczny AX50 z zablokowanym SSH nie jest obsługiwany.
3. Kliknij Sprawdź obraz. Po pobraniu i weryfikacji wybierz Wgraj do
   nieaktywnego banku i przeczytaj potwierdzenie. Nie odłączaj zasilania.
4. Po zapisie poczekaj na rozruch. Czysty OpenWrt zwykle używa 192.168.1.1;
   istniejący overlay może zachować poprzednią konfigurację. Sprawdź LAN,
   DHCP, WAN i Wi-Fi. Ustaw własne hasło administratora przed użytkowaniem.
5. Następne aktualizacje wykonuj w panelu routera z właściwego kanału;
   nie wgrywaj pliku first-install.img jako zwykłego sysupgrade.

Instalator zapisuje nieaktywny bank i przełącza rozruch. Nie zapisuje
programu U-Boot, firmware PHY ani kalibracji. Ryzyko utraty konfiguracji
lub uszkodzenia urządzenia nadal istnieje; naprawa może wymagać UART.
Korzystasz na własne ryzyko, bez gwarancji zgodnie z odpowiednimi licencjami.

Instalator nie przyjmuje hasła panelu TP-Link, nie odszyfrowuje ani nie
odtwarza konfiguracji fabrycznej i nie uruchamia tymczasowego telnetu. Jeśli
istniejącego dostępu SSH nie da się uwierzytelnić, kończy działanie przed
jakimkolwiek zapisem na routerze. Pierwsza instalacja z niezmodyfikowanego
firmware wymaga oddzielnej, bezpiecznej i uwierzytelnionej metody dostępu,
której ten projekt obecnie nie dostarcza.

## Zaufanie do SSH

Obie wersje wymagają wcześniej zweryfikowanego klucza hosta routera.
Natywny SSH używa istniejącego `known_hosts`; aplikacja przenośna czyta
`~/.ssh/known_hosts` oraz swój plik `nexelia-ax50/known_hosts` w katalogu
stanu użytkownika (LOCALAPPDATA w Windows, XDG_STATE_HOME w Linuksie).
Nieznany lub zmieniony klucz jest odrzucany przed uwierzytelnieniem klienta.
Przygotuj wpis na podstawie niezależnie zweryfikowanego klucza urządzenia;
samo pobranie klucza przez sieć nie potwierdza jego tożsamości.

## Pierwsze logowanie do firmware

W czystych obrazach tej serii login panelu WWW to `root`,
a hasło jest puste: pozostaw pole hasła niewypełnione. Panel zwykle działa
pod http://192.168.1.1/ po podłączeniu do LAN. Od razu ustaw własne hasło
w System → Administracja. Zachowana konfiguracja/overlay mogą pozostawić
wcześniejsze hasło i adres.

## Uczciwy zakres testów

RTM.08 uruchomił się na fizycznym AX50 po aktualizacji z panelu. Nowe
kontenery zawierają dokładnie to samo jądro i rootfs co sysupgrade.
Testy instalatora obejmują weryfikację obu obrazów i symulacje A/B, odrzucenie
niezapisywalnego środowiska, zamknięcie sesji SSH po błędzie oraz brak zapisu,
gdy uwierzytelniony SSH jest niedostępny. Wcześniejszy mechanizm pierwszej
instalacji fizycznie zainstalował RTM.03 i OWC.03, ale został usunięty z powodu
niebezpiecznego tymczasowego dostępu. Nie jest to dowód sprzętowej próby nowymi
aplikacjami 0.2.1. OWC.04 ma testy struktury i dodatku, lecz jego pełny rozruch
oraz pełne testy Wi-Fi i WAN pozostają niepotwierdzone.

## Źródła i autorstwo

Silnik bazuje na flasherze Mateusza Przybylskiego, OpenWrt i poprawkach
Nexelii. Zachowujemy autorów i licencje. Informacje o odrębnych blobach
Wave600/PHY i niepotwierdzonych prawach dystrybucji są w NOTICE.md.

Budowa Debian: Python 3.13, requirements-build.txt i build_debian.sh.
Windows buduje natywny workflow ax50-installer-test.yml. Testy nie zapisują
fizycznego routera; wszystkie operacje flash w testach A/B są atrapami.
