#!/usr/bin/env python3
"""Check LuCI's actual YAML generator, with and without station data."""
import json
from pathlib import Path
import subprocess
import sys
import jinja2
import yaml

root = Path(sys.argv[1])
view = root/'www/luci-static/resources/view/system/ax50_home.js'
for folder in ['luci/menu.d', 'rpcd/acl.d']:
    json.loads((root/'usr/share'/folder/'luci-app-ax50-home.json').read_text())
js = """
const src = require('fs').readFileSync(process.argv[1], 'utf8');
const lib = new Function('rpc', 'document', src.replace('return view.extend({',
  'return {yaml, privateIPv4}; return view.extend({'))({declare:()=>null}, {documentElement:{lang:'pl'}});
for(const ip of ['10.0.0.300','10.00.1.1','172.32.0.1','127.0.0.1','10.0.0.1/8',''])
  if(lib.privateIPv4(ip)) throw Error(ip);
console.log(JSON.stringify([false,true].map(c=>lib.yaml('10.23.45.1',c))));
"""
env = jinja2.Environment(undefined=jinja2.StrictUndefined)
for share, raw in enumerate(json.loads(subprocess.check_output(['node','-e',js,view]))):
    cfg = yaml.safe_load(raw)
    assert cfg['resource'] == 'http://10.23.45.1/cgi-bin/nexelia-ax50'
    sensors = cfg['sensor']
    assert len(sensors) == len({s['unique_id'] for s in sensors}) == 16
    for s in sensors:
        key = s['unique_id'].removeprefix('nexelia_ax50_')
        assert s.get('json_attributes', []) == (['stations'] if share and key=='clients' else [])
        valid = env.from_string(s['availability'])
        value = env.from_string(s['value_template'])
        for ctx in [{}, {'value_json':{}}, {'value_json':{key:False}}, {'value_json':None}]:
            assert valid.render(ctx) == 'False' and value.render(ctx) == 'None'
        assert valid.render(value_json={key:0}) == 'True'
        assert value.render(value_json={key:0}) == '0'
    if len(sys.argv)>2:
        old = yaml.safe_load(Path(sys.argv[2]).read_text().replace('@AX50_IPV4@','10.23.45.1'))
        def units(rows):
            return {s['unique_id']:s.get('unit_of_measurement') for s in rows}
        assert units(old[0]['sensor']) == units(sensors)
print('OK: LuCI JSON, address checks, both YAML exports and sensor templates')
