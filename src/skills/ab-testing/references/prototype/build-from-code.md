# Building the page from the merchant's code (tiers 1 and 2)

Read this when prep step 2 chose tier 1 (the codebase) or tier 2 (the Shopify live theme)
(`connections.md`). The capture (`capture.md`) has already run: its slices are the reference,
and any block that fails here falls back to its slice, so the merchant never sees a broken block.

Sources by tier:
- **Tier 1, Shopify:** the theme in the repo (it is what the pull request will change),
  cross-checked against the live theme files when the Shopify connection is there.
- **Tier 1, any other stack** (BigCommerce Stencil or Catalyst, Magento, SFCC, headless React or
  Next.js, custom): the templates and components in the repo that render the surface, and the
  stylesheets they load. Where markup is assembled in the browser (client-rendered components),
  compose it from the component's JSX/template plus the values the capture read; blocks that
  can't be reproduced simply fail the fidelity check and fall back to their screenshots.
- **Tier 2:** the live Shopify theme files (`noibu_search_theme_files` / `noibu_read_theme_file`,
  or the Shopify connector's theme reads).

Time budget: about five minutes. When it runs over, stop and ship what passed, with the
remaining blocks as images.

## 1. Locate

From each block's `selector`, custom element names, class names and visible text in
`capture.json`, find the files behind it. Shopify: `templates/<surface>.json`, its sections,
blocks and snippets, and the CSS assets (`assets/*.css`, section `{% stylesheet %}` blocks).
Other stacks: the page template or route component for the surface, the components it renders,
and their stylesheets (CSS, SCSS output, CSS modules, utility classes resolved to their rules).

- Repo: the git host's code search, or `git grep` in a local clone.
- Live theme: `noibu_search_theme_files` and `noibu_read_theme_file` on the theme with role `main`
  (read-only; never the write, edit or theme-change tools).

Record in `context.json` `codeRefs[]` entries
`{kind: "native-component" | "insertion-point" | "styles" | "template", path, symbol, purpose, lines}`,
and the **base**: repo, branch and commit SHA (or theme id and role) and the time read. When both
the repo and the live theme are readable, compare the located files: a difference goes into the
caveats ("The repo's main branch differs from the live theme in <file>").

A dormant native component with the same purpose (the Noibu Shop theme ships
`<sticky-add-to-cart>`, hidden, `data-stuck="false"`) is a `native-component` codeRef; pre-fill the
seed from its real settings and set `implementation: "native"`.

## 2. Compose

Write `built/<blockId>.html` per block: static HTML from the real markup, with template logic
(Liquid, Handlebars, JSX, ISML, PHTML) resolved by hand using the values the capture read from the live page (title, price, images,
copy, option labels). Rules:

- No theme JavaScript, no tracking, no consent or chat widgets, no forms that post anywhere.
  The add-to-cart button keeps `data-role="atc"` and its label, so the prototype's own scripts
  drive it.
- Copy only text, prices and images that are on the live page, and only what the template needs.
- Images as data URIs, width at most 2 x the viewport (re-encode from the slices when the asset
  can't be read).
- Fonts as data URIs only when the files are readable and small; otherwise map to the nearest
  web-safe family and note it in the caveats.

Then the CSS: put the theme's stylesheets the blocks use into one file and prune it:
`python <skill-dir>/scripts/prototype/prune_css.py prototype/<key> <css files…>` (dependency-free),
or `node <skill-dir>/scripts/prototype/prune_css.mjs prototype/<key> <width> <height>` when
Playwright is available (needs `built/page.html`, the blocks composed into one page that links
the CSS). Either writes `built/styles.css`; `build_prototype.py` scopes it to the code-built
blocks so it can never style the console page around the phone.

## 3. Check against the screenshots

Render each built block at the capture's viewport and save a screenshot as
`built/shots/<blockId>.jpg`: open `built/page.html` in the same browser and viewport the capture
used (a `file://` or local preview the browser can open), and shoot each block the same way
`capture.md` shoots the live page. Then:

`python <skill-dir>/scripts/prototype/fidelity_diff.py prototype/<key>` (default threshold 4%)

It sets `render: "code"` on passing blocks and `"image"` on failing ones, and prints the failing
blocks. Give each failing block up to two repair passes (adjust markup or CSS, re-shoot, re-run),
then leave it as an image.

## 4. Check against what is live

If fewer than 80% of blocks pass, the code may not match the live store (an unmerged branch, or a
theme published from somewhere else). Say so in one line and ask once (`AskUserQuestion`):
`Use screenshots for those blocks (Recommended)` or `Read the live theme instead` (only when the
Noibu theme tools can read it). `capture.json` records `liveMatchesRepo` (the pass rate).

## 5. Stamp it

`context.json` `builtFrom`: `Built from <repo>@<sha7> on <date> and checked against screenshots of the live page.`
(for the live theme: `Built from the live theme "<name>" on <date> …`). Put the same line in the
`captureLine`. `state.json` `builtFrom: "code"`.

The design spec stays the editing surface: the variation's components are drawn by the prototype
on top of the built page. The theme files are never edited during the loop; Stage 2 derives the
real patch from the confirmed spec and `codeRefs` (`references/build/prototype-to-code.md`).
