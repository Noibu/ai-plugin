---
name: noibu-setup
description: "Set up Noibu in Claude, step by step: connect Noibu and your store, schedule your recurring reports, connect your code, log your site updates in Noibu, and add your business context. Use to get started with Noibu or to finish a setup you started earlier."
---

# Noibu Setup

Walk a new customer from "plugin installed" to "Claude is connected to Noibu, their store, their code, and is sending them scheduled reports". The skill is a guided checklist of nine steps. Each step checks what is already in place first and only asks the user to act on what's missing, so running it again later picks up where they left off.

**Call metadata:** on every `noibu_*` call this skill drives, pass `skill: "noibu-setup"`, a short `skillStep` (e.g. `"step2-resolve-domain"`) and a one-line `rationale`.

## Ground rules

- **On the customer's computer, in Cowork or Claude Code.** This setup runs on the customer's own computer: it needs their browser sessions, their apps and their local files. Cowork is the main path; Claude Code is supported too. Decide which one this is once, before Step 1 (`references/connect-codebase.md`, "Detecting the client"), and record it in the ledger. Where the two differ, each step says so. In Cowork, the Azure DevOps install hands off to the desktop app's Code tab with a prompt the user pastes there, then comes back to this chat (`references/connect-codebase.md`).
- **No `claude://` links in chat.** A chat doesn't render `claude://` links as clickable (tested), so never offer one. Where the user needs to start something in another chat or the Code tab, give them the exact text to paste in a code block (it has a copy button), plus one line on where to paste it.
- **You do the work; the user approves and picks.** Every step is carried out by you with the tools available (connector cards, registry search, terminal commands, config edits, browser actions, repo commits, Noibu calls, scheduled tasks). The user's part is limited to: clicking a connector or plugin card, signing in or approving in a provider's own window, approving a tool or command prompt, clicking a link you give them, and choosing from options. Never hand them instructions, menu paths, or help-centre or Notion links to follow themselves. When something truly can't be automated (an OAuth sign-in, `/mcp` authentication, quitting and reopening the app, an account security setting, creating a Project), ask for that single action in one sentence and continue on your own as soon as they're back.
- **Interactive only.** This skill needs a person at the keyboard. On a scheduled or unattended run, say "Noibu setup needs you in the chat, so this run did nothing." and stop.
- **One step at a time.** Open each step with a one-line header (`**Step 3 of 9 · Connect Shopify**`), do it, and close it with one line of result before moving on. Don't front-load all nine steps' questions.
- **Questions carry their own text.** The desktop app often doesn't show text written in the same turn just before a question: the user sees only the question box. So anything the user needs in order to answer (what this is, why it's asked, the step header, the result of the step just finished) goes inside the question text, and nothing important is written right before it. Keep the question text plain (no bold or bullets) and under about 50 words; longer detail goes in an option's `preview` or its description. A question opens with the step label and any one-line result since the last question, e.g. "Step 5 of 9 · Code. Reports scheduled. Where does your store's code live?"
- **Options never overlap.** Every option in a question leads somewhere different. Never offer two options that end the same way (e.g. "I don't know" and "Skip").
- **Check before asking.** Every step starts by checking whether it's already done (tool available, read succeeds, file exists). Already done → say so in one line and move on.
- **Skippable.** The user can skip any step from Step 3 on ("skip", "later", "not now"). Record it as skipped with who needs to do it, and carry it into Step 8's report.
- **Nothing is a dead end.** When a step can't be finished (an unsupported host, a missing permission, an admin who has to approve), record it as a to-do with who needs to do it and move on to the next step. Step 8 lists every to-do.
- **Keep a ledger.** Hold these facts in the conversation as you learn them and reuse them; never re-ask: client (Cowork or Claude Code), company name, domain name, domain UUID (`id`), domain `numId`, platform, Shopify shop, theme-change path (Shopify connector / Noibu theme tools / none), scheduled report tasks, code host, Azure DevOps organization, repo, trigger branch, component name, release PR or pipeline link, context file name (or skipped), Project status, which steps were skipped, and every to-do with its owner.
- **Never type secrets.** Don't enter passwords, API tokens or one-time codes for the user, and never ask them to paste a token into the chat. Sign-ins happen in the provider's own window; where a token is unavoidable, the user enters it in a terminal or settings page themselves.
- **Don't change their store or their account settings.** Store changes, merging PRs, enabling 2-step verification and turning on pipelines are the user's to do. Repo changes happen only through a PR (unless they explicitly pick a direct commit) and only after they've answered the Step 6 questions.
- **Every choice is one click.** Ask every choice with `AskUserQuestion`, so a click answers it straight away (`references/cards.md`). Never use a `show_widget` button card for a choice: its buttons only fill in the message box and make the user press send.
- **Connecting something is one click too.** After every connector card and every `/mcp` sign-in, don't ask the user to type "done": follow the connection check-in in `references/cards.md`. The user clicks "It's connected", and the card's green **Connected** is the confirmation.
- **The whole setup stays in this one chat.** A connector connected while this chat is running usually doesn't load its tools into it. It's still connected: every later chat and every scheduled report has it. So when a connector is confirmed on its card but not loaded here, each step has a path that works without its tools; take it and keep going. Never tell the user to start a new chat (the one exception is Noibu itself, Step 1), never paste a sign-in URL, and never ask them to reconnect something whose card shows Connected. Before showing any card, wake the connector up (`references/cards.md`, "Waking up a connector"): if it's already here, no card is needed.

---

## Step 1 · Check and set up the Noibu connection

Runs before anything else. The onboarding prompt usually connects Noibu already, so this is normally a one-line check.

- **Check:** wake up Noibu (`references/cards.md`, "Waking up a connector"). Noibu is connected when a tool ending in `noibu_list_domains` comes back and the first `noibu_*` call doesn't fail on authentication. Connected → say "Noibu is connected." and go to Step 2.
- **Not connected:** one `AskUserQuestion` (no text before it):
  - header: "Noibu"
  - question: "I'll get you fully set up: Noibu, your store, your code, release tracking and scheduled reports. First, Noibu needs to be connected. Do you have a Noibu account?"
  - options: "I have an account" ("Sign in to Noibu to connect it, then I'll continue") and "Start a free trial" ("Create a Noibu account at noibu.com/free-trial-claude")
  - Never send the user to Settings or mention other connectors or Noibu servers (local, staging, test).
- **"I have an account":**
  - Cowork (`suggest_connectors` available): call `search_mcp_registry(["noibu"])`, keep only the result whose `url` is exactly `https://mcp.noibu.com/mcp`, and call `suggest_connectors` once with only its `directoryUuid` and `keywords: ["store data"]`. Then the connection check-in (`references/cards.md`), with "Click Connect on the Noibu card above and sign in." No match or an empty card → no second card; the check-in line becomes "Open Connectors, find Noibu, and click Connect to sign in." Never mention `/mcp` here.
  - Claude Code: the connection check-in, with "Type `/mcp`, choose **plugin:noibu:noibu**, and select **Authenticate** to open the Noibu sign-in page."
  - Noibu's tools come back after "It's connected" → continue to Step 2 without re-asking. (Noibu can't be skipped: there's no "Skip for now" option in this check-in.)
  - **Confirmed on the card but not loaded in this chat:** this is the one place the setup moves to a fresh chat, because every other step needs Noibu's tools. Say "Noibu is connected. Let's pick up your setup in a fresh chat so I can use it." Then:
    - Cowork: "Start a new Cowork task and paste this in:" followed by a code block with exactly `Continue my Noibu setup.` Stop here.
    - Claude Code: "Restart Claude Code (in a terminal: `claude --continue`) and type continue." Stop here.
- **"Start a free trial":** reply only "[Start your free Noibu trial](https://www.noibu.com/free-trial-claude). Once your account is set up, run this again and choose **I have an account**." and stop.
- **Any other reply:** answer briefly and offer the question again.

## Step 2 · Resolve the domain

Every customer has access to one or more Noibu domains. Find the one this setup is for and confirm it.

1. If the user named a domain or a UUID, use it (`noibu_get_domain` for a name; on a miss, fall back to `noibu_list_domains`). Otherwise call `noibu_list_domains`.
2. **One domain:** ask with `AskUserQuestion`: "Is **<domain>** the store we're setting up?" Options "Yes, that's it" and "No, it's a different site".
3. **Several domains:** pick the most likely one (the one the user named, else the one with the most recent traffic if the list shows it, else the first production-looking one), and ask "Is **<domain>** the store we're setting up?" with up to three of the other domains as options plus "A different site". Don't dump a long list into chat; under Other they can type any name and you resolve it with `noibu_get_domain`.
4. **"No" / "A different site":** one `AskUserQuestion`, header "Store", question "Which site are we setting up? Pick it, or paste its address in the box below." Options: up to three of their other Noibu domains not offered yet, plus "It's not in my Noibu account" ("I'll tell you who can add it"). With no other domains, the options are "It's not in my Noibu account" and "Use <domain> after all" ("Go back to <domain>"). Resolve a picked or pasted site with `noibu_get_domain`; that answer is the confirmation, so don't ask again. If it isn't in their Noibu account, say so, and that they need access to that domain in console.noibu.com (a Noibu admin on their team can add them) before setup can continue; stop there.
5. Record the domain name, its **UUID** (`id`) and its integer **`numId`** in the ledger. Analytics, releases and context reads use the UUID; saving business context and the Noibu theme tools use the `numId`.
6. Call `noibu_get_company` once, record the company name, and note any sibling domains (a separate checkout domain is common). Mention them in one line; the rest of the setup is for the confirmed domain.

## Step 3 · Connect the ecommerce platform (Shopify)

1. **Identify the platform.** Use the first signal that settles it: `siteType` or platform from `noibu_get_domain`; the live storefront (`window.Shopify.shop` / `Shopify.theme`, or `cdn.shopify.com` assets, read with a browser tool or a web fetch of the homepage); the business context if Noibu already has one. If the signals disagree or none settles it, ask: "Which platform is <domain> built on?" with options "Shopify", "BigCommerce", "Salesforce Commerce Cloud", "Something else". Record it.
2. **Not Shopify** (BigCommerce, any other platform, or headless with no Shopify theme): say "<domain> runs on <platform>, so there's no store connection to set up." and go to Step 4.
3. **Shopify — already connected?** Wake up Shopify (`references/cards.md`, "Waking up a connector"). If `get-shop-info` comes back, call `get-shop-info` and compare the shop's domain(s) to the confirmed Noibu domain. Match → "Shopify is connected to <shop>." and go to item 5 below. Connected to a different shop → say which shop it is connected to and ask them to switch to the right store (the Shopify server's switch-shop tool, or sign in again with the right store).
4. **Shopify — not connected.** Go straight to the connector directory (the plugin directory only has Shopify developer plugins, which don't connect a store): `search_mcp_registry(["shopify"])` and, on the Shopify store connector (its tools include `get-shop-info`), `suggest_connectors` with its `directoryUuid`, then the connection check-in with "Click Connect on the Shopify card above and sign in with the Shopify account that owns <domain>." Once connected: Shopify's tools came back → re-check as in item 3. Confirmed on the card but not loaded in this chat → theme-change path = **Shopify connector** (its theme access gets checked the first time a theme change is made); say "Shopify is connected." and finish the step, skipping items 5 and 6. No Shopify connector found → say "There's no Shopify plugin or connector available here to connect your store directly." and go to item 6. In Claude Code these cards don't exist: say the same line and go straight to item 6.
5. **Theme changes through the Shopify connector (primary).** The Shopify connector is how Claude makes direct theme changes for this store. Check, read-only, whether it can write theme files, using the Shopify server's own GraphQL workflow (`graphql_schema` → `validate_graphql_codeblocks` → `graphql_query`; never a mutation here):
   - `currentAppInstallation { accessScopes { handle } }` includes `write_themes`, and `graphql_schema` shows the `themeFilesUpsert` mutation → theme-change path = **Shopify connector**. Record it and finish the step.
   - Otherwise (read-only scopes, or no `themeFilesUpsert`) → the connector stays connected for store data; go to item 6 for theme changes.
6. **Noibu theme tools (backup).** Call `noibu_list_store_themes` with the domain's `numId`:
   - It lists themes → theme-change path = **Noibu theme tools**: "Theme changes will go through Noibu (live theme: <name>): Claude edits a copy of the live theme and gives you a preview link, and you publish it in Shopify." If the store already has 18 or more themes, add in the same message that Shopify allows 20 and each preview adds one.
   - It fails or returns nothing → theme-change path = **none**. Say Noibu doesn't have theme access yet and that their Noibu contact can enable it. Record a to-do for their Noibu contact.
7. **Read only.** Nothing in this step changes the store: no theme edits, no previews, no product or setting changes, no mutations. Reads only.

## Step 4 · Schedule the recurring reports

The reports run on their own from here on, so set them up early. They don't wait for the business context: each run reads the context saved in Noibu at that moment, so a context added later in this setup (or after it) is picked up automatically.

**Claude Code:** the reports are set up from the Claude Project in Step 7. Say "Your recurring reports get set up with your Claude Project in Step 7." and go to Step 5.

**Cowork:** create every task yourself, one task per report, all in the user's own timezone, so they run on their computer and deliver into Cowork (the desktop app needs to be open at those times). Use the scheduler this session has, and load it with ToolSearch first:
- `create_scheduled_task` (with `list_scheduled_tasks` / `update_scheduled_task`) when it's available;
- otherwise `create_trigger` with `requires_local_device: true` and the cron written as `CRON_TZ=<their IANA timezone> …` (with `list_triggers` / `update_trigger`).
- Neither available → record "Schedule the recurring Noibu reports" as a to-do for the user and go to Step 5.

**Explain inside the question.** The user hasn't heard of these reports yet, so the question itself says what they get and when (text written before it may not show). One `AskUserQuestion`, header "Reports":
- question (fill in the times if they differ): "Step 4 of 9 · Reports. I'll schedule 6 Noibu reports so findings come to you without asking. They show up here in Cowork while your computer is on with Claude open. Store pulse: daily 9 AM. Checkout, products, shoppers and site health: Mondays 9 AM. A/B test ideas: Mondays 10 AM. Set them up?"
- options:
  - "Set them all up" ("You'll approve each one as I create it"), with a `preview` listing what each covers: Store pulse: how your store did yesterday. Checkout: where shoppers drop out of checkout, and why. Products: products that get looked at but don't sell. Shoppers: which channels, devices and countries buy the most and the least. Site health: errors and slow pages that cost you sales, and how to fix them. A/B test ideas: the tests most likely to lift sales, from your own data.
  - "Only the daily store pulse" ("Just the 9 AM daily report")
  - "Skip for now" ("Add it to the to-do list")

A different time typed in (e.g. "8 AM") → use it for every report (A/B test ideas an hour later). Any other typed answer (e.g. which reports) → schedule just those. "Skip for now" → record "Schedule the recurring Noibu reports" as a to-do for the user and go to Step 5.

**Already scheduled?** Before explaining, list the existing tasks and match them by the task names below.
- All six already exist → say in one line "Your Noibu reports are already scheduled (<which run when>), so we're moving on." and go to Step 5, with no explanation or question.
- Some exist → explain and ask only about the missing ones, and name the ones that were already there in the confirmation.
- Never create a duplicate: a task with the same name is updated, not recreated.

The tool column below is for `create_scheduled_task`; with `create_trigger`, every report uses it.

| Report | When | Tool | Task name |
|---|---|---|---|
| checkout-analysis | Mondays, 9:00 | `create_scheduled_task` | `checkout-analysis-<domain>` |
| product-analysis | Mondays, 9:00 | `create_scheduled_task` | `product-analysis-<domain>` |
| segment-analysis | Mondays, 9:00 | `create_scheduled_task` | `segment-analysis-<domain>` |
| tech-diagnosis | Mondays, 9:00 | `create_scheduled_task` | `tech-scan-<domain>` |
| store-pulse | Daily, 9:00 | `create_scheduled_task` | `store-pulse-<domain-slug>` |
| ab-testing | Mondays, 10:00 | as in the ab-testing skill's "Scheduling a recurring run" (`create_trigger`, `requires_local_device: true`, goal "All goals") | `ab-testing-<domain>` |

Task names match the ones each skill uses for its own schedules, so the skills' own "edit schedule" flows find them later.

Prompt for each report other than ab-testing (fill the brackets; scheduled runs start cold, so bake in every value):

> Run /noibu:[skill] for [domain] (domain UUID [uuid]) as a scheduled, unattended run. First call `noibu_get_business_context` with that UUID and use it to judge what matters for this business; if it's empty, carry on without it. Put the results directly in this chat: no email, Slack or Notion delivery, no widgets that wait for a click, and no questions.

For ab-testing, use that skill's own scheduled task prompt with the goal "All goals" and add the same first sentence about reading the business context.

**Exact times.** Schedule each report at exactly the time in the table (or the time they chose), in their timezone: don't move it a few minutes earlier and don't use the current time. After creating them, read the stored schedules back (`list_scheduled_tasks` or `list_triggers`); any that differ → fix with `update_scheduled_task` / `update_trigger`.

When all tasks exist, confirm in one line which reports run when (the real stored times). A task that couldn't be created → say which and record it as a to-do for the user.

## Step 5 · Connect the codebase

1. **Detect what's already connected.** Wake up GitHub, Atlassian (Bitbucket) and Azure DevOps (`references/cards.md`, "Waking up a connector"); in Claude Code also check `gh auth status`. For any you find, run its proving read (table in `references/connect-codebase.md`).
2. **Pick the host.**
   - Exactly one host is already connected and proven → name it in one line ("GitHub is already connected as <login>.") and go ahead with it; the user can correct it.
   - Otherwise ask the code-host question (`references/cards.md`, "Code host question"): GitHub, Bitbucket, Azure DevOps, Skip, and anything else typed in.
3. **Connect the one they pick, immediately and automatically,** by running its section in `references/connect-codebase.md` end to end. Don't describe the steps first; do them, stopping only for the clicks and approvals that section names.
4. **Pick the repo.** If the business context or a git remote in a connected folder (Claude Code: the working folder) identifies it, confirm it in one line. Otherwise ask one `AskUserQuestion`, header "Repo", question "Which repository holds the code for <domain>? Pick it, or type it as owner/name in the box below." (Bitbucket: workspace/repo). Options, in this order, at most four:
   - up to two repos it can see, most likely first (from the connector's list; for a connector confirmed on its card but not loaded in this chat, from connected folders' git remotes or the business context);
   - "It's not listed" ("It's in an account or organization I can't see yet"): GitHub in Cowork → give access with the Claude GitHub App (`references/connect-codebase.md`, GitHub item 3), then ask again; GitHub in Claude Code → `gh` can't see it, so it's a permission for their GitHub admin: record it as a to-do; Bitbucket or Azure DevOps → record "Give Claude access to the repo" as a to-do for their admin;
   - "Skip for now" ("Connect your code any time; reports still work"): same as Skip in item 5.
   No repo visible at all → only "It's not listed" and "Skip for now". Never add a second skip-style option. Record the repo.
5. **"Skip"** (no repo, they don't know, or later). Connecting code is optional: say in one line "No problem: your Noibu reports work without it, and you can connect your code any time." Shopify store whose theme path from Step 3 isn't none → add "Theme changes go through Shopify." (or "…through Noibu."). Record the code host and release reporting as **skipped (optional)**, not as to-dos, skip Step 6, and go to Step 7.
6. **Something else typed in** (GitLab, self-hosted, an agency holds the code): say in one line that this setup can't connect that host yet, record "Connect the code host (<what they said>)" as a to-do with who owns it (their developer or agency), skip Step 6, and go to Step 7.

## Step 6 · Set up release event reporting

Release events tell Noibu when code shipped, so errors and conversion changes can be lined up against deploys. Set this up on the code host connected in Step 5. (Step 5 ended with the code host skipped or as a to-do → skip this step. The one exception is GitHub without its connector in Cowork: the workflow is added in the browser, so this step still runs. In Claude Code, GitHub runs through `gh`.)

1. **Already set up?** Check the repo for an existing Noibu release step (`.github/workflows/*` mentioning `webhook.noibu.com`, `bitbucket-pipelines.yml`, or an Azure pipeline YAML with the same URL) and call `noibu_list_releases` for the domain UUID. If a workflow exists and releases are arriving, say so in one line and go to Step 7.
2. **Run the host's reference end to end yourself**, and only that one. The user signs in to the host in the browser if it isn't already (checked first, before access), confirms the proposed details with one click, and approves the merge and first run; you write the file, open the PR, register or enable the pipeline, run it, and confirm the release reached Noibu.
   - GitHub → `references/release-github.md`
   - Bitbucket → `references/release-bitbucket.md`
   - Azure DevOps → `references/release-ado.md`
3. The domain is already resolved (Step 2) and the repo is already chosen (Step 5): reuse them from the ledger instead of asking again. The branch, component name and PR are proposed as defaults and confirmed with one click (section 2 of the host's reference).
4. Record the PR (or pipeline) link, whether a release has reached Noibu, and anything still waiting on someone else (a required reviewer, an admin) for Step 8.

## Step 7 · Set up the business context and the Noibu Project

The business context file is what keeps every Noibu report and chat grounded in how this business actually works. The Claude Project is where it lives for their day-to-day Noibu chats.

**1. The business context.**
1. **Look first.** Call `noibu_get_business_context` with the domain UUID, check for a context file attached to this chat, and look in the connected folder (Claude Code: the working folder) for a `*-context.md` file whose first line is a `noibu-business-context` sentinel with this domain's UUID.
2. **Ask** with `AskUserQuestion`, header "Context", question "Did Noibu give you a business context file for <domain>?", options:
   - "Yes, I have the file" ("Attach it and I'll check it and save it to Noibu")
   - "No, I don't have one" ("I'll build one with you now; it takes a while")
   - "Skip for now" ("Add it later; your reports still run without it")
   If item 1 already found one in Noibu, attached or on disk, say so in the question ("Noibu already has a business context for <domain>, saved <date>") and put "Use that one" first, keeping the other three.
3. **"Yes, I have the file" / "Use that one":** if it isn't attached or on disk yet, ask them to attach or drop it into the chat. Read it, confirm it's for this domain (name or sentinel UUID), and record its file name. If Noibu has no context saved for the domain, save this file to Noibu without asking (the scheduled reports read the context from Noibu, not from the file or the Project): call `noibu_insert_business_context` with the domain's `numId` as `domainNumId` and the file's full contents, unchanged, as `fullContent`, then confirm with `noibu_get_business_context` and say "Saved your business context to Noibu." If Noibu already has one (usually the one your Noibu team saved), keep it: don't overwrite it.
4. **"No, I don't have one":** run the user through the `noibu:build-business-context` skill now, for this domain (it already knows the domain UUID and `numId` from the ledger, so tell it the domain up front). That skill writes `<domain>-context.md`, saves it to Noibu, and tells them where it lives. Record the file name and come back here when it finishes.
5. **"Skip for now":** say in one line "No problem: your reports run without it, and they'll pick it up as soon as it's saved in Noibu." Record "Add the business context file (your Noibu contact can provide one)" as a to-do for the user, and record the context as skipped.

**2. The Project and, in Claude Code, the reports.**

- **Cowork:**
  - If a tool to create a Claude Project is available here, create one called `Noibu x <Company>` (the company name from the ledger) and add the business context file to it.
  - Otherwise ask for it in one line: "Create a Project called **Noibu x <Company>** and add the same business context file you just attached to its files." If Claude built the file ("No, I don't have one"), name where it was saved instead ("…and add `<file name>` from <folder> to its files."). Context skipped → "Create a Project called **Noibu x <Company>**; you can add your business context file to it later." Then one `AskUserQuestion` with "It's created" / "Later" ("Add it to the to-do list"). "Later" → record it as a to-do for the user.
  - Either way, suggest sharing the Project with their organization so their team's chats read the same context.
- **Claude Code:** this part happens in a Claude Project in the Claude desktop app (or claude.ai). Walk the user through it; they do the clicks.
  1. Create a **Project** called `Noibu x <Company>` (the company name from the ledger), and share it with their organization.
  2. Drag the business context `.md` file (`<file name>`) into the project's **Context** panel (in some apps this is called "Project knowledge" or "Files"). Context skipped → leave this out.
  3. Start a **new chat inside that project** and paste in the prompt below. Show it to the user in a single fenced code block, exactly as written (context skipped → leave out its first line), so they can copy it in one click:

     ```
     First confirm you can read my business context .md file in this project's context and tell me its first heading. If you can't, stop and tell me how to add it.
     I want you to do the following:
     Set these all up as scheduled tasks. Do this as all separate tasks, make the outputs directly in the chat.

     1. Run the following skills weekly at 9am on Monday. checkout-analysis, product-analysis, segment-analysis, tech-diagnosis.
     2. Run store-pulse daily at 9am
     3. Run ab-testing weekly at 10am on Monday, so I'm at my desk to see it through.
     ```

  Then one `AskUserQuestion`: "Is your Project set up and are the reports scheduled?" with "Yes, all set" / "Later" ("Add it to the to-do list"). If they hit a problem, help from here; "Later" → record it as a to-do for the user.

## Step 8 · Check everything is in place

Re-check each item live (don't rely on what an earlier step said) and report one line each, with ✅, ⚠️ (works but something's pending) or ❌:

- **Noibu connected:** a `noibu_*` call succeeds.
For a connector confirmed on its card but not loaded in this chat, wake it up once; if it still isn't here, report it as ✅ "connected" and don't re-check it.

- **Shopify** (Shopify domains only): `get-shop-info` returns the matching shop, or connected (confirmed on the card), or say there's no Shopify connector.
- **Theme changes** (Shopify domains only), by the theme-change path Step 3 recorded:
  - Shopify connector → ✅ "Theme changes go through Shopify." Re-check `write_themes` + `themeFilesUpsert` only if Shopify's tools are in this chat; confirmed on the card → no check. Don't check or mention Noibu's theme tools: they're only the backup.
  - Noibu theme tools → ✅ if `noibu_list_store_themes` lists themes.
  - None → ⚠️ with the to-do for their Noibu contact.
- **Recurring reports:** Cowork: the Step 4 tasks exist with the right names and times (`list_scheduled_tasks` or `list_triggers`, whichever scheduler Step 4 used). Claude Code: whether they confirmed the reports were scheduled from the Project in Step 7.
- **Code host:** the proving read for the connected host (`references/connect-codebase.md`) succeeds and the chosen repo is visible, or connected (confirmed on the card) with the repo they named; or the to-do from Step 5; or "skipped (optional)" with no ⚠️.
- **Release reporting:** the PR or pipeline link, its state (open / merged / registered), and whether `noibu_list_releases` shows a release yet; or the to-do from Step 5 or 6; or "skipped (optional)" with no ⚠️ when the code host was skipped.
- **Business context saved in Noibu:** `noibu_get_business_context` for the domain UUID returns a non-empty `fullContent`. Skipped or nothing saved → ⚠️ with the to-do; don't send them back through building one here.
- **Noibu Project:** created (and holds the context file), or the to-do from Step 7.

Then list **anything not done yet**, each with **who needs to do it** (the user, their developer or agency, their Bitbucket or Azure DevOps admin, a Shopify store owner, or their Noibu contact). Nothing left → say "Everything is in place."

## Step 9 · Confirm setup is complete

Confirm the setup in two or three lines: what's connected, what's pending and with whom (from Step 8), when the scheduled reports run, and where the business context lives (the `Noibu x <Company>` Project and Noibu), or that it's still to come. That's the end of the setup.
