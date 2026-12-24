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
function waiting(s) { return [ 'checking', 'downloading', 'verifying', 'rechecking', 'installing' ].indexOf(s) >= 0; }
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
                if (last && last.state === 'installing') return;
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
            last = data;
            var state = data.state;
            var hasRelease = /^[0-9a-f]{64}$/.test(data.digest || '') && !!data.version && data.size > 0;
            var content = [
                E('h3', {}, distribution + ' · Archer AX50 v1 EU'),
                E('p', { 'role': 'status', 'aria-live': 'polite', 'class': waiting(state) ? 'spinning' : '', 'id': 'nx-state' }, states[state] || states.error)
            ];
            if (state === 'error') content.push(E('div', { 'class': 'alert-message error' }, errors[data.error] || states.error));
            var rows = [
                row(tr('Zainstalowano', 'Installed'), data.current || '—'),
                row(tr('Kanał', 'Update channel'), distribution + ' · ' + channel),
                row(tr('Serwer', 'Server'), 'git.nexelia.pl')
            ];
            if (hasRelease) {
                rows.push(row(tr('Na serwerze', 'On server'), data.version + ' · ' + displaySize(data.size)));
                rows.push(row('SHA-256', E('code', { 'style': 'white-space:normal;overflow-wrap:anywhere' }, data.digest)));
            }
            content.push(E('div', { 'class': 'table' }, rows));
            if (hasRelease) {
                content.push(E('h4', {}, tr('Co nowego w tej wersji', 'What is new')));
                content.push(E('div', { 'style': 'white-space:pre-wrap;overflow-wrap:anywhere;max-height:24em;overflow:auto' },
                    data.changelog || tr('Brak podpisanego opisu zmian dla tej wersji.', 'No signed release notes for this version.')));
            }
            if (waiting(state) || state === 'ready') {
                var attrs = { max: 100, 'style': 'width:100%;height:1.3em', 'aria-label': tr('Postęp aktualizacji', 'Update progress') };
                if (data.progress >= 0) attrs.value = data.progress;
                content.push(E('progress', attrs));
                content.push(E('p', {}, state === 'downloading' && data.size > 0
                    ? tr('Pobrano ', 'Downloaded ') + displaySize(data.received || 0) + ' / ' + displaySize(data.size)
                    : tr('Postęp orientacyjny według etapów. Zapis i restart mogą potrwać kilka minut.', 'Approximate progress by stage. Writing and rebooting may take several minutes.')));
            }
            var buttons = [];
            if (writable && !waiting(state)) {
                if (state === 'available' && hasRelease) {
                    buttons.push(action(tr('Pobierz', 'Download'), 'cbi-button-neutral', function() { return send('download', data.digest); }));
                    buttons.push(action(tr('Pobierz i zaktualizuj', 'Download and update'), 'cbi-button-action important', function() { confirmUpdate(data, true); }));
                }
                else if (state === 'ready' && hasRelease)
                    buttons.push(action(tr('Zainstaluj aktualizację', 'Install update'), 'cbi-button-action important', function() { confirmUpdate(data); }));
                if (state === 'ready')
                    buttons.push(action(tr('Usuń pobrany obraz', 'Discard download'), 'cbi-button-neutral', function() { return send('discard'); }));
                if (data.error !== 'device' && data.error !== 'version')
                    buttons.push(action(tr('Sprawdź aktualizacje', 'Check for updates'), buttons.length ? 'cbi-button-neutral' : 'cbi-button-action', function() { return send('check'); }));
            }
            if (buttons.length) content.push(E('div', { 'class': 'right', 'style': 'display:flex;flex-wrap:wrap;justify-content:flex-end;gap:.6em;margin-top:1em' }, buttons));
            if (!writable)
                content.push(E('p', {}, tr('Do instalacji potrzebne są uprawnienia administratora.', 'Administrator privileges are required.')));
            if (!['installing','rechecking'].includes(state))
                content.push(E('p', {}, [ E('a', { 'href': L.url('admin','system','flash') }, tr('Wykonaj kopię ustawień', 'Back up settings')) ]));
            body.replaceChildren.apply(body, content);
            if (state === 'installing' && !reconnecting) {
                reconnecting = true;
                window.setTimeout(function() {
                    if (last.state === 'installing') ui.awaitReconnect(window.location.host);
                }, 30000);
            }
        }
        draw(initial);
        poll.add(function() {
            if (last && waiting(last.state) && !busy) return send('status');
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
