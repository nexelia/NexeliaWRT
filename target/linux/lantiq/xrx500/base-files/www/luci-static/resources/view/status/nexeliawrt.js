// SPDX-License-Identifier: GPL-2.0-only
'use strict';
'require view';

return view.extend({
	render: function() {
		var pl = /^pl(?:[-_]|$)/i.test(document.documentElement.lang);
		function tr(polish, english) { return pl ? polish : english; }
		function link(href, label) {
			return E('a', {
				'href': href, 'target': '_blank',
				'rel': 'noopener noreferrer', 'referrerpolicy': 'no-referrer'
			}, label);
		}

		return E('div', {}, [
			E('h2', {}, tr('O NexeliaWRT', 'About NexeliaWRT')),
			E('p', {}, tr(
				'NexeliaWRT to niezależna wersja OpenWrt dla TP-Link Archer AX50 v1 EU.',
				'NexeliaWRT is an independent build of OpenWrt for the TP-Link Archer AX50 v1 EU.')),
			E('p', {}, [
				link('https://github.com/nexelia/NexeliaWRT', tr('Kod i dokumentacja', 'Source and documentation')),
				' · ',
				link('https://github.com/nexelia/NexeliaWRT/issues', tr('Zgłoś problem', 'Report an issue')),
				' · ',
				link('https://openwrt.org/', 'OpenWrt')
			]),
			E('p', { 'class': 'cbi-section-descr' }, [
				tr('Chcesz wesprzeć rozwój? ', 'Want to support development? '),
				link('https://buycoffee.to/nexelia', tr('Postaw kawę Nexelii', 'Buy Nexelia a coffee'))
			])
		]);
	},

	handleSave: null,
	handleSaveApply: null,
	handleReset: null
});
