# Recommending an A/B test after Investigate

Read this when an Investigate answer has diagnosed a cause that a change to a page could plausibly fix for the segment (SKILL.md, "Investigate click"), and again when the user accepts the offer.

The Investigate answer itself does not change: root cause, evidence table, recommended action. This file adds one more recommended action and one closing line to it, and says what to hand the `ab-testing` skill.

This skill never proposes the change to test. It says which shoppers, which page and what to improve. `ab-testing` reads the live page and finds the test.

## When a test fits

Recommend a test only when the diagnosed cause is something the segment's shoppers see on a page that a storefront change could alter:

- the page the segment lands on: it doesn't match what brought them there (the message, the offer, the product), or it doesn't lead them on
- how a page works on one device: layout, how far down the button sits, page length on a phone
- the step where this segment drops and other segments don't: a product page, the cart, the start of checkout

A test can only be aimed at a device type, a country, or a UTM source, medium or campaign. Every segment this skill reports is one of those, so the segment is the test's audience.

Never recommend one, and say nothing about testing, when the cause is one of these:

| Cause | Why not |
|---|---|
| A priority error or a performance problem, with no page-experience cause beside it | It goes to `tech-diagnosis` and gets fixed. |
| Something broken on the page, or a campaign link that lands on a dead or expired page | A defect is fixed, not tested. |
| The campaign itself: its targeting, budget or creative, or an awareness campaign that isn't meant to convert | It is changed in the ad platform, not on the store. |
| A market the store can't sell to, ship to or take payment from, or has no language or currency for | No test fixes availability. |
| Bot or non-addressable traffic (`references/queries.md`, Step 1.5) | Those aren't shoppers. |
| A UTM tracking gap, or a revenue figure that is a currency difference | There is nothing to test until the data is right. |
| A channel doing better than its peers (HIGH-VALUE CHANNEL) | The action is to scale it; nothing needs fixing. |

Three more rules:

- **Only when the `ab-testing` skill is in the available skills list.** Without it, recommend no test and don't mention one.
- **Don't judge traffic.** Whether the segment has enough visits for a test is `ab-testing`'s check, not this skill's.
- **One test action per answer.** Several page-experience causes for the same segment go into the one brief.

## The brief

Work the brief out before writing the action. Every value comes from the evidence this Investigate already gathered. Don't run a query to fill a line; write the fallback shown.

| Line | Content | When the evidence doesn't say |
|---|---|---|
| **Goal** | The step the segment isn't taking, as the metric to improve (table below) | Increase checkout completes: the segment's conversion rate is what the signal measured |
| **Page** | The page where the segment stops: its name and the URL path the landing page breakdown returned, taking the one with the most sessions | Its name and page type, "no URL". Never build a URL |
| **Audience** | The segment: a device type, a country, or a UTM source, medium or campaign. Two conditions when the evidence shows both matter (a campaign on mobile) | Always known |
| **Problem** | The diagnosed cause in one sentence, with "likely" when it was inferred, not measured | Always known |
| **Evidence** | Up to 3 of the numbers behind it, each with its base, what it is compared to and the date range | Always known |
| **Fix first** | An error or performance problem this Investigate found on the same page, in plain words | "none" |

Choosing the goal:

| What the evidence shows | Goal | Page |
|---|---|---|
| The segment lands and leaves, or views products and doesn't add (the funnel stage breakdown stops before add to cart) | Increase add to cart rate | Its top landing page, or the product pages |
| The segment adds to cart and doesn't start checkout | Increase checkout starts | The cart |
| The segment starts checkout and doesn't complete the order | Increase checkout completes | The checkout |
| Only that the segment's conversion rate is low, not which step | Increase checkout completes | Its top landing page when the landing page breakdown ran; otherwise "the pages this segment lands on, no URL" |

## What the user sees

The A/B test is one of the recommended actions, not a section of its own. The action already recommended for the cause stays as written, and the test is added after it in the same form: a bullet beside bullets, a numbered item beside numbered items, a sentence beside a sentence. It gets no heading.

Like the other actions, it is one concrete step and the check that confirms it:

```markdown
**A/B test [page name]** ([URL path]) to [the goal, in lower case] for [audience]. [One clause on why a test fits: the cause is likely but not proven, so a test shows whether changing the page moves the number for these shoppers before the change reaches everyone.] Check: the test's result on [the goal's metric].
```

Leave out the URL path when the brief has no URL. For example:

> **A/B test the Summer Sale page** (/collections/summer-sale) to increase add to cart rate for shoppers from the Summer Sale paid social campaign. The cause is likely, not proven, so a test shows whether changing the page moves the number for these shoppers before the change reaches everyone. Check: the test's result on add to cart rate.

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
   Find A/B test opportunities for [domain], focused on a problem found by segment-analysis.
   Goal: [goal]
   Page: [name], [URL path]            (or: [name], a [page type] page, no URL)
   Audience: [the segment: device, country, or UTM source / medium / campaign]
   Problem: [the diagnosed cause, one sentence]
   Evidence: [up to 3 numbers, each with its base and the date range]
   Fix first: [the problem]            (or: none)
   ```

3. From there `ab-testing`'s own rules run the turn: its opening line, its tasks, its findings card. Add nothing of this skill's before or after: no intro, no recap of the investigation, no board.

A "no", or a reply about something else: carry on with what they asked, and don't offer a test for the same signal again.
