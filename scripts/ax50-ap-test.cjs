// Run from the repository root with node scripts/ax50-ap-test.cjs
const assert = require('node:assert/strict');
const fs = require('node:fs');
const root = 'target/linux/lantiq/xrx500/base-files/';
const page = 'network/ax50_ap';
const menu = JSON.parse(fs.readFileSync(root + 'usr/share/luci/menu.d/luci-ax50-ap.json'));
assert.equal(menu['admin/' + page].action.path, page);
const source = fs.readFileSync(root + 'www/luci-static/resources/view/' + page + '.js', 'utf8');
const create = new Function('document', 'view', 'form', 'uci', 'rpc', 'E', '_', source);
function options(lang, radio, ifaces) {
	const entries = [];
	class Map {
		section(kind, id, type) {
			assert.equal(type, 'wifi-device');
			return { option(kind, name) {
				const entry = { name, values: [], value(v) { this.values.push(v); } };
				entries.push(entry);
				return entry;
			} };
		}
		render() { return entries; }
	}
	const uci = {
		sections: (_, type) => type === 'wifi-device' ? [radio] : ifaces,
		get: () => radio
	};
	const view = create({ documentElement: { lang } }, { extend: x => x }, { Map }, uci,
		{ declare: () => null }, (tag, attrs, value) => value, x => x);
	return view.render([{ board_name: 'tplink,archer-ax50-v1' }])[0];
}
for (const lang of ['en', 'pl-PL']) {
	const radio = { '.name': 'radio1', band: '5g', htmode: 'HE160' };
	const ap = { device: 'radio1', mode: 'ap', encryption: 'sae' };
	const sta = { device: 'radio1', mode: 'sta' };
	const get = (ifs, r = radio) => options(lang, r, ifs);
	for (const interfaces of [[], [sta], [sta, ap], [ap, ap], [{ ...ap, disabled: '1' }], [{ ...ap, encryption: 'none' }]]) {
		const note = get(interfaces);
		assert.equal(note.name, '_ax50_info');
		assert.ok(note.renderWidget().includes(lang === 'en' ? 'Requires' : 'Wymagany'));
	}
	assert.equal(get([ap], { ...radio, disabled: '1' }).name, '_ax50_info');
	assert.deepEqual(get([ap], { ...radio, band: '2g', htmode: 'HE20' }).values, ['HE20', 'HT20']);
	assert.deepEqual(get([{ ...ap, encryption: 'psk2+ccmp' }]).values, ['HE160', 'VHT80', 'HT20', 'HE80']);
	for (const config of [ap, { ...ap, encryption: 'sae-mixed' }, { ...ap, encryption: 'psk2', ieee80211w: '1' }]) {
		const interfaces = [config, { ...sta, disabled: '1' }];
		const opt = get(interfaces);
		assert.equal(opt.name, 'htmode');
		assert.deepEqual(opt.values, ['HE160', 'VHT80', 'HT20']);
		assert.equal(opt.validate('radio1', 'VHT80'), true);
		assert.notEqual(opt.validate('radio1', 'HE80'), true);
		interfaces.push(sta);
		assert.notEqual(opt.validate('radio1', 'VHT80'), true);
	}
}
console.log('AX50 AP profile tests passed (PL, EN)');
