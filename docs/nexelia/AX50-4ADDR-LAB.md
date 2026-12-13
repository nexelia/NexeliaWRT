# AX50 experimental four-address station

This is a downstream lab option. The module parameter `sta_4addr` defaults to 0.
A test module loaded with `sta_4addr=1` advertises the station capability.
The normal station mode stays unchanged unless nl80211 explicitly requests
four-address operation before association. Changes on an active link are
rejected because the firmware consumes the peer type at station creation.

The peer type is FOUR_ADDRESSES_STATION (1), as defined in the iwlwav
UmiWDS_AES_e enumeration. Association and EAPOL use three addresses.
No four-address AP support is advertised.

## AX50 v1 EU hardware checks on Linux 7.3.7

On 2026-12-12, a temporary module loaded in RAM ran an isolated control test
with wlan0 down and the regular 5 GHz station connected on wlan1.
A new bridge without other ports or IP configuration rejected wlan0 in
normal managed mode. After enabling 4addr, iw reported the option as on
and the bridge accepted wlan0. After removal and disabling 4addr the
bridge rejected wlan0 again. The test removed the bridge and restored the
original interface type. The upstream gateway answered three of three
requests on wlan1. The first Linux 6.18.67 check only compiled the driver objects.
On 2026-12-13 both kernels passed five hardware control cycles. See
[the RAM test report](AX50-BETA-TESTS.md) for the exact builds.

## Remaining verification

Use a compatible four-address AP and an isolated client behind the AX50.
Check association, peer creation, DHCP from the upstream router, bidirectional
unicast, multicast, multiple downstream MAC addresses, reconnect and
preservation of the original source MAC addresses. A successful bridge join
alone does not demonstrate any of these. Do not select this mode for a
production uplink until those checks pass. IPv4 relayd remains separate.

## Zmiana trybu klienta / Station mode changes

PL — Przy przejściu z WDS na zwykłego klienta na tym samym interfejsie
Wave600 wysyłamy jawne wyłączenie 4addr, gdy eksperymentalny parametr
sterownika jest aktywny. Jeśli poprzedni most nadal używa interfejsu,
jądro może odrzucić zmianę. Test ucode sprawdza treść żądania i obsługę
odmowy. Nie potwierdza przesyłania ramek WDS.

EN — When reusing a Wave600 station with the experimental module option
enabled, an explicit disabled WDS setting now clears 4addr. Omitting the
attribute can retain the previous state. A bridge still holding the port
can prevent the change. The ucode regression test checks the request and
error propagation using mocks. It does not test WDS data transfer.

Run `sh scripts/ax50-4addr-test.sh` after building host ucode.
