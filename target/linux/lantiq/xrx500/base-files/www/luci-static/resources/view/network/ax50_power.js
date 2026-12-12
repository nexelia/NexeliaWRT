'use strict';
'require view';
'require form';
'require uci';
'require poll';
'require rpc';

const pl = /^pl\b/i.test(document.documentElement.lang);
const tr = (en, polish) => pl ? polish : en;
const info = rpc.declare({ object: 'iwinfo', method: 'info', params: ['device'], expect: { '': {} } });
const levels = rpc.declare({ object: 'iwinfo', method: 'txpowerlist', params: ['device'], expect: { results: [] } });
const temperatures = rpc.declare({ object: 'ax50.hwmon', method: 'getTemperatures', expect: { readings: [] } });
const board = rpc.declare({ object: 'system', method: 'board', expect: { '': {} } });

function power(dbm) {
	return dbm + ' dBm (≈ ' + Math.round(Math.pow(10, dbm / 10)) + ' mW)';
}

function choices(list, band) {
	const ceiling = band === '5g' ? 26 : 20;
	const values = Array.from(new Set(list.map(p => p.dbm)
		.filter(n => Number.isInteger(n) && n > 0 && n <= ceiling))).sort((a, b) => b - a);
	const max = values[0];
	return values.map(n => {
		const label = n === max ? tr('High', 'Wysoka') :
			n === max - 3 ? tr('Medium', 'Średnia') :
			n === max - 6 ? tr('Low', 'Niska') : tr('Manual', 'Ręczna');
		return [String(n), label + ' · ' + power(n)];
	});
}

function showStatus(node, id, data, readings) {
	const temps = readings.filter(r => r.chip === 'wave600' &&
		String(r.label).startsWith(id + '_') && Number.isFinite(r.millidegrees))
		.map(r => r.millidegrees / 1000);
	const fields = [
		tr('Driver reports', 'Sterownik zgłasza') + ' ' +
			(Number.isFinite(data.txpower) ? power(data.txpower) : '—'),
		tr('Channel', 'Kanał') + ' ' + (data.channel || '—'),
		tr('Radio temperature', 'Temperatura radia') + ' ' +
			(temps.length ? Math.max(...temps).toFixed(1) + ' °C' : '—')
	];
	const region = uci.get('wireless', id, 'country');
	if (data.country)
		fields.push(tr('Active region', 'Aktywny region') + ' ' + data.country);
	if (region && data.country && region !== data.country)
		fields.push(tr('Configured region', 'Region w konfiguracji') + ' ' + region);
	node.textContent = fields.join('  ·  ');
}

return view.extend({
	load: function() {
		return Promise.all([uci.load('wireless'), board()]).then(([, device]) => {
			if (device.board_name !== 'tplink,archer-ax50-v1') return [];
			return Promise.all(uci.sections('wireless', 'wifi-device')
				.filter(r => (r['.name'] === 'radio0' && r.band === '2g') ||
					(r['.name'] === 'radio1' && r.band === '5g'))
				.map(async r => ({
					id: r['.name'], band: r.band,
					options: choices(await L.resolveDefault(levels(r['.name']), []), r.band)
				})));
		});
	},
	render: function(radios) {
		if (!radios.length) return E('p', {}, tr('AX50 radios not found.', 'Nie wykryto modułów radiowych AX50.'));
		const map = new form.Map('wireless', _('Maximum transmit power'),
			tr('Automatic follows the driver. High sets the current maximum limit. Medium and Low reduce it by 3 and 6 dB. Other values set a manual limit.',
				'Automatyczna moc zależy od sterownika. Wysoka ustawia bieżący maksymalny limit. Średnia i niska zmniejszają go o 3 i 6 dB. Pozostałe wartości pozwalają ręcznie wybrać limit.') +
			' ' + tr('The channel, region and factory calibration may lower actual power. Applying changes can briefly disconnect Wi-Fi.',
				'Kanał, region i kalibracja fabryczna mogą obniżyć rzeczywistą moc. Zastosowanie zmian może chwilowo rozłączyć Wi-Fi.'));
		for (const r of radios) {
			const section = map.section(form.NamedSection, r.id, 'wifi-device',
				(r.band === '5g' ? '5 GHz' : tr('2.4 GHz', '2,4 GHz')) + ' · ' + r.id);
			section.addremove = false;
			const status = section.option(form.DummyValue, '_ax50_status', _('Status'));
			status.renderWidget = () => E('span', { id: 'ax50-power-' + r.id }, '…');
			if (!r.options.length) {
				section.description = tr('Power limits unavailable. Enable the radio and reload this page.',
					'Brak listy limitów. Włącz radio i odśwież stronę.');
				continue;
			}
			const option = section.option(form.ListValue, 'txpower', tr('Power limit', 'Limit mocy'));
			option.rmempty = true;
			option.value('', tr('Automatic', 'Automatyczna'));
			for (const [value, label] of r.options) option.value(value, label);
			const saved = uci.get('wireless', r.id, 'txpower');
			if (saved && !r.options.some(([value]) => value === saved))
				option.value(saved, tr('Saved limit', 'Zapisany limit') + ' · ' + saved + ' dBm');
		}
		const refresh = async () => {
			const [temps, ...states] = await Promise.all([L.resolveDefault(temperatures(), []),
				...radios.map(r => L.resolveDefault(info(r.id), {}))]);
			radios.forEach((r, i) => {
				const node = document.getElementById('ax50-power-' + r.id);
				if (node) showStatus(node, r.id, states[i], temps);
			});
		};
		poll.add(refresh, 5);
		return map.render().then(node => {
			requestAnimationFrame(refresh);
			return node;
		});
	}
});
