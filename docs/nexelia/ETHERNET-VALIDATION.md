# Archer AX50 v1 EU: physical LAN checks, 4 December 2026

## English

The owner moved the same laptop cable through physical LAN1, LAN2, LAN3 and
LAN4. Linux carrier reporting matched each physical port; all negotiated
1000 Mb/s. On LAN2–4 the laptop renewed DHCP, retained 192.168.1.173 with
gateway 192.168.1.1, and completed Ethernet-bound HTTPS through the router's
5 GHz Wi-Fi client. Host-verified root SSH remained available. RX/TX error
counters on each tested LAN2–4 port were zero at the check. LAN1 had already
passed the same basic management/forwarding checks earlier in the session.

These are basic link, DHCP and forwarding checks. They do not measure
port-to-port switch throughput, certify VLAN/PVID isolation or test the
physical WAN port. WAN was unplugged throughout. Bank A was running the HE
image based on `ee6d59f`, Linux 6.12.112; this is not a factory-install test.

The attached Huawei E3372 also passed another real cellular transfer while
the laptop was on LAN4: HTTPS 8 MiB download / 4 MiB upload, 12.55/25.97 Mb/s.
The temporary test route selected eth1; USB byte counters and the modem NAT
reply tuple confirmed the cellular path. The modem reported network Orange
(PLMN 26003), which identifies its serving network, not necessarily the SIM
reseller. Existing APN settings were sufficient; no APN/PIN changes were made.
Temporary routes were removed and the normal default via wlan1 restored.

## Polski

Sprawdzono fizyczne porty LAN1–4: każdy zestawia 1 Gb/s i przekazuje Internet
z klienta Wi-Fi do laptopa. Na LAN2–4 osobno odnowiono DHCP i sprawdzono SSH
oraz HTTPS wymuszone przez Ethernet. Liczniki błędów RX/TX wynosiły zero.
Pozostają WAN, transfer port–port oraz izolacja VLAN/PVID.

Huawei E3372 z SIM działa w sieci Orange. Test przez USB: 8 MiB pobierania
i 4 MiB wysyłania, 12,55/25,97 Mb/s. Trasę potwierdzają liczniki i NAT.
Nie zmieniano APN ani PIN; po teście przywrócono zwykłą trasę przez Wi-Fi.
