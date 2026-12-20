# Pierwsza instalacja / First installation — AX50 v1 EU

**Archiwum / Archive · Alpha 3** · [Status RC5 / RC5 status](RTM.md)

Nie wgrywaj plików z tej strony przez panel TP-Link.
Do not upload these files through the TP-Link web interface.

## Polski

Plik `nexelia-ax50-20261204-ht20-fullimage.img` zawiera ten sam kernel i rootfs,
które wgrano i odczytano na naszym AX50 w banku A. Kontener ma poprawne CRC
oraz przechodzi parser autora. Nie zawiera U-Boota, GPHY ani kalibracji.
**Nie jest obrazem factory do przycisku Aktualizuj w panelu TP-Link.**

Autor opisuje przejście ze stocka przez `flash-fullimage.py`:
[procedura i model](https://tplinkforum.pl/t/openwrt-25-12-6-dla-tp-link-archer-ax50-v1-alpha-1/12615),
[instalator autora w alpha-1](https://github.com/mordesku/openwrt-tp-link-ax50/releases/tag/alpha-1).
Należy użyć tego fullimage zamiast starego obrazu autora. Wymagany Linux/WSL,
Python 3, OpenSSH i OpenSSL. Hasło panelu podaje się na żądanie, nie w czacie.

Instalator może odblokować SSH przez modyfikację/odtworzenie konfiguracji
TP-Link i restart. Domyślnie wybiera przeciwny bank, zapisuje kernel/rootfs,
aktualizuje środowisko startowe i restartuje router. Wymaga wolnego miejsca:
26 bloków po 126976 B na kernel oraz 119 na rootfs, poza pozostałymi wolumenami.
Nie należy usuwać działającego banku, danych ani kalibracji, by wymusić miejsce.
`--dry-run` nie zapisuje obrazu, ale odblokowanie dostępu może już zmieniać
konfigurację stocka. `--skip-config-unlock` zakłada gotowy dostęp.

Zachowaj kopię konfiguracji i środowiska startowego poza routerem. Zweryfikuj
sumę SHA256 i tożsamość hosta SSH; nie omijaj kontroli znanego klucza hosta.
Udostępniony przez autora instalator ma wyłączoną kontrolę host key — wymaga
przeglądu i włączenia jej przed użyciem; nie publikujemy go tu jako gotowego,
zweryfikowanego instalatora Nexelia. Ta droga instalacji z nowym obrazem
**nie była testowana na niezmodyfikowanym stocku**. Nasz bank B zawiera
zmodyfikowane oprogramowanie TP-Link. Podczas oceny RC5 porównaliśmy kopię
B z oryginalnym wydaniem EU 1.1.2. Jądro i program aktualizujący są zgodne,
strona aktualizacji i dane wersji różnią się. Nie uruchamialiśmy aktualizacji
z B. Nie potwierdziliśmy, że zachowałaby zawartość A.

Aktualizacja istniejącej NexeliaWRT korzysta z `ax50-a-sysupgrade.bin`, według
[osobnej instrukcji](INSTALLATION.md), a nie z tego instalatora.

## English

`nexelia-ax50-20261204-ht20-fullimage.img` contains the exact kernel/rootfs
installed and read back in our bank A. Outer/subimage CRCs and the author's
parser pass. It contains no bootloader, GPHY or calibration payload.
**It is not a stock TP-Link web-upgrade image.**

The [port author's procedure](https://tplinkforum.pl/t/openwrt-25-12-6-dla-tp-link-archer-ax50-v1-alpha-1/12615)
uses the network `flash-fullimage.py` installer from
[alpha-1](https://github.com/mordesku/openwrt-tp-link-ax50/releases/tag/alpha-1).
Replace the old fullimage with ours. Linux/WSL, Python 3, OpenSSH and OpenSSL
are required. The installer may unlock SSH by changing/restoring TP-Link
configuration and rebooting, then writes the inactive bank and updates the
boot environment. It needs 26 kernel and 119 rootfs blocks of 126976 bytes,
in addition to all retained volumes. Do not remove working banks/calibration
or data to force capacity. Keep off-device configuration/bootenv backups.

Its dry-run avoids firmware writes, but access unlocking can still change
stock configuration. The author's distributed installer disables SSH host-key
checking; review and enable it before use. Verify the host identity and image
SHA256 rather than bypassing a known-host mismatch. We do not redistribute
that script as a validated Nexelia installer. **First installation from
unmodified stock with this build is not hardware-tested.** Our bank B
contains modified TP-Link firmware. During RC5 review we compared a backup
with stock EU 1.1.2. The kernel and updater match, while the upgrade page
and version metadata differ. We did not run an update from B or verify
that doing so would preserve A.

For an existing NexeliaWRT bank-A installation use `ax50-a-sysupgrade.bin`
and the [upgrade guide](INSTALLATION.en.md).
