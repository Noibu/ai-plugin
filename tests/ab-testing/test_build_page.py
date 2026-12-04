#!/usr/bin/env python3
"""Checks the findings card against the card it replaced, and the drafts table.

build_page.py writes findings-card.html as a <style> block, the card's data and one script.
This file keeps a frozen copy of the earlier builder, which wrote every element out with inline
styles, and compares the two for the same ranked tests and closing lines: every element, its
text, its style values, its link, and the message each button sends, in order. The card's script
is run in Node against a small stand-in for the DOM, so Node has to be installed.

The earlier card also drew the drafts. They are now a markdown table sent as chat text
(drafts-table.md), so the comparison leaves them out and the table has its own checks.

The frozen copy carries the card's current buttons (Preview and Create on a new test, Automate
the implementation on a draft block), so the comparison is about how the card is drawn. Which
buttons there are and what they send is pinned separately, in Buttons.

Run from the repository root:  python3 tests/ab-testing/test_build_page.py
"""
import html
import json
import re
import shutil
import subprocess
import sys
import unittest
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src" / "skills" / "ab-testing" / "scripts"))
import build_page as new  # noqa: E402

SIZE_LIMIT = 6500  # bytes, for the 5-test, 2-draft page below


# --- the earlier builder, frozen. Don't edit how it draws: it is what the new card is compared
# against. Only its button lists follow the card's. ---

L_PREVIEW = "Preview test"
L_CREATE = "Create A/B test in Noibu"
L_AUTOMATE = "Automate the implementation"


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


def draft_prototype_prompt(page: dict, d: dict) -> str:
    return (f'Preview the drafted test "{_label(d["title"])}" for {page["domain"]} and create an interactive prototype. '
            f"It's already in Noibu as A/B test {d['draftId']}.")


def create_prompt(page: dict, rank: int, n: int, title: str) -> str:
    return f'Create test {rank} of {n}, "{_label(title)}", in Noibu from the A/B test recommendations for {page["domain"]}.'


def automate_prompt(page: dict, rank: int, n: int, title: str, draft_id) -> str:
    return (f'/noibu:ab-testing Automate test {rank} of {n}, "{_label(title)}", from the A/B test '
            f"recommendations for {page['domain']}. It's already in Noibu as A/B test {draft_id}.")


def draft_automate_prompt(page: dict, d: dict) -> str:
    return (f'/noibu:ab-testing Automate the drafted test "{_label(d["title"])}" for {page["domain"]}. '
            f"It's already in Noibu as A/B test {d['draftId']}.")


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


def build_card(page: dict) -> str:
    """findings-card.html: New opportunities, then Already drafted in Noibu."""
    tests = page.get("tests") or []
    n = len(tests)
    blocks = []
    if tests:
        blocks.append(f'<p style="{SECTION}">New opportunities</p>')
    for i, t in enumerate(tests, 1):
        st = _stitle(t)
        if t.get("draftId"):
            blocks.append(_draft_block(page, i, t, t["draftId"], t.get("flagKey"), "existing"))
            continue
        btns = [(L_PREVIEW, prototype_prompt(page, i, n, st), True)]
        btns.append((L_CREATE, create_prompt(page, i, n, st), False))
        blocks.append(_test_card(f"Test {i}", t["title"], t.get("what", ""), btns, title_label="What to change", why=t.get("why")))
    drafts = page.get("drafts") or []
    if drafts:
        blocks.append(f'<p style="{SECTION}">Already drafted in Noibu</p>')
    for d in drafts:
        btns = [(L_PREVIEW, draft_prototype_prompt(page, d), True),
                (L_AUTOMATE, draft_automate_prompt(page, d), False)]
        body_html = _draft_link(page, d["draftId"]) + esc(f" · {d['what']}" if d.get("what") else "")
        blocks.append(_test_card("Draft in Noibu", d["title"], "", btns, body_html=body_html,
                                 title_label="What to change", why=d.get("why")))
    if page.get("outsideGoal"):
        blocks.append('<p style="font-size:13px;color:var(--color-text-tertiary);margin:4px 2px 0;line-height:1.5;">'
                      f'Also seen, outside this goal: {esc("; ".join(page["outsideGoal"]))}</p>')
    if page.get("caveats"):
        blocks.append('<p style="font-size:13px;color:var(--color-text-tertiary);margin:0 2px;line-height:1.5;">'
                      f'Notes: {esc(" ".join(page["caveats"][:4]))}</p>')
    return _card_stack(f"A/B test opportunities for {page['domain']}", blocks)


def _draft_block(page: dict, rank: int, t: dict, draft_id: str, flag_key: str | None, state: str) -> str:
    n = len(page.get("tests") or [])
    st = _stitle(t)
    lead = "Created in Noibu" if state == "created" else "Draft in Noibu"
    rest = (f"{' · flag key ' + flag_key if flag_key else ''}. It serves no traffic until it's started, and its "
            "variation code has to be live first.")
    btns = [(L_AUTOMATE, automate_prompt(page, rank, n, st, draft_id), True)]
    return _test_card(f"{lead} · Test {rank}", t["title"], "", btns, body_html=_draft_link(page, draft_id) + esc(rest))


legacy_build_card = build_card


# --- reading both cards into the same shape ---
# An element is {"tag", "style": {property: value}, "attrs": {...}, "send": message or None,
# "kids": [element or text]}. Whitespace between elements is dropped.

def _style(text: str) -> dict:
    out = {}
    for decl in text.split(";"):
        if decl.strip():
            prop, value = decl.split(":", 1)
            out[prop.strip()] = value.strip()
    return out


class _Tree(HTMLParser):
    def __init__(self, css: dict | None = None):
        super().__init__(convert_charrefs=True)
        self.css = css or {}
        self.root = {"tag": "#root", "kids": []}
        self.stack = [self.root]
        self.by_id = {}

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        style = _style(a.get("style", ""))
        for cls in (a.get("class") or "").split():
            style.update(self.css[cls])
        send = None
        if "onclick" in a:
            m = re.fullmatch(r"sendPrompt\((.*)\)", a["onclick"], re.S)
            send = json.loads(m.group(1))
        node = {"tag": tag, "style": style, "send": send, "kids": [],
                "attrs": {k: a[k] for k in ("href", "target", "rel") if k in a}}
        if "id" in a:
            self.by_id[a["id"]] = node
        self.stack[-1]["kids"].append(node)
        self.stack.append(node)

    def handle_endtag(self, tag):
        self.stack.pop()

    def handle_data(self, data):
        if data.strip():
            self.stack[-1]["kids"].append(data)


def legacy_tree(page: dict) -> list:
    p = _Tree()
    p.feed(legacy_build_card({**page, "drafts": []}))
    return p.root["kids"]


NODE_HARNESS = r"""
const src = require('fs').readFileSync(0, 'utf8');
function N(tag) { this.tag = tag; this.kids = []; this.className = ''; }
N.prototype.appendChild = function (c) { this.kids.push(c); return c; };
Object.defineProperty(N.prototype, 'textContent', { set(v) { this.kids = [String(v)]; } });
const root = new N('div');
const document = {
  getElementById: (id) => (id === 'nbf' ? root : null),
  createElement: (t) => new N(t),
  createTextNode: (t) => String(t),
};
let sent = null;
new Function('document', 'sendPrompt', src)(document, (s) => { sent = s; });
function dump(n) {
  if (typeof n === 'string') return n;
  let send = null;
  if (n.onclick) { sent = null; n.onclick(); send = sent; }
  const attrs = {};
  for (const k of ['href', 'target', 'rel']) if (n[k] !== undefined) attrs[k] = n[k];
  return { tag: n.tag, cls: n.className, attrs, send, kids: n.kids.map(dump) };
}
process.stdout.write(JSON.stringify(root.kids.map(dump)));
"""


def _split(card: str) -> tuple:
    """(css rules by class, the HTML outside <style> and <script>, the script)."""
    style = re.search(r"<style>(.*?)</style>", card, re.S).group(1)
    scripts = re.findall(r"<script>(.*?)</script>", card, re.S)
    assert len(scripts) == 1 and card.count("</script") == 1, "the card must hold exactly one script"
    css = {}
    for selectors, body in re.findall(r"([^{}]+)\{([^}]*)\}", style):
        for sel in selectors.split(","):
            sel = sel.strip()
            assert re.fullmatch(r"\.[\w-]+", sel), f"unexpected selector {sel!r}"
            css.setdefault(sel[1:], {}).update(_style(body))
    rest = re.sub(r"<(style|script)>.*?</\1>", "", card, flags=re.S)
    return css, rest, scripts[0]


def new_tree(page: dict) -> list:
    css, rest, script = _split(new.build_card(page))
    drawn = json.loads(subprocess.run(["node", "-e", NODE_HARNESS], input=script, text=True,
                                      capture_output=True, check=True).stdout)

    def resolve(n):
        if isinstance(n, str):
            return n
        style = {}
        for cls in n.pop("cls").split():
            style.update(css[cls])
        return {"tag": n["tag"], "style": style, "send": n["send"], "attrs": n["attrs"],
                "kids": [resolve(k) for k in n["kids"]]}

    p = _Tree(css)
    p.feed(rest)
    p.by_id["nbf"]["kids"] = [resolve(k) for k in drawn]
    return p.root["kids"]


def sends(tree) -> list:
    out = []
    for n in tree:
        if isinstance(n, dict):
            if n["send"] is not None:
                out.append(n["send"])
            out += sends(n["kids"])
    return out


def buttons(tree) -> list:
    """[(label, message, primary)] for every button, in order."""
    out = []
    for n in tree:
        if isinstance(n, dict):
            if n["tag"] == "button":
                out.append(("".join(k for k in n["kids"] if isinstance(k, str)), n["send"],
                            n["style"].get("background") == "var(--color-text-primary)"))
            out += buttons(n["kids"])
    return out


# --- pages ---

def _test(title, what, why, setup_title=None, **extra):
    t = {"title": title, "what": what, "why": why, "surface": "/products/x",
         "createInput": {"successMetric": {"metric": "ADD_TO_CART_RATE"},
                         "variations": [{"name": "Control", "isControl": True}, {"name": "B"}]}}
    if setup_title:
        t["setup"] = {"title": setup_title}
    t.update(extra)
    return t


def _page(tests=(), drafts=(), **extra):
    return {"domain": "www.northwindoutfitters.com", "domainId": "5f0c2a9e-7b1d-4c3a-9e2f-1a2b3c4d5e6f",
            "goal": "Increase add to cart rate", "tests": list(tests), "drafts": list(drafts), **extra}


TYPICAL = _page(
    tests=[
        _test("Keep Add to cart in view on mobile product pages",
              "Add a sticky bar with the price and an Add to cart button that stays at the bottom of the "
              "screen once the main button scrolls out of view, on mobile product pages only.",
              "68% of mobile product-page sessions scroll past the Add to cart button and 9.1% of them add to "
              "cart, against 14.6% of the sessions that keep it in view (last 30 days, 212,400 mobile sessions).",
              setup_title="Sticky add to cart bar on mobile product pages"),
        _test("Show delivery and returns next to the price",
              "Move the “Free delivery over $75 · 30-day returns” line from the accordion at the bottom of the "
              "page to directly under the price on product pages.",
              "Only 6% of product-page sessions open the Delivery & returns accordion, and sessions that do add "
              "to cart at 21.3% against 11.8% for the rest (last 30 days, 388,900 sessions)."),
        _test("Add quick add to collection cards",
              "Show a “Quick add” button on each product card on collection pages that opens the size picker "
              "without leaving the page.",
              "Collection pages take 41% of landings and 3.2% of those sessions add to cart, against 12.4% once "
              "a shopper reaches a product page (last 30 days, 159,700 landings)."),
        _test("Preselect the most-bought size",
              "Preselect the size most shoppers buy on product pages with one size in stock above the rest, so "
              "Add to cart is active on arrival.",
              "23% of clicks on Add to cart on product pages land while no size is selected and show the "
              "“Select a size” message; 38% of those sessions leave without adding (last 30 days)."),
        _test("Move reviews above the fold on desktop",
              "Show the star rating and review count under the product title on desktop product pages, linking "
              "to the reviews section.",
              "Reviews sit below 70% scroll depth on desktop and 18% of sessions reach them; those sessions add "
              "to cart at 19.7% against 10.9% (last 30 days, 176,500 desktop sessions)."),
    ],
    drafts=[
        {"draftId": "4812", "flagKey": "pdp-size-guide-link", "title": "Size guide link beside the size picker",
         "what": "Adds a “Size guide” link next to the size picker on product pages",
         "why": "23% of Add to cart clicks happen with no size selected (last 30 days).", "successMetric": "Add to cart rate"},
        {"draftId": "4790", "flagKey": "cart-free-shipping-bar", "title": "Free delivery progress bar in the cart drawer",
         "what": "Shows how far the cart is from free delivery at the top of the cart drawer", "why": None,
         "successMetric": "Add to cart rate"},
    ],
    outsideGoal=["Checkout: 31% of sessions that reach payment leave without completing",
                 "Search: 12% of searches return no results"],
    caveats=["Checkout runs on a separate domain, so checkout goals were left out.",
             "Desktop previews were not captured."],
)

NASTY = "It's <b>50% off</b> & \"free\" #1 </script><script>alert(1)</script> {t} {d} {i} $& $1 \\ \\u003c <!--   end"
HOSTILE = _page(
    tests=[
        _test(NASTY, "what " + NASTY, "why " + NASTY, setup_title="#Setup# " + NASTY),
        _test("Plain title #2", "", None),
        _test(NASTY, None, "why", draftId="77</script>", flagKey="key-<i>&\"'"),
    ],
    drafts=[{"draftId": "12'\"<3>", "title": NASTY, "what": NASTY, "why": NASTY},
            {"draftId": 4801, "title": "No what, no why #hash", "what": "", "why": None}],
    outsideGoal=[NASTY, "second <li>"],
    caveats=[NASTY, "two", "three", "four", "a fifth caveat that is left off"],
)
HOSTILE["domain"] = "shop.example.com/{t}?a=1&b='<2>'"

ALREADY_DRAFTED = _page(
    tests=[_test("Sticky add to cart", "Add a sticky bar.", "Because.", draftId="5120", flagKey="sticky-atc"),
           _test("No flag key yet", "Change it.", "Because.", draftId=5121),
           _test("Still new", "Change it.", "Because.")])

PAGES = {
    "typical": TYPICAL,
    "hostile text": HOSTILE,
    "a test that is already a draft": ALREADY_DRAFTED,
    "no drafts": _page(tests=TYPICAL["tests"][:2]),
    "drafts only": _page(drafts=TYPICAL["drafts"]),
    "nothing at all": _page(),
    "notes only": _page(caveats=["One note."], outsideGoal=["One thing"]),
}


@unittest.skipUnless(shutil.which("node"), "Node is needed to run the card's script")
class SameCard(unittest.TestCase):
    maxDiff = None

    def test_same_elements_text_styles_links_and_messages(self):
        for name, page in PAGES.items():
            with self.subTest(page=name):
                old, drawn = legacy_tree(page), new_tree(page)
                self.assertEqual(sends(old), sends(drawn))
                self.assertEqual(old, drawn)

    def test_messages_are_the_prompt_functions_output(self):
        page, n = TYPICAL, len(TYPICAL["tests"])
        expected = []
        for i, t in enumerate(page["tests"], 1):
            st = new._stitle(t)
            expected += [new.prototype_prompt(page, i, n, st), new.create_prompt(page, i, n, st)]
        self.assertEqual(expected, sends(new_tree(page)))

    def test_messages_use_the_setup_title_and_the_card_shows_the_test_title(self):
        tree = new_tree(TYPICAL)
        self.assertIn('"Sticky add to cart bar on mobile product pages"', sends(tree)[0])
        self.assertIn("Keep Add to cart in view on mobile product pages", json.dumps(tree))


AUTOMATE_5120 = ('/noibu:ab-testing Automate test 1 of 3, "Sticky add to cart", from the A/B test recommendations '
                 "for www.northwindoutfitters.com. It's already in Noibu as A/B test 5120.")


class Buttons(unittest.TestCase):
    """Which buttons a block has, what they are called and what they send, spelled out."""

    @unittest.skipUnless(shutil.which("node"), "Node is needed to run the card's script")
    def test_a_new_test_offers_preview_and_create_and_nothing_else(self):
        domain = "www.northwindoutfitters.com"
        self.assertEqual(
            [("Preview test ↗",
              'Preview test 1 of 2, "Sticky add to cart bar on mobile product pages", from the A/B test '
              f"recommendations for {domain} and create an interactive prototype.", True),
             ("Create A/B test in Noibu ↗",
              'Create test 1 of 2, "Sticky add to cart bar on mobile product pages", in Noibu from the A/B test '
              f"recommendations for {domain}.", False)],
            buttons(new_tree(PAGES["no drafts"]))[:2])
        self.assertEqual(4, len(buttons(new_tree(PAGES["no drafts"]))))

    @unittest.skipUnless(shutil.which("node"), "Node is needed to run the card's script")
    def test_a_drafted_test_on_the_findings_card_offers_automate_only(self):
        found = buttons(new_tree(ALREADY_DRAFTED))
        self.assertEqual(["Automate the implementation ↗", "Automate the implementation ↗",
                          "Preview test ↗", "Create A/B test in Noibu ↗"],
                         [label for label, _, _ in found])
        self.assertEqual(("Automate the implementation ↗", AUTOMATE_5120, True), found[0])

    def test_the_draft_card_has_one_button(self):
        for state in ("created", "existing"):
            tree = _Tree()
            tree.feed(new.build_draft_card(ALREADY_DRAFTED, 1, "5120", "sticky-atc", state))
            self.assertEqual([("Automate the implementation ↗", AUTOMATE_5120, True)], buttons(tree.root["kids"]))

    def test_no_card_offers_the_old_build_button_or_a_mode(self):
        cards = [new.build_card(page) for page in PAGES.values()]
        cards.append(new.build_draft_card(ALREADY_DRAFTED, 1, "5120", "sticky-atc", "created"))
        for card in cards:
            self.assertNotIn("Implement", card)
            self.assertNotIn("end to end", card)


class Fragment(unittest.TestCase):
    def test_size(self):
        size = len(new.build_card(TYPICAL).encode())
        self.assertLess(size, SIZE_LIMIT, f"{size} bytes")
        # 2.4, not 2.5: with two buttons a test instead of three, the inline card repeats less
        self.assertLess(size * 2.4, len(legacy_build_card({**TYPICAL, "drafts": []}).encode()))

    def test_text_never_reaches_the_card_as_markup(self):
        card = new.build_card(HOSTILE)
        _, rest, script = _split(card)  # also asserts there is exactly one script
        self.assertNotIn("<", script)
        self.assertEqual(["h2", "div"], re.findall(r"<([a-z0-9]+)", rest))

    def test_card_has_no_drafts_section(self):
        card = new.build_card(TYPICAL)
        self.assertNotIn("Already drafted", card)
        self.assertNotIn(TYPICAL["drafts"][0]["title"], card)

    def test_draft_card_is_unchanged(self):
        for state in ("created", "existing"):
            want = _card_stack("Sticky add to cart in Noibu",
                               [_draft_block(ALREADY_DRAFTED, 1, ALREADY_DRAFTED["tests"][0], "5120", "sticky-atc", state)])
            self.assertEqual(want, new.build_draft_card(ALREADY_DRAFTED, 1, "5120", "sticky-atc", state))


class DraftsTable(unittest.TestCase):
    def test_typical(self):
        want = (
            "**Already drafted in Noibu**\n\n"
            "| Draft | What to change | Why this test |\n|---|---|---|\n"
            "| [Draft 4812](https://console.noibu.com/5f0c2a9e-7b1d-4c3a-9e2f-1a2b3c4d5e6f/ab-tests/4812) | "
            "**Size guide link beside the size picker.** Adds a “Size guide” link next to the size picker on "
            "product pages | 23% of Add to cart clicks happen with no size selected (last 30 days). |\n"
            "| [Draft 4790](https://console.noibu.com/5f0c2a9e-7b1d-4c3a-9e2f-1a2b3c4d5e6f/ab-tests/4790) | "
            "**Free delivery progress bar in the cart drawer.** Shows how far the cart is from free delivery at "
            "the top of the cart drawer |  |\n\n"
            'To work on a draft, say "preview draft 4812" or "implement draft 4812".\n')
        self.assertEqual(want, new.build_drafts_table(TYPICAL))

    def test_closing_text_counts_the_drafts_and_never_lists_them(self):
        pick = "Pick a test on the card above when you're ready."
        self.assertEqual(pick, new.closing_text(PAGES["no drafts"]))
        self.assertEqual(pick + '\n\n2 tests are already drafted in Noibu. Say "show the drafts" to see them.',
                         new.closing_text(TYPICAL))
        self.assertEqual(pick + '\n\n1 test is already drafted in Noibu. Say "show the drafts" to see it.',
                         new.closing_text({**TYPICAL, "drafts": TYPICAL["drafts"][:1]}))
        self.assertEqual("", new.closing_text(PAGES["drafts only"]))

    def test_no_drafts_no_table(self):
        self.assertEqual("", new.build_drafts_table(PAGES["no drafts"]))

    def test_closing_lines_go_under_the_table_only_without_a_card(self):
        page = _page(drafts=TYPICAL["drafts"], caveats=["One note."], outsideGoal=["One thing"])
        self.assertTrue(new.build_drafts_table(page).endswith(
            "\n\nAlso seen, outside this goal: One thing\n\nNotes: One note.\n"))
        self.assertNotIn("Notes:", new.build_drafts_table(TYPICAL))

    def test_hostile_text_stays_text_and_stays_in_its_cell(self):
        table = new.build_drafts_table(HOSTILE)
        rows = [line for line in table.splitlines() if line.startswith("| [Draft")]
        self.assertEqual(2, len(rows))
        for row in rows:
            self.assertEqual(4, len(re.findall(r"(?<!\\)\|", row)), row)  # 3 cells: no stray column break
        for line in table.splitlines():  # every markdown or HTML character from the page is escaped
            bare = re.sub(r"\\.", "", line)
            bare = re.sub(r"^\| \[Draft ([^\]]*)\]\(https://console\.noibu\.com/[\w%./-]+\) \| \*\*(.*?)\*\*", r"\1 \2", bare)
            self.assertNotRegex(bare.replace("**Already drafted in Noibu**", ""), r"[<>`*_\[\]#~]", line)


if __name__ == "__main__":
    unittest.main()
