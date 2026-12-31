# Aktualizacje NexeliaWRT i społecznościowego OWC

Instalator 0.2.1 pozostaje dostępny do dotychczasowej pierwszej instalacji.
Kolejne aktualizacje systemu pobiera sam router z Nexelia Git. Nie trzeba
wymieniać instalatora przy każdym wydaniu. OWC jest niezależnym wydaniem
społecznościowym; nasz kanał nie jest oficjalną usługą OpenWrt.

## Obecni użytkownicy

- NexeliaWRT RTM.08 Intel-MIPS: System → Aktualizacje → Sprawdź aktualizacje.
  Kanał stabilny obecnie nadal oferuje RTM.08.
- OWC.04 Lantiq: pobierz podpisany `ax50-owc04-ota-compat-1.0.0-r1.apk`
  z [wydania testowego](https://github.com/nexelia/NexeliaWRT/releases/tag/ax50-7311-rtm09-owc05-20261231).
  W System → Oprogramowanie prześlij i zainstaluj pakiet, następnie otwórz
  aktualizator i kliknij Sprawdź aktualizacje. Pakiet naprawia ścieżkę do
  już zaufanego klucza. Sprawdza model i wersję; nie wgrywa firmware.
  Kanał stabilny początkowo oferuje obecne OWC.04.
- Kiedy zgodne nowe wydanie zostanie aktywowane, panel pokaże numer,
  rozmiar i listę zmian. Można wybrać Pobierz albo Pobierz i zaktualizuj.
  Samo sprawdzenie lub pobranie nie rozpoczyna zapisu flash.
- Wykonaj kopię ustawień przed instalacją. Po instalacji sprawdź wersję,
  LAN/WAN, oba pasma Wi-Fi i usługi używane w swojej konfiguracji.

RTM.09 i OWC.05 z Linux 7.3.11 są opublikowane jako kandydaci. Nie ma jeszcze
potwierdzenia ich rozruchu na fizycznym AX50. Z tego powodu nie zastąpiły
obecnych wersji stable. Obrazy sysupgrade do ręcznego testu są w wydaniu,
osobno oznaczone portem i produktem. Zwykła OTA pozostaje w tym samym porcie
i produkcie. Migracja między portami wymaga osobnego sprawdzenia ustawień.

## Kanały

Podstawa adresu: `https://git.nexelia.pl/nexelia/NexeliaWRT/updates/ax50-v1-eu/`.

| Produkt i port | Katalog kanału |
| --- | --- |
| NexeliaWRT Intel-MIPS | `nexeliawrt` |
| OWC Lantiq | `openwrt` |
| NexeliaWRT Lantiq | `nexeliawrt-lantiq` (przygotowany lokalnie) |
| OWC Intel-MIPS | `owc-intel-mips` (przygotowany lokalnie) |

Manifest `stable.txt` zawiera identyfikator modelu, port, układ banków,
wersję, rozmiar i SHA-256, podpisane usign. Obraz i lista zmian są związane
z tym samym skrótem. Przed zapisem aktualizator wymaga również weryfikacji
podpisu obrazu i zgodności przez platformowy validator. Nie wyłącza TLS,
weryfikacji podpisów ani walidatora urządzenia. Klucze prywatne pozostają
poza serwerem pobierania i repozytorium źródeł.

Przygotowanie czterech kandydatów opisuje `stage-channels.py --help`.
Skrypt tworzy tylko lokalne pliki; nie aktywuje wersji na serwerze.
