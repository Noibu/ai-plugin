# Finder half: Phases 1 to 5 (data and site read, extra stops, synthesis, prototype check, build), and the narrow pass

Block 2 (resolve, goal, readiness) is in `goal-and-readiness.md`; this file is everything after it.

### Phase 1 — Noibu data and the site read, interleaved

The site read is scripted, not explored, and goal-scoped, not a fixed
tour: each surface is read by one bundled script from
`scripts/walkthrough/` that returns a small JSON of exactly the facts the
run needs (what exists on the surface, the selectors and block containers
prototypes are built from, the storefront and market the browser was
served, any third-party experimentation tool loaded on the page), the
policy pages are fetched from the homepage instead of visited, and
nothing is screenshotted (only a prototype capture takes screenshots).
`references/site-validation.md` has the two batches, the surfaces each
goal reads, and the fix-up rule; this section says where they go.

**Block 3, one message:** every Batch 1 query from the battery AND the
site read's Batch A on the run's tab (opened in the readiness message;
for the built-in browser, the call's first item is `resize_window`
`{"width": 1366, "height": 900}` so the read sees the desktop layout,
not the pane's narrower width): navigate to the store →
wait → the `home.js` bundle (`probe_theme`, `read_home`, `read_policy`)
with its chunk items. Nothing in Batch A depends on data.

**Block 4, one message:** Batch 2 (filters come from Batch 1), the
Phase 3-5 reference reads (`run-rules.md` rule 7), AND the site read's
Batch B on the same tab: the surfaces the goal's file names, at the URLs
Batch 1 #5 gives, one `browser_batch` call per page in the order
`references/site-validation.md` gives. Read the data's top pages, not a
fixed route: the store's "shop all" link and a random mid-priced product
are the wrong pages when the data says shoppers are on `/collections/x`
and `/products/y`; read those. The tab stays open for the prototype
captures.

As Batch 1 and Batch 2 results land, keep a private list of candidate
opportunities, each tagged with the numbers that support it and the
success metric it acts on. Read the script JSONs in the same pass:
anything they show already exists on the site (free-shipping progress, a
promo field behind a toggle, express pay, quick add on cards, shipping
copy by the buy box, an upsell block) is not a candidate. A `null` or
`"absent"` is a missing selector as often as a missing feature: when a
candidate's survival depends on one, Phase 4's fix-up `find` is the
second look, and the prototype capture's scroll pass is the last (a
candidate it contradicts dies there). `read_home.testingTools` names any Optimizely, VWO,
Convert, AB Tasty, Kameleoon, Dynamic Yield or similar script on the
page: another tool may already be running experiments on the same
surfaces, so every card's overlap line says so (Phase 3) and the page's
footer carries one line naming the tool.

If "The browser" found no browser, there is no site read: proceed
without validation and mark structural claims as inferred per the
prerequisites. If a batch stops on a navigation error, the fix-up rule in
`references/site-validation.md` applies once per batch; what is still
missing after that is a caveat, never re-explored.

**Tasks move with the blocks**, as `TaskUpdate` calls inside these messages and never in a
message of their own. The Block 3 message marks "Analyze 30 days of Noibu data" and "Read your
homepage and store policies" in progress. The Block 4 message marks the homepage task done and
every page task in progress (its page calls are all written in that one message). The message
after Block 4 returns (Phase 3, or the rare Phase 2 stop) marks the data task and the page tasks
done and "Prepare your ranked test ideas" in progress; a page a call could not read is still
done (what is missing is a caveat). Phase 5's last message marks the last task done.

What makes a candidate worth carrying forward: a measured gap (segment A vs
segment B, page vs template peers, cohort vs baseline) that is large, sits on
meaningful volume, has a plausible mechanism a variant could act on, and
acts on the goal's metric. Generic best practices without a measured gap do
not qualify, and neither does a strong gap on a metric the user did not
ask about (it can earn one line under "Outside your goal").

#### Battery shape

`references/noibu-query-battery.md` is already consolidated: the
readiness reads live in Block 2; Batch 1 is queries #2 to #8 (device
baseline and its country sibling; top pages and scroll reach are one
query; #8 lists the domain's page groups), Batch 2 is #9 (one click-text
query over the goal's surfaces), #10 (landing attribution, only when an
underperformer exists), and the optional queries the goal's file or a
candidate calls for. Every entry in the battery carries its exact
`queryInput`; copy it rather than composing the JSON. There is never a
third batch.

#### Multi-market stores (read with Batch 1)

A store on Shopify Markets or any locale-routed storefront serves several
countries, prices and copy from one domain. Two signals, either one
enough: the top URLs in Batch 1 #5 carry a locale prefix (`/en-gb/`,
`/fr-fr/`, `/de-de/`), or the country sibling of #2 shows two or more
countries each above about 10% of sessions with conversion rates that
differ severalfold. When a store is multi-market:

- Treat the prefix (or the country) as the market. The top market by
  sessions is the one the page is written for; say so in the data line
  and the caveat.
- Compare the market the walkthrough was served (`read_home.storefront`:
  `country`, `routeRoot`, `pathPrefix`) with the top market. When they
  differ and a candidate depends on copy, price or layout, Phase 2
  re-reads the homepage and the PDP under the top market's prefix in one
  batch; otherwise note the difference and carry on.
- Rows with an empty COUNTRY_CODE that carry more than about 10% of
  sessions and convert near zero are not shoppers: exclude them from
  every baseline you cite and say so in one `caveats` line.
- The create screen has no market or country field a skill can set
  (location targeting is added in the console after creation): write the
  per-market condition in `setup.targeting` as a console follow-up, per
  `references/create-drafts.md`, and never claim the test is scoped to a
  market until that is done.

### Phase 2 — Extra site stops (rare)

Block 4 already read the homepage, the policy pages, and the goal's own
surfaces from the data, so most runs skip this phase. Run it only when a
surviving candidate depends on a surface nobody read: the top market's
storefront when it differs from the one served (above), search (empty
state, the #1 query from the data, typo tolerance; skip if search is not
instrumented), a paid landing page, or a candidate-specific URL. On the
run's tab, one `browser_batch` call per page (navigate → wait → the
fitting bundled script or one `find`); no screenshots here either. The
question per candidate is the same as in Block 4: does the proposed
variant already exist? Is the "problem" actually a defect? What does the
surface really contain? Record selectors and block containers for
anything a variation would touch here too.

The site read is done at desktop size in either browser; never make
mobile-layout claims from it — use the scroll/click query data for
those. A mobile prototype's capture (built-in browser, phone size) is the
place a mobile candidate is confirmed or killed on sight.

#### Browser efficiency rules

`references/site-validation.md` governs every browser call of the read
(bundled scripts pasted as the files read, one page per call, chunked
results, one fix-up per surface, no screenshots, one tab). Beyond it:

- Use one `find` for a single element the scripts do not cover, and
  `get_page_text` only for a policy page the fetch-based read could not
  get: on a homepage or collection page it costs thousands of tokens
  that stay in context for the rest of the run.
- A Chrome tab is opened only when a desktop prototype needs it.

### Phase 3 — Synthesis

Apply the inclusion rules, in this order:

1. Kill any candidate whose variant already exists on the site, or whose
   evidence dissolved under validation. Do not include them in the document.
2. Reclassify: anything that is simply wrong (copy contradicting policy,
   verified errors, broken pages, poor web vitals) is a defect, not a test.
   Fold a defect into a recommendation only as a one-line "Fix first" note
   when it lives inside that test's surface.
3. On a split-checkout store (Block 2), kill every candidate whose
   success metric is a checkout metric or whose change sits on a checkout
   page, and list none of them under "Outside your goal": the checkout
   session is on another domain and the test could not measure it. Then
   check every survivor against `references/platform-restrictions.md`
   for this store's platform, as its "Finder synthesis" bullet says.
4. Hold to the goal. When a goal was chosen, every test in "The tests"
   uses the goal's success metric, because that is the question the user
   asked. A survivor that most directly moves a different metric goes
   under "Outside your goal" as one line (at most two such lines), or is
   dropped; do not stretch it to the goal's metric with a weaker
   mechanism. For "All goals", rank across every catalogue primary metric.
5. Check the instrumentation under each candidate. When the payment step
   is thin (Batch 1 #3 depth 3, or the #4 PAYMENT_INFO_SUBMITTED counter,
   under about a fifth of completed checkouts), any candidate whose
   evidence is a drop-off between checkout start and completion is built
   on a gap in the data, not on shopper behaviour: drop it, and add one
   `caveats` line saying the payment step is not fully tracked
   and that fixing the instrumentation comes first. Checkout conversion
   rate itself stays valid on such a domain (completes are counted); only
   step-level claims are not.
6. Rank the survivors by evidence strength × traffic exposure × plausible
   effect, not novelty. Aim for 3 to 6 recommendations; if only 2 survive,
   ship 2 and say why the bar was high.
7. Label correlational evidence as such (self-selected cohorts like search
   users or email traffic justify running a test, never assuming the gap
   transfers).
8. Express every survivor in the create-flow's own fields (the setup block
   in `references/output-format.md`), with every success and secondary
   metric taken from this run's catalogue. A candidate that cannot be
   expressed there — no catalogue success metric even by proxy, or an audience that
   targeting cannot select (anything beyond UTM fields, device type, and
   country) — gets widened,
   reframed, or killed at this step, never shipped with fields the setup
   screen does not have.
9. Write each test's traffic line (`metricVolume`): how many sessions a
   week, in the test's own targeting, reach the event its success metric
   counts (add to cart, checkout completion, or the page group or URL),
   from Batch 1 #3 and #8 divided by the weeks in the window, rounded to
   two significant figures, plus the fixed clause "Noibu shows the days
   to a verdict at setup". When a candidate would be defensible on two
   supported metrics, pick the one with more weekly events and say so in
   one clause. Never write a day count, a required sample size, or an
   expected lift: the product computes "About N days to reach a verdict"
   from real traffic once the draft exists, and a number of yours next to
   it would be the one the merchant remembers. The battery's "Metric
   volume" section has the arithmetic.
10. **Drafts already in Noibu.** One `noibu_list_ab_tests` (all statuses; in Block 4 when the
   domain's test list has not been read yet). Then:
   - **Listed drafts:** status DRAFT (RUNNING, STOPPED and any other status are never listed), whose
     primary success metric matches the goal's metric (any metric for "All goals"), up to 5, newest
     first. Each goes into `page.json` `drafts[]` with its id, flag key, title, what the variation
     changes (its variation description, else its hypothesis, in one plain sentence) and surface.
   - **De-duplicate:** a candidate whose title matches a listed draft, or that changes the same
     element on the same page group, is dropped from `tests[]`; its `why` moves to that draft's
     entry (`why`, `matchedCandidate`). A draft with no matching candidate has `why: null`.
   - **Overlap line** for each remaining test when something applies: a RUNNING test on the same
     surface (title and status), or a third-party testing tool the walkthrough found. Omit the line
     when nothing applies.
11. Never fabricate numbers. Every figure in the output must come from a
   query, page, or document from this run. If a baseline was not measured,
   write "baseline shown at setup". Site facts come from the script JSONs
   of Blocks 3 and 4 (and Phase 2) verbatim, never from memory of how
   stores usually work.

### Phase 4 — Prototype check (no screenshots)

The finder takes no screenshots: a test is seen working in its prototype, built only when the
person asks (`references/prototype/README.md`). Every test and every listed draft gets a
prototype, so Phase 4 decides nothing about whether; it records the hints the prototype starts
from:

- `prototypeComponent`: the library component that fits (`sticky-bar`, `move-block`,
  `insert-block`, `replace-copy`), or `custom` for anything else
  (`references/prototype/components.md`);
- `prototypeViewport`: `mobile` when the targeting or the evidence is mobile, else `desktop`;
- a selector the design depends on that the read returned as `null` gets one fix-up `find` in the
  same message (the one allowed per surface); still missing is fine: the capture reads the page
  again when the prototype is built.

This phase also writes `walkthrough.json` in the working directory: every script JSON from Blocks
3 and 4 (and Phase 2, and `probe_theme`), chunks concatenated, unedited, under the script's name
(`references/site-validation.md`, "The record"). Never paraphrase the site read into prose.

### Phase 5 — Build and deliver

Write `page.json` exactly per `references/output-format.md` (every test's `setup` and
`createInput` say the same thing: `references/create-drafts.md`), including `route: "find"`,
`drafts[]`, each test's `origin: "finder"`, `prototypeComponent`, `prototypeViewport` and `handoff` block, and the `run`
block. Build with `python <skill-dir>/scripts/build_page.py page.json`: it writes `candidates.json`
(merging `walkthrough.json`), `findings-card.html` and, with drafts, `drafts-table.md`. Nothing is published.

In ONE message, with the final task updates and each browser tab left as it is (the prototype
reuses it; close a Chrome tab this run opened and no longer needs), render the findings card and
end the turn as `references/findings-card.md` says ("How it is built and rendered"). No follow-up
question of your own: the buttons are the follow-up.

The finder never creates a test, a prototype or a branch. A draft is created only by a "Create
A/B test in Noibu" click or by a build's Stage 2a; a prototype only by a "Preview test" click or route B.

An unattended or scheduled run ends the same way: the card renders and its buttons wait for
whoever opens the chat.

### Narrow pass (route B, "Create a specific A/B test")

One described change, checked fast, then straight into its prototype:

1. **Resolve and read.** Reuse Stage 0's domain. In one message: the readiness reads
   (`references/noibu-query-battery.md`, "Readiness"), Batch 1's queries scoped to the change's
   page group and the metric the person named (or the most direct catalogue metric for the change,
   chosen per `references/output-format.md`; ask only if two are equally direct; its goal file
   under `references/goals/` says which results matter), one
   `noibu_list_ab_tests`, and the site read of that one page (`read_home` for the storefront,
   then the fitting surface script, plus `probe_theme.js`), in the run's tab. No goal question, no
   Batch 2 unless a number the hypothesis needs is missing.
2. **Check.** Does the change already exist (visible on the page)? Then say so in one line and
   stop, offering route A. Does it match a DRAFT (title or same element on the same page group)?
   Say so in one line and continue with that draft (prototype entry E1d). Platform and blast
   radius were checked before the pass (SKILL.md, Stage 1 step 3).
3. **Write** `page.json` with `route: "requested"` and one test: `origin: "user"`, the title naming
   the change, `what` from the request, `why: null` (route B never shows data as the reason; the
   numbers read here go into `metricVolume` and the hypothesis only), `setup`, `createInput`
   (hypothesis: the mechanism, and that it was requested directly),
   `prototypeComponent`, `prototypeViewport`. Build (`build_page.py page.json`); no card.
4. **Open the prototype** (`references/prototype/README.md`, entry E4), reusing the tab.

The pass's first message starts with this line, word for word, and creates the task "Check the
change against your data and store" (SKILL.md, "The task list"):

> This may take a while. I'll check the change against your data and your live store, then build a prototype for you to try.

With no browser, "against your data, then build". The prototype that follows adds its own tasks
but says no second opening line. No browser: the pass runs on data and the
prototype is composed from the code, or from an outline of the page (`references/prototype/components.md`).
