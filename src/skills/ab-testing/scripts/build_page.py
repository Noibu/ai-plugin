#!/usr/bin/env python3
"""Build the in-chat cards and the candidates.json handoff from a page.json.

There is no per-test report page in this version of the skill: a test is seen in depth in its
interactive prototype (scripts/prototype/build_prototype.py), and every decision is a button on a
chat card. All card HTML comes from this script; the run never hand-writes a card.

Usage:
  python build_page.py page.json
      writes candidates.json, findings-card.html and drafts-table.md next to page.json
  python build_page.py page.json draft <rank> <draft id> <flag key> <created|existing>
      writes draft-card-<rank>.html: the test's card once it is a draft in Noibu

findings-card.html (references/findings-card.md) has one block per ranked test under "New
opportunities": "What to change", "Why this test", then the buttons Preview test and create
prototype (always), Create A/B test in Noibu, Implement full A/B test. One muted "Also seen,
outside this goal" line follows when `outsideGoal` has entries, and one "Notes" line for `caveats`.

drafts-table.md is the "Already drafted in Noibu" section, written only when page.json `drafts`
has entries: a markdown table, one row per draft (its console link, what the variation changes,
why), then one line saying how to ask for a draft. It has no buttons. It is not sent with the card:
the build prints the text that ends the finder's turn, whose second line says how many drafts
there are and how to ask for them, and the table is sent only when the person asks. With drafts
but no ranked tests there is no card: findings-card.html is not written, the two muted lines go
under the table, and the table is the turn's text.

Every button calls sendPrompt() with text worded the way the person would say it (no file or field
names). Titles have "#" stripped.

findings-card.html is one <style> block, the card's data once as JSON, and one script that draws
the card from it, so it must reach show_widget whole and unedited. The other cards are plain HTML.
No other file's wording is hand-written either: drafts-table.md is sent as it is.

candidates.json (references/handoffs/candidates.md) is derived, never hand-written: page.json's
tests + drafts + run block + walkthrough.json beside page.json, plus each test's confirmed design
(page.json tests[].design, written on confirm) copied into variations[1].design. Rebuild after any
page.json change; never edit candidates.json directly, because every build rewrites it.

page.json shape (all strings plain text; the script escapes them):
{
  "run": {"window": {...}, "readiness": {...}, "market": {...}, "siblings": [], "companyId": 0,
          "platform": "shopify", "testingTools": [], "existingTests": [], "killed": [{"idea": "...", "reason": "..."}]},
  "domain": "www.store.com", "domainId": "uuid", "server": "noibu",
  "route": "find" | "requested",
  "goal": "Increase add to cart rate", "successMetricLabel": "Add to cart rate",
  "dataLine": "...", "captureLine": "...", "caveats": ["..."],
  "tests": [{
    "title": "...", "surface": "/products/x", "variationName": "...", "what": "...", "why": "...",
    "origin": "finder" | "user",
    "prototypeComponent": "sticky-bar" | "custom",     # a hint for the prototype's first design
    "setup": {"title", "hypothesis", "successMetric", "secondaryMetrics", "targeting", "variations"},
    "metricVolume": "...", "overlap": null, "devNotes": "...", "fixFirst": null,
    "createInput": {...exact noibu_create_ab_test arguments minus domainId and rationale...},
    "draftId": null, "flagKey": null,             # set once created (Create click or Stage 2a)
    "prototypeUrl": null, "design": null,          # set by the prototype loop (README.md)
    "handoff": {"surfaceTemplate", "evidence": [{claim, numbers, source, correlational}], "selectors", "consoleFollowUps"}
  }],
  "drafts": [{"draftId": "1234", "flagKey": "...", "title": "...", "what": "...", "why": null | "...",
              "successMetric": "...", "surface": "/products/x", "matchedCandidate": "title" | null,
              "prototypeUrl": null, "design": null}],
  "outsideGoal": ["one line", ...]
}
"""
import html
import json
import re
import sys
from urllib.parse import quote
from datetime import datetime, timezone
from pathlib import Path

SLASH_COMMAND = "ab-testing-v2"  # the slash command the implement buttons start the build with

L_PREVIEW = "Preview test and create prototype"
L_CREATE = "Create A/B test in Noibu"
L_IMPLEMENT = "Implement full A/B test"


def esc(s):
    return html.escape("" if s is None else str(s), quote=True)


def _label(s: str) -> str:
    return "" if s is None else str(s).replace("#", "")


def _stitle(t: dict) -> str:
    return _label((t.get("setup") or {}).get("title") or t.get("title"))


# --- the texts the buttons send (they read as the person's own words) ---

def prototype_prompt(page: dict, rank: int, n: int, title: str) -> str:
    return (f'Preview test {rank} of {n}, "{_label(title)}", from the A/B test recommendations for '
            f"{page['domain']} and create an interactive prototype.")


def create_prompt(page: dict, rank: int, n: int, title: str) -> str:
    return f'Create test {rank} of {n}, "{_label(title)}", in Noibu from the A/B test recommendations for {page["domain"]}.'


def implement_prompt(page: dict, rank: int, n: int, title: str, draft_id: str | None = None) -> str:
    s = (f'/{SLASH_COMMAND} Implement test {rank} of {n}, "{_label(title)}", end to end from the A/B test '
         f"recommendations for {page['domain']}.")
    return s + (f" It's already in Noibu as A/B test {draft_id}." if draft_id else "")


# --- card chrome (show_widget host variables) ---

CARD_BTN = ('padding:6px 14px;font-size:13px;font-weight:500;color:var(--color-text-primary);'
            'background:var(--color-background-secondary);border:0.5px solid var(--color-border-tertiary);'
            'border-radius:6px;cursor:pointer;')
CARD_BTN_PRIMARY = ('padding:6px 14px;font-size:13px;font-weight:500;color:var(--color-background-primary);'
                    'background:var(--color-text-primary);border:0.5px solid var(--color-text-primary);'
                    'border-radius:6px;cursor:pointer;')
CARD_BOX = 'border:0.5px solid var(--color-border-tertiary);border-radius:var(--border-radius-lg);overflow:hidden;'
CARD_LABEL = ('font-size:11px;font-weight:500;color:var(--color-text-secondary);text-transform:uppercase;'
              'letter-spacing:0.06em;margin:0 0 4px;')
SECTION = ('font-size:12px;font-weight:500;color:var(--color-text-secondary);margin:8px 2px 0;'
           'text-transform:uppercase;letter-spacing:0.06em;')


def _onclick(prompt: str) -> str:
    return esc("sendPrompt(" + json.dumps(prompt) + ")")


def _buttons(buttons: list) -> str:
    """buttons: [(label, prompt, primary)], rendered in the given order."""
    return "".join(f'<button onclick="{_onclick(p)}" style="{CARD_BTN_PRIMARY if prim else CARD_BTN}">{esc(l)} ↗</button>'
                   for l, p, prim in buttons)


def _test_card(eyebrow: str, title: str, body: str, buttons: list, body_html: str | None = None,
               title_label: str | None = None, why: str | None = None) -> str:
    return (f'<div style="{CARD_BOX}">'
            '<div style="background:var(--color-background-secondary);padding:8px 20px;border-bottom:0.5px solid var(--color-border-tertiary);">'
            f'<span style="font-size:12px;font-weight:500;color:var(--color-text-secondary);text-transform:uppercase;letter-spacing:0.06em;">{esc(eyebrow)}</span>'
            '</div>'
            '<div style="background:var(--color-background-primary);padding:16px 20px;">'
            + (f'<p style="{CARD_LABEL}">{esc(title_label)}</p>' if title_label else '')
            + f'<p style="font-size:15px;font-weight:500;margin:0 0 6px;color:var(--color-text-primary);">{esc(title)}</p>'
            + (f'<p style="font-size:14px;color:var(--color-text-secondary);line-height:1.6;margin:0 0 14px;">{body_html if body_html is not None else esc(body)}</p>' if (body or body_html) else '')
            + (f'<p style="{CARD_LABEL}">Why this test</p>'
               f'<p style="font-size:14px;color:var(--color-text-secondary);line-height:1.6;margin:0 0 14px;">{esc(why)}</p>' if why else '')
            + f'<div style="display:flex;flex-wrap:wrap;align-items:center;gap:10px;">{_buttons(buttons)}</div>'
            '</div></div>')


def _card_stack(heading: str, blocks: list) -> str:
    return (f'<h2 style="position:absolute;width:1px;height:1px;overflow:hidden;">{esc(heading)}</h2>\n'
            '<div style="display:flex;flex-direction:column;gap:12px;padding:4px;">\n'
            + "\n".join(blocks) + "\n</div>")


def console_url(page: dict, draft_id: str) -> str:
    return f"https://console.noibu.com/{page['domainId']}/ab-tests/{draft_id}"


def _draft_link(page: dict, draft_id: str) -> str:
    return (f'<a href="{esc(console_url(page, draft_id))}" target="_blank" rel="noopener" '
            f'style="color:var(--color-text-info, var(--text-accent));text-decoration:underline;">Draft {esc(draft_id)}</a>')


# --- the findings card: one <style> block, the data once, one script that draws it ---
#
# The script is a plain renderer: every string it shows or sends is in the data, which this file
# writes. A button's message is not stored per button. The prompt functions above are called once
# with the slots below in place of the title, domain, rank, count and draft id, and the script
# fills each test's values in. _fill() is the same substitution in Python, so build_card can check
# every filled message against the prompt function's own output before it relies on the template.

SLOTS = {"t": "{t}", "d": "{d}", "r": "{r}", "n": "{n}", "i": "{i}"}
_SLOT_RE = re.compile(r"\{([tdrni])\}")


def _fill(template: str, values: dict) -> str:
    return _SLOT_RE.sub(lambda m: str(values[m.group(1)]), template)  # one pass: values are never rescanned


def _new_buttons(page: dict, rank, n, st: str) -> list:
    return [(L_PREVIEW, prototype_prompt(page, rank, n, st), True),
            (L_CREATE, create_prompt(page, rank, n, st), False),
            (L_IMPLEMENT, implement_prompt(page, rank, n, st), False)]


def _drafted_buttons(page: dict, rank, n, st: str, draft_id) -> list:
    return [(L_PREVIEW, prototype_prompt(page, rank, n, st) + f" It's already in Noibu as A/B test {draft_id}.", True),
            (L_IMPLEMENT, implement_prompt(page, rank, n, st, draft_id), False)]


def _drafted_text(rank: int, flag_key: str | None, state: str) -> tuple:
    """(header, text after the draft link) of a ranked test that is already a draft in Noibu."""
    lead = "Created in Noibu" if state == "created" else "Draft in Noibu"
    rest = (f"{' · flag key ' + flag_key if flag_key else ''}. It serves no traffic until it's started, and its "
            "variation code has to be live first.")
    return f"{lead} · Test {rank}", rest


TEXT = 'font-size:14px;color:var(--color-text-secondary);line-height:1.6;margin:0 0 14px;'
NOTE = 'font-size:13px;color:var(--color-text-tertiary);line-height:1.5;'
FINDINGS_CSS = (
    '.nbv{position:absolute;width:1px;height:1px;overflow:hidden}'
    '.nbw{display:flex;flex-direction:column;gap:12px;padding:4px}'
    '.nbs,.nbe,.nbl{font-weight:500;color:var(--color-text-secondary);text-transform:uppercase;letter-spacing:0.06em}'
    '.nbs{font-size:12px;margin:8px 2px 0}'
    f'.nbc{{{CARD_BOX}}}'
    '.nbh{background:var(--color-background-secondary);padding:8px 20px;border-bottom:0.5px solid var(--color-border-tertiary)}'
    '.nbe{font-size:12px}'
    '.nbm{background:var(--color-background-primary);padding:16px 20px}'
    '.nbl{font-size:11px;margin:0 0 4px}'
    '.nbt{font-size:15px;font-weight:500;margin:0 0 6px;color:var(--color-text-primary)}'
    f'.nbx{{{TEXT}}}'
    '.nba{color:var(--color-text-info, var(--text-accent));text-decoration:underline}'
    '.nbr{display:flex;flex-wrap:wrap;align-items:center;gap:10px}'
    f'.nbb{{{CARD_BTN}}}'
    '.nbp{color:var(--color-background-primary);background:var(--color-text-primary);border:0.5px solid var(--color-text-primary)}'
    f'.nbo{{{NOTE}margin:4px 2px 0}}'
    '.nbn{margin:0 2px}'
).replace(";}", "}")

# D.B is the card top to bottom: a string is a section heading, an object is one test or draft
# (e header, t title, s the title its messages use when that differs, i draft id, b body text,
# y why, r rank, k its row of D.K, p its messages spelled out when a template can't give them).
# D.K rows are [label over the title, [[button label, message template, primary], ...]], or 0 when
# no block on this card uses the row.
FINDINGS_JS = (
    'R=document.getElementById("nbf");'
    'function e(t,c,x,p){var n=document.createElement(t);n.className="nb"+c;if(x!=null)n.textContent=x;p.appendChild(n);return n}'
    'D.B.forEach(function(b){'
    'if(typeof b=="string")return e("p","s",b,R);'
    'var k=D.K[b.k],c=e("div","c",null,R),m,x,a;'
    'e("span","e",b.e,e("div","h",null,c));'
    'm=e("div","m",null,c);'
    'if(k[0])e("p","l",k[0],m);'
    'e("p","t",b.t,m);'
    'if(b.i||b.b){x=e("p","x",null,m);'
    'if(b.i){a=e("a","a",D.a+b.i,x);a.href=D.u+b.i;a.target="_blank";a.rel="noopener"}'
    'if(b.b)x.appendChild(document.createTextNode(b.b))}'
    'if(b.y){e("p","l",D.y,m);e("p","x",b.y,m)}'
    'x=e("div","r",null,m);'
    'k[1].forEach(function(q,j){'
    'var s=b.p?b.p[j]:q[1].replace(/\\{([tdrni])\\}/g,function(_,v){return v=="t"?(b.s!=null?b.s:b.t):v=="d"?D.d:v=="n"?D.n:b[v]});'
    'e("button",q[2]?"b nbp":"b",q[0]+" \u2197",x).onclick=function(){sendPrompt(s)}})});'
    'if(D.o)e("p","o",D.o,R);'
    'if(D.c)e("p","o nbn",D.c,R)'
)


def _script_json(data) -> str:
    """JSON that is safe inside <script>: no "<" (so no "</script>" or "<!--") and no raw line separators."""
    return (json.dumps(data, ensure_ascii=False, separators=(",", ":"))
            .replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029"))


def _text(s) -> str:
    return "" if s is None else str(s)


def build_card(page: dict) -> str:
    """findings-card.html: New opportunities. The drafts are build_drafts_table's."""
    tests = page.get("tests") or []
    n = len(tests)
    domain = _text(page["domain"])
    slot_page = {"domain": SLOTS["d"]}
    kinds = [("What to change", _new_buttons(slot_page, SLOTS["r"], SLOTS["n"], SLOTS["t"])),
             (None, _drafted_buttons(slot_page, SLOTS["r"], SLOTS["n"], SLOTS["t"], SLOTS["i"]))]

    def block(kind: int, header: str, title, prompt_title: str, buttons: list, **fields) -> dict:
        b = {"k": kind, "e": header, "t": _text(title)}
        if prompt_title != b["t"]:
            b["s"] = prompt_title
        b.update({key: v if key == "r" else _text(v) for key, v in fields.items() if v not in (None, "")})
        values = {"t": prompt_title, "d": domain, "n": n, "r": b.get("r", ""), "i": b.get("i", "")}
        prompts = [p for _, p, _ in buttons]
        if prompts != [_fill(tpl, values) for _, tpl, _ in kinds[kind][1]]:
            b["p"] = prompts
        return b

    blocks = []
    if tests:
        blocks.append("New opportunities")
    for i, t in enumerate(tests, 1):
        st = _stitle(t)
        if t.get("draftId"):
            header, rest = _drafted_text(i, t.get("flagKey"), "existing")
            blocks.append(block(1, header, t["title"], st, _drafted_buttons(page, i, n, st, t["draftId"]),
                                r=i, i=t["draftId"], b=rest))
        else:
            blocks.append(block(0, f"Test {i}", t["title"], st, _new_buttons(page, i, n, st),
                                r=i, b=t.get("what"), y=t.get("why")))
    used = {b["k"] for b in blocks if isinstance(b, dict)}  # a row no block uses is left out
    data = {"d": domain, "n": n, "u": console_url(page, ""), "a": "Draft ", "y": "Why this test",
            "K": [[label, [[l, p, int(prim)] for l, p, prim in btns]] if k in used else 0
                  for k, (label, btns) in enumerate(kinds)], "B": blocks}
    outside, notes = _closing_lines(page)
    if outside:
        data["o"] = outside
    if notes:
        data["c"] = notes
    return (f"<style>{FINDINGS_CSS}</style>\n"
            f'<h2 class="nbv">{esc(f"A/B test opportunities for {domain}")}</h2>\n'
            '<div id="nbf" class="nbw"></div>\n'
            "<script>(function(){var D=" + _script_json(data) + "," + FINDINGS_JS + "})()</script>")


def _closing_lines(page: dict) -> tuple:
    """("Also seen, outside this goal: ..." or None, "Notes: ..." or None)."""
    return ("Also seen, outside this goal: " + "; ".join(page["outsideGoal"]) if page.get("outsideGoal") else None,
            "Notes: " + " ".join(page["caveats"][:4]) if page.get("caveats") else None)


# --- the drafts table: chat text, so markdown, and nothing in it is clickable but the links ---

def _md(s) -> str:
    """Plain text for a markdown table cell: nothing in it reads as markdown, HTML or a column break."""
    s = " ".join(_text(s).split()).replace("&", "&amp;")
    return re.sub(r"([\\`*_\[\]<>|~#])", r"\\\1", s)


def build_drafts_table(page: dict) -> str:
    """drafts-table.md, or "" when the page has no drafts."""
    drafts = page.get("drafts") or []
    if not drafts:
        return ""
    rows = []
    for d in drafts:
        title = _md(d["title"])
        change = f"**{title}**"
        if d.get("what"):
            change = f"**{title}{'' if title[-1:] in '.!?' else '.'}** {_md(d['what'])}"
        link = f"[Draft {_md(d['draftId'])}]({console_url(page, quote(_text(d['draftId']), safe=''))})"
        rows.append(f"| {link} | {change} | {_md(d.get('why'))} |")
    first = _md(drafts[0]["draftId"])
    out = ["**Already drafted in Noibu**", "",
           "| Draft | What to change | Why this test |", "|---|---|---|", *rows, "",
           f'To work on a draft, say "preview draft {first}" or "implement draft {first}".']
    if not page.get("tests"):  # no card to carry them
        out += [x for line in _closing_lines(page) if line for x in ("", _md(line))]
    return "\n".join(out) + "\n"


PICK_LINE = "Pick a test on the card above when you're ready."


def closing_text(page: dict) -> str:
    """What the finder's turn ends on after the card, or "" when drafts-table.md is that text."""
    n = len(page.get("drafts") or [])
    if not page.get("tests") and n:
        return ""
    if not n:
        return PICK_LINE
    count = "1 test is" if n == 1 else f"{n} tests are"
    return f'{PICK_LINE}\n\n{count} already drafted in Noibu. Say "show the drafts" to see {"it" if n == 1 else "them"}.'


def _draft_block(page: dict, rank: int, t: dict, draft_id: str, flag_key: str | None, state: str) -> str:
    header, rest = _drafted_text(rank, flag_key, state)
    btns = _drafted_buttons(page, rank, len(page.get("tests") or []), _stitle(t), draft_id)
    return _test_card(header, t["title"], "", btns, body_html=_draft_link(page, draft_id) + esc(rest))


def build_draft_card(page: dict, rank: int, draft_id: str, flag_key: str, state: str) -> str:
    t = page["tests"][rank - 1]
    return _card_stack(f"{t['title']} in Noibu", [_draft_block(page, rank, t, draft_id, flag_key, state)])


# --- candidates.json: the handoff, derived from page.json + walkthrough.json ---

SURFACE_SCRIPT = {"home": "read_home", "collection": "read_collection", "product": "read_pdp",
                  "cart": "read_cart", "checkout": "read_checkout_entry"}


def _surface_template(test: dict) -> str | None:
    h = test.get("handoff") or {}
    if h.get("surfaceTemplate"):
        return h["surfaceTemplate"]
    s = (test.get("surface") or "").lower()
    if s.startswith("/collections") or "/collections/" in s:
        return "collection"
    if "/products" in s:
        return "product"
    if s.startswith("/cart") or s == "/cart":
        return "cart"
    if "checkout" in s:
        return "checkout"
    if s.strip() in ("/", "") or s.startswith("/ "):
        return "home"
    return None


def _site_facts(wt: dict, template: str | None) -> list:
    rec = wt.get(SURFACE_SCRIPT.get(template or "", ""), {}) or {}
    facts = []
    keep = ["url", "title", "price", "inStock", "cta", "shippingReturnsCopy", "expressPayOnPdp", "widgets",
            "productCountText", "sort", "filters", "cards", "quickAdd", "merchandising",
            "announcementBar", "hero", "testingTools", "storefront", "sectionsBelowFold",
            "surface", "itemCount", "shippingMessages", "freeShippingProgress", "promoField",
            "shippingEstimator", "checkoutCta", "expressPay", "upsells", "notes"]
    for k in keep:
        if k in rec and rec[k] not in (None, [], {}, ""):
            facts.append({k: rec[k]})
    return facts


def candidates(page: dict, wt: dict) -> dict:
    run = page.get("run") or {}
    meta = wt.get("meta") or {}
    home = wt.get("read_home") or {}
    out = {
        "schema": "noibu.ab-candidates/1",
        "generatedAt": run.get("generatedAt") or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "domain": page["domain"],
        "domainId": page["domainId"],
        "route": page.get("route", "find"),
        "goal": page.get("goal"),
        "successMetricLabel": page.get("successMetricLabel"),
        "dataLine": page.get("dataLine"),
        "captureLine": page.get("captureLine"),
        "platform": run.get("platform") or home.get("platform"),
        "testingTools": run.get("testingTools") or home.get("testingTools") or [],
        "storefront": home.get("storefront"),
        "theme": (wt.get("probe_theme") or {}) or None,
        "surfaces": meta.get("surfaces"),
        "cartState": meta.get("cartState"),
        "couldNotComplete": meta.get("couldNotComplete") or [],
        "caveats": page.get("caveats", []),
        "tests": [],
        "drafts": page.get("drafts", []),
        "outsideGoal": page.get("outsideGoal", []),
        "killed": run.get("killed", []),
    }
    for k in ("companyId", "siblings", "window", "market", "readiness", "existingTests", "browser", "previewBrowsers", "prototype"):
        if k in run:
            out[k] = run[k]
    for i, t in enumerate(page.get("tests") or [], 1):
        h = t.get("handoff") or {}
        template = _surface_template(t)
        script = SURFACE_SCRIPT.get(template or "")
        rec = (wt.get(script) or {}) if script else {}
        selectors = dict(rec.get("selectors") or {})
        selectors.update(h.get("selectors") or {})
        variations = []
        for v in t["createInput"]["variations"]:
            item = dict(v)
            if not v.get("isControl"):
                item["devNotes"] = t.get("devNotes")
                item["selectors"] = selectors
                if t.get("design"):
                    item["design"] = t["design"]
            variations.append(item)
        out["tests"].append({
            "rank": i,
            "title": t["title"],
            "origin": t.get("origin", "finder"),
            "draftId": t.get("draftId"),
            "flagKey": t.get("flagKey"),
            "prototypeUrl": t.get("prototypeUrl"),
            "surface": t.get("surface"),
            "surfaceTemplate": template,
            "what": t.get("what"),
            "why": t.get("why"),
            "successMetric": t["createInput"]["successMetric"],
            "metricVolume": h.get("metricVolume") or t.get("metricVolume"),
            "evidence": h.get("evidence", []),
            "siteFacts": h.get("siteFacts") or _site_facts(wt, template),
            "variations": variations,
            "setup": t.get("setup"),
            "createInput": t["createInput"],
            "consoleFollowUps": h.get("consoleFollowUps", []),
            "overlap": t.get("overlap"),
            "fixFirst": t.get("fixFirst"),
        })
    return out


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    src = Path(sys.argv[1])
    page = json.loads(src.read_text())
    folder = src.parent
    mode = sys.argv[2] if len(sys.argv) > 2 else ""
    if mode == "draft":
        rank, draft_id, flag_key, state = int(sys.argv[3]), sys.argv[4], sys.argv[5], sys.argv[6]
        if state not in ("created", "existing"):
            sys.exit("state must be 'created' or 'existing'")
        if not 1 <= rank <= len(page["tests"]):
            sys.exit(f"rank {rank} is not a test on this page (1 to {len(page['tests'])})")
        path = folder / f"draft-card-{rank}.html"
        path.write_text(build_draft_card(page, rank, draft_id, flag_key, state))
        print(f"wrote {path}\nconsole {console_url(page, draft_id)}")
        sys.exit(0)
    wt_path = folder / "walkthrough.json"
    wt = json.loads(wt_path.read_text()) if wt_path.exists() else {}
    cand_path = folder / "candidates.json"
    cand_path.write_text(json.dumps(candidates(page, wt), indent=2, ensure_ascii=False))
    # A file from an earlier build that this page no longer has must not be left to be sent.
    wrote = [cand_path]
    table = build_drafts_table(page)
    for path, text in ((folder / "findings-card.html", build_card(page) if page.get("tests") or not table else ""),
                       (folder / "drafts-table.md", table)):
        if text:
            path.write_text(text)
            wrote.append(path)
        else:
            path.unlink(missing_ok=True)
    print("wrote " + ", ".join(str(w) for w in wrote)
          + ("" if wt else " (no walkthrough.json found: selectors and site facts come from page.json only)"))
    closing = closing_text(page)
    print(f"after the card, send exactly:\n{closing}" if closing
          else "no card: send the contents of drafts-table.md as the turn's text")
