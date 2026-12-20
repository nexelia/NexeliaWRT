// Run from the repository root with node scripts/ax50-ap-test.cjs
const assert = require('node:assert/strict');
const fs = require('node:fs');
const root = 'target/linux/intel-mips/xrx500/base-files/';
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

const helpers = new Function('document', '_', source.slice(0, source.indexOf('const board')) +
	'const form = {}, writes = [], uci = { sections: (_, type) => type === "wifi-device" ? radios : interfaces, set: (...args) => writes.push(args) }; let radios, interfaces; ' +
	source.slice(source.indexOf('function downlink'), source.indexOf('return view.extend')) +
	'return (r, i) => { radios=r; interfaces=i; return { ap: downlink(r,i), addDownlink, writes }; }')({documentElement:{lang:'pl'}}, x => x);
const radios = [{'.name':'radio0', band:'2g', htmode:'HT20'}, {'.name':'radio1', band:'5g'}];
const sta = {device:'radio1', mode:'sta', network:'wwan'};
const ap = {'.name':'default_radio0', device:'radio0', mode:'ap', network:'lan', disabled:'1', encryption:'none'};
for (const ifs of [[ap], [sta,{...ap,disabled:'0'}], [sta,ap,{...ap,disabled:'0'}],
	[sta,{...ap,network:'guest'}], [sta,{...ap,encryption:'sae'}], [{...sta,disabled:'1'},ap]])
	assert.equal(helpers(radios,ifs).ap,null);
const h=helpers(radios,[sta,ap]), fields={};
assert.equal(h.ap,ap);
h.addDownlink({section:()=>({option:(_,name)=> fields[name]={depends(){}}})},ap);
assert.equal(fields.key.validate('', 'abcdefgh'), true);
assert.notEqual(fields.key.validate('', ''), true);
assert.notEqual(fields.key.validate('', '1234567'), true);
assert.notEqual(fields.ssid.validate('', 'ą'.repeat(17)), true);
assert.equal(fields.ssid.validate('', 'Nexelia'), true);
fields.disabled.write('default_radio0','0');
assert.deepEqual(h.writes,[['wireless','default_radio0','encryption','psk2'],['wireless','default_radio0','disabled','0']]);
assert.equal(fields.key.retain && fields.ssid.retain,true);
console.log('AX50 downlink checks passed');
