// STAGE probe_theme — is this tab showing the live theme? (spec 6.1, SKILL.md section 13 fix 2)
// The built-in browser's profile is shared across sessions, so it can still carry a Shopify
// preview theme from an earlier run; anything read there describes an unpublished draft.
// Run after the first navigation of a site read or a prototype capture. Returns
// {themeName, themeRole, themeId, previewBar, liveThemeId, liveThemeName, contaminated, platform}.
// Reads the live theme through a credential-free fetch of the same page, so it never changes
// what the tab shows. Non-Shopify stores return contaminated:false with nulls.
const out = { platform: platform() };
const sh = window.Shopify && window.Shopify.theme;
out.themeName = sh ? sh.name || null : null;
out.themeRole = sh ? sh.role || null : null;
out.themeId = sh ? sh.id || null : null;
out.previewBar = !!(q('#OnlineStorePreviewBarNextData') || q('#PBarNextFrameWrapper') || q('#preview-bar-iframe'));
let live = null;
if (sh) {
  try {
    const r = await fetch(location.pathname + '?nocache=' + Date.now(), { credentials: 'omit' });
    const t = await r.text();
    const m = t.match(/Shopify\.theme\s*=\s*(\{[^;]*?\})\s*;/);
    if (m) live = JSON.parse(m[1]);
  } catch (e) { out.liveReadError = String(e && e.message || e).slice(0, 80); }
}
out.liveThemeId = live ? live.id || null : null;
out.liveThemeName = live ? live.name || null : null;
out.contaminated = !!sh && (sh.role !== 'main' || out.previewBar || (!!live && !!live.id && !!sh.id && live.id !== sh.id));
return emit(out);
