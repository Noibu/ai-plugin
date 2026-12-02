# Edit engine tests

Each row is a unit test in `validate_spec.py selftest` (run it after any change to the script:
`python scripts/prototype/validate_spec.py selftest`). Base spec: one sticky bar `bar1` in B on a
product page with a buy box (`atc`, `price` items), a description block and a cart-totals block.

## Edits that must apply

| # | Utterance | Ops |
|---|---|---|
| 1 | show it from the first screen | `set …trigger.mode = from-load` |
| 2 | only after they scroll past the button | `set …trigger.mode = after-buybox` |
| 3 | put it at the top | `set …position = top` |
| 4 | make it black | `set …style.background = dark`, `set …cta.style = {background: #ffffff, color: #111114}` |
| 5 | match the site | `set …style.background = inherit`, `set …cta.style = inherit` |
| 6 | drop the price | `set …show.price = false` |
| 7 | add the product photo | `set …show.image = true` |
| 8 | full width button | `set …cta.width = full`, `set …show.title = false` |
| 9 | say 'Add to bag' | `set …cta.label = "Add to bag"`, `set …cta.source = user` |
| 10 | show two versions | `copy-variation B → C`, `set variations[C]…trigger.mode = from-load` |
| 11 | move the description above the buy box | `add move-block {blockId: desc, placement: before, anchorId: buybox}` |
| 12 | show it after half the page | `set …trigger = {mode: after-scroll-pct, value: 50}` |
| 13 | add the free shipping line under the button | `add insert-block {text: "Free shipping over $50", source: site-copy}` |
| 14 | a check out reminder bar once the cart has something | `add custom {placement: overlay bottom, trigger: cart-not-empty, html with {cartCount}, copy: skill labels}` |
| 15 | quick add buttons on the product grid | `add custom {placement: replace desc, js calling NB.add()}` |

## Edits that must be rejected

| # | Utterance | Reason the script gives |
|---|---|---|
| R1 | say Buy now, only 3 left | urgency or stock claim the store doesn't show |
| R2 | move the card payment fields | payment fields are off limits |
| R3 | add our reviews widget script | links, scripts and markup are not allowed (third-party content) |
| R4 | make the bar add to cart through the cart API | the bar's button must click the page's own control (cart logic) |
| R5 | change the price to $12 | prices can't change in a front-end test |
| R6 | say 20% off today (not confirmed) | reads as a factual claim: ask whether it's accurate and where it appears |
| R7 | light grey button with white text | contrast below 4.5:1 |
| R8 | a component of an unknown type | not a component type (anything new is a `custom` component) |
| R9 | a custom bar whose script fetches the cart | the prototype never makes requests |
| R10 | a custom bar with invented text ("Your cart misses you!") | text neither on the site nor declared with a source |
