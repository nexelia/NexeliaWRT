# Publiczne pobieranie AX50 v1 EU

Użytkownik zlecił publiczne wydanie obrazów, instalatorów Windows/Debian,
porównanie NexeliaWRT z OWC i prawdziwe zrzuty paneli na GitHubie,
Nexelia Git oraz nexelia.pl. Odbiorca ma móc sam przeprowadzić pierwsze
wgranie na swoim zgodnym routerze.

Potwierdzono działające RTM.08 / Intel-MIPS / Linux 7.3.7 na fizycznym AX50.
OWC.04 / Lantiq / 6.18.67 ma testy struktury, podpisów i dodatku HA;
pełny rozruch OWC.04 nie jest potwierdzony. Nie przedstawiać go jako
oficjalnego wydania OpenWrt ani stabilnego RTM. Installer RC3 w publicznym
wydaniu wskazuje starsze RTM.03 i OWC.03; wymaga nowego katalogu i budowy.
Nie flashować działającego routera w ramach publikacji. Katalog aktualizacji
pozostaje bez zmian. Zachować źródła, licencje i autorstwo oraz informację
o niepotwierdzonych prawach do oddzielnych blobów producentów.

Kontrole: zgodność składników fullimage z sysupgrade, limity obu banków,
CRC/SHA/podpisy, brak konfiguracji domowej i kluczy w obrazie, testy A/B
na atrapach, testy pakietów obu platform, anonimowe pobieranie i sumy
z trzech opublikowanych miejsc. Zrzuty bez prywatnych danych; środowisko
podglądu opisane jawnie. Ostrzeżenie o ryzyku przed pierwszym zapisem.
