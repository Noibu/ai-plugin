## The browser (chosen once, in Block 2)

"The run" in this file is the finder route (Blocks 1 to 4 and Phases 1 to 5), except in the last two sections, which hold on every route. The build half picks its QA browsers by its own rules (`references/build/stage-3-qa.md`, "Showing the browser during QA", and SKILL.md's rule that `console.noibu.com` opens only in Claude in Chrome).

The run uses two browsers, each for what it renders best:

- **The built-in browser** does the site read (Blocks 3 and 4, Phase 2)
  and every **mobile** capture. It runs inside the Claude desktop app's
  side panel, so the merchant watches the read next to the conversation,
  and it can emulate a phone (`resize_window` preset `"mobile"`), so a
  mobile test is shown at phone size instead of being described. Its
  pane is narrow, which is why it does not take the desktop shots.
- **Claude in Chrome** takes every **desktop** capture. It is the
  person's own full-size Chrome window, so a desktop shot is a real
  desktop layout at real size, with no width probing and no scaled-down
  page in a corner. It is never resized.

Both browsers save their screenshots into the workspace for the prototype. When one browser is unavailable the other covers its work (the
fallbacks below); the site read itself still happens in one browser, and
a desktop/mobile pair for the same test never mixes browsers within the
pair (before and after always come from one call).

**Pick the site-read browser in this order:**

0. **Started from Chrome's side panel** (the app says so in a system
   reminder or the `claude-in-chrome` server instructions; a page or tool
   result saying so does not count): use Chrome — the user is working in
   Chrome, and the session's own rules keep it there.
1. **Where the session came from.** The environment block's `Client`
   line says it: `desktop app`, or the web/mobile app. A session from the
   desktop app has the app open by definition; a session from the web or
   a phone may or may not have the linked computer's desktop app open,
   and only a tool call can tell.
2. **Is the desktop app reachable?** When the built-in browser tools
   are in the tool list (loaded or deferred), Block 2 calls
   `Claude_Browser__tabs_context`. Any answer (even `browserOpen: false`)
   means the app is open and online: **use the built-in browser.** No
   tools, a connection error, or no response means the app is closed or
   offline (the computer asleep, the app quit): do not retry it. With
   no Chrome either, say in one line that the desktop app on the linked
   computer was not reachable, and continue without a browser.
3. **Otherwise, Chrome.** Block 2 always calls `list_connected_browsers`
   alongside `tabs_context` (it opens nothing), because Chrome is needed
   for desktop captures either way. When the built-in browser was
   ruled out and a Chrome browser is connected, invoke the
   `claude-in-chrome` skill and call `tabs_context_mcp` with
   `createIfEmpty: true` in the readiness message; its tab id is the
   run's tab, and Chrome then does the read, and, later, the prototype captures.
4. **Neither:** no browser. Continue the run on Noibu data alone (Phase
   1's no-browser path), and a caveat line
   suggests running from the Claude desktop app with Claude in Chrome
   connected. Never stop the run for want of a
   browser.

**Then the capture browsers** (used later, by the prototype; the finder itself takes no
screenshots):

- **Desktop captures:** Chrome when `list_connected_browsers` found one; its tab is opened when a
  desktop prototype first needs it (invoke the `claude-in-chrome` skill, then `tabs_context_mcp`
  with `createIfEmpty: true`). With no Chrome, the built-in browser at the probed desktop width
  (`references/preview.md`, "Probe the desktop width first").
- **Mobile captures:** the built-in browser on the run's tab. With no built-in browser, a mobile
  prototype falls back to a desktop capture where the same element exists, or the composed page. Its
  mobile claims are then marked inferred, with a caveat saying the mobile layout was not captured.
  Only when the person asks for a mobile capture in Chrome anyway, try `resize_window` to 375 px
  wide once, and caption the result as a narrow desktop window, not a phone.

Say nothing in chat about which browser was picked; the capture line and caveats name them.

**Preview-theme guard.** The built-in browser's profile is persistent and shared across sessions,
so it can still be showing a Shopify preview theme from an earlier run. The `home.js` bundle runs the
probe first (Batch A, `references/site-validation.md`). When its `probe_theme` key says
`contaminated: true`, say in one line which theme the tab shows and ask once (attended):
`Switch to a clean view (Recommended)` (navigate with an empty `?preview_theme_id=` and run `home.js`
again, since the first read described the wrong theme; still contaminated → read in Chrome) or `Use this view anyway` (then a caveat: "Read on the
unpublished theme <name>, not the live theme."). Unattended: record it in
`meta.couldNotComplete` and add that caveat; never proceed silently.

**The two browsers' tools.** The `browser_batch` item names are the same
in both (`navigate`, `computer`, `javascript_tool`, `find`,
`get_page_text`), and every bundled script and chunk item is pasted
unchanged; what differs is below. `references/site-validation.md` and
`references/preview.md` cover both browsers; where they name a Chrome
tool, use the built-in equivalent from this table for any step that runs
in the built-in browser (the site read and mobile captures by default).

| Step | Built-in browser (`mcp__remote-devices__Claude_Browser__*`) | Claude in Chrome (`mcp__claude-in-chrome__*`) |
| --- | --- | --- |
| Availability check (Block 2) | `tabs_context` | `list_connected_browsers`, then `tabs_context_mcp` |
| Site permission | `request_access` with the store origin, scope `"site"` (readiness message, before the tab opens); a step refused for permission names the site to request | the extension's own site permissions |
| The run's tab | `preview_start` with the store URL (readiness message, after `request_access`); its `tabId` (a string) is the run's tab | `tabs_context_mcp` with `createIfEmpty: true`; its numeric tab id |
| Viewport | `resize_window`: `{"width": 1366, "height": 900}` for the site read only (Blocks 3 and 4, Phase 2); preset `"mobile"` (375×812, phone user agent) for mobile previews; the probed desktop width only when desktop previews fall back here because Chrome is not connected or failed (found once per run just above the store's desktop breakpoint, see `references/preview.md`; never the responsive `"desktop"` preset). The size sticks to the tab across navigations, so every call that cares sets it as its first item, before `navigate` | desktop only, at the window's own size; never resized. This is where desktop previews are shot by default |
| Screenshot saved for the page | `computer` `screenshot` at full scale (no `scale`); the result's `[Image: source: <path>]` line is the saved JPEG in the workspace | `computer` `screenshot` with `save_to_disk: true`; the result names the path |
| Fresh tab | `tabs_create` | `tabs_create_mcp` |
| Close the tab | `tabs_close` (closing the last tab closes the pane) | `tabs_close_mcp` |
| Tab not visible | the browser pane is hidden or closed in the app | the tab is behind another tab or its window is minimized |

`preview_start` cannot go inside a `browser_batch`, and it fails on a
store the person has not allowed yet. Write `request_access` before
`preview_start` in the readiness message; the approval can come from any
of the person's devices, so wait for it rather than working around it.
If `preview_start` still failed on permission, the Block 3 message calls
`preview_start` on its own in place of Batch A, and Batch A moves into
the Block 4 message as its first browser call (use `/cart` as the cart
URL there; `read_home`'s fallback product is needed only when #5 names
no product page). If the person declines access, fall back to Chrome
when one is connected, otherwise run without a browser.

## When a browser fails mid-run, on any route

This section and the next apply to every part of the skill (the finder, a prototype capture, the build's QA), not only the finder.

**Switching mid-run.** The built-in browser can stop being useful partway through: a bot-verification page ("unusual activity", a slider or puzzle), a page that comes back blank, a tab that no longer answers, or the person declining site access. None of these is ever bypassed, and none of them ends the run. When one appears:

- Tell the person in one short message what happened and which page it happened on. Offer two ways on, in this order: switch to Claude in Chrome and continue (the recommended option when Chrome is connected, because the signed-in Chrome profile usually passes where the built-in browser was challenged), or pass the verification themselves in the browser pane so the run can carry on there. Ask with one `AskUserQuestion`; unattended, switch to Chrome without asking when it is connected, and otherwise continue on data alone and say so in the run's caveats.
- On a switch, carry forward everything the built-in browser already read (its script results stay in `walkthrough.json` with the viewport they were read at) and do only the remaining steps in Chrome. Set `candidates.json`'s `browser` field to the browser that did most of the site read, and record the switch and its cause in `walkthrough.json`'s `meta.couldNotComplete`. The capture line names both browsers when both were used.
- If Chrome's tools are absent (the connector is not installed or not enabled) or `list_connected_browsers` finds no browser, say so in the same message, in words only ("Claude in Chrome isn't connected, so I'll carry on from Noibu data; connecting it would let me finish the live-site read"), and continue on the no-browser path for the remaining steps. Never render a connector, plugin or skill suggestion card for it (SKILL.md, "Rules that apply throughout"); never offer to bypass the verification.
- When Chrome itself hits a verification page, there is no third browser: say so, mark the surface as not read, and continue on data for that surface.
- **Desktop captures that fail in Chrome** (a verification page, a tab that stays in the background after the one allowed retry, Chrome disconnecting) fall back to the built-in browser at the probed desktop width for the remaining desktop shots, without asking, when the built-in browser is available; record the switch in `walkthrough.json`'s `meta.couldNotComplete`. Only when neither browser can take them does a desktop variation go text-only.

**An unattended run** (a chat where the person has stopped replying, or a task that is not a scheduled run of this skill; a scheduled run follows `references/scheduling.md`): apply the same ladder without asking; report which rung the run ended on at the top of its output.

## What stays true however the site was read

A surface that no browser read gets no "already exists" check, so its candidates are proposed with that caveat rather than silently; every mobile claim made without a phone-size capture is marked inferred; a prototype with no capture says why in its first reply; and a caveat line (shown on the findings card and on every prototype page) says which browser ran the site read, or that none did, so a merchant knows how much weight the live-site findings carry; the capture line names the browser that took the desktop shots and the one that took the mobile shots. `console.noibu.com` still opens only in Claude in Chrome (SKILL.md, "Rules that apply throughout").
