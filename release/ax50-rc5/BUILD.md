# Odtworzenie Intel-MIPS 7.3.7 RC5 dla Archer AX50 v1 EU

Źródła tej wersji wskazuje tag `ax50-v1-intel-mips-7.3.7-rc5`. Pracuj w nowym
katalogu i jako zwykły użytkownik. Skrypty działają na komputerze kompilującym.
Nie wysyłają poleceń do routera. **Obrazu sysupgrade nie wolno podawać do
fabrycznego panelu TP-Link.** Ten projekt nie dostarcza instalatora fabrycznego.
Sprawdź [informację o prawach do komponentów](NOTICE.md) przed użyciem.

## Kontrola oryginalnego wydania

Z zaufanego źródła ustal klucz publiczny wersji. Jego identyfikator usign
to `cccb68627c66a05a`. Plik `firmware.pub` należy do podpisanego obrazu.
`public-key.pem` służy do odrębnej kontroli APK. Klucze pobrane razem z obrazem
same w sobie nie potwierdzają tożsamości wydawcy.

W katalogu z plikami wydania i przy dostępie do zaufanych `usign`, `fwtool`,
`ucert` z OpenWrt wykonaj poniższe polecenia. Zastąp ścieżkę do źródeł swoją.

```sh
a=/path/to/NexeliaWRT/release/ax50-rc5
usign -V -p "$a/firmware.pub" -m SHA256SUMS -x SHA256SUMS.sig
sha256sum --strict -c SHA256SUMS
sh "$a/verify.sh" AX50-v1-intel-mips-7.3.7-rc5-sysupgrade.bin
```

Plik ma 10 005 314 B. Jego SHA-256 wynosi
`27f479c52c7afe6130eeea475f341d044f95d8611a199fc1cc643c03b53a916c`.
Skrypt sprawdza długość, sumę i osadzony podpis na kopii roboczej.

## Źródła i narzędzia

Zweryfikowana platforma kompilacji to Debian 13 amd64 z Bash, Git, GNU make,
kompilatorem C/C++, Pythonem 3, narzędziami kompresji (także zstd i xz),
OpenSSL, gawk, bison, flex, gettext, rsync, file, unzip, wget i nagłówkami
ncurses. Przygotuj narzędzia zgodnie z [wymaganiami OpenWrt](https://openwrt.org/docs/guide-developer/toolchain/install-buildsystem).
Zachowaj wolne miejsce na narzędzia, jądro i obiekty pośrednie. Nie używaj
katalogu ze spacjami ani współdzielonego miejsca z prawem zapisu innych osób.

- `-openwrt-sources.tar.gz` zawiera drzewo wydania, skrypty i ten katalog.
  Baza Intel-MIPS to `dc1c470282f76e7a9b49d971c8b89b2c80ccf591`.
  Rewizja Nexelii bez plików dystrybucji to `ae37c74236a0e76ce33bdbfda45337f0b9bd7ee7`.
  `sources.json` identyfikuje drzewa po zmianach, przed dołączeniem plików radia.
- `-package-sources.tar` i `-host-sources.tar` zawierają odpowiednio 55 i 61
  archiwów pobranych przez system budowania. Rozpakuj je w katalogu źródłowym.
- `-feed-sources.tar` zawiera bazę LuCI, poprawkę oraz dwa przepisy z
  openwrt/packages. Identyfikatory są w `feeds.conf` i `packages-revision.txt`.
  Skrypt przygotowujący pobiera przypięte rewizje Git. Można wskazać ich
  zaufane lokalne kopie przez `LUCI_GIT` i `PACKAGES_GIT`. Przechowujemy
  metadane Git potrzebne do wyznaczania wersji pakietów.
- `openwrt.config` to pełna konfiguracja. `firmware.manifest` i `packages.tsv`
  identyfikują 172 pakiety. W TSV ostatnia kolumna to suma **pakietu APK**.
  Sumy archiwów wejściowych zawiera `dl.sha256`.
- Dziewięć plików Wave600 trzeba dostarczyć oddzielnie i zgodnie z prawami
  do użycia. Katalog wejściowy zawiera wyłącznie oczekiwane nazwy plików
  z `wave600.sha256`. Oryginał przed zmianą PMF1 ma inną sumę. Nie dołączaj
  kalibracji, ustawień ani kluczy z routera. Osobny plik PHY jest pobierany
  zgodnie z `package/firmware/lantiq/ltq_fw_phy_ip/Makefile`, według rewizji
  `178c46f36e398ddc54748c61ddf1d537ddc319d1`. Wymaga uprawnienia do użycia.
  Zaufany lokalny plik `dl/ltq_fw_phy_ip-8.5.2.10.tar.zst` też jest obsługiwany.

## Kompilacja we własnym, odizolowanym środowisku

Przykład korzysta z osobnego, prywatnego katalogu kompilacji i pustego
katalogu kluczy, którego nazwa nie istnieje przed pierwszym uruchomieniem.
Najpierw sprawdź podpis i sumy pobranych pakietów. Ustaw bezwzględne ścieżki.

```sh
umask 077
mkdir -m 700 "$HOME/ax50-rc5-work"
cd "$HOME/ax50-rc5-work"
assets=/path/to/release
variant=AX50-v1-intel-mips-7.3.7-rc5
umask 022
tar -xzf "$assets/$variant-openwrt-sources.tar.gz"
cd "$variant"
tar -xf "$assets/$variant-package-sources.tar"
tar -xf "$assets/$variant-host-sources.tar"
bash release/ax50-rc5/prepare-code.sh /path/to/authorized/wave600
```

Przy standardowej instalacji nagłówków ncurses nie są potrzebne dodatkowe
ustawienia. Na hoście z rozpakowanym pakietem libncurses-dev w niestandardowym
katalogu `usr` kompilator musi go widzieć na etapie kontroli `prereq`. Dla
tej konfiguracji ustaw `AX50_NCURSES_USR` na katalog `usr` przed `build.sh`.
Skrypt podłącza nagłówki i biblioteki tylko do katalogu hosta. Usuwa zmienne
`CPATH` i `LIBRARY_PATH` z otoczenia kompilacji docelowej.

### Klucze

Użyj istniejącego bezpiecznego zestawu swojej serii. **Tylko dla całkowicie
nowej serii**, z zaufanymi narzędziami usign i ucert w PATH, utwórz własny
zestaw raz, poza źródłami. Nigdy nie zastępuj kluczy istniejącego urządzenia.

```sh
keys="$HOME/ax50-rc5-local-keys"
(
    set -eu
    umask 077
    mkdir -m 700 "$keys"
    mkdir -m 700 "$keys/apk"
    usign -G -s "$keys/key-build" -p "$keys/key-build.pub" -c 'Local AX50 firmware'
    ucert -I -c "$keys/key-build.ucert" -p "$keys/key-build.pub" -s "$keys/key-build"
    openssl ecparam -name prime256v1 -genkey -noout -out "$keys/apk/private-key.pem"
    openssl pkey -in "$keys/apk/private-key.pem" -pubout -out "$keys/apk/public-key.pem"
)
```

### Budowanie i kontrola

```sh
JOBS=4 bash release/ax50-rc5/build.sh "$keys"
```

Przy odtwarzaniu Nexelii użyliśmy `JOBS=12`. Skrypt zachowuje wersję
`base-files` równą `2~dc1c470282f7`, opis LuCI z płytkiej kopii Git i tryb
`0775` dla `files/etc/init.d/ax50-dc` zgodny z oryginalną nakładką. Git
rozróżnia jedynie wykonywalność pliku. Z tego względu używaj prywatnego
katalogu nadrzędnego. Po kompilacji sprawdzane są archiwa, 172 pakiety,
4 indeksy i manifest. Plik wynikowy znajduje się w `bin/targets/intel-mips/xrx500/`.

**Przy własnych kluczach podpis i suma obrazu będą inne.** Taki plik
nie stanowi aktualizacji dla urządzenia ufającego kluczom Nexelii.
Odtworzenie z oryginalnymi kluczami dało identyczny podpisany plik sysupgrade.
Pole `git_commit` w pomocniczym `profiles.json` zależy od stanu Git podczas
budowy i może zmienić również plik sum tego katalogu.

## English summary

Use the tagged tree or the matching source archive, a private build directory,
the two source-cache archives and the pinned Git feeds. The feed source archive
contains the original LuCI source, the patch and the two relevant package
recipes for inspection. You need authorized access to the matching Wave600
files and the separate PHY program. Review [the notices](NOTICE.md) first.
Use your own external keys for an independent build. The commands above are
for verification and building only. Custom keys change the signed output and
the device trust chain. No factory installation or bank migration is supported
by these instructions. Never upload this image through a TP-Link stock UI.
