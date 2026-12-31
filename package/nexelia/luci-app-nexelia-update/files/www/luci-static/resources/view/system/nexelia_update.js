// SPDX-License-Identifier: GPL-2.0-only
'use strict';
'require view';
'require rpc';
'require ui';
'require poll';

var pl = /^pl\b/i.test(document.documentElement.lang);
function tr(polish, english) { return pl ? polish : english; }
var distribution = 'Nexelia WRT';
var channel = 'Intel-MIPS';
var api = {};
[ 'status', 'check', 'download', 'upgrade', 'install', 'discard' ].forEach(function(method) {
    api[method] = rpc.declare({
        object: 'nexelia.update', method: method,
        params: method === 'install' || method === 'download' || method === 'upgrade' ? [ 'digest' ] : [],
        expect: { '': {} }
    });
});
var states = {
    idle: tr('Sprawdź, czy jest dostępne nowe wydanie.', 'Check whether a new release is available.'),
    checking: tr('Pobieram podpisany wykaz wydania…', 'Fetching the signed release information…'),
    current: tr('Masz najnowszą wersję w tym kanale.', 'Your firmware is up to date for this channel.'),
    ahead: tr('Zainstalowana wersja jest nowsza od wersji na serwerze.', 'The installed version is newer than the server release.'),
    available: tr('Dostępna jest nowa wersja.', 'A new version is available.'),
    downloading: tr('Pobieram obraz do pamięci tymczasowej…', 'Downloading the image to temporary storage…'),
    verifying: tr('Sprawdzam rozmiar, sumę SHA-256, podpis i zgodność z routerem…', 'Checking size, SHA-256, signature and device compatibility…'),
    ready: tr('Obraz przeszedł weryfikację. Możesz go teraz zainstalować.', 'The image has been verified. You can install it now.'),
    rechecking: tr('Ponownie sprawdzam wybrany plik przed zapisem…', 'Rechecking the selected file before installation…'),
    installing: tr('Trwa aktualizacja. Nie odłączaj zasilania. Po restarcie panel połączy się ponownie.', 'Installing. Keep the router powered on. The web interface will reconnect after restart.'),
    restarting: tr('Oczekiwanie na ponowne połączenie z routerem…', 'Waiting for the router to reconnect…'),
    complete: tr('Router uruchomił oczekiwane wydanie.', 'The router is running the expected release.'),
    error: tr('Aktualizacja zatrzymana.', 'Update stopped.')
};
var errors = {
    device: tr('Wymagany jest Archer AX50 v1 EU z rozpoznanym bankiem A lub B.', 'Requires an Archer AX50 v1 EU running from a recognized bank A or B.'),
    version: tr('Nie rozpoznano numeru zainstalowanego wydania.', 'Unknown installed release number.'),
    network: tr('Nie udało się pobrać pliku. Sprawdź internet, DNS i datę na routerze.', 'Download failed. Check connectivity, DNS and the router clock.'),
    signature: tr('Nie potwierdzono podpisu lub zgodności kanału wydania.', 'Release signature or channel verification failed.'),
    space: tr('Za mało wolnej pamięci tymczasowej. Zwolnij pamięć i spróbuj ponownie.', 'Insufficient temporary storage. Free some memory and retry.'),
    storage: tr('Brak dostępu do prywatnego katalogu pobierania.', 'The private download directory is unavailable.'),
    stale: tr('Wybór stracił ważność. Sprawdź dostępne wersje ponownie.', 'Selection expired. Check for updates again.'),
    size: tr('Rozmiar pliku nie zgadza się z wykazem.', 'Unexpected download size.'),
    checksum: tr('Suma SHA-256 pobranego pliku jest nieprawidłowa.', 'The downloaded file failed SHA-256 verification.'),
    metadata: tr('Obraz nie pasuje do wydania, platformy lub urządzenia.', 'The release, target or device does not match.'),
    validation: tr('Router odrzucił podpis, układ pamięci albo zgodność ustawień.', 'The router rejected the signature, flash layout or configuration compatibility.'),
    install: tr('System nie rozpoczął instalacji. Sprawdź dziennik systemowy.', 'The upgrade did not start. Check the system log.'),
    interrupted: tr('Poprzednia operacja została przerwana. Sprawdź wersje ponownie.', 'The previous operation was interrupted. Check again.')
};
function waiting(s) { return [ 'checking', 'downloading', 'verifying', 'rechecking', 'installing', 'restarting' ].indexOf(s) >= 0; }
function row(name, value) {
    return E('div', { 'class': 'tr' }, [
        E('div', { 'class': 'td left', 'style': 'width:38%' }, name),
        E('div', { 'class': 'td left', 'style': 'overflow-wrap:anywhere' }, value)
    ]);
}
function action(text, style, handler) {
    return E('button', { 'class': 'btn cbi-button ' + style, 'type': 'button', 'click': handler }, text);
}
function displaySize(n) { return (n / 1048576).toFixed(2).replace('.', pl ? ',' : '.') + ' MiB'; }
return view.extend({
    load: function() { return api.status(); },
    render: function(initial) {
        var writable = !!L.hasViewPermission();
        var body = E('div', { 'class': 'cbi-section', 'id': 'nx-updater' });
        var busy = false, last = null, reconnecting = false;
        // Keep the release header mounted across RPC responses. Replacing the
        // whole card invalidates every painted region and resets open details.
        var badge = E('span', {'class':'nx-release-badge'});
        var releaseTitle = E('h3');
        var installed = E('p');
        var releaseSize = E('strong', {'class':'nx-release-size'});
        var heading = E('div', {'class':'nx-release-heading'}, [
            E('span', {'class':'nx-release-symbol','aria-hidden':'true'}, [E('img', {src:L.env.media+'/icons/update.svg',alt:''})]),
            E('div', {}, [badge, releaseTitle, installed]), releaseSize
        ]);
        var statusLine = E('p', {'role':'status','aria-live':'polite','id':'nx-state'});
        var errorSlot = E('div'), notesSlot = E('div'), actionsSlot = E('div');
        var progressSlot = E('div'), detailsSlot = E('div'), notesKey = null;
        body.replaceChildren(heading, statusLine, errorSlot, notesSlot, actionsSlot, progressSlot, detailsSlot);
        function text(node, value) {
            if (node.textContent !== value) node.replaceChildren(value);
        }
        function error() {
            ui.addNotification(null, E('p', {}, tr('Panel nie otrzymał odpowiedzi routera.', 'The router did not respond.')), 'danger');
        }
        function send(method, digest) {
            if (busy || (method !== 'status' && !writable)) return Promise.resolve();
            busy = true;
            body.querySelectorAll('button').forEach(function(b) { b.disabled = true; });
            return api[method](digest).then(function(info) {
                if (!info || !Object.prototype.hasOwnProperty.call(states, info.state)) throw Error('RPC');
                draw(info);
            }).catch(function() {
                if (last && ['installing','restarting'].indexOf(last.state) >= 0) return;
                if (last) draw(last);
                error();
            }).finally(function() { busy = false; });
        }
        function confirmUpdate(data, downloadFirst) {
            var yes = action(downloadFirst ? tr('Pobierz i zaktualizuj', 'Download and update') : tr('Zainstaluj i uruchom ponownie', 'Install and reboot'), 'cbi-button-negative important', function() {
                if (yes.disabled || busy) return;
                yes.disabled = true;
                ui.hideModal();
                return send(downloadFirst ? 'upgrade' : 'install', data.digest);
            });
            yes.disabled = true;
            var ack = E('input', { 'type': 'checkbox', 'id': 'nx-ack', 'change': function() { yes.disabled = !ack.checked; } });
            ui.showModal(tr('Potwierdź aktualizację', 'Confirm update'), [
                E('p', {}, [ E('strong', {}, distribution + ' ' + data.version), ' · ' + displaySize(data.size) ]),
                E('p', {}, tr('Router zachowa ustawienia i zaktualizuje bieżący bank. Pakiety doinstalowane ręcznie mogą wymagać ponownej instalacji. Drugi bank pozostanie bez zmian.', 'The router will keep settings and update the running bank. Manually installed packages may need to be reinstalled. The other bank will be left intact.')),
                E('p', {}, tr('Na kilka minut utracisz połączenie z routerem. Przed rozpoczęciem pobierz kopię konfiguracji. Nie odłączaj zasilania podczas zapisu.', 'Expect a temporary loss of connectivity. Back up your configuration first. Do not disconnect power while the firmware is being written.')),
                E('label', {}, [ ack, ' ', tr('Potwierdzam instalację i restart routera.', 'I confirm installation and restart.') ]),
                E('div', { 'class': 'right', 'style': 'margin-top:1.4em' }, [ action(tr('Anuluj', 'Cancel'), 'cbi-button-neutral', ui.hideModal), ' ', yes ])
            ]);
        }
        function draw(data) {
            if (waiting(data.state) && last && !data.digest) {
                data = Object.assign({}, data, {version:last.version, digest:last.digest, size:last.size, changelog:last.changelog});
            }
            last = data;
            var state = data.state;
            var hasRelease = /^[0-9a-f]{64}$/.test(data.digest || '') && !!data.version && data.size > 0;
            var content = [], nextNotes = [];
            var title = hasRelease ? distribution + ' ' + data.version : distribution;
            text(badge, state === 'current' ? tr('Aktualna wersja','Up to date') : tr('Aktualizacje systemu','System updates'));
            text(releaseTitle, title);
            text(installed, tr('Zainstalowano ', 'Installed ') + (data.current || '—'));
            text(releaseSize, hasRelease ? displaySize(data.size) : '');
            text(statusLine, states[state] || states.error);
            errorSlot.replaceChildren.apply(errorSlot, state === 'error' ? [E('div', {'class':'alert-message error'}, errors[data.error] || states.error)] : []);
            if (hasRelease) {
                var notes = data.changelog || tr('Brak podpisanego opisu zmian dla tej wersji.', 'No signed release notes for this version.');
                var bullets = notes.split('\n').filter(function(line) { return /^[•*−-]\s/.test(line.trim()); }).slice(0, 4);
                if (!bullets.length) bullets = notes.split('\n').filter(function(line) { return line.trim(); }).slice(0, 4);
                nextNotes.push(E('section', {'class':'nx-release-notes'}, [
                    E('h4', {}, tr('Co nowego', 'What is new')),
                    E('ul', {}, bullets.map(function(line) { return E('li', {}, line.replace(/^\s*[•*−-]\s*/, '')); })),
                    E('details', {}, [E('summary', {}, tr('Pełna lista zmian', 'Full release notes')), E('div', {'class':'nx-full-notes'}, notes)])
                ]));
            }
            var buttons = [];
            if (writable && data.error !== 'device' && data.error !== 'version') {
                buttons.push(action(tr('Sprawdź aktualizacje', 'Check for updates'), 'cbi-button-neutral', function() { return send('check'); }));
                if (hasRelease && ['available','downloading','verifying','rechecking','installing'].indexOf(state) >= 0) {
                    buttons.push(action(tr('Pobierz', 'Download'), 'cbi-button-neutral', function() { return send('download', data.digest); }));
                    buttons.push(action(tr('Pobierz i zaktualizuj', 'Download and update'), 'cbi-button-action important', function() { confirmUpdate(data, true); }));
                }
                if (state === 'ready' && hasRelease) {
                    buttons.push(action(tr('Usuń pobrany obraz', 'Discard download'), 'cbi-button-neutral', function() { return send('discard'); }));
                    buttons.push(action(tr('Zainstaluj aktualizację', 'Install update'), 'cbi-button-action important', function() { confirmUpdate(data); }));
                }
                buttons.forEach(function(button) { button.disabled = waiting(state); });
            }
            actionsSlot.replaceChildren.apply(actionsSlot, buttons.length ? [E('div', {'class':'nx-update-actions'}, buttons)] : []);
            var nextProgress = [];
            if (waiting(state) || state === 'ready' || state === 'complete') {
                var stage = state === 'downloading' ? 0 : ['verifying','rechecking','ready'].indexOf(state) >= 0 ? 1 : state === 'installing' ? 2 : state === 'restarting' ? 3 : state === 'complete' ? 4 : -1;
                var labels = [tr('Pobieranie','Download'), tr('Weryfikacja','Verification'), tr('Instalacja','Installation'), tr('Restart','Restart')];
                var downloaded = Math.max(0, Math.min(data.size || 0, data.received || 0));
                var percent = data.size > 0 ? Math.floor(downloaded * 100 / data.size) : 0;
                var attrs = {max:100, 'class':'nx-update-progress', 'aria-label':tr('Postęp bieżącego etapu','Current stage progress')};
                if (state === 'downloading') attrs.value = percent;
                if (state === 'ready' || state === 'complete') attrs.value = 100;
                var caption = state === 'complete' ? tr('Aktualizacja zakończona','Update complete') : state === 'restarting' ? tr('Oczekiwanie na router','Waiting for router') : state === 'ready' ? tr('Obraz zweryfikowany', 'Image verified') : state === 'checking' ? tr('Sprawdzanie aktualizacji','Checking for updates') : labels[Math.max(0,stage)];
                nextProgress.push(E('section', {'class':'nx-progress-card'}, [
                    E('div', {'class':'nx-progress-heading'}, [E('strong', {}, [E('img', {'class':'nx-icon',src:L.env.media+'/icons/update.svg',alt:''}),caption]), E('span', {}, state === 'downloading' ? displaySize(downloaded) + ' / ' + displaySize(data.size) + ' · ' + percent + '%' : state === 'ready' ? tr('Gotowy do instalacji','Ready to install') : state === 'complete' ? data.current : tr('W toku…','In progress…'))]),
                    E('progress', attrs),
                    E('ol', {'class':'nx-update-steps'}, labels.map(function(label,index) {
                        var done = index < stage || (state === 'ready' && index === 1);
                        return E('li', {'class':done ? 'nx-step-done' : index === stage ? 'nx-step-active' : '', 'aria-current':index === stage ? 'step' : null}, [E('span', {'class':'nx-step-circle','aria-hidden':'true'}, done ? '✓' : ''), E('span', {}, label)]);
                    })),
                    E('p', {'class':'nx-progress-note'}, tr('Pasek dotyczy bieżącego etapu. Router nie podaje procentu zapisu pamięci ani restartu.', 'The bar describes the current stage. The router does not report a percentage for flash writes or restart.'))
                ]));
            }
            var rows = [row(tr('Kanał','Update channel'),distribution + ' · ' + channel),row(tr('Serwer','Server'),'git.nexelia.pl')];
            if (hasRelease) rows.push(row('SHA-256', E('code', {'style':'overflow-wrap:anywhere;white-space:normal'}, data.digest)));
            content.push(E('details', {'class':'nx-update-details'}, [E('summary', {}, tr('Szczegóły wydania','Release details')), E('div', {'class':'table'}, rows)]));
            if (!writable) content.push(E('p', {}, tr('Do instalacji potrzebne są uprawnienia administratora.', 'Administrator privileges are required.')));
            // Notes do not change between progress polls. Retain the mounted
            // section so expanded release notes and its heading stay visible.
            var key = hasRelease ? data.digest + '\n' + (data.changelog || '') : '';
            if (key !== notesKey) {
                notesSlot.replaceChildren.apply(notesSlot, nextNotes);
                notesKey = key;
            }
            progressSlot.replaceChildren.apply(progressSlot, nextProgress);
            detailsSlot.replaceChildren.apply(detailsSlot, content);
            if (state === 'installing' && !reconnecting) {
                reconnecting = true;
                try { window.sessionStorage.setItem('nx-update-pending', JSON.stringify({version:data.version, time:Date.now()})); } catch (_) {}
                window.setTimeout(function() {
                    if (last.state === 'installing') {
                        draw(Object.assign({}, last, {state:'restarting'}));
                        ui.awaitReconnect(window.location.host);
                    }
                }, 30000);
            }
        }
        try {
            var pending = JSON.parse(window.sessionStorage.getItem('nx-update-pending') || 'null');
            if (pending && Date.now() - pending.time < 1800000 && pending.version === initial.current) {
                initial = Object.assign({}, initial, {state:'complete'});
                window.sessionStorage.removeItem('nx-update-pending');
            }
        } catch (_) {}
        draw(initial);
        poll.add(function() {
            if (last && last.state !== 'restarting' && waiting(last.state) && !busy) return send('status');
        }, 2);
        return E('div', {}, [
            E('h2', {}, tr('Aktualizacje Nexelia WRT', 'Nexelia WRT updates')),
            E('div', { 'class': 'cbi-map-descr' }, tr('Wydania przygotowuje i podpisuje Nexelia. Router niczego nie zainstaluje bez Twojego potwierdzenia.', 'Nexelia builds and signs these releases. The router only installs updates after your confirmation.')),
            E('div', {'class':'nx-update-layout'}, [body, E('aside', {'class':'nx-card nx-update-aside'}, [
                E('img', {'class':'nx-product',src:L.env.media+'/ax50.png',alt:'TP-Link Archer AX50'}),
                E('h3',{},tr('Twoje ustawienia zostaną zachowane', 'Your settings will be kept')),
                E('p',{},tr('Aktualizacja zapisuje bieżący bank. Drugi bank pozostaje bez zmian.', 'The update writes the running bank and leaves the other bank intact.')),
                E('a', {'class':'btn',href:L.url('admin','system','flash')},tr('Wykonaj kopię ustawień', 'Back up settings')),
                E('p',{},tr('Nie odłączaj zasilania podczas zapisu i restartu.', 'Keep power connected while writing and rebooting.'))
            ])])
        ]);
    },
    handleSaveApply: null, handleSave: null, handleReset: null
});
