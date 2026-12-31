# Budowanie

Procedura, bazy i argumenty: [README](README.md#budowanie-i-odtworzenie).

Klucze prywatne pozostają poza repozytorium i archiwami. Nie zastępuj ich
nowo wygenerowanymi kluczami podczas budowania aktualizacji istniejącej serii.
Lantiq wymaga dotychczasowego klucza firmware OWC, Intel-MIPS swojego klucza.
APK nowego zestawu są podpisane aktualnym kluczem Nexelii, dołączonym jako
publiczne zaufanie w podpisanym obrazie. Poprawka OWC.04 ma stary podpis APK.

Nie publikuj bazowego obrazu OpenWrt RC5/beta jako gotowego produktu. Użyj
compose-variants.py, zachowującego przypięty userspace RTM.08/OWC.04 i wymieniającego
cały zestaw modułów. Następnie wykonaj testy oraz konwersję fullimage.
Instalator: installer/build_debian.sh; Windows: ręczny workflow
ax50-installer-test.yml na dokładnym commicie gałęzi kandydata.
