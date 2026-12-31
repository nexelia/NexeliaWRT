# Uwierzytelnianie telemetrii AX50

RTM.10 wymaga HTTPS i tokenu integracji. Adres źródłowy HA nadal
jest dodatkowym ograniczeniem. HTTP, brak tokenu i nagłówki proxy są odrzucane.
Domyślnie integracja pozostaje wyłączona. Nie ma automatycznego powrotu do HTTP.

## Migracja istniejącej instalacji

Przed udostępnieniem aktualizacji należy przygotować obie strony. Nie instalować
tej zmiany samodzielnie na routerze użytkownika bez migracji konfiguracji HA.

1. Nadaj routerowi certyfikat serwera z SAN odpowiadającym adresowi użytemu przez
   HA, podpisany przez urząd certyfikacji zaufany przez środowisko HA. Zweryfikuj
   połączenie z tego środowiska. Zachowaj `verify_ssl: true`; nie akceptuj dowolnego
   samopodpisanego certyfikatu i nie wyłączaj weryfikacji.
2. Wygeneruj token `openssl rand -hex 32` lokalnie. W panelu System → Home Assistant
   zapisz ten token oraz dotychczasowy adres serwera i wybór listy klientów.
3. W prywatnym `secrets.yaml` HA zapisz `nexelia_ax50_authorization: "Bearer TOKEN"`.
   Tokenu nie umieszczaj w adresie URL, repozytorium ani zrzutach ekranu.
4. Zastąp istniejący plik `nexelia_ax50.yaml` plikiem pobranym z nowego panelu.
   Zawiera HTTPS, `verify_ssl: true` i odwołanie `!secret`, bez samego tokenu.
   Zachowuje 16 identyfikatorów encji i opcjonalne dane klientów.
5. Sprawdź konfigurację HA, przeładuj RESTful i potwierdź wszystkie odczyty.
   Brak danych po zmianie oznacza sprawdzenie zaufania TLS, adresu i tokenu;
   nie obchodź kontroli przez powrót do HTTP.

Test CGI na izolowanym MIPS przechodzi dla wszystkich 16 metryk, opcjonalnej
listy stacji i odmów TLS/token/proxy/metoda/query/IP. Następnie wykonano
rzeczywistą migrację HA Core 2026.12.2, fizyczną OTA RTM.09 → RTM.10 i
potwierdzono dalsze odświeżanie 16 encji. Raport: release/ax50-rtm10/TESTING.md.

## Lokalny certyfikat serwera i standardowy REST w HA

REST nie ma opcji wskazania własnego CA dla pojedynczego endpointu. Dla
lokalnego certyfikatu dołączono `release/ha/custom_components/nexelia_ax50_trust`.
Komponent zachowuje standardową integrację REST i istniejące identyfikatory
16 sensorów. Nie wyłącza sprawdzania certyfikatu ani nazwy hosta.

1. Przygotuj indywidualny certyfikat serwera routera: SAN z jego lokalnym IPv4,
   `basicConstraints=critical,CA:FALSE`, przeznaczenie serverAuth. Nigdy nie
   umieszczaj klucza prywatnego w obrazie, repo ani w HA. Zachowaj kopię
   dotychczasowych `/etc/uhttpd.crt`, `/etc/uhttpd.key` i konfiguracji uhttpd.
2. Zainstaluj certyfikat i klucz w tych istniejących ścieżkach routera
   przez uwierzytelnione SSH; klucz ma mieć 0600. Standardowa lista kopii
   sysupgrade zachowuje obie ścieżki. Restart samego uhttpd aktywuje certyfikat.
3. Przekaż **wyłącznie publiczny certyfikat** do `ssl/nexelia-ax50.crt`
   w katalogu konfiguracji HA. Odcisk ustal niezależnie przez zaufane SSH:
   `openssl x509 -in nexelia-ax50.crt -outform DER | sha256sum`.
4. Skopiuj folder `nexelia_ax50_trust` do `custom_components` HA. Dodaj do
   `configuration.yaml` (adres i odcisk dotyczą Twojego routera):

   ```yaml
   nexelia_ax50_trust:
     certificate: ssl/nexelia-ax50.crt
     sha256: "ODCISK_DER_SHA256_64_MALE_ZNAKI_HEX"
     address: 192.168.77.1
   ```

5. Dodaj token do prywatnego `secrets.yaml` i zainstaluj konfigurację REST
   wygenerowaną przez nowy panel. Pozostaw `verify_ssl: true`.
6. Sprawdź konfigurację i uruchom ponownie **Core HA**, aby załadować komponent.
   Potwierdź odczyty wszystkich encji, a także ich kolejne odświeżenia.

Komponent wymaga zgodności odcisku DER, adresu SAN i dat ważności. Odrzuca
certyfikaty CA; zaufanie dotyczy konkretnego certyfikatu końcowego, a klucz
routera nie otrzymuje uprawnienia do wystawiania innych certyfikatów.
Dodaje go do współdzielonego domyślnego kontekstu klienta HA; inne ustawienia
TLS i dotychczasowe publiczne CA pozostają. Usunięcie/wymiana wymaga restartu
HA, aby stary kontekst nie pozostał w pamięci. Zmiana IP lub wygaśnięcie
certyfikatu wymaga ponownego przygotowania certyfikatu i odcisku; nie stosuj
obejścia przez `verify_ssl: false`.

Test komponentu: `python3 scripts/ax50-ha-trust-test.py`. Testuje prawdziwe
TLS, poprawny certyfikat oraz odmowy dla niezgodnego odcisku/adresu/nazwy,
niezaufanego serwera i certyfikatu CA. Nie zastępuje testu na HA.

Na stanowisku 31.12.2026 wykonano migrację na indywidualny certyfikat i token.
HA po restarcie potwierdził załadowanie komponentu oraz 16 istniejących encji.
Testowy CGI zwrócił 16 pól po HTTPS; brak i zły token dały 403. Następnie
REST przeładowano na docelową ścieżkę HTTPS (HTTP 200). Token pozostał w
prywatnym secrets.yaml, konfiguracja sprzed migracji w prywatnej kopii HA.
