# Starting a build ("Automate the implementation")

Read this when a build is asked for: an "Automate the implementation" click on a draft card, a typed "implement test 2" or "implement draft 987", or a prototype design that was just confirmed. It holds the entry, the environment check (Stage 1 step 6), Stage 1b and the order of the stage files. The gates and the rules that hold on every route stay in SKILL.md.

## Entering with the test already picked ("Automate the implementation")

The draft card's "Automate the implementation" button sends a request that starts with this skill's slash command:

> /noibu:ab-testing Automate test 2 of 3, "Quick add on collection cards", from the A/B test recommendations for www.store.com. It's already in Noibu as A/B test 1234.

The request is worded the way the person would say it; what to do with it is written here. The button exists only once a draft does, so its request always carries the "already in Noibu" sentence, and 2a adopts that draft. Typed equivalents ("implement test 2", "build the free shipping draft", "take draft 987 live") are handled the same way; without a draft, 2a creates one (or adopts one found by title). A confirmed prototype design enters here too, with its test (and its draft when one exists) as the pick (`references/prototype/README.md`, "Confirm").

The person already chose the test, so never ask them to choose it again:

1. Load this chat's `candidates.json` (next to `page.json` in the finder's working folder; accept it when `schema` is `noibu.ab-candidates/1` and `domainId` matches). A ranked test is found by `title` (exact, then case-insensitive), then `rank`; a draft by its id in `drafts[]`. A draft named by id that this chat has never seen (a typed "implement draft 987" with no finder run): read it with `noibu_list_ab_tests`, build its `createInput` from the draft's own fields, and say in the Stage 4 summary that it had no evidence file. Tests from another chat or a pasted link are never loaded: say in one line that this chat doesn't have them and offer the first card.
2. De-duplicate that one test: refresh with one `noibu_list_ab_tests` (all statuses). RUNNING or STOPPED with that title: stop and say so. DRAFT: 2a adopts it.
3. Stage 0 (SKILL.md) runs first; skip the first card; run Stage 1 step 6 (environment, split checkout, setup questions), then Stage 1b.
4. **Stage 1b still asks what to automate.** The request says *which* test to build, not how much of the work to automate, so the test summary and the options question follow on every entry (Stage 1b). Words inside the quoted test title never name a mode. When the test's prototype is still being edited (its `state.json` says `editing`), run the confirm steps on the design as it stands first (`references/prototype/README.md`, "Confirm"), then carry on here, so the code follows the page the person was looking at. When the test has a confirmed prototype design, Stage 2c reads `references/build/prototype-to-code.md`.

A second click on a test whose build is under way gets one line pointing at the build already running, never a second build. A card click needs no acknowledgement of its own.

## Stage 1 step 6: detect the environment, check split checkout, then ask the setup questions

Runs when a build starts ("Entering with the test already picked"). A prototype opened earlier may have run part of it already (its connection check, `references/prototype/connections.md`): skip what the environment profile already records, and never ask again for a connection the person already declined in this chat. Run 6a to 6d silently, with nothing appearing in the chat (no connector, plugin or skill suggestion cards: SKILL.md, "Rules that apply throughout"), and record an **environment profile** (git host, repo, default branch, write path, platform, Shopify connector off / read-only / write, `noibu:store-preview-qa` gate open / closed, preview method, proof-of-live method). Read `platforms.md` here.

   **6a. Shopify connector, then platform.**
   1. **Check for the Shopify connector.** Load the `mcp__Shopify__*` tools with ToolSearch. If they exist, call `get-shop-info` and confirm the shop's primary or myshopify domain matches the Noibu domain. Tools absent, call fails or a different shop → connector **off**. Don't stop or ask the user to connect it here; carry on neutrally and record it. This check is `ToolSearch` and that one call, nothing more: don't call `ListConnectors`, `SearchMcpRegistry`, `SuggestConnectors`, `SuggestPluginInstall` or `SuggestSkills` during detection, because each renders a connector tile in the chat before the user has asked for anything that needs it. The connector is offered only if the user later picks the Shopify theme preview (`references/run-modes.md`, "When the pick needs a connector").
   2. **Connector matches** → read `references/shopify-connector.md` sections 1 and 2: they settle connector **write** / **read-only** / **off** and whether the `noibu:store-preview-qa` gate is open. **Connector off** → the gate is **closed**; skip that file for the rest of the run.
   3. **Identify the platform** as `platforms.md` says (code tree first, else `siteType`). The connector doesn't change the platform; it only unlocks the Admin API paths `platforms.md` describes for Shopify.
   4. **Check the picked test is actionable and safe on that platform** (`references/platform-restrictions.md`). A test that fails stops here, before any draft, branch or preview exists.

   **6b. Git host, repo and write path.**
   1. **Find the repo.** In order: a repo URL the user gave; a connected folder on the user's computer (`git remote -v` via `device_bash`); a "Variation code: <PR link>" line in the picked test's Noibu draft or in a sibling test's hypothesis (from the `noibu_list_ab_tests` call the finder or the de-duplication made), or existing work step 3 found; then search each host you can reach for the store's name/domain and for code mentioning `NoibuFeatureFlag` (across everything the account can reach, its organizations' repos included, never only the repos the account owns). Earlier A/B PRs that mention flag keys are the strongest signal. Confirm access with one read. Ask only if all of that fails (6e).
   2. **Classify the host** from the remote URL (`references/git-hosts.md`).
   3. **Pick the write path**, first that works:
      1. A connected connector/MCP for that host (which connector serves which host: `references/git-hosts.md`, "Connector per host"; Bitbucket's is Atlassian, and GitLab and Azure DevOps have none). Check with ToolSearch only: the host's tools present and one read (e.g. `get_me`) succeeding means this rung works. Don't call `ListConnectors`, `SearchMcpRegistry` or `SuggestConnectors` during detection; they render connector tiles in the chat. If the host's tools are absent, or present but the read fails on authentication, drop to rung 2 silently and record that rung 1 is missing (or needs reconnecting): the connector is offered only if the user then picks a pull-request mode in Stage 1b (`references/run-modes.md`, "When the pick needs a connector"), where it answers a request they just made.
      2. The host's CLI, already authenticated, on the user's computer (`device_bash`) or in the cloud workspace (which CLI: `references/git-hosts.md`).
      3. Plain `git` on the user's computer with their existing credentials: push the branch, then give the user the host's "create pull request" link.
      4. Nothing can push: produce a patch (`git format-patch`) and hand it over with the PR body ready to paste.

      Never ask the user to paste a token into the chat. If auth is missing, say which CLI login or connector would unlock the next rung, and continue on the rung you have.

   **6c. Preview method and proof-of-live method.**
   - **Preview**, first that applies:
     1. Gate open (6a): `noibu:store-preview-qa` builds the unpublished theme `platforms.md` describes, per `references/shopify-connector.md`. This is the only case that ever calls `noibu:store-preview-qa`.
     2. The repo's CI posts a per-PR preview deployment. Decide from the CI config (files listed in `references/git-hosts.md`); don't guess.
     3. Shopify with the connector off or read-only: Shopify CLI `shopify theme push --unpublished` if it's installed and authenticated on the user's computer. If it's unclear whether the store is a Shopify theme store and this rung depends on it, ask in the 6e `AskUserQuestion` ("Is <store> built on Shopify?" — theme / headless / another platform / not sure; "not sure" or unattended → not Shopify).
     4. Otherwise the platform's "how to see a change before it ships" from `platforms.md` (usually a staging URL the merchant provides — ask for it).
     5. None possible: QA on production after merge and before Start (the flag returns the control for everyone until the test starts). Say this plainly at gate 2.
   - **Proof of live:** `platforms.md`'s "how to prove the code is live" for the platform. The Admin API checksum route only when the connector has `read_themes`; otherwise the served-asset fetch, and failing that a human attestation.

   **6d. De-duplicate on the git host and check split checkout.**
   - On the git host, list branches and PRs for A/B work on the picked test's idea: open PRs, **closed-unmerged PRs**, `agent/ab-*` branches whose code carries the test's flag key, and Shopify preview themes named `nb-ab …`. An open PR on the same test is adopted by 2a and a new PR says which one it supersedes. A closed-unmerged PR or a stale branch is surfaced in one line, then one `AskUserQuestion`: `Rebuild fresh (Recommended)` or `Reuse that branch`.
   - If the picked test touches checkout (a checkout success metric or a `checkout` `surfaceTemplate`), follow `references/split-checkout.md` before creating anything (its "same card format as Stage 1 step 4" means a title-only `show_widget` list of the other tests on the findings card). Otherwise skip it.

   **6e. The setup questions.** Only what 6a to 6c left unresolved goes to the user, in one `AskUserQuestion` (repo, staging URL, "Is <store> built on Shopify?"), with the picked test named in the question text so the user sees why it is being asked ("To build “<title>”, what's the link to <domain>'s code repository?"). The repo question asks for the repo's link, never for the host: classify the host from the link, and when that host's connector isn't connected, offer that connector's card (`references/run-modes.md`, "When the pick needs a connector"). Nothing unresolved → no question; go straight on to Stage 1b.

## Stage 1b: Summarize the test and ask what to automate

The person has said *which* test; this stage asks *how much* of the rest to automate, before anything more is created. People differ here: a developer may want to read the code before a pull request exists on their repo, a merchant may want to see variation B on a preview theme first, and someone who trusts the flow wants it to run through to a live test.

Read `references/run-modes.md` and follow it. In short:

1. **Summarize the test inline, as chat text, not a widget** (`run-modes.md` section 3, "The test summary"): title, what changes and why with at most two evidence numbers, where / targeting / success metric / volume, overlap and fix-first when present, a "Design" row when a prototype was confirmed (its link and version), and the "A/B test in Noibu" line linking the draft in the console. Every value comes from the test's `candidates.json` entry.
2. **Then the options question** (`run-modes.md` section 3): one `AskUserQuestion`, "What would you like to automate?", with the run modes this store gets (section 2), in their fixed order, labels and descriptions word for word. Nothing between the summary and the question. Don't start Stage 2 before it is answered.
3. **Match the answer to a mode** (`run-modes.md` section 4) and check it against the profile ("When the pick needs a connector"). Then record the mode, add that mode's tasks (SKILL.md, "The task list"), and continue into Stage 2 in the same turn, starting with the mode's opening line (`run-modes.md` section 4, "The opening line"). A typed request that already named a mode ("just open a pull request for test 2") is that pick: show the summary and skip the question. If the person names a different mode before Stage 2d, it replaces the pick.
4. A reply that edits the test is applied first, and the summary and the question are shown again; a reply naming another test goes back to Stage 1.
5. **Unattended:** no question, and never `full`. `pr` when a PR can be opened, else `preview`; say so at the top of the run's last message.

Which stages each mode runs: `full` 2 → 3 → 4 (merge gate) → 5; `pr` 2 → 4 (next-step table); `theme` 2a–2c → 3 → 4 (next-step table); `preview` 2a–2c → 4 (next-step table). The next-step table after a partial mode offers the longer modes, reusing everything already made.

## Stages 2 to 5

Once the mode is recorded, read `references/build/stage-2-draft-code-pr.md` and run Stage 2 (and `references/build/prototype-to-code.md` at 2c when the test has a confirmed design); then `references/build/stage-3-qa.md` when the mode includes Stage 3; then `references/build/stage-4-5-handoff-and-start.md` for the hand-off, the gate, and (in `full`) verify-live and Start. Read each one when its stage begins.

## Shared references (read, never restate)

SDK and platform facts live in one place, bundled here under `references/shared/`, so a product change is made once:

- **SDK** — `references/shared/noibu-feature-flag-sdk.md`: flag keys and variation values, reading the assignment (incl. the `variant` vs `variation` gotcha), what the platform records, lifecycle, the gating helper, and the customer-theme conventions to detect before using.
- **Platforms** — `references/shared/platforms.md`: how to identify the platform, where each surface lives, how to see a change before it ships, how to prove code is live. Its Shopify row carries the theme caps by plan, used in Stage 1 step 6a when the Shopify connector matches.
- **Platform restrictions and blast radius** — `references/platform-restrictions.md`: what the merchant can change on each `siteType`, and the rules that keep a merged variation from touching anything beyond the tested element.
- **Hand-off** — `references/handoffs/candidates.md`: the shape and field rules of `candidates.json`, the finder's machine-readable output (each test's evidence numbers, surfaces, selectors, site facts, exact create arguments, plus the run's readiness, existing tests and killed ideas).

Read `platforms.md` in Stage 1 step 6 and `noibu-feature-flag-sdk.md` before Stage 2b. If one of them is missing from this skill's folder, stop and tell the user the shared A/B references are missing; don't work from memory. The build half adds only what those files don't cover: git-host mechanics, the Shopify-connector check, CI preview deployments, and the stage orchestration. If a shared file looks wrong or contradicts what you observe (e.g. the console snippet), follow the shared file's own instruction for that case and report the discrepancy to the user; never patch around it here.

## The build's references (read only when the condition holds)

| File | Read when |
|---|---|
| `references/shopify-connector.md` | Stage 1 step 6a finds the Shopify connector connected to this store. Covers the theme-access check, the `noibu:store-preview-qa` gate, building the preview with the gate open, and preview-theme housekeeping. |
| `references/git-hosts.md` | Stage 1 step 6b, once the host is known: host classification, CLI per host, the PR open/comment/merged commands, PR templates, CI preview config files. Read only the detected host's parts. |
| `references/split-checkout.md` | The picked test touches checkout (Stage 1 step 6). |
| `references/build/prototype-to-code.md` | Stage 2c, when the picked test has a confirmed prototype design. |
| `references/run-modes.md` | A test has just been picked for building (Stage 1b), and again when a partial mode ends (Stage 4). Covers the four run modes, the inline test summary, the options question, the next-step table, the phrases, resuming, and "When the pick needs a connector". |
| `references/build/stage-2-draft-code-pr.md` | The run mode is known (end of Stage 1b). Stage 2: the Noibu draft, the implementation snippet, the variation code, the PR, the `preview`-mode diff. |
| `references/build/stage-3-qa.md` | A mode that includes Stage 3 reaches it (`full`, `theme`, or a follow-up "QA it, then merge and start"). Also governs the browser in Stage 5. |
| `references/build/stage-4-5-handoff-and-start.md` | Stage 2 (or 3) is done: the hand-off summary and gate for every mode; verify-live and Start for `full`. |
| `references/qa-checklist.md` | The `noibu:store-preview-qa` gate is closed (Stage 3), or QA was deferred to production (Stage 5). |
| `references/platform-restrictions.md` | Stage 1 step 6a (the re-check of the picked test) and Stage 2c (the diff review). |

## Rules for a build

In addition to SKILL.md's "Rules that apply throughout":

- Call `noibu:store-preview-qa` only when the gate is open (6a); never on a non-Shopify store.
- Theme file writes through the Shopify connector go only to an unpublished preview theme this run created or the user approved for reuse. Never to the live theme or any theme without the `nb-ab ` prefix. The prototype loop never writes theme files at all (the Noibu theme tools are read-only there).
- Never delete a theme without the user's go-ahead for that exact theme in this run.
- Don't copy SDK or platform facts into this skill, the PR body or code comments beyond what the task needs; cite the shared files.
- Never create a Noibu draft, branch or PR for a checkout-metric or checkout-page test on a split-checkout store (step 6d).
- Do only what the chosen mode promised. A `preview` run pushes nothing; a `pr` run opens no preview theme and starts nothing; a `theme` run opens no PR.
