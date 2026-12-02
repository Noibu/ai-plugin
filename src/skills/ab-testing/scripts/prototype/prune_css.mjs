// Prune the theme's CSS with Chromium's CSS coverage (spec 6.3 step 2). Needs Playwright.
// Usage: node prune_css.mjs <prototype-dir> <width> <height>
// Loads built/page.html (the composed static page that links the theme's CSS files) at the
// capture's viewport, scrolls it top to bottom, and writes built/styles.css with only the CSS
// ranges the page used. Without Playwright, use prune_css.py instead.
import { readFileSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
let chromium;
try { ({ chromium } = await import('playwright')); } catch (e) { console.error('Playwright is not installed: use prune_css.py'); process.exit(3); }
const [dir, w = '375', h = '812'] = process.argv.slice(2);
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: +w, height: +h } });
await p.coverage.startCSSCoverage();
await p.goto('file://' + resolve(join(dir, 'built', 'page.html')));
await p.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += innerHeight / 2) { scrollTo(0, y); await new Promise((r) => setTimeout(r, 60)); } });
const cov = await p.coverage.stopCSSCoverage();
let css = '';
for (const e of cov) for (const r of e.ranges) css += e.text.slice(r.start, r.end) + '\n';
writeFileSync(join(dir, 'built', 'styles.css'), css);
console.log('built/styles.css: ' + Math.round(css.length / 1024) + ' KB');
await b.close();
