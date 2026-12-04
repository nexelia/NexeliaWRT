# AP 5 GHz diagnostic — 4 December 2026

## English

Combined source `ee6d59f` plus the RX reporting change `cc03098` was tested
in RAM on Archer AX50 v1 EU, Linux 6.12.112. The production ROM was unchanged.
The test reloaded the entire Wave600 module before starting AP5 + STA2,
so this result is not limited to a live STA-to-AP role transition.

- AP5 started on channel 36, 80 MHz; STA2 associated on channel 6, 20 MHz.
- Ethernet management and router-originated Internet ping worked before a
  client joined the AP. A startup-only trial restored the normal STA5 setup.
- In a separate data trial, Windows joined AP5 using WPA3 SAE/H2E and
  802.11ax, but failed to obtain DHCP (link-local 169.254 address).
- AX50 then stopped answering ARP/SSH over LAN1. No application HTTPS test
  could run through the AP. The independent 180-second software reset guard
  did not restore management within the observed interval.
- Laptop Wi-Fi returned to its upstream profile; Internet access survived.
  A physical power cycle was requested. No firmware/bank-B write occurred.

After the owner power-cycled AX50, LAN1/SSH returned. The test AP was
disabled and normal STA5 HE80 restored with the ROM module. A wired HTTPS
request passed and the default route used wlan1; hardware offload was
restored. No flash recovery or bank switch was needed.

AP5 data forwarding is **not working in this test**. Merely advertising an
AP and completing SAE does not establish a functional access point. The
failure's cause is not established; no post-failure kernel log was available.
Firmware, DirectConnect/DMA and the Ethernet bridge remain diagnostic areas,
not confirmed causes. Do not copy older experimental VAP cleanup changes
into this build without independent validation.

This verifies a failure with separate radios, not same-radio AP+STA or
multiple SSIDs. Those modes remain open. No factory-install, UART or long
stability test was attempted during this stage.

## Polski

Po pełnym przeładowaniu modułu AP 5 GHz wystartował na kanale 36/80 MHz,
równolegle z klientem 2,4 GHz. Sam start i ping do Internetu były poprawne.
Po dołączeniu laptopa przez WPA3/802.11ax nie zadziałał DHCP i zanikł dostęp
do AX50 także przez LAN1. Zabezpieczenie programowego restartu nie odzyskało
zarządzania w obserwowanym czasie; poproszono o restart zasilania.

Nie uznajemy AP 5 GHz za działający. Nie ustalono przyczyny zawieszenia.
Obraz w pamięci flash i fabryczny bank B nie zostały zmienione. Laptop wrócił
do nadrzędnego Wi-Fi. Test nie obejmował instalacji fabrycznej, UART ani
długiej stabilności.
