# Recommending an A/B test

Read this when an answer has pinned a drop to the cart or a checkout step, and the page itself is the likely cause: an Investigate answer (SKILL.md, "Investigate click") or a focused question that asked why (SKILL.md, "Quick answer"). Read it again when the user accepts the offer.

The answer itself does not change: the why, the what-next per cause, the tech-diagnosis handoffs, the offer to pull more Noibu data. This file decides whether a test is worth recommending, adds one more recommended action and one closing line when it is, and says what to hand the `ab-testing` skill.

This skill never proposes the change to test. It says where the problem is and what to improve. `ab-testing` reads the live page, checks what the store's platform lets it change, and finds the test.

## When a test helps

A test takes traffic and time to run, so recommend one only when its result would tell the store something it can't already see. All four checks must pass. When one fails, write no test action and say nothing about testing.

1. **The drop is pinned down, and nothing else explains it.** The answer says which step lost shoppers and where the loss sits (one device, one country, or every shopper alike), and it found none of the causes in the table below behind it. What is left is how the cart or that step works for shoppers, and that makes the page the likely cause. The answer does not need to know what on the page is wrong: finding that is `ab-testing`'s job. A drop the answer can't place on a step, or one that a cause in the table accounts for, gets no test.
2. **The problem is established.** The current window is at least 7 days long, and the shoppers the drop sits in clear this skill's traffic threshold (`references/queries.md`, Step 4). No test for a move of a day or two (a follow-up to a daily snapshot, for one), and none when the answer's own advice is to watch, wait or look further before acting.
3. **The fix is not already obvious.** A test fits when it is uncertain that a change would help, or when the change could cost something elsewhere (removing a promo field loses the orders that use it). When the fix is plainly right and can't hurt (switch a payment option back on, correct a wrong shipping message), the what-next says to make it, and no test is added.
4. **A change to the page could address it.** The drop sits where shoppers see something a test could alter. These are the kinds of thing `ab-testing` may find there, not things the answer has to have found:
   - the cart: how visible the checkout button is, and what competes with it (a promo field, a shipping estimator, upsells, popups)
   - costs shown late: shipping cost, delivery time or totals that first appear deep in checkout
   - reassurance going into checkout: returns, security, the payment options on offer
   - the first checkout step: a guest or account gate, how many fields, how the steps are laid out
   - how the cart or checkout is laid out on one device

No test when one of these accounts for the drop:

| Cause | Why not |
|---|---|
| A priority error or a performance problem that accounts for the whole drop | It goes to `tech-diagnosis` and gets fixed. When it accounts for only part, the test waits for the fix ("Fix first" below). |
| Something a release broke or removed on the cart or checkout | A defect is fixed, not tested. |
| A payment method, gateway or processor failing, or payments being declined | It is fixed with the provider. |
| Shipping, payment or tax that isn't available in a market, or changed there | No change to the page fixes it. |
| The prices, discount amounts or shipping rates themselves | A page test can't change what is charged. |
| A promotion or a seasonal shift that changed who reaches checkout | The shoppers changed, not the page. |
| Checkout steps that look like drops because their events aren't recorded (Principle 2) | The drop isn't real. |

Three more rules:

- **Only when the `ab-testing` skill is in the available skills list.** Without it, recommend no test and don't mention one.
- **Don't judge whether a test can run.** Beyond check 2's threshold, whether the page has enough visits to reach a result, and whether the store's platform lets a checkout page be changed at all, are `ab-testing`'s checks.
- **One test action per answer.** Several page-experience causes on the same step go into the one brief.

## The brief

Work the brief out before writing the action. Every value comes from the evidence this answer already gathered. Don't run a query to fill a line; write the fallback shown.

| Line | Content | When the evidence doesn't say |
|---|---|---|
| **Goal** | The step shoppers aren't taking, as the metric to improve (table below) | Always known: it follows from the step that regressed |
| **Page** | The page where shoppers stop: its name, and its URL path when the data returned one (the cart from the exit journeys, a checkout exit URL) | Its name and page type, "no URL". Never build a URL |
| **Audience** | One device type or country, only when the regression is concentrated there | "all shoppers" |
| **Problem** | Where the drop sits and what was ruled out, in one sentence, plus anything specific the answer found on the page. "Likely" for what was inferred, not measured | Always known |
| **Evidence** | Up to 3 of the numbers behind it, each with its base and both windows (current and prior) | Always known |
| **Fix first** | An error or performance problem this answer found on the same step, in plain words | "none" |

Choosing the goal:

| What the evidence shows | Goal | Page |
|---|---|---|
| Shoppers add to cart and don't start checkout (the cart → checkout step) | Increase checkout starts | The cart |
| Shoppers start checkout and don't complete the order (checkout → payment, payment → completion, a sub-step abandonment bucket) | Increase checkout completes | The checkout step where they stop: contact, shipping or payment |

## What the user sees

The A/B test is one of the recommended actions, not a section of its own. The what-next already written for the cause stays as written, and the test is added after it in the same form: a bullet beside bullets, a numbered item beside numbered items, a sentence beside a sentence. It gets no heading.

Like the other actions, it is one concrete step and the check that confirms it:

```markdown
**A/B test [page name]** ([URL path]) to [the goal, in lower case] for [audience]. [Where the drop sits], and [what the answer ruled out] doesn't explain it, so the page itself is the likely cause, not a proven one. A test shows whether changing it moves the number before the change reaches every shopper. Check: the test's result on [the goal's metric].
```

The second sentence says where the drop sits and what was ruled out, from this answer's own evidence. When the answer also found something specific on the page (shoppers leaving the cart to go back to product pages, for one), name it there. If the sentence can't say which step and which shoppers, check 1 failed: write no test action.

Leave out the URL path when the brief has no URL, and "for [audience]" when the brief says all shoppers. For example:

> **A/B test the cart** (/cart) to increase checkout starts for mobile shoppers. The drop sits at the cart on mobile, and no error, slow page or promotion explains it, so the page itself is the likely cause, not a proven one. A test shows whether changing it moves the number before the change reaches every shopper. Check: the test's result on checkout starts.

Then end the answer with this line, on its own:

```markdown
Want me to find A/B tests for this?
```

- **The closing line is word for word**, and it is the last line of the answer.
- **When the answer already ends with another offer** (pulling more Noibu data, SKILL.md "Offer to run the next step yourself"; or the deeper analysis), the two become one closing question: "Want me to [the other offer], or find A/B tests for this?" A reply that doesn't say which gets one short question asking which.
- **No change to test, no expected lift, no duration, no promise that a test will fix it.** Those are `ab-testing`'s to work out. When the what-next beside it already names a change to the page, the test action doesn't repeat it.
- **When the brief has a Fix first** (the same answer also found an error or a performance problem on this step): write the test action with the other inline what-nexts, before the tech-diagnosis handoffs, and open it with "Once [the problem] is fixed," because a test on a page with a known fault measures the fault. In place of the closing line, the action itself ends with "Ask me to find the tests when it is."

## When the user says yes

A "yes" to the closing line, a request to find the tests after a fix, or any later request to find tests for this signal:

1. Invoke the `ab-testing` skill directly (read it via the `Read` tool using its path from the available skills list) and continue inline. Do not output a slash command or handoff text: unlike the tech-diagnosis handoffs, this one runs in the same turn.
2. Give it the brief as the request, in exactly this shape. `ab-testing` recognizes it by its first line:

   ```text
   Find A/B test opportunities for [domain], focused on a problem found by checkout-analysis.
   Goal: [goal]
   Page: [name], [URL path]            (or: [name], a [page type] page, no URL)
   Audience: [device or country]       (or: all shoppers)
   Problem: [where the drop sits, what was ruled out, anything found on the page: one sentence]
   Evidence: [up to 3 numbers, each with its base and both windows]
   Fix first: [the problem]            (or: none)
   ```

3. From there `ab-testing`'s own rules run the turn: its opening line, its tasks, its findings card. Add nothing of this skill's before or after: no intro, no recap of the answer, no board.

A "no", or a reply about something else: carry on with what they asked, and don't offer a test for the same signal again.
