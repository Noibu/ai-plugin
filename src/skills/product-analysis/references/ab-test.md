# Recommending an A/B test after Investigate

Read this when an Investigate answer has diagnosed a cause that a change to the page could plausibly fix (SKILL.md, "Investigate click"), and again when the user accepts the offer.

The Investigate answer itself does not change: root cause, evidence table, recommended action. This file adds one more recommended action and one closing line to it, and says what to hand the `ab-testing` skill.

This skill never proposes the change to test. It says where the problem is and what to improve. `ab-testing` reads the live page and finds the test.

## When a test fits

Recommend a test only when the diagnosed cause is something shoppers see on the page that a storefront change could alter:

- where the add to cart button sits, or how visible it is
- the page's layout or length
- product content: images, description, sizing, reviews
- merchandising: which products a collection shows first, how it is sorted or filtered
- trust and shipping information near the buy button
- the path from the cart into checkout

Never recommend one, and say nothing about testing, when the cause is one of these:

| Cause | Why not |
|---|---|
| A priority error or a performance problem, with no page-experience cause beside it | It goes to `tech-diagnosis` and gets fixed. |
| Something broken or missing on the page, or on one URL variant of it | A defect is fixed, not tested. |
| Stock, pricing, or a market the store can't sell or ship to | No change to the page fixes it. |
| A tracking gap or a data quality problem (title variants, fragmented URLs) | There is nothing to test until the data is right. |
| A conversion rate that is only low next to a different price tier | Expected, not a signal (SKILL.md, "Data quality notes"). |

Three more rules:

- **Only when the `ab-testing` skill is in the available skills list.** Without it, recommend no test and don't mention one.
- **Don't judge traffic.** Whether the page has enough visits for a test is `ab-testing`'s check, not this skill's.
- **One test action per answer.** Several page-experience causes on the same page go into the one brief.

## The brief

Work the brief out before writing the action. Every value comes from the evidence this Investigate already gathered. Don't run a query to fill a line; write the fallback shown.

| Line | Content | When the evidence doesn't say |
|---|---|---|
| **Goal** | The step shoppers aren't taking, as the metric to improve (table below) | Always known: it follows from the signal |
| **Page** | The page where shoppers stop: its name and the URL path the page data returned, taking the variant with the most views | Its name and page type, "no URL". Signals built from session data name titles, not URLs. Never build a URL from a title |
| **Audience** | One device type or country, only when the evidence shows the problem concentrated there | "all shoppers" |
| **Problem** | The diagnosed cause in one sentence, with "likely" when it was inferred, not measured | Always known |
| **Evidence** | Up to 3 of the numbers behind it, each with its base and the date range | Always known |
| **Fix first** | An error or performance problem this Investigate found on the same page, in plain words | "none" |

Choosing the goal:

| What the evidence shows | Goal | Page |
|---|---|---|
| Shoppers view a product and don't add it (low add-to-cart rate, high bounce rate) | Increase add to cart rate | That product's page |
| Shoppers browse a collection or product type and don't add anything | Increase add to cart rate | The collection's page, or the product pages of that type |
| Shoppers browse a collection and don't open its products | Increase product page views | The collection's page |
| Shoppers add a product and don't start checkout | Increase checkout starts | The cart |
| Shoppers start checkout and don't complete the order | Increase checkout completes | The checkout |

## What the user sees

The A/B test is one of the recommended actions, not a section of its own. The action already recommended for the cause stays as written, and the test is added after it in the same form: a bullet beside bullets, a numbered item beside numbered items, a sentence beside a sentence. It gets no heading.

Like the other actions, it is one concrete step and the check that confirms it:

```markdown
**A/B test [page name]** ([URL path]) to [the goal, in lower case] for [audience]. [One clause on why a test fits: the cause is likely but not proven, so a test shows whether changing the page moves the number before the change reaches every shopper.] Check: the test's result on [the goal's metric].
```

Leave out the URL path when the brief has no URL, and "for [audience]" when the brief says all shoppers. For example:

> **A/B test the Trail Runner page** (/products/trail-runner) to increase add to cart rate for mobile shoppers. The cause is likely, not proven, so a test shows whether changing the page moves the number before the change reaches every shopper. Check: the test's result on add to cart rate.

Then end the answer with this line, on its own:

```markdown
Want me to find A/B tests for this?
```

- **The closing line is word for word**, and it is the last line of the answer.
- **No change to test, no expected lift, no duration, no promise that a test will fix it.** Those are `ab-testing`'s to work out. When the action beside it already names a change to the page, the test action doesn't repeat it.
- **When the brief has a Fix first** (the same Investigate also found an error or a performance problem on this page): write the test action with the other inline actions, before the `tech-diagnosis` output, and open it with "Once [the problem] is fixed," because a test on a page with a known fault measures the fault. In place of the closing line, the action itself ends with "Ask me to find the tests when it is."

## When the user says yes

A "yes" to the closing line, a request to find the tests after a fix, or any later request to find tests for this signal:

1. Invoke the `ab-testing` skill directly (read it via the `Read` tool using its path from the available skills list) and continue inline. Do not output a slash command or handoff text.
2. Give it the brief as the request, in exactly this shape. `ab-testing` recognizes it by its first line:

   ```text
   Find A/B test opportunities for [domain], focused on a problem found by product-analysis.
   Goal: [goal]
   Page: [name], [URL path]            (or: [name], a [page type] page, no URL)
   Audience: [device or country]       (or: all shoppers)
   Problem: [the diagnosed cause, one sentence]
   Evidence: [up to 3 numbers, each with its base and the date range]
   Fix first: [the problem]            (or: none)
   ```

3. From there `ab-testing`'s own rules run the turn: its opening line, its tasks, its findings card. Add nothing of this skill's before or after: no intro, no recap of the investigation, no board.

A "no", or a reply about something else: carry on with what they asked, and don't offer a test for the same signal again.
