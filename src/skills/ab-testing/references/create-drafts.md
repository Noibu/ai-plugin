# Creating the Noibu draft

A draft is created in two places only, both because the person asked: a "Create A/B test in
Noibu" click on the findings card, or the same request typed (`references/findings-card.md`,
"Answering a click"), and Stage 2a of a build that was asked for before a draft existed (a typed
"implement test 2", or a confirmed prototype design). The finder itself never
creates one. A draft serves no traffic and stays fully editable; starting it is Stage 5 (or the
console), after the variation code is live.

What the run owns is a correct `createInput` per test in `page.json`, matching its `setup` block
(the prototype page shows `setup`; the create call sends `createInput`). Before any create call:
check every metric code against `noibu_create_ab_test`'s current schema enums (stop and say which
one if a code is no longer accepted; never substitute), and check `noibu_list_ab_tests` for a test
with the same title (RUNNING or STOPPED: stop; DRAFT: adopt it, never create a second one).

## Mapping a setup block to `createInput`

The setup block is written in the create screen's vocabulary, so each
field maps directly. `domainId` and `rationale` are added by the create call;
everything else goes in `createInput` exactly as the tool takes it.

Metric codes in `createInput` come from the run's catalogue
(`references/finder/goal-and-readiness.md`, "The metric catalogue"),
verbatim. A page URL or page group goes only on a page-scoped metric, and
exactly one of the two; the secondary list never exceeds the catalogue's
`maxItems`. A catalogue metric with no row below maps to
`{metric: "<CODE>"}`, plus `pageUrl`/`pageGroup` only when page-scoped.
Before writing `page.json`, check every `createInput` metric against the
catalogue; rewrite or drop a test whose metric isn't in it.

The metric rows below are the **last-known catalogue (October 2026)**:
primary ADD_TO_CART_RATE, CHECKOUT_CONVERSION_RATE, PAGE_VIEW_TO_URL_RATE;
secondary the same plus AVERAGE_ORDER_VALUE, up to 3. (The MCP also
offers REVENUE_PER_SESSION in both lists; it is in the console-exclusion
list in `goal-and-readiness.md`, so it is never used.) Use them as the
catalogue only when the schema could not be read, with the `caveats` line
`goal-and-readiness.md` describes.

| Setup block field | `createInput` |
| --- | --- |
| Title | `title` (verbatim; the backend derives the flag key from it) |
| Hypothesis | `hypothesis` (verbatim) |
| Success metric: Add to cart rate | `successMetric: {metric: "ADD_TO_CART_RATE"}` |
| Success metric: Checkout conversion rate | `successMetric: {metric: "CHECKOUT_CONVERSION_RATE"}` |
| Success metric: Viewed page: \<URL\> | `successMetric: {metric: "PAGE_VIEW_TO_URL_RATE", pageUrl: "<URL>"}` (exact page URL) |
| Success metric: Viewed page: page group \<name\> | `successMetric: {metric: "PAGE_VIEW_TO_URL_RATE", pageGroup: "<name>"}` (name exactly as Batch 1 query #8 listed it) |
| Success metric: Bounce rate on page: \<URL\> | `successMetric: {metric: "<bounce code>", pageUrl: "<URL>"}`; the code is the catalogue's bounce enum value, verbatim. Only once the catalogue has one |
| Success metric: Bounce rate on page: page group \<name\> | `successMetric: {metric: "<bounce code>", pageGroup: "<name>"}` (page group name as Batch 1 query #8 listed it). If the schema doesn't list the bounce code as page-scoped, `{metric: "<bounce code>"}` only |
| Secondary metrics (up to 3) | `secondaryMetrics`: same mapping, plus Average order value → `{metric: "AVERAGE_ORDER_VALUE"}`; "None" → omit |
| Targeting: device type is Mobile / Desktop | `deviceTypes: ["mobile"]` / `["other"]` (no "desktop" value exists; "other" is what the console shows as Desktop) |
| Targeting: UTM \<parameter\> is \<value\> | `utmConditions: [{parameter: "utm_<parameter>", values: ["<value>"]}]`, one entry per condition (ANDed, matching the block's "and") |
| Targeting: location (country) | not supported by the tool: leave it out of `createInput` and say in `setup.targeting` that the country condition is added in the console after creation |
| Targeting: Everyone (skip this section) | omit `deviceTypes` and `utmConditions` |
| Variations: A: Original (control) · B: \<name\>, split equally | `variations: [{name: "Original", isControl: true, trafficSplit: 50}, {name: "<B name>", isControl: false, trafficSplit: 50}]` (three-way: 34/33/33); explicit percentages carry over as written |

The control is always the current experience: `isControl: true` goes on
"Original" and nowhere else. Splits must sum to 100. Variation names
become the flag values the SDK serves, verbatim, so keep the page's
names and the `createInput` names identical.

## What to say

Nothing in chat explains Create: the draft card that follows carries the draft link, the flag key
and the reminder that variation code must be live before a test starts (shoppers bucketed into a
variation whose code is not live see the control while being counted against it, and that data
cannot be repaired).
