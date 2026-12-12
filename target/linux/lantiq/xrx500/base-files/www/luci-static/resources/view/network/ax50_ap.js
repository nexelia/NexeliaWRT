'use strict';
'require view';
'require form';
'require uci';
'require rpc';

const pl = /^pl\b/i.test(document.documentElement.lang);
const tr = (en, polish) => pl ? polish : en;
const board = rpc.declare({ object: 'system', method: 'board', expect: { '': {} } });

function profile(radio, interfaces) {
	if (!radio) return null;
	const active = interfaces.filter(i => i.device === radio['.name'] && i.disabled !== '1');
	if (radio.disabled === '1' || active.length !== 1 || active[0].mode !== 'ap')
		return null;

	const ap = active[0];
	const auth = (ap.encryption || '').split('+')[0];
	if (!['sae', 'sae-mixed', 'psk2'].includes(auth))
		return null;

	if (radio.band === '2g')
		return ['HT20'];
	if (radio.band !== '5g')
		return null;

	// Only offer HE80 for WPA2 without optional or required PMF.
	if (auth === 'psk2' && (!ap.ieee80211w || ap.ieee80211w === '0'))
		return ['VHT80', 'HT20', 'HE80'];
	return ['VHT80', 'HT20'];
}

return view.extend({
	load: function() {
		return Promise.all([board(), uci.load('wireless')]);
	},
	render: function(data) {
		if (data[0].board_name !== 'tplink,archer-ax50-v1')
			return E('p', {}, tr('AX50 not detected.', 'Nie wykryto AX50.'));

		const map = new form.Map('wireless', tr('AX50 access point', 'Punkt dostępowy AX50'),
			tr('Wi-Fi 6 with WPA3 on 5 GHz can restart the router. For WPA3 use VHT80 on 5 GHz or HT20 on 2.4 GHz. Tests used channels 36 and 6 respectively. This page changes only the radio mode. Applying changes briefly disconnects clients.',
				'Wi-Fi 6 z WPA3 na 5 GHz może zrestartować router. Dla WPA3 wybierz VHT80 na 5 GHz lub HT20 na 2,4 GHz. Testy wykonano odpowiednio na kanałach 36 i 6. Ta strona zmienia tylko tryb radia. Zastosowanie zmian na chwilę rozłączy klientów.'));
		const ifaces = uci.sections('wireless', 'wifi-iface');
		for (const radio of uci.sections('wireless', 'wifi-device')) {
			const id = radio['.name'];
			const modes = profile(radio, ifaces);
			const section = map.section(form.NamedSection, id, 'wifi-device',
				(radio.band === '5g' ? '5 GHz' : tr('2.4 GHz', '2,4 GHz')) + ' · ' + id);
			section.addremove = false;
			if (!modes) {
				const note = section.option(form.DummyValue, '_ax50_info', _('Status'));
				note.renderWidget = () => E('span', {}, tr(
					'Requires one enabled WPA2 or WPA3 personal AP and no other enabled interfaces on this radio. Configure it under Wireless.',
					'Wymagany jest jeden aktywny AP z WPA2 lub WPA3 Personal i brak innych aktywnych interfejsów na tym radiu. Ustawienia znajdziesz w sieci bezprzewodowej.'));
				continue;
			}
			const option = section.option(form.ListValue, 'htmode', tr('Radio mode', 'Tryb radia'));
			option.rmempty = true;
			option.value(radio.htmode || '', tr('Keep current setting', 'Zachowaj ustawienie') +
				' · ' + (radio.htmode || _('Automatic')));
			for (const mode of modes)
				if (mode !== radio.htmode)
					option.value(mode, mode);
			option.validate = (sid, value) => {
				if (value === (radio.htmode || '')) return true;
				const allowed = profile(uci.get('wireless', sid), uci.sections('wireless', 'wifi-iface'));
				return (allowed && allowed.includes(value)) || tr('Reload the radio settings.', 'Odśwież ustawienia radia.');
			};
		}
		return map.render();
	}
});
