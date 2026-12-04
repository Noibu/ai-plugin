# Reference capture (prep step 3)

The capture is the prototype's visual truth: block screenshots of the live page plus the facts
needed to rebuild its interactive parts. It runs whatever the source (code-first prototypes use
it as the reference the code-built page is checked against, and as the fallback for any block
that fails). Storefront only, logged out, with an empty cart.

## Which browser and viewport

Same rules as the rest of the skill (`references/finder/browser.md`):

- **Mobile prototype** (the test targets Mobile, or its evidence is mobile): the built-in
  browser, `resize_window` preset `"mobile"` before `navigate`, so the page loads as a phone.
- **Desktop prototype**: Claude in Chrome on its desktop tab, no resize (the built-in browser at
  the probed desktop width only when Chrome is not connected: `references/preview.md`, "Probe the
  desktop width first").
- Reuse this chat's finder tab for that browser when it is still open; otherwise open one
  (`preview_start` with the surface URL, or `tabs_context_mcp` with `createIfEmpty: true`).
- When the finder's cart round trip ran in this tab, `clear_cart.js` already ran; if unsure, run
  it first so the header shows no cart count.
- No browser at all → the composed page (README.md, prep step 3). Say so in the first reply.

The surface URL is the test's `surface` (for a product test, the top product page the finder
read; on a multi-market store, the top market's prefix).

## Call 1: read the page (one `browser_batch`)

navigate → wait 4 seconds → `scripts/walkthrough/capture.js` with its chunk items (read
`(window.__nw||'').slice(900*k, 900*(k+1))` for k = 1 to 13 in the same call).

`capture.js` is one paste, the whole file as it reads. It runs five stages in order
(`dismiss_consent`, `settle_capture`, `probe_theme`, `capture_blocks`, `shoot_prep`) and
returns one JSON object with a key per stage. `Read` it and `shoot_header.js` when the capture
starts; no other walkthrough file is needed for the surface.

**The `probe_theme` key says `contaminated: true`** (the tab shows a Shopify preview theme, often
left over from an earlier run in the shared browser profile):
- Say in one line that the browser shows an unpublished theme ("<themeName>"), then ask once with
  `AskUserQuestion`: `Switch to a clean view (Recommended)` or `Use this view anyway`.
- Clean view: navigate to the surface URL with `?preview_theme_id=` (empty) appended, wait, run
  `capture.js` again (the first capture described the wrong theme). Still contaminated → take the screenshots in Claude in Chrome (the
  person's own Chrome profile) and say so; with no Chrome, carry on and add the caveat "Captured
  on the unpublished theme <name>, not the live theme."
- Always record `theme` (`{name, role, contaminated}`) in `capture.json` and name it in the
  `captureLine` when it was not the live theme. Shopify's preview toolbar is hidden for the shots
  by the `shoot_prep` stage; say so in the `captureLine` when it was present.

**Write `capture.json`** with Bash from the chunks, unedited: the `capture_blocks` key's object, plus
`theme` from the `probe_theme` key, plus `positions` from the `shoot_prep` key. Check it before shooting:
- at least one block, and the blocks the design will touch (the `buybox` block with an
  `atc` item for a sticky bar; the block a `custom` component replaces or sits next to). A block
  the design needs that the capture missed gets one fix-up `find` and a re-run of
  Call 1 from its `navigate` (a reload first, because `shoot_prep` has already hidden the
  overlays); still missing → place the `custom` component next to the nearest captured
  block instead;
- `overlays[]`: a `native-sticky-atc` with `visible: false` is a candidate **dormant native
  component**; the scroll pass below settles it.

## Call 2: scroll and shoot (one `browser_batch`)

The `shoot_prep` stage already hid every fixed overlay except the header (visibility only, so the
coordinates hold) and scrolled to the top. Then:

1. full-scale `computer` screenshot (the header shot, at scroll 0; never pass `scale`);
2. `shoot_header.js` (hides the header for the rest of the shots);
3. for each position in `positions`: a `javascript_tool` item
   `(() => { scrollTo({ top: <y>, behavior: 'instant' }); return String(scrollY); })()` →
   wait 1 second → full-scale `computer` screenshot. Record the returned `scrollY` (the real
   value; the last position is clamped by the browser);
4. when `overlays[]` lists a native component, a last `javascript_tool` item that, for each
   recorded position, scrolls there and reports whether that selector is visible
   (`getClientRects().length > 0` and computed `visibility` is not `hidden`, ignoring the
   `data-nb-shoot-hidden` capture style), returning `{selector: [visible at each position]}`;
   store it on the overlay as `visibleAtScroll`. A native component that is never visible at any
   position is **dormant**: record it as `dormantNative` in `context.json` and pass it to the seed
   (README.md, prep step 5). One that becomes visible means the variation already exists: the
   test dies here, and the reply says so in one line.

Long pages: one call holds about ten screenshots; split longer pages into two calls in the same
message. Cap at 20 positions; blocks below that are dropped from the prototype and
`capture.json` notes it.

Copy each screenshot into `prototype/<key>/shots/` (built-in browser: the path on the result's
`[Image: source: …]` line; Chrome: `save_to_disk: true` and the path it names) as
`header.jpg`, `s0.jpg`, `s1.jpg`, …, and add to `capture.json`:
`"headerShot": "shots/header.jpg"`, `"shots": [{"file": "shots/s0.jpg", "scrollY": 0}, …]`.

Then reload the tab (to drop the capture style) and leave it on the surface.

## Borrowed elements (when the design needs something from another page)

When the variation reuses an element the surface doesn't show but the store shows elsewhere
(express checkout buttons from the cart or the drawer, review stars from another product, a badge
from the home page), capture it there in the same tab, after the surface's shots:

1. navigate to the page that shows it (the cart page after `add_to_cart.js` for cart-only
   elements, and `clear_cart.js` afterwards; the first checkout step is observation only, no
   field is ever filled) → wait 4 seconds → `settle.js` (`dismiss_consent`, then `settle_capture`);
2. `find` the element and scroll it into view; full-scale `computer` screenshot;
3. crop it with Pillow to the element's rect (from the `find` result or a
   `getBoundingClientRect()` read), and save it as `prototype/<key>/shots/borrowed-<name>.jpg`;
4. record in `capture.json` `borrowed[]`: `{name, page, selector, file, note}` (for example
   "Shopify dynamic checkout buttons on /cart: Shop Pay, PayPal, Google Pay as shown to this
   browser").

What the crop shows is what Shopify (or the payment provider) chose for this browser; say so in
the design questions when it matters.

## Slice

`python <skill-dir>/scripts/prototype/slice.py prototype/<key>` writes `header.jpg`,
`blocks/<id>.jpg` and `thumb.jpg` (the product image, for a bar that shows it) and marks every
block `render: "image"`. Code-first prototypes then replace passing blocks with `render: "code"`
(`build-from-code.md`). Needs Pillow; if it is missing, `pip install pillow` in the workspace.

Size budget: the finished page stays under 3.5 MB; `build_prototype.py` warns when it doesn't.
Drop the footer block first, then other low-value blocks below the tested area.

## Selector and reading pitfalls (from the Noibu Shop session)

- Scope the buy box to the product information region (`.product-information`,
  `product-component`, `main form[action*="/cart/add"]`); never `[class*=card]` from the root
  (`<body class="… card-hover-effect-lift">` matches it).
- Never read `el.id` on something that may be a `<form>` (an `<input name="id">` shadows it);
  use `getAttribute('id')`.
- Prefer ids and data attributes; avoid hashed classes and numeric ids
  (`references/site-validation.md`).
- A component in the DOM is not a component on the page: decide "already exists" by visibility
  at some scroll position in the target viewport, never by presence.
