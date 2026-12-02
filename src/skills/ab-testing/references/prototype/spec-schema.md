# The design spec (`prototype-spec.json`)

The editing surface. Natural-language edits become typed patch ops on it; `validate_spec.py`
checks every version before anything is built. Never write `prototype-spec.json` by hand: use
`validate_spec.py init | apply | restore | undo | confirm`.

```json
{
  "schema": "noibu.ab-prototype-spec/1",
  "testRank": 1, "origin": "finder", "surface": "product", "viewport": "mobile",
  "specVersion": 3,
  "variations": [
    {"key": "B", "name": "Sticky bar after scroll", "implementation": "native",
     "components": [
       {"type": "sticky-bar", "id": "bar1",
        "trigger": {"mode": "after-buybox"}, "position": "bottom",
        "show": {"image": false, "title": true, "price": true, "variant": false, "quantity": false},
        "cta": {"label": "inherit", "style": "inherit", "width": "auto", "action": "proxy-click", "target": "buybox.atc"},
        "style": {"background": "inherit", "border": "top", "shadow": true},
        "avoid": ["chat"]}
     ]}
  ],
  "editLog": [
    {"v": 1, "by": "skill", "summary": "Initial design from the recommendation.", "date": "…"},
    {"v": 2, "by": "user", "utterance": "show it from the first screen",
     "ops": [{"op": "set", "path": "variations[B].components[bar1].trigger.mode", "value": "from-load"}],
     "summary": "Bar now shows from the first screen.", "date": "…"}
  ],
  "confirmed": false
}
```

`surface` is the test's `surfaceTemplate` (home, collection, product, search, cart, checkout). `viewport` is
`mobile` or `desktop`. Variation keys are B, C, D (A is always the control and is never in the
spec). At most three variations. Optional top-level fields: `scenarios` (`[{label, action}]`,
action `add-to-cart`, `reset-cart`, `top` or `scroll:<blockId>`) and `checkoutLocked: true` when
the platform's checkout accepts no custom code (Shopify), which rejects a checkout surface.

## Seed (`seed.json`, for `init`)

`{"testRank", "origin", "surface", "viewport", "variations": [...], "scenarios"?, "checkoutLocked"?}` — the same variation shape,
with `name` = the test's `variationName`.

## Component props

| Component | Prop | Allowed | Default |
|---|---|---|---|
| `sticky-bar` | `trigger.mode` | `from-load`, `after-buybox`, `after-scroll-px`, `after-scroll-pct` | `after-buybox` |
| | `trigger.value` | whole number (pixels, or 0–100 for a percentage) | 0 |
| | `position` | `bottom`, `top` | `bottom` |
| | `show.image/title/price/variant/quantity` | true / false | title and price true |
| | `cta.label` | `inherit` or merchant text (copy rules) + `cta.source`, optional `cta.claimCheck` | `inherit` |
| | `cta.style` | `inherit` or `{background, color, radius}` | `inherit` |
| | `cta.width` | `auto`, `full` | `auto` |
| | `cta.action`, `cta.target` | `proxy-click`, `buybox.atc` only | |
| | `style.background` | `inherit`, `light`, `dark`, a hex color | `inherit` |
| | `style.border` | `none`, `top`, `bottom` | `top` |
| | `style.shadow` | true / false | true |
| | `avoid` | `["chat"]` or `[]` | `["chat"]` |
| `move-block` | `blockId`, `anchorId` (ids from `capture.json`), `placement` (`before`, `after`) | | required |
| `insert-block` | `anchorId`, `placement`, `kind` (`text`, `badge`, `banner`), `text`, `source` (`site-copy`, `user`), optional `claimCheck` | | required |
| `replace-copy` | `itemId`, `text`, `source`, optional `claimCheck` | | required |
| `custom` | `placement` | `{mode: replace, blockId}`, `{mode: insert, anchorId, position: before \| after}`, `{mode: overlay, position: bottom \| top \| center \| bottom-right \| bottom-left}` | required |
| | `render` | `html` or `shot` | `html` |
| | `html`, `css`, `js` | authored markup, its CSS (scoped by the builder), a script body run as `function (root, NB)`; 60 KB together at most | `html` required for `html` |
| | `img` | a path in the prototype folder, for `shot` | |
| | `trigger` | overlays: `{mode}` as for the sticky bar, plus `cart-not-empty` | `from-load` |
| | `copy` | `[{text, source: site-copy \| user \| skill, claimCheck?}]`: every visible text not on the page | |
| | `describe` | one sentence of what the shopper sees | required in practice |

`claimCheck` is `{"accurate": true, "where": "<where it appears on the site>"}`, written only after
the merchant answered the copy question (`edit-engine.md`, "Copy rules").

## Patch ops

Paths use ids in brackets: `variations[B].components[bar1].trigger.mode`. A list item is found by
its `key` (variations) or `id` (components).

| Op | Shape | Effect |
|---|---|---|
| `set` | `{"op": "set", "path": "…", "value": …}` | sets a prop (objects replace the whole prop) |
| `add` | `{"op": "add", "path": "variations[B].components", "value": {…}}` | appends to a list (a component, or a variation to `variations`) |
| `remove` | `{"op": "remove", "path": "variations[B].components[mv1]"}` | removes a list item or a prop |
| `move` | `{"op": "move", "path": "variations[B].components[mv1]", "to": 0}` | reorders a list item |
| `copy-variation` | `{"op": "copy-variation", "from": "B", "key": "C", "name": "…"}` | duplicates a variation ("show me two options") |

Write the ops to `prototype/<key>/ops-<n>.json` and run
`validate_spec.py apply prototype/<key> ops-<n>.json --utterance "<the merchant's words>" --summary "<one plain sentence>"`.

## What `validate_spec.py` checks

Schema and enums; no prop outside the schema; component in the library; unique ids; at most three
variations; block and item ids exist in the capture; the sticky bar's page has an add-to-cart
button; the bar's button only proxies the page's button; copy sources and claims; no links,
scripts or markup in copy; `custom` html/css without scripts, frames, forms, handlers or external
URLs, `custom` js without requests, storage, cookies, navigation or eval, and every visible text
declared or on the page; no payment fields or price changes; a checkout surface only where the
platform allows it; button text contrast at
least 4.5:1 and a button that stands out from its bar; at most 25 versions. Exit 2 with one
`rejected: <reason>` line, and nothing is written.
