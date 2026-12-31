// SPDX-License-Identifier: GPL-2.0-only
'use strict';
'require view';
'require form';
'require uci';
'require rpc';
'require ui';

var getBoard = rpc.declare({ object: 'system', method: 'board', expect: { '': {} } });
var pl = /^pl\b/i.test(document.documentElement.lang);
function tr(polish, english) { return pl ? polish : english; }

function privateIPv4(value) {
	var a = String(value).split('.');
	if (a.length !== 4 || !a.every(function(s) { return /^(0|[1-9]\d{0,2})$/.test(s) && +s <= 255; }))
		return false;
	return a[0] === '10' || (a[0] === '172' && +a[1] >= 16 && +a[1] <= 31) ||
		(a[0] === '192' && a[1] === '168');
}

function yaml(host, stations) {
	if (!privateIPv4(host)) throw new Error(tr('Otwórz LuCI przez lokalny adres IPv4 routera.', 'Open LuCI at the LAN IPv4 address of the router.'));
	var units = {
		cpu: '%', ram: '%', radio0: '°C', radio1: '°C', clients: '', uptime: 's',
		load: '', signal: 'dBm', rx_rate: 'Mbit/s', tx_rate: 'Mbit/s', rx_bytes: 'B', tx_bytes: 'B',
		lan1: 'Mbit/s', lan2: 'Mbit/s', lan3: 'Mbit/s', lan4: 'Mbit/s'
	};
	var lines = ['resource: "https://' + host + '/cgi-bin/nexelia-ax50"', 'verify_ssl: true', 'headers:', '  Authorization: !secret nexelia_ax50_authorization', 'scan_interval: 30', 'timeout: 6', 'sensor:'];
	Object.keys(units).forEach(function(k) {
		var field = 'value_json.' + k;
		var valid = 'value_json is mapping and ' + field + ' is number and ' + field + ' is not boolean';
		lines.push('  - name: "AX50 ' + k + '"', '    unique_id: nexelia_ax50_' + k,
			'    value_template: "{{ ' + field + ' if ' + valid + ' else none }}"',
			'    availability: "{{ ' + valid + ' }}"',
			'    state_class: ' + (units[k] === 'B' ? 'total_increasing' : 'measurement'));
		if (units[k]) lines.push('    unit_of_measurement: "' + units[k] + '"');
		if (k === 'clients' && stations) lines.push('    json_attributes: [stations]');
	});
	return lines.join('\n') + '\n';
}

return view.extend({
	load: function() {
		return Promise.all([ getBoard(), uci.load('ax50_home') ]);
	},
	render: function(data) {
		if (data[0].board_name !== 'tplink,archer-ax50-v1')
			return E('p', {}, tr('Wymagany Archer AX50 v1.', 'Archer AX50 v1 required.'));

		var m = new form.Map('ax50_home', 'Home Assistant',
			tr('Udostępnia pomiary jednemu serwerowi HA przez HTTPS i token. HA musi ufać certyfikatowi routera. Nie przekierowuj portu do internetu.',
				'Share readings with one HA server over HTTPS with a token. HA must trust the router certificate. Do not forward the port to the internet.'));
		var s = m.section(form.NamedSection, 'main', 'telemetry', tr('Pomiary routera', 'Router telemetry'));
		s.addremove = false;
		var enabled = s.option(form.Flag, 'enabled', tr('Włącz integrację', 'Enable integration'),
			tr('Po zapisaniu i zastosowaniu zmian HA może odczytywać dane co 30 sekund. Wyłączenie zatrzymuje udostępnianie bez restartu routera.',
				'Save and apply to allow HA to poll every 30 seconds. Disabling access does not require rebooting the router.'));
		enabled.rmempty = false;
		var server = s.option(form.Value, 'server', tr('Adres IPv4 serwera HA', 'HA server IPv4 address'),
			tr('Wpisz stały adres Home Assistanta. Dozwolony jest tylko jeden prywatny IPv4, bez maski.',
				'Use a fixed address for Home Assistant. Only one private IPv4 address without a netmask is accepted.'));
		server.depends('enabled', '1');
		server.rmempty = false;
		server.retain = true;
		server.validate = function(section, value) {
			return privateIPv4(value) && value !== window.location.hostname ||
				tr('Podaj prywatny adres serwera HA inny niż adres routera.', 'Enter a private address for HA different from the router address.');
		};
		var token = s.option(form.Value, 'token', tr('Token integracji', 'Integration token'),
			tr('Wygeneruj 32 losowe bajty zapisane jako 64 znaki hex. W secrets.yaml HA ustaw nexelia_ax50_authorization na „Bearer TOKEN”. Bez tokenu odczyt jest blokowany.',
				'Generate 32 random bytes as 64 hex characters. Set nexelia_ax50_authorization in HA secrets.yaml to “Bearer TOKEN”. Readings require a token.'));
		token.password = true;
		token.depends('enabled', '1');
		token.rmempty = false;
		token.retain = true;
		token.validate = function(section, value) {
			return /^[0-9a-f]{64}$/.test(value) || tr('Wymagany token: 64 małe znaki hex.', 'Required token: 64 lowercase hex characters.');
		};
		var clients = s.option(form.Flag, 'clients', tr('Lista klientów Wi-Fi', 'Wi-Fi client list'),
			tr('Opcjonalnie udostępnia adresy MAC, sygnał i liczniki stacji 2,4 GHz. Bez tej opcji HA dostaje tylko liczbę klientów.',
				'Optionally include MAC addresses, signal and counters of 2.4 GHz stations. Leave off to report just the number of clients.'));
		clients.depends('enabled', '1');
		clients.rmempty = false;
		clients.retain = true;

		return m.render().then(function(formNode) {
			var host = window.location.hostname;
			var download = E('button', { 'class': 'btn cbi-button cbi-button-action', 'type': 'button',
				'click': function() {
					try {
						var file = yaml(host, clients.formvalue('main') === '1');
						var url = URL.createObjectURL(new Blob([file], {type:'text/yaml;charset=utf-8'}));
						var a = E('a', {download:'nexelia_ax50.yaml', href:url});
						a.click();
						window.setTimeout(function() { URL.revokeObjectURL(url); }, 1000);
					} catch (e) { ui.addNotification(null, E('p', {}, e.message), 'error'); }
				}
			}, tr('Pobierz konfigurację HA', 'Download HA configuration'));
			var visual = E('aside', {'class':'nx-card'}, [
                E('h3', {}, tr('Archer AX50 i Twój dom', 'Archer AX50 and your home')),
                E('div', {'class':'nx-ha-visual'}, [E('img', {'class':'nx-product',src:L.env.media+'/ax50.png',alt:'TP-Link Archer AX50'}),E('span',{'class':'nx-home-symbol','aria-hidden':'true'},'⌂')]),
                E('p',{},tr('16 pomiarów dostępnych po włączeniu integracji. Lista klientów jest osobną, opcjonalną funkcją.', 'Enable the integration to share 16 readings. The client list is a separate optional feature.')),
                E('div',{'class':'nx-feature-grid'},['Procesor','Pamięć','Temperatury','Porty LAN','Sygnał Wi-Fi','Liczniki ruchu'].map(function(name){return E('div',{'class':'nx-feature'},name);}))
            ]);
            return E('div', {}, [E('h2',{},'Home Assistant'),E('div',{'class':'nx-integration'},[E('div',{},[formNode,E('p',{},download)]),visual]),
				E('div', {'class':'cbi-section'}, [
					E('h3', {}, tr('Konfiguracja Home Assistanta', 'Home Assistant configuration')),
					E('p', {}, tr('Procesor, pamięć, temperatury, łącze Wi-Fi i porty LAN. Zakres zależy od trybu pracy routera.',
						'CPU, memory, temperatures, wireless uplink and LAN ports. Available readings depend on the router mode.')),
					E('p', {}, tr('Masz już ten plik w HA? Zastąp go bez dodawania drugiego wpisu. Przy pierwszej instalacji zapisz plik obok configuration.yaml i dodaj poniższy element do listy rest. Następnie przeładuj RESTful.',
						'Replace an existing file without duplicating its entry. For a first installation, save the file next to configuration.yaml and add this item to the rest list. Then reload RESTful.')),
					E('pre', {}, '- !include nexelia_ax50.yaml'),
					E('p', {}, tr('Plik używa adresu routera otwartego w przeglądarce i uwzględnia wybraną opcję listy klientów. Nie zmienia ustawień HA.',
						'The file uses the router address in this browser and your client list selection. It does not modify HA.')),
				])
			]);
		});
	}
});
