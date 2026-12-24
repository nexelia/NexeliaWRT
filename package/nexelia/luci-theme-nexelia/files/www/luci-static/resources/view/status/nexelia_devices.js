// SPDX-License-Identifier: Apache-2.0
'use strict';
'require view';
'require rpc';
'require request';
'require uci';
'require ui';
var hints = rpc.declare({object:'luci-rpc', method:'getHostHints', expect:{'':{}}});
var reverse = rpc.declare({object:'network.rrdns', method:'lookup', params:['addrs','timeout','limit'], expect:{'':{}}});
var saveName = rpc.declare({object:'nexelia.dashboard', method:'setname', params:['mac','name'], expect:{'':{}}, reject:true});
function addresses(v) { return Array.isArray(v) ? v : v ? [v] : []; }
function aliases() {
    var result = {};
    uci.sections('nexelia_devices','host').forEach(function(s) {
        if (/^(?:[0-9a-f]{2}:){5}[0-9a-f]{2}$/i.test(s.mac || '') && s.name)
            result[s.mac.toUpperCase()] = s.name;
    });
    return result;
}
function identity(mac, host, names, dns, vendors) {
    var privateMac = !!(parseInt(mac.slice(0,2),16) & 2);
    var vendor = privateMac ? '' : vendors[mac.replace(/:/g,'').slice(0,6).toUpperCase()] || '';
    var resolved = addresses(host.ipaddrs || host.ipv4).map(function(ip) { return dns[ip]; }).find(Boolean);
    return { name:names[mac.toUpperCase()] || host.name || resolved || vendor || 'Nierozpoznane urządzenie',
        source:names[mac.toUpperCase()] ? 'Twoja nazwa' : host.name ? 'Nazwa z DHCP / routera' : resolved ? 'Nazwa z DNS' : vendor ? 'Producent według adresu MAC' : privateMac ? 'Prywatny adres MAC — producent nieznany' : 'Brak nazwy w DHCP i DNS', vendor:vendor };
}
return view.extend({
    load:function() {
        return Promise.all([hints(), request.get(L.env.media+'/oui.json').then(function(r) { return r.json(); }).catch(function() { return {}; }), uci.load('nexelia_devices')]);
    },
    render:function(initial) {
        var data=initial[0], vendors=initial[1], dns={}, names=aliases();
        var list=E('div'), query=E('input',{type:'search',placeholder:'Szukaj nazwy, producenta, IP lub MAC','aria-label':'Szukaj urządzenia'});
        var status=E('p',{'role':'status','class':'nx-muted'});
        function nameDevice(mac, current) {
            var input=E('input',{type:'text',value:names[mac.toUpperCase()] || '',maxlength:64,placeholder:current.name,'aria-label':'Własna nazwa urządzenia'});
            var error=E('p',{'role':'alert'});
            var save=E('button',{'class':'btn primary',click:function() {
                var value=input.value.trim();
                if (!value || value.length>64 || /[\x00-\x1f\x7f]/.test(value)) { error.textContent='Wpisz nazwę od 1 do 64 znaków.'; return; }
                save.disabled=true;
                return saveName(mac,value).then(function(result) {
                    if (!result.saved) throw Error('save');
                    names[mac.toUpperCase()]=value;draw();ui.hideModal();
                }).catch(function(err) { error.textContent='Nie udało się zapisać nazwy: '+(err.message || 'brak potwierdzenia'); save.disabled=false; });
            }},'Zapisz nazwę');
            ui.showModal('Nazwa urządzenia',[E('p',{},mac),input,E('p',{},'Nazwa zostanie zapisana na AX50. Nie zmieni adresu IP ani ustawień DHCP.'),error,E('div',{'class':'cbi-page-actions'},[E('button',{'class':'btn',click:ui.hideModal},'Anuluj'),save])]);
        }
        function draw() {
            var filter=(query.value || '').toLocaleLowerCase();
            var rows=Object.keys(data).sort().filter(function(mac) {
                var item=identity(mac,data[mac],names,dns,vendors);
                return (mac+' '+item.name+' '+item.source+' '+JSON.stringify(data[mac])).toLocaleLowerCase().includes(filter);
            }).map(function(mac) {
                var host=data[mac], item=identity(mac,host,names,dns,vendors);
                return E('div',{'class':'tr'},[
                    E('div',{'class':'td'},[E('strong',{},item.name),E('div',{'class':'nx-muted'},item.source)]),
                    E('div',{'class':'td'},mac),
                    E('div',{'class':'td'},addresses(host.ipaddrs || host.ipv4).join(', ') || '—'),
                    E('div',{'class':'td'},addresses(host.ip6addrs || host.ipv6).join(', ') || '—'),
                    E('div',{'class':'td'},L.hasViewPermission() ? E('button',{'class':'btn',click:function(){nameDevice(mac,item);}},'Nazwij') : '')
                ]);
            });
            var head=E('div',{'class':'tr table-titles'},['Identyfikacja','Adres MAC','IPv4','IPv6',''].map(function(t){return E('div',{'class':'th'},t);}));
            list.replaceChildren(E('div',{'class':'table'},[head].concat(rows)));
            status.textContent=rows.length+' widocznych wpisów';
        }
        function resolveNames() {
            var ips=[];
            Object.keys(data).forEach(function(mac){addresses(data[mac].ipaddrs || data[mac].ipv4).forEach(function(ip){if (!data[mac].name && ips.indexOf(ip)<0) ips.push(ip);});});
            return (ips.length ? reverse(ips.slice(0,64),3000,10) : Promise.resolve({})).then(function(result){dns=result || {};draw();}).catch(function(){draw();});
        }
        query.addEventListener('input',draw);draw();resolveNames();
        var button=E('button',{'class':'btn primary',type:'button',click:function(){button.disabled=true;return hints().then(function(d){data=d;return resolveNames();}).catch(function(){status.textContent='Nie udało się odświeżyć danych.';}).finally(function(){button.disabled=false;});}},'Odśwież');
        return E('div',{},[E('h2',{},'Urządzenia w sieci'),E('p',{'class':'cbi-map-descr'},'Nazwy z DHCP i DNS, własne nazwy oraz producenci według adresów MAC. W relayd router nadrzędny może nie udostępniać nazw. Producent nie określa modelu urządzenia; prywatne adresy MAC nie pozwalają go ustalić. Obecność na liście nie potwierdza bieżącego połączenia.'),E('section',{'class':'nx-card'},[E('div',{'style':'display:flex;gap:14px;flex-wrap:wrap;justify-content:space-between'},[query,button]),status,list])]);
    },handleSaveApply:null,handleSave:null,handleReset:null
});
