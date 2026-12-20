# Plan prac Nexelia

[Aktualny stan Intel-MIPS RC5](RTM.md) · [Publiczne pliki](DOWNLOADS.md)

Cel rozszerzony: **oficjalne wsparcie Archer AX50 v1 EU w OpenWrt**.
Audyt głównego drzewa, etapy Beta → RC → upstream i kryteria ukończenia:
[plan oficjalnego wsparcia](OFFICIAL-SUPPORT.md).

Status odnosi się do testów opisanych w
[raporcie sprzętowym](../ax50/next-functions-validation.md).

Szczegółowe priorytety: [lista pozostałych zadań](TODO.md).
Pomiary i stan akceleracji: [audyt wydajności](PERFORMANCE.md).

## Priorytet: stabilny Internet Wi-Fi → kabel

- [x] Klient na 2,4 GHz i 5 GHz, DHCP i NAT do Ethernet LAN.
- [x] WPA3 SAE/H2E z PMF oraz fabryczne adresy MAC.
- [x] Kontrola lokalnej bramy i kontrolowana próba odzyskania połączenia.
- [ ] Fizyczny zanik/powrót AP i długie testy ciągłości ruchu.
- [x] HT40/VHT80/HE80 i HE20 na 2,4 GHz z rzeczywistymi danymi.
- [ ] Dalsza optymalizacja agregacji i wydajności; HE nie przewyższył VHT.
- [x] Funkcjonalne testy software flowtable oraz hardware NAT/PAE: TCP/UDP,
  rzeczywiste liczniki sprzętowe, usuwanie sesji i izolacja dwóch tablic.
- [ ] Długa stabilność hardware NAT na obu pasmach; wyjaśnienie timeoutu 2,4 GHz.

## Pozostałe funkcje routera

- [x] Podstawowe odczyty temperatur, diody i lokalny indeks pakietów.
- [x] Huawei HiLink jako USB CDC Ethernet, przełączenie trybu i DHCP.
- [x] Wszystkie porty LAN oraz opcjonalny WAN jako piąty LAN.
- [x] Opcjonalny relayd IPv4 bez NAT, DHCP od upstreamu, powrót i restart.
- [x] Aktualizacja banku A z kontrolą obrazu i zapisu, zachowany bank B.
- [ ] Naprawa/test AP 5 GHz; pełne testy AP+STA oraz wielu SSID/VAP.
- [ ] Ethernet WAN jako uplink, VLAN-y i szersze testy izolacji oraz port–port.
- [ ] IPv6 z działającym upstreamem i delegacją prefiksu.
- [x] Rzeczywista transmisja LTE przez Huawei HiLink, potwierdzona trasą i licznikami.
- [ ] Sprawdzenie przełączania uplinków i pozostałych trybów modemów.
- [ ] Serial SysRq, reset, odtwarzanie kopii i testy zaniku zasilania.

## Dodatki Nexelia

- [ ] NUT: obsługa UPS przez USB i monitoring zasilania.
- [ ] Dalsze usprawnienia telemetrii i obsługi systemu.
- [ ] Rozbudowa interfejsu po ustabilizowaniu funkcji sieciowych.

Zachowujemy bank B ze zmodyfikowanym oprogramowaniem TP-Link. Funkcje planowane nie są
obietnicą ich dostępności w aktualnym obrazie.
