# The edit engine (typed changes while `editing`)

Every typed message while a prototype is `editing` that is not a button phrase comes here (the
precedence list is in README.md, "The loop"). One message is one version, even with several
changes in it.

## 1. Classify

| Class | Examples | Action |
|---|---|---|
| Design edit | "make the bar black", "move it to the top", "drop the price", "bigger button", "put reviews above the description" | steps 2 to 5 |
| Question | "what happens on desktop?", "does it cover the chat?" | one or two sentences from the spec and capture; no rebuild, no card |
| Confirm | "looks good", "that's the one" | README.md, "Exits", Confirm |
| Navigation | "undo", "go back to version 2", "start over", "show me two options" | section 6 |
| Share / feedback | "send this to my team", "what did they say" | `share-and-feedback.md` |
| Test-level change | "measure checkout instead", "target desktop too", "rename it" | README.md precedence item 3 (`createInput` edit) |
| Different test | "actually test the cart page" | leave the loop (README.md precedence item 5) |

## 2. Resolve the target

Against the spec and the capture: "the bar", "it", "the button" mean the most recently edited
component unless the message names another; block names come from `capture.json` roles and text
("the reviews", "the description"). Colors map to the store's own tokens first (`tokens.atc.bg`,
`tokens.text.color`, `tokens.bg`), named colors next, hex last.

Ask a clarifying question (one `AskUserQuestion`) only when two readings build visibly different
things ("make it bigger": the bar or the button?). Otherwise pick the likelier reading and state
the assumption in the reply.

## 3. Map to ops (seed phrases)

| The merchant says | Ops |
|---|---|
| "show it from the first screen", "always visible" | `set trigger.mode = from-load` |
| "only after they scroll past the button" | `set trigger.mode = after-buybox` |
| "after they scroll halfway" | `set trigger = {mode: after-scroll-pct, value: 50}` |
| "put it at the top" | `set position = top` |
| "make it black / dark" | `set style.background = dark` and `set cta.style = {background: <light store color or #ffffff>, color: <ink>}` so the button contrasts |
| "make it white / light" | `set style.background = light` (keep `cta.style: inherit` when the page's button is dark) |
| "match the site" | `set style.background = inherit`, `set cta.style = inherit` |
| "drop the price" | `set show.price = false` |
| "add the product photo" | `set show.image = true` |
| "add the quantity" / "show the size" | `set show.quantity = true` / `set show.variant = true` |
| "full width button" | `set cta.width = full`, and `set show.title = false` when the title cannot fit beside it |
| "say 'Add to bag'" | `set cta.label = "Add to bag"`, `set cta.source = user` |
| "use the site's wording" | `set cta.label = inherit` |
| "no shadow" / "no border" | `set style.shadow = false` / `set style.border = none` |
| "show two versions", "try one at the top too" | `copy-variation B → C`, then the edit on C only |
| "move the reviews above the description" | `add` a `move-block` with ids from the capture |
| "add the free shipping line under the button" | `add` an `insert-block` with the exact line from the site, `source: site-copy` |
| "change the button to 'Buy now'" | `replace-copy` on the `atc` item (or the bar's `cta.label` when the edit is about the bar), `source: user` |
| any change to a `custom` component ("make the reminder bar black", "show the cart total too", "use a drawer instead") | `set` its `html` / `css` / `js` / `placement` / `trigger` to the rewritten values (rewrite the whole field, keep the store's tokens), update `copy[]` and `describe` |
| a change no library prop covers on a library component ("make the sticky bar show reviews") | `remove` the library component and `add` a `custom` one that reproduces it plus the change |
| a new idea within the same test ("also add quick add on the cards") | `add` a `custom` component to the same variation |

Nothing the merchant asks for is out of reach of the prototype: what isn't a library prop is a
`custom` edit. Only the copy rules and blast-radius rules below can refuse an edit.

Write the ops file and run `validate_spec.py apply` (`spec-schema.md`, "Patch ops") with the
merchant's words as `--utterance` and one plain sentence as `--summary`.

## 4. On a rejection

The script prints `rejected: <reason>` and writes nothing. Reply in one or two lines: the rule in
plain words and the closest allowed design ("I can't add “only 3 left”: the store doesn't show a
stock count, and the prototype never adds urgency. I can keep “Buy now” on its own."). Build
nothing.

## 5. On success

Rebuild (`build_prototype.py`), republish the same file, reply (README.md, "The loop": what
changed plus any assumption, then "Anything else to change?"). After 8 user edits
the script appends "(suggest confirming)": add "If this is the one, say "I'm happy with this design"." to the
reply once.

## Copy rules

- `cta.label: inherit` (the page's own wording) is the default and the recommended state.
- Text the merchant types is accepted as `source: "user"`, logged, and shown in the Stage 2 and 4
  summaries and the pull request as "copy supplied by the merchant".
- Text marked `source: "site-copy"` must appear on the captured page.
- Never invent claims, thresholds, discounts, urgency or scarcity. Urgency and stock claims
  ("only 3 left", "selling fast", "ends tonight") are rejected unless the page already shows them.
  Other factual-looking text the merchant types (a number, a price, "free", a guarantee) needs one
  question first: "Is “<text>” accurate, and where does it appear on your site?" On a yes with a
  place, add `claimCheck: {accurate: true, where}` to the op and apply; on a no, drop it.
- Pre-order, sold-out and variant-gated products: the bar reflects the page's own state, because
  its button proxies the real one.

## Blast radius (these reject edits)

`references/platform-restrictions.md` applies to the prototype too: no checkout or
anything past the cart, no cart logic, prices, discounts, inventory or variant logic, no
product-specific values hardcoded into shared templates, no third-party scripts, nothing outside
the tested element. Name the rule in plain words and offer the nearest allowed design.

## 6. Navigation

- `undo` → `validate_spec.py undo` (restores the previous version as a new one).
- "go back to version N" → `validate_spec.py restore <dir> N` (history is never deleted).
- "start over" → `validate_spec.py restore <dir> 1`, then say the design is back to the first
  version.
- "show me two options" → `copy-variation` (C, then D; never more than three variations).
- At 25 versions the script stops accepting edits: ask the merchant to confirm or start over.
- A design edit after a confirm puts `state` back to `editing` (the script does this).

The test table for this file is `edit-engine-tests.md`.
