# Instalacja NexeliaWRT

**Instrukcja archiwalna dla zgodnego aktualizatora banku A.** Nie stosuj jej do RC5 ani do obrazów RAM.

Polski · [English](INSTALLATION.en.md)

[Pliki starszych wydań](DOWNLOADS.md) · [Stan Intel-MIPS RC5](RTM.md)
Obsługiwany i testowany sprzęt: **TP-Link Archer AX50 v1 EU**. Nie zakładamy
zgodności z innymi rewizjami ani podobnie nazwanymi modelami.

## Najpierw rozpoznaj format

| Plik | Przeznaczenie |
| --- | --- |
| `ax50-a-sysupgrade.bin` | Własny format `ax50-a-v1`; wymaga handlera platformy z PR #7 |
| `ax50-updater-files.tar.gz` | Dwa pliki obsługi aktualizatora dla zgodnego portu OpenWrt w banku A; to nie firmware |
| `nexelia-ax50-20261204-ht20-fullimage.img` | Archiwalny kontener autora. Nie wgrywaj go przez panel TP-Link ani sysupgrade. [Pierwsza instalacja](FIRST-INSTALL.md) |
| `kernel.uImage`, `rootfs.squashfs` | Składniki obrazu dla prac rozwojowych i odzyskiwania |

Wydanie PAE udostępnia kompletny sysupgrade z kernelem i rootfs, a nie obraz
factory do panelu TP-Link. Kontener fullimage jest odrębnym
formatem, którego nie można stosować zamiennie z sysupgrade.

**Nie podawaj fullimage jako sysupgrade.** Nie wysyłaj naszego pliku
sysupgrade do fabrycznego panelu TP-Link ani do niezmodyfikowanej alpha-5.
Nie używaj wymuszenia `sysupgrade -F` do ominięcia walidacji modelu/formatu.

## Aktualizacja istniejącej instalacji z naszym handlerem

1. Zachowaj poza routerem kopię konfiguracji oraz bieżącego obrazu. Zapewnij
   dostęp przez Ethernet i przygotowaną drogę odzyskiwania.
2. Sprawdź model, aktywny bank A i obecność naszego handlera
   `/usr/libexec/ax50-image-check`. Przeczytaj
   [pełną dokumentację banku A](../ax50/bank-a-sysupgrade.md).
3. Pobierz plik oraz `SHA256SUMS` z tego samego wydania. Sprawdź sumę SHA256
   po pobraniu i po przesłaniu obrazu na router.
4. Wykonaj standardową walidację, wskazując rzeczywistą ścieżkę pliku:
   `sysupgrade -T /tmp/ax50-a-sysupgrade.bin`. Jeżeli odrzuca obraz, wyjaśnij
   przyczynę przed dalszymi działaniami.
5. Zgodny obraz instaluje standardowe `sysupgrade` lub obsługujący go LuCI.
   Podczas zapisu nie odłączaj zasilania.
6. Po restarcie sprawdź konfigurację, logi, dostęp do administracji i ruch
   klienta Wi-Fi → Ethernet. Sam ekran logowania nie dowodzi działania Internetu.

Opisany tu obraz PAE wymaga **26 PEB kernelA i 119 PEB rootfsA**. Handler sprawdza
układ UBI i wolne miejsce, powiększa wolumeny A w razie potrzeby, weryfikuje
zapis oraz niezmienność B. Świeży overlay otrzymuje zachowaną konfigurację,
aby stare moduły nie nadpisywały nowych. Nie instaluj kmodów z innym ABI.

## Pierwsza instalacja i odzyskiwanie

Ta instrukcja nie jest uniwersalną procedurą przejścia z fabrycznego firmware.
Użyj dokumentacji [portu źródłowego](https://github.com/mordesku/openwrt-tp-link-ax50)
odpowiedniej do jego wersji i faktycznego układu urządzenia. Aktualizator
pozostawia bank B bez zmian; automatyczny failover nie został potwierdzony. Nie zmieniaj
bootloadera ani tablicy partycji według instrukcji dla innych modeli.

Zwykła konsola UART działa na testowanym egzemplarzu. Serial SysRq pozostaje
niepotwierdzone i nie może być jedyną planowaną drogą odzyskiwania.

## Dodanie aktualizatora do wcześniejszego zgodnego portu

Pomiń ten krok, jeśli właściwy handler już działa. Dotyczy istniejącego
portu OpenWrt dla AX50, **nie fabrycznego firmware TP-Link**. Pobierz i sprawdź
sumę `ax50-updater-files.tar.gz`, prześlij archiwum do `/tmp`, a następnie
wykonaj odczytową kontrolę układu:

```sh
mkdir -p /tmp/nexelia-updater
tar -xzf /tmp/ax50-updater-files.tar.gz -C /tmp/nexelia-updater
sh -c '. /tmp/nexelia-updater/usr/libexec/ax50-image-check; AX50_KERNEL_PEBS=26; AX50_ROOT_PEBS=119; ax50_check_layout'
```

Kontynuuj wyłącznie po poprawnym zakończeniu polecenia. Sprawdź dostępność
`ubiupdatevol`, `ubirsvol`, `ubiblock`, `sha256sum`, `head`, `jsonfilter`,
`fwtool` i `tar`. Zapisz dotychczasowe pliki i zainstaluj dostarczone źródła:

```sh
backup_dir="/root/nexelia-updater-backup-$(date +%Y%m%d-%H%M%S)"
mkdir -m 700 "$backup_dir"
[ ! -f /lib/upgrade/platform.sh ] || cp /lib/upgrade/platform.sh "$backup_dir/platform.sh"
[ ! -f /usr/libexec/ax50-image-check ] || cp /usr/libexec/ax50-image-check "$backup_dir/ax50-image-check"
mkdir -p /lib/upgrade /usr/libexec
cp /tmp/nexelia-updater/usr/libexec/ax50-image-check /usr/libexec/ax50-image-check
chmod 755 /usr/libexec/ax50-image-check
cp /tmp/nexelia-updater/lib/upgrade/platform.sh /lib/upgrade/platform.sh
```

To instaluje pliki aktualizatora, bez zapisu obrazu do UBI. Następnie wykonaj
kopię konfiguracji poza routerem, sprawdzenie SHA256 oraz `sysupgrade -T`
opisane wyżej. Nie pomijaj odrzucenia obrazu przez `sysupgrade -F`.
Sam handler był używany na naszym sprzęcie; ręczna procedura jego dodania
nie oznacza sprawdzenia każdej wcześniejszej wersji portu.

## Po pierwszym uruchomieniu

Aktualizacja zwykle zachowuje dotychczasowe ustawienia. Czysta instalacja
korzysta z domyślnych ustawień LAN OpenWrt, zwykle `192.168.1.1`, login `root`,
początkowo bez hasła. Ustaw własne hasło przez `passwd` lub LuCI.
Obraz nie zawiera naszych danych Wi-Fi, kluczy SSH ani kalibracji — ta jest
odczytywana z urządzenia użytkownika podczas startu.

W LuCI dołącz do własnej sieci jako klient Wi-Fi, z interfejsem uplinku DHCP
w strefie WAN i portami Ethernet w LAN. Podaj własne SSID/klucz i dopasuj
WPA2 lub WPA3/PMF do nadrzędnego AP. Sprawdzony tryb jest routowanym NAT,
a nie przezroczystym mostem warstwy drugiej.

Sprzętowy NAT jest dostępny, ale **nie jest wymuszany w czystym obrazie**.
W odpowiedniej konfiguracji włącza się go następująco:

```sh
uci set firewall.@defaults[0].flow_offloading=1
uci set firewall.@defaults[0].flow_offloading_hw=1
uci commit firewall
/etc/init.d/firewall reload
```

Sprawdź później rzeczywisty ruch. Pozostają ograniczenia szybkich trybów
klienta i niewyjaśniony pojedynczy timeout na 2,4 GHz; opisuje je
[audyt wydajności](PERFORMANCE.md). Pakiety kmod muszą pasować do ABI obrazu.
