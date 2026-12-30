# Migracja dotychczasowych wydań AX50 do linii 7.3.11

Status: wymagania i ścieżki wydania; migracja nie została jeszcze wdrożona
ani potwierdzona na fizycznym routerze. Publiczne kanały pozostają bez zmian.

## Cztery kanały docelowe

Klucz wariantu: produkt (nexeliawrt/owc), baza (intel-mips/xrx500 lub
lantiq/xrx500), seria jądra. Nazwa procesora MIPS nie rozróżnia obu portów.
Nie ustalać bazy po wyglądzie panelu ani wyłącznie po uname -m.

| Obecny system | Docelowy system | Wymagana ścieżka |
| --- | --- | --- |
| NexeliaWRT RTM.08 Intel-MIPS 7.3.7 | NexeliaWRT Intel-MIPS 7.3.11 | podpisany obraz w dotychczasowym kanale OTA, po testach |
| OWC.04 Lantiq 6.18.67 | OWC Lantiq 7.3.11 | obraz zgodny z walidatorem OWC, po testach konfiguracji i sterowników |
| Starsze wydanie z innym formatem aktualizacji | ten sam produkt i port 7.3.11 | jawna lista obsługiwanych wersji; wydanie pośrednie tylko gdy konieczne |
| NexeliaWRT ↔ OWC na tej samej bazie | wybrany produkt 7.3.11 | oddzielna akcja zmiany wydania, walidacja metadanych i ustawień panelu |
| Intel-MIPS ↔ Lantiq | wybrany port 7.3.11 | oddzielny test mapowania portów, Wi-Fi i konfiguracji; nie automatyczna OTA |

## Kompatybilność wstecz

RTM.08 pobiera podpisany stable.txt ze stałego adresu nexeliawrt i akceptuje
NEXELIA-1, model ax50-v1-eu, target intel-mips/xrx500, bank AB, kanał stable,
wersję YYYY.MM.DD-RTM.NN oraz podpisane metadane dist=NexeliaWRT.
Zmiana samego numeru jądra nie wymaga zmiany produktu ani bazy. Zachować
stary adres jako punkt wejścia, istniejący klucz zaufania oraz składnię
manifestu, aby obecni użytkownicy otrzymali aktualizację przez panel.
Nie rozluźniać sprawdzania modelu, podpisu, sumy ani targetu. W razie zmiany
protokołu najpierw wydać zgodny obraz przejściowy z nowym aktualizatorem.

Przed aktywacją kanału sprawdzić rzeczywisty updater OWC.04 i starszych
obsługiwanych obrazów. Nie zakładać, że akceptują format i wersję RTM.

## Dane użytkownika i moduły

Przed zapisem zaoferować pobranie kopii ustawień. W obrębie tego samego
portu zachowanie konfiguracji wymaga testów LAN/WAN, DHCP, Wi-Fi AP/STA,
relayd, hasła administratora, HA i aktualizatora. Nie przenosić starych
kmod, katalogu /lib/modules ani całej listy pakietów bez sprawdzenia ABI.
Pakiety użytkownika odtwarzać z repozytorium pasującego do nowego wydania.
Zmiana produktu nie może przypadkiem przywrócić starego motywu z overlay.

## Warunki wydania i testy

- Obrazy muszą mieścić się w mniejszych wolumenach: kernel 25 × 126976 B,
  rootfs 119 × 126976 B. Bank rozpoznawany z działającego systemu.
- Podpisy obrazu, manifestu i paczek; zgodny kernel i wszystkie kmod.
- Test obecnego panelu: sprawdzenie, pobranie, weryfikacja nowego obrazu.
- Osobno start z A i B, aktualizacja, restart i odczyt wersji po powrocie.
- Testy czystej instalacji i zachowanej konfiguracji dla każdej bazy.
- Po błędzie pobrania/weryfikacji nie zmieniać flash ani aktywnego banku.
- Format A/B nie stanowi dowodu automatycznego rollbacku; nie obiecywać go
  bez rzeczywistego testu rozruchu i procedury odzyskania.

## Bieżąca blokada

Kompilacja Intel-MIPS zakończona, pakiety mają poprawne podpisy. Kernel
7.3.11 ma 3379591 B, limit 3174400 B: przekroczenie 205191 B. Composer
zatrzymał tworzenie RTM.09. Nie zmieniać limitu ani publikować obrazu jako
zgodnego z oboma bankami. Dla porównania RTM.08: kernel 3067000 B, ta sama
wielkość słownika LZMA 262144 B. Potrzebna analiza wzrostu konfiguracji/kodu.
