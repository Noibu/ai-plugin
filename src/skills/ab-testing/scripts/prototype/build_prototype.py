#!/usr/bin/env python3
"""Build the interactive prototype page (spec sections 5, 7 and 8).

Usage:
  python build_prototype.py <prototype-dir> [<out.html>]      (default out: <prototype-dir>/index.html)

Reads from <prototype-dir> (references/prototype/README.md, "Working folder"):
  capture.json          blocks, items, overlays, tokens, copy (capture_blocks.js + slice.py)
  header.jpg, thumb.jpg, blocks/<id>.jpg     screenshot slices (render: "image")
  built/<id>.html, built/styles.css          code-built blocks (render: "code", build-from-code.md)
  prototype-spec.json   the design spec (spec-schema.md), already validated by validate_spec.py
  test.json, context.json   the test and the page context; summary.py turns them into the summary
Writes one self-contained HTML file: no remote images or scripts (Inter from Google Fonts is the
only external request), no theme JavaScript, no alert/confirm/prompt, no browser storage. Every
viewer gets the same page: nothing on it is owner-only.

The script owns the HTML, the console theme and the phone behavior, so the run never hand-writes
the page. Change the script, not the output.
"""
import base64
import html
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from summary import build_summary, component_sentence  # noqa: E402

SKILL_DIR = HERE.parent.parent
LOGO_SVG = (SKILL_DIR / "assets" / "brand" / "noibu-console-logo.svg")
SIZE_BUDGET = 3_500_000


def esc(s):
    return html.escape("" if s is None else str(s), quote=True)


def data_uri(p: Path) -> str | None:
    if not p.exists():
        return None
    mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()


def logo(suffix: str, attrs: str) -> str:
    """The console's own inline logo with unique clip/gradient ids per copy (spec section 7)."""
    if not LOGO_SVG.exists():
        return '<span style="font-weight:600">Noibu</span>'
    raw = LOGO_SVG.read_text().strip()
    raw = re.sub(r"<\?xml[^>]*>", "", raw)
    ids = set(re.findall(r'id="([^"]+)"', raw))
    for i, old in enumerate(sorted(ids)):
        raw = raw.replace(f'"{old}"', f'"nb-{suffix}-{i}"').replace(f"#{old})", f"#nb-{suffix}-{i})")
    raw = raw.replace('width="100%" ', "", 1)
    raw = re.sub(r'class="[^"]*"', attrs, raw, count=1)
    raw = re.sub(r'\s+xmlns:c2pa="[^"]*"', "", raw)
    return raw


def scope_css(css: str, scope: str) -> str:
    """Prefix every selector of the code-built stylesheet with `scope`, so the theme's CSS can only
    reach the code-built blocks inside the phone. Handles @media/@supports nesting; keeps
    @font-face and @keyframes as they are; maps :root/html/body to the scope itself."""
    out, i, n = [], 0, len(css)
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    n = len(css)

    def block_end(s, start):
        depth = 0
        for j in range(start, len(s)):
            if s[j] == "{":
                depth += 1
            elif s[j] == "}":
                depth -= 1
                if depth == 0:
                    return j
        return len(s) - 1

    while i < n:
        b = css.find("{", i)
        if b == -1:
            break
        head = css[i:b].strip()
        end = block_end(css, b)
        body = css[b + 1:end]
        if head.startswith("@media") or head.startswith("@supports") or head.startswith("@container"):
            out.append(f"{head}{{{scope_css(body, scope)}}}")
        elif head.startswith("@"):
            out.append(f"{head}{{{body}}}")
        elif head:
            sels = []
            for s in head.split(","):
                s = s.strip()
                if not s:
                    continue
                s2 = re.sub(r"^(:root|html|body)\b", "", s).strip()
                sels.append(f"{scope} {s2}" if s2 else scope)
            out.append(f"{', '.join(sels)}{{{body}}}")
        i = end + 1
    return "\n".join(out)


PHONE_CSS = r"""
.phone { position:relative; width:375px; height:min(812px,calc(100dvh - 40px)); min-height:520px; background:#fff; border-radius:34px; border:9px solid #0b0b10; overflow:hidden; box-shadow:0 20px 50px rgba(13,18,28,.25); isolation:isolate; }
.phone.desk { width:100%; max-width:1280px; height:min(760px,calc(100dvh - 40px)); border-radius:10px; border:1px solid var(--line); box-shadow:0 12px 30px rgba(13,18,28,.12); }
.screen { position:absolute; inset:0; overflow-y:auto; overscroll-behavior:contain; scrollbar-width:none; padding-bottom:calc(var(--bar-b, 0px) + 8px); padding-top:var(--bar-t, 0px); transition:padding .25s ease; }
.screen::-webkit-scrollbar { display:none; }
.hdr { position:sticky; top:0; z-index:20; display:block; line-height:0; background:#fff; }
.hdr img { display:block; width:100%; height:auto; }
.blk { position:relative; line-height:0; }
.blk > img { display:block; width:100%; height:auto; }
.blk.code { line-height:normal; }
.blk .hot { position:absolute; background:transparent; border:0; padding:0; cursor:pointer; }
.blk .live { position:absolute; display:flex; align-items:center; justify-content:center; border:0; cursor:pointer; line-height:1.1; padding:0 8px; overflow:hidden; white-space:nowrap; }
.blk .patch { position:absolute; display:flex; align-items:center; overflow:hidden; white-space:nowrap; line-height:1.15; }
.ins { line-height:1.4; padding:10px 16px; }
.ins.badge span { display:inline-block; padding:3px 10px; border-radius:999px; font-size:12px; }
.ins.banner { text-align:center; font-size:13px; padding:10px 16px; }
.foot-ph { padding:28px 16px 40px; text-align:center; color:#5d5d66; font:450 13px/1.5 var(--sans); border-top:1px solid #e4e4e8; line-height:1.5; }
.badge-n { position:absolute; min-width:16px; height:16px; padding:0 4px; border-radius:8px; background:#16161d; color:#fff; font:600 10px/16px var(--sans); text-align:center; transform:scale(0); transition:transform .2s; z-index:21; }
.badge-n.show { transform:scale(1); } .badge-n.bump { animation:bump .35s; }
@keyframes bump { 50% { transform:scale(1.35); } }
.bar { position:absolute; left:0; right:0; z-index:30; display:flex; align-items:center; gap:12px; padding:10px 14px 12px 16px; transition:transform .25s ease, visibility 0s linear .25s; visibility:hidden; }
.bar.bottom { bottom:0; transform:translateY(105%); }
.bar.top { top:var(--hdr-h, 0px); transform:translateY(-105%); z-index:19; }
.bar.on { transform:none; visibility:visible; transition:transform .25s ease, visibility 0s; }
.ovl { position:absolute; z-index:31; visibility:hidden; opacity:0; transition:opacity .2s ease, visibility 0s linear .2s; }
.ovl.on { visibility:visible; opacity:1; transition:opacity .2s ease, visibility 0s; }
.ovl.bottom { left:0; right:0; bottom:0; } .ovl.top { left:0; right:0; top:var(--hdr-h, 0px); }
.ovl.center { left:50%; top:50%; transform:translate(-50%,-50%); max-width:90%; } .ovl.bottom-right { right:12px; bottom:calc(14px + var(--bar-b, 0px)); } .ovl.bottom-left { left:12px; bottom:calc(14px + var(--bar-b, 0px)); }
.rep, .nbc { line-height:normal; }
.rep img, .ovl img.shot, .ins img.shot { display:block; width:100%; height:auto; }
.bar.border-top { border-top:1px solid rgba(0,0,0,.12); } .bar.border-bottom { border-bottom:1px solid rgba(0,0,0,.12); }
.bar.shadow.bottom { box-shadow:0 -4px 14px rgba(0,0,0,.08); } .bar.shadow.top { box-shadow:0 4px 14px rgba(0,0,0,.08); }
.bar .thumb { width:44px; height:44px; object-fit:cover; border-radius:4px; flex:0 0 auto; }
.bar .meta { flex:1 1 auto; min-width:0; }
.bar .bt { font-weight:600; font-size:15px; line-height:1.3; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.bar .bp, .bar .bv { font-size:14px; line-height:1.3; }
.bar .qty { display:inline-flex; align-items:center; gap:10px; border:1px solid currentColor; padding:4px 10px; font-size:14px; opacity:.85; }
.bar .bar-atc { flex:0 0 auto; min-width:140px; height:46px; padding:0 18px; border:0; cursor:pointer; display:flex; align-items:center; justify-content:center; }
.bar.fullcta .bar-atc { flex:1 1 auto; }
.chat { position:absolute; right:12px; bottom:calc(14px + var(--bar-b, 0px)); z-index:25; display:none; align-items:center; gap:8px; background:#3c3c42; color:#fff; border-radius:16px; padding:12px 16px; font:500 15px var(--sans); box-shadow:0 6px 18px rgba(0,0,0,.25); transition:bottom .25s ease; line-height:1; }
.chat.show { display:flex; }
.toast { position:absolute; left:50%; top:60px; z-index:40; transform:translate(-50%,-12px); background:#16161d; color:#fff; font:500 12.5px var(--sans); padding:8px 12px; border-radius:8px; opacity:0; pointer-events:none; transition:.2s; white-space:nowrap; line-height:1.3; }
.toast.show { opacity:1; transform:translate(-50%,0); }
.compare { display:grid; grid-template-columns:1fr 1fr; gap:14px; width:100%; }
.compare figure { margin:0; border:1px solid var(--line); border-radius:8px; overflow:hidden; background:#fff; }
.compare img { display:block; width:100%; height:auto; }
.compare figcaption { font:540 12px var(--sans); padding:8px 10px; border-top:1px solid var(--line); color:var(--muted); }
.nocap { padding:40px 24px; text-align:center; color:var(--muted); font-size:14px; line-height:1.5; }
@media (max-width:440px) { .phone { width:100%; border-width:0; border-radius:0; } }
"""

PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>__TITLE__</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@100..900&display=swap" rel="stylesheet">
<style>
__THEME__
__PHONE_CSS__
__CODE_CSS__
</style>
</head>
<body>
<header class="topbar"><div class="wrap">
  __LOGO__
  <span class="sp"></span>
  <span class="pill blue" id="chip-version"></span>
  <span class="pill" id="chip-status"></span>
</div></header>
<div class="notice">A/B test prototype. This is a simulated page: nothing here changes the live store.</div>
<div class="wrap">
  <section class="pagehead">
    <p class="crumb" id="eyebrow"></p>
    <h1 id="s-title"></h1>
    <p class="lede" id="s-lede"></p>
    <div class="kpis" id="kpis"></div>
  </section>
  <section class="try__TRY_CLASS__" id="try">
    <div class="ctl">
      <h2>Try it</h2>
      <p class="sub" id="try-sub"></p>
      <div class="modes" role="group" aria-label="Version to show" id="modes"></div>
      <div class="row" id="helpers"></div>
      <dl class="stats" aria-live="polite" id="stats"></dl>
      <div class="callout"><b>Leave feedback on this page.</b> Use the comment control to point at anything you would change. <span id="owner-note"></span></div>
      <p class="honest">An approximation of the variation, not the code that will ship.</p>
    </div>
    <div class="stagewrap">__STAGE__</div>
  </section>
  <div class="light">
    <h2>About this test</h2>
    <div class="two" id="two"></div>
    <h2>How it is set up in Noibu</h2>
    <div class="setup" id="setup"></div>
    <details id="dev"><summary>Notes for developers</summary><div id="dev-body"></div></details>
    <details id="hist-wrap"><summary>Design history</summary><ul class="hist" id="hist"></ul></details>
  </div>
</div>
<footer class="footer"><div class="wrap">
  <p id="f-caveats"></p>
  <p id="f-capture"></p>
  <p id="f-built"></p>
  <p class="brandline">__LOGO_FOOT__<span>Prototype generated with Noibu and Claude. Approximation of the variation, not the code that will ship.</span></p>
</div></footer>
<script>
(() => {
const S = __SUMMARY__;
const CAP = __CAPTURE__;
const SPEC = __SPEC__;
const MODES = __MODES__;
const $ = (s) => document.querySelector(s);
const esc = (s) => String(s == null ? '' : s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

/* ---------- summary ---------- */
$('#eyebrow').textContent = 'A/B test prototype · ' + S.domain;
$('#s-title').textContent = S.title;
$('#s-lede').textContent = S.what;
$('#chip-version').textContent = 'Prototype v' + S.version;
$('#chip-status').textContent = S.status;
if (/draft/i.test(S.status)) $('#chip-status').classList.add('blue'); else if (/recommended/i.test(S.status)) $('#chip-status').classList.add('amber');
$('#kpis').innerHTML = [['Goal', S.goal], ['Success metric', S.metric], ['Targeting', S.targeting], ['Traffic for this metric', S.traffic]]
  .filter(([, v]) => v).map(([k, v]) => '<div class="kpi"><div class="k">' + esc(k) + '</div><div class="v">' + esc(v) + '</div></div>').join('');
$('#owner-note').textContent = 'Prepared by ' + S.preparedBy + ' with Claude on ' + S.date + '. Changes appear here as a new version.';
const evi = (S.evidence || []).map((e) => '<li>' + esc(e) + '</li>').join('');
let why;
if (S.origin === 'finder') why = '<div><p class="lab">Why this test</p><p>' + esc(S.why) + '</p>' + (evi ? '<ul class="evi">' + evi + '</ul>' : '') + (S.dataLine ? '<p class="muted" style="margin-top:12px">Based on ' + esc(S.dataLine) + '</p>' : '') + '</div>';
else if (S.origin === 'draft') why = '<div><p class="lab">Where this test came from</p><p>Drafted in Noibu before this prototype was made. It is not tied to a measured opportunity from this run.</p></div>';
else why = '<div><p class="lab">Where this test came from</p><p>Requested directly by ' + esc(S.requestedBy) + '. It is not based on a measured opportunity from Noibu data.</p></div>';
$('#two').innerHTML = '<div><p class="lab">What to change</p><p>' + esc(S.what) + '</p>' + (S.originalWhat ? '<p class="muted">Originally recommended: ' + esc(S.originalWhat) + '</p>' : '') + '</div>' + why;
$('#setup').innerHTML = S.setup.map(([l, v]) => '<div class="r"><div class="l">' + esc(l) + '</div><div class="v">' + esc(v) + '</div></div>').join('');
$('#dev-body').innerHTML = '<p>' + esc(S.devNotes) + '</p>' + (S.codeRefs && S.codeRefs.length ? '<ul>' + S.codeRefs.map((c) => '<li><code>' + esc(c) + '</code></li>').join('') + '</ul>' : '');
$('#hist').innerHTML = (S.history || []).map((h) => '<li><span class="vn">v' + h.v + '</span><span>' + esc(h.summary) + (h.date ? ' <span style="color:var(--muted)">(' + esc(h.date) + ')</span>' : '') + '</span></li>').join('');
$('#f-caveats').textContent = (S.caveats || []).join(' ');
$('#f-capture').textContent = S.captureLine || '';
$('#f-built').textContent = S.builtFrom || '';

/* ---------- the prototype ---------- */
const phone = $('#phone'), screen = $('#screen');
const modesEl = $('#modes'), helpers = $('#helpers'), stats = $('#stats');
const COMPARE = !!(CAP && CAP.staticCompare);
const NOCAP = !phone && !COMPARE;
$('#try-sub').textContent = NOCAP ? 'There is no capture of the page for this test, so the change is described in words above.'
  : COMPARE ? 'Switch between the page as it is today and the variation. This component is shown as a still comparison.'
  : 'Scroll the page, tap the buttons and switch between the versions. The cart here is simulated.';
const state = { mode: MODES.length > 1 ? MODES[1].key : 'A', cart: 0, main: 0, viaBar: 0, proxy: false };

function modeButtons() {
  modesEl.innerHTML = MODES.map((m) => '<button class="mode" data-mode="' + esc(m.key) + '" aria-pressed="' + (m.key === state.mode) + '"><b>' + esc(m.label) + '</b><span>' + esc(m.desc) + '</span></button>').join('');
  modesEl.querySelectorAll('.mode').forEach((b) => b.addEventListener('click', () => { state.mode = b.dataset.mode; modesEl.querySelectorAll('.mode').forEach((x) => x.setAttribute('aria-pressed', String(x === b))); render(); }));
}
modeButtons();

if (COMPARE) {
  const figs = document.querySelectorAll('.compare figure');
  window.render = function render() { figs.forEach((f) => { f.style.outline = (f.dataset.v === (state.mode === 'A' ? 'A' : 'B')) ? '2px solid var(--primary)' : 'none'; }); };
  render();
  stats.style.display = 'none';
  return;
}
if (NOCAP) { stats.style.display = 'none'; return; }

const toast = $('#toast');
let toastTimer;
function say(msg) { toast.textContent = msg; toast.classList.add('show'); clearTimeout(toastTimer); toastTimer = setTimeout(() => toast.classList.remove('show'), 1400); }
const scale = () => screen.clientWidth / CAP.viewport.width;
const hdrH = () => { const h = $('#hdr'); return h ? h.offsetHeight : 0; };
phone.style.setProperty('--hdr-h', hdrH() + 'px');

/* hotspots: interactive items not modelled by this test */
document.querySelectorAll('.blk .hot').forEach((h) => h.addEventListener('click', () => say('Not part of this test (prototype)')));

/* the page's own add-to-cart, live in every version */
const atcs = [...document.querySelectorAll('[data-role="atc"]')];
const atc = atcs[0] || null;
const atcBase = atc ? atc.textContent : '';
const badge = $('#badge');
let flashTimer;
function syncBars() { document.querySelectorAll('.bar-atc[data-inherit="1"]').forEach((b) => { b.textContent = atc ? atc.textContent : b.textContent; }); }
function added(viaBar) {
  state.cart += 1; viaBar ? state.viaBar++ : state.main++;
  if (badge) { badge.classList.remove('bump'); void badge.offsetWidth; badge.classList.add('bump'); }
  if (atc) { atc.textContent = 'Added'; syncBars(); }
  say('Added to cart (prototype, not the real store)');
  clearTimeout(flashTimer);
  flashTimer = setTimeout(() => { if (atc) { atc.textContent = atc.dataset.label || atcBase; render(); syncBars(); } }, 1400);
  render();
}
atcs.forEach((b) => b.addEventListener('click', () => { const v = state.proxy; state.proxy = false; added(v); }));

/* variation components */
const bars = [...document.querySelectorAll('.bar, .ovl')];
const listeners = [];
const NB = window.NB = {
  cart: () => state.cart, version: () => state.mode, toast: (m) => say(String(m)),
  add: () => { if (atc) { state.proxy = true; atc.click(); } else added(true); },
  on: (fn) => { if (typeof fn === 'function') listeners.push(fn); },
  scrollTo: (id) => { const el = document.querySelector('.blkwrap[data-id="' + id + '"]'); if (el) screen.scrollTo({ top: el.offsetTop - hdrH(), behavior: 'smooth' }); },
};
bars.forEach((bar) => { const b = bar.querySelector('.bar-atc'); if (b) b.addEventListener('click', () => { if (atc) { state.proxy = true; atc.click(); } else added(true); }); });
let atcOut = false;
if (atc) new IntersectionObserver(([e]) => { atcOut = !e.isIntersecting && e.boundingClientRect.top < e.rootBounds.top; render(); },
  { root: screen, rootMargin: '-' + hdrH() + 'px 0px 0px 0px', threshold: 0 }).observe(atc);
screen.addEventListener('scroll', () => { if (bars.some((b) => /scroll/.test(b.dataset.trigger))) render(); listeners.forEach((f) => { try { f('scroll'); } catch (e) {} }); }, { passive: true });

const blocksEl = $('#blocks');
const baseOrder = [...blocksEl.children].map((c) => c.dataset.id);
function order(key) {
  const ord = baseOrder.slice();
  (SPEC.variations || []).filter((v) => v.key === key).forEach((v) => (v.components || []).forEach((c) => {
    if (c.type !== 'move-block') return;
    const i = ord.indexOf(c.blockId); if (i < 0) return; ord.splice(i, 1);
    const j = ord.indexOf(c.anchorId); if (j < 0) { ord.splice(i, 0, c.blockId); return; }
    ord.splice(c.placement === 'before' ? j : j + 1, 0, c.blockId);
  }));
  return ord;
}
let lastOrderKey = null;
function render() {
  const key = state.mode;
  if (lastOrderKey !== key) {
    const ord = order(key);
    const byId = Object.fromEntries([...blocksEl.children].map((c) => [c.dataset.id, c]));
    ord.forEach((id) => { if (byId[id]) blocksEl.appendChild(byId[id]); });
    lastOrderKey = key;
  }
  document.querySelectorAll('[data-version]').forEach((el) => {
    if (el.classList.contains('bar')) return;
    const on = el.dataset.version === key;
    if (el.classList.contains('patch') || el.classList.contains('ins') || el.classList.contains('rep')) el.style.display = on ? '' : 'none';
  });
  const replaced = new Set([...document.querySelectorAll('.rep')].filter((e) => e.dataset.version === key).map((e) => e.dataset.replaces));
  document.querySelectorAll('.blkwrap').forEach((w) => { const sec = w.querySelector(':scope > .blk'); if (sec) sec.style.display = replaced.has(w.dataset.id) ? 'none' : ''; });
  document.querySelectorAll('[data-nb-bind="cartCount"]').forEach((e) => { e.textContent = state.cart; });
  document.querySelectorAll('[data-relabel]').forEach((el) => {
    const map = JSON.parse(el.dataset.relabel); const lab = map[key] || el.dataset.label;
    if (el.textContent !== 'Added') el.textContent = lab;
  });
  const top = screen.scrollTop, max = Math.max(1, screen.scrollHeight - screen.clientHeight);
  let b = 0, t = 0, any = false;
  bars.forEach((bar) => {
    const tr = bar.dataset.trigger, v = Number(bar.dataset.value || 0);
    const show = bar.dataset.version === key && (tr === 'from-load' || (tr === 'after-buybox' && atcOut) ||
      (tr === 'after-scroll-px' && top >= v) || (tr === 'after-scroll-pct' && top / max * 100 >= v) || (tr === 'cart-not-empty' && state.cart > 0));
    bar.classList.toggle('on', show); bar.inert = !show;
    if (show) { any = true; if (bar.classList.contains('top')) t = bar.offsetHeight; else if (bar.classList.contains('bottom')) b = bar.offsetHeight; }
  });
  phone.style.setProperty('--bar-b', b + 'px'); phone.style.setProperty('--bar-t', t + 'px'); phone.style.setProperty('--k', scale());
  const set = (id, v) => { const el = document.getElementById(id); if (el) el.textContent = v; };
  set('s-bar', any ? 'yes' : 'no'); set('s-cart', state.cart); set('s-main', state.main); set('s-bar-n', state.viaBar);
  if (badge) { badge.textContent = state.cart; badge.classList.toggle('show', state.cart > 0); }
  listeners.forEach((f) => { try { f('render'); } catch (e) {} });
}
window.render = render;

/* helpers and stats */
const hb = [];
if (atc) hb.push(['jump', 'Scroll past the button', true]);
hb.push(['top-btn', 'Back to top', false]);
const usesCart = bars.some((b) => b.dataset.trigger === 'cart-not-empty');
if (usesCart) hb.push(['sim-add', 'Put an item in the cart', true]);
(SPEC.scenarios || []).forEach((sc, i) => hb.push(['sc-' + i, sc.label, false]));
if (atc || usesCart) hb.push(['reset', 'Reset cart', false]);
helpers.innerHTML = hb.map(([id, l, p]) => '<button class="btn' + (p ? ' primary' : '') + '" id="' + id + '">' + esc(l) + '</button>').join('') +
  ($('#chat-bubble') ? '<label class="chk"><input type="checkbox" id="chat"> Show chat bubble</label>' : '');
const st = [];
const onlySticky = bars.length && bars.every((b) => b.classList.contains('bar'));
if (bars.length) st.push(['s-bar', onlySticky ? 'Sticky bar on screen' : 'Variation element on screen']);
if (atc || usesCart) st.push(['s-cart', 'Items in cart (simulated)']);
if (atc) st.push(['s-main', 'Added with the page button']);
if (atc && bars.length) st.push(['s-bar-n', onlySticky ? 'Added with the sticky bar' : 'Added with the variation']);
stats.innerHTML = st.map(([id, l]) => '<dt>' + l + '</dt><dd id="' + id + '">0</dd>').join('');
if (!st.length) stats.style.display = 'none';
const on = (id, ev, fn) => { const el = document.getElementById(id); if (el) el.addEventListener(ev, fn); };
on('jump', 'click', () => screen.scrollTo({ top: atc.getBoundingClientRect().top - screen.getBoundingClientRect().top + screen.scrollTop + 260, behavior: 'smooth' }));
on('top-btn', 'click', () => screen.scrollTo({ top: 0, behavior: 'smooth' }));
on('reset', 'click', () => { state.cart = state.main = state.viaBar = 0; render(); });
on('sim-add', 'click', () => { state.cart += 1; state.main++; say('Item added (simulated)'); render(); });
(SPEC.scenarios || []).forEach((sc, i) => on('sc-' + i, 'click', () => {
  const a = sc.action;
  if (a === 'add-to-cart') { state.cart += 1; state.main++; say('Item added (simulated)'); render(); }
  else if (a === 'reset-cart') { state.cart = state.main = state.viaBar = 0; render(); }
  else if (a === 'top') screen.scrollTo({ top: 0, behavior: 'smooth' });
  else if (a.startsWith('scroll:')) NB.scrollTo(a.slice(7));
}));
on('chat', 'change', (e) => $('#chat-bubble').classList.toggle('show', e.target.checked));
new ResizeObserver(() => { phone.style.setProperty('--hdr-h', hdrH() + 'px'); render(); }).observe(screen);
syncBars();
render();
})();
</script>
__CUSTOM_JS__
</body>
</html>
"""


def pct(v, total):
    return f"{(100.0 * float(v) / float(total)):.4f}%" if total else "0%"


def _style_from_tokens(t: dict | None) -> str:
    if not t:
        return ""
    m = {"bg": "background", "color": "color", "font": "font-family", "size": "font-size", "weight": "font-weight",
         "radius": "border-radius", "letterSpacing": "letter-spacing", "transform": "text-transform"}
    return "".join(f"{css}:{t[k]};" for k, css in m.items() if t.get(k))


def _contrast_text(bg: str) -> str:
    h = (bg or "").lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        return "#16161d"
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#16161d" if (0.299 * r + 0.587 * g + 0.114 * b) > 150 else "#ffffff"


def render_block(b: dict, d: Path, cap: dict, spec: dict, sizes: list) -> str:
    vw = cap["viewport"]["width"]
    bh = max(1, b.get("height", 1))
    relabels = {}
    for v in spec.get("variations", []):
        for c in v.get("components", []):
            if c.get("type") == "replace-copy":
                relabels.setdefault(c.get("itemId"), {})[v["key"]] = c.get("text", "")
    if b.get("render") == "code" and (d / "built" / f"{b['id']}.html").exists():
        inner = (d / "built" / f"{b['id']}.html").read_text()
        sizes.append(len(inner))
        return f'<section class="blk code nb-code" data-id="{esc(b["id"])}">{inner}</section>'
    uri = data_uri(d / (b.get("img") or f"blocks/{b['id']}.jpg"))
    if not uri:
        return ""
    sizes.append(len(uri))
    parts = [f'<section class="blk" data-id="{esc(b["id"])}"><img src="{uri}" alt="{esc((b.get("text") or b.get("role") or "")[:120])}">']
    tokens = cap.get("tokens") or {}
    for it in b.get("items", []):
        r = it.get("rect") or {}
        if not r.get("w") or not r.get("h"):
            continue
        pos = f'left:{pct(r["x"], vw)};top:{pct(r["y"], bh)};width:{pct(r["w"], vw)};height:{pct(r["h"], bh)};'
        rl = relabels.get(it.get("id"))
        if it.get("kind") == "atc":
            st = _style_from_tokens(tokens.get("atc"))
            data = f' data-relabel="{esc(json.dumps(rl))}"' if rl else ""
            parts.append(f'<button type="button" class="live" data-role="atc" data-label="{esc(it.get("label") or "Add to cart")}"{data} '
                         f'style="{pos}{st}font-size:calc({esc((tokens.get("atc") or {}).get("size") or "14px")} * var(--k, 1));">{esc(it.get("label") or "Add to cart")}</button>')
        elif rl:
            st = _style_from_tokens(it.get("style") or {})
            for key, text in rl.items():
                parts.append(f'<div class="patch" data-version="{esc(key)}" style="display:none;{pos}{st}">{esc(text)}</div>')
        elif it.get("kind") in ("button", "link", "qty", "variant") and not it.get("rebuild"):
            parts.append(f'<button type="button" class="hot" aria-label="{esc(it.get("label") or "Control")} (not part of this test)" style="{pos}"></button>')
    parts.append("</section>")
    return "".join(parts)


def render_inserts(spec: dict, cap: dict) -> dict:
    """{anchorId: {"before": [html], "after": [html]}} for every insert-block, tagged by version."""
    t = cap.get("tokens") or {}
    txt = (t.get("text") or {})
    out = {}
    for v in spec.get("variations", []):
        for c in v.get("components", []):
            if c.get("type") != "insert-block":
                continue
            kind = c.get("kind", "text")
            if kind == "banner":
                a = t.get("atc") or {}
                style = f'background:{a.get("bg", "#16161d")};color:{a.get("color", "#fff")};font-family:{txt.get("font", "inherit")};'
                body = esc(c.get("text", ""))
            elif kind == "badge":
                style = f'font-family:{txt.get("font", "inherit")};color:{txt.get("color", "#16161d")};'
                body = f'<span style="background:{t.get("surface", "#f2f2f2")};color:{txt.get("color", "#16161d")}">{esc(c.get("text", ""))}</span>'
            else:
                style = f'font-family:{txt.get("font", "inherit")};color:{txt.get("color", "#16161d")};font-size:{txt.get("size", "14px")};'
                body = esc(c.get("text", ""))
            el = f'<div class="ins {esc(kind)}" data-version="{esc(v["key"])}" style="display:none;{style}">{body}</div>'
            out.setdefault(c.get("anchorId"), {"before": [], "after": []})[c.get("placement", "after")].append(el)
    return out


def render_bars(spec: dict, cap: dict, d: Path) -> str:
    copy = cap.get("copy") or {}
    tokens = cap.get("tokens") or {}
    thumb = data_uri(d / "thumb.jpg")
    out = []
    for v in spec.get("variations", []):
        for c in v.get("components", []):
            if c.get("type") != "sticky-bar":
                continue
            st = c.get("style") or {}
            bgv = st.get("background", "inherit")
            bg = {"inherit": tokens.get("bg") or "#ffffff", "light": "#ffffff", "dark": "#111114"}.get(bgv, bgv)
            ink = _contrast_text(bg) if bgv != "inherit" else ((tokens.get("text") or {}).get("color") or _contrast_text(bg))
            cta = c.get("cta") or {}
            cst = cta.get("style")
            if cst in (None, "inherit"):
                btn_style = _style_from_tokens(tokens.get("atc"))
            else:
                btn_style = (f'background:{cst.get("background", "#16161d")};color:{cst.get("color", _contrast_text(cst.get("background", "#16161d")))};'
                             f'border-radius:{cst.get("radius", (tokens.get("atc") or {}).get("radius", "0px"))};'
                             + _style_from_tokens({k: (tokens.get("atc") or {}).get(k) for k in ("font", "size", "weight", "letterSpacing", "transform")}))
            show = c.get("show") or {}
            label = cta.get("label") or "inherit"
            inherit = label == "inherit"
            classes = ["bar", "top" if c.get("position") == "top" else "bottom"]
            if st.get("border", "top") in ("top", "bottom"):
                classes.append(f'border-{st.get("border", "top")}')
            if st.get("shadow", True):
                classes.append("shadow")
            if cta.get("width") == "full":
                classes.append("fullcta")
            trig = c.get("trigger") or {}
            meta = ""
            if show.get("title", True):
                meta += f'<div class="bt" style="{_style_from_tokens(tokens.get("title"))}font-size:15px;color:{ink}">{esc(copy.get("title", ""))}</div>'
            if show.get("price", True) and copy.get("price"):
                meta += f'<div class="bp" style="color:{ink}">{esc(copy.get("price", ""))}</div>'
            if show.get("variant") and copy.get("variant"):
                meta += f'<div class="bv" style="color:{ink}">{esc(copy.get("variant"))}</div>'
            img = f'<img class="thumb" src="{thumb}" alt="">' if (show.get("image") and thumb) else ""
            qty = f'<span class="qty" style="color:{ink}">− 1 +</span>' if show.get("quantity") else ""
            btn_text = esc(copy.get("atc") or "Add to cart") if inherit else esc(label)
            out.append(
                f'<div class="{" ".join(classes)}" id="bar-{esc(c.get("id", "bar"))}-{esc(v["key"])}" data-version="{esc(v["key"])}" '
                f'data-trigger="{esc(trig.get("mode", "after-buybox"))}" data-value="{esc(trig.get("value", trig.get("offsetPx", 0)))}" '
                f'data-nb-variation="{esc(v.get("name", ""))}" style="background:{bg};color:{ink}" inert>'
                f'{img}<div class="meta">{meta}</div>{qty}'
                f'<button class="bar-atc" type="button" data-nb-proxy="add-to-cart" data-inherit="{1 if inherit else 0}" '
                f'aria-label="Add {esc(copy.get("title", "this product"))} to cart" style="{btn_style}">{btn_text}</button></div>')
    return "".join(out)


def _fill(html_: str, cap: dict, d: Path | None = None) -> str:
    copy = cap.get("copy") or {}
    out = html_.replace("{cartCount}", '<span data-nb-bind="cartCount">0</span>')
    if d is not None:
        out = re.sub(r"\{img:([\w./-]+)\}", lambda m: data_uri(d / m.group(1)) or "", out)
    for k, v in (("productTitle", copy.get("title")), ("price", copy.get("price")), ("atcLabel", copy.get("atc"))):
        out = out.replace("{" + k + "}", esc(v or ""))
    return out


def render_custom(spec: dict, cap: dict, d: Path, sizes: list) -> dict:
    """Custom components (references/prototype/components.md, "custom"): authored HTML/CSS/JS, or a
    screenshot of the change injected on the live page. Returns replacements and inserts keyed by
    block id, overlay HTML, scoped CSS and the components' scripts."""
    out = {"replace": {}, "insert": {}, "overlays": [], "css": [], "js": []}
    for v in spec.get("variations", []):
        for c in v.get("components", []):
            if c.get("type") != "custom":
                continue
            cls = f'nbc nbc-{v["key"]}-{c["id"]}'
            if c.get("render") == "shot":
                uri = data_uri(d / c.get("img", "")) or ""
                sizes.append(len(uri))
                body = f'<img class="shot" src="{uri}" alt="{esc(c.get("describe") or "The variation")}">'
            else:
                body = _fill(c.get("html") or "", cap, d)
            pl = c.get("placement") or {}
            mode = pl.get("mode")
            if mode == "replace":
                out["replace"].setdefault(pl.get("blockId"), []).append(
                    f'<div class="{cls} rep" data-version="{esc(v["key"])}" data-replaces="{esc(pl.get("blockId"))}" style="display:none">{body}</div>')
            elif mode == "insert":
                out["insert"].setdefault(pl.get("anchorId"), {"before": [], "after": []})[pl.get("position", "after")].append(
                    f'<div class="{cls} ins" data-version="{esc(v["key"])}" style="display:none">{body}</div>')
            else:
                tr = c.get("trigger") or {"mode": "from-load"}
                out["overlays"].append(
                    f'<div class="{cls} ovl {esc(pl.get("position", "bottom"))}" data-version="{esc(v["key"])}" '
                    f'data-trigger="{esc(tr.get("mode", "from-load"))}" data-value="{esc(tr.get("value", 0))}" inert>{body}</div>')
            if c.get("css"):
                out["css"].append(scope_css(c["css"], f'.phone .nbc-{v["key"]}-{c["id"]}'))
            if c.get("js"):
                js = c["js"].replace("</", "<\\/")
                out["js"].append(
                    f"try {{ (function (root, NB) {{\n{js}\n}})(document.querySelector('.nbc-{v['key']}-{c['id']}'), window.NB); }} "
                    f"catch (e) {{ console.warn('prototype component {c['id']}:', e && e.message); }}")
    return out


EMPTY = {"replace": {}, "insert": {}, "overlays": [], "css": [], "js": []}


def render_stage(d: Path, cap: dict, spec: dict, sizes: list) -> tuple:
    if cap.get("staticCompare"):
        sc = cap["staticCompare"]
        a, b = data_uri(d / sc.get("before", "")), data_uri(d / sc.get("after", ""))
        sizes += [len(a or ""), len(b or "")]
        return ('<div class="compare">'
                f'<figure data-v="A"><img src="{a}" alt="The page as it is today"><figcaption>Original</figcaption></figure>'
                f'<figure data-v="B"><img src="{b}" alt="The page with the variation applied"><figcaption>Variation</figcaption></figure>'
                "</div>"), False, EMPTY
    blocks = cap.get("blocks") or []
    if not blocks and (d / "built" / "mock.html").exists():
        blocks = [{"id": "mock", "render": "code", "top": 0, "height": 1}]
        cap = dict(cap, blocks=blocks)
    if not blocks:
        return '<div class="nocap">No capture of the page was possible for this test.</div>', False, EMPTY
    desk = (cap.get("viewport") or {}).get("name") == "desktop"
    inserts = render_inserts(spec, cap)
    custom = render_custom(spec, cap, d, sizes)
    for k, v in custom["insert"].items():
        e = inserts.setdefault(k, {"before": [], "after": []})
        e["before"] += v["before"]
        e["after"] += v["after"]
    hdr = ""
    h_uri = data_uri(d / ((cap.get("header") or {}).get("img") or "header.jpg"))
    if h_uri:
        sizes.append(len(h_uri))
        cart = (cap.get("header") or {}).get("cartRect")
        badge = ""
        if cart:
            vw, hh = cap["viewport"]["width"], max(1, (cap.get("header") or {}).get("height", 1))
            badge = (f'<span class="badge-n" id="badge" style="left:{pct(cart["x"] + cart["w"] - 12, vw)};'
                     f'top:{pct(max(0, cart["y"] - 2), hh)}">0</span>')
        else:
            badge = '<span class="badge-n" id="badge" style="right:10px;top:6px">0</span>'
        hdr = f'<header class="hdr" id="hdr"><img src="{h_uri}" alt="Store header">{badge}</header>'
    body = []
    for b in blocks:
        ins = inserts.get(b["id"], {"before": [], "after": []})
        body.append("".join(ins["before"]) + render_block(b, d, cap, spec, sizes) + "".join(custom["replace"].get(b["id"], [])) + "".join(ins["after"]))
    # inserts sit outside the section so a move-block moves only the block; wrap each block with its inserts
    wrapped = []
    for b, html_ in zip(blocks, body):
        wrapped.append(f'<div class="blkwrap" data-id="{esc(b["id"])}">{html_}</div>')
    chat = ""
    if any(o.get("kind") == "chat" for o in cap.get("overlays", [])):
        chat = ('<div class="chat" id="chat-bubble"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" '
                'style="stroke:#fff;fill:none;stroke-width:1.8"><path d="M5 5h14a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2h-6l-4 3v-3H5a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2z"/></svg>Chat</div>')
    htop = (cap.get("header") or {}).get("top", 0)
    above = "".join(w for b, w in zip(blocks, wrapped) if b.get("top", 0) + b.get("height", 0) <= htop + 2)
    rest = "".join(w for b, w in zip(blocks, wrapped) if b.get("top", 0) + b.get("height", 0) > htop + 2)
    stage = (f'<main class="phone{" desk" if desk else ""}" id="phone" aria-label="Preview of the page">'
             f'<div class="screen" id="screen"><div id="above">{above}</div>{hdr}<div id="blocks">{rest}</div>'
             '<div class="foot-ph">End of the page. Scroll back up to see the change again.</div></div>'
             f'{render_bars(spec, cap, d)}{"".join(custom["overlays"])}{chat}<div class="toast" id="toast" role="status"></div></main>')
    return stage, desk, custom


def modes(spec: dict, cap: dict) -> list:
    out = [{"key": "A", "label": "Original", "desc": "The page as it is today."}]
    for v in spec.get("variations", []):
        if v.get("key") == "A":
            continue
        desc = " ".join(component_sentence(c, cap) for c in v.get("components", []))
        out.append({"key": v["key"], "label": f"Variation {v['key']}: {v.get('name', '')}", "desc": desc})
    return out


def build(d: Path) -> str:
    st = json.loads((d / "state.json").read_text()) if (d / "state.json").exists() else {}
    if not st.get("connections"):
        sys.exit("run the connection check first (references/prototype/connections.md): state.json has no \"connections\" block")
    cap = json.loads((d / "capture.json").read_text()) if (d / "capture.json").exists() else {"viewport": {"width": 375, "height": 812, "name": "mobile"}, "blocks": []}
    spec = json.loads((d / "prototype-spec.json").read_text()) if (d / "prototype-spec.json").exists() else {"variations": []}
    if (d / "summary.json").exists():
        summ = json.loads((d / "summary.json").read_text())
    else:
        test = json.loads((d / "test.json").read_text())
        ctx = json.loads((d / "context.json").read_text()) if (d / "context.json").exists() else {}
        ctx.setdefault("version", spec.get("specVersion", 1))
        ctx.setdefault("history", [{"v": e.get("v"), "summary": e.get("summary", ""), "date": e.get("date")} for e in spec.get("editLog", [])])
        summ = build_summary(test, spec, cap, ctx)
    sizes: list = []
    stage, desk, custom = render_stage(d, cap, spec, sizes)
    code_css = "\n".join(custom["css"])
    if (d / "built" / "styles.css").exists():
        code_css = scope_css((d / "built" / "styles.css").read_text(), ".phone .nb-code") + "\n" + code_css
        sizes.append(len(code_css))
    # The blocks container holds wrappers; the JS reorders wrappers by data-id.
    cap_js = {k: cap.get(k) for k in ("viewport", "staticCompare")}
    page = PAGE
    for k, v in {
        "__TITLE__": esc(f"{summ.get('title', 'A/B test')}: A/B test prototype"),
        "__THEME__": (HERE / "theme.css").read_text(),
        "__PHONE_CSS__": PHONE_CSS,
        "__CODE_CSS__": code_css,
        "__TRY_CLASS__": " desktop" if desk else "",
        "__LOGO_FOOT__": logo("foot", 'aria-hidden="true"'),
        "__LOGO__": logo("top", 'class="logo" role="img" aria-label="Noibu"'),
        "__STAGE__": stage,
        "__SUMMARY__": json.dumps(summ, ensure_ascii=False).replace("</", "<\\/"),
        "__CAPTURE__": json.dumps(cap_js).replace("</", "<\\/"),
        "__SPEC__": json.dumps({"variations": [dict(v, components=[{k: x for k, x in c.items() if k not in ("html", "css", "js")} for c in v.get("components", [])]) for v in spec.get("variations", [])],
                                "scenarios": spec.get("scenarios", [])}, ensure_ascii=False).replace("</", "<\\/"),
        "__CUSTOM_JS__": ("<script>\n" + "\n".join(custom["js"]) + "\nif (window.render) window.render();\n</script>") if custom["js"] else "",
        "__MODES__": json.dumps(modes(spec, cap), ensure_ascii=False).replace("</", "<\\/"),
    }.items():
        page = page.replace(k, v)
    total = len(page.encode())
    if total > SIZE_BUDGET:
        print(f"warning: page is {total / 1e6:.1f} MB, over the 3.5 MB budget; drop low-value blocks (footer) first", file=sys.stderr)
    return page


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    d = Path(sys.argv[1])
    args = [a for a in sys.argv[2:] if not a.startswith("--")]
    out = Path(args[0]) if args else d / "index.html"
    html_ = build(d)
    out.write_text(html_)
    print(f"wrote {out} ({len(html_.encode()) / 1e6:.2f} MB)")
