# Live-site read (two batches, bundled scripts, goal-scoped, no screenshots)

Purpose: confirm or kill every data-derived candidate before it reaches the
output. For each candidate the read answers three things: (1) does the
variant I want to test already exist? (2) is the problem actually a defect
rather than a test? (3) what does this surface really contain, so the "Why
this test" and Dev notes lines are accurate and the prototype's components can be
written blind from recorded selectors?

The read is done by the main run and never owns a round trip of its own:
**Batch A** (homepage and policies) goes in the Block 3 message next to the
Batch 1 queries, and **Batch B** (the goal's surfaces, at the URLs Batch 1
named, one `browser_batch` call per page) goes in the Block 4 message next
to the Batch 2 queries. Each
surface is read by a bundled script from `scripts/walkthrough/` that
returns a small JSON object; nothing is authored by hand, nothing is read
with `get_page_text` on a big page, nothing is scrolled to be read, and
nothing is screenshotted (the prototype capture shoots the page at the
same scroll position, which is the only kind of before image that is any
use). The scripts never throw (a missing element is a `null` or `"absent"`
in the JSON, a crash is a `scriptError` field), so a batch never stops on
a site's quirks — only a navigation that lands somewhere unexpected stops
it, and the fix-up rule below covers that.

The read runs at desktop size in either browser (in the built-in
browser, every read call starts with `resize_window` `{"width": 1366,
"height": 900}`, since the pane's own width is narrower than a desktop
and some themes switch to a tablet layout there). Never make
mobile-layout claims from this read; use the scroll/click query data for
those. Mobile is looked at only in the built-in browser's mobile prototype
captures (`references/prototype/capture.md`).

Tool names below are Claude in Chrome's; when the run uses the built-in
browser, use the equivalents from the table in `references/finder/browser.md`
(the `browser_batch` items and the scripts are identical).

## The scripts (`scripts/walkthrough/`)

Each file is one paste into `javascript_tool`'s `text`, the whole file
unchanged, on the surface named. `Read` the ones the goal needs in Block 2
(they depend only on the goal), all in one message, and nothing else from
the folder: a prototype capture reads its own files when one is asked for.
The JSON a file returns is the record of that surface.

Stages that always run together on one page are built into one **bundle**:
one paste that runs them in order and returns one JSON object keyed by
stage name. A bundle carries the shared helpers once, so it is much
shorter than its stages pasted separately; never paste a bundle's stages
one by one when the bundle fits.

| Bundle | Run on | Stages, in order |
| --- | --- | --- |
| `home.js` | homepage (Batch A) | `probe_theme` → `read_home` → `read_policy` |
| `pdp_cart.js` | the product page, **cart path only** | `read_pdp` → `add_to_cart` |
| `settle.js` | any page about to be screenshotted | `dismiss_consent` → `settle_capture` |
| `capture.js` | the prototype's surface | `dismiss_consent` → `settle_capture` → `probe_theme` → `capture_blocks` → `shoot_prep` (`references/prototype/capture.md`) |

What each stage does and returns:

| Stage | Run on | Returns |
| --- | --- | --- |
| `read_home` (in `home.js`; alone as `read_home.js` for the narrow pass) | homepage | platform, storefront served (`Shopify.country`/currency, first price seen, `routeRoot` and `pathPrefix` for market routing, `multiMarketHint`), `testingTools` (third-party experimentation tools detected from globals and resource hosts), announcement bar verbatim, hero + CTA, search, sections below the fold with y offsets, footer policy links, cart URL, **a mid-priced in-stock product** (Shopify `/products.json`; the fallback when #5 names no product page), selectors + block containers, what the overlay dismiss did |
| `read_policy` (in `home.js` only) | homepage, right after `read_home` | fetches the same-origin shipping / returns / FAQ pages without navigating (Shopify canonical `/policies/*` first, then footer links): per page the title, `notFound`, the opening line, and the sentences stating thresholds, fees, delivery times, windows, conditions, verbatim; plus `offSiteLinks` (help centers, returns portals) it did not read |
| `read_pdp` (in `pdp_cart.js`; alone as `read_pdp.js` when the goal has no cart path) | the product page | title, price, in stock, above-the-fold checklist, CTA text + disabled state, variant selector, shipping/returns copy near the buy box verbatim (or `"absent"`), express pay, third-party widgets, selected variant id, selectors + containers |
| `read_collection.js` | the top collection page | item count, default sort + options, filters, cards sample, **quick add on cards** (if it exists, any "add quick add" candidate dies), merchandising/search platform, card selectors + containers |
| `dismiss_consent` (in `settle.js` and `capture.js` only) | any page | closes the consent banner (decline only) and popups; the `read_*` stages already do this, so it runs only before a screenshot |
| `settle_capture` (in `settle.js` and `capture.js` only) | any page about to be screenshotted | reveals a page an anti-flicker snippet hides, stops motion, reports a background tab (`references/preview.md`, "Busy pages and background tabs") |
| `probe_theme` (in `home.js` and `capture.js`; alone as `probe_theme.js` for a re-check or the narrow pass) | first navigation of a read or a capture | is the tab on the live Shopify theme? `{themeName, themeRole, previewBar, liveThemeId, contaminated}` (`references/finder/browser.md`, preview-theme guard) |
| `capture_blocks`, `shoot_prep` (in `capture.js` only), `shoot_header.js` | the prototype's surface | the prototype's reference capture: blocks, items, tokens, overlays, scroll positions (`references/prototype/capture.md`) |

Every file is self-contained (it carries the helpers it uses), so the
files run in any order, in any tab, and a store's CSP cannot break the
read. They are generated from `scripts/walkthrough/src/` by `build.py`,
which also decides the bundles and drops comment lines; edit the sources
and rebuild, never the generated files. Keep any ad hoc
script free of the word "cookie" and of `innerHTML` / `script[src]` dumps:
the browser tool's content filter blocks scripts that look like they read
cookies or page source. Say "consent banner".

## Which files each goal reads

`Read` these in the readiness message, once the goal is known: the goal's
own file (which results decide its candidates, its optional query, and
its Batch B calls) and the scripts its site read pastes. Paths are under
`references/goals/` and `scripts/walkthrough/`.

| Goal | Goal files | Scripts |
| --- | --- | --- |
| Add to cart rate | `add-to-cart.md` | `home.js`, `read_collection.js`, `read_pdp.js` |
| Checkout starts | `checkout-starts.md`, `cart-path.md` | `home.js`, `pdp_cart.js`, `read_cart.js`, `clear_cart.js` |
| Checkout completes | `checkout-completes.md`, `cart-path.md` | the checkout-starts set plus `click_checkout.js`, `read_checkout_entry.js` |
| Product page views, Collection page views, Viewed page: \<URL\> | `page-views.md` | `home.js`, plus what that file names for the pages picked |
| Bounce rate on page (once live) | `bounce-rate.md` | `home.js`, plus `read_pdp.js` or `read_collection.js` for a product or collection goal |
| All goals | `all-goals.md`, `add-to-cart.md`, `checkout-starts.md`, `page-views.md`, `cart-path.md` | `home.js`, `read_collection.js`, `pdp_cart.js`, `read_cart.js`, `clear_cart.js` |

The product page is the top `/products/` URL by visits in #5 (mobile and
desktop lists agree often enough; take mobile's when they differ, it is
most of the traffic). When #5 lists no product page, use
`read_home.product.url`. The collection page is the top `/collections/`
(or the platform's listing path) URL in #5; never the store's "shop all"
link, which is a dead or empty page on some themes. The cart URL comes from
`read_home.cartUrl`.

## How a script returns its result (read this before writing a batch)

The browser tool cuts any single result over 1,000 characters and blocks
results that look like query strings or base64. The scripts are built for
that: each one sanitizes its JSON, caps it at 3,600 characters (trimming the
longest arrays first), stashes it in `window.__nw`, and returns **chunk 1 of
900 characters**, prefixed `[chunk 1/N]` when there is more. So every
single `read_*` script in a batch is followed by three tiny chunk items:

```
{"name":"javascript_tool","input":{"action":"javascript_exec","tabId":T,"text":"(window.__nw||'').slice(900,1800)"}}
{"name":"javascript_tool","input":{"action":"javascript_exec","tabId":T,"text":"(window.__nw||'').slice(1800,2700)"}}
{"name":"javascript_tool","input":{"action":"javascript_exec","tabId":T,"text":"(window.__nw||'').slice(2700,3600)"}}
```

Unused chunks come back empty, which costs nothing. Concatenate the chunks
(drop the `[chunk 1/N] ` prefix) and the JSON is whole. The small scripts
(`add_to_cart`, `click_checkout`, `clear_cart`) usually
fit in one return; give `add_to_cart` and `clear_cart` the chunk items
anyway, never `click_checkout` (it navigates, and a read during navigation
errors the batch).

**A bundle returns one object for all its stages**, `{"probe_theme": {…},
"read_home": {…}, "read_policy": {…}}`, chunked the same way, so it needs
more chunk items, written once after the bundle: the same item with
`slice(900*k, 900*(k+1))` for k = 1 to the number on the file's first line
(8 for `home.js` and `pdp_cart.js`, 1 for `settle.js`, 13 for
`capture.js`). A stage that failed shows as `{"scriptError": …}` under its
own key and the other stages are still there; a stage whose result could
not be kept whole shows as `{"capped": true}`. Never store the result anywhere else, never read it
back in other slice sizes, and never re-run a script to "see the rest".

## The two batches

**Time limit: one page per call.** A `browser_batch` call that runs past
about a minute returns nothing at all (every result in it is lost), and
Chrome keeps executing the rest of it, so the next browser call waits
behind it. Several `browser_batch` calls in ONE message run one after
another in the order written, each with its own limit. So a batch is
never one big call: it is one call per page (navigate, wait, that page's
scripts with their chunk items, 15 to 30 seconds), all written in the
same message. One call failing does not stop the calls after it.

**Tab:** the readiness message opened it (`preview_start` in the
built-in browser, `tabs_context_mcp` with `createIfEmpty: true` in
Chrome) and returned its id. Use it in every batch item; one tab for the
whole read and the prototype captures. Never close it during the read: closing a group's last tab
removes the group, and a new tab costs a round trip of its own.

**Writing the items.** Put each script into its item's `text` exactly as
the file reads; the tool call's own JSON string escaping is the only
change. Never build the batch JSON with Bash or Python and copy it back:
the output has to be typed into the call again, which doubles the
payload, and long outputs come back truncated.

**Batch A — homepage and policies** (Block 3, beside the Batch 1 queries),
one `browser_batch`: *(built-in browser only: `resize_window` 1366×900)* →
`navigate` store URL → `computer` wait 3 → `home.js` + 8 chunk items. Its
`probe_theme` key is the preview-theme guard
(`references/finder/browser.md`). `read_home`
dismisses the consent banner and popups first (decline only, never accept;
a banner with no decline control is left and noted). Its result gives the
platform, the storefront served, the cart URL, the testing tools and a
fallback product.

**Batch B — the goal's surfaces** (Block 4, beside the Batch 2 queries),
URLs from Batch 1 #5 prefixed with the store origin. Which surfaces is in
the goal's file. One `browser_batch` call per surface, written in this
order in the one message:

1. Collection: `navigate` collection URL → wait 3 → `read_collection` +
   chunks.
2. Product page: `navigate` product URL → wait 3 → *(cart path)*
   `pdp_cart.js` + 8 chunk items, or *(no cart path)* `read_pdp.js` + 3.
3. The cart path (cart, checkout entry, clear), for the goals that have
   one: `references/goals/cart-path.md`.

A specific-page goal is one call on that URL with the fitting script.
The tab stays open for the prototype captures.

**Fix-up rule.** A call stops at its first failing item and returns
everything before it, a call that timed out returns nothing, and a script
can come back with a `notes` entry or a `null` where a candidate needs a
fact. Each surface may get ONE fix-up call, no more, and all fix-ups go
in one message. Do not spend calls diagnosing tabs after a timeout; the
fix-up call itself shows whether the tab is still there:
- A call timed out, or every call after a timed-out one came back empty:
  redo those surfaces, one call each (the cart path has its own rule
  for a lost add: `references/goals/cart-path.md`).
- A result came back `[BLOCKED: ...]` (the browser tool's content
  filter): do not re-run the script or read its chunks another way.
  Record `blockedByBrowserTool` for it.
- Navigation errored or a script returned `scriptError` mentioning a
  destroyed context: the site navigated on its own (a theme that redirects
  to the cart on add, a region redirect). Continue from the next surface.
- `read_policy` returned `notFound` for every page: `navigate` to the best
  same-origin footer link from `read_home` and `get_page_text` it (policy
  pages are short); that is the one case `get_page_text` is right.
  Off-site help centers (`help.<domain>`) are listed in `offSiteLinks`;
  read one only if the same-origin pages said nothing about shipping.
- `read_collection` recognized no cards, or `read_pdp` returned a null
  title or price: one `find` for that element ("product card", "price
  next to the add to cart button") in the fix-up call, and record the
  selector it returns. Never re-author the whole read.
Do not open a second fix-up for the same surface; what is still missing goes
on the page as a caveat, and the prototype capture's scroll pass is the last
look (a candidate the before shot contradicts is dropped there).

## What to look at in the results (the validation itself)

- **Storefront served.** Stores localize by IP: a browser in Canada sees CAD
  prices, different thresholds, and different copy from the US traffic that
  dominates the data. Compare `read_home.storefront` with where most
  sessions come from (Batch 1 device baseline grouped by COUNTRY_CODE if in
  doubt); if they differ, say so in the data line, and never report
  a threshold mismatch between two surfaces as a defect until both were
  read in the same storefront.
- **Market served.** `read_home.storefront.pathPrefix` and `routeRoot` say
  which market the browser landed in on a locale-routed store
  (`/en-gb/`, `/fr-fr/`); `multiMarketHint` is true when the store routes
  by locale at all. Compare them with the data's top market and decide
  whether a Phase 2 read under another prefix is needed (`references/finder/phases.md`,
  "Multi-market stores").
- **Other testing tools.** `read_home.testingTools` lists experimentation
  tools loaded on the page (Optimizely, VWO, Convert, AB Tasty,
  Kameleoon, Dynamic Yield, Intelligems, Shoplift, Visually and similar). An
  entry is not a defect and kills nothing; it goes on every card's overlap
  line and in the caveats so the card can say the surface may already carry
  someone else's test.
- **Announcement bar vs policy.** The bar often states a shipping threshold;
  the policy page is the statement of intended behavior. Where they
  disagree, that is a "Fix first" defect, and the policy's number is the one
  used in variants. Where the policy is silent on a threshold the bar
  advertises, the bar is the best available statement and the silence is
  worth one clause.
- **What already exists.** Free-shipping progress in the drawer or cart,
  a promo field (even behind a toggle), express pay, quick add on cards,
  shipping copy near the buy box, an upsell block: each of these present
  kills the candidate that would "add" it. This is the #1 reason the read
  exists. **Already exists means visible:** a feature counts only when a
  shopper can see it at some scroll position in the target viewport. A
  component that is in the DOM but never shows (the Noibu Shop theme's
  `sticky-add-to-cart__bar`, present and never visible on a mobile PDP) is a
  **dormant native component**: keep the candidate, record `dormantNative`
  (selector and what it is) in the test's `handoff`, and let the prototype
  and Stage 2 reuse it. The converse is not safe either: `"absent"` or `null`
  can be a selector miss on an unfamiliar theme, so a candidate that exists
  only because a field came back empty is confirmed by the fix-up `find`
  (or the prototype capture's scroll pass) before it ships.
- **Defects.** A disabled or sold-out CTA on a top product, a cart that did
  not take the add, a policy page that 404s, consent banners with no
  decline control covering the fold, copy contradicting policy, a dead
  "shop all" page: defects, not tests.
- **Selectors and block containers** come back with every element the
  scripts record (`selector`, `block`, `column`). Previews move the block,
  not the inner element, and having them recorded is what lets the prototype
  phase write every injection script blind. If a candidate touches an
  element no script records, run one `find` for it during the fix-up
  batch rather than a later browser visit.

## The record (`walkthrough.json`)

The JSON each script returned **is** the record of that surface. In the
Phase 4 message, write `walkthrough.json` in the working
directory: one key per stage name (`probe_theme`, `read_home`,
`read_policy`, `read_pdp`, `read_collection`, `read_cart`, `add_to_cart`,
`read_checkout_entry`, plus any Phase 2 read under its stage name or
`find:<what>`), each value that stage's JSON with chunks concatenated and
nothing edited (a bundle's object already has one key per stage: its keys
go in as they are), plus a `meta` key: `{"storeUrl", "surfaces": {"home":
"/", "collection": "/collections/x", "product": "/products/y", "cart":
"/cart"}, "fixUps": ["..."], "couldNotComplete": ["..."] or [],
"cartState": "cleared and verified" | "never added" | what remains}`.
`scripts/build_page.py` reads this file to put selectors and site facts
into `candidates.json`, so nothing from the read is retyped. Do not
summarize the JSON anywhere in prose: summarizing ("has free shipping
messaging") loses the threshold and the selectors.

## Selector pitfalls

- Scope product reads to the product information region (`.product-information`,
  `product-component`, `main form[action*="/cart/add"]`); never `[class*=card]` from the root
  (`<body class="… card-hover-effect-lift">` matches it).
- Never read `el.id` on something that may be a `<form>`: an `<input name="id">` shadows it. Use
  `getAttribute('id')`.
- Prefer ids and data attributes; avoid hashed classes and numeric ids.
- When the tab shows Shopify's preview toolbar (`#PBarNextFrameWrapper`), it is hidden for any
  screenshot and the capture line says so.

## Conduct

- Do not check out, create accounts, enter personal data, or interact with
  payment surfaces. The checkout-entry stop observes the first step and
  enters nothing; if it shows nothing without data entry, skip it and rely
  on the funnel numbers, saying so. Adding/removing one cart item is the
  maximum state-changing action, it happens only on cart and checkout goals,
  and it must be reverted and disclosed.
- Decline non-essential tracking when a consent banner appears (the scripts
  do this). If the banner offers no decline control, leave it unanswered and
  work around it; never click Accept on someone else's store.
- Avoid clicking elements that trigger browser-native dialogs.
- If no browser is available (neither the built-in browser nor Chrome),
  run what you can, mark every structural claim as inferred-not-observed,
  and let a `caveats` line suggest running from the Claude desktop
  app with Claude in Chrome connected, where the built-in browser does the
  read and the mobile previews and Chrome the desktop previews.
