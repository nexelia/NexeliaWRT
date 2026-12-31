# Uwierzytelnianie telemetrii AX50

Następca RTM.09 wymaga HTTPS i tokenu integracji. Adres źródłowy HA nadal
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

Stan 2026-12-31: test CGI na izolowanym MIPS przechodzi dla wszystkich 16
metryk, opcjonalnej listy stacji i odmów TLS/token/proxy/metoda/query/IP.
Nie zmieniono działającego HA ani konfiguracji fizycznego AX50. Test rzeczywistej
migracji TLS i przeładowania HA pozostaje bramką publikacji.
