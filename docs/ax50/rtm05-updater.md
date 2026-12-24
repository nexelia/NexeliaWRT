# RTM.05: obsługa aktualizacji

System → Aktualizacje NexeliaWRT wyświetla zainstalowaną wersję,
dostępne wydanie, rozmiar i podpisaną listę zmian. Przycisk Sprawdź
aktualizacje odświeża kanał. Pobierz zapisuje zweryfikowany obraz w RAM
i pozwala zainstalować go później. Pobierz i zaktualizuj pyta raz o
zgodę na instalację/restart, następnie pobiera, weryfikuje i instaluje.
Błąd pobierania, podpisu lub zgodności zatrzymuje cały proces.

Pasek przedstawia etapy orientacyjnie. Podczas pobierania liczba bajtów
pochodzi z pliku częściowego; zapis i restart mają wskaźnik bez procentu.
Nie ogłaszamy 100% przed sprawdzeniem uruchomienia nowej wersji.

Opis zmian jest tekstem UTF-8 o maksymalnej wielkości 14 kB.
Pierwszy wiersz pliku <SHA>.notes: WERSJA SHA, następne wiersze: opis.
Osobny <SHA>.notes.sig podpisuje cały plik kluczem wydania. Brak lub
nieprawidłowy opis wyświetla komunikat o braku podpisanego opisu;
nie zmienia zasad weryfikacji firmware. LuCI wyświetla tekst bez HTML.
Przygotowanie: scripts/ax50-ota-release.py z opcją --notes PLIK.

Budowa: scripts/ax50-home-build-rtm05.sh HOST_TOOLS_TREE RTM04_SYSUPGRADE
NOWY_KATALOG PRYWATNY_KATALOG_PODPISUJĄCY. Klucze pozostają poza Git.
Testy: AX50_HOST_TOOLS=... python3 scripts/ax50-updater-test.py oraz
node scripts/ax50-updater-ui-test.cjs package/nexelia/luci-app-nexelia-update/files/www/luci-static/resources/view/system/nexelia_update.js.

Przejście RTM.04 → RTM.05 używa dotychczasowego panelu. Nowy wygląd
pojawi się po restarcie do RTM.05. Przed zapisem wykonano test walidatora
i sysupgrade -T na AX50. Test rozruchu RTM.05 pozostaje do wykonania.
