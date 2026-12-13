from pathlib import Path
from types import SimpleNamespace
import yaml,jinja2
from apc_profile import generate
config,rules=generate('051d:abcd','192.168.10.2','192.168.10.3')
assert 'abcd' in config and "config user" not in config and '0.0.0.0' not in config
assert 'ip saddr 192.168.10.3' in rules and 'tcp dport 3493 drop' in rules
for usb in ['12d1:14dc','051d:','051d:12345','051d:.*']:
    try:generate(usb,'192.168.10.2','192.168.10.3')
    except ValueError:continue
    raise AssertionError(usb)
yaml.SafeLoader.add_constructor('!input',lambda loader,node:node.value)
a=yaml.safe_load(Path(__file__).with_name('apc.yaml').read_text())['actions']
template=jinja2.Template(a[0]['variables']['event'])
msg=jinja2.Template(a[2]['data']['message'])
for old,new,want in [('OL','OB DISCHRG','battery'),('OB','OB LB','low'),('OB LB','OL CHRG','mains'),
 ('OL','unavailable','lost'),('unavailable','OL','connected'),('OL','OL CHRG','skip'),
 ('OB','OB DISCHRG','skip'),('OL','OB LB','low'),('unknown','OB','battery')]:
    got=template.render(trigger=SimpleNamespace(from_state=SimpleNamespace(state=old),to_state=SimpleNamespace(state=new)))
    assert got==want,(got,want)
    if got!='skip':assert msg.render(event=got)
print('PASS: offline profile, USB filter and 9 NUT status transitions')
