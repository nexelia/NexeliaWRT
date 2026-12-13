# APC USB and Home Assistant – optional, deferred until stable

No beta activation. The adjacent ax50-ups.config is an optional build fragment.
It produces separate NUT packages. Never copy a test profile into a beta image.
Keep the Huawei modem online. Confirm the real UPS supports usbhid-ups and
record its USB ID before generating a profile. No remote UPS commands are enabled.

Run python3 test.py with PyYAML and Jinja2 for offline checks.
After stable validation, use python3 apc_profile.py --usb VID:PID --host ROUTER_IP
--ha HA_IP --out new-directory. Use fixed IPv4 leases. Review both examples.
The firewall example belongs inside inet fw4. Check it before starting upsd.
It expects HA on br-lan, allows loopback and drops other TCP 3493 input.
This profile uses unencrypted status on a trusted LAN only. Test denied access
from another host and ensure the UPS reconnects after a USB replug and reboot.

In Home Assistant select Network UPS Tools, the router IP, TCP 3493, no credentials.
Use apc.yaml as an automation blueprint and select the raw Status data entity.
It posts local HA notifications only. Verify real transitions and power backup
for the entire network before relying on alerts. No shutdown action is configured.
