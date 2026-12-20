'use strict';
'require baseclass';
'require rpc';

var readHealth = rpc.declare({ object: 'ax50.health', method: 'getStatus', expect: { '': {} } });
var pl = /^pl\b/i.test(document.documentElement.lang);
var tr = function(polish, english) { return pl ? polish : english; };
var radioStates = {
	running: tr('Sterownik działa', 'Driver running'),
	recovering: tr('Przywracanie radia', 'Recovering radio'),
	fault: tr('Błąd radia', 'Radio fault'),
	partial: tr('Nie przywrócono punktu dostępowego', 'Access point restore failed'),
	idle: tr('Nieaktywne', 'Idle')
};
var states = {
	healthy: tr('brama osiągalna', 'gateway reachable'),
	scanning: tr('szukanie sieci', 'scanning'),
	'dhcp-pending': tr('oczekiwanie na DHCP', 'waiting for DHCP'),
	'dhcp-retry': tr('ponawianie DHCP', 'retrying DHCP'),
	reassociating: tr('ponowne łączenie', 'reassociating'),
	restarting: tr('restart radia', 'restarting radio'),
	'gateway-unreachable': tr('brama nieosiągalna', 'gateway unreachable'),
	'supplicant-unavailable': tr('usługa Wi-Fi niedostępna', 'supplicant unavailable'),
	'carrier-flapping': tr('niestabilne łącze', 'link flapping')
};

return baseclass.extend({
	title: tr('AX50 · Łączność i pamięć NAND', 'AX50 · Connectivity and NAND'),
	load: function() { return L.resolveDefault(readHealth(), {}); },
	render: function(s) {
		var rows = [];
		function count(value) {
			return typeof value == 'string' && /^\d+$/.test(value) ?
				value.replace(/\B(?=(\d{3})+(?!\d))/g, '\u202f') : '—';
		}
		function row(label, value, warning) {
			rows.push(E('tr', { 'class': 'tr' }, [
				E('td', { 'class': 'td left', 'width': '40%' }, label),
				E('td', { 'class': 'td left' }, warning ?
					E('span', { 'class': 'label warning' }, value) : value)
			]));
		}
		if (!s || !Array.isArray(s.ports))
			return E('em', {}, tr('Brak odczytu', 'No reading'));
		if (/^[0-9.]+-rc[0-9]+$/.test(s.release)) row("NexeliaWRT", s.release);
		if (s.ram || s.bank)
			row(tr('Uruchomiono z', 'Boot source'), s.ram ? 'RAM' : 'Bank ' + s.bank);
		if (s.ports.length)
			row(tr('Aktywne porty', 'Active ports'), s.ports.map(function(p) {
				return p.name.toUpperCase() + ' · ' + count(p.speed) + ' Mb/s';
			}).join('  /  '));
		(s.clients || []).forEach(function(c) {
			row(tr('Klient Wi-Fi', 'Wi-Fi client') + ' · ' + c.name, states[c.state] || '—', c.state != 'healthy');
			row(tr('Utraty nośnej', 'Carrier losses') + ' · ' + c.name, count(c.losses));
		});
		var recovery = s.recovery;
		if (recovery && Object.prototype.hasOwnProperty.call(radioStates, recovery.state)) {
			row('Wave600', radioStates[recovery.state], recovery.state != 'running' && recovery.state != 'idle');
			row(tr('Próby przywrócenia radia', 'Radio recovery attempts'), count(recovery.attempts));
			if (Number(recovery.attempts) > 0) {
				row(tr('Nieudane / częściowe', 'Failed / partial'),
					count(recovery.failures) + ' / ' + count(recovery.partial),
					Number(recovery.failures) > 0 || Number(recovery.partial) > 0);
				if (recovery.state != 'recovering')
					row(tr('Czas ostatniej próby', 'Last recovery time'), count(recovery.duration_ms) + ' ms');
			}
		}
		var dc = s.dc;
		var live = dc && dc.live == '1' && dc.ep8 == '1' && dc.ep9 == '1';
		row('DirectConnect', !dc ? tr('Brak odczytu', 'No reading') :
			live ? tr('Aktywny · EP8 i EP9', 'Active · EP8 and EP9') : tr('Nieaktywny', 'Inactive'), !!dc && !live);
		if (dc) {
			row(tr('Pakiety TX / RX', 'Packets TX / RX'), count(dc.tx_queued) + ' / ' + count(dc.rx_delivered));
			row(tr('Odrzucone pakiety', 'Dropped packets'), count(dc.dropped), Number(dc.dropped) > 0);
		}
		row(tr('NAND · skorygowane bity', 'NAND · corrected bits'), count(s.corrected));
		row(tr('NAND · błędy ECC', 'NAND · ECC failures'), count(s.ecc), Number(s.ecc) > 0);
		row(tr('UBI · uszkodzone bloki', 'UBI · bad blocks'), count(s.bad_pebs));
		return E('table', { 'class': 'table' }, rows);
	}
});
