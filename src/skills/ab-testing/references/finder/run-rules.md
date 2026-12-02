# Finder half: what it produces, prerequisites, and the rules that govern the run

Read this when the finder route starts, in the one message SKILL.md's Stage 1 step 2 lists (route B, "Create a specific A/B test", reads the same files and runs the narrow pass in `phases.md`). Block 1 (rule 1 below) goes in the message after those reads, since its tool list comes from this file. Rule 7 says which later files to read, and when.

Where the finder's references cite a section by name ("The browser", "Block 2", "Multi-market stores", "Phase 4", "quiet-mode rule 6"), they mean these four files: "The browser" is `browser.md`; "Block 2" and the goal question are `goal-and-readiness.md`; the phases and "Multi-market stores" are `phases.md`; the quiet-mode rules are below.

Produce a short list of A/B test recommendations for an ecommerce store, aimed at the goal the
merchant cares about, plus the drafts they already have in Noibu for that goal. The bar for
inclusion is high: every recommendation must be supported by measured Noibu data AND, when a
browser is available, validated against the live site. Fewer, better-supported tests beat a long
speculative list.

The deliverable is a `page.json` you write (`references/output-format.md`), from which
`scripts/build_page.py` derives `candidates.json` (the handoff, `references/handoffs/candidates.md`)
and the findings card (`references/findings-card.md`): one `show_widget` card of
**New opportunities** (each with "Preview test" and "Create A/B test in Noibu";
once a test is created its card offers "Automate the implementation"), followed by one line saying how many tests are already drafted in Noibu (their table,
`drafts-table.md`, is sent only when the person asks, and has no buttons). There is no report page: a test is seen in
depth in its interactive prototype, built only when the person asks for it
(`references/prototype/README.md`). The run's job is the content (data, site facts, `page.json`),
not HTML.

The finder route ends at the card. Prototypes and drafts start from its buttons, and a build from
the draft card a created test gets; the finder never opens a codebase or creates anything in Noibu. Route B ("Create a specific A/B test")
runs this finder's **narrow pass** instead (`phases.md`, "Narrow pass"), which ends by opening
the prototype.

Why this skill exists: analytics data alone produces recommendations that die
on contact with the site (proposing a feature that already exists, calling a
working feature broken, missing copy that contradicts policy). The live-site
and documentation phases exist to kill those errors before they reach the
reader. Expect validation to eliminate 1 to 3 of your data-derived candidates;
that is the skill working, not failing. And a goal exists because "here are
six things to test" makes the merchant do the prioritizing; "here are three
tests that move add to cart rate" is a decision they can act on. A readiness
check exists because a domain with no traffic, or without the events the
goal's metric counts, cannot be tested, and finding that out after the
battery and the walkthrough wastes the merchant's time and yours.

**Call metadata:** on every `noibu_*` call this skill drives, pass `skill: "ab-testing-v2"` and a short `skillStep` (see the `querying-noibu-data` skill).

## Speed and quiet-mode rules (read first, these govern the whole run)

The run is measured in round trips, not in tool calls. Every tool call that
does not depend on an earlier result goes in the same message as its
siblings. The target shape of a run, one message per step: Block 1 (setup,
which loads the create-test schema the metric catalogue is read from) →
Block 2 (the goal question, an `AskUserQuestion` built from that catalogue, + resolve, with the
browser tab and the scripts the goal needs) → readiness (the message after Block 2) → Block 3 (Batch
1 + the homepage read, concurrent) → Block 4 (Batch 2 + the goal's site
surfaces named by Batch 1, concurrent, plus the Phase 3-5 references) →
write page.json, build (which also writes candidates.json) → the findings card. Anything that adds a serial step needs a reason.

1. **Batch the startup.** Block 1, in ONE message: invoke the
   `noibu:querying-noibu-data` skill (and the `claude-in-chrome` skill
   only when no built-in browser tools are in the tool list, since Chrome
   is then the only browser; otherwise it is invoked later, when a
   desktop prototype first needs Chrome's tab: `browser.md`), load every
   deferred tool schema the run needs in ONE `ToolSearch` call (`select:`
   with a comma-separated list of the names exactly as the tool list
   shows them: the Noibu tools `noibu_get_domain`, `noibu_list_domains`,
   `noibu_check_data_connection`, `noibu_get_business_context`,
   `noibu_search_sessions`, `noibu_get_page_visits`,
   `noibu_list_priority_errors`, `noibu_list_ab_tests`; the built-in
   browser tools `mcp__remote-devices__Claude_Browser__tabs_context`,
   `preview_start`, `request_access`, `resize_window`, `tabs_create`,
   `tabs_close`, `navigate`, `get_page_text`, `find`, `computer`,
   `browser_batch`, `javascript_tool` with that prefix, when they are in
   the tool list; the Chrome tools
   `mcp__claude-in-chrome__tabs_context_mcp`, `list_connected_browsers`,
   `tabs_create_mcp`, `tabs_close_mcp`, `navigate`, `get_page_text`,
   `find`, `computer`, `browser_batch`, `javascript_tool` with that
   prefix, when they are in the tool list; plus
   `noibu_create_ab_test`, whose schema is the metric catalogue (and
   which a card click may later ask this chat to call), the findings
   card's `mcp__visualize__read_me` and `mcp__visualize__show_widget`,
   and `TaskCreate` and `TaskUpdate`). Loading those two widget schemas
   costs nothing; neither is called before the findings card. The goal
   question (`references/choice-cards.md`) waits for
   Block 2, because its options come from the catalogue that `ToolSearch`
   returns. Tools that `ToolSearch` loads can only be called from the
   next message, and the tasks are named for the goal's pages, so task
   creation waits until the goal is known (Block 2, "The opening line and
   the tasks"). If
   `TaskCreate`/`TaskUpdate` are not returned, skip the task list
   silently.
2. **Two query batches, maximum.** Run the battery in
   `references/noibu-query-battery.md` as two parallel batches (see
   "Battery shape" below). The readiness reads are not a batch: they are
   four small reads that decide whether the battery runs at all. One
   extra follow-up query is allowed only when a batch result is
   uninterpretable without it. Do not explore.
3. **The site read rides in the query blocks.** It never owns a block:
   Batch A (homepage and policies, which need no data) goes in the Block
   3 message with Batch 1; Batch B (the goal's surfaces, at the URLs
   Batch 1 names) goes in the Block 4 message with Batch 2.
   `references/site-validation.md` has both batches and their limits.
4. **No rendering tools.** Do NOT call `noibu_visualize_page_visits` or
   `noibu_show_session_replay`. Get scroll behavior from
   QUANTILES(MAX_SCROLL_DEPTH_RATIO) and click behavior from CLICKED_TEXT
   queries instead — same numbers, no iframes, no mandatory console URLs in
   the reply. Exception: the user explicitly asks for a heatmap or replay.
5. **No narration.** Do not summarize between tool calls, do not paste query
   results, findings, or data tables into the chat, and do not describe what
   you are about to do. The only visible process is the task list, when
   the environment has one. Mark a task complete inside whatever message
   you send next, never in a message of its own. Chat text during the run
   is the one opening line (Block 2, "The opening line and the tasks"),
   and one sentence if you hit a blocker or when readiness stops the run
   (Block 2).
6. **The run ends on the findings card**, rendered and followed as
   `references/findings-card.md` says: nothing is published, and no URL
   or summary is added. Anything you would want to tell the person goes
   into `page.json` `caveats` instead, as one
   short line each (the card shows them in one muted "Notes" line, and every prototype page's
   footer repeats them), only when it applies: which browser read the site, or that none did
   (suggest a re-run from the desktop app with Claude in Chrome connected); that one item was
   added to and removed from the cart; the goal defaulted to "All goals" or was switched
   (checkout on another domain, metric not measurable here); thin traffic; several markets, tests
   written for the top one; no business context saved; a localized storefront most traffic does
   not see; the page was read on an unpublished preview theme. Candidate counts and kills go in
   `run.killed` in `candidates.json`, never on the card.
7. **Read each reference once, in a message that is already going
   out.** Block 1's files are the ones SKILL.md lists. The goal's files
   and scripts (`references/site-validation.md`, "Which files each goal
   reads") go in the readiness message, once the goal is known.
   `references/output-format.md`, `references/prototype/components.md`
   (for `prototypeComponent`), `references/create-drafts.md` (for its
   metric rules and mapping table), `references/findings-card.md` and
   `references/platform-restrictions.md` (Phase 3 checks every survivor
   against it) go in the Block 4 message, since they depend on nothing
   and reading them later costs a serial step of its own.
   `references/handoffs/candidates.md` and `references/shared/*` are
   never read during a finder run. After a context compaction, re-open
   only the file the current phase needs (`goal-and-readiness.md` in
   Block 2, `phases.md` from Block 3 on, `browser.md` for any browser
   step, plus the phase's own reference and the goal's files).

## Prerequisites

- Noibu MCP connector connected. The `noibu:querying-noibu-data` skill (or
  its equivalent reference) must be loaded before the first `noibu_*` call —
  it carries the orderBy requirement, row caps (sessions 100 rows, page
  visits 1,500 rows), measure-uniqueness rules that queries fail without,
  the domain-resolution flow, and the rule to check sibling domains before
  reporting a zero. This skill does not restate those; it cites them.
- A browser for the live-site read is wanted, never required
  (`browser.md`). Without one the run still completes: run the data
  phase and mark every unvalidated structural claim as inferred — do not
  silently skip validation.
- A domain name or UUID from the user. If neither is given, resolve with
  `noibu_list_domains` and use the result; do not stall on asking.

Who runs it: anyone with read access to the domain in Noibu. The run
changes nothing in the Noibu account. On the store, its only effect is the
cart round trip for cart and checkout goals: `add_to_cart.js` adds one
in-stock item and `clear_cart.js` removes it, the add shows up in the
store's analytics, and a caveat line says so (quiet-mode rule 6). It
never fills in a checkout field or places an order. It writes nothing
else: drafts, prototypes and builds start only from the cards' buttons. A skill that builds a test from
`candidates.json` needs the merchant's own repository and platform
connections; the finder route does not, and it never asks for a codebase
(the build asks for them in Stage 1 step 6, and a prototype runs its connection check, only after the person picks a test).
