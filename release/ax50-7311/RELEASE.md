# Publikacja kandydata

## Aktualny status — kontrola 2026-12-31

Zestaw `ax50-7311-rtm09-owc05-20261231` pozostaje **draft**, a nie
publicznym wydaniem. Zapytanie o publiczny tag na GitHubie zwraca 404.
Poniższy historyczny zapis o publikacji nie jest potwierdzeniem dostępności.
Nie przekazywać tego adresu jako działającego linku do obrazów.

Publiczne pliki są w wydaniu `ax50-rtm08-owc04-20261226`:
https://github.com/nexelia/NexeliaWRT/releases/tag/ax50-rtm08-owc04-20261226
oraz w identycznym wydaniu Nexelia Git. To RTM.08 (7.3.7), eksperymentalny
OWC.04 (6.18.67) i zachowany instalator 0.2.1. Osobny EXE oraz launcher
Linux2 są udostępnione obok DEB; nie zastępują silnika pierwszej instalacji.

Fizyczny test dotyczy RTM.09 Intel-MIPS, zgodnie z osobnym raportem.
Nowi kandydaci RTM.10/OWC.06 nie mają testu sprzętowego i nie są publikowani
przez kanał stable. Wymagają także migracji HA/TLS i zakończenia kontroli CI.

Tag zestawu: ax50-7311-rtm09-owc05-20261231. Wydanie oznaczamy prerelease,
z opisem testów i ograniczeń. Obrazy mają port w nazwie; nie zmieniaj nazw
ani bajtów istniejących plików RTM.08/OWC.04 lub instalatora 0.2.1.

Pakiet: osiem obrazów (4 sysupgrade i 4 first-install), instalator 0.3.0,
poprawka OWC.04, SHA256SUMS, raporty walidacji, źródła i instrukcje. Windows
wolno ogłosić gotowym po natywnej kompilacji i testach gotowego EXE.

Publikacja prerelease nie przełącza kanałów stable. Po fizycznym potwierdzeniu
można atomowo wystawić podpisane manifesty zgodne ze starymi klientami dla
nexeliawrt i openwrt oraz nowe kanały nexeliawrt-lantiq i owc-intel-mips.
Nie wymuszać przejścia między portami i nie mieszać kluczy produktów.
Aktualizację fizycznego routera wykonuje użytkownik zgodnie z uzgodnieniem.

## Historyczny zapis przygotowania publikacji — patrz aktualny status powyżej

Adres przygotowanego wydania GitHub (obecnie draft):
https://github.com/nexelia/NexeliaWRT/releases/tag/ax50-7311-rtm09-owc05-20261231
Natywne Windows CI 52870751919 zakończyło się sukcesem. Dodatkowy plik
SHA256SUMS-windows.txt obejmuje ZIP dodany przez CI; pierwotne SHA256SUMS
zachowano. Instalator 0.2.1 pozostaje dotychczasowym wydaniem do pierwszej
instalacji; OTA nie wymaga wymiany aplikacji instalacyjnej. 0.3.0 pozostaje
opcjonalną kompilacją testową z katalogiem czterech kandydatów.

Kanał OWC /openwrt/stable.txt jest przygotowany na naszym serwerze z obecnym
OWC.04 (6.18.67), podpisem jego dotychczasowego klucza ecf211b8430a9f3c.
Nie jest oficjalnym kanałem OpenWrt. Czysty OWC.04 wymaga jednorazowej
instalacji podpisanego ax50-owc04-ota-compat-1.0.0-r1.apk przez menedżer
pakietów. Naprawa nie flashuje, nie zmienia klucza i nie aktywuje OWC.05.
Nowe OWC.05 i RTM.09 są kandydatami; stable czeka na testy fizyczne.

Daybreak Xhigh przyjął publiczny kod gałęzi codex/ax50-kernel-7.3.11,
commit aaf6100c04943761c3dd056b1f1832ae12aed0d2.
Run: wfr_4c9181bf4700792a3f624259d106efa4fcfab9cbe38c707dbe8e6880bab38b0d.
Stan przy zgłoszeniu running; nie ma jeszcze ukończonego raportu.
Skan repozytorium nie zastępuje testu rozruchu ani audytu binarnych blobów.

Kopia 21 plików została przygotowana także na Nexelia Git (wydanie robocze):
https://git.nexelia.pl/nexelia/NexeliaWRT/releases/tag/ax50-7311-rtm09-owc05-20261231
Weryfikacja obejmuje SHA256 wszystkich plików po stronie serwera oraz
publiczną listę załączników i pobranie poprawki OWC.04 przez HTTPS.
