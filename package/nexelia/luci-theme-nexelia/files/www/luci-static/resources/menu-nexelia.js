// Based on LuCI Bootstrap menu; Apache-2.0, LuCI contributors.
'use strict';
'require baseclass';
'require ui';
'require rpc';
'require poll';
'require network';

var nxMenuTitles = {"Wi-Fi client mode": "Klient Wi-Fi / relayd", "Ethernet port role": "Rola portu WAN", "AX50 AP": "Wi-Fi dla urządzeń lokalnych", "Password Policy": "Wymagania dotyczące hasła"};
function nxMenuTitle(title) { return /^pl\b/i.test(document.documentElement.lang) && nxMenuTitles[title] ? nxMenuTitles[title] : _(title); }

return baseclass.extend({
	__init__() {
		ui.menu.load().then((tree) => this.render(tree));
        var badge = document.getElementById('nx-connection');
        if (badge && !document.querySelector('[name=luci_password]')) {
            var board = rpc.declare({object:'system', method:'board', expect:{'':{}}});
            var check = function() { return board().then(function(b) {
                badge.textContent = b.kernel ? 'Połączono' : 'Brak danych';
                badge.className = b.kernel ? 'nx-online' : 'nx-offline';
            }).catch(function() { badge.textContent='Brak połączenia'; badge.className='nx-offline'; }); };
            check(); poll.add(check, 15);
        } else if (badge) badge.hidden = true;
	},

	render(tree) {
		let node = tree;
		let url = '';

		this.renderModeMenu(tree);
        this.renderWirelessSummary();

		if (L.env.dispatchpath.length >= 3) {
			for (var i = 0; i < 3 && node; i++) {
				node = node.children[L.env.dispatchpath[i]];
				url = url + (url ? '/' : '') + L.env.dispatchpath[i];
			}

			if (node)
				this.renderTabMenu(node, url);
		}
	},

	renderTabMenu(tree, url, level) {
		const container = document.querySelector('#tabmenu');
		const ul = E('ul', { 'class': 'tabs' });
		const children = ui.menu.getChildren(tree);
		let activeNode = null;

		children.forEach(child => {
			const isActive = (L.env.dispatchpath[3 + (level || 0)] == child.name);
			const activeClass = isActive ? ' active' : '';
			const className = 'tabmenu-item-%s %s'.format(child.name, activeClass);

			ul.appendChild(E('li', { 'class': className }, [
				E('a', { 'href': L.url(url, child.name) }, [ nxMenuTitle(child.title) ] )]));

			if (isActive)
				activeNode = child;
		});

		if (ul.children.length == 0)
			return E([]);

		container.appendChild(ul);
		container.style.display = '';

		if (activeNode)
			this.renderTabMenu(activeNode, url + '/' + activeNode.name, (level || 0) + 1);

		return ul;
	},

	renderWirelessSummary() {
        if (L.env.dispatchpath.join('/') !== 'admin/network/wireless') return;
        var main=document.getElementById('maincontent'),summary=null;
        if (!main) return;
        function mount() {
            var view=main.querySelector('#view');
            if (!view || !view.querySelector('#cbi-wireless-wifi-device')) return false;
            if (!summary) { summary=E('div',{'class':'nx-wifi-summary'}); view.insertBefore(summary,view.firstChild); }
            return true;
        }
        function update() { if(!mount())return Promise.resolve(); return network.getWifiNetworks().then(function(nets){
            var cards=[0,1].map(function(index){
                var items=nets.filter(function(n){return n.getWifiDeviceName() === 'radio'+index;});
                var active=items.filter(function(n){return n.isUp();});
                var primary=active.find(function(n){return n.getMode() === 'sta';})||active[0];
                return E('section',{'class':'nx-card '+(index?'nx-purple':'nx-cyan')},[
                    E('h3',{},index?'5 GHz':'2,4 GHz'),
                    E('img',{'class':'nx-product',src:L.env.media+'/ax50.png',alt:'TP-Link Archer AX50'}),
                    E('div',{'class':'nx-radio-caption'},primary?(primary.getMode()==='sta'?'Połączenie z siecią':'Punkt dostępowy'):'Brak aktywnej sieci'),
                    E('strong',{},primary?primary.getSSID()||'—':'Wyłączone'),
                    E('p',{'class':'nx-good'},primary?'● Aktywne połączenie':'—'),
                    E('p',{'class':'nx-muted'},'Pełna konfiguracja i przyciski edycji znajdują się poniżej.')
                ]);
            }); summary.replaceChildren.apply(summary,cards);
        }).catch(function(){summary.replaceChildren(E('p',{},'Nie udało się odczytać stanu Wi-Fi.'));}); }
        var observer=new MutationObserver(function(){if(mount()){observer.disconnect();update();}});
        observer.observe(main,{childList:true,subtree:true});
        if(mount()){observer.disconnect();update();}
        poll.add(update,15);
    },

    renderMainMenu(tree, url, level) {
		const ul = level ? E('ul', { 'class': 'dropdown-menu' }) : document.querySelector('#topmenu');
		const children = ui.menu.getChildren(tree).filter(child => !(url === 'admin/status' && child.name === 'nexelia_devices'));

		if (children.length == 0 || level > 1)
			return E([]);

		children.forEach(child => {
			const submenu = this.renderMainMenu(child, url + '/' + child.name, (level || 0) + 1);
			const subclass = (!level && submenu.firstElementChild) ? 'dropdown' : '';
			const linkclass = (!level && submenu.firstElementChild) ? 'menu' : '';
			const linkurl = submenu.firstElementChild ? '#' : L.url(url, child.name);

			const li = E('li', { 'class': subclass, 'data-nx-menu': child.name }, [
				E('a', { 'class': linkclass, 'href': linkurl }, [
					child.name === 'status' ? 'Przegląd' : nxMenuTitle(child.title),
				]),
				submenu
			]);

			ul.appendChild(li);
		});

        if (!level) {
            var net=children.find(function(c){return c.name==='network';});
            if(net && net.children && net.children.wireless) {
                ul.appendChild(E('li',{'data-nx-menu':'wireless'},E('a',{href:L.url('admin','network','wireless')},'Wi-Fi')));
                ul.appendChild(E('li',{'data-nx-menu':'nexelia_devices'},E('a',{href:L.url('admin','status','nexelia_devices')},'Urządzenia')));
            }
            var order=['status','network','wireless','nexelia_devices','system','services','vpn','logout'];
            Array.from(ul.children).sort(function(a,b){return order.indexOf(a.getAttribute('data-nx-menu'))-order.indexOf(b.getAttribute('data-nx-menu'));}).forEach(function(li){ul.appendChild(li);});
        }
        ul.style.display = '';
        return ul;
	},

	renderModeMenu(tree) {
		const ul = document.querySelector('#modemenu');
		const children = ui.menu.getChildren(tree);

		children.forEach((child, index) => {
			const isActive = L.env.requestpath.length
				? child.name === L.env.requestpath[0]
				: index === 0;

			ul.appendChild(E('li', { 'class': isActive ? 'active' : '' }, [
				E('a', { 'href': L.url(child.name) }, [ nxMenuTitle(child.title) ])
			]));

			if (isActive)
				this.renderMainMenu(child, child.name);
		});

		if (ul.children.length > 1)
			ul.style.display = '';
	}
});
