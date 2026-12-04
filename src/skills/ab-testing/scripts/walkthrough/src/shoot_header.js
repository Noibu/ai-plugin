// STAGE shoot_header — hide the site header for the scroll shots (references/prototype/capture.md).
// Run once, after the scroll-0 header shot. Keeps the layout (visibility, not display), so block
// coordinates from capture_blocks.js still match the screenshots. Returns {ok, header}.
const e = q('[data-nb-shoot-header]');
const st = q('#nb-shoot-style');
if (st && e) st.textContent += '[data-nb-shoot-header]{visibility:hidden!important}';
return emit({ ok: !!(st && e), header: e ? sel(e) : null });
