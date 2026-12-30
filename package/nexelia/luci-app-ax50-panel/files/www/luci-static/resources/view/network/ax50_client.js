'use strict';
'require view';
'require rpc';
'require ui';

var nxPolish = /^pl\b/i.test(document.documentElement.lang);
var nxTranslations = {"This page requires an Archer AX50 v1.": "Ta strona wymaga routera Archer AX50 v1.", "Wi-Fi client mode": "Połączenie z routerem nadrzędnym", "Routed mode provides a separate LAN with local DHCP and NAT. IPv4 relay mode obtains client addresses from the upstream router without local NAT.": "Tryb NAT tworzy osobną sieć lokalną AX50. Tryb relayd przekazuje przydzielanie adresów IPv4 do routera nadrzędnego, bez lokalnego NAT.", "IPv4 relay is a pseudo-bridge, not a transparent WDS bridge. IPv6 relay and hardware flow offload are not enabled in this mode. The upstream Wi-Fi network becomes part of the trusted LAN.": "Relayd łączy sieci IPv4 jako pseudomost. W tym trybie nie jest włączone przekazywanie IPv6 ani sprzętowe przyspieszanie ruchu. Sieć Wi-Fi routera nadrzędnego jest traktowana jak zaufana sieć lokalna.", "Current mode": "Bieżący tryb", "IPv4 relay (no NAT)": "Relayd IPv4 (bez NAT)", "Routed client (NAT)": "Osobna sieć AX50 (NAT)", "New relay trials revert after 180 seconds unless confirmed. Renew the wired client DHCP lease to test upstream addressing. Returning to routed mode also requires renewing that lease.": "Po zmianie na relayd masz 180 sekund na potwierdzenie działania. Bez potwierdzenia router przywróci poprzedni tryb. Po zmianie odłącz i podłącz połączenie sieciowe urządzenia, aby odnowić jego adres DHCP.", "After obtaining an upstream address, open the router at": "Po uzyskaniu adresu z sieci nadrzędnej panel routera będzie dostępny także pod adresem", "Start IPv4 relay trial": "Wypróbuj relayd IPv4", "Return to routed client": "Przełącz na NAT", "Confirm working relay mode": "Potwierdź działanie relayd"};
function nxTranslate(text) { return nxPolish && nxTranslations[text] ? nxTranslations[text] : _(text); }

var getStatus = rpc.declare({ object: 'ax50.client', method: 'status', expect: { '': {} } });
var setMode = rpc.declare({ object: 'ax50.client', method: 'set', params: ['mode'], expect: { '': {} } });
var confirmMode = rpc.declare({ object: 'ax50.client', method: 'confirm', expect: { '': {} } });
var getBoard = rpc.declare({ object: 'system', method: 'board', expect: { '': {} } });

return view.extend({
	load: function() { return Promise.all([getStatus(), getBoard()]); },
	change: function(mode) {
		return (mode == 'confirm' ? confirmMode() : setMode(mode)).then(function(result) {
			if (result.error) throw new Error(result.error);
			window.location.reload();
		}).catch(function(err) {
			ui.addNotification(null, E('p', {}, err.message), 'error');
		});
	},
	render: function(data) {
		if (data[1].board_name != 'tplink,archer-ax50-v1')
			return E('p', {}, nxTranslate('This page requires an Archer AX50 v1.'));
		var self = this, state = data[0];
		var pl = /^pl\b/i.test(document.documentElement.lang);
		var children = [
			E('a', { href: L.url('admin/network/ax50_ap') }, pl ? 'Ustaw Wi-Fi 2,4 GHz dla klientów LAN' : 'Set up 2.4 GHz Wi-Fi for LAN clients'),
			E('p', {}, pl ?
				'Przed włączeniem relayd ustaw hasło roota. Jedna podsieć IPv4 z routerem nadrzędnym (relayd) lub osobna podsieć AX50 (NAT). Nazwa i hasło Wi-Fi pozostają bez zmian. Odnów dzierżawę DHCP po zmianie trybu. Urządzenia ze stałym IP mogą wymagać zmiany adresu.' :
				'Set a root password before enabling relay. Use one upstream IPv4 subnet (relayd) or a separate AX50 subnet (NAT). Wi-Fi names and passwords stay unchanged. Renew DHCP after switching. Static addresses may need adjustment.'),
			E('h2', {}, nxTranslate('Wi-Fi client mode')),
			E('p', {}, nxTranslate('Routed mode provides a separate LAN with local DHCP and NAT. IPv4 relay mode obtains client addresses from the upstream router without local NAT.')),
			E('p', {}, nxTranslate('IPv4 relay is a pseudo-bridge, not a transparent WDS bridge. IPv6 relay and hardware flow offload are not enabled in this mode. The upstream Wi-Fi network becomes part of the trusted LAN.')),
			E('p', {}, [nxTranslate('Current mode'), ': ', state.mode == 'relay' ? nxTranslate('IPv4 relay (no NAT)') : nxTranslate('Routed client (NAT)')]),
			E('p', {}, nxTranslate('New relay trials revert after 180 seconds unless confirmed. Renew the wired client DHCP lease to test upstream addressing. Returning to routed mode also requires renewing that lease.'))
		];
		if (state.upstream_ip)
			children.push(E('p', {}, [nxTranslate('After obtaining an upstream address, open the router at'), ' ',
				E('a', { href: window.location.protocol + '//' + state.upstream_ip + '/cgi-bin/luci/admin/network/ax50_client' }, state.upstream_ip), '.']));
		children.push(E('button', { 'class': 'cbi-button cbi-button-apply', disabled: (state.mode == 'relay' || !L.hasViewPermission()) || null,
			click: ui.createHandlerFn(self, 'change', 'relay') }, nxTranslate('Start IPv4 relay trial')));
		children.push(E('button', { 'class': 'cbi-button', disabled: (state.mode != 'relay' || !L.hasViewPermission()) || null,
			click: ui.createHandlerFn(self, 'change', 'routed') }, nxTranslate('Return to routed client')));
		if (state.pending)
			children.push(E('button', { 'class': 'cbi-button cbi-button-positive', disabled: !L.hasViewPermission() || null,
				click: ui.createHandlerFn(self, 'change', 'confirm') }, nxTranslate('Confirm working relay mode')));
		return E('div', {}, children);
	},
	handleSave: null,
	handleSaveApply: null,
	handleReset: null
});
