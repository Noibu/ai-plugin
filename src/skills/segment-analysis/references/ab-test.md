# Recommending an A/B test

Read this once an answer will carry an A/B test action (SKILL.md, "Investigate click", decides when it does), and again when the user accepts the offer.

The answer itself does not change: root cause, evidence table, recommended action. This file says how the test action and its offer line are written, and what to hand the `ab-testing` skill.

This skill says which shoppers, which page and what to improve. The change to test is `ab-testing`'s to find: it reads the live page and finds the test.

## Before writing

- An answer carries one test action: several causes on the same page for the same segment go into the one brief.
- Whether the segment has enough visits for a test to reach a result is `ab-testing`'s check.
- A test can be aimed at a device type, a country, or a UTM source, medium or campaign. Every segment this skill reports is one of those, so the segment is the test's audience.

## The brief

Work the brief out before writing the action. Every value comes from the evidence this answer already gathered. Don't run a query to fill a line; write the fallback shown.

| Line | Content | When the evidence doesn't say |
|---|---|---|
| **Goal** | The step the segment isn't taking, as the metric to improve (table below) | Increase checkout completes: the segment's conversion rate is what the signal measured |
| **Page** | The page where the segment stops: its name and the URL path the landing page breakdown returned, taking the one with the most sessions | Its name and page type, "no URL". Never build a URL |
| **Audience** | The segment: a device type, a country, or a UTM source, medium or campaign. Two conditions when the evidence shows both matter (a campaign on mobile) | Always known |
| **Problem** | Where the segment falls behind and what was ruled out, in one sentence, plus anything specific the answer found on the page. "Likely" for what was inferred, not measured | Always known |
| **Evidence** | Up to 3 of the numbers behind it, each with its base, what it is compared to and the date range | Always known |
| **Fix first** | An error or performance problem this answer found on the same page, in plain words | "none" |

Choosing the goal:

| What the evidence shows | Goal | Page |
|---|---|---|
| The segment lands and leaves, or views products and doesn't add (the funnel stage breakdown stops before add to cart) | Increase add to cart rate | Its top landing page, or the product pages |
| The segment adds to cart and doesn't start checkout | Increase checkout starts | The cart |
| The segment starts checkout and doesn't complete the order | Increase checkout completes | The checkout |
| The page is known and the step isn't (a focused answer where the funnel stage breakdown didn't run) | Increase checkout completes | Its top landing page |

## What the user sees

The A/B test is one of the recommended actions, not a section of its own. The action already recommended for the cause stays as written, and the test is added after it in the same form: a bullet beside bullets, a numbered item beside numbered items, a sentence beside a sentence. It gets no heading.

Like the other actions, it is one concrete step and the check that confirms it:

```markdown
**A/B test [page name]** ([URL path]) to [the goal, in lower case] for [audience]. [Where the segment falls behind], and [what the answer ruled out] doesn't explain it, so the page itself is the likely cause, not a proven one. A test shows whether changing it moves the number for these shoppers before the change reaches everyone. Check: the test's result on [the goal's metric].
```

The second sentence says where the segment falls behind and what was ruled out, from this answer's own evidence. When the answer also found something specific on the page, name it there.

Leave out the URL path when the brief has no URL. For example:

> **A/B test the Summer Sale page** (/collections/summer-sale) to increase add to cart rate for shoppers from the Summer Sale paid social campaign. These shoppers land on the page and leave without adding anything, and no error, slow page or broken link explains it, so the page itself is the likely cause, not a proven one. A test shows whether changing it moves the number for these shoppers before the change reaches everyone. Check: the test's result on add to cart rate.

The action then ends with this line, on a line of its own:

```markdown
Want to explore A/B test ideas for this?
```

The line is part of the action, not the end of the answer. In a bullet or a numbered item, it sits inside the item with an empty line of space above it. Write that as three parts, each indented to the item's text and separated by a blank line: the action, a line holding only `&nbsp;` (it renders as the empty line; a plain blank line would not), then the offer line:

```markdown
- **A/B test the Summer Sale page** (/collections/summer-sale) to increase add to cart rate for shoppers from the Summer Sale paid social campaign. These shoppers land on the page and leave without adding anything, and no error, slow page or broken link explains it, so the page itself is the likely cause, not a proven one. A test shows whether changing it moves the number for these shoppers before the change reaches everyone. Check: the test's result on add to cart rate.

  &nbsp;

  Want to explore A/B test ideas for this?
```

When the action is a sentence in a paragraph, the line is the next paragraph.

- **The offer line is word for word**, and nothing but the `&nbsp;` line comes between it and the action. It is not repeated at the end of the answer.
- **When the answer already ends with another offer** (the full analysis, more data), that offer stays as written at the end and the offer line stays in the action. A bare "yes" that doesn't say which gets one short question asking which. When that offer is asked with `AskUserQuestion` (the Quick answer's full-analysis question), add "Explore A/B test ideas for this" to its options and leave the offer line out.
- **The action stops at the page, the goal and the audience.** The change to test, the expected lift and how long the test runs are `ab-testing`'s to work out. When the action beside it already names a change to the page, the test action doesn't repeat it.
- **When the brief has a Fix first** (the same answer also found an error or a performance problem on this page): write the test action with the other inline actions, before the `tech-diagnosis` output, and open it with "Once [the problem] is fixed," because a test on a page with a known fault measures the fault. In place of the offer line, the action itself ends with "Ask me to find the tests when it is."

## When the user says yes

A "yes" to the offer line (or picking its option), a request to find the tests after a fix, or any later request to find tests for this signal:

1. Invoke the `ab-testing` skill directly (read it via the `Read` tool using its path from the available skills list) and continue inline. Do not output a slash command or handoff text.
2. Give it the brief as the request, in exactly this shape. `ab-testing` recognizes it by its first line:

   ```text
   Find A/B test opportunities for [domain], focused on a problem found by segment-analysis.
   Goal: [goal]
   Page: [name], [URL path]            (or: [name], a [page type] page, no URL)
   Audience: [the segment: device, country, or UTM source / medium / campaign]
   Problem: [where the segment falls behind, what was ruled out, anything found on the page: one sentence]
   Evidence: [up to 3 numbers, each with its base and the date range]
   Fix first: [the problem]            (or: none)
   ```

3. From there `ab-testing`'s own rules run the turn: its opening line, its tasks, its findings card. Add nothing of this skill's before or after: no intro, no recap of the answer, no board.

A "no", or a reply about something else: carry on with what they asked. The offer is made once per signal.
