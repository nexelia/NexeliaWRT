// SPDX-License-Identifier: GPL-2.0-only
// Usage and optional local fixtures are documented in FIRST-INSTALL.md.
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const {pathToFileURL} = require('node:url');
const {createHash, webcrypto} = require('node:crypto');
const {chromium} = require('playwright');

async function checkRelease(source) {
    // Test the published evidence even on systems without a firmware image.
    const release = JSON.parse(source.match(/const release = (\{[\s\S]*?\n    \});/)[1]);
    const key = Buffer.from(release.key, 'base64');
    const sig = Buffer.from(release.signature, 'base64');
    const manifest = Buffer.from(release.checksums, 'utf8');
    assert.equal(key.length, 42);
    assert.equal(sig.length, 74);
    assert.equal(key.subarray(0, 10).toString('hex'), '4564cccb68627c66a05a');
    assert.deepEqual(key.subarray(0, 10), sig.subarray(0, 10));
    assert.equal(createHash('sha256').update(manifest).digest('hex'),
                 '962dfb5a17d8f89df9e07e365a0a45a97649388556c48e5086d4243105fd722e');
    assert.equal(manifest.toString().split('\n').filter(line => line.endsWith('-sysupgrade.bin')).length, 1);
    const pub = await webcrypto.subtle.importKey('raw', key.subarray(10), 'Ed25519', false, ['verify']);
    assert.equal(await webcrypto.subtle.verify('Ed25519', pub, sig.subarray(10), manifest), true);
    assert.equal(await webcrypto.subtle.verify('Ed25519', pub, sig.subarray(10), Buffer.from('wrong list')), false);
    console.log('PASS published SHA256SUMS + Ed25519, rejection of unrelated list');
}

async function run(browser) {
    const file = path.resolve(__dirname, '../ax50-check.html');
    const pageUrl = pathToFileURL(file).href;
    const source = fs.readFileSync(file, 'utf8');
    const parts = [...source.matchAll(/<script>([\s\S]*?)<\/script>/g)];
    assert.equal(parts.length, 1);
    await checkRelease(parts[0][1]);
    const sha = createHash('sha256').update(parts[0][1]).digest('base64');
    assert.ok(source.includes("script-src 'sha256-" + sha + "'"));
    assert.ok(source.includes("connect-src 'none'") && source.includes("form-action 'none'"));
    const context = await browser.newContext({offline: true, viewport: {width: 1220, height: 980}});
    const requests = [], errors = [];
    await context.route('**/*', route => {
        if (route.request().url() === pageUrl) return route.continue();
        requests.push(route.request().url());
        return route.abort();
    });
    const page = await context.newPage();
    page.setDefaultTimeout(7500);
    page.on('pageerror', err => errors.push(err.message));
    page.on('console', msg => { if (msg.type() === 'error') errors.push(msg.text()); });
    await page.goto(pageUrl);
    const loc = id => page.locator('#' + id);
    const panel = value => page.locator('input[value="' + value + '"]').check();
    const status = async (severity, expected) => {
        await page.waitForFunction(() => document.getElementById('verdict').dataset.state !== 'caution');
        assert.equal(await loc('verdict').getAttribute('data-state'), severity);
        assert.match(await loc('result').innerText(), expected);
    };
    const choose = async data => {
        await loc('image').setInputFiles(data);
        await page.waitForFunction(() => document.getElementById('verdict').dataset.state !== 'caution');
    };
    const layout = async () => {
        assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth));
    };
    const shot = async name => {
        if (process.env.SHOTS) await page.screenshot({path: path.join(process.env.SHOTS, name + '.png'), fullPage: true});
    };
    assert.ok(await page.evaluate(() => document.images[0].naturalWidth > 100 && !navigator.onLine));
    await status('stop', /panel TP-Link/);
    await layout();
    await shot('start');
    assert.equal(await loc('origin').textContent(), 'Start z B');
    assert.equal(await loc('destination').textContent(), 'Zapis do A');
    await panel('unknown');
    await status('stop', /potwierdź wersję/);
    assert.ok(await loc('direction').isHidden());
    await panel('compat');
    await status('stop', /Wybierz obraz/);
    assert.equal(await loc('origin').textContent(), 'Start z A');
    assert.equal(await loc('destination').textContent(), 'Zapis do A');
    assert.match(await loc('bankHelp').innerText(), /Bank B pozostał bez zmian/);
    const fake = {name: 'AX50-v1-intel-mips-7.3.7-rc5-sysupgrade.bin', mimeType: 'application/octet-stream',
        buffer: Buffer.alloc(10005314)};
    await choose(fake);
    await status('stop', /Nie rozpoznaję/);
    assert.equal(await loc('hash').innerText(), createHash('sha256').update(fake.buffer).digest('hex'));
    await choose({...fake, name: '<img src=x onerror=alert(1)>\u202e', buffer: Buffer.alloc(0)});
    await status('stop', /Nie rozpoznaję/);
    assert.equal(await loc('fileName').textContent(), '<img src=x onerror=alert(1)>');
    assert.equal(await loc('fileInfo').locator('img').count(), 0);
    await page.evaluate(() => {
        const d = new DataTransfer();
        d.items.add(new File(['first'], 'first.bin'));
        d.items.add(new File(['second'], 'second.bin'));
        document.getElementById('drop').dispatchEvent(new DragEvent('drop', {dataTransfer: d, bubbles: true}));
    });
    await status('stop', /jeden plik/);
    assert.equal(await loc('hash').textContent(), '');
    await page.evaluate(() => {
        const d = new DataTransfer();
        const file = new File(['x'], 'large.bin');
        Object.defineProperty(file, 'size', {value: 64 * 1024 * 1024 + 1});
        d.items.add(file);
        document.getElementById('drop').dispatchEvent(new DragEvent('drop', {dataTransfer: d, bubbles: true}));
    });
    await status('stop', /64 MiB/);
    await loc('clear').click();
    assert.equal(await loc('fileInfo').isHidden(), true);
    await status('stop', /Wybierz obraz/);
    assert.ok(await loc('image').evaluate(el => el === document.activeElement));
    await page.evaluate(() => {
        const actualRead = File.prototype.arrayBuffer;
        File.prototype.arrayBuffer = async function() {
            if (this.name === 'stale') await new Promise(resolve => { window.completeRead = resolve; });
            if (this.name === 'failed') throw new Error();
            return actualRead.call(this);
        };
    });
    await loc('image').setInputFiles({...fake, name: 'stale', buffer: Buffer.from('old')});
    await loc('clear').click();
    await page.evaluate(() => window.completeRead());
    await status('stop', /Wybierz obraz/);
    await choose({...fake, name: 'failed', buffer: Buffer.from('error')});
    await status('stop', /Nie udało/);
    await loc('clear').click();
    let cases = 0;
    for (const [key, title] of [
        ['VENDOR_ZIP', /oprogramowanie TP-Link/], ['VENDOR_BIN', /oprogramowanie TP-Link/],
        ['RAM_618', /Tylko do uruchomienia/], ['RAM_737', /Tylko do uruchomienia/],
        ['RAM_PR', /Tylko do uruchomienia/],
        ['UNLISTED', /Nie rozpoznaję/], ['RC5', /odpowiada wydaniu RC5/]
    ]) {
        const candidate = process.env[key];
        if (!candidate) continue;
        cases++;
        await panel('compat');
        await choose(candidate);
        await status(key === 'RC5' ? 'check' : 'stop', title);
        assert.equal(await loc('hash').textContent(), createHash('sha256').update(fs.readFileSync(candidate)).digest('hex'));
        await layout();
        if (key === 'RC5') {
            assert.match(await loc('reason').innerText(), /Odznaczenie.*usuwa konfigurację/);
            assert.match(await loc('next').innerText(), /poza routerem/);
            assert.match(await loc('signature').innerText(), /Podpis listy SHA256SUMS potwierdzony.*cccb68627c66a05a/);
            await shot('compatible');
            for (const width of [320, 375, 750, 760, 940]) {
                await page.setViewportSize({width, height: 900});
                await layout();
            }
            await page.setViewportSize({width: 1220, height: 980});
            await loc('lang').selectOption('en');
            await status('check', /matches the RC5/);
            assert.match(await loc('signature').innerText(), /SHA256SUMS signature verified/);
            assert.match(await loc('reason').innerText(), /Clearing.*erases your configuration/);
            assert.match(await loc('next').innerText(), /off the router/);
            await panel('unknown');
            await status('stop', /Confirm router/);
            await panel('factory');
            await status('stop', /Do not upload/);
            assert.equal(await loc('origin').textContent(), 'Boot from B');
            assert.equal(await loc('destination').textContent(), 'Write to A');
            await loc('lang').selectOption('pl');
            await status('stop', /panel TP-Link/);
            await shot('factory');
            assert.match(await loc('signature').innerText(), /cccb68627c66a05a/);
            await panel('compat');
            // Test only failure and cancellation paths. Never replace a negative
            // verification result with a positive one.
            await page.evaluate(() => {
                const verify = crypto.subtle.verify.bind(crypto.subtle);
                window.resetVerification = () => { delete crypto.subtle.verify; };
                crypto.subtle.verify = async () => { throw new DOMException('Unavailable', 'NotSupportedError'); };
                window.delayVerification = () => {
                    crypto.subtle.verify = async (...args) => {
                        await new Promise(resolve => { window.finishVerification = resolve; });
                        return verify(...args);
                    };
                };
            });
            await choose(candidate);
            await status('stop', /Brak obsługi podpisu/);
            assert.equal(await loc('signature').isHidden(), true);
            await loc('lang').selectOption('en');
            await status('stop', /Ed25519 is unavailable/);
            await page.evaluate(() => { crypto.subtle.verify = async () => false; });
            await choose(candidate);
            await status('stop', /Signed RC5 list not confirmed/);
            assert.equal(await loc('signature').textContent(), '');
            await loc('lang').selectOption('pl');
            await status('stop', /Nie potwierdzono/);
            await page.evaluate(() => window.delayVerification());
            await loc('image').setInputFiles(candidate);
            await page.waitForFunction(() => typeof window.finishVerification === 'function');
            await loc('clear').click();
            await page.evaluate(() => { window.finishVerification(); window.resetVerification(); });
            await status('stop', /Wybierz obraz/);
            assert.equal(await loc('signature').textContent(), '');
            await choose(candidate);
            await status('check', /odpowiada wydaniu RC5/);
            await panel('factory');
            await status('stop', /panel TP-Link/);
            const buffer = fs.readFileSync(candidate);
            buffer[buffer.length - 1] ^= 1;
            await panel('compat');
            await choose({...fake, buffer});
            await status('stop', /Nie rozpoznaję/);
            assert.equal(await loc('signature').isHidden(), true);
            await choose({...fake, name: 'renamed', buffer: fs.readFileSync(candidate)});
            await status('check', /odpowiada wydaniu RC5/);
            await panel('factory');
        } else {
            assert.equal(await loc('signature').isHidden(), true);
            if (key.startsWith('RAM_')) {
                assert.match(await loc('reason').innerText(), /odrzuciły ten obraz RAM/);
                await loc('lang').selectOption('en');
                await status('stop', /RAM boot only/);
                assert.match(await loc('reason').innerText(), /rejected this RAM image/);
                if (key === 'RAM_PR') {
                    assert.match(await loc('fileResult').innerText(), /OpenWrt PR #27455 .*722af18/);
                    assert.match(await loc('reason').innerText(), /local build/);
                    assert.match(await loc('next').innerText(), /either bank/);
                    await choose({...fake, name: 'sysupgrade.bin', buffer: fs.readFileSync(candidate)});
                    await status('stop', /RAM boot only/);
                    await shot('openwrt-ram');
                }
                await loc('lang').selectOption('pl');
            }
            if (key === 'RAM_PR') {
                assert.match(await loc('reason').innerText(), /lokalna kompilacja/);
                assert.match(await loc('next').innerText(), /żadnym banku/);
            }
            for (const version of ['unknown', 'factory']) {
                await panel(version);
                await status('stop', title);
            }
        }
        console.log('PASS', key);
    }
    await choose({...fake, name: 'reallylong'.repeat(18), buffer: Buffer.from('tiny')});
    await page.locator('summary').click();
    for (const lang of ['en', 'pl']) {
        await loc('lang').selectOption(lang);
        assert.equal(await page.locator('html').getAttribute('lang'), lang);
        for (const width of [320, 360, 750, 768, 1024]) {
            await page.setViewportSize({width, height: 800});
            await layout();
        }
    }
    await loc('clear').click();
    await panel('factory');
    await page.setViewportSize({width: 360, height: 780});
    await shot('mobile');
    assert.deepEqual(errors, []);
    assert.deepEqual(requests, []);
    await context.close();
    console.log('PASS offline, safety, race, language, layout, no outbound requests. Local fixtures:', cases);
}
(async () => {
    const browser = await chromium.launch({executablePath: process.env.CHROMIUM || undefined});
    try { await run(browser); } finally { await browser.close(); }
})().catch(err => { console.error(err); process.exitCode = 1; });
