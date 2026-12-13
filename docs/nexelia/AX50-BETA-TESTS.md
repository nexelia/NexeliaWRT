# Archer AX50 v1 EU · OpenWrt / NexeliaWRT · RAM beta

## 2026-12-13 · AX50 v1 EU · Test fizyczny / Hardware test

| Obraz lokalny / Local image | SHA-256 initramfs | GitHub Actions |
| --- | --- | --- |
| OpenWrt 6.18.67 · 73355d4e | `a9ed1892c857df2a29d21c41bc5dabb2731b4ef41324d6a0291d7b6bc662617d` | [49113553400](https://github.com/nexelia/NexeliaWRT/actions/runs/49113553400) |
| NexeliaWRT 7.3.7 · 3c9b0116 | `2f6ee490d33ae5b0310e47290fad162da38aa5813b6a0659633c62b526229898` | [49113548185](https://github.com/nexelia/NexeliaWRT/actions/runs/49113548185) |

PL — Oba obrazy lokalne uruchomiono w RAM na pojedynczym routerze.
Działały cztery rdzenie, watchdog, LAN1 1 Gb/s i procd. Na obu jądrach
zamontowano cgroup2, przypisano jeden proces do tymczasowej grupy,
potwierdzono zdarzenia populated 1 i 0 oraz dodatni czas CPU. Grupa
została usunięta. Test nie obejmował wymuszania limitów pamięci ani CPU.

EN — Both local images ran in RAM on one router. Four CPUs were online,
the watchdog was running, LAN1 negotiated gigabit and procd ran as PID 1.
Both kernels mounted cgroup2. A temporary group tracked a child process,
reported populated 1 then 0, accounted CPU time and was removed. CPU and
memory limit enforcement were outside this test.

### AP · Galaxy S25 series · LAN1

| Pasmo / Band | Tryb / Mode | PMF | 6.18.67 ↓ / ↑ Mb/s | 7.3.7 ↓ / ↑ Mb/s |
| --- | --- | --- | ---: | ---: |
| 2.4 GHz | WPA2 HT20 | off | 68.3 / 49.1 | 56.8 / 25.0 |
| 2.4 GHz | WPA3 HT20 | on | 45.8 / 48.4 | 53.6 / 26.0 |
| 5 GHz | WPA2 HE80 | off | 207.4 / 92.1 | 199.1 / 211.4 |
| 5 GHz | WPA3 VHT80 | required | 236.9 / 377.2 | 201.6 / 297.3 |

PL — Pojedyncze lokalne transfery HTTP po 32 MiB w każdym kierunku,
mierzone na laptopie. ↓ do telefonu, ↑ z telefonu. Potwierdzono wzrost
liczników RX i TX każdej stacji. To orientacyjne wartości dla krótkich
transferów, bez pomiaru maksymalnej ani trwałej przepustowości.
Na kanale 36 dla AP WPA3 wymuszono w konfiguracji HE80. Skrypt
netifd wybrał VHT80 podczas uruchamiania, zachowując wpis HE80 w UCI.
Hostapd potwierdził SAE i wymagane PMF, a sterownik MFP na stacji.
Natywny HE80 z SAE w AP nadal ma problem MR3. Nie sprawdzono tu
automatycznego wyboru dla HE20, HE40, HE160 i trybu mieszanego na sprzęcie.

EN — Single local HTTP transfers of 32 MiB in each direction timed on
the laptop. ↓ to phone, ↑ from phone. Per-station RX and TX counters
increased in every case. These short samples do not establish peak
or sustained throughput. On channel 36 the WPA3 AP requested HE80.
Netifd selected VHT80 at runtime, leaving HE80 in UCI. Hostapd had SAE
and required PMF. The driver reported MFP for the phone. Native HE80
with SAE in AP mode still has the MR3 issue. Automatic fallback for
HE20, HE40, HE160 and mixed authentication still needs hardware tests.

### STA · WPA2 / WPA3

| STA | MHz | 6.18.67 | 7.3.7 |
| --- | --- | ---: | ---: |
| WPA3 SAE HT20 | 2437 | 6.4 s | 12.6 s |
| WPA2 PSK HT20 | 2437 | 12.6 s | 18.8 s |
| WPA2 PSK HE80 | 5620 | 9.5 s | 9.5 s |
| WPA3 SAE HE80 | 5620 | 15.7 s | 6.4 s |

PL — Pierwsze wykrycie trasy po powrocie polecenia włączającego radio,
jeden pomiar na kombinację. W każdej próbie po połączeniu uzyskano
5/5 odpowiedzi bramy oraz 3/3 z Internetu. SAE negocjowało PMF. Brak
błędów RX i TX na LAN1 po cyklu. Innych portów w tej serii nie sprawdzano.

EN — Time to first observed route after the radio start command returned,
one sample per combination. Each connected client got 5/5 gateway and
3/3 Internet replies. SAE negotiated PMF. LAN1 RX and TX error counts
were zero after the cycle. Other ports were outside this run.

### USB · Huawei E3372 HiLink · LTE

PL — Na obu jądrach urządzenie 12d1:14dc korzystało z cdc_ether
i uzyskało adres przez tymczasowy profil DHCP na eth1. Na 7.3.7 modem
potwierdził LTE i dwukrotnie uzyskano 5/5 odpowiedzi z Internetu.
Przy pierwszym uruchomieniu 6.18.67 modem zgłaszał rozłączenie
(kod 902) pomimo dostępności panelu. Kolejne uruchomienie tego samego
pliku dało połączenie LTE (901, 19/101) oraz 5/5 odpowiedzi przez eth1.
Nie ustalono przyczyny wcześniejszego rozłączenia.

Po wyłączeniu radia na 6.18.67 jedyną domyślną trasą było eth1
i uzyskano 5/5 odpowiedzi. Po ponownym włączeniu radia wystąpiły trzy
rozłączenia z kodem 15. Klient sam odzyskał DHCP i pierwszeństwo trasy
przez wlan1 około 49 s po rozłączeniu. Internet odpowiedział 5/5.
Nie sprawdzano zachowania istniejących sesji ani awarii Internetu
przy zachowanej łączności z AP.

EN — Both kernels used cdc_ether for 12d1:14dc with temporary DHCP on
eth1. On 7.3.7 the modem reported LTE and both Internet samples returned
5/5. On the first 6.18.67 boot its panel was reachable, but reported
disconnected (902). The same image on the next boot reported connected
LTE (901, 19/101) and 5/5 Internet replies via eth1. The earlier failure
remains unexplained.

With the 6.18.67 radio down, eth1 was the sole default route and delivered
5/5 replies. After enabling Wi-Fi three disconnects with reason 15 occurred.
DHCP and the preferred wlan1 route recovered automatically about 49 seconds
after disconnection. Internet probes then returned 5/5. Session continuity
and upstream outages with an associated AP were not tested.

### CI · SHA-256

- 6.18.67 · `129f97d9e683f8b206a3723c6a8c08cd303d5b6c5270a99ba487c87ecc9e4cd7`
- 7.3.7 · `adb88e264c0286bd72681ea5215d45e67d1bdae58dfa59c847e260012ed2fdb3`

PL — Sprawdzono pobrane archiwa CI. Z lokalnymi obrazami zgadzają się
wszystkie moduły (83 i 82) oraz skrypty Wi-Fi. W każdej parze różni się
12 wpisów initramfs, w tym klucz publiczny pakietów, metadane wersji,
iperf3 i libcrypto. Na sprzęcie uruchomiono pliki lokalne.

EN — Both CI downloads passed verification. All modules (83 and 82)
and the checked Wi-Fi scripts matched the local images. Each pair differs
in 12 initramfs entries including the package public key, version metadata,
iperf3 and libcrypto. The hardware runs used local builds.

### Stabilność / Stability

PL — Przez pięć minut po powrocie na Wi-Fi na 6.18.67 uzyskano 300/300
odpowiedzi po LAN, 300/300 do bramy przez wlan1 i 286/300 do Internetu.
Licznik utraty nośnej wlan1 nie wzrósł. Błędy RX i TX LAN1 pozostały
zerowe. Osobny pomiar na zainstalowanym cce30e93 dał 300/300 na LAN
i do bramy oraz 290/300 do Internetu przez AX50 i 285/300 bezpośrednio
z laptopa przez Wi-Fi. Nie ustalono miejsca strat pakietów.

EN — Five minutes after Wi-Fi recovery on 6.18.67 yielded 300/300 LAN,
300/300 wireless gateway and 286/300 Internet replies. The wlan1 carrier
drop count did not increase and LAN1 RX and TX error counts stayed at zero.
A separate sample on installed cce30e93 gave 300/300 for LAN and gateway,
290/300 for Internet through AX50 and 285/300 directly over laptop Wi-Fi.
The location of packet loss remains unknown.

PL — Wcześniejszy obraz 5da063cf wymagał fizycznego przywrócenia
zasilania po jednej z prób. Przyczyny nie ustalono. Przy nowych próbach
w RAM zatrzymano Wi-Fi i tymczasowy interfejs LTE przed zwykłym reboot.
Wszystkie trzy powroty do banku A (dwa z 73355d4e i jeden z 3c9b0116)
odbyły się bez ręcznego restartu. Potwierdzono SSH, zapisany cce30e93,
WPA3 i Internet. Sumy SHA-256 kernelB i rootfsB zgadzają się z kopią.
Nie wgrywano nowych obrazów do NAND. To beta do testów w RAM.
Pełny most WDS z drugim AP, natywny HE z SAE w AP, instalacja z panelu
fabrycznego oraz długotrwała stabilność pozostają poza potwierdzonym
zakresem. Opcja 4addr jest eksperymentalna i domyślnie wyłączona.

EN — One earlier 5da063cf run required physical recovery. Root cause
unknown. For the new runs we stopped Wi-Fi and the temporary LTE
interface before a normal reboot from RAM. All three returns to bank A
(two from 73355d4e and one from 3c9b0116) succeeded without manual reset.
SSH, installed cce30e93, WPA3 and Internet access were verified.
SHA-256 hashes of kernelB and rootfsB matched the backup. No new firmware
was flashed. This is a RAM test beta. End-to-end WDS with a second AP,
native HE with SAE in AP mode, OEM web installation and long-term
stability remain unverified. Experimental 4addr is disabled by default.

---

## Wcześniejsze próby / Earlier tests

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

## 2026-12-13 · 64-bit counters and sustained forwarding

Local RAM images on one EU v1 unit. No flash upgrade.

| Linux | Local commit | WLAN → LAN1 median Mb/s | LAN1 → WLAN median Mb/s | Max sampled SoC °C | WLAN RX drops during transfers |
|---|---|---:|---:|---:|---:|
| 7.3.7 | `2a262cbf` | 107.46 | 220.56 | 58.2 | 53 |
| 6.18.67 | `e65e553c` | 114.90 | 224.38 | 58.7 | 48 |

PL — Naprawiliśmy zerowanie statystyk po 4 GiB na 32-bitowej platformie.
Wave600 i ścieżka odbioru GRX500 DirectConnect używają teraz liczników
64-bitowych dla każdego procesora. Na każdym jądrze wykonaliśmy po 17
lokalnych transferów TCP po 256 MiB w każdym kierunku. Trasa prowadziła
między dwiema kartami laptopa przez LAN1, AX50 w trybie klienta WPA3
HE80 i ASUS-a na kanale 100. Obie karty Wi-Fi współdzieliły czas antenowy.
Liczniki w obu kierunkach przekroczyły 4 GiB, a iw i /proc/net/dev
pokazały zgodne wartości. Brak rozłączeń w logu podczas tych transferów
i brak przyrostu błędów RX/TX LAN1. Wystąpiły odrzucenia RX Wi-Fi.
Pętla testowa korzystała z DNAT i SNAT.

EN — Fixed counter wrap at 4 GiB on 32-bit systems. Wave600 and the
GRX500 DirectConnect receive path now use 64-bit per-CPU counters.
On each kernel we ran 17 local TCP transfers of 256 MiB per direction
between two laptop adapters through LAN1, the AX50 WPA3 HE80 station
and ASUS on channel 100. Both Wi-Fi adapters shared airtime. Both
counters crossed 4 GiB and iw agreed with /proc/net/dev. No logged
disconnects during these transfers and no new LAN1 RX/TX errors.
WLAN RX drops occurred. These are double-NAT forwarding measurements.

### Local AP · S25 · first completed pair per profile

HTTP 200 · 32 MiB each way · ↓ LAN1 → S25 · ↑ S25 → LAN1 · Mb/s

| GHz / mode | 7.3.7 ↓ | 7.3.7 ↑ | 6.18.67 ↓ | 6.18.67 ↑ |
|---|---:|---:|---:|---:|
| 2.4 HT20 WPA2 | 47.8 | 65.7 | 47.5 | 49.4 |
| 2.4 HT20 WPA3 | 53.0 | 56.6 | 46.7 | 66.6 |
| 5 HE80 WPA2 | 228.7 | 99.0 | 233.8 | 189.9 |
| 5 VHT80 WPA3 | 226.4 | 231.1 | 221.8 | 377.1 |

PL — Na 6.18.67 powtórzyliśmy pięć cykli AP WPA2 HE80 → klient HE80 →
AP WPA3 VHT80 → klient HE80. Przed kolejnym AP czekaliśmy na połączenie
klienta i trasę domyślną. Telefon przeszedł 10/10 prób DHCP i transferu.
Szybkie przełączanie z klientem HE160 pozostaje do sprawdzenia.
Na poprzednim obrazie 6.18.67 podczas próby zatrzymania radia po zmianach
trybu router sam się zrestartował. Nie ustaliliśmy przyczyny. Nowy monitor
pomija historię utrat sygnału po przerwie w pomiarach powyżej 30 sekund.

Na 6.18.67 po wyłączeniu radia klienta zapasowa trasa przez Huawei USB
przejęła ruch (6/6 ping i DNS). Po ponownym włączeniu radia odnotowano
kod 15, po czym wróciła trasa przez ASUS-a (3/3 ping). Test nie potwierdza
technologii sieci komórkowej ani przełączania w razie awarii operatora
przy zachowanej łączności z punktem dostępowym.

EN — On 6.18.67 we repeated five cycles of WPA2 HE80 AP → HE80 station →
WPA3 VHT80 AP → HE80 station. We waited for the station to connect and
obtain a default route before each AP. All ten phone DHCP and data tests
passed. Rapid switching via HE160 still needs investigation. The previous
6.18.67 image rebooted during a radio stop test after mode changes. The
cause is unknown. The new monitor discards carrier history after gaps
longer than 30 seconds.

On 6.18.67 the Huawei USB backup route took over after disabling the
station radio (6/6 ping and DNS). Re-enabling the radio produced one
reason 15 disconnect, then restored the ASUS route (3/3 ping). Cellular
technology and upstream failure with Wi-Fi still associated remain unverified.

### GitHub Actions

[7.3.7 · 2a262cbf](https://github.com/nexelia/NexeliaWRT/actions/runs/49064073533)
· [6.18.67 · e65e553c](https://github.com/nexelia/NexeliaWRT/actions/runs/49064079953)

PL — Obie kompilacje zakończone sukcesem. Sprawdzono sumy SHA-256,
formaty i zawartość initramfs. Moduły Wave600 i GRX500 oraz skrypt
odzyskiwania połączenia są identyczne z testowanymi lokalnie. Każda
para obrazów różni się w 12 innych plikach, m.in. metadanych, pakietach
APK, iperf3 i libcrypto. Na sprzęcie uruchomiono lokalne obrazy RAM.
Plik sysupgrade 7.3.7 przeszedł kontrolę formatu. Nie wykonano instalacji.

EN — Both builds passed. Verified SHA-256 lists, image formats and
initramfs contents. Wave600, GRX500 and station recovery matched the
local builds. Each pair differs in 12 other files including metadata,
APK data, iperf3 and libcrypto. Only local RAM images ran on hardware.
The 7.3.7 sysupgrade passed format checks and remains unflashed.

### 2026-12-13 · 5 GHz HE80, WPA3 SAE, PMF required / wymagany

PL — Na 7.3.7 (2a262cbf) podmieniano wyłącznie moduł Wave600 w RAM.
S25 przesyłał po 32 MiB w obie strony do laptopa po LAN, kanał 36.
Wyniki w Mb/s z perspektywy telefonu. Każdy wariant to pojedyncza próba.
Błąd 3050 oznacza awarię firmware radia MR3. Przy oknie 0 nastąpił
restart routera. Nadal zalecamy VHT80 dla AP WPA3 na 5 GHz.

EN — Only the Wave600 module in RAM was replaced on 7.3.7 (2a262cbf).
An S25 exchanged 32 MiB each way with a wired laptop on channel 36.
Rates are Mb/s from the phone's perspective. One attempt per variant.
3050 denotes an MR3 firmware fault. The router rebooted in the window 0
test. VHT80 remains recommended for a 5 GHz WPA3 AP.

| Block Ack | A-MSDU | Window | Pobieranie / Download | Wysyłanie / Upload |
| --- | --- | --- | --- | --- |
| on | off | 64 | 3050 | — |
| on | on | 0 (unchanged) | 3050 | — |
| on after authorization | on | 64 | 3050 (+1.29 s) | — |
| off | off | 64 | 18.53 | 10.45 |
| off | on | 64 | 99.47 | 11.86 |

PL — W obu próbach bez Block Ack potwierdzono MFP. Niska prędkość
wysyłania wyklucza tę zmianę jako rozwiązanie. Eksperymentalnych modułów
nie dołączono do obrazów. Po wyłączeniu radia klienta na 7.3.7 Huawei USB
przejął ruch (6/6 ping i DNS). Po powrocie Wi-Fi ponownie działała trasa
przez ASUS-a (3/3). Technologia radiowa modemu pozostaje nieznana.

EN — MFP was confirmed in both trials without Block Ack. Poor uplink
rates rule this out as a fix. No experimental modules shipped. On 7.3.7
Huawei USB took over after station radio shutdown (6/6 ping and DNS).
Wi-Fi regained priority after reconnection (3/3). The modem's cellular
radio technology remains unverified.

**6.18.67 e65e553c · lokalny sysupgrade / local sysupgrade**

PL — Sprawdzono format, sumy, identyfikator urządzenia, jądro i odczyt
SquashFS z modułami GRX500 i Wave600. Bez instalacji i testu rozruchu
z NAND. W GitHub Actions nadal publikowany jest tylko obraz RAM.

EN — Format, checksums, board ID, kernel and readable SquashFS with
GRX500 and Wave600 modules verified. No installation or NAND boot test.
The 6.18 workflow still distributes only the RAM image.

SHA-256 `ef7c554c6eb40138a4d7a849380861d3cfdf0f7f2e76d48d40f969bc2ef70ce4`

## 2026-12-13 · Linux 6.18.67 · GitHub Actions 49064079953

PL — Uruchomiono w RAM plik initramfs z [GitHub Actions](https://github.com/nexelia/NexeliaWRT/actions/runs/49064079953)
dla e65e553c. Cztery procesory logiczne, watchdog, LAN1 1 Gb/s i klient
WPA3 na kanale 100 HE80 działały. Następnie ponownie załadowano moduł
tego obrazu z opcją sta_4addr=1. Na odłączonym wlan0 wykonano test
wdev_create z oryginalnym common.uc i osobną kopią poprawionego pliku
w /tmp. Włączenie i wyłączenie WDS w starej wersji pozostawiało 4addr
aktywne. Po poprawce zwykły klient nie mógł już wejść do mostu. Próba
wyłączenia 4addr przed odłączeniem portu zwróciła „Object busy”.
Usunięto most i przywrócono tryb interfejsu. Brama odpowiedziała 3/3.

EN — Booted the e65e553c GitHub Actions initramfs in RAM. Four logical
CPUs, watchdog, 1 Gb/s LAN1 and a channel 100 HE80 WPA3 uplink worked.
Reloaded the bundled driver with sta_4addr=1. On disconnected wlan0,
tested wdev_create with the original common.uc and a separate patched
copy in /tmp. The original left 4addr enabled after switching WDS off.
The patched helper restored normal bridge rejection. Disabling 4addr
while still attached failed with “Object busy” as expected. Removed the
test bridge and restored interface type. The gateway answered 3/3.
This tests the control path only. No four-address AP was available.

### S25 ↔ LAN · 32 MiB per direction / w każdym kierunku

| AP | Pobieranie / Download (Mb/s) | Wysyłanie / Upload (Mb/s) |
| --- | ---: | ---: |
| 5 GHz WPA3 VHT80 | 214.44 | 363.98 |
| 5 GHz WPA2 HE80 | 224.16 | 326.07 |
| 2.4 GHz WPA3 HT20 | 48.46 | 66.96 |
| 2.4 GHz WPA2 HT20 | 63.45 | 54.60 |

PL — To próby lokalne z perspektywy telefonu, po jednej udanej na tryb.
Przy pierwszej próbie 2,4 GHz WPA2 telefon nie znalazł sieci. Powtórka
z wydłużonym skanowaniem przeszła. Próby AP używały fabrycznej dla tego
obrazu wersji common.uc. Nie uruchomiono tu całego obrazu z poprawką.

EN — Local transfers from the phone's perspective, one successful run per
mode. Initial 2.4 GHz WPA2 scan missed the AP. A retry with longer scan
intervals passed. AP tests used the image's original common.uc. This boot
does not qualify the complete patched image.

## 2026-12-13 · Linux 7.3.7 · NexeliaWRT c4671843

PL — Lokalny obraz RAM z poprawionym common.uc. Domyślne ustawienia
sterownika odrzuciły 4addr. Po ponownym załadowaniu modułu z parametrem
sta_4addr=1 próba wyłączenia 4addr na porcie mostu została odrzucona.
Po odłączeniu portu zwykły klient nie mógł ponownie wejść do mostu.
Pierwsze 3 pingi po przeładowaniu sterownika nie wróciły. Po zestawieniu
łącza wykonano pięć cykli z odpowiedzią bramy na 11/11 pingów.

EN — Local RAM image with patched common.uc. Driver defaults rejected
4addr. With sta_4addr=1, disabling 4addr while bridged failed as expected.
After detaching the port, disabling WDS restored normal bridge rejection.
Three gateway pings failed initially after module reload. Once connected,
five cycles passed with 11/11 replies. These are control tests only.

| AP | Pobieranie / Download (Mb/s) | Wysyłanie / Upload (Mb/s) |
| --- | ---: | ---: |
| 5 GHz WPA3 VHT80 | 203.60 | 383.35 |
| 5 GHz WPA2 HE80 | 192.42 | 369.22 |
| 2.4 GHz WPA3 HT20 | 58.05 | 51.33 |
| 2.4 GHz WPA2 HT20 | 65.91 | 48.82 |

S25 ↔ LAN, 32 MiB per direction / w każdym kierunku. HT20 on channel 6,
VHT80 and HE80 on channel 36. MFP confirmed on both WPA3 tests.

## 2026-12-13 · Linux 6.18.67 · OpenWrt 8bd1cdd7

PL — Pełny lokalny obraz RAM. Przy aktywnej opcji sta_4addr=1 wykonano
pięć cykli przełączania na odłączonym wlan0. Brama odpowiedziała 11/11
przez wlan1. Na obu testach WPA3 potwierdzono MFP. Początkowa próba
wyjścia przez USB dała 1/3 odpowiedzi. Po zatrzymaniu radia Huawei
przejął ruch (6/6 i DNS). Wi-Fi odzyskało domyślną trasę po około
22 sekundach. Oba łącza odpowiedziały 3/3 w powtórce.

EN — Full local RAM image. With sta_4addr=1, five control cycles on
disconnected wlan0 passed while wlan1 received 11/11 gateway replies.
Both WPA3 tests showed MFP. The first direct USB probe received 1/3.
Huawei took over on radio shutdown (6/6 and DNS). Wi-Fi regained the
default route after about 22 seconds. Each link returned 3/3 on repeat.
The modem did not confirm the radio technology.

| AP | Pobieranie / Download (Mb/s) | Wysyłanie / Upload (Mb/s) |
| --- | ---: | ---: |
| 5 GHz WPA3 VHT80 | 217.98 | 333.95 |
| 5 GHz WPA2 HE80 | 228.65 | 339.39 |
| 2.4 GHz WPA3 HT20 | 55.67 | 66.78 |
| 2.4 GHz WPA2 HT20 | 64.24 | 53.96 |

S25 ↔ LAN, 32 MiB per direction / w każdym kierunku. HT20 on channel 6,
VHT80 and HE80 on channel 36.

### SHA-256 · initramfs

| Linux | Lokalny test RAM / Local RAM boot | GitHub Actions |
| --- | --- | --- |
| 6.18.67 | `ccb99d7039f868157f3a795504ca7f9c251ce0e201430d3336bab4ea00065caa` | [8bd1cdd7](https://github.com/nexelia/NexeliaWRT/actions/runs/49076774021) · `c2d04b7ead2a27e9ada8bc05009fd0bdca19669682a02cd1293f894b7724a931` |
| 7.3.7 | `6d6583e4093b11e180ef715d45737b67bcf4522787116bb7ffa02ec9682e8769` | [c4671843](https://github.com/nexelia/NexeliaWRT/actions/runs/49076769593) · `36c8ee519bc6ed7d0dbeca17a1d9c2a1b95ac1615680a452fcf28e4a469f7aa6` |

PL — Obie kompilacje GitHub Actions przeszły kontrole. W najnowszej
parze dla każdego jądra różni się 12 plików w initramfs, w tym libcrypto,
iperf3 i metadane. Moduły oraz common.uc są identyczne. Wyniki sprzętowe
dla 8bd1cdd7 i c4671843 dotyczą obrazów lokalnych. Bez testu zapisu NAND.

EN — Both GitHub Actions runs passed. Each latest CI image differs from
its local counterpart in 12 initramfs files, including libcrypto, iperf3
and metadata. Modules and common.uc match. Hardware results for 8bd1cdd7
and c4671843 apply to the local images. NAND installation was not tested.

## 2026-12-13 · Archer AX50 v1 EU · 4461674e / cce30e93

PL — Testy lokalnych obrazów w RAM po zmianach obsługi resetu, GPIO i ASC1.
Na obu jądrach działał klient 5 GHz WPA3 SAE z PMF przy HE80, LAN 1 Gb/s,
cztery procesory logiczne i watchdog. Galaxy S25 przesyłał po 32 MiB w każdą
stronę przez HTTP do laptopa w LAN. Kierunki podano z perspektywy telefonu.
Część skanów nie wykryła AP 2,4 GHz. Połączenie po nazwie sieci zadziałało.
Wyniki są pojedynczymi próbami i nie określają maksymalnej przepustowości.

EN — Local RAM boots after reset, GPIO and ASC1 changes. Both kernels ran a
5 GHz WPA3 SAE client with PMF at HE80, gigabit LAN, four logical CPUs and a
watchdog. A Galaxy S25 exchanged 32 MiB each way over HTTP with a wired laptop.
Directions refer to the phone. Some scans missed the 2.4 GHz AP. Joining by
SSID worked. These individual measurements do not establish peak throughput.

| AP | 6.18.67 ↓ / ↑ (Mb/s) | 7.3.7 ↓ / ↑ (Mb/s) |
| --- | ---: | ---: |
| 2.4 GHz WPA2 HT20 | 30.66 / 12.63 | 34.02 / 14.53 |
| 2.4 GHz WPA3 HT20 | 15.03 / 23.39 | 28.97 / 14.56 |
| 5 GHz WPA2 HE80 | 157.93 / 312.78 | 205.42 / 354.22 |
| 5 GHz WPA3 VHT80 | 66.64 / 74.32 | 223.26 / 371.22 |
| 5 GHz WPA3 VHT80 · powtórka / repeat | 218.62 / 298.74 | — |

PL — Na 6.18.67 po zatrzymaniu radia ruch przejął Huawei USB (6/6 odpowiedzi
i DNS). Po ponownym włączeniu radia klient uzyskał dzierżawę 22 s od rozłączenia.
Pięć cykli 4addr na odłączonym wlan0 przeszło przy 11/11 odpowiedziach bramy
przez wlan1. Pełny most WDS pozostaje niesprawdzony. Na 7.3.7 Huawei miał
0/3 odpowiedzi z Internetu w RAM, po instalacji w A uzyskał 3/3. Nie ustalono
technologii komórkowej. Sprawdzono sumy danych A i niezmieniony fabryczny B.
Po próbie 6.18.67 router wrócił do 7.3.7 i sam połączył się z Wi-Fi.
**AP 5 GHz WPA3 pozostaje przy VHT80. HE z PMF może zawiesić radio.**

EN — On 6.18.67 Huawei USB took over on radio shutdown (6/6 replies and DNS).
After re-enabling the radio, DHCP returned 22 s after disconnection. Five
4addr control cycles on disconnected wlan0 passed with 11/11 gateway replies
on wlan1. End-to-end WDS remains unverified. On 7.3.7 Huawei Internet probes
returned 0/3 in RAM and 3/3 after installation in A. Cellular technology
remains unconfirmed. Readback verified A and unchanged factory B. After the
6.18.67 trial the router returned to 7.3.7 and reconnected automatically.
**Use VHT80 for 5 GHz WPA3 AP. HE with PMF may hang the radio.**

### SHA-256 · initramfs

| Linux | RAM · lokalny / local | GitHub Actions |
| --- | --- | --- |
| 6.18.67 | `b7ca761e35aa591064b20338c8eee9fdc04cd0e7df1614ba17a036c8e70952fb` | [4461674e](https://github.com/nexelia/NexeliaWRT/actions/runs/49083678778) · `6cf08d7ba9f8dbbc077403def17afc530eb540d3b554af0936b7e600bb785859` |
| 7.3.7 | `d80855f950bee6aa98e522b741ec5fc4b7d009fcf1c8f4787b184cec77cb0cfa` | [cce30e93](https://github.com/nexelia/NexeliaWRT/actions/runs/49083673541) · `daa86a2e551b0683d4347e025271bfdc81f3e349514279b918c1cec386015dcf` |

PL — Sprawdzono sumy i format plików z CI. Każda para initramfs różni się
w 12 plikach, m.in. libcrypto, iperf3 i metadanych. Moduły są identyczne.
EN — CI checksums and image formats passed. Each initramfs pair differs in
12 files including libcrypto, iperf3 and metadata. All kernel modules match.

## 2026-12-13 · Wave600 DirectConnect recovery

PL — Po resecie radia sterownik odtwarza współdzielony kanał DMA i ponownie
wiąże oba interfejsy z DirectConnect. Klient dostaje lokalne powiadomienie
o utracie połączenia. W próbie kontrolnej bez poprawki po resecie AP VHT80
i przełączeniu na klienta nie było adresu DHCP przez 96 s mimo ukończenia SAE.

EN — Radio recovery now recreates the shared DMA channel and binds both
interfaces to DirectConnect again. The station receives a local notification
of link loss. In a control run without the fix, switching from a recovered
VHT80 AP to station mode left DHCP without a lease for 96 s despite SAE.

| Test | 6.18.67 | 7.3.7 |
| --- | --- | --- |
| System / base | 4461674e RAM | cce30e93 NAND |
| Reset STA WPA3 HE80 | 3/3 | 3/3 |
| Reset AP WPA3 VHT80 → STA HE80 | 1/1 | 1/1 |

PL — Testowano tymczasowe moduły z RAM. Przy aktywnym kliencie na 6.18.67
dzierżawa wracała 12 s po lokalnym rozłączeniu w każdej próbie. W trzeciej
próbie brama odpowiadała 5/5, Internet kolejno 0/3, 2/3 i 3/3. Na 7.3.7
test potwierdził trasę po około 21, 29 i 29 s od wywołania resetu, w dwóch
próbach odnotowano ponowienie uwierzytelnienia (kod 15). Sprawdzono SAE, PMF,
szerokość 80 MHz, bramę i Internet. To test kontrolowanego resetu sterownika.
Problem 3050 w trybie AP WPA3 HE80 pozostaje otwarty.

EN — Temporary modules loaded from RAM. With an active station on 6.18.67
DHCP returned 12 s after local disconnect in all trials. In the third
trial the gateway responded 5/5 while Internet replies progressed from
0/3 to 2/3 and 3/3. On 7.3.7 the test detected the route about 21, 29 and
29 s from the reset request. Two trials required an authentication retry
(reason 15). Checks covered SAE, PMF, 80 MHz width, gateway and Internet.
This exercised the driver’s controlled reset. The WPA3 HE80 AP fault
3050 remains open.

## 2026-12-13 · S25 / Wave600 AP

PL — System 7.3.7 cce30e93 z modułem Wave600 z obrazu 1d15416f
załadowanym z RAM. Przesłano lokalnie 32 MiB w każdą stronę między
S25 i laptopem na LAN1. Wyniki w Mb/s z perspektywy telefonu.

EN — 7.3.7 cce30e93 with the Wave600 module from 1d15416f loaded from RAM.
Local 32 MiB HTTP transfers in each direction between an S25 and a laptop
on LAN1. Rates in Mbit/s from the phone's perspective.

| AP | Download ↓ | Upload ↑ |
| --- | ---: | ---: |
| 2.4 GHz HT20 WPA2 | 40.76 | 42.21 |
| 2.4 GHz HT20 WPA3 PMF | 39.25 | 22.96 |
| 5 GHz HE80 WPA2 | 228.16 | 240.72 |
| 5 GHz VHT80 WPA3 PMF | 219.24 | 369.82 |

PL — Pierwsza próba WPA2 na 2,4 GHz zakończyła się po 40 s i 16,25 MiB.
Tabela zawiera powtórkę. Każdy pomiar to jeden ukończony transfer w danym
kierunku. Tryb AP WPA3 HE80 pozostaje niesprawny. Po testach przywrócono
poprzedni moduł i sprawdzono sumy konfiguracji. W czasie wysyłania z S25
licznik odbioru stacji AP utknął na 248 bajtach. Zmiana DirectConnect
wymaga testu na sprzęcie z nową parą modułów Ethernet i Wi-Fi.

EN — The first WPA2 download on 2.4 GHz timed out after 40 s and 16.25 MiB.
The table reports the retry. Each value represents one completed transfer.
WPA3 HE80 AP remains unresolved. The original module was restored and
configuration checksums verified. During upload the AP peer RX counter
stayed at 248 bytes. The subsequent DirectConnect change still needs
hardware validation with matching Ethernet and Wi-Fi modules.

Run `python3 scripts/ax50-peer-rx-test.py` on a build host with GCC and
UBSan. This tests the lookup and accounting functions with simulated
devices. It does not exercise NAPI scheduling, radio firmware or concurrency.

## 2026-12-13 · AX50 v1 EU · 75fc284c / 5da063cf

PL — Oba lokalne obrazy uruchomiono w RAM na fizycznym AX50 v1 EU.
Przy każdym starcie działały cztery procesory logiczne, watchdog, LAN1
1 Gb/s i klient WPA3 z PMF na 5 GHz HE80. Galaxy S25 przesłał po 32 MiB
w każdym kierunku między AP a laptopem w LAN1. W każdej próbie oba liczniki
bajtów stacji wzrosły o więcej niż rozmiar danych HTTP. Pierwszą próbę
5 GHz WPA2 na 7.3.7 przerwał skrypt wybierający dwa interfejsy naraz.
Poniżej wyniki po wskazaniu aktywnego radia. Pojedyncze pomiary z perspektywy
telefonu, bez gwarancji stałej przepustowości.

EN — Both local images booted from RAM on an AX50 v1 EU. Each reported
four logical CPUs, a running watchdog, gigabit LAN1 and a WPA3 PMF client
on 5 GHz HE80. A Galaxy S25 transferred 32 MiB each way to a laptop on LAN1.
Each AP peer byte counter increased by more than the HTTP payload. The
first 7.3.7 5 GHz WPA2 test stopped because the harness selected two
interfaces. Results below use the active radio. Single measurements from
the phone's perspective, not sustained rates.

| AP | 6.18.67 ↓ / ↑ (Mb/s) | 7.3.7 ↓ / ↑ (Mb/s) |
| --- | ---: | ---: |
| 2.4 GHz HT20 WPA2 | 40.83 / 16.43 | 35.01 / 7.21 |
| 2.4 GHz HT20 WPA3 PMF | 47.80 / 14.42 | 28.14 / 9.37 |
| 5 GHz HE80 WPA2 | 212.79 / 346.00 | 208.76 / 270.82 |
| 5 GHz VHT80 WPA3 PMF | 202.20 / 290.79 | 189.69 / 237.34 |

PL — Na obu wersjach klient odzyskał łączność po 3/3 kontrolowanych resetach
radia oraz po resecie AP VHT80 i przejściu na klienta. Po tymczasowej
konfiguracji DHCP dla Huawei USB bezpośrednio odpowiedział 1/3 pakietów
z Internetu na każdym obrazie. Po wyłączeniu radia działał DNS oraz
6/6 odpowiedzi przez Huawei na 6.18 i 5/6 na 7.3. Technologia LTE pozostaje
niepotwierdzona. Na 6.18 sprawdzono 5 cykli 4addr bez połączenia z drugim AP,
przy 11/11 odpowiedziach bramy na drugim radiu. Pełny WDS, stabilność
długoterminowa i AP WPA3 HE80 pozostają otwarte. Oba testy zakończono
powrotem do cce30e93 w banku A. Sumy banku B zgodne z kopią.

EN — Both builds recovered from 3/3 controlled STA resets and from a
VHT80 AP reset followed by a switch to STA. With temporary USB DHCP
configuration, direct Internet probes through Huawei received 1/3 replies
on both. Upon radio shutdown, DNS worked and Huawei returned 6/6 on 6.18
and 5/6 on 7.3. LTE radio technology was not confirmed. On 6.18 five
unassociated 4addr cycles passed with 11/11 gateway replies on the other
radio. Full WDS, long-term stability and WPA3 HE80 AP remain open. Both
tests returned to cce30e93 on bank A. Bank B hashes matched the backup.

### SHA-256 · local initramfs

- 6.18.67 · 75fc284c · 20264c389d46c4e0441a1aaeb4c0d685235f450f1dfa121dcd8c04e40307aca3
- 7.3.7 · 5da063cf · 3794e3f09bc3c6d7593bacd5bd8c065a00fb28b1755a4f8183469cdb47d48b76

**PL — Instalacja:** initramfs służy wyłącznie do RAM. Oba lokalne
sysupgrade przeszły tylko weryfikację `sysupgrade -T` na cce30e93.
Nie podawaj żadnego z tych plików w panelu TP-Linka. Obrazu factory brak.

**EN — Installation:** initramfs is RAM only. Both local sysupgrade
archives passed `sysupgrade -T` on cce30e93 without flashing. Neither
format is for the TP-Link web UI. No factory image is provided.

## 2026-12-13 · Drugi rozruch w RAM / Second RAM boot

PL — Ten sam AX50 v1 EU i te same obrazy lokalne. Czasy w tabeli
oznaczają pierwsze wykrycie trasy po powrocie polecenia włączającego
radio. To pojedyncze pomiary. W każdym z ośmiu testów klienta uzyskano
5/5 odpowiedzi bramy oraz 3/3 z Internetu. SAE działało z PMF.

EN — Same physical AX50 v1 EU and local images. Each time is a single
observation from the return of the radio start command until the route
was first detected. Each of the eight STA cases received 5/5 gateway
and 3/3 Internet replies. SAE negotiated PMF.

| STA | MHz | 6.18.67 | 7.3.7 |
| --- | --- | ---: | ---: |
| WPA3 SAE HT20 | 2437 | 18.8 s | 6.4 s |
| WPA2 PSK HT20 | 2437 | 12.6 s | 25.0 s |
| WPA2 PSK HE80 | 5620 | 6.4 s | 6.4 s |
| WPA3 SAE HE80 | 5620 | 9.5 s | 9.5 s |

PL — W tej próbie potwierdzono LTE na obu jądrach. Huawei E3372
HiLink (12d1:14dc, cdc_ether) zgłaszał połączenie i typ sieci LTE
(901, 19/101). Po tymczasowej konfiguracji DHCP przez eth1 wróciło
po 5/5 odpowiedzi z 1.1.1.1. Na 7.3.7 powtórzono 5/5 cykli 4addr bez
skojarzenia, przy 11/11 odpowiedziach bramy przez drugie radio.
Przekazywanie ruchu przez pełny most WDS nadal wymaga testu z drugim AP.

EN — LTE confirmed on both kernels in this run. The Huawei E3372
HiLink (12d1:14dc, cdc_ether) reported connected LTE (901, 19/101).
With temporary DHCP on eth1, probes bound to eth1 received 5/5 replies
from 1.1.1.1 per build. On 7.3.7 all five unassociated 4addr cycles
passed with 11/11 gateway replies on the other radio. End-to-end WDS
forwarding still needs a compatible peer.

PL — Na 7.3.7 przez 10 minut na 2,4 GHz WPA2 brama odpowiedziała
600/600 razy (średnio 5,867 ms), Internet 567/600. Bez utraty nośnej
i bez błędów RX/TX LAN. Nie ustalono miejsca strat pakietów.
Po przełączeniu na 5 GHz WPA3 ponowienia z kodem 15 wydłużyły powrót
do około minuty. Potem uzyskano 5/5 odpowiedzi bramy.

EN — On 7.3.7 a ten-minute 2.4 GHz WPA2 sample yielded 600/600 gateway
replies (mean 5.867 ms) and 567/600 Internet replies. No carrier drops
or LAN RX/TX errors. The location of packet loss remains unknown.
Switching back to 5 GHz WPA3 took about a minute with reason 15 retries,
then the gateway answered 5/5 probes.

### CI · SHA-256

- [6.18.67 · 75fc284c](https://github.com/nexelia/NexeliaWRT/actions/runs/49101395482) · `f7ca7f505c7ebccce4f811564785cafe752b6c910422fb4e6a91b66407ce20e9`
- [7.3.7 · 5da063cf](https://github.com/nexelia/NexeliaWRT/actions/runs/49101388582) · `da251af7ab25dc6a84f860c44953bb71604aee2fdfb61f7e990033ebbd90ebe2`

PL — Obie kompilacje CI przeszły kontrole. Obrazy CI różnią się od
lokalnych. Powyższe wyniki sprzętowe dotyczą lokalnych plików.

EN — Both CI runs passed. CI images differ from the locally built files.
The hardware results above apply to the local images only.

### Powrót do NAND / Return to NAND

PL — Po drugiej sesji 7.3.7 w RAM nie udało się od razu potwierdzić
powrotu systemu z NAND. Mimo linku 1 Gb/s brakowało odpowiedzi DHCP.
Po odłączeniu i przywróceniu zasilania odczytano początek logu ROM.
Nie ustalono przyczyny. Podczas testów nie wgrywano obrazu do NAND.

EN — After the second 7.3.7 RAM session we could not immediately verify
the return to NAND. Ethernet negotiated 1 Gbps but DHCP did not respond.
After a power cycle the start of the ROM log was visible. Root cause
unknown. No firmware was flashed during these tests.
