// SPDX-License-Identifier: GPL-2.0-only
// Run with Node.js. The optional argument can point to an extracted image root.
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const vm = require('node:vm');
const base = process.argv[2] || path.resolve(__dirname, '../../target/linux/lantiq/xrx500/base-files');
const menu = JSON.parse(fs.readFileSync(path.join(base, 'usr/share/luci/menu.d/luci-nexeliawrt.json')));
assert.deepEqual(Object.keys(menu), ['admin/status/nexeliawrt']);
const entry = menu['admin/status/nexeliawrt'];
assert.deepEqual(entry.depends, {acl: ['luci-mod-status-index']});
assert.deepEqual(entry.action, {type: 'view', path: 'status/nexeliawrt'});
const source = fs.readFileSync(path.join(base, 'www/luci-static/resources/view', entry.action.path + '.js'), 'utf8');
assert.deepEqual([...source.matchAll(/'require ([^']+)'/g)].map(m => m[1]), ['view']);
for (const lang of ['pl', 'pl-PL', 'pl_PL', 'en', 'de', '']) {
  const anchors = [];
  const page = vm.runInNewContext('(function(){' + source + '\n})()', {
    document: { documentElement: { lang } },
    view: { extend: x => x },
    E(tag, props, body) {
      assert.ok(['div', 'h2', 'p', 'a'].includes(tag));
      assert.ok(Object.keys(props).every(k => ['class','href','target','rel','referrerpolicy'].includes(k)));
      if (tag === 'a') anchors.push({ ...props, label:body });
      return { tag, props, body };
    }
  }, { timeout: 1000 });
  for (const action of ['handleSave','handleSaveApply','handleReset']) assert.equal(page[action], null);
  const output = page.render();
  assert.equal(anchors.length, 4);
  assert.deepEqual(anchors.map(a => a.href), [
    'https://github.com/nexelia/NexeliaWRT','https://github.com/nexelia/NexeliaWRT/issues',
    'https://openwrt.org/','https://buycoffee.to/nexelia']);
  for (const link of anchors) {
    assert.equal(link.target, '_blank');
    assert.equal(link.rel, 'noopener noreferrer');
    assert.equal(link.referrerpolicy, 'no-referrer');
  }
  assert.equal(anchors[3].label, lang.startsWith('pl') ? 'Postaw kawę Nexelii' : 'Buy Nexelia a coffee');
  assert.ok(JSON.stringify(output).includes('Archer AX50 v1 EU'));
}
console.log('PASS NexeliaWRT About: menu, ACL, 6 locales, 4 explicit links, no write actions');
