# Screenshots of the live page: shared rules

Read the section a step cites, not the whole file. Three steps cite it:

- the prototype capture (`references/prototype/capture.md`) and Stage 3 QA
  (`references/build/stage-3-qa.md`): "Probe the desktop width first" and "Busy pages and
  background tabs";
- a `render: "shot"` component (`references/prototype/components.md`): "Injecting a change on
  the live page";
- the build (`references/build/prototype-to-code.md`): the block-move rule in that same section.

Which browser takes which viewport, and what happens when one fails, is in
`references/finder/browser.md`. There is no headless or in-container capture: the cloud
workspace reaches the web only through an allowlist proxy, so the two browsers are the only
source of images. Never pass `scale` on a screenshot that will be kept: the saved file is the
scaled image.

## Injecting a change on the live page

Used only for a `render: "shot"` component: the variation's visible change is applied to the
live page in the tab with a short script, and the screenshot of the result is cropped into the
prototype. It is an approximation of the change, never the implementation, and it changes the
DOM in the tab only.

**Move blocks, then check the layout held.** Product pages on modern themes are a flex or grid
column of blocks (Shopify's `group-block-content`, a `shopify-section` per block on landing
pages). Moving an inner element out of its block into another block's parent breaks that layout
(on a real store the whole product column collapsed onto the image). The rule: move the
**block-level sibling** that contains the element, not the element. Find it by walking up from
the element until its parent also contains the target, then move that child next to the target's
own block-level child of the same parent. Have the script measure a stable landmark (the `h1`'s
left edge, the main image's width) before and after the move and return "layout shifted" if it
changed by more than a couple of pixels; on that return, reload the page and try the next-larger
container. For added elements (a new button on cards), append a styled element inside the card's
own bottom row rather than restructuring the card.

**The script.** One JS file per component, saved in the prototype's folder:

- Use the selectors and block containers the capture recorded (`capture.json`: every item
  carries `selector`, and its block is the block-level sibling to move). Never guess a selector
  from how stores usually look. If one was not recorded, the script finds the block itself (walk
  up as above) and returns "selectors missing: <name>" when the element is absent.
- Refuse when the variation is already there: before changing anything, check for the thing the
  script would add or move and return "already applied: <what it found>". That return means the
  variation already exists on the site: the test dies here, and the reply says so in one line
  (as `capture.md` does for a native component that turns out to be visible).
- Change only what the dev notes describe. Use real copy from the run (policy thresholds,
  announcement text), never an invented threshold or claim.
- Wrap it in an IIFE that returns a short string on success, so the `javascript_tool` result
  confirms the change applied.
- No network calls, cart changes, form submits, navigation, or anything that opens a dialog.
- **Mobile shots:** many themes render separate mobile copies of the header, buy box or
  filters and hide the desktop one, so pick the first *visible* match
  (`[...document.querySelectorAll(sel)].find(e => e.getClientRects().length)`) rather than
  `querySelector`.

```js
(() => {
  const cta = document.querySelector('form[action="/cart/add"] button[type="submit"]');
  const ship = document.querySelector('.product__shipping-info');
  if (!cta || !ship) return 'selectors missing: ' + [!cta && 'cta', !ship && 'ship'].filter(Boolean).join(', ');
  ship.parentNode.insertBefore(cta, ship);
  return 'moved add-to-cart above shipping info';
})()
```

**The call.** One `browser_batch` in the capture's browser and viewport (a built-in browser
call sets the viewport with `resize_window` as its first item): navigate → wait 4 seconds →
`scripts/walkthrough/settle.js` → the scroll item below → wait 2 seconds → the injection script
→ wait 2 seconds → full-scale `computer` screenshot (Chrome: `save_to_disk: true`). The scroll
is instant, never smooth (themes that set `scroll-behavior: smooth` are still animating when the
screenshot fires), and the injection must not scroll again:

```js
(() => { document.documentElement.style.scrollBehavior = 'auto';
  const el = document.querySelector('<the element the change is about>');
  if (!el) return 'selectors missing: anchor';
  window.scrollTo({ top: Math.max(0, el.getBoundingClientRect().top + scrollY - 260), behavior: 'instant' });
  return 'scrolled to ' + scrollY; })()
```

Read the injection's return value before the screenshot: "selectors missing" → fix the script
from the error; "layout shifted" → move the next-larger block; "already applied" → the test
dies. One second call is allowed, never a third; if it also fails, build the component as
`render: "html"` instead. The screenshot must show the dev notes' change and nothing else. A
popup that opens after `settle.js` ran (a sign-up dialog on a timer) gets one extra
`javascript_tool` item that clicks a control whose text or aria-label is "Close dialog", never
an Accept. Reload the tab afterwards.

Never inject on a checkout page past the cart, never log in, and dismiss nothing but cookie
banners and marketing popups.

## Probe the desktop width first (only when desktop shots run in the built-in browser)

Skip this section when Chrome is taking the desktop shots: Chrome's window is already a full
desktop. Run it once, before the first desktop call, only when Chrome is not connected, or when
desktop shots fell back to the built-in browser mid-run.

Every theme switches from its mobile layout to its desktop layout at its own breakpoint, and the
pane is too small to show a full 1366px desktop, so a desktop shot needs the smallest width at
which this store serves its desktop layout. Find it in one `browser_batch` on the run's tab: for
each width in 640, 768, 801, 901, 1025, 1201 (height 540), run `resize_window` then the check
below, which returns `"<width>: desktop"` or `"<width>: mobile"` (a `burger` is a short-labelled
menu button near the top of the page; `links` counts visible header links). No navigation: media
queries re-evaluate on resize.

```js
(() => {
  const vis = (e) => { const r = e.getBoundingClientRect(); const c = getComputedStyle(e); return r.width > 1 && r.height > 1 && c.display !== 'none' && c.visibility !== 'hidden'; };
  const id = (e) => (e.getAttribute('aria-label') || '') + ' ' + e.className + ' ' + e.id;
  const burger = [...document.querySelectorAll('button, a, [role="button"]')].find((e) => /menu|hamburger|burger|toggle/i.test(id(e)) && !/search|cart|account|currency|filter|sort|dropdown|submenu|sub-menu/i.test(id(e)) && (e.innerText || '').trim().length < 12 && vis(e) && e.getBoundingClientRect().top < 200);
  const links = [...document.querySelectorAll('header a[href], nav a[href]')].filter((a) => vis(a) && a.getBoundingClientRect().top < 400 && (a.innerText || '').trim().length > 1).length;
  return innerWidth + ': ' + (!burger && links >= 4 ? 'desktop' : 'mobile') + ' (burger ' + !!burger + ', links ' + links + ')';
})()
```

Take the smallest width that returns `desktop` and add 20px (it keeps the page clear of the
breakpoint): that is the run's desktop width, at height 540 (record it in `walkthrough.json` as
`meta.desktopPreviewWidth`). Never 1366×900 there (a scaled-down window comes back as a tiny page
in the corner of a mostly blank screenshot), and never the responsive `"desktop"` preset (in a
narrow pane it is about 500px wide and the theme serves its mobile layout). If none of the widths
returns `desktop`, or the smallest is above 1100 (the pane would scale it down too far), no
desktop shot is taken there, and the caveat reads "the browser pane was too narrow for the
desktop layout". Reset the tab with preset `"desktop"` at the end of the batch.

## Busy pages and background tabs

Two things stop a screenshot even when everything else is right. Either way a surface gets one
retry in a browser, never a third call; the one exception is a desktop surface, which gets one
call in the built-in browser after its two Chrome calls. Name a cause in a caveat only when a
tool result showed it (the `settle_capture` key or the screenshot step's error text); never
infer one from `testingTools` or from what is loaded on the page.

**The page never settles.** Testing tools (Optimizely, VWO, AB Tasty and similar) can hide the
page with an anti-flicker snippet until their experiments load, and autoplaying heroes,
carousels and videos keep the frame changing. The `settle_capture` stage (in `settle.js` and
`capture.js`, after `dismiss_consent`) removes a hiding style a testing tool left in place,
unhides `html`/`body`, finishes or pauses animations, turns off transitions, pauses videos and
stops carousel autoplay. It does not disable the testing tool, so an experiment already running
on the surface still shows, as it would for a shopper in that bucket. It returns JSON naming what
it changed. A page whose main thread stays blocked by its own scripts is not fixed by this: the
retry uses a 10-second first wait instead of 4, and if that also fails the shot is not taken,
with the caveat "the page did not finish loading in time".

**The tab is not in front.** The `settle_capture` stage reports it as `"tabHidden": true` (with
`visibility` showing the state); the screenshot after it then fails and the batch stops there.
Read that result before the error.

- **Built-in browser:** the browser pane is hidden (something else is open in the app's side
  panel) or closed. Attended: call `Claude_Browser__tabs_context` (its last line says whether the
  pane is displayed, hidden, or not open). Hidden → ask in one line to bring the browser back
  (Cmd+Shift+B on Mac, Ctrl+Shift+B on Windows, or close what is open in the side panel and click
  the globe icon) and keep it showing for about a minute, then retry. Not open → retry on a new
  tab from `preview_start`. Unattended: one retry on a `tabs_create` tab; still hidden → the
  remaining shots are not taken, with the caveat "the browser pane was hidden".
- **Chrome:** Chrome captures only a tab that is visible in its window, so a tab behind another
  tab, in a minimized window, or in a window on another desktop cannot be screenshotted, and no
  script can bring it forward. Attended: ask in one line to click the tab in Chrome and keep it
  in front for about a minute, then retry; one request covers every hidden surface, and it is
  never asked twice. Unattended: the retry opens a fresh tab with `tabs_create_mcp` first.
  A retry that still reports `tabHidden`, attended or not: stop using Chrome for the remaining
  desktop shots and take them in the built-in browser at the probed width (above), with a caveat
  saying the desktop shots were taken in the built-in browser because the Chrome window was in
  the background. Without the built-in browser they are not taken, with the caveat "the browser
  tab was in the background".
