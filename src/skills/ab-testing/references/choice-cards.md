# The goal question and the pages question

The finder starts with two pick-one questions: which goal (metric) and, for a page-scoped goal, which pages. Each is one single-select `AskUserQuestion`, never a widget: nothing on the find route calls `show_widget` or `mcp__visualize__read_me` before the findings card.

Options are **label only**. Where the tool requires a description, give one short neutral phrase, never a sentence.

## The goal question (Block 2)

- **Question:** "What do you want these tests to improve?"
- **Goals, in this order** (from the metric catalogue: `references/finder/goal-and-readiness.md`, "The goal question"): the non-page-scoped primary metrics as "Increase [label]" (today "Increase add to cart rate", "Increase checkout completes"), then "Increase checkout starts", "Increase page views", "Reduce bounce rate" once the catalogue has a bounce metric, then any newer primary metric as "Increase [label]" or "Reduce [label]". A split-checkout store has no checkout goals.
- **The tool allows four options.**
  - Four or more goals: the options are the first four. Add to the question text that the person can type another goal (name each goal left off) or "not sure" to look at everything.
  - Three or fewer goals: every goal, then "Not sure / show me everything" as the last option.

## The pages question

Asked in the readiness message, only for "Increase page views" or a page-scoped "Reduce bounce rate".

- **Question:** "Which pages?"
- **Page views:** "Product pages" · "Collection pages" · "A specific page".
- **Bounce rate:** "Homepage" · "Product pages" · "Collection pages" · "A specific page".
- Use the domain's own page group names where they differ.

## Reading the answer

The answer is the tool's result, in the same turn: the chosen label, or the text the person typed.

- **Goal:** a label, or typed text naming a catalogue metric, is that goal. "Everything", "all" or "not sure" is "All goals". Typed text that describes a change ("test a sticky add to cart button") is SKILL.md's "Create a specific A/B test" route with the change in hand.
- **Pages:** "product", "collection" or "homepage" is that page group. A typed URL is that specific page. "A specific page" without a URL gets one plain-text follow-up asking for the URL.
- **No answer, or one that matches nothing:** don't pick for the person. List the labels in one short line, ask for one, and wait.

Unattended runs never ask: the finder defaults to "All goals".
