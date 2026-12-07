---
name: "tech-diagnosis"
description: "Diagnose technical issues and Core Web Vital performance problems using Noibu data, and recommend a fix. Use when you want to know what's broken across the store, why an error is happening, what's causing errors, the root cause of poor page performance, how to fix a technical issue, why an error rate spiked, or where errors are concentrated."
---

# Tech Diagnosis

- **Proactive** — no specific issue. Scans for the highest-value errors and CWV problems and renders a prioritized report.
- **Reactive** — a specific signal is named. Produces a self-contained finding: summary, cause and fix.

**Call metadata:** on every `noibu_*` call this skill drives, pass `skill: "tech-diagnosis"` and a short `skillStep` (see the `querying-noibu-data` skill).

## Noibu connection check

Runs before anything else in this skill.

- **Check:** Noibu is connected when a tool ending in `noibu_get_domain` is available (load it with ToolSearch if tools are deferred) and the first `noibu_*` call doesn't fail on authentication. Connected → continue with the skill silently.
- **Not connected, user present:** stop the skill and reply with:
  - **A message, every time** (including later questions in the same chat), before the question. Two or three sentences: restate the user's question, say what you'll do once connected (time windows, comparisons, what they'll get back, from this skill's workflow), and end with "First, Noibu needs to be connected." No numbers or guesses about their store. With no question, describe what the skill does by default. This overrides "work quietly" and "no narration" rules, which apply only once connected.
  - **Then one `AskUserQuestion`:** header "Noibu"; question "To <what they asked, in a few words>, Noibu needs to be connected. Do you have a Noibu account?" (under 120 characters); options "I have an account" ("Sign in to Noibu to connect it, then I'll continue") and "Start a free trial" ("Create a Noibu account at noibu.com/free-trial-claude").
  - Never send the user to Settings or mention other connectors or Noibu servers (local, staging, test).
- **"I have an account":**
  - Desktop, Cowork or claude.ai (`suggest_connectors` available): call `search_mcp_registry(["noibu"])`, keep only the result whose `url` is exactly `https://mcp.noibu.com/mcp`, and call `suggest_connectors` once with only its `directoryUuid` and `keywords: ["store data"]`. Then say "Click **Connect** on the Noibu card to sign in, then tell me when you're done and I'll pick up where we left off." No match or an empty card → no second card; say "Open **Connectors**, find **Noibu**, and click **Connect** to sign in. Tell me when you're done and I'll pick up where we left off." Never mention `/mcp` here.
  - Claude Code: say "Type `/mcp`, choose **plugin:noibu:noibu**, and select **Authenticate** to open the Noibu sign-in page. Tell me when you're done and I'll pick up where we left off."
  - When they're done, check again. Connected → resume the original request without re-asking. Still not connected → say the tools can take a new session to appear, and stop.
- **"Start a free trial":** reply only "[Start your free Noibu trial](https://www.noibu.com/free-trial-claude). Once your account is set up, run this again and choose **I have an account**." and stop.
- **Any other reply:** answer briefly and offer the question again.
- **Unattended (scheduled run):** no question or card; say "Noibu isn't connected, so this run couldn't read store data. Sign in to Noibu and the next run will work." and stop.

## Setup (always runs first)

1. **Noibu MCP** — run the Noibu connection check above.
2. **Domain** — UUID → use it. Name only → resolve. Nothing → list and ask. Capture the **platform** (Shopify, BigCommerce, etc.).
3. **Mode + window** — detect mode (below). Issue scans use the last 7 days; performance uses 30 days.
4. **TodoList** — create with mode-appropriate tasks.

There is no config file. Connector status is detected at runtime from tool availability; preferences are asked per session.

## Mode detection and routing

- **Proactive** — no specific issue given ("run tech diagnosis", "what's broken", a domain alone).
- **Reactive** — a specific issue alongside a domain: error name, metric + page, Noibu issue ID or console link, page URL, or a structured handoff. An issue number counts in any phrasing (`/tech-diagnosis fix #[id]`, `issue [id]`, `fix issue #[id] on [domain]`). Also connector reconfiguration requests.
- **Ambiguous** — ask: "Are you looking for a scan of what's broken across the store, or do you have a specific issue in mind?"

Button and typed prompts route straight to their flow, skipping setup where the context already exists:

| Prompt | Flow |
|---|---|
| `/tech-diagnosis fix …` | Get fix (Reactive) |
| `/tech-diagnosis share with vendor #[id] …` | Share with vendor |
| `Ignore issue #[id] …` | Ignore issue |
| `Schedule recurring tech scan for …` | Schedule scan |
| `Fetch response data …` · `Proceed with response data …` · `Skip response data …` | Response data (Step 5) |
| `Apply fix to a preview theme …` · `Show me the fix …` · `Technical analysis …` | Step 5 flows |

## Rules

- **No client-side data joins.** Each Noibu source on its own terms.
- **Don't overstate impact.** "Present in X sessions", not "blocking X users". Impact is occurrences and affected sessions only.
- **Plain language.** Translate Noibu labels; keep identifiers in code style. Name third-party services specifically, by the product name seen in the frame or request host.
- **Suppress citation sections**, except where a tool requires sources.
- **First visible output is the result**, never narration. Never narrate internals (tool names, query parameters, API states, filter logic, fallbacks). Retry silently.
- **Pause only at designated points:** the connector check (Reactive), the payload permission card (only after "Fetch response data"), and once after a closing offer or findings widget. Questions are open-ended text, except the connector check's Connect/Skip buttons, the payload card's Proceed/Skip buttons, and the share and ticket handoffs, which use `AskUserQuestion` as their reference files say.
- **After every `show_widget`, output one line only:** proactive "Select an option on a card above to get started."; closing offer "Select an option above, or choose another issue to fix."; payload card "Choose Proceed or Skip above." Exceptions: `issue_glance` and `fix_plan` are followed directly by `next_steps`, and the error-breakdown widgets are followed directly by their next section.
- **Page criticality is internal only:** Checkout > Cart > PDP > Collection > Home > Other. Never a labeled field.
- **Never render a widget from memory.** After a compacted conversation, re-read this file first.
- **HTTP data:** only `httpData` already inside a fetched error detail is used without asking. `noibu_get_issue_http_payloads` / `noibu_get_session_http_payloads` are never called in a proactive scan, and in Get fix only through the response data flow (Step 5).
- **Connectors must belong to this store.** A code host (GitHub, Bitbucket, Azure DevOps) counts only when a repository for this store's theme or storefront is found (search by store name, domain, or `Shopify.theme.name`). A storefront connector counts only when it returns this store (e.g. Shopify `get-shop-info` domain or name matches the Noibu domain). Never use context from another store.

## UI kit (every widget)

All widgets use CDS tokens so they work in light and dark mode. Start each widget with this `<style>` block (unused classes may be dropped) and use the classes instead of repeating inline styles:

```html
<style>
.tc{background:var(--surface-2);border:0.5px solid var(--border);border-radius:12px;overflow:hidden}
.tc-h{background:var(--surface-1);padding:8px 20px;border-bottom:0.5px solid var(--border);display:flex;align-items:center;justify-content:space-between}
.tc-b{padding:1rem 1.25rem}
.cap{font-size:11px;font-weight:500;color:var(--text-secondary);text-transform:uppercase;letter-spacing:.06em;margin:0 0 10px}
.ttl{font-size:15px;font-weight:500;margin:0 0 8px;color:var(--text-primary)}
.txt{font-size:14px;line-height:1.6;color:var(--text-secondary);margin:0 0 12px}
.meta,.small{font-size:12px;color:var(--text-secondary);margin:0 0 6px}
.mono{font-family:var(--font-mono);font-size:12px;color:var(--text-secondary);background:var(--surface-1);border-radius:6px;padding:8px 10px;margin:0 0 12px;word-break:break-word}
.btn{padding:6px 14px;font-size:13px;font-weight:500;color:var(--text-primary);background:var(--surface-1);border:0.5px solid var(--border);border-radius:6px;cursor:pointer}
.opt{display:block;width:100%;text-align:left;padding:12px 16px;font-size:14px;font-weight:500;color:var(--text-primary);background:var(--surface-1);border:0.5px solid var(--border);border-radius:var(--radius);cursor:pointer;margin-bottom:8px}
.opt[disabled]{opacity:.5;cursor:not-allowed}
.sub{display:block;font-size:12px;font-weight:400;color:var(--text-muted);margin-top:3px}
.chip{display:inline-flex;align-items:center;gap:5px;font-size:12px;padding:3px 10px;border-radius:var(--radius)}
.c-acc{background:var(--bg-accent);color:var(--text-accent)}.c-neu{background:var(--surface-1);color:var(--text-secondary)}.c-warn{background:var(--bg-warning);color:var(--text-warning)}.c-bad{background:var(--bg-danger);color:var(--text-danger)}.c-ok{background:var(--bg-success);color:var(--text-success)}.c-pro{background:var(--bg-pro);color:var(--text-pro)}
.sec{border-top:0.5px solid var(--border);padding-top:12px;margin-top:12px}
.lbl{font-size:13px;color:var(--text-secondary);margin:0 0 6px}
.sh{display:flex;align-items:center;gap:8px;font-size:15px;font-weight:500;color:var(--text-primary);margin:0 0 10px}
.sh i{display:inline-flex;align-items:center;justify-content:center;width:24px;height:24px;font-size:15px;border-radius:6px;background:var(--bg-accent);color:var(--text-accent)}
.sh .chip{margin-left:auto}
.gsec{border-top:0.5px solid var(--border);padding-top:16px;margin-top:16px}
.row{font-size:14px;line-height:1.5;color:var(--text-primary);margin:0 0 8px}.row b{font-weight:500}
.bad{color:var(--text-danger);font-weight:500}
.step{font-size:12px;padding:2px 8px;border-radius:var(--radius);background:var(--surface-1);border:0.5px solid var(--border);color:var(--text-primary)}
.code{font-family:var(--font-mono);font-size:12px;line-height:1.6;background:var(--surface-1);border-radius:var(--radius);padding:10px 12px;overflow-x:auto;white-space:pre;color:var(--text-primary);margin:0 0 6px}
</style>
```

Icons are Tabler outline (`<i class="ti ti-…" aria-hidden="true">`, 14px in chips). Begin every widget with a visually hidden `<h2>` summarising it.

## Cards (`show_widget`)

This skill renders its cards with `mcp__visualize__show_widget`. That tool can be missing on one turn and present on the next, so whether cards work is a fact about **this turn**, never about the thread.

- **Check fresh before every card.** Right before each `show_widget` call, run ToolSearch `select:mcp__visualize__show_widget,mcp__visualize__read_me`. Never reuse an earlier turn's result, and never trust an earlier message in the thread (your own included) that said cards couldn't be shown.
- **Not found: refresh once, then fall back.** Call `RefreshMcpTools` if it is in your tool list and repeat the ToolSearch once. Still not found → use the fallback below. No further retries on this turn; the next card checks fresh again.
- **Never narrate it.** Don't name the tool, and don't say cards or widgets were unavailable or couldn't render. The fallback is simply the output.
- **Fallback.** Give the card's content as concise chat text, the summary and findings once each, and ask the card's question with `AskUserQuestion` using the card's button labels in the same order (four at most; name the rest in the question text). Links (View in Noibu, sources) stay as markdown links; a code change or diff goes in a fenced code block; charts become a short ranked list with counts and percentages. The one-line follow-ups in Rules don't apply to a fallback. A step below that gives its own fallback wins. In a scheduled run nobody is there to answer: skip the question and carry on as the task prompt says.

---

# Proactive mode

**First action — before TodoList or any query:** send "Scanning [domain] for the top technical errors and performance issues — this may take a moment."

Tasks: Scan errors · Scan performance · Rank findings and render widget · Deep-dive *(added when a finding is picked)*.

## Step P1: Scan for errors

**First** read `references/platforms/[platform].md` (fallback `generic.md`) for merchant, platform and telemetry paths. Classification depends on it.

**Targets:** fixable 2–3, vendor up to 2 (two separate lists).

**Never in the report:** any issue whose `manuallyVerified` is `NO_IMPACT` (marked "no impact" by the team), and any issue whose state is `closed-ignore`. This applies to every pass (P1a, P1b, the vendor pass) and to every fixable and vendor card. Check both fields on each search result before fetching its detail, and drop matches there; don't rely on the search filter alone. A dropped issue's slot goes to the next distinct candidate, and it never shows as a related issue either.

### P1a — Verified issues first

Search errors with `MANUALLY_VERIFIED = IMPACT` (never `LIKELY`), states new/open/in-progress/closed-fixed, sorted by occurrences. Drop any with no occurrence in the last 48 hours. Fetch each survivor's detail and classify it. Verified issues take the first slots in their list (badge: see Verified impact below). If verified issues already give 2 or more fixable candidates, skip P1b; otherwise always run it, excluding verified IDs.

### P1b — Fallback scan

Error search (not the priority list), last 7 days, sorted by occurrences, 30 per page, states new/open/in-progress/closed-fixed (see Re-emerging fixed issues). **Exclude:** generic `HTTP Error` signatures (drop from each page if the search can't), `INSIGHTS` HTTP_ZERO and SCRIPT_ERROR, `manuallyVerified` = `NO_IMPACT`, and state `closed-ignore` (see Never in the report). HTTP errors with a specific request URL stay. **Fetch up to 3 pages**, processing each before the next; stop early once there are ≥2 fixable candidates (verified included). Vendor slots fill from whatever pages were read; never fetch another page just to find vendor issues.

**7-day occurrences:** never from the error detail's browser/URL counts. Batch the page's UUIDs into `noibu_get_error_trends` (`timePeriod: ONE_WEEK`, `currentInterval: CURRENT`, `steps: [0,1,2,3,4]`); sum the 7 most recent daily buckets. This number is used for the score and the card. It is never used for the volume floor, because one looping session can fire an error dozens of times.

**7-day affected sessions:** for each candidate that passes the recency filter, one `noibu_get_page_visits` call over the last 7 days with `joinFilter.issues: [{issueId}]`, no grouping, measure `UNIQ(SESSION_ID)`. Batch these calls in parallel. This number is the volume floor. Reuse it in Bot traffic rule 4b rather than querying again.

**Filters:** recency (occurrences in today's or yesterday's bucket) and volume (**≥10 affected sessions** in 7 days, from the affected-sessions count above; occurrences don't count toward this floor). For each survivor:

1. **Click and symptoms (fixable only)** — click-caused = `INSIGHTS` contains `ALL_USERS_CLICKED`; symptoms = rage clicks, broken button, on-screen error, `LOST_SESSIONS`, or symptoms in `noibu_get_issue_top_session_highlights`. Click-caused ranks above non-click; symptoms break ties.
2. **Fetch the full detail** and classify:
   - **JS** — any merchant frame → fixable, then Bot traffic rule 4; only platform/telemetry frames → skip; only browser-extension frames (`chrome-extension://`, `moz-extension://`, `safari-web-extension://`) → skip; no frames, or only `[native code]` / `<anonymous>` frames → fixable with the **No stack trace** badge (see No stack trace), then Bot traffic rule 4, unless the message is a network failure (`Failed to fetch`, `Load failed`, `NetworkError`, aborted), which stays Platform.
   - **HTTP** — by request host: relative or the store's own domain (with or without `www.`, any subdomain) → **always fixable**, whatever the path or status; telemetry host → skip; platform host that isn't the store's domain (e.g. `cdn.shopify.com`, `cdn11.bigcommerce.com`) → skip; any other host → vendor. Then Bot traffic (rules 1–3 for 403/429/502/503, rule 4 for every status).

**Deduplicate:** same primary file (or request URL) and same message/type → keep the higher-ranked, note the other as a related issue; the freed slot goes to the next distinct error.

**Vendor pass** (in parallel): same search, filters and classification; vendor candidates form their own pool, ranked by score only (click-caused not required).

### Classification

Mechanical, no judgment calls. **Fixable:** a merchant-code frame, a first-party request URL, or a JS error with no usable frames that isn't a network failure (No stack trace). **Platform:** only core-platform frames, a platform host that isn't the store's domain, or a network failure (status 0, ERR_NETWORK, aborted) with no stack. **Telemetry:** analytics/pixel/beacon scripts from the platform file. **Vendor:** other third-party frames or hosts, including `*.shopifyapps.com`, Shop app, Shop Pay. Discard platform and telemetry.

### Bot traffic

Rules 1–3 apply to HTTP 403, 429, 502, 503 only; rule 4 to every candidate. Run rules 1–3 and 4a–4d for every candidate that passed recency, volume and classification, batched in parallel. **Rules 4e–4h are deferred:** rank the survivors first (Score and selection), then run 4e–4h only on the provisional picks (top 3 fixable, top 2 vendor), batched in parallel. A hit removes that pick and promotes the next-ranked candidate, which then gets 4e–4h too; repeat until the slots are full or candidates run out. Stop at the first hit. In the proactive report, bot traffic is a filter, not a ranking signal: any hit removes the candidate (see Handling).

1. **Path** — the signature points at a bot-protection path: `/cdn-cgi/`, or contains `captcha`, `challenge`, `datadome`, `perimeterx` or `/_px`.
2. **Captured response** — only if the fetched detail has `httpData` (if empty, skip this rule for the whole run): challenge or block headers (`cf-mitigated`, `cf-chl-*`, `x-datadome`, `x-px-*`, `retry-after` on a 429) or a body mentioning a challenge, captcha, "Just a moment", "Attention Required", "Access denied" or a rate limit.
3. **Shared sessions** — `noibu_get_issue_top_session_highlights` (`limit: 2`) then `noibu_get_session_issues` per session (the highlights' `errSig`s are often enough on their own). A co-occurring issue counts when it is on a rule-1 path, when its title or signature contains challenge-page text (`verifying your connection`, `just a moment`, `attention required`, `access denied`, `captcha`, `challenge`), or when it has already been flagged as bot traffic earlier in this run.
4. **Automation signals:**
   - **a. Frames** — any frame method or source containing `UtilityScript`, `__playwright`, `puppeteer`, `HeadlessChrome` or `webdriver`. Enough alone.
   - **b. Single-platform cohort** — once per run, the domain's 7-day sessions by `BROWSER`, `OS`, `SESSION_BOUNCED` (`noibu_get_page_visits`, `UNIQ(SESSION_ID)`); per candidate, the same with `joinFilter.issues: [{issueId}]`. Bot-like when one browser + OS pair holds **≥90%** of affected sessions **and ≥3×** its domain share. Page-visit labels on both sides, never `topBrowsers`/`topOs`.
   - **c. Burst** — occurrences on **≤3 of 7 days**, another candidate fires on exactly the same days, **and** one pair holds **≥75%** (from b).
   - **d. Single-page** — from b's data: **≥80%** of affected sessions single-page, **≥1.5×** the domain's single-page share, **and** one pair holds **≥75%**.
   - **e. Zero engagement** — one `noibu_get_page_visits` call over the same 7 days with `joinFilter.issues: [{issueId}]`, no grouping, measures `UNIQ(SESSION_ID)`, `COUNT(PAGE_VISIT_ID)` and `SUM(CLICKED_SELECTOR_COUNT)`. Bot-like when there are **≥20** affected sessions, **≥90%** of them single-page (from b), **and** the affected page visits record **zero clicks** in total. This catches automated traffic on stores where most real sessions also bounce, so rule d's 1.5× test can't fire.
   - **f, g, h — fingerprint signals.** Run only for candidates with **≥50** affected sessions. Once per run, the domain's 7-day sessions by `BROWSER`, `OS`, `BROWSER_VERSION`, `COUNTRY_CODE` with measures `UNIQ(SESSION_ID)` and `MEDIAN(PAGE_VISIT_DURATION)` (`limit: 200`, ordered by sessions descending, so a busy store can't hit the 1,500-row cap); per candidate, the same with `joinFilter.issues: [{issueId}]`. Compare each candidate to the domain's own traffic for the same browser + OS pair.
     - **f. Outdated versions** — for the candidate's top browser + OS pair, the domain's two most common versions hold **≥60%** of the domain's sessions, but **<10%** of the candidate's affected sessions. Real visitors track current releases; rotating automation spreads across older ones.
     - **g. Uniform dwell** — across the candidate's version + country groups with **≥5** sessions (at least 4 such groups), every group's median page-visit duration is within **±15%** of the candidate's overall median, while the domain's groups for the same pair spread wider than ±15%. Scripted visits wait a fixed time; people don't.
     - **h. Short sessions, relative** — the candidate's single-page share (from b) is **≥1.25×** the domain's single-page share for the same pair. Never an absolute page-view count: a store where most real sessions bounce would fail every issue.
     - **f, g and h count only in pairs: any two of them make a hit; one alone is never enough.** An old-version cohort can be a company's locked-down PCs, and a short-session cohort can be real shoppers.

Nothing else counts as bot evidence (missing response body, a browser mix below rule 4, a high single-page share alone, fewer than 3 page views alone, or any single one of f, g, h). **Handling:** any hit on rules 1–4 removes the candidate from the proactive report, fixable or vendor, click-caused or not; the freed slot goes to the next distinct candidate. Never pad a list with a bot-flagged issue. A Get fix entered **from the report** (see Triggered flows) reuses the scan's result instead of running the check again: every card in the report already passed rules 1–4, so the issue counts as no hit. A Get fix entered **direct** runs the check and reports what it found, but never refuses to diagnose. If the scan's result for the issue is no longer in the conversation (for example after compaction), run the check as for direct entry.

### Verified impact

An issue is **verified** when its `manuallyVerified` field is exactly `IMPACT`, meaning someone on the team confirmed it hurts conversion. Read that field for every card, whichever pass found the issue (P1a, P1b, the vendor pass, or a Get fix entry); it comes back on both the search result and the error detail. `LIKELY` (an AI prediction), `UNLIKELY`, `NO_IMPACT`, `UNKNOWN` or null never count as verified and get no badge. Every verified card, fixable or vendor, shows the **Verified impact** chip (`ti-rosette-discount-check`, `c-pro`) with `title="Confirmed by your team to affect conversion"`, placed left of the status chip. Unverified cards show no chip.

### Re-emerging fixed issues

A `closed-fixed` issue joins every pass (P1a, P1b, the vendor pass) only when it has occurrences in today's or yesterday's bucket. It goes through the same filters, classification, bot check and ranking as an open issue. Its status chip is always **Re-emerging** (`c-warn`), and its meta line adds "marked fixed [closedFixedAt date]" after last seen. If the issue's description says the fix covered only some pages, mention in the card description that it's still firing elsewhere. In a Get fix, say in "Why it's likely happening" that it was marked fixed on [date] and is firing again, and treat the earlier fix as partial.

### No stack trace

A JS error whose only frames are missing, `[native code]` or `<anonymous>` stays a fixable candidate: the error still reaches shoppers even though Noibu can't name a file in your code. Its card shows the **No stack trace** chip (`ti-code-off`, `c-neu`, `title="Noibu captured no frames from your site's code, so the source file isn't known"`), left of the status chip and after Verified impact. Within each selection tier (except verified), it ranks below every candidate with a merchant frame. In a Get fix, skip the source lookup; trace the cause from `occurrenceDetails` (the trigger), pages, browser and OS, and platform research. Say "no stack trace, so the source file is inferred" in Based on, and label any code change "Illustrative".

### Failed-to-fetch errors

Title starts "Failed to fetch" or source `FetchException`. Ranked normally only when `occurrenceDetails` says **"always when users clicked on …"**; otherwise de-prioritized below every normally ranked candidate (still subject to every filter).

### Score and selection

**Score** = 7-day occurrences × weight (Checkout 5, Cart 4, PDP 3, Collection 2, Home 1, Other 0.5).

- **Fixable (2–3):** verified (by occurrences) → click-caused → non-click (by score) → de-prioritized failed-to-fetch.
- **Vendor (≤2):** verified → by score → de-prioritized failed-to-fetch.

Candidates flagged by rules 1–4d are already gone at this point; rules 4e–4h now run on the provisional picks only (see Bot traffic), and any pick they flag is replaced by the next-ranked candidate.

Never pad with errors that failed a filter; zero vendor issues shows the empty state. **Capture per card:** `humanId`, error message (`title`, or `jsError.message` if truncated; ~140 chars max), `issueUrl` exactly as returned, 7-day occurrences. HTTP errors also capture the **request URL** (`info.pvEventErr.url` from the fetched detail; if absent, rebuild it from `errSig` after the status prefix). Show the request as a path for first-party hosts (`/cart/add`) and as host + path for any other host (`us.i.posthog.com/s/`); always drop the query string and fragment, since they can carry tokens or customer data. Keep any `*` wildcards from a rebuilt URL as they are.

## Step P2: Scan for performance

CWV p75 (LCP, INP, CLS) across page groups, last 30 days; keep pages with any metric outside Good (`references/performance.md`). **Score** = traffic weight (highest = 1.0) × severity (Poor 3, Needs improvement 1, per metric). Take the top 2; capture page/group, worst metric, p75, band, traffic.

## Step P3: Render the report

Rank all findings by score × criticality (ties by criticality). `show_widget` with `title: "tech_findings"`, loading `["Scanning for errors...", "Checking performance...", "Ranking findings..."]`. If cards aren't available on this turn (see Cards), give the findings as text grouped as in the widget, with each card's issue number, error message, View in Noibu link and prompt written out, and ask which to start with in one plain chat question.

**Badges:** Active `c-bad` · Re-emerging `c-warn` (always for a re-emerging `closed-fixed` issue) · Improving `c-ok`, plus Verified impact `c-pro` beside the status badge only when the issue is verified (see Verified impact), and No stack trace `c-neu` only when the error has no usable frames (see No stack trace). Every issue card shows the issue number, the verbatim error message, a View in Noibu link and 7-day occurrences, under a plain-English title and description. HTTP cards (fixable and vendor) append the failing request to the error message on one line — `[Error message] at [request]`, e.g. `422 Unprocessable Entity at /cart/add` — so a developer can tell which endpoint broke without opening Noibu; JS cards show the error message alone.

**Benchmark bar** (performance): green/yellow/red flex and scale per metric — LCP 25/15/60 over 0–10s ("2.5s", "4.0s"); INP 20/30/50 over 0–1000ms ("200ms", "500ms"); CLS 10/15/25 over 0–0.5 ("0.1", "0.25"). Marker at value ÷ scale max × 100%, capped at 95%.

```html
[UI kit style]
<h2 style="position:absolute;width:1px;height:1px;overflow:hidden">Tech findings for [domain] — issues: last 7 days · performance: last 30 days</h2>
<div style="display:flex;flex-direction:column;gap:24px;padding:4px">
 <div><p class="cap">Issues you can fix</p>
  [Per fixable error, up to 3:]
  <div class="tc" style="margin-bottom:10px">
   <div class="tc-h"><span class="cap" style="margin:0">[Error type]</span><span>[Only if manuallyVerified = IMPACT: <span class="chip c-pro" title="Confirmed by your team to affect conversion"><i class="ti ti-rosette-discount-check" aria-hidden="true"></i>Verified impact</span> ][Only if no usable frames: <span class="chip c-neu" title="Noibu captured no frames from your site's code, so the source file isn't known"><i class="ti ti-code-off" aria-hidden="true"></i>No stack trace</span> ]<span class="chip [c-bad|c-warn|c-ok]">[Active|Re-emerging|Improving]</span></span></div>
   <div class="tc-b"><p class="ttl">[Plain-English title]</p><p class="txt">[1–2 sentences: what's wrong, where, who]</p>
    <p class="meta">Issue #[humanId] · <a href="[issueUrl]" style="color:inherit">View in Noibu ↗</a></p><p class="mono">[Error message][HTTP only: " at [request path or host + path, no query string]"]</p>
    <p class="meta" style="font-size:13px;margin-bottom:16px">[n] occurrences in the past 7 days · last seen [date][closed-fixed only: " · marked fixed [date]"] · [pages] · [browser/OS]</p>
    <button class="btn" onclick="sendPrompt('/tech-diagnosis fix #[id] on [domain]')">Get fix ↗</button> <button class="btn" onclick="sendPrompt('Ignore issue #[id] on [domain]')">Ignore</button></div></div>
  [None: <div class="tc tc-b"><p class="txt" style="margin:0">No active errors found that you can fix directly.</p></div>]
 </div>
 <div><p class="cap">Performance</p>
  [Per finding, up to 2: same card shell, header [LCP|INP|CLS] + status chip; body: title, 1–2 sentences (what's slow, where, how bad), benchmark bar:]
  <div style="display:flex;align-items:center;gap:12px;margin-bottom:4px"><span style="font-size:20px;font-weight:500;min-width:48px">[p75]</span>
   <div style="flex:1;position:relative;height:24px"><div style="display:flex;height:100%;border-radius:5px;overflow:hidden;gap:1px;font-size:10px;text-align:center;line-height:24px">
    <div style="flex:[g];background:#D1FAE5;color:#065F46">✓</div><div style="flex:[y];background:#FEF3C7;color:#92400E">!</div><div style="flex:[r];background:#FEE2E2;color:#991B1B">✕</div></div>
    <div style="position:absolute;top:-3px;left:[marker]%;transform:translateX(-50%);width:2.5px;height:30px;background:var(--text-primary);border-radius:2px"></div></div></div>
  <div style="display:flex;padding-left:60px;margin-bottom:16px"><div style="flex:[g]"></div><span class="small" style="font-size:10px;transform:translateX(-50%)">[t1]</span><div style="flex:[y]"></div><span class="small" style="font-size:10px;transform:translateX(-50%)">[t2]</span><div style="flex:[r]"></div></div>
  [then: <p class="meta">[traffic · page group · device]</p> and <button class="btn" onclick="sendPrompt('/tech-diagnosis fix [LCP|INP|CLS] on [page-url] for [domain]')">Get fix ↗</button>]
  [None: "No significant performance issues found."]
 </div>
 [If vendor errors exist:]<div><p class="cap">Vendor issues</p>
  [Per vendor error, up to 2: <details class="tc"> with a <summary class="tc-h" style="cursor:pointer;list-style:none"> showing "[Vendor] — [Error type]" and a <span class="details-toggle small">Show details</span> label; body as a fixable card (HTTP vendor errors keep the "at [request]" suffix), meta "[n] occurrences in the past 7 days · [vendor] · [pages]", buttons "Share with vendor ↗" (sendPrompt('/tech-diagnosis share with vendor #[id] on [domain]')) and "Ignore"]
  [None: "No third-party app errors detected."]
 </div>
 <div class="sec"><button class="btn" style="background:var(--fill-primary);color:var(--on-primary);border-color:var(--fill-primary)" onclick="sendPrompt('Schedule recurring tech scan for [domain]')">Set up automations ↗</button></div>
</div>
<script>document.querySelectorAll('details').forEach(function(d){d.addEventListener('toggle',function(){var l=d.querySelector('.details-toggle');if(l)l.textContent=d.open?'Hide details':'Show details'})})</script>
```

---

## Triggered flows (from the report)

- **Get fix** — add a "Deep-dive" task and enter Reactive mode at Step 2. **Entry point**, decided once per run by the conversation, never the prompt wording: **from the report** if a `tech_findings` widget was rendered earlier and the issue was one of its cards; otherwise **direct**.
- **Share with vendor** — fetch the error detail and present a copyable vendor-facing summary (what, which pages, occurrences, browser/OS). Don't use `references/share.md` or ask where it goes; if email or Slack is already connected, ask in one line "Want me to send this via email or Slack?".
- **Ignore issue** — `noibu_update_issue` to close/ignore, then "Issue #[id] marked as ignored." Nothing else.
- **Schedule scan** — render `references/schedule-widget.md` as a `show_widget`; no prose before or after.

---

# Reactive mode

## Connector check (once, before diagnosis)

Silently check for a code host (GitHub, Bitbucket or Azure DevOps), Claude in Chrome, and the store's storefront connector (e.g. Shopify). In the copy below, "[code host]" is the connected or known host, else GitHub. Send the copy verbatim, keeping only bullets for what's missing.

**Stage 1** — if anything is missing, send one short message, then one `AskUserQuestion` (`ask_user_input_v0` on claude.ai) with tappable buttons, and wait. The message:

> "Before I start — a couple of connections would make this more accurate:
> - **[code host]** — lets me point to the exact file and line that's broken, and draft a PR with the fix.
> - **Claude in Chrome** — lets me open your live pages in a real browser and run performance tests, which matters most on mobile."

With one bullet, open "one quick connection would make this more accurate:". Don't ask the question in prose; the buttons are the question. `AskUserQuestion`: header "Connections", question "Connect before I diagnose?" (one missing: "Connect [name] before I diagnose?"), single select, options in this order, only for what's missing:

| Missing | Options |
|---|---|
| Code host only | "Connect [code host]" · "Skip" |
| Chrome only | "Connect Claude in Chrome" · "Skip" |
| Both | "Connect [code host]" · "Connect Claude in Chrome" · "Connect both" · "Skip" |

Handle the choice: **Connect [code host]** → `suggest_connectors` (GitHub `fe983ccb-92c7-4df1-85af-b1c3340b89bb`), then wait for the connection. **Connect Claude in Chrome** → one line: "Turn on Claude in Chrome in Settings → Customize, then tell me when it's on." and wait. **Connect both** → both of the above in one reply, then wait. **Skip** → continue with no follow-up. A typed reply ("go ahead", "no thanks") counts as Skip.

**Stage 2** — only if no code host is connected after Stage 1, the platform is Shopify, and Shopify isn't available; otherwise say nothing about it. One message, then one `AskUserQuestion`, and wait:

> "Since I won't have your code repo — connecting **Shopify** lets me check your live theme and settings, so the fix is based on your real store rather than a guess."

`AskUserQuestion`: header "Shopify", question "Connect Shopify before I diagnose?", options "Connect Shopify" · "Skip". **Connect Shopify** → `suggest_connectors` UUID `80917cb7-3071-4fca-b053-a4262d356c60`, keyword `store`, then wait. **Skip** (or a typed "go ahead") → continue with no follow-up.

Tasks: Understanding the issue · Measure the impact · Trace the cause · Recommend a fix · Optional handoff.

## Step 1: Identify the signal

Translate the prompt into symptom, scope and context ("Why is LCP poor on checkout?" → Performance · LCP · checkout). Fetch immediately; ask one clarifying question only if ambiguous.

## Step 2: Fetch focused data

Targeted queries only, in parallel where possible.

- **Error detail** — `noibu_get_error` (7 days), `noibu_get_error_diagnosis` (basis for the cause), `noibu_get_issue_top_session_highlights` (`limit: 10`; its 10 most recent sessions feed the Top symptoms chips). Fetch any related issues noted at dedup; the fix then says "This fix should also resolve issue #[id] — same root cause, different trigger path."
- **Breakdown (JS and HTTP)** — `noibu_get_page_visits`, 7 days, `joinFilter.issues: [{issueId}]`, `UNIQ(SESSION_ID)` ordered descending: by `URL`, by `BROWSER`, by `OS`, by `COUNTRY_CODE` (top 5 each), by `BROWSER`+`OS` together, plus the affected total and the domain total. Never use `topBrowsers`/`topOs` counts. **Bot-traffic check:** from the report → don't run it; reuse the scan's result (no hit, see Bot traffic) and skip every query that only feeds it: the domain's `BROWSER`+`OS` grouping, both `BROWSER`+`OS`+`BROWSER_VERSION`+`COUNTRY_CODE` fingerprint queries (issue and domain), the zero-click measures of rule 4e, and rule 3's session lookups. Direct entry → also query by `BROWSER`+`OS`+`BROWSER_VERSION`+`COUNTRY_CODE` with `MEDIAN(PAGE_VISIT_DURATION)` (for rules 4f–4h) and the domain's `BROWSER`+`OS` grouping once per run, reusing any rule 4 query that already ran, then run the check (rules 1–3 for 403/429/502/503, rule 4 for all) and keep the result.
- **Automation signals (glance card)** — counted with `noibu_search_sessions`, which has one row per session, so no per-session grouping is needed (`noibu_get_page_visits` rejects grouping by `SESSION_ID`). Same 7 days, `joinFilter.issues: [{issueId}]`, two calls in parallel. (1) Measures `UNIQ(SESSION_ID)` (affected) and `COUNT(SESSION_ID)` with measure filters `PAGE_VIEW_COUNT` `LESSER_THAN` 3 and `REFERRING_URL` `EQUALS` "" (short, no referrer). (2) Top-level filters `PAGE_VIEW_COUNT` < 3, `REFERRING_URL` = "" and collection `CLICKED_SELECTORS` `NOT_EMPTY`, measure `UNIQ(SESSION_ID)` (short, no referrer, but clicked). **Idle sessions** = (1)'s short-no-referrer count minus (2). Noibu doesn't record cursor position, so zero clicks stands in for an idle mouse. **Fingerprint sessions** = only when bot rules 4f–4h hit (any two): the affected sessions on the top browser + OS pair that are not on the domain's two most common versions of that browser (from the 4f query, direct entry only; from the report the scan already cleared rules 4f–4h, so fingerprint sessions are 0 and no fingerprint query runs). Automated status never comes from browser, OS or device alone.
- **Sessions over time (direct entry only)** — `noibu_get_page_visit_trends` for the last day (`HOUR`), 7 and 30 days (`DAY`) with the issue join, plus each window's affected and domain totals.
- **Cause context** — first the code host (the stack-trace file and function, or the code that sends the failing request, ~20 lines), else the storefront (Shopify `theme_bash`, read-only `grep`/`cat`; or store data that confirms or refutes the hypothesis), else error data alone. Only connectors that belong to this store (Rules). Record what was used for "Based on".
- **Source (JS)** — code around the first merchant frame, in order: code host (~15 lines) → Chrome `fetch(<frame sourceUrl>)` sliced around line and column → `web_fetch`, sliced. If minified (single-line, mangled names, or `isMinified`), de-minify: follow `//# sourceMappingURL=` to the original file, line and function; else pretty-print ~600 characters around the column (break at `;`, `{`, `}`) and name the enclosing function. Resolved names go in code changes and technical views only.
- **Platform research** — one or two `WebSearch` queries (standard) for the error on this platform and theme (e.g. "Shopify Dawn cart/change 422"): platform docs, theme issue trackers, community threads. Note whether it's known, and any documented fix with its URL.
- **Response payloads** — never in this pass (Step 5).
- **Performance** — CWV p75 for the affected URLs/group by device and browser. Live inspection: Chrome with device emulation for the worst segment → `web_fetch https://{domain}{path}` (keep only `<script>` `src`/`crossorigin`) → pattern-based. For INP without Chrome, use Noibu clicked selectors. See `references/performance.md` and `references/errors.md`.

If any enrichment source errors, treat it as unavailable and move on — no retries. Then commit to one fix: the smallest change that removes the cause, who applies it (developer, merchant setting, app vendor, platform support), and rough effort. Never a try/catch or null guard that only hides the error.

## Step 3: Render

- **JS/HTTP, from the report** → glance card (below), then the closing offer.
- **JS/HTTP, direct entry or technical analysis on request** → error breakdown, then the closing offer.
- **Performance** → performance summary, then the closing offer.

### Glance card (`issue_glance`)

One widget (`title: "issue_glance"`, loading `["Summing up the issue", "Working out the fix"]`), followed directly by `next_steps`. Never write it as chat text. For technical and non-technical readers alike: plain language, no error codes, status numbers, endpoint/file names or stack frames outside "Why it fails" and the collapsed code change. No paragraphs in the first two sections; labels weight 500; the key outcome in each is `.bad` (danger, weight 500).

**Section headings.** Sections 3 to 6 each open with a `.sh` heading so they stand out from the content beneath: 15px, weight 500, `--text-primary`, with a 24px tinted icon tile on the left. Use exactly these headings and icons: "What shoppers experience" `ti-shopping-cart`, "Why it's likely happening" `ti-bulb`, "Suggested fix" `ti-tool`, "Who's affected · past 7 days" `ti-users`. Each of these sections sits in a `.gsec` block (hairline divider, 16px above and below), never `.sec`, so the four read as distinct parts. Never use `.lbl` for a section heading; `.lbl` stays for sub-labels inside a section (e.g. the code-change file label). Example: `<div class="gsec"><p class="sh"><i class="ti ti-bulb" aria-hidden="true"></i>Why it's likely happening</p>…</div>`.

1. **Header** — title (16px, weight 500); `Issue #[humanId] · View in Noibu ↗` (`.meta`); when the issue is verified (see Verified impact), the Verified impact chip on the right of the title row.
2. **Signal chips** — one row, always in this order, **at most 4 chips**, and only the chips below; no other chip types. Chips carry no time label (no "Past 7 days" suffix), but their data is still scoped to the past 7 days; a chip whose data can't be scoped to that window is replaced by its "none" form or left out rather than shown with older data. Only when the Traffic chip reads "[n]% looks automated" or "Mixed: [n]% looks automated", add one `.small` line directly under the chip row: "Looks automated means idle visits (fewer than 3 page views, no referrer and no clicks; cursor position isn't recorded, so no clicks stands in for an idle mouse) or visits from outdated browser versions with a fixed visit length." Keep only the half that produced the count. When the Traffic chip is "Real shoppers", leave this line out.
   1. **Traffic** (always) — estimated split between automated and real-shopper sessions: share of this issue's 7-day sessions that are automated sessions (see below), whole number: ≥50% `ti-robot` `c-warn` "[n]% looks automated"; 10–49% `ti-robot` `c-neu` "Mixed: [n]% looks automated"; under 10% `ti-user-check` `c-ok` "Real shoppers". Uses the Step 2 automation signals.
   2. **Spiking** (only if applicable) — from the 7-day daily buckets: shown only when the latest day is ≥2× the 7-day daily average, as `ti-trending-up` `c-warn` "Spiking". Otherwise omit the chip entirely.
   3–4. **Top symptoms** (one chip per qualifying symptom, at most two chips) — from the Step 2 top-session highlights, take the **10 most recent affected sessions** (by session `startedAt`, newest first; if fewer than 10 come back, use those). In each session, look only at the highlight whose `errSig` equals this issue's `errSig`, and count a symptom for that session only when it's on that highlight, i.e. in the same page view as the error. A symptom on another error's highlight, or in another page view, doesn't count. A symptom **qualifies only when it appears in more than 50% of those sessions** (6 or more of 10; with fewer sessions, strictly more than half). Never use the issue's all-time `symptoms` field. Show the top two qualifying symptoms in this priority: `RAGE_CLICK` "Shoppers rage tap", `VISUAL_IMPACT` "Shoppers see it on screen", `FORM_DESERTED` "Shoppers abandon forms", `CONTACT_FOR_HELP` "Shoppers contact support", `REFRESH` "Shoppers refresh", `BACK_BUTTON` "Shoppers go back". Each chip `ti-mood-sad` `c-warn` (`c-neu` for refresh or go back). One qualifying symptom → one chip. None qualifying → a single `ti-mood-empty` `c-neu` "No shopper symptoms recorded" chip.

   No trigger, drop-off, new/quiet trend, real-shopper concentration or single-page chips. Trigger and page context go in "What shoppers experience" instead. Chip text stays under ~40 characters.
3. **What shoppers experience** (`.sh`, `ti-shopping-cart`, in a `.gsec` block):
   - `.row`: "**Trying to:** [action] · **What goes wrong:** <span class="bad">[what they see]</span>".
   - **What they do next** as an inline flowchart: 2–4 `.step` pills in session order joined by 12px `ti-arrow-right` (`--text-secondary`), wrapping; the last step gets `c-bad` when it's leaving. Only steps the data shows.
   - `.small` reach line last: "[n] sessions in the past week · [all/mostly] on [page]" — never a share of all visits; when the Traffic chip is not "Real shoppers", append " · roughly [n] real shoppers".
4. **Why it's likely happening** (`.sh`, `ti-bulb`, in a `.gsec` block) — italic `.small` "Our best read of the error data, not a confirmed diagnosis." directly under the heading, then, from the error itself (HTTP: path, status, `errSrc`, any approved payload; JS: message and first merchant frame, de-minified; plus `occurrenceDetails`, `insights`) sharpened by cause context:
   - `.row`: "**What's failing:** [step that breaks] · **Result:** <span class="bad">[consequence]</span>".
   - `.row` **Why it fails:** 1–2 lines, slightly more technical, naming the function, object, request or setting in `code`.
   - Optional `.small` lines: "Not affected: …" (clear boundary only), "Less likely: …" (main alternative).
   - `.small` "Based on: …" in plain words ("the failing cart update", "the response the store sent", "the theme code on GitHub", "the live theme in Shopify", "Shopify community reports"); add "(no theme code connected for this store)" when no connector was usable.
5. **Suggested fix** (`.sh`, `ti-tool`, in a `.gsec` block) — the heading carries the effort chip on its right (inside the `.sh` row) (`ti-clock` `c-neu`: "Quick change" / "Half a day" / "Needs a developer"); then 1–2 plain sentences, no bullets: what to change, where in plain words, who, and what shoppers see after. Then `.small` "Known on [platform]: [finding] · [source ↗]" or "Not a known [platform] issue: [why]". HTTP errors with no response data yet: a small `.btn` "Fetch response data ↗" (`ti-file-search`, `sendPrompt('Fetch response data for #[id] on [domain]')`) with `.small` "Optional: checks what the store actually sent back." Then `<details>` "Show the code change" with a label ("From your theme code · [file] ([repo])" or "Illustrative — adapt to your theme · most likely [file]"), the diff or config in `.code` (≤ ~15 lines), any stopgap, and a one-line test step. Not a code change → show the setting or rule.
6. **Who's affected · past 7 days** (`.sh`, `ti-users`, in a `.gsec` block) — two-column grid (110px labels): Browsers and Devices, top 3 with % (`iOS` → iPhone/iPad, `Mac` → Mac, `other` → Linux/other computers); when the Traffic chip is not "Real shoppers", add "Real shoppers" (count, top 2 browsers with %) and "Looks automated" (count, top 2 browser + OS pairs with counts).

**Automated sessions:** the larger of the idle count and the fingerprint count from the Step 2 automation signals. Never add the two: they can overlap, and per-session rows aren't available to remove the overlap. The fingerprint count applies only when two of rules 4f–4h hold. Browser, OS or device share never marks a session as automated on its own, however concentrated or unusual it is (a cluster of Edge-on-Windows buyers on corporate PCs is normal for B2B stores). Bot-traffic rules 1–4 still decide ranking in the proactive scan; they don't feed this chip.

### Error breakdown (direct entry, or technical analysis on request)

Heading `## [Finding title] — \`[errSig]\`` (errSig exactly as returned). Percentages are shares of affected sessions, whole numbers. Six `###` sections:

1. **What's affected** (technical analysis) — 1–2 sentences: broken functionality in shopper terms (from `occurrenceDetails`), affected sessions and share of all sessions; then `**Top pages:** /a (n · %) · /b (n · %) · /c (n · %)`.
   **Sessions affected** (direct entry, replaces it) — 2–3 shopper-terms sentences (no codes or endpoints); a `js_sessions_affected` widget (loading `["Counting affected sessions"]`): one compact row with two metric cards (sessions affected; share of all sessions to two decimals) and a right-aligned native `<select>` "Time window" (Last day · Last week · Last month, default Last week) switching in-page between embedded windows; below, a 120px line chart (hourly for a day, else daily; ≤5 y-ticks, auto-skipped x labels, points on hover only); then the top-pages line.
2. **Browser and OS breakdown** — `js_browser_os_breakdown` widget (loading `["Slicing the pie charts"]`, chart module `read_me` first, silently): Browser and OS Chart.js pies side by side, custom HTML legend above each (name, sessions, %), top 5 + "Other", Cove colours by entity in fixed order, 2px surface borders, `role="img"` + `aria-label`. One sentence after only when one browser or OS holds ≥60% or an insight like `safari_only`/`mobile_only` applies.
3. **Region breakdown** — `**Top regions:** Country (n · %) · …` (full names); one sentence only when unusually concentrated versus store traffic.
4. **Where the code breaks** (JS) — `js_code_breakpoint` widget (loading `["Finding the broken line"]`): header with short file name (full URL in `title`), line:col and a merchant/platform/vendor chip; source lines in `--font-mono` 12–13px with muted line numbers and horizontal scroll; the failing line in a danger box (`--bg-danger`, 1px `--border-danger`, 4px radius) with the failing expression underlined in `--text-danger` and a "breaks here" label (minified: the statement at the column); below, the call path (`function — file:line:col` + chip, innermost first). No source → frames only, first merchant frame highlighted, plus the line "Source couldn't be loaded, so this shows the stack frames only."
   **Where the request fails** (HTTP) — `http_request_breakpoint` widget (loading `["Tracing the failed request"]`), same style: header with path (full URL in `title`), status + reason, first-party/vendor chip; monospace trail — page, trigger (from `occurrenceDetails`), request (`[METHOD] [path]`), response (`← [status] [reason]`) in the danger box with a "fails here" label. Captured or approved response → the headers that matter and ~300 body characters; otherwise a muted "Response data not fetched." row with a small "Fetch response data ↗" button. Script-made requests also show the call path. Bot match → a `c-warn` row: "Response looks like the store's bot protection." (rules 1–3) or "Traffic looks automated." (rule 4), naming the signal.
5. **Likely cause** — opens "*From here on, I'm reasoning over the data rather than reporting it…*"; 2–4 sentences from why (what the code was doing, what made it fail, how the click/page/browser pattern supports it); commit to one cause, one sentence for the alternative; name any bot signal.
6. **Potential fix** — *Theoretical:* 1–2 sentences on the principle. *Practical:* a before/after or diff in the store's file context (Stencil for BigCommerce, Liquid/theme JS for Shopify), real file and function when the code host provided them, else labelled "Illustrative — adapt to your theme source" with the likely file; for configuration fixes (WAF, bot protection, CDN, app setting) the rule or setting and who applies it. One test line. Related issues line when relevant.

### Performance summary

`## [Finding title]`, then: **Summary** (2–3 impact-only sentences, no codes or endpoints) · impacted-sessions widget (session count, % of total, line/area chart) · top pages table (3–5 rows) · **What's likely causing it** (opens "*From here on, I'm reasoning over the data rather than reporting it…*", 1–2 sentences starting from why) · **How to fix it** (specific code or config, test note, alternative pointer). Rank by severity → criticality → sessions; cap at 3–5 findings. Technical details on request.

## Step 5: Closing offer (`next_steps`)

The fix is always shown before this widget. `show_widget` (`title: "next_steps"`, loading `["What's next..."]`), nothing after it but the one line. **Exactly four options, in this order:**

1. **Fix action** — a code host repo for this store → "Automatically draft a pull request (PR)", sub "[low|medium|high] risk · Accept PR to apply fix". No repo but this store's Shopify → "Apply the fix to a preview theme in Shopify" (`Apply fix to a preview theme for #[id] on [domain]`), sub "[risk] · Makes an unpublished copy you can preview before going live". Neither → the PR option with sub "Connect GitHub first · Accept PR to apply fix" (clicking starts code host setup: `suggest_connectors` with the GitHub UUID from the connector check, wait for the connection, ask which repository holds this store's theme or storefront, then continue). Not a code or theme change → disabled, sub "The fix for this issue isn't a code change — there's no file to edit automatically."
2. **"Show me the fix"** (`Show me the fix for #[id] on [domain]`; performance: `Show me the fix for [LCP|INP|CLS] on [page-url] for [domain]`), sub "Every change needed to resolve it, and how to test it".
3. **"Open a ticket"** — label: none connected "Open a ticket"; one "Open a ticket in [connector] — [team]"; more "Open a ticket in [first] & [n] more". Hide only if every ticket connector was declined.
4. **"Share findings"** — label: "Share findings", "Share findings to [destination]" or "Share findings to [first] & [n] more".

**After "Show me the fix"**, `next_steps` has **three options**, in this order: the fix action labelled "Draft a PR" (or "Apply the fix to a preview theme in Shopify", same rules and subs as option 1), "Open a ticket", "Share findings". No "Show me the fix".

```html
[UI kit style]
<div class="tc tc-b"><p class="ttl" style="font-size:13px;margin-bottom:16px">What would you like to do next?</p>
 <button class="opt" onclick="sendPrompt('[fix prompt]')">[Fix label] ↗<span class="sub">[sub]</span></button>
 [Omit after Show me the fix:] <button class="opt" onclick="sendPrompt('Show me the fix for #[id] on [domain]')">Show me the fix ↗<span class="sub">Every change needed to resolve it, and how to test it</span></button>
 <button class="opt" onclick="sendPrompt('Open a ticket')">[Ticket label] ↗</button>
 <button class="opt" style="margin:0" onclick="sendPrompt('Share findings')">[Share label] ↗</button>
</div>
```

### Flows

- **Fetch response data** → one `payload_permission` widget (loading `["One quick check"]`), then stop. Card: title "Fetch the store's response data?"; **Why it helps** — 1–2 sentences specific to this issue on what the response would show and how it could change the fix; **What it may contain** — `.small` rows with 16px icons: `ti-file-search` "The request and the store's response (status, headers and message) from up to 5 recent affected sessions", `ti-shield-lock` "May include customer data such as names, emails, addresses, cart contents or order details", `ti-eye` "Anything fetched appears in this conversation and in anything you share from it. Customer details are left out of the summary", `ti-clock` "Adds about a minute"; buttons "Proceed" (filled `--fill-primary`/`--on-primary`, `Proceed with response data for #[id] on [domain]`) and "Skip" (outline, `Skip response data for #[id] on [domain]`).
- **Proceed** → `noibu_get_issue_http_payloads`; read status, key headers and ~300 body characters. Never quote customer data (names, emails, addresses, phones, tokens, order numbers); describe it instead. Re-render `issue_glance` in full: in Suggested fix, replace the button with "What the store sent back" (one plain sentence plus `<details>` "Show response" with the redacted response); update the fix, effort and code where the response changes them, each marked with a `c-acc` "Updated" chip, or add `ti-circle-check` `c-ok` "Confirmed by the store's response"; update Why it's likely happening, add "the response the store sent" to Based on, and drop a ruled-out alternative. After an error breakdown, add the response to "Where the request fails" and update section 6 instead.
- **Empty fetch** (no response body recorded for any matching request) → never re-render `issue_glance`, the error breakdown, `fix_plan` or `next_steps`; the fix already shown stands. Reply in chat text only, in this shape: "The store's response wasn't recorded for these requests. Here's how to enable HTTP data collection per endpoint for Noibu: [How to allow or exclude URLs for HTTP data collection](https://help.noibu.com/articles/9772106371-how-to-allow-or-exclude-urls-for-http-data-collection)." Then name the endpoint to allow in `code` (the failing request path, e.g. `/cart/change`) and end with one line offering to walk through the article together. Nothing else: no recap of the fix, no widget, no closing-offer line.
- **Skip** → fetch nothing; output "No problem — the suggested fix stays based on the error data."
- **Apply the fix to a preview theme in Shopify** → only for this store's Shopify. Read `/skills/editing-themes/SKILL.md` via `theme_bash` first; copy the live theme (GraphQL `themeDuplicate`), apply the change to the copy with `theme_bash`, save with `theme_commit`, share the copy's preview link and a test step. Never edit or publish the live theme without the operator's explicit yes. Note that the change was made outside any code repository and should be copied there if one exists.
- **Show me the fix** → one `fix_plan` widget (loading `["Laying out the fix"]`), then `next_steps` with three options. Reuse the data and committed fix from this run; if missing (typed in a new chat), run Steps 1–2 first and skip the glance card. Never a try/catch or null guard that only hides the error. Card, top to bottom:
  1. **Header** — "How to fix: [plain title]"; `Issue #[id] · View in Noibu ↗`; chips: effort (`ti-clock` `c-neu`), risk (`ti-shield` — low `c-ok`, medium `c-warn`, high `c-bad`), basis (`ti-bulb` `c-neu`: "Based on your code" when the change came from this store's repo or theme, else "Hypothesis from error data"), and the Verified impact chip when the issue is verified (see Verified impact).
  2. **The fix in one line** — `.row`: what changes and what shoppers see afterwards.
  3. **Changes** — numbered blocks in the order to apply them. *Code change:* `.lbl` with the file (real path from the code host or theme, else "Most likely [file] · Illustrative — adapt to your theme"), one plain sentence on what and why, then a diff in `.code` (`-`/`+` lines, ≤ ~25 per change). *Other change* (store setting, inventory or product data, bot-protection or rate-limit rule, app setting, vendor or platform request): `.lbl` with where it lives (e.g. "Shopify admin → Products → Inventory"), the exact setting, rule or request text, and who applies it. A stopgap is its own block with a `c-neu` "Stopgap" chip.
  4. **What won't fix it** — optional `.small` line naming a tempting fix that only hides the error.
  5. **How to test** — 2–4 numbered `.small` steps, ending with what to expect in Noibu (e.g. "occurrences on the cart page drop to zero within a few days").
  6. **Also resolves** — `.small` related-issues line when relevant.
  `.small` "Based on: …" last, as in the glance card. HTTP errors without response data: the "Fetch response data ↗" button under the header.
- **Technical analysis** (typed, e.g. `Technical analysis for #[id] on [domain]`, "show me the technical details") → the error breakdown for the same issue, opening with "What's affected", reusing fetched data (fetch source first if missing), then `next_steps` again.

## Step 6: Handoff

PR and tickets: `references/ticket.md`. Share findings: `references/share.md`. Ticket and share preferences are asked per session; scheduled task prompts capture repo and ticket details at setup.