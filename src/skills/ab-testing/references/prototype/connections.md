# Connections and the source tier (prep step 2)

The best prototype is built from the merchant's own code, so before building, the skill checks
what is connected and asks the person to connect what is missing. **This check is mandatory:**
`build_prototype.py` refuses to build until `state.json` holds its result (section 4). Run it
once per chat: the result goes into the environment profile (the same keys the build's environment check uses), so a later
prototype or build reuses it and the build skips what is already recorded.

## 1. Detect (silently, nothing in the chat)

In one message, `ToolSearch` for the tools below, then one read per connection in the next:

- **Platform:** the code tree once a repo is found, else Stage 0's `siteType`, else `read_home.platform`
  (the order the build uses; no other file is needed for it). "Shopify" here means a Shopify Online Store theme; a
  headless Shopify store (Hydrogen and similar) counts as not Shopify for the tiers.
- **Shopify connection** (Shopify stores only): **the Shopify connector** (`mcp__Shopify__*`):
  `get-shop-info` matches the domain and a theme read works (`references/shopify-connector.md`
  sections 1 and 2). Nothing else counts as connected: when the connector is missing, the person
  is asked (section 3), whatever else can read the theme.
- **Noibu theme tools** (a backup read path, not a connection): `noibu_list_store_themes` lists a
  theme with role `main` and one `noibu_read_theme_file` on it succeeds. Record it; it is used
  only when the person declines the Shopify connector (tier 2 from the live theme instead of
  screenshots). Read-only: never the write, edit or theme-change tools.
- **Codebase:** found the way the build finds it (a repo URL the person gave, a connected
  local folder, a "Variation code" link in a Noibu draft, then a search on each reachable git
  host for the store's name, domain and `NoibuFeatureFlag`; one read to confirm access; classify
  the host). Search everything the account can reach (its organizations' repos included), never
  only the repos the signed-in account owns: a store's repo usually belongs to an organization,
  so a list of "my repos" that comes back without it proves nothing. Connected means a repo was
  found **and** read. Any host counts (GitHub, GitLab, Bitbucket, Azure DevOps, others), through
  its connector, its CLI, or a local clone. A host that is connected but where no repo for this
  store was found counts as not connected: ask for the repo's link (section 3), never fall back
  to screenshots silently.
- **Is the Shopify theme kept in git?** (Shopify with no codebase connected.) Signals that it is:
  the live theme's name looks like a branch (`<repo>/<branch>`, Shopify's GitHub integration
  names themes that way), the theme files include `.github/` or `shopify.theme.toml`, a Noibu
  draft links a pull request, or the person mentioned a repo or developer workflow. None of these
  → probably not in git; ask (section 3) rather than assume.

## 2. Pick the tier

| Store | Shopify connection | Codebase | Tier |
|---|---|---|---|
| Not Shopify | n/a | connected | **1** (ideal): build from the codebase |
| Not Shopify | n/a | not connected | 3: screenshots and the browser, after asking (section 3) |
| Shopify | connected | connected | **1** (ideal): build from the codebase, cross-checked against the live theme |
| Shopify | connected | not connected, theme not in git | **2**: build from the live theme files |
| Shopify | connected | not connected, theme in git (or unknown) | ask (section 3); 2 if they don't connect |
| Shopify | not connected | connected | ask for the Shopify connector; build from the codebase (tier 1 without the live cross-check) if they don't connect |
| Shopify | not connected | not connected | ask for both; if they connect neither: tier 2 through the Noibu theme tools when those read the theme, else 3 |

Record `prototypeSource` (`tier1-codebase`, `tier2-live-theme`, `tier3-screenshots`) and what was
connected in the environment profile and in `state.json` (`builtFrom`).

## 3. Ask for what is missing (once per chat)

Only when the tier is below 1, or the Shopify theme's git status is unknown. One short message
plus one `AskUserQuestion`. The message names what is missing in plain words and why it helps:

> To build the prototype from your real code, I need <the link to your code repository / your Shopify store / both>. Without it I'll build it from screenshots of your live page, which looks right but doesn't use your code.

Questions, by case (one of them, never several):

- **Codebase missing (any store; also when a git host is connected but no repo for this store was found):** header `Your code`, question `What's the link to <domain>'s code repository?`, options `Paste my repo link (Recommended)` ("Paste the link under Other, or send it as your next message. I'll use your code to build the prototype, so it matches your site exactly.") and `Use screenshots for now` ("I'll build it from screenshots of your live page. You can share your repo later."). Never ask which host the code is on: the link says it.
- **Shopify connected, no codebase, git status unknown:** header `Your theme`, question `Is your theme's code kept in a git repository (GitHub, GitLab, Bitbucket, Azure DevOps)?`, options `Yes, connect it (Recommended)` and `No, we edit the theme in Shopify` ("I'll build the prototype from your live theme."). The second answer is tier 2 and is never asked again.
- **Shopify connection missing:** header `Your store`, question `Connect your Shopify store so the prototype matches your live theme?`, options `Connect Shopify (Recommended)` and `Continue without it`.
- **Both missing on Shopify:** header `Your code`, question `Connect your Shopify store and your code so the prototype matches your real pages?`, options `Connect both (Recommended)`, `Connect Shopify only` ("Fine if your theme isn't kept in git."), `Use screenshots for now`.

An answer that connects code without giving a link (`Yes, connect it`, `Connect both`) is followed by the repo-link step below.

On a repo link or a connect answer (connectors are offered as cards, never as written setup steps):

1. **Repo link:** when the option was picked with no link, reply exactly "Paste the link to your
   repository." and wait. Classify the host from the link (`references/git-hosts.md`, "Classify
   the host"), then:
   - **That host's connector is connected** (its tools are present and its proving read works):
     read the repo at the link once. It reads → connected. The read is refused → say in one line
     that this account can't open that repo, and ask once whether to connect an account that can
     or use screenshots.
   - **That host's connector is not connected:** `SearchMcpRegistry` with the host's keyword
     (`references/git-hosts.md`, "Connector per host") and `SuggestConnectors` for it, and for no
     other host. Once the person says "connected", read the repo at the link.
   - **The host has no connector** (GitLab, Azure DevOps): say so in one line and offer the other
     ways the skill can read the code (the host's CLI, already signed in, or a local clone the
     person points to).

   Record the link in the environment profile, so the build never asks for it again.
2. **Shopify:** `SearchMcpRegistry` with "shopify" and `SuggestConnectors`.
3. One line with the cards: say "connected" once it's set up, or "skip".

Then re-run section 1 and pick the tier again. "Skip", a decline, or no reply after the cards:
continue on the best tier available, say which in one clause ("I'll build this one from
screenshots."), and do not ask again in this chat (record `connectionsAsked: true`). A person who
connects something later in the chat gets the better tier on the next prototype or rebuild.

Never ask the person to paste a token or type credentials. Unattended runs never reach this
(prototypes are attended only).

## 4. Record the result (the build gate)

Write it into `prototype/<key>/state.json` before the capture, even when nothing was asked:

```json
"connections": {"checkedAt": "…", "platform": "shopify", "shopifyConnector": false,
                "noibuThemeTools": true, "codebase": {"host": "github", "repo": "owner/name"} | null,
                "themeInGit": "yes | no | unknown", "asked": true, "declined": ["shopify"],
                "tier": "tier1-codebase | tier2-live-theme | tier3-screenshots"}
```

`build_prototype.py` stops with "run the connection check first" when `connections` is missing.
A later prototype in the same chat copies the block from the first one's `state.json` (and never
asks again).
