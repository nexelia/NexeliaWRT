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

## 2026-12-13 · 5 GHz STA · WPA3 SAE + PMF

[7.3.7 · c016cebd](https://github.com/nexelia/NexeliaWRT/commit/c016cebd)
· [6.18.67 · 6077e6e1](https://github.com/nexelia/NexeliaWRT/commit/6077e6e1)

PL — Dla klienta 5 GHz zalecamy na razie **HE80**. Na obu jądrach
zmiana szerokości w UCI zadziałała w kolejności 160 → 80 → 160 → 80 MHz.
Potwierdziliśmy szerokość przez iw po każdym połączeniu. Na HE160 nadal
występują duże spadki transferu. Przyczyna pozostaje otwarta.

EN — We recommend **HE80** for this 5 GHz station setup. Both kernels
followed the UCI width changes in order (160 → 80 → 160 → 80 MHz).
We verified the width with iw after each association. HE160 throughput
still varies widely. The root cause is open.

Local RAM builds · ASUS channel 100 · laptop and AX50 share airtime.
iperf3 TCP, 6 s per direction after 1 s warm-up, receiver Mb/s.
A = laptop, B = AX50. RTX = B → A single-stream TCP retransmissions.

| Linux | MHz | Run | A → B ×1 | B → A ×1 | A → B ×4 | B → A ×4 | RTX |
|---|---:|---:|---:|---:|---:|---:|---:|
| 7.3.7 | 80 | 1 | 125.2 | 280.7 | 216.9 | 333.1 | 0 |
| 7.3.7 | 80 | 2 | 86.6 | 281.2 | 197.1 | 317.9 | 0 |
| 7.3.7 | 160 | 1 | 39.5 | 15.2 | 195.7 | 18.4 | 1191 |
| 7.3.7 | 160 | 2 | 28.3 | 79.5 | 189.1 | 18.2 | 1806 |
| 6.18.67 | 80 | 1 | 134.9 | 278.0 | 234.1 | 357.2 | 0 |
| 6.18.67 | 80 | 2 | 197.5 | 211.8 | 230.2 | 365.4 | 15 |
| 6.18.67 | 160 | 1 | 27.2 | 87.0 | 149.3 | 10.3 | 379 |
| 6.18.67 | 160 | 2 | 42.7 | 0.2 | 83.3 | 153.8 | 97 |

### LAN1 ↔ WLAN · routing

PL — Oddzielne pomiary przekazywania ruchu między kartami laptopa
przez LAN1, AX50 i ASUS-a. Dwa transfery po 64 MiB w każdym kierunku,
bez przyspieszania przepływów. Liczniki obu interfejsów potwierdziły
trasę. Ta próba używa jednocześnie DNAT i SNAT, czego PAE nie obsługuje.

EN — Separate forwarding runs between laptop adapters via LAN1, AX50
and ASUS. Two 64 MiB transfers per direction with flow offload disabled.
Interface counters confirmed the path. This setup uses simultaneous
DNAT and SNAT, which PAE does not support.

| Linux HE80 | WLAN → LAN1 Mb/s | LAN1 → WLAN Mb/s |
|---|---:|---:|
| 7.3.7 | 113.0 / 137.7 | 221.5 / 222.6 |
| 6.18.67 | 123.0 / 128.4 | 214.4 / 218.8 |

### 7.3.7 · WPA3 AP 2.4 GHz HT20 → WPA3 STA 5 GHz HE80

PL — S25 pobrał przez zwykły NAT z laptopa w sieci ASUS-a po 32 MiB
w każdej próbie. Po przeładowaniu zapory z aktywnym AP tabela przepływów
objęła oba interfejsy. Przy sprzętowej akceleracji były trafienia PAE,
ale pobieranie trwało 14,44 i 17,68 s. Przy programowej trwało 5,22 i 8,37 s.
Te krótkie pomiary dotyczą tylko opisanej trasy radiowej.

EN — An S25 downloaded 32 MiB per run through ordinary NAT from the
laptop on the ASUS network. Reloading the firewall with the AP up
included both radios in the flowtable. With hardware offload we saw PAE
hits, yet transfers took 14.44 and 17.68 s. Software flow offload took
5.22 and 8.37 s. These short tests apply only to this wireless path.

## 2026-12-13 · S25 ↔ AX50 AP ↔ LAN1

Local RAM · 7.3.7 `b8dd20bf` · 6.18.67 `ba2a7bad` · Mb/s.
↓ LAN1 → S25 · ↑ S25 → LAN1. HTTP 200, 32 MiB per direction, phone timings.
Channel 6 or 36. One completed pair per profile. No WAN in the data path.

| GHz / mode | 7.3.7 ↓ | 7.3.7 ↑ | 6.18.67 ↓ | 6.18.67 ↑ |
|---|---:|---:|---:|---:|
| 2.4 HT20 WPA2 | 33.1 | 56.3 | 55.3 | 65.4 |
| 2.4 HT20 WPA3 | 57.2 | 54.1 | 41.1 | 52.1 |
| 5 HE80 WPA2 | 213.0 | 323.3 | 218.4 | 371.3 |
| 5 VHT80 WPA3 | 205.9 | 364.4 | 210.0 | 333.7 |

PL — **6.18.67 ma problem przy przełączaniu profili.** W dwóch startach
po przejściu z AP 5 GHz WPA2 HE80 przez tryb klienta do WPA3 VHT80
telefon zakończył uwierzytelnienie, ale nie dostał adresu. W drugiej próbie
port mostu był w stanie przekazywania, licznik RX interfejsu AP stał.
Na pierwszym uruchomieniu zawiodło też późniejsze WPA3 na 2,4 GHz.
Po świeżym starcie oba profile WPA3 działały. Wynik WPA3 5 GHz w tabeli
pochodzi z próby po przeładowaniu modułu Wave600 w RAM. Taki zabieg
przerywa pracę obu modułów radiowych. Nie jest wykonywany automatycznie.
Na 7.3.7 seria się udała po powtórzeniu skanu 2,4 GHz.
Nie potwierdzono poprawy WPA3 z HE na 5 GHz. Dla WPA3 pozostań przy VHT80.

EN — **6.18.67 has a profile-switching issue.** On two boots, switching
from a 5 GHz WPA2 HE80 AP via station mode to WPA3 VHT80 completed
authentication but yielded no DHCP lease. On the second boot the bridge
port was forwarding and the AP RX counter stalled. A subsequent 2.4 GHz
WPA3 attempt on the first boot also failed. Both WPA3 profiles worked on
a fresh boot. The 5 GHz WPA3 row uses the successful transfer after
reloading the Wave600 module in RAM. This disrupts both radios and is
never triggered automatically by this test build. The 7.3.7 series passed
after a 2.4 GHz scan retry. WPA3 HE on 5 GHz remains unresolved. Use VHT80.
