
### Aktualizator: poprawka postępu po RTM.06

Osiem testów backendu PASS (w tym 50% rzeczywistego pobrania,
przerwanie, walidacja i bank B). Node UI PASS: potwierdzenie instalacji,
pobranie bez instalacji, wyłączone przyciski podczas pracy, cztery etapy,
brak procentu zapisu/weryfikacji/restartu, zgodność wersji po restarcie.
Fizyczny AX50 uruchomiony na RTM.06, sprawdzenie kanału w przeglądarce
z nowym UI. Poprawka wgrana do działającego panelu bez restartu.
Nie wykonywano kolejnej instalacji firmware wyłącznie dla testowania paska.

RTM.07: 10 testów backendu PASS; chwilowy błąd pobierania przechodzi po
ponowieniu, trwały daje network i nie uruchamia zapisu. Na fizycznym AX50
trzy kolejne pełne check zakończone current. Przyczyna wcześniejszego
pojedynczego network nie jest potwierdzona; nie deklarujemy jej usunięcia.

Po publikacjiRTM.07: pobranie z przycisku Pobierz w panelu fizycznegoAX50,
kontrola podpisu/rozmiaru/hash/zgodności i sysupgrade -T zakończone ready.
Nie uruchamiano install/reboot; test pełnego rozruchuRTM.07 nadal oczekuje.

### Poprawki panelu po RTM.07, 24 grudnia

Node PASS: pokrycie tłumaczeń, składnia widoków, pierwszeństwo alias/DHCP/DNS/
producent, prywatny MAC bez zgadywania. Powłoka i JSON ACL sprawdzone.
Na AX50 odrzucono błędny MAC i nazwę ze znakiem kontrolnym bez zmiany konfiguracji.
W Chrome: polskie treści klienta/portów/polityki haseł i tytuł zakładki;
opis zajętego radia5GHz, brak duplikatu Urządzenia w Przeglądzie;
poprawione przyciski wraz z rozwijaną częścią Zapisz i zastosuj.
Zapis nazwy ESP32 z GUI i ponowny odczyt po przeładowaniu PASS.
Przycisk Aktualizuj listy zwrócił OK:928 distinct packages available, bez404.
Nie instalowano dodatkowych pakietów i nie zmieniano sieci ani haseł.
