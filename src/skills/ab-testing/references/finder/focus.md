# A focused finder run (a page and a problem handed over by another skill)

Read this with the other finder files (SKILL.md, Stage 1 step 2), and only when the request carries a focus.

A focus is the brief another Noibu skill sends once it has pinned a problem to one page and the person has asked for tests that address it (`product-analysis`, `checkout-analysis` or `segment-analysis`). Its first line is "Find A/B test opportunities for \<domain\>, focused on a problem found by \<skill\>." and the lines in the table below follow it.

A focused run is route A with nothing removed: the same readiness check, the same two batches, the same site read, the same bar for a test, the same findings card. The focus changes three things only: which questions are skipped, which page is read, and which tests rank first. The brief names no change to make; finding one is this run's job. A request that describes the change itself is route B, never a focus.

## What the brief carries

| Line | What the finder does with it |
| --- | --- |
| **Goal** | The metric to improve, in plain words. It is the run's goal: match it to the catalogue as `goal-and-readiness.md` says ("Skip the question when the prompt already states the goal"), including that file's answer for a metric Noibu can't test. So there is no first card and no goal question. A page-views goal takes its pages from this line too ("Increase product page views" is Product pages); ask the pages question only when the line doesn't say. |
| **Page** | The focus page: its name and URL path, or its name and page type with "no URL" when the other skill had none. Never guess a URL from a name. |
| **Audience** | The shoppers the problem was found in: a device type, a country, a UTM source, medium or campaign, or "all shoppers". A lead for targeting, nothing more. |
| **Problem** | One sentence: the diagnosed cause on the page, or, when the other skill could only place the drop, where it sits and what was ruled out. A hypothesis to check against this run's data and the live page, never a fact to repeat. |
| **Evidence** | The other skill's numbers, with their date range. They say where to look. They are never cited: every number on the card comes from this run's queries, on this run's window. |
| **Fix first** | An error or performance problem found on the same page, or "none". |

A missing line is skipped. A brief with no Goal line gets the most direct catalogue metric for its problem; ask the goal question only when two are equally direct.

## What changes in the run

**Block 2.** No goal question (above). The opening line, the tasks and readiness are as written. When readiness switches the goal (split checkout, events not instrumented), its own rules apply and the focus page stays.

**Batch 1.** Every query as written, plus one when the Page line has a URL: #5's measures on `noibu_get_page_visits`, filtered URL CONTAINS the focus path, grouped by DEVICE_TYPE. It gives the focus page's own visits, add to cart rate and scroll reach per device on this run's window, to set against the template peers #5 lists. If it returns no visits, the page had no traffic in the window: add one `caveats` line saying so and finish as an ordinary run for the goal.

**The site read (Batch B) and #9.** The focus page takes the place of the top page of its type. A product page is read with the script the goal's file names for the product page (`read_pdp.js`, or `pdp_cart.js` when the goal has a cart path, which then starts from this product); a collection page with `read_collection.js`. When the goal's file reads no page of that type, add the one call. Any other URL is read as `references/goals/page-views.md` reads "Viewed page: \<URL\>". #9's surfaces include the focus URL, and #10 runs for the focus path when the Audience line is a UTM condition or the brief calls the page a landing page. With no URL in the brief, the goal's usual pages are read.

**Phase 1.** A candidate *addresses the focus* when its change sits on the focus page or that page's template, and its mechanism acts on the problem the brief describes: the named cause when there is one, otherwise the step shoppers aren't taking on that page. Every other candidate is carried as in any run.

**Phase 3.** The inclusion rules run unchanged, with these additions:

- **The problem is checked, not assumed.** When this run's data doesn't show the gap the brief describes (the focus page performs like its template peers), or the live page shows the diagnosis was wrong (what was said to be missing is there), no candidate rests on it.
- **A defect is still not a test** (step 2). If the read shows the problem is something broken or missing on the page, write no test for it and add one `caveats` line saying so. The brief's Fix first line, checked against Batch 1 #6, becomes the `fixFirst` note of every test on that surface.
- **One page or its template.** A problem found on one product is often the template's. When #5's peers share the gap, write the test for the template and name the focus page in `why` as where it showed. When the gap is that page's alone, the test's `surface` is that page, and `devNotes` say the change is limited to it (`references/platform-restrictions.md`, blast radius).
- **Audience.** Targeting follows `references/output-format.md` ("Targeting"): a device, country or UTM condition only when this run's numbers show the gap lives there (the focus page's device rows, #2's country sibling, #10).
- **A focus page the store can't change.** When `references/platform-restrictions.md` rules the focus page out as a surface (a checkout step on Shopify, for one), the focus moves to the nearest page before it that can hold a variation, usually the cart, with the goal's metric unchanged. One `caveats` line says so in plain words.
- **Ranking** (step 6). Tests that address the focus come first, in the usual order among themselves. The goal's other survivors follow, in the usual order. The count stays 3 to 6 in all. The bar does not drop for a focus test, and no test is written to fill the focus.
- **Nothing for the focus survived.** The card shows the goal's other tests, and one `caveats` line says in plain words that no test for the focus page passed, and why ("No test for the Trail Runner page passed the checks: its add to cart button already shows without scrolling on mobile.").

Everything after synthesis (the prototype check, `page.json`, the build, the findings card and its closing text) is unchanged.
