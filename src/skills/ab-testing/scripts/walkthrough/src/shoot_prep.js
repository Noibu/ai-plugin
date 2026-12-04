// STAGE shoot_prep — get the page ready for scroll-and-shoot (references/prototype/capture.md).
// Run after capture_blocks.js, before the first screenshot. Hides every fixed or sticky overlay
// except the site header (chat bubbles, consent leftovers, native sticky bars, Shopify's preview
// toolbar) with one style tag, using visibility so the layout and the recorded coordinates do not
// move, and scrolls to the top. Returns {docHeight, viewport, headerSelector, positions}: the
// scroll positions to shoot (step viewport height minus 16) after shoot_header.js hides the header.
scrollTo({ top: 0, behavior: 'instant' });
const hdr = [q('header'), q('[role="banner"]'), q('sticky-header'), q('#shopify-section-header')].find((e) => e && vis(e));
let keep = hdr;
for (let p = hdr; p && p !== document.body; p = p.parentElement) { if (/sticky|fixed/.test(getComputedStyle(p).position)) { keep = p; break; } }
const hide = qa('body *').filter((e) => /fixed|sticky/.test(getComputedStyle(e).position) && vis(e) && !(keep && (keep === e || keep.contains(e) || e.contains(keep))));
hide.forEach((e) => e.setAttribute('data-nb-shoot-hidden', ''));
const st = q('#nb-shoot-style') || document.createElement('style');
st.id = 'nb-shoot-style';
st.textContent = '[data-nb-shoot-hidden],#PBarNextFrameWrapper,#preview-bar-iframe{visibility:hidden!important}html{scroll-behavior:auto!important}';
document.head.appendChild(st);
if (keep) keep.setAttribute('data-nb-shoot-header', '');
const docH = Math.max(document.documentElement.scrollHeight, document.body.scrollHeight);
const step = innerHeight - 16;
const positions = [];
for (let y = 0; y < docH - 4; y += step) positions.push(Math.min(y, Math.max(0, docH - innerHeight)));
await sleep(200);
return emit({ docHeight: docH, viewport: { width: innerWidth, height: innerHeight }, headerSelector: keep ? sel(keep) : null, hidden: hide.length, positions: [...new Set(positions)] });
