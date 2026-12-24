# AX50: polskie formularze

Źródła widoków klienta/AP/portów pochodzą z dotychczasowego portu AX50
(Mateusz Przybylski/mordesku i współtwórcy), bazowy formularz polityki haseł
z LuCI/OpenWrt. Zmiany Nexelia dotyczą tłumaczeń i opisów; logika konfiguracji
radia, portów i polityki haseł pozostaje zachowana.

91-nexelia-package-feeds usuwa wyłącznie nieistniejący oficjalny feed
intel-mips/xrx500, wyłącznie na AX50 z tym targetem. Nie zastępuje go feedem
Lantiq i nie pozwala instalować niezgodnych modułów jądra. Ogólny feed
mips_24kc/base pozostaje dostępny; nie gwarantuje to zgodności każdego pakietu
z downstreamowym firmware. Moduły 7.3.7 wymagają własnego zgodnego builda.
