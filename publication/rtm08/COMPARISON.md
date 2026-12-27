# NexeliaWRT RTM.08 a OpenWrt Community OWC.04

Oba obrazy dotyczą wyłącznie **TP-Link Archer AX50 v1 EU** i korzystają
z portu AX50 oraz pracy autorów OpenWrt. Nazwa OWC oznacza tutaj nasz pakiet
portu społecznościowego, a nie oficjalne wydanie projektu OpenWrt.

| Obszar | NexeliaWRT RTM.08 | OWC.04 |
|---|---|---|
| Platforma / jądro obrazu | Intel-MIPS / Linux 7.3.7 | Lantiq / Linux 6.18.67 |
| Panel | Nexelia Orbit: wspólne karty, ikony, wykresy i polskie opisy | Standardowy LuCI |
| Pulpit | Render AX50, odczyty procesora, pamięci, temperatur i sieci | Standardowe tabele stanu LuCI |
| Rozpoznawanie urządzeń | Nazwy lokalne, aliasy i identyfikacja producenta z OUI | Standardowe informacje klientów; bez nowej strony Orbit |
| Tryby AX50 | Klient Wi-Fi, AP, porty, DirectConnect; możliwości zależą od sterowników | Narzędzia portu AX50; nie zakładamy identycznych możliwości sterowników |
| Aktualizacje | Podpisany kanał NexeliaWRT z repozytorium | Oddzielny podpisany kanał OWC z repozytorium |
| Home Assistant | Opcjonalna integracja REST, domyślnie wyłączona | Opcjonalny dodatek integracji REST, domyślnie wyłączony |
| Instalator 0.2.0 | Pobiera wybrany first-install.img | Ten sam instalator, osobny obraz i ostrzeżenie eksperymentalne |
| Aktualny dowód sprzętowy | RTM.08 uruchomiony na naszym AX50 po OTA | Pełny rozruch OWC.04 niepotwierdzony |

RTM.08 poprawia polskie opisy klienta Wi-Fi, portów i polityki haseł,
opis AP, wygląd przycisków zapisu, zbędny wpis menu Urządzenia,
wyświetlanie producentów i aliasów oraz obsługę list pakietów.
Repozytorium pakietów użytkowych nie zastępuje repozytorium modułów jądra
dla konkretnego downstreamowego kernela. Nie instaluj przypadkowych kmod.
AdGuard Home nie jest częścią tego wydania.

Nie publikujemy porównania prędkości, zasięgu ani stabilności obu wydań:
brakuje równoważnych pomiarów sprzętowych. Nowszy numer jądra sam w sobie
nie dowodzi większej wydajności.

## Zrzuty paneli

Oba zrzuty wykonano w przeglądarce z rzeczywistych systemów plików wydania,
uruchomionych w QEMU/Malta. Nie są renderami ani zdjęciami domowej sieci.
Laboratorium używa pomocniczego jądra Malta 7.3.7; widoczne odczyty opisują VM,
a brak temperatur i portów wynika z braku fizycznego AX50.
Właściwy obraz OWC.04 zawiera jądro 6.18.67. Ten podgląd go nie testuje.

![Panel NexeliaWRT RTM.08 — laboratorium QEMU](site/img/nexelia-rtm08-overview-lab.jpg)

![Panel OWC.04 — laboratorium QEMU](site/img/owc04-overview-lab.jpg)
