# Publiczne wydanie AX50 — 27 grudnia 2026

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
