# From the confirmed design to the variation code (Stage 2c)

Read at the start of Stage 2c when the picked test's `variations[1].design.confirmed` is true in
`candidates.json` (the merchant confirmed a prototype). The variation code implements the
confirmed spec's props (`design.spec`) and deviates only where the blast-radius rules or the
platform require; every deviation is listed in the Stage 4 summary and the pull request. Start
from `design.codeRefs` when present: those files were already located while building the
prototype.

Everything in `references/build/stage-2-draft-code-pr.md` 2c still applies (the gating helper,
the SDK conventions, placement, scoping, validation). This file adds the per-component recipes.

## `sticky-bar` on Shopify

1. **Check for a native component first.** When `implementation` is `native` (a dormant
   `sticky-add-to-cart` or similar was found), enable or restyle that component under the flag:
   gate it with the variation attribute the helper sets (for example
   `html[data-nb-variation="<key>"]`), and change its trigger through its existing state attribute
   rather than new script.
2. Otherwise add a snippet rendered only in the flag branch, with scoped CSS, `position: fixed`,
   `inert` (and `visibility: hidden`) while hidden, and bottom padding on the content equal to the
   bar's height while it shows.
3. The bar's button clicks the existing add-to-cart control inside the product form. Never the
   cart API. Its label mirrors that control's, including "Added" and disabled states, unless the
   spec's `cta.label` holds merchant copy.
4. Triggers: `after-buybox` with an IntersectionObserver on the page's button (top margin = the
   sticky header's height); `from-load` always; scroll triggers on a passive scroll listener.
5. Move chat widgets above the bar while it shows (`avoid: ["chat"]`), by offsetting their
   container, never by editing the vendor's script.
6. Colors: `inherit` uses the theme's own button and background settings; explicit colors from the
   spec go into the snippet's scoped CSS as written.

## Express checkout buttons (Shopify)

Render the theme's own dynamic checkout buttons (`{{ form | payment_button }}` in the product
form, `{{ content_for_additional_checkout_buttons }}` on the cart, the theme's "Show dynamic
checkout buttons" setting where the theme has one) and gate their visibility: hidden for the
control from first paint (so control visitors never see them), shown when the assignment is B.
Never build wallet buttons by hand, never pick or reorder wallets (Shopify chooses them per
shopper), and say in the PR that Shopify's accelerated checkout script loads for every visitor,
a small page-speed cost to watch in the test's LCP guardrail.

## `move-block`, `insert-block`, `replace-copy`

The DOM-move rule from `references/preview.md` ("move the block-level sibling, not the
element"), flag-gated, with a layout-shift check: the moved or inserted block must not push the
tested element out of view on load. `insert-block` copy is exactly the spec's text (site copy or
merchant copy, never rewritten). `replace-copy` changes only the label, keeping the element, its
handlers and its analytics.

## `custom`

The prototype's `html`, `css` and `js` show the behavior and the look the merchant confirmed; they
are not production code. Rebuild the same experience in the store's own stack: the theme's
section, snippet or component conventions, its design tokens and existing components, its event
handling. Keep everything the prototype only simulated as real behavior where it belongs (a Check
out button links to the real checkout URL; quick add uses the theme's existing product form and
add-to-cart, never a direct cart API call; `{cartCount}` reads the platform's cart object), and
everything under the flag and the blast-radius rules. A `render: "shot"` component is built from
its `describe` and the injection script that produced the shot (`prototype/<key>/` keeps it).

## What goes into the pull request

A "Design" section: the prototype link, the confirmed `specVersion`, the merchant's edits as they
said them (`design.editLog[].utterance`), any `source: user` copy marked "copy supplied by the
merchant", and each deviation from the spec with its reason.
