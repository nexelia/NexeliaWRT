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

function downlink(radios, interfaces) {
	const uplink = radios.find(r => r.band === '5g' && r.disabled !== '1' &&
		interfaces.some(i => i.device === r['.name'] && i.disabled !== '1' &&
			i.mode === 'sta' && i.network === 'wwan'));
	const ap = interfaces.find(i => i['.name'] === 'default_radio0');
	if (!ap || ap.mode !== 'ap' || ap.network !== 'lan' || (ap.encryption !== 'psk2' && !(ap.disabled === '1' && ap.encryption === 'none' && !ap.key)))
		return null;
	const radio = radios.find(r => r['.name'] === ap.device && r.band === '2g');
	if (!uplink || !radio || radio.disabled === '1' || radio.htmode !== 'HT20' ||
		interfaces.some(i => i !== ap && i.device === ap.device && i.disabled !== '1'))
		return null;
	return ap;
}

function addDownlink(map, ap) {
	const section = map.section(form.NamedSection, ap['.name'], 'wifi-iface',
		tr('5 GHz client + 2.4 GHz access point', 'Klient 5 GHz + punkt dostępowy 2,4 GHz'));
	section.description = tr(
		'Set a root password before sharing LAN. The access point shares LAN. Select IPv4 relay under AX50 client for upstream DHCP. This does not enable mesh or IPv6 relay.',
		'Ustaw hasło roota przed udostępnieniem LAN. Punkt dostępowy korzysta z LAN. Aby adresy przydzielał router nadrzędny, wybierz relayd IPv4 w ustawieniach klienta AX50. Mesh i przekazywanie IPv6 pozostają wyłączone.');
	section.addremove = false;
	const flag = section.option(form.Flag, 'disabled', tr('Enable Wi-Fi', 'Włącz Wi-Fi'));
	flag.enabled = '0';
	flag.disabled = '1';
	flag.default = '1';
	flag.rmempty = false;
	flag.write = function(sid, value) {
		if (value === '0') {
			if (!downlink(uci.sections('wireless', 'wifi-device'), uci.sections('wireless', 'wifi-iface')))
				throw new Error(tr('Reload wireless settings.', 'Odśwież ustawienia Wi-Fi.'));
			uci.set('wireless', sid, 'encryption', 'psk2');
		}
		uci.set('wireless', sid, 'disabled', value);
	};
	const ssid = section.option(form.Value, 'ssid', _('SSID'));
	ssid.depends('disabled', '0');
	ssid.retain = true;
	ssid.rmempty = false;
	ssid.validate = (_, value) => ((value || '').trim().length > 0 && new TextEncoder().encode(value).length <= 32) ||
		tr('Enter an SSID of 1–32 bytes.', 'Podaj nazwę o długości od 1 do 32 bajtów.');
	const key = section.option(form.Value, 'key', tr('WPA2 password', 'Hasło WPA2'));
	key.depends('disabled', '0');
	key.retain = true;
	key.password = true;
	key.rmempty = false;
	key.validate = (_, value) => /^[ -~]{8,63}$/.test(value || '') ||
		tr('Use 8–63 printable ASCII characters.', 'Wpisz od 8 do 63 drukowalnych znaków ASCII.');
}

return view.extend({
	load: function() {
		return Promise.all([board(), uci.load('wireless')]);
	},
	render: function(data) {
		if (data[0].board_name !== 'tplink,archer-ax50-v1')
			return E('p', {}, tr('AX50 not detected.', 'Nie wykryto AX50.'));

		const map = new form.Map('wireless', tr('AX50 access point', 'Wi-Fi dla urządzeń lokalnych'),
			tr('Wi-Fi 6 with WPA3 on 5 GHz can restart the router. For WPA3 use VHT80 on 5 GHz or HT20 on 2.4 GHz. Tests used channels 36 and 6 respectively. Applying changes briefly disconnects clients.',
				'Wi-Fi 6 z WPA3 na 5 GHz może zrestartować router. Dla WPA3 wybierz VHT80 na 5 GHz lub HT20 na 2,4 GHz. Testy wykonano odpowiednio na kanałach 36 i 6. Zastosowanie zmian na chwilę rozłączy klientów.'));
		const ifaces = uci.sections('wireless', 'wifi-iface');
		for (const radio of uci.sections('wireless', 'wifi-device')) {
			const id = radio['.name'];
			const modes = profile(radio, ifaces);
			const section = map.section(form.NamedSection, id, 'wifi-device',
				(radio.band === '5g' ? '5 GHz' : tr('2.4 GHz', '2,4 GHz')) + ' · ' + id);
			section.addremove = false;
			if (!modes) {
				const note = section.option(form.DummyValue, '_ax50_info', _('Status'));
				const client = ifaces.some(i => i.device === id && i.disabled !== '1' && i.mode === 'sta');
                note.renderWidget = () => E('div', {}, [E('p', {}, client ? tr(
                    'This radio connects the AX50 to the upstream Wi-Fi router. This simplified AP form does not configure a simultaneous client and access point on the same radio. The 2.4 GHz radio can provide Wi-Fi for local devices.',
                    'To radio łączy AX50 z routerem nadrzędnym przez Wi-Fi. Ten uproszczony formularz nie konfiguruje jednoczesnego klienta i punktu dostępowego na tym samym radiu. Wi-Fi dla lokalnych urządzeń może rozsyłać radio 2,4 GHz.') : tr(
                    'This radio has no single active WPA2/WPA3 access point supported by this simplified form. View its configuration on the Wireless page.',
                    'Na tym radiu nie ma pojedynczego aktywnego punktu dostępowego WPA2/WPA3 obsługiwanego przez ten formularz. Jego konfigurację sprawdzisz na stronie Wi-Fi.')),
                    E('a', {href:L.url('admin/network/wireless')}, tr('Open Wi-Fi settings','Otwórz ustawienia Wi-Fi'))]);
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
		const ap = downlink(uci.sections('wireless', 'wifi-device'), ifaces);
		if (ap) addDownlink(map, ap);
		if (!ap) return map.render();
		const link = E('a', { href: L.url('admin/network/ax50_client') },
			tr('Switch between upstream DHCP and local NAT', 'Przełącz między DHCP routera nadrzędnego i lokalnym NAT'));
		return map.render().then(node => E('div', {}, [link, node]));
	}
});
