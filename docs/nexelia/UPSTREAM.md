# Port źródłowy i współpraca

NexeliaWRT korzysta z portu [mordesku/openwrt-tp-link-ax50](https://github.com/mordesku/openwrt-tp-link-ax50),
rozwijanego przez Mateusza Przybylskiego, oraz z ekosystemu OpenWrt.
Zmiana nazwy naszego forka nie zmienia autorstwa bazowego portu ani sterowników.

Poprawki przekazane do przeglądu:

| PR | Zakres |
| --- | --- |
| [#2](https://github.com/mordesku/openwrt-tp-link-ax50/pull/2) | Klient WPA2/WPA3, MAC Wi-Fi, PMF i odzyskiwanie bramy |
| [#3](https://github.com/mordesku/openwrt-tp-link-ax50/pull/3) | Temperatury SoC/radia i obsługa w LuCI |
| [#4](https://github.com/mordesku/openwrt-tp-link-ax50/pull/4) | USB host i Huawei HiLink |
| [#5](https://github.com/mordesku/openwrt-tp-link-ax50/pull/5) | Diody Wi-Fi i śledzenie uplinku WAN |
| [#6](https://github.com/mordesku/openwrt-tp-link-ax50/pull/6) | Wyłączenie MIPS16 na xrx500 |
| [#7](https://github.com/mordesku/openwrt-tp-link-ax50/pull/7) | Propozycja aktualizatora banku A — draft |
| [#8](https://github.com/mordesku/openwrt-tp-link-ax50/pull/8) | Fabryczne MAC Ethernetu z vendor data |
| [#10](https://github.com/mordesku/openwrt-tp-link-ax50/pull/10) | Wybór WAN jako piątego LAN |
| [#11](https://github.com/mordesku/openwrt-tp-link-ax50/pull/11) | Odrzucanie ramek z własnym źródłowym MAC w relayd |
| [#12](https://github.com/mordesku/openwrt-tp-link-ax50/pull/12) | Klient relayd IPv4 bez NAT, przywracanie i panel |

Otwarcie PR oznacza przekazanie propozycji, nie jej przyjęcie. Bieżący stan
przeglądu i decyzje autora są widoczne na GitHubie. Wspólna gałąź Nexelia
pozwala testować połączony obraz, a tematyczne gałęzie zachowują czytelny
podział do dalszej współpracy.

Dalszy cel to przyjęcie obsługi urządzenia w głównym projekcie OpenWrt.
[Audyt i plan upstreamowania](OFFICIAL-SUPPORT.md) rozdziela naprawy portu,
testy sprzętowe, przygotowanie platformy i zewnętrzną decyzję maintainerów.
