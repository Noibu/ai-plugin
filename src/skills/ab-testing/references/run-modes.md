# Run modes: the test summary, the options question and the next-step table

Read this at Stage 1b (a test has just been picked for building) and again whenever a partial mode finishes (Stage 4). It holds the four run modes, the inline test summary, the options question, the next-step table, the phrases, resuming, and "When the pick needs a connector".

**Every build asks what to automate.** Stage 1b shows the test summary and then the options question (section 3), whichever way the build was asked for: the draft card's "Automate the implementation" button, a typed request, or a confirmed prototype design. No request is read as `full` by default. The question is skipped only when a typed request already names a mode by one of section 4's phrases, and in an unattended run (section 4). The next-step table (section 5) offers the longer modes after a partial one.

Contents:
1. The four run modes
2. Which options appear (from the environment profile)
3. The test summary and the options question (Stage 1b)
4. Reading the reply and resuming
5. The next-step table (end of a partial mode)

## 1. The four run modes

A mode is how much of the work the person asks Claude to automate before it stops and hands control back. Every mode starts the same way (Noibu draft → implementation snippet → variation code, Stage 2a–2c); they differ in what happens after the code exists.

| Mode | Option label | Runs | Stops at | Creates |
|---|---|---|---|---|
| `full` | Launch an end-to-end test | 2 → 3 → 4 → 5 | The merge gate (user merges), then Start | Draft, branch, PR, preview, running test |
| `pr` | Prepare a pull request | 2 (incl. 2d) | Right after the PR is open; next-step table | Draft, branch, PR |
| `theme` | Preview on a Shopify theme | 2a–2c → 3 | After QA on the unpublished theme; next-step table | Draft, local branch, `nb-ab` preview theme |
| `preview` | Just show me the code | 2a–2c | After the diff is shown; next-step table | Draft, local branch, a patch file |

The cards and questions speak the merchant's language, not the toolchain's. Their labels and descriptions never name a git host, a connector, a branch, a repo, a preview method or a CLI: a merchant choosing what to automate does not need to know that the branch will be called `agent/ab-…` or that the pull request goes to GitHub, and a developer finds those details in the hand-off summary and the pull request itself. Where a host has its own word for a pull request (GitLab's merge request), still say "pull request" on the card and switch to the host's word once the run is talking about a specific one.

Why the draft is created in every mode: the flag key and variation keys come from the draft, and the code can't be exact without them. A draft is invisible to shoppers and costs nothing, so it is the one write every mode shares. Nothing else is created until the mode says so.

Why `preview` is always last: it is the smallest step, and the question reads from most automated at the top to "just show me the code" at the bottom, so the person can scan down to the amount of automation they want.

The two gates hold in every mode: the user merges, and the test starts only once the code is proven live.

## 2. Which options appear

For the options question and the next-step table, decide from the environment profile recorded in Stage 1 step 6, which every entry has run by then (a confirmed prototype included). Order is fixed: `full`, `pr`, `theme`, `preview`. Drop the ones that don't apply; never reorder.

| Option | Shown when | Label |
|---|---|---|
| `full` | Always | "Launch an end-to-end test" |
| `pr` | Always | "Prepare a pull request" |
| `theme` | The store runs on a Shopify Online Store theme (6a step 3, or `candidates.json`'s `platform`), whether or not the Shopify connector is connected | "Preview on a Shopify theme" |
| `preview` | Always | "Just show me the code" |

The two pull-request options appear even when no way to open a pull request was found, and the theme option appears even when the Shopify connector is off. The missing piece is handled when the person picks the option (section 4, "When the pick needs a connector"): at that moment they are told what is needed and offered the connector, which is far more useful than a question that silently lacks the option they wanted. Nothing in the question itself mentions the gap.

Notes:
- Already-existing work (the entry's de-duplication and step 6d): a DRAFT in Noibu is adopted in every mode; an open PR on the same idea is linked on the summary's "Open pull request" line and mentioned in the hand-off summary and the new PR's body, never in the question.
- `full` with no preview method (6c rung 5): QA runs on production after merge, before Start, as Stage 3 already does; say so at the merge gate, not in the question.

## 3. The test summary and the options question (Stage 1b)

Stage 1b is two parts: the test summary as plain chat text, then the options question.

### The test summary (inline text, no widget)

The summary asks nothing and has no buttons, so it is ordinary structured chat text rather than a `show_widget` card: it renders at once, costs a fraction of the tokens, and keeps its links clickable. Send it first, on its own (in a host where text written between tool calls is summarized rather than shown verbatim, such as Cowork, send it with `SendUserMessage`), then ask the question.

Every value comes from the picked test's `candidates.json` entry, the environment profile and the Noibu draft; never type a number from memory. `[...]` are placeholders; drop any line marked "only when present" that has nothing to show.

```markdown
| | [Test title] |
|---|---|
| **Store** | [domain] |
| **Change** | [One sentence: what changes for variation B, from devNotes.] |
| **Why** | [One sentence: why, from `why`, with at most 2 numbers from evidence[].numbers.] |
| **Where** | [surface / surfaceTemplate, e.g. Collection pages] |
| **Targeting** | [targeting, e.g. Mobile, all countries] |
| **Success metric** | [success metric label] |
| **Volume** | [metricVolume, e.g. ~4,200 sessions/week] |
| **Overlap** | [overlap line] (only when present) |
| **Fix first** | [fixFirst] (only when present) |
| **Design** | [[Prototype v<n>](<prototype url>), confirmed] (only when a prototype was confirmed) |
| **A/B test in Noibu** | [[Draft <id>](https://console.noibu.com/<domainId>/ab-tests/<id>) \| Not created yet] |
| **Open pull request** | [[#n](url) on the same idea] (only when step 6d found one) |
```

The whole summary is one two-column markdown table so it scans as label and value. Its header row is the test itself: the first cell left empty and the test title in the second; the domain is the first row, labelled Store, never a generic header such as "Test setup" or "Field / Value". Keep every cell to one line (a markdown table cell can't hold a line break): Change, Why, Overlap and Fix first are one short sentence each, and a pipe inside a value is escaped as `\|`. Drop a row marked "only when present" rather than leaving it empty. Leave a blank line before the table and after it.

"A/B test in Noibu" always appears and links the test's page in the Noibu console (`https://console.noibu.com/<domainId>/ab-tests/<testId>`), so the person can open the test without searching for it. "Not created yet" only when no draft exists (a typed request or a confirmed prototype, with the Create button never clicked); Stage 2a creates it then.

The table is the whole message: no heading above it, no intro sentence ("Here's the test you picked"), no source or date line under it ("From your add to cart rate test recommendations (Oct 27, 2026)"), and nothing between it and the question.

### The options question

One `AskUserQuestion` (single select), never a widget, asked right after the summary. Question text exactly "What would you like to automate?" (when a prototype design was confirmed on the way into this build, "Design confirmed. What would you like to automate?"), with the modes section 2 allows, in its order, label and description as written here:

| Label | Description |
|---|---|
| Launch an end-to-end test | Open a pull request on my code repository, check preview. Once merged, confirm it's live and start test. |
| Prepare a pull request | Open a pull request on my code repository. |
| Preview on a Shopify theme | Build an unpublished copy of my live theme with the change and check it. Shoppers never see it. |
| Just show me the code | Nothing is pushed or published, I show the code here. |

Nothing is appended to a label or description (no host, branch, repo, preview method or connector note, no "(Recommended)", no line about drafting the test in Noibu). The descriptions are in the person's voice ("my code repository") because each one is what they are asking Claude to do. What a mode reuses or supersedes belongs in the hand-off summary.

The answer is the tool's result in the same turn; section 4 reads it. Don't start Stage 2 before it is answered. When the person is there but the question comes back empty or dismissed, don't pick for them: send one short message listing the options and asking them to reply with one, then wait. An unattended run never asks (section 4).

The same question, without the summary, is how to answer "what are my options?" at any other point of a build.

## 4. Reading the reply and resuming

Match the request, an option's label, a next-step table row's label, or any paraphrase of one, to the mode:

- "launch an end-to-end test", "end to end", "run it", "all the way", "merge and start" → `full`
- "prepare a pull request", "pull request only", "merge request only", "just the PR", "open a PR" → `pr`
- "preview on a Shopify theme", "theme preview", "preview theme" → `theme`
- "just show me the code", "preview the implementation", "show me the code", "just the diff" → `preview`

Then check the pick against the environment profile ("When the pick needs a connector", below) before starting Stage 2. A request with no mode named (an "Automate the implementation" click, "implement test 2", "build it", "take it live") is never read as `full`: it gets the options question. Words inside a quoted test title don't name a mode.

A reply that instead changes the test ("make it the whole card, not just the button") is an edit to `createInput` / `devNotes`: apply it, say which fields changed, and show the summary and the question again with the new values. A reply that picks a different test goes back to Stage 1. After a prototype confirm, a reply that is a design edit or "keep editing" goes back to the prototype (`references/prototype/README.md`, "Exits").

Unattended (scheduled, or no reply in this run after a reasonable wait): don't pick `full`. Take `pr` when a PR can be opened, since a PR is reviewable and reversible; otherwise `preview`. Say which was taken, and why, at the top of the run's last message.

Record the mode in the environment profile and add tasks for the stages it includes (Stage 2 always; 3 for `full` and `theme`; 4 always; 5 for `full`), named as SKILL.md's "The task list" names them. Each task moves as its own piece of work starts and ends: the pull request task when Stage 2d starts, each QA task when that size's checks start. When one step covers both sizes, the two QA tasks move together. If no preview was possible, delete the preview task; the QA tasks wait for Stage 5.

**The opening line.** The message that starts Stage 2 begins with the mode's line, word for word, and nothing else in chat. It is said once per build and names no duration:

| Mode | Opening line |
|---|---|
| `full` | This may take a while. I'll write the variation code, open a pull request, then run QA on mobile and desktop before handing it to you to review and merge. |
| `pr` | This may take a while. I'll write the variation code and open a pull request for you to review. |
| `theme` | This may take a while. I'll write the variation code, put it on an unpublished preview theme, then run QA on mobile and desktop. |
| `preview` | This may take a while. I'll write the variation code and show it to you here. Nothing is pushed or published. |

A continue reply from the next-step table (section 5) starts the same way, naming only the work still to do in the same words ("This may take a while. I'll run QA on mobile and desktop, then hand it to you to review and merge.").

### When the pick needs a connector

Three triggers reach this flow: a pull-request mode (including `full`) with no working git-host connector; the Shopify theme preview with no Shopify connector (or a dropped one); and **the prototype's connection check** (`references/prototype/connections.md`, section 3), which follows its own questions and offers the git-host and Shopify connector cards the same way, then returns to the prototype's tier.

Two picks can land on a gap that Stage 1 step 6 found but did not mention, and a git-host connector can also drop partway through the run. This is the one place in the skill where a connector is recommended, and it is done here rather than during detection because now the person has asked for the thing the connector unlocks, so the recommendation answers a question they just raised instead of interrupting them with one they didn't.

**`full` or `pr` (or a follow-up "create the pull request" from `preview` or `theme`) with no working connector for the git host** (write path rung 1 not available, whatever rungs 2 to 4 could do). "No working connector" covers three cases, handled the same way:

- the host's tools are absent (6b recorded rung 1 as missing);
- the tools are present but 6b's read failed on authentication (6b recorded rung 1 as needing reconnection);
- rung 1 worked at detection, but a call in Stage 2d (branch, file write, push, `create_pull_request` or the host's equivalent) fails on authentication: a 401/403, "bad credentials", an expired or revoked token, "re-authenticate"/"re-authorize", or a connection error naming the connector. Stop 2d there without retrying the call, keep the commit on the local branch, and run this flow before saying anything else about the failure.

In every case the fix is offered as the connector card, never as written instructions. Don't tell the person to "re-authorize the connector" or "reconnect it in settings", and don't ask them to type the repo as `owner/repo`: the card's Connect button is where connecting and re-authorising both happen, and the repo is found once the connector works (step 3).


1. **Ask for the repo's link**, unless the repo or its host is already settled beyond doubt (a remote URL read from the repo, a link the person gave, or a host connector that is installed but failing, which names the host itself). One `AskUserQuestion`, with the test named so the question has a reason: "To open a pull request for “<title>”, what's the link to <domain>'s code repository?" Options: "Paste my repo link" (the link goes under Other or in the next message) and "Go on without it". Classify the host from the link (`references/git-hosts.md`, "Classify the host"); never ask which host the code is on.
2. **Recommend the connector.** Look the host up in the connector registry (`SearchMcpRegistry`, loaded with ToolSearch, with the registry keyword from `references/git-hosts.md`, "Connector per host"; for Bitbucket that returns the Atlassian connector). Hosts that table lists with no connector (GitLab, Azure DevOps) skip the search and go straight to step 3's "no connector available" path. If a connector for that host exists, render it with `SuggestConnectors`, also when that connector is already installed but failing (the card is how it gets re-authorised), and send one line with it: that connecting it lets the run open the pull request itself (for a dropped connection: "The GitHub connection dropped, so I couldn't open the pull request. Reconnect it here and I'll pick up where I stopped."), and that they can say "connected" once it is set up, or "skip" to go on without it. Say in the same line that nothing was pushed when that is true. If the registry has none for that host, say so in one line and go on without a connector.
3. **After the reply.** "Connected" (or any reply once the host's tools appear in the tool list): re-run step 6b (ToolSearch for the host's tools plus one read). Read the repo at the link once; if no link was given, find the repo with the host's tools as 6b step 1 says: one clear match is used; several are offered in one `AskUserQuestion` listing up to four of them (the person can type another under Other); none → ask for the link. Then continue in the picked mode with rung 1, resuming from the call that failed (the local branch and commit are reused, never rewritten). "Skip", a decline or no connector available: continue in the picked mode on the next rung that works (the host's CLI, plain `git` on their computer, or the patch hand-off), saying in one clause which path the run will take. A patch hand-off is built against the real repo's files; if the repo could not be read at all, say the patch can't be made against real paths yet rather than handing over one with placeholder paths. In `full` with no way to push at all, the run still writes the code, hands over the patch and stops at the hand-off; it can't reach the merge gate, so say that in the same clause rather than silently downgrading to `preview`.

**`theme` with the Shopify connector off or read-only** (the store is a Shopify Online Store theme, but 6a found no connector that can write themes), **or the Shopify connector dropping mid-run**. The mid-run case: 6a found the connector working, but a later Shopify call (the preview theme build, `noibu:store-preview-qa`, a `themeFilesUpsert`, or the Stage 5 checksum) fails on authentication: a 401/403, an expired or revoked token, "re-authenticate"/"re-authorize", or a connection error naming the connector. This applies in every mode that uses the connector, not only `theme`. Stop that call without retrying, keep what the run has built (local commit, PR, any preview theme already created), and run step 1 below before saying anything else about the failure, with this line: "The Shopify connection dropped, so I couldn't <build the preview theme / finish the QA / confirm the code is live>. Reconnect it here and I'll pick up where I stopped." Don't write re-authorisation steps into the chat. This is different from `Access denied for themeFilesUpsert` (`references/shopify-connector.md` section 3 rule 4): that is a missing Shopify exemption, not a dropped sign-in, and keeps its own handling.


1. Look up the Shopify connector (`SearchMcpRegistry` with "shopify") and render it with `SuggestConnectors`, with one line: the preview theme is built through the Shopify connector, so connecting it lets the run build an unpublished copy of the live theme; "connected" when done, or "skip". When the connector is connected but read-only, say instead which scope or mutation is missing (`write_themes`, `themeFilesUpsert`, from `references/shopify-connector.md` section 1) and that granting it unlocks the preview theme; the card for the connector is still worth showing, because re-authorising goes through the same place.
2. "Connected": re-run 6a (ToolSearch, `get-shop-info`, then `references/shopify-connector.md` sections 1 and 2). Gate now open → continue in `theme`, or for a mid-run drop resume from the call that failed, reusing the preview theme already created (re-check its `role`, `nb-ab ` prefix and ID as section 3 rule 3 says before writing to it). Still closed → say what is still missing and fall through to the next preview method in 6c, or offer `preview` if there is none.
3. "Skip" or no connector available: say in one clause that the theme preview needs the connector, and offer the remaining modes with the options question (section 3) without the theme option. For a mid-run drop in another mode, don't ask: carry on with the next preview method in 6c for QA, or the served-asset fetch (then a human attestation) for proof of live, saying which in one clause.

Both flows ask once. If the person declines a connector, don't offer it again in this run, including in the next-step table; carry on with what is available.

Unattended: skip both flows (no one is there to connect anything), take the next available rung or preview method, and say so at the top of the run's last message.

## 5. The next-step table (end of a partial mode)

A partial mode ends with the Stage 4 summary and, as the last part of that same message, a markdown table of what the person can do next, so they keep moving without re-explaining the test. It is chat text, never a widget and never an `AskUserQuestion`: nothing here calls `show_widget` or `mcp__visualize__read_me`, and no card appears above or below the summary. The person answers by typing, and the reply resumes this same run: the draft, branch, patch and preview from earlier stages are reused, never recreated.

The table goes under the summary, after a blank line, in exactly this form, with the rows for the mode that just ended:

```markdown
**What would you like to automate next?**

| Option | What it does |
|---|---|
| [Label] | [Description] |

Reply with the option you want, for example "[the first row's label, in lower case]".
```

Which rows, in order (same filtering as section 2: the theme row only on a Shopify Online Store theme; never reorder). Labels and descriptions are used word for word:

| After mode | Label | Description |
|---|---|---|
| `preview` | Launch an end-to-end test | Uses the draft and the code I already wrote: opens a pull request, checks a preview, and starts the test once it's merged and live. |
| `preview` | Prepare a pull request | Uses the code I already wrote: opens the pull request and stops. |
| `preview` | Preview on a Shopify theme | Builds an unpublished copy of your live theme with the change and checks it. Shoppers never see it. |
| `preview` | Stop here | Nothing else is created. You can pick this up later. |
| `pr` | QA it, then merge and start the test | Checks the change on a preview. Once you merge the pull request, confirms it's live and starts the test. |
| `pr` | Preview on a Shopify theme | Builds an unpublished copy of your live theme from the pull request's code and checks it. Shoppers never see it. |
| `pr` | Stop here | The pull request stays open for you to merge later. |
| `theme` | Prepare a pull request | Uses the code I already wrote: opens the pull request and stops. The preview theme is kept. |
| `theme` | Launch an end-to-end test | Opens a pull request from the code I already wrote. The checks are already done, so once you merge it, confirms it's live and starts the test. |
| `theme` | Stop here | Nothing else is created. The preview theme is kept. |

The table follows the same wording rule as the options question: no host, branch, repo or preview-method names in it. Nothing follows the line under the table; wait for the reply.

Reading the reply: a label or a paraphrase of one, matched as in section 4 ("QA it, then merge and start the test" continues at Stage 3 with this pull request, merge gate intact; after `theme`, `full` skips the QA already done and goes to the merge gate). A pick that needs a connector is handled as in section 4. On "Stop here", reply with one line saying how to resume later ("Say `continue the <title> test` or `/noibu:ab-testing continue PR #<n>` and I'll pick up from the PR.") and leave the preview theme question (shopify-connector.md section 4 rule 4) for that reply when a theme exists.

**Resuming in a later chat.** A request like "continue PR #12 on store.com" or "continue the Quick add test" re-runs Stage 0, finds the draft by title in `noibu_list_ab_tests` and the branch/PR by name, confirms the flag key in the code matches the draft, then continues from the first stage not yet done (an open PR → Stage 3; a merged one → Stage 5). Show the next-step table for the mode that stopped, not the Stage 1b summary.
