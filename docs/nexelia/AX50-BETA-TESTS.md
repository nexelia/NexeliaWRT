# Archer AX50 v1 EU · beta lab · 2026-12-12

## Polski

Poniższe wyniki dotyczą prób w RAM na pojedynczym AX50 z Linuksem 7.3.7.
Wyniki pełnych obrazów 6.18.67 i 7.3.7 są poniżej. Żaden wynik z tej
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
See below for complete local RAM images on both kernels. CI builds still need separate tests.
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

## 7.3.7 · 1d1fd02a · RAM

PL — Pełny lokalny obraz z RAM uruchomił cztery procesory logiczne.
Sterownik przejął licznik CPU0 po 2,38 s. Po sześciu minutach watchdog
nadal działał. LAN1 zestawił 1 Gb/s. Telefon uzyskał DHCP i HTTPS 200
przez Huawei na 5 GHz VHT80, następnie na 2,4 GHz HT20 przy obu
aktywnych radiach. Obie próby używały SAE z wymaganym PMF.
W tym obrazie wykryto konflikt zasobów czujnika SoC i brak wyzwalacza LED USB.

EN — The full local RAM image booted four logical CPUs. The CPU0 watchdog
handoff took place at 2.38 s and the watchdog was still running after six
minutes. LAN1 negotiated 1 Gbit/s. A phone obtained DHCP and HTTPS 200 via
Huawei on 5 GHz VHT80, then on 2.4 GHz HT20 with both radios active.
Both tests used SAE with required PMF. This revision showed a SoC sensor
resource conflict and a missing USB LED trigger.

RAM boot guard test parameters included rdinit=/init, maxcpus=4 and
watchdog.open_timeout=45. The RAM-only module option accepts an armed CPU0
timer with the expected configuration and reload value. Normal flash
boot retains the default refusal to take over an active timer.

## 2026-12-13 · AX50 v1 EU · local initramfs

| RAM build | 2.4 GHz WPA2 HT20 | 2.4 GHz WPA3 HT20 | 5 GHz WPA2 HE80 | 5 GHz WPA3 VHT80 |
| --- | --- | --- | --- | --- |
| OpenWrt 6.18.67 f8d983e2 | 200 | 200 | 200 | 200 |
| NexeliaWRT 7.3.7 36c6ec02 | 200 | 200 | 200 | 200 |

PL — Każde pole oznacza udaną próbę HTTPS z Galaxy S25 Ultra po Wi-Fi
przez modem Huawei HiLink. Telefon uzyskał adres przez DHCP i odpowiedzi
na ping z LAN oraz Internetu. Kanały 6 i 36, WPA3 z wymaganym PMF.
W pierwszej próbie WPA2 na 7.3.7 testowa konfiguracja DHCP pomijała bramę.
Po usunięciu tej opcji próba się powiodła. Oba obrazy uruchomiły cztery
procesory logiczne, watchdog, LAN1 1 Gb/s, stronę logowania LuCI, odczyt
temperatur i wyzwalacz diody USB. To krótkie testy AP. Pozostają do
sprawdzenia stabilność długoterminowa, powtarzalność łączenia klienta
i pełny most 4addr. Dla WPA3 na 5 GHz nadal używamy VHT80.

EN — Each cell records a successful HTTPS request from a Galaxy S25 Ultra
over Wi-Fi via Huawei HiLink. DHCP, LAN ping and Internet ping passed.
Channels 6 and 36, required PMF for WPA3. The first 7.3.7 WPA2 run had
no gateway due to a lab DHCP override. The repeat passed after removing it.
Both images showed four logical CPUs, a running watchdog, 1 Gbit/s LAN1,
the LuCI login page, temperature readings and the USB LED trigger.
These short AP tests leave long-term stability, repeatable station reconnects on these
builds and end-to-end 4addr unverified. Keep 5 GHz WPA3 at VHT80.

| RAM image | SHA-256 |
| --- | --- |
| f8d983e2 | 9b0fbabe30d9071f423661d34799ba09a640a1cd50c79c08c3a038fbe55803b1 |
| 36c6ec02 | 8b410a68e2496a2150770b905835d04317f9a6e5f16e5300c37db712a69eef3b |

## 2026-12-13 · STA · ASUS

PL — Oba lokalne obrazy uzyskały DHCP i odpowiedzi z Internetu jako
klient WPA2 oraz WPA3 na 2,4 GHz HT20 i 5 GHz HE160. Na obu telefon
połączony z AP WPA3 2,4 GHz otworzył stronę przez klienta WPA3 5 GHz.
Wystąpiły rozłączenia z kodem 15, zwłaszcza w 6.18.67. Tam po przełączeniu
z SAE na WPA2 na 5 GHz przy aktywnym AP przez ponad 70 s brakowało DHCP.
Ponowna próba po zatrzymaniu obu radiów bez AP i z automatycznym MAC
powiodła się. Przyczyna pozostaje do ustalenia.

EN — Both RAM builds obtained DHCP and public ping replies as WPA2 and
WPA3 stations at 2.4 GHz HT20 and 5 GHz HE160. A phone on a 2.4 GHz WPA3
AP reached HTTPS via the 5 GHz WPA3 station on both. Reason 15 disconnects
occurred on both, especially 6.18.67. Switching that build from SAE to WPA2
on 5 GHz with the AP active gave no lease for over 70 s. A repeat after
stopping both radios without the AP and with automatic MAC succeeded.
The cause remains open. Manual radio down/up restored DHCP and ping
within 22 s on 6.18.67 (5 GHz WPA2) and 19 s on 7.3.7 (2.4 GHz SAE).
An upstream service interruption was not simulated.

## 2026-12-13 · 45 min · 7.3.7 36c6ec02

PL — W 181 próbkach co 15 s działały Ethernet, połączenie WPA3 5 GHz
i brama ASUS-a. Odpowiedzi z Internetu 177/181, a przez Wi-Fi laptopa
bezpośrednio do ASUS-a 129/132 w krótszym pomiarze. SoC 52,1–56,1°C.
Test przy niewielkim ruchu. Pod obciążeniem potrzebne są dalsze próby.

EN — All 181 samples taken 15 s apart showed working Ethernet, a connected
5 GHz WPA3 station and replies from the ASUS gateway. Internet ping returned
177/181, and a shorter direct laptop Wi-Fi control returned 129/132.
SoC 52.1–56.1°C. Light traffic only. Sustained load testing is pending.

[6.18.67 CI](https://github.com/nexelia/NexeliaWRT/actions/runs/49035521938)
and [7.3.7 CI](https://github.com/nexelia/NexeliaWRT/actions/runs/49035514567)
passed. The CI artifacts differ from local RAM builds. Wave600, GRX500 hwmon,
watchdog and USB LED module contents matched in each pair.

## 2026-12-13 · station recovery

[6.18.67 · 436d8b84](https://github.com/nexelia/NexeliaWRT/actions/runs/49046009902)
· [7.3.7 · ce4974df](https://github.com/nexelia/NexeliaWRT/actions/runs/49046004358)

PL — Na obu lokalnych obrazach RAM zasymulowano brak odpowiedzi usługi
w oddzielnej kopii procesu kontrolnego. Po sześciu próbach nastąpił
rzeczywisty restart radia. DHCP wróciło po 15 s na obu jądrach.
Na 6.18.67 zasymulowano także rosnący licznik utrat połączenia podczas
skanowania. Po 91 s nastąpił restart radia i po kolejnych 16 s wróciło DHCP.
Przyczyna rozłączeń z kodem 15 nadal wymaga ustalenia.

W osobnej 45-minutowej próbie 6.18.67 przy małym obciążeniu wszystkie
181 pomiarów co 15 s potwierdziło działanie LAN, klienta WPA3 na 160 MHz,
bramy i dostępu do Internetu. Pomiar kontrolny przez ASUS-a 181/181.
Temperatura SoC 53,9–57,8°C. Bez błędów RX i TX na LAN1.

EN — On each local RAM build an isolated copy of the monitor received
simulated missing supplicant replies. After six polls a real radio restart
restored DHCP in 15 s on both kernels. On 6.18.67 a simulated rising carrier
drop counter while scanning triggered a real restart after 91 s and DHCP
returned 16 s later. The reason 15 disconnect cause remains unresolved.
Run the host-side regression checks with `sh scripts/ax50-reconnect-test.sh`.

A separate 45-minute light-load run on 6.18.67 passed all 181 samples
at 15 s intervals across LAN, 160 MHz WPA3 station, gateway and Internet.
The simultaneous ASUS control passed 181/181. SoC 53.9–57.8°C.
No LAN1 RX or TX errors. CI checks passed and the recovery script matched
the hardware-tested local image on each branch. The binaries differ.
