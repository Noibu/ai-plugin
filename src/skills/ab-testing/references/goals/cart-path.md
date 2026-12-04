# The cart path (checkout goals and "All goals")

Read with the goal's own file when the goal has a cart path (`references/site-validation.md`, "Which files each goal reads"). It adds one in-stock item to the cart, reads the cart, and removes the item again. That is the most the site read ever changes on a store; it is reverted in the same message and disclosed in a caveat line.

## The calls (Batch B, after the collection call when there is one)

One `browser_batch` call per item, in this order, in the one message:

1. Product page: `navigate` product URL → wait 3 → `pdp_cart.js` + 8 chunk items (`read_pdp`, then `add_to_cart`).
2. Cart: `navigate` cart URL → wait 3 → `read_cart.js` + chunks.
3. Checkout entry, for a checkout-completes goal only: `references/goals/checkout-completes.md`.
4. Clear *(cart path only, always last, and always written even when an earlier call may fail)*: `navigate` cart URL → wait 2 → `clear_cart` + chunks → *(off Shopify, when `clear_cart` returned a `verify` note: `navigate` cart URL → wait 2 → `clear_cart` again, which then only reads)*.

Because the clear is its own call, the cart is emptied even when the read before it fails.

| Stage | Run on | Returns |
| --- | --- | --- |
| `add_to_cart` (in `pdp_cart.js`; alone as `add_to_cart.js` for a fix-up or a borrowed-element capture) | the product page (**cart and checkout goals, "all goals"**) | clicks the real add-to-cart control, verifies via `/cart.js` (Shopify) or badge/drawer, falls back to `/cart/add.js`, and reads whatever opened (drawer text, free-shipping progress, checkout CTA) |
| `read_cart.js` | the cart page (or drawer) with one item in it | page vs drawer, items, shipping messages verbatim, free-shipping progress, promo field (visible or behind a toggle), estimator, checkout CTA, express pay, upsells, notes/gift/trust extras, remove control, selectors + containers |
| `clear_cart.js` | the cart page, last | removes what was added: Shopify `/cart/clear.js` and verifies via `/cart.js`; otherwise fetches or clicks the remove control and re-reads the cart; its `verify` field says when a reload and a second `clear_cart` (which then only reads) are needed |

`add_to_cart` picks an in-stock option itself when the CTA is gated ("Select Size"), clicks the real control, and falls back to `/cart/add.js` with an available variant when the click does not register; `cartNow` names what is actually in the cart, so a wrong item cannot go unnoticed. Some stores redirect `/cart` to a drawer over another page; `read_cart` reads the drawer and says so in `surface`. Adding and removing one item is the maximum state-changing action; it happens only on cart and checkout goals and "all goals", it is reverted in the same message, and it is disclosed in a caveat line.

## Fix-ups on the cart path

These add to the fix-up rule in `references/site-validation.md` (one fix-up call per surface, all in one message):

- The product-page call was lost to a timeout: do not add again. The item is usually in the cart, so the fix-up is `read_cart.js` then the clear call, and `cartNow` or `itemsInCart` says what was added.
- `add_to_cart` came back `[BLOCKED: ...]`: the cart read's `itemsInCart` is the confirmation.
- The site navigated on its own during the add (a theme that redirects to the cart): on the cart, the item is usually there already.
- `add_to_cart` returned `added: false`: the fix-up runs `add_to_cart.js` alone (`Read` it then; never the bundle again, which would re-read the page for nothing). `added: false` twice (once in the batch, once in the fix-up): stop, describe the cart from `read_cart` on the empty cart and from click data, and say so on the page.
