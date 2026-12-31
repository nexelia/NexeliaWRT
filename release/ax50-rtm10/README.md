# NexeliaWRT RTM.10 / eksperymentalne OWC.06 — Linux 7.3.11

Źródła i pliki: tag `ax50-7311-rtm10-owc06-20261231` w NexeliaWRT na
GitHubie i Nexelia Git. Cztery sysupgrade to NexeliaWRT/OWC × Intel-MIPS/Lantiq.
Fizycznie sprawdzono **NexeliaWRT Intel-MIPS RTM.10**. Pozostałe trzy obrazy
są eksperymentalne; nie są automatycznie aktywowane w ich kanałach stable.
Wyniki i ograniczenia: [TESTING.md](TESTING.md).

## Dotychczasowy NexeliaWRT Intel-MIPS

System → Aktualizacje → Sprawdź aktualizacje → Pobierz lub Pobierz i zaktualizuj.
Zapis dotyczy bieżącego banku, a ustawienia pozostają. Najpierw wykonaj ich kopię.

**Jeśli używasz HA, wykonaj migrację przed instalacją.** RTM.10 wymaga HTTPS
oraz tokenu; stary HTTP przestanie odbierać dane. Zachowano identyfikatory
16 encji. [Instrukcja migracji](../../docs/AX50-HA-AUTH-MIGRATION.md) oraz
archiwum `Nexelia-AX50-HA-TLS-0.1.0.zip` opisują zaufanie do indywidualnego
certyfikatu bez wyłączania weryfikacji TLS. Integracja domyślnie jest wyłączona.

## Pierwsza instalacja z fabrycznego firmware

Zachowany instalator **0.2.1** jest dostępny jako DEB, EXE i launcher Python
na Linux x86_64/glibc w wydaniu `ax50-rtm08-owc04-20261226`. Użyj jego
oryginalnego obrazu startowego RTM.08, a następnie aktualizuj przez panel do
RTM.10. Nie zmieniano silnika ani bajtów istniejących DEB/EXE. Testowy
instalator 0.3.1 wymagający SSH nie zastępuje pierwszej instalacji z fabryki.
Plik sysupgrade nie jest kontenerem first-install i nie należy go podmieniać
w instalatorze ani fabrycznym panelu jako innego formatu.

## UART

Każdy obraz ma osobne archiwum `uart-components.tar.gz` z dokładnym kernelem,
rootfs i manifestem. Archiwum narzędzi zawiera konsolę dla Linux/Windows
oraz ekstraktor wymagający niezależnie zaufanego SHA obrazu. Nie zawiera
potwierdzonego automatycznego zapisu NAND; nie stosuj historycznych komend
RAM do trwałego zapisu. Nie zmieniaj kalibracji, bootloadera ani układu banków.

## Źródła i sumy

`SHA256SUMS` obejmuje wszystkie załączniki. Sysupgrade mają również podpisy
weryfikowane przez router. `SOURCE.md` przypisuje źródła do obu portów.
To wydanie społecznościowe, a nie oficjalne wydanie OpenWrt. Autorstwo i
licencje zachowano w źródłach i pliku NOTICE.
