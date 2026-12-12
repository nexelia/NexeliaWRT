# Archer AX50 v1 EU · beta lab · 2026-12-12

## Polski

Poniższe wyniki dotyczą prób w RAM na pojedynczym AX50 z Linuksem 7.3.7.
Obraz 6.18.67 wymaga osobnego testu sprzętowego. Żaden wynik z poniższej
tabeli nie potwierdza jeszcze całego obrazu z GitHub Actions.

| Punkt dostępowy | WPA2 | WPA3 SAE z wymaganym PMF |
| --- | --- | --- |
| 2,4 GHz, HT20, kanał 6 | Internet potwierdzony | DHCP i HTTPS 200 |
| 5 GHz, HT20, kanał 36 | brak pomiaru | DHCP i HTTPS 200 |
| 5 GHz, VHT80, kanał 36 | brak pomiaru | DHCP i HTTPS 200 |
| 5 GHz, HE20, kanał 36 | DHCP i HTTPS 200 | awaria MR3, restart |
| 5 GHz, HE80, kanał 36 | DHCP i HTTPS 200 | awaria MR3, możliwy restart |

Dla WPA3 na 5 GHz wybierz VHT80. Nie włączaj trybu HE z WPA3 na tym AP.
W LuCI otwórz Sieć → AX50 AP. Widok pozwala zmienić tryb radia z jednym
aktywnym punktem dostępowym. Nie zmienia hasła, zabezpieczeń ani kanału.
W przypadku pierwszej konfiguracji wybierz odpowiedni tryb w ustawieniach
sieci bezprzewodowej jeszcze przed włączeniem AP. Standardowa strona LuCI
nadal udostępnia pozostałe kombinacje. Dla 2,4 GHz sprawdzono HT20.

## English

The tests used one AX50 on Linux 7.3.7 with temporary changes in RAM.
Linux 6.18.67 and the complete CI images still need separate hardware tests.
The phone obtained DHCP and HTTPS 200 with WPA3 SAE and mandatory PMF on
2.4 GHz HT20 and 5 GHz HT20 or VHT80. WPA2 worked on 2.4 GHz HT20 and
5 GHz HE20 and HE80. Untested combinations have no stability claim.

Use VHT80 for a 5 GHz WPA3 AP. Avoid HE with WPA3 on that AP. Both HE20
and HE80 triggered MR3 event 4, core 2, cause 3050 after authentication.
A router restart occurred. Starting directly in SAE mode also failed.
The Network → AX50 AP view only changes the radio mode of a single active
AP. It preserves channel, encryption and password. For initial setup select
the compatible mode in Wireless before enabling the AP. The general
Wireless settings still allow other combinations.

## Test conditions

- Galaxy S25 Ultra, HTTP status checked on HTTPS bound to the Wi-Fi interface.
  The user independently confirmed the initial 2.4 GHz WPA2 Internet test.
- 2.4 GHz AP used the 5 GHz station uplink. The 5 GHz AP tests used Huawei
  HiLink USB via cdc_ether. The modem's cellular technology was not measured.
- On 5 GHz the change from STA to AP used the corrected driver with the
  hidden master removed before AP creation. The normal STA reconnected
  to the ASUS at 160 MHz with SAE. These were short functional tests only.
- See [four-address test notes](AX50-4ADDR-LAB.md) for the station bridge scope.
- Do not flash RAM artifacts. A successful image validation checks format,
  target and integrity. It does not certify boot, recovery or stability.
