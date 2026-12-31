# Publikacja kandydata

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

## Stan 2026-12-31

GitHub prerelease jest opublikowane:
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

Identyczna kopia 21 plików jest opublikowana także na Nexelia Git:
https://git.nexelia.pl/nexelia/NexeliaWRT/releases/tag/ax50-7311-rtm09-owc05-20261231
Weryfikacja obejmuje SHA256 wszystkich plików po stronie serwera oraz
publiczną listę załączników i pobranie poprawki OWC.04 przez HTTPS.
