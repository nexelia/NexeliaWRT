// SPDX-License-Identifier: Apache-2.0
'use strict';
'require view';
'require rpc';
var hints=rpc.declare({object:'luci-rpc',method:'getHostHints',expect:{'':{}}});
return view.extend({
 load:function(){return hints();},
 render:function(data){
  var list=E('div'),query=E('input',{type:'search',placeholder:'Szukaj nazwy, adresu IP lub MAC','aria-label':'Szukaj urządzenia'}),status=E('p',{'role':'status','class':'nx-muted'});
  function array(v){return Array.isArray(v)?v:v?[v]:[];}
  function draw(){
   var filter=query.value?query.value.toLocaleLowerCase():'';
   var rows=Object.keys(data).sort().filter(function(mac){return (mac+' '+JSON.stringify(data[mac])).toLocaleLowerCase().includes(filter);}).map(function(mac){var d=data[mac];return E('div',{'class':'tr'},[E('div',{'class':'td'},d.name||'Bez nazwy'),E('div',{'class':'td'},mac),E('div',{'class':'td'},array(d.ipaddrs||d.ipv4).join(', ')||'—'),E('div',{'class':'td'},array(d.ip6addrs||d.ipv6).join(', ')||'—')]);});
   var head=E('div',{'class':'tr table-titles'},['Urządzenie','Adres MAC','IPv4','IPv6'].map(function(t){return E('div',{'class':'th'},t);}));
   list.replaceChildren(E('div',{'class':'table'},[head,...rows]));status.textContent=rows.length+' widocznych wpisów';
  }
  query.addEventListener('input',draw);draw();
  var button=E('button',{'class':'btn cbi-button-action important',type:'button',click:function(){button.disabled=true;return hints().then(function(d){data=d;draw();}).catch(function(){status.textContent='Nie udało się odświeżyć danych.';}).finally(function(){button.disabled=false;});}},'Odśwież');
  return E('div',{},[E('h2',{},'Urządzenia w sieci'),E('p',{'class':'cbi-map-descr'},'Urządzenia znane routerowi z DHCP, tablic sąsiadów i Wi-Fi. Obecność na liście nie potwierdza bieżącego połączenia; w trybie relayd część urządzeń może nie być widoczna.'),E('section',{'class':'nx-card'},[E('div',{'style':'display:flex;gap:14px;flex-wrap:wrap;justify-content:space-between'},[query,button]),status,list]),E('p',{},E('a',{href:L.url('admin','network','dhcp')},'Ustawienia DHCP i rezerwacje adresów'))]);
 },handleSaveApply:null,handleSave:null,handleReset:null
});
