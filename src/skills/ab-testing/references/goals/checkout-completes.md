# Goal: Increase checkout completes (Checkout conversion rate)

Read in the readiness message, once this is the goal (`references/site-validation.md`, "Which files each goal reads"). Query numbers are the battery's (`references/noibu-query-battery.md`).

**Decisive results.** #4 first (zero completion counters means the goal is not measurable here: say so once and ship against checkout starts); #3 depth 2→4 by device; #7 exits at checkout URLs.

**Optional query in Batch 2.** Mobile web vitals on checkout URLs.

**Site read (Batch B).** The cart path in `references/goals/cart-path.md`, with one more call between the cart read and the clear, observation only:

- Checkout entry: `click_checkout.js` → wait 4 → `read_checkout_entry.js` + chunks, then back to the cart URL before the clear call. `click_checkout.js` gets no chunk items (it navigates).

| Stage | Run on | Returns |
| --- | --- | --- |
| `click_checkout.js` → `read_checkout_entry.js` | cart → first checkout step (**checkout-completes goal only, observation only**) | guest vs account gate quoted, express pay, step labels, field count and labels, shipping options visible. Enters nothing. |

The checkout-entry stop never runs on a split-checkout store. If the first step shows nothing without data entry, skip it and rely on the funnel numbers, saying so.
