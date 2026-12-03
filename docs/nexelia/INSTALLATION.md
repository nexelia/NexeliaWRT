# Instalacja NexeliaWRT

Aktualne obrazy są w [wydaniach projektu](https://github.com/nexelia/NexeliaWRT/releases).
Obsługiwany i testowany sprzęt: **TP-Link Archer AX50 v1 EU**. Nie zakładamy
zgodności z innymi rewizjami ani podobnie nazwanymi modelami.

## Najpierw rozpoznaj format

| Plik | Przeznaczenie |
| --- | --- |
| `ax50-a-sysupgrade.bin` | Własny format `ax50-a-v1`; wymaga handlera platformy z PR #7 |
| `nexelia-ax50-next-functions-fullimage.img` | Pełny kontener w formacie portu autora; inna ścieżka instalacji |
| `kernel.uImage`, `rootfs.squashfs` | Składniki obrazu dla prac rozwojowych i odzyskiwania |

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

Aktualne wydanie wymaga **26 PEB kernelA i 119 PEB rootfsA**. Handler sprawdza
układ UBI i wolne miejsce, powiększa wolumeny A w razie potrzeby, weryfikuje
zapis oraz niezmienność B. Świeży overlay otrzymuje zachowaną konfigurację,
aby stare moduły nie nadpisywały nowych. Nie instaluj kmodów z innym ABI.

## Pierwsza instalacja i odzyskiwanie

Ta instrukcja nie jest uniwersalną procedurą przejścia z fabrycznego firmware.
Użyj dokumentacji [portu źródłowego](https://github.com/mordesku/openwrt-tp-link-ax50)
odpowiedniej do jego wersji i faktycznego układu urządzenia. Bank B pozostaje
fabryczny; automatyczny failover nie został potwierdzony. Nie zmieniaj
bootloadera ani tablicy partycji według instrukcji dla innych modeli.

Zwykła konsola UART działa na testowanym egzemplarzu. Serial SysRq pozostaje
niepotwierdzone i nie może być jedyną planowaną drogą odzyskiwania.
