# The findings card, the drafts table and the draft card

The findings card is the end of the finder route and the merchant's main screen: every new
opportunity, each with the buttons that act on it. The drafts already in Noibu get one line
under it, and a table in chat text only when the person asks. There is no report page; the depth is one click away in the prototype.

## What it shows

Built by `scripts/build_page.py` from `page.json`:

- **New opportunities** — one block per ranked test under a "Test N" header: a "What to change"
  label over the title and the proposed change, a "Why this test" label over the test's `why`
  (the measured problem, with its own numbers). Buttons, in this order:
  `Preview test and create prototype` (primary; always: every test gets a prototype),
  `Create A/B test in Noibu`, `Implement full A/B test`. A test that already has a `draftId`
  (created from this card) renders as its draft card instead.
- Two muted lines at the end of the card, each only when it has content: "Also seen, outside
  this goal: …" (`outsideGoal`) and "Notes: …" (the `caveats`).
- **Already drafted in Noibu** — not on the card. `drafts-table.md`, written only when
  `page.json` `drafts[]` has entries (the finder fills it: `references/finder/phases.md`, Phase 3
  step 10), is a markdown table with one row per draft: "Draft <id>" linking the test in the
  console, its title and what the variation changes, its why when a candidate matched it. Under
  it, one line saying how to ask for a draft. It has no buttons: the person types. The table is
  not shown with the card; see "Showing the drafts" below.

Nothing else from a test is repeated on the card: targeting, volume, setup and dev notes live on
its prototype page and in the Stage 1b summary.

## How it is built and rendered

`python <skill-dir>/scripts/build_page.py page.json` writes `findings-card.html`,
`drafts-table.md` (with drafts) and `candidates.json`, and prints which, followed by the exact
text that ends the turn. Rebuild after every
`page.json` change. The run never hand-writes a card: it
`Read`s the file and passes it verbatim as `widget_code`. `findings-card.html` holds the card's
data plus a script that draws it, so it must be passed whole and unedited.

In the message that ends the finder: `mcp__visualize__read_me` once (module `interactive`,
silently, unless already called in this chat), then `mcp__visualize__show_widget` with
`title: "ab_test_findings"`, loading messages such as `["Ranking the tests...", "Laying out the cards..."]`.
No text before it; after it, exactly the text the build printed under "after the card, send
exactly:". Without drafts that is:

> Pick a test on the card above when you're ready.

With drafts, a second line follows it, saying how many there are and how to ask for them:

> 3 tests are already drafted in Noibu. Say "show the drafts" to see them.

Nothing about a draft beyond that line: no title, no id, no table.

That text ends the turn: no summary, no caveats, no other words (caveats go into `page.json`
`caveats` before the card is built). If a host message later says the response had no visible
output, reply with that same text and nothing else.

### Showing the drafts

When the person asks for the drafts ("show the drafts", "which tests are drafted?", "what's
already in Noibu?", or any paraphrase), `Read` `drafts-table.md` and send its contents verbatim
as the whole reply: no words added, none changed, no row left out. Don't read the file before
then. A request that names a draft outright ("preview draft 402") is acted on without showing
the table first.

With drafts but no new opportunities the build writes no `findings-card.html` and prints "no
card": call neither widget tool, and the turn's text is the table file's contents alone, since
the drafts are all there is to show.

Do not render a card from memory after a compaction; re-read the file or rebuild it.

## What the buttons send

Each button calls `sendPrompt(...)`, posting its text as the person's own message, so it says
only what a person would say (no file or field names). Titles have `#` stripped.

- **Preview test and create prototype** → `Preview test <rank> of <n>, "<title>", from the A/B test recommendations for <domain> and create an interactive prototype.`
- **Create A/B test in Noibu** → `Create test <rank> of <n>, "<title>", in Noibu from the A/B test recommendations for <domain>.`
- **Implement full A/B test** → `/ab-testing-v2 Implement test <rank> of <n>, "<title>", end to end from the A/B test recommendations for <domain>.` (plus ` It's already in Noibu as A/B test <id>.` once a draft exists)

A draft in the table has no button. The person types "preview draft <id>" or "implement draft
<id>", or any paraphrase naming the draft by id or title: the first is
`references/prototype/README.md` entry E1d, the second `references/build/start.md`.

## Answering a click

A click is the person's decision on a card they read: act on it directly, without re-asking,
re-ranking or re-validating.

**Preview test and create prototype.** `references/prototype/README.md` (E1 or E1d).

**Create A/B test in Noibu.** Find the test by `title` (exact, then case-insensitive), then
`rank`. Call `noibu_list_ab_tests` for the domain first: a test with that title that is RUNNING or
STOPPED → stop and say so in one line; a DRAFT → it already exists, use its id and key. Otherwise
check every metric code in `createInput` against the tool's current schema enums (a code the
schema no longer accepts is a reason to stop and say which, never to substitute), then call
`noibu_create_ab_test` with `createInput` exactly as `page.json` has it (with the confirmed
design's variation name when a prototype was confirmed), plus `domainId`, `rationale` ("Viewer
chose Create A/B test for \"<title>\""), `skill` and `skillStep: "create-test"`. Then:

1. record `draftId` and `flagKey` on that test in `page.json` and rebuild (`build_page.py page.json`);
2. `build_page.py page.json draft <rank> <draft id> <flag key> <created|existing>`, `Read`
   `draft-card-<rank>.html`, `show_widget` with title `ab_test_draft`, loading message
   `["Draft created..."]`. The card links the draft in the console and offers
   `Preview test and create prototype` and `Implement full A/B test`. Nothing after it.

When Create was picked in a prototype's confirmed question, ask the confirmed question again instead of showing the draft card. If the create call fails, say what failed in one line and show
no card. This is the only place outside Stage 2a where this skill creates a test, and only
because the person asked.

**Implement full A/B test.** `references/build/start.md`.

A second Create on a test already drafted shows its draft card again (`existing`). A second
Implement while a build is under way gets one line pointing at the build already running.

## Without `show_widget`

No findings-card fallback in prose: describe nothing, and say in one line that the cards can't be
shown here; then one `AskUserQuestion`, "Which test would you like to work on?", with up to four
test titles (new first, then drafts), and after the pick one `AskUserQuestion` with that test's
button labels as options. The draft card and the prototype cards fall back the same way (one
`AskUserQuestion` with the card's button labels).
