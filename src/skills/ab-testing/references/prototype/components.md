# Components: how any test becomes a working prototype

**Every test gets a prototype.** Every ranked test, every draft, and anything the person
describes on route B: the "Preview test and create prototype" button is on every new test's
card, a draft is previewed by typing ("preview draft <id>"), and route B always opens a prototype. The skill never answers "this one can't be prototyped".
What changes from test to test is only *how* the variation is drawn.

Pick the first design from this table, top to bottom; the first row that fits wins:

| The change | Component | Why this one |
|---|---|---|
| Keeps the page's own add-to-cart on screen (sticky add to cart) | `sticky-bar` | Mirrors the real button and its states, with validated props |
| Reorders whole sections | `move-block` | Moves captured blocks as they are |
| Adds one short line, badge or banner of site copy next to a section | `insert-block` | Styled from the captured tokens |
| Changes a label | `replace-copy` | Patches the label in place |
| **Anything else** (a bar or drawer with other content, quick add on cards, a new section, a carousel, a filter or sort control, a redesigned block, a modal, a progress bar, a changed layout inside a block, a different gallery, several changes at once) | `custom` | Authored HTML, CSS and a small script, drawn on the real page |

A variation can mix components (a `custom` bar plus a `move-block`). When a library component
fits only part of the change, use it for that part and `custom` for the rest.

## `custom`

The run writes the variation as a small piece of HTML with its CSS and, when it needs behavior,
a short script. The page builder places it on the captured page, scopes its CSS to it, and runs
the script with a sandboxed helper. Three placements:

- **`replace`** a captured block (`blockId`): the block's screenshot (or code) is hidden in that
  version and the authored markup shows in its place. Use for anything that changes inside a
  block: quick add on product cards, a redesigned buy box, a new gallery, a different grid.
- **`insert`** before or after a block (`anchorId`, `position`): a new section or row.
- **`overlay`** on top of the page (`position`: `bottom`, `top`, `center`, `bottom-right`,
  `bottom-left`) with a `trigger` (`from-load`, `after-buybox`, `after-scroll-px`,
  `after-scroll-pct`, `cart-not-empty`): bars, drawers, modals, floating buttons, reminders.
  Bottom and top overlays push the page's padding like the sticky bar does, and the chat bubble
  moves above a bottom one.

**Make it look like the store, not like Claude.** Build the markup from the store's own parts:
the fonts, colors, radius, letter spacing and button styles in `capture.json` `tokens` (and, in
tiers 1 and 2, the theme's real class names and CSS), product titles, prices and labels read from
the page (`copy`, block `text`, `siteCopy`), and images cropped from the block slices (save a crop
next to the slices with Pillow and reference it with `render: "shot"`, or embed it as a data URI
in the HTML). A replaced block should be indistinguishable from the original except for the
change.

**Real elements, never drawings.** Anything branded or provided by a third party (express
checkout and wallet buttons such as Shop Pay, Apple Pay, Google Pay and PayPal, card logos,
buy-now-pay-later messages, review stars and widgets, trust badges, chat launchers) is never drawn,
retyped or imitated in HTML. Find where the store already shows it (`capture.md`, "Borrowed
elements"): the cart page, the cart drawer, another product, the first checkout step. Crop it from
that screenshot and use the crop (`{img:shots/borrowed-<name>.jpg}` in the HTML). If the store
shows it nowhere, say so and ask before going on (README.md, prep step 4, design questions): a
clearly labeled neutral placeholder ("Express checkout buttons appear here") is the only
fallback, never a fake logo. `validate_spec.py` rejects payment brand names written as copy and
drawn brand marks.

**Placeholders** the builder fills: `{img:<path>}` (an image in the prototype folder, inlined), `{cartCount}` (live, follows the simulated cart),
`{productTitle}`, `{price}`, `{atcLabel}` (from the capture).

**Behavior** goes in `js`, run once as `function (root, NB) { … }` where `root` is the
component's element. The helper `NB`:

| Call | Does |
|---|---|
| `NB.add()` | adds to the simulated cart through the page's own add-to-cart (counts as "added with the variation") |
| `NB.cart()` | the simulated cart count |
| `NB.toast(text)` | shows a short message in the phone, for actions the prototype doesn't model ("Opens checkout (prototype, not the real store)") |
| `NB.on(fn)` | `fn('render')` after every redraw, `fn('scroll')` on scroll |
| `NB.version()` | the version on screen (`A`, `B`, …) |
| `NB.scrollTo(blockId)` | scrolls the phone to a block |

Scripts never make requests, store anything, read cookies, open windows or navigate
(`validate_spec.py` rejects `fetch`, storage, `location`, `window.open`, external URLs, `eval`).
HTML and CSS have no scripts, frames, forms, inline handlers or external URLs.

**Copy in `custom`.** Every piece of visible text in the HTML must be on the captured page, or
declared in `copy[]` with its source: `site-copy` (on the page), `user` (the merchant typed it;
claims follow the copy rules in `edit-engine.md`), or `skill` (a short neutral label the run
wrote: at most four words, no numbers, no claims: "Check out", "View cart", "Add to cart").
Numbers that change (the cart count) use placeholders, not literals.

**`render: "shot"`** draws the variation as a screenshot instead of markup: inject the change on
the live page with the recipe in `references/preview.md` ("Injecting a change on the live page":
one injection script from the recorded selectors, one screenshot at the block's scroll position), crop the
block with Pillow, save it as `prototype/<key>/shots/<name>.jpg`, and set `img`. Use it when
the change is easiest to make on the real page and needs no interaction; add hotspots with a
second `custom` overlay if a tap should do something.

`describe` is one plain sentence of what the shopper sees; it becomes the version's description,
"What to change" and the dev notes, so write it for a merchant.

## When there's no capture

- **No browser, but code is connected (tiers 1 and 2):** compose the surface from the code
  (`build-from-code.md`) as `built/mock.html`; the builder shows it as the page and every
  component works on it. The `builtFrom` line says it was built from code without a live check.
- **No browser and no code:** write `built/mock.html` as a simple, clearly labeled page outline
  of the surface (header, the blocks the data and the test name, the tested area in detail), in
  neutral styles, and say in the first reply: "I couldn't open your store, so this prototype
  uses a simplified outline of the page." The variation still works on it.

## Fast path vs `custom`

The four library components are faster to edit (a few validated props) and carry the strongest
guarantees. `custom` costs more per edit (the run rewrites markup) but has no limits. An edit that
outgrows a library component ("make the sticky bar show the last viewed products too") converts it
to `custom` in one op: `remove` the old component, `add` the custom one that reproduces it plus
the change.

## Seed defaults

| Test says | Seed |
|---|---|
| Sticky add to cart, bar after scrolling past the button | `sticky-bar`, `trigger.mode: after-buybox`, `position: bottom`, `show: {title: true, price: true}`, `cta.label: inherit`, `cta.style: inherit`, `style: {background: inherit, border: top, shadow: true}`, `avoid: ["chat"]` |
| Move X above / below Y | `move-block` |
| Add the shipping / returns line by the button | `insert-block`, `kind: text`, the exact line from `siteCopy` or the policy read, `source: site-copy` |
| Change the button text to … | `replace-copy`, `source: user` |
| Check out reminder once the cart has something | `custom` overlay `bottom`, `trigger: cart-not-empty`, `{cartCount}` and a Check out button that toasts; spec `scenarios` is not needed (the builder adds "Put an item in the cart") |
| Quick add on collection cards | `custom` `replace` of the grid block, cards rebuilt from the grid's slice crops and text, each button calling `NB.add()` |
| Anything else | `custom` with the placement that matches where the shopper sees it |

A dormant native component found by the capture or the code (`dormantNative`, a
`native-component` codeRef) sets `implementation: "native"` and its real props where they map.

## Scenarios

`spec.scenarios` adds buttons to the "Try it" panel for states the person needs to reach:
`{label, action}` with `add-to-cart`, `reset-cart`, `top` or `scroll:<blockId>`. Add one whenever
the variation only shows in a state the page doesn't start in (a full cart, a scrolled position,
a section far down).
