'use strict';
'require baseclass';
'require rpc';

var readTemperatures = rpc.declare({
	object: 'ax50.hwmon', method: 'getTemperatures', expect: { readings: [] }
});

var pl = /^pl\b/i.test(document.documentElement.lang);

return baseclass.extend({
	title: pl ? 'Temperatury' : _('Temperatures'),
	load: function() { return L.resolveDefault(readTemperatures(), []); },
	render: function(readings) {
		var groups = {};
		(readings || []).forEach(function(r) {
			var label = r.chip == 'grx500' ? 'GRX500 SoC' :
				/^radio0_/.test(r.label) ? (pl ? 'Radio 2,4 GHz' : _('2.4 GHz radio')) :
				/^radio1_/.test(r.label) ? (pl ? 'Radio 5 GHz' : _('5 GHz radio')) : null;
			if (!label) return;
			if (typeof r.millidegrees == 'number' && isFinite(r.millidegrees))
				(groups[label] || (groups[label] = [])).push(r.millidegrees / 1000);
		});
		var rows = Object.keys(groups).map(function(label) {
			return E('tr', { 'class': 'tr' }, [
				E('td', { 'class': 'td left', 'width': '50%' }, label),
				E('td', { 'class': 'td left' }, Math.max.apply(null, groups[label]).toFixed(1).replace('.', pl ? ',' : '.') + ' °C')
			]);
		});
		return rows.length ? E('table', { 'class': 'table' }, rows) :
			E('em', {}, pl ? 'Brak odczytu temperatury' : _('Temperature reading unavailable'));
	}
});
