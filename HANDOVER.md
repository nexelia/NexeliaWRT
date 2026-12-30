# Publiczne wydanie AX50 — 27 grudnia 2026

## Powtórne budowanie instalatora — poprawka CI

Użytkownik zgłosił błąd Git dotyczący instalatora. Log przebiegu 52078035416
potwierdza sukces testów i kompilacji oraz błąd duplikatu zasobu
NexeliaAX50-0.2.0-windows-x64.zip przy uploadzie. Wersja 0.2.1 ma zielony
przebieg 52079090659. Workflow poprawiono tak, aby powtórzenie zachowywało
opublikowany plik wyłącznie po sprawdzeniu zgodności źródeł aplikacji z tagiem
wersji. Zmiana aplikacji wymaga podniesienia wersji; nie używać --clobber.
Zmiany samych opisów i zdjęć nie uruchamiają kompilacji instalatora.
Nowa ścieżka potwierdzona: Windows CI 52131411021 zakończone sukcesem.
Testy i kompilacja przeszły, istniejący zasób zachowano po sprawdzeniu tagu.
Id pliku 951079497, data modyfikacji i SHA-256 pozostały bez zmian.
Lokalna kontrola wykazała także odrzucenie zmienionej wersji aplikacji.

Użytkownik zlecił publikację RTM, OWC, instalatora Windows/Debian,
porównania i rzeczywistych zrzutów na GitHub, Nexelia Git i nexelia.pl.
Zakres zestawu: RTM.08 Intel-MIPS 7.3.7 i eksperymentalny OWC.04 Lantiq
6.18.67, first-install i podpisany sysupgrade. Dalsza macierz wariantów
nie jest przedstawiana jako gotowa. Nie flashować routera w ramach publikacji.

Instalator 0.2.0 pobiera wyłącznie wskazany obraz z Nexelia Git. Obie
kompilacje i testy zakończone powodzeniem, Windows CI 52076000227.
Szczegóły: publication/rtm08/TESTS.md. Publikacja zachowuje autorów,
licencje, kopie źródeł, ograniczenia testów i NOTICE dotyczące blobów.
Zrzuty pochodzą z izolowanego QEMU/Malta; nie zawierają sieci użytkownika.

Nowa strona jest wdrażana wyłącznie w /firmware/ax50/ na nexelia.pl;
nie zastępuje starego /pobierz/ ani Nextcloud /projekty/. Wydania Git mają
tag ax50-rtm08-owc04-20261226. Publikację i kontrolę anonimowych pobrań
należy odnotować po rzeczywistym zakończeniu.

## Wynik publikacji

Użytkownik doprecyzował: publikacja ma być postem forum i wyróżnieniem na
stronie głównej. Wątek 54 jest opublikowany, przypięty i widoczny jako
wyróżniony artykuł portalu Nexelia. Zawiera bezpośrednie linki do instalatora
0.2.1, czterech plików obrazów, instrukcję, porównanie i zrzuty.
Samodzielną stronę pobierania zastąpiono przekierowaniem do wątku; obrazy
pozostają pod firmware/ax50/img jako zasoby postu. Nie zmieniano reszty portalu.

GitHub i Nexelia Git: publiczne wydanie ax50-rtm08-owc04-20261226,
30 plików (w tym archiwalny instalator 0.2.0). Zalecany instalator 0.2.1
obsługuje zapasowy GitHub po błędzie Nexelia Git; źródła d32c9aedf9.
Nowy program Debian pobrał oba obrazy na pustym cache i przeszedł self-test
oraz test GUI. Windows CI 52079090659 zakończone powodzeniem.
Ograniczenia fizycznych prób opisano w publication/rtm08/TESTS.md.

## Prawdziwy AX50 i pierwsze logowanie — 27 grudnia 2026

Na życzenie użytkownika zastąpiono emulowany zrzut NexeliaWRT w poście 54
i na głównej dwoma zrzutami fizycznego AX50 z działającym RTM.08.
Przechwycono aktualne odczyty i wykresy bez ich podmieniania. OWC pozostaje
podpisane jako QEMU/Malta. Nie wykonano flashowania ani zmiany konfiguracji.
Tymczasowy podgląd po istniejącym SSH działał tylko na localhost; sesję
WWW usunięto po zrzutach. Dane dostępu nie trafiły do repozytorium.

Oba publiczne sysupgrade sprawdzono odczytowo: wpis root w /etc/shadow
ma puste pole hasła. Pierwsze logowanie WWW do czystego systemu: root,
puste hasło; od razu ustawić własne w System → Administracja. Zachowana
konfiguracja/overlay mogą zachować wcześniejsze hasło i adres. Fabryczny
TP-Link ma własne hasło administratora ustawione przez właściciela.

## Materiały społeczności i widoczność projektu

Użytkownik zlecił zwiększenie zasięgu WRT/OWC; inne projekty pozostają
po stronie Nexeliusza. Przed zmianami publicznego opisu: przygotować jasny
punkt wejścia PL/EN, prawdziwy zrzut AX50, formularz wyników testów i media
kit. Zachować obecne obrazy i ograniczenia; 7.3.11 nadal w przygotowaniu.
Sprawdzono na żywo eko.one.pl, OpenLinksys i OpenWrt Forum: brak zalogowanej
sesji. Eko zabrania reklam/spamu — nie wysyłać tam ogłoszenia reklamowego;
pierwszy kontakt powinien dotyczyć zgody na techniczną prezentację projektu.
OpenWrt Community Builds wprost przyjmuje takie projekty i wymaga wskazania
miejsca dalszej dyskusji. Żaden post zewnętrzny nie został dotąd wysłany.

## Eko — istniejący wątek zamiast duplikatu

Znaleziono https://eko.one.pl/forum/viewtopic.php?id=25466, pierwszy post
335768 autora zohan85. Użytkownik potwierdził konto tylko na eko i GH oraz
zlecił edycję obecnego wpisu. Przygotowano publication/community/EKO-UPDATE.bbcode.
To docelowy bieżący opis; przy edycji zachować prywatną kopię źródła starego
postu i dodać rozróżnienie historycznego stock-based Ultimate 1.1.3 od RTM/OWC.
Nie powielać starych twierdzeń o zgodności nowych obrazów z panelem stock.
Konto w przeglądarce jest wylogowane. Wymagany ręczny login, bez haseł w czacie.
Nie wysłano jeszcze edycji ani nowego postu na eko.

GitHub default branch i mirror Nexelia Git potwierdziły commit 7f36f69874.
Repo ma homepage do wątku 54 i rozszerzony zestaw trafnych tematów.

## Eko — edycja opublikowana

Zalogowane konto zohan85; zaktualizowano pierwszy post 335768 w istniejącym
wątku 25466. Nowy tytuł: NexeliaWRT / OWC — Archer AX50 v1 EU: RTM i instalator.
Forum potwierdziło edycję 31.12.2026 00:59 czasu lokalnego. Dodano bezpośrednie
pliki instalatora Windows/Debian, oba warianty fullimage/sysupgrade, pełne kroki,
login czystego firmware, aktualizacje, tryby klienta i zrzut fizycznego AX50.
Zachowano rozróżnienie historycznego Ultimate i aktualnej linii OpenWrt.
Kopia oryginalnego tekstu pozostaje prywatnie w kernel-7311/eko-post-335768-before.txt.
Nie powstał nowy wątek ani dodatkowy post. Podgląd i zapis wykonano klawiaturą,
gdy CDP kliknięcia miały timeout. Sprawdzono stronę po zapisie.
