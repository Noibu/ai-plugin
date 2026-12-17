# Recommending an A/B test

Read this once an answer will carry an A/B test action (SKILL.md, "Investigate click", decides when it does), and again when the user accepts the offer.

The answer itself does not change: the why, the what-next per cause, the tech-diagnosis handoffs, the offer to pull more Noibu data. This file says how the test action and its offer line are written, and what to hand the `ab-testing` skill.

This skill says where the problem is and what to improve. The change to test is `ab-testing`'s to find: it reads the live page, checks what the store's platform lets it change, and finds the test.

## Before writing

- An answer carries one test action: several causes on the same step go into the one brief.
- Whether the page has enough visits for a test to reach a result, and whether the store's platform lets a checkout page be changed, are `ab-testing`'s checks.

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

The second sentence says where the drop sits and what was ruled out, from this answer's own evidence. When the answer also found something specific on the page (shoppers leaving the cart to go back to product pages, for one), name it there.

Leave out the URL path when the brief has no URL, and "for [audience]" when the brief says all shoppers. For example:

> **A/B test the cart** (/cart) to increase checkout starts for mobile shoppers. The drop sits at the cart on mobile, and no error, slow page or promotion explains it, so the page itself is the likely cause, not a proven one. A test shows whether changing it moves the number before the change reaches every shopper. Check: the test's result on checkout starts.

The action then ends with this line, on a line of its own:

```markdown
Want to explore A/B test ideas for this?
```

The line is part of the action, not the end of the answer. In a bullet or a numbered item, it sits inside the item with an empty line of space above it. Write that as three parts, each indented to the item's text and separated by a blank line: the action, a line holding only `&nbsp;` (it renders as the empty line; a plain blank line would not), then the offer line:

```markdown
- **A/B test the cart** (/cart) to increase checkout starts for mobile shoppers. The drop sits at the cart on mobile, and no error, slow page or promotion explains it, so the page itself is the likely cause, not a proven one. A test shows whether changing it moves the number before the change reaches every shopper. Check: the test's result on checkout starts.

  &nbsp;

  Want to explore A/B test ideas for this?
```

When the action is a sentence in a paragraph, the line is the next paragraph.

- **The offer line is word for word**, and nothing but the `&nbsp;` line comes between it and the action. It is not repeated at the end of the answer.
- **When the answer already ends with another offer** (pulling more Noibu data, SKILL.md "Offer to run the next step yourself"; or the deeper analysis), that offer stays as written at the end and the offer line stays in the action. A bare "yes" that doesn't say which gets one short question asking which.
- **The action stops at the page, the goal and the audience.** The change to test, the expected lift and how long the test runs are `ab-testing`'s to work out. When the what-next beside it already names a change to the page, the test action doesn't repeat it.
- **When the brief has a Fix first** (the same answer also found an error or a performance problem on this step): write the test action with the other inline what-nexts, before the tech-diagnosis handoffs, and open it with "Once [the problem] is fixed," because a test on a page with a known fault measures the fault. In place of the offer line, the action itself ends with "Ask me to find the tests when it is."

## When the user says yes

A "yes" to the offer line, a request to find the tests after a fix, or any later request to find tests for this signal:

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

A "no", or a reply about something else: carry on with what they asked. The offer is made once per signal.
