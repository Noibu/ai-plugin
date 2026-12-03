// Page tests for a built prototype. Needs Playwright (npm i playwright; npx playwright install chromium).
// Usage: node tests/ab-testing/test_prototype.mjs <prototype-dir>/index.html
// Checks at 1280x900 and 390x844: no page errors, no horizontal overflow, the version switch works,
// each sticky bar shows per its trigger (at load / past the button / back at the top) and is inert
// when hidden, the bar's button adds through the page's button, no request leaves the page after
// load except fonts, and no owner-only text (no instruction to type in chat, no draft id, no path).
// Writes shot-desktop.png and shot-mobile.png next to the page.
import { resolve, dirname, join } from 'node:path';
let chromium;
try { ({ chromium } = await import('playwright')); } catch (e) { console.error('Playwright is not installed'); process.exit(3); }
const file = resolve(process.argv[2]);
const b = await chromium.launch();
const fails = [];
const ok = (c, m) => { if (!c) fails.push(m); };
for (const [name, vp] of [['desktop', { width: 1280, height: 900 }], ['mobile', { width: 390, height: 844 }]]) {
  const p = await b.newPage({ viewport: vp });
  const reqs = [];
  p.on('pageerror', (e) => fails.push(name + ' pageerror: ' + e.message));
  p.on('console', (m) => { if (m.type() === 'error' && !/fonts\.g/.test(m.text())) fails.push(name + ' console: ' + m.text()); });
  await p.goto('file://' + file);
  await p.waitForTimeout(400);
  p.on('request', (r) => { if (!/^data:|fonts\.(googleapis|gstatic)/.test(r.url())) reqs.push(r.url()); });
  ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), name + ': horizontal overflow');
  const text = await p.evaluate(() => document.body.innerText);
  ok(!/type (it )?in (the )?chat|tell me in chat|\/Users\/|\/home\/|draft id/i.test(text), name + ': owner-only text on the page');
  ok(/This is a prototype\. Nothing here is live on your store\./.test(text), name + ': the not-live line is missing');
  ok(!(await p.$('.topbar, .logo')), name + ': the Noibu header is back; the page starts with the not-live line');
  ok(!(await p.$('.pill, #stats, .callout, #hist-wrap, .kpis')), name + ': a removed panel is back (pills, counters, feedback note, design history or the fact tiles under the title)');
  ok(!/About this test|What to change/i.test(text), name + ': the "About this test" or "What to change" heading is back');
  ok(/^(Why this test|Where this test came from)$/.test(await p.$eval('#why-h', (e) => e.textContent)) && (await p.$eval('#why', (e) => e.textContent.trim().length)) > 0, name + ': the why section has no heading or no text');
  const modes = await p.$$eval('.mode', (els) => els.map((e) => e.dataset.mode));
  ok(modes[0] === 'A', name + ': first version is not Original');
  for (const m of modes) {
    await p.click(`.mode[data-mode="${m}"]`);
    await p.evaluate(() => document.getElementById('screen') && document.getElementById('screen').scrollTo(0, 0));
    await p.waitForTimeout(350);
    const bars = await p.$$eval(`.bar`, (els) => els.map((e) => ({ v: e.dataset.version, t: e.dataset.trigger, on: e.classList.contains('on'), inert: e.inert })));
    for (const bar of bars) {
      if (bar.v !== m) ok(!bar.on, `${name}: bar of ${bar.v} visible in ${m}`);
      if (bar.v === m && bar.t === 'from-load') ok(bar.on, `${name}: from-load bar hidden at load in ${m}`);
      if (bar.v === m && bar.t === 'after-buybox') ok(!bar.on, `${name}: after-buybox bar visible at top in ${m}`);
      ok(bar.on || bar.inert, `${name}: hidden bar not inert`);
    }
    if (bars.some((x) => x.v === m && x.t === 'after-buybox') && await p.$('#jump')) {
      await p.click('#jump'); await p.waitForTimeout(900);
      ok(await p.$eval(`.bar[data-version="${m}"]`, (e) => e.classList.contains('on')), `${name}: bar not shown past the button in ${m}`);
      const before = await p.evaluate(() => window.NB.cart());
      await p.click(`.bar[data-version="${m}"] .bar-atc`);
      ok(await p.evaluate(() => window.NB.cart()) === before + 1, `${name}: bar add did not count in ${m}`);
      await p.click('#top-btn'); await p.waitForTimeout(900);
      ok(!(await p.$eval(`.bar[data-version="${m}"]`, (e) => e.classList.contains('on'))), `${name}: bar still shown back at top in ${m}`);
    }
  }
  ok(reqs.length === 0, `${name}: requests left the page: ${reqs.slice(0, 3).join(', ')}`);
  await p.screenshot({ path: join(dirname(file), `shot-${name}.png`), fullPage: true });
  await p.close();
}
await b.close();
console.log(fails.length ? 'FAIL\n' + fails.join('\n') : 'all prototype page checks passed');
process.exit(fails.length ? 1 : 0);
