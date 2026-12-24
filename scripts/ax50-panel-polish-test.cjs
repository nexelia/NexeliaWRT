const fs=require('fs'),assert=require('assert');
const base='package/nexelia/';
for(const name of ['network/ax50_client.js','network/ax50_ports.js','system/pwpolicy.js']) {
 const s=fs.readFileSync(base+'luci-app-ax50-panel/files/www/luci-static/resources/view/'+name,'utf8');
 new Function(s);
 const dict=JSON.parse(s.match(/var nxTranslations = (.*);/)[1]);
 for(const m of s.matchAll(/nxTranslate\('([^']+)'/g)) assert(dict[m[1]],name+': '+m[1]);
}
const src=fs.readFileSync(base+'luci-theme-nexelia/files/www/luci-static/resources/view/status/nexelia_devices.js','utf8');
const identify=new Function('rpc',src.slice(0,src.indexOf('return view.extend'))+'return identity;')({declare:()=>()=>{}});
const mac='00:11:22:33:44:55',host={ipaddrs:['192.168.1.2']},vendors={'001122':'Vendor'};
assert.equal(identify(mac,host,{}, {},vendors).name,'Vendor');
assert.equal(identify(mac,host,{}, {'192.168.1.2':'dns-host'},vendors).name,'dns-host');
assert.equal(identify(mac,{...host,name:'dhcp-host'},{},{},vendors).name,'dhcp-host');
assert.equal(identify(mac,{...host,name:'dhcp-host'},{[mac]:'Printer'},{},vendors).name,'Printer');
assert.equal(identify('02:11:22:33:44:55',host,{},{},{'021122':'Wrong vendor'}).vendor,'');
assert(!src.includes('innerHTML'));
console.log('PASS Polish labels, JS syntax, DHCP/DNS/vendor identification, aliases and private MAC handling');
