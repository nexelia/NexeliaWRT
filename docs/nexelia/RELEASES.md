# NexeliaWRT — Alpha / Beta

TP-Link Archer AX50 v1 EU.

| Etap / Stage | Wydanie / Release | Rola / Purpose |
| --- | --- | --- |
| Alpha | [Pierwsze wydanie / First release](https://github.com/nexelia/NexeliaWRT/releases/tag/next-functions-20261203) | Pierwsza baza rozwoju / Initial development baseline |
| Alpha — archiwum / archive | [PAE, 03.12.2026](https://github.com/nexelia/NexeliaWRT/releases/tag/nexelia-ax50-20261203-pae) | Pośredni etap akceleracji / Intermediate offload build |
| Alpha — archiwum / archive | [HT20 + PAE, 04.12.2026](https://github.com/nexelia/NexeliaWRT/releases/tag/nexelia-ax50-20261204-ht20) | Pośredni etap klienta HT20 / Intermediate HT20 client build |
| **Beta 1** | [Aktualny obraz / Current image](https://github.com/nexelia/NexeliaWRT/releases/tag/nexelia-ax50-20261204-client-relay) | **Testy stabilności / Stability testing** |

## Polski

Beta 1 to obecny, wgrany i sprawdzony obraz z klientem HT40/VHT80/HE,
opcjonalnym relayd IPv4 bez NAT i możliwością użycia WAN jako piątego LAN.
Krótkie testy funkcjonalne i scenariusze restartu przeszły. Teraz zbieramy
wyniki stabilności podczas codziennego i dłuższego użytkowania.

Beta 1 pozostaje wydaniem testowym: długotrwała stabilność nie jest jeszcze
potwierdzona. AP 5 GHz nadal może zawiesić router po dołączeniu klienta,
a relayd jest pseudomostem IPv4. Pełny zakres i ograniczenia są w
[opisie trybów](CLIENT-MODES.md) i [liście pozostałych prac](TODO.md).

## English

Beta 1 is the currently installed and hardware-checked image with HT40/VHT80/HE
client support, optional no-NAT IPv4 relayd and WAN-as-fifth-LAN selection.
Short functional and reboot checks passed. It is now the target for everyday
use and longer stability testing.

It remains a prerelease; long-term stability is not established. AP5 still
has a known hang after client association, and relayd is an IPv4 pseudo-bridge.
See [client modes](CLIENT-MODES.md) and [current status](STATUS.en.md) for scope.

## Obraz Beta 1 / Beta 1 image

- Source: `70e23097b167236e1fbb7ce6c1d43a904a80447c`
- File: `NexeliaWRT-AX50v1-EU-client-relay-20261204-sysupgrade.bin`
- SHA256: `0a3218fb910c76fad64af288b6a892725613b5f5e4ae905912c865a7af0bae3f`
- Bank A, Linux 6.12.112; instrukcje PL/EN są w wydaniu / PL/EN instructions are included in the release.
