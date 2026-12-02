#!/usr/bin/env python3
"""The one renderer for a test's summary (spec section 8.4).

Turns a test (a page.json test entry, or a candidates.json test) plus the design spec and the
prototype's context into the SUMMARY object the prototype page renders: title, what, why,
evidence, KPI tiles, the setup table, dev notes, history, caveats and the builtFrom line.

Also holds what is regenerated from the design on every build (spec 8.3):
  what_from_spec(), variation_name(), dev_notes_from_spec(), setup_variations().

Never invents copy: every sentence is either a field the finder wrote, a fixed template
filled from the spec's props, or the capture's own text.

Usage (debugging): python summary.py <prototype-dir>  -> prints summary.json content
"""
import json
import sys
from pathlib import Path

ORIGIN_STATUS = {"finder": "Not live · recommended", "user": "Not live · idea only", "draft": "Draft in Noibu"}


def _blocks(capture: dict) -> dict:
    return {b["id"]: b for b in (capture or {}).get("blocks", [])}


def _block_label(capture: dict, bid: str) -> str:
    b = _blocks(capture).get(bid) or {}
    names = {"buybox": "buy box", "gallery": "product images", "recommendations": "recommendations block",
             "collection-grid": "product grid", "cart-items": "cart items", "cart-totals": "cart totals",
             "announcement": "announcement bar", "footer": "footer", "reviews": "reviews block"}
    if b.get("role") in names:
        return names[b["role"]]
    text = (b.get("text") or "").strip()
    return f"block starting “{text[:32].rstrip()}…”" if text else "block"


def _item(capture: dict, item_id: str) -> dict:
    for b in (capture or {}).get("blocks", []):
        for it in b.get("items", []):
            if it.get("id") == item_id:
                return it
    return {}


def _atc_label(capture: dict) -> str:
    return ((capture or {}).get("copy") or {}).get("atc") or "Add to cart"


def _variations(spec: dict) -> list:
    return [v for v in (spec or {}).get("variations", []) if v.get("key") != "A"]


def _sticky_sentence(c: dict, capture: dict) -> str:
    show = c.get("show") or {}
    parts = [p for p, on in (("the product photo", show.get("image")), ("the product name", show.get("title")),
                             ("the price", show.get("price")), ("the variant", show.get("variant")),
                             ("a quantity picker", show.get("quantity"))) if on]
    label = (c.get("cta") or {}).get("label") or "inherit"
    btn = f"the page's own “{_atc_label(capture)}” button" if label == "inherit" else f"a “{label}” button"
    holds = (", ".join(parts[:-1]) + " and " + parts[-1]) if len(parts) > 1 else (parts[0] if parts else "")
    contents = f"{holds} and {btn}" if holds else btn
    where = "top" if c.get("position") == "top" else "bottom"
    t = c.get("trigger") or {}
    mode = t.get("mode", "after-buybox")
    when = {"from-load": "from the moment the page loads",
            "after-buybox": "once the main Add to cart button has scrolled out of view",
            "after-scroll-px": f"after shoppers scroll {t.get('value', 0)} pixels",
            "after-scroll-pct": f"after shoppers scroll {t.get('value', 0)}% of the page"}.get(mode, "")
    look = {"dark": " It uses a dark background.", "light": " It uses a light background."}.get(
        (c.get("style") or {}).get("background"), "")
    width = " The button spans the full width." if (c.get("cta") or {}).get("width") == "full" else ""
    return f"A bar with {contents} stays at the {where} of the screen {when}.{look}{width}"


def component_sentence(c: dict, capture: dict) -> str:
    t = c.get("type")
    if t == "sticky-bar":
        return _sticky_sentence(c, capture)
    if t == "move-block":
        where = "above" if c.get("placement") == "before" else "below"
        return f"Moves the {_block_label(capture, c.get('blockId'))} {where} the {_block_label(capture, c.get('anchorId'))}."
    if t == "insert-block":
        where = "above" if c.get("placement") == "before" else "below"
        return f"Adds a {c.get('kind', 'text')} reading “{c.get('text', '')}” {where} the {_block_label(capture, c.get('anchorId'))}."
    if t == "custom":
        return (c.get("describe") or "").strip()
    if t == "replace-copy":
        old = _item(capture, c.get("itemId")).get("label") or "the current label"
        return f"Changes “{old}” to “{c.get('text', '')}”."
    return ""


def what_from_spec(spec: dict, capture: dict) -> str:
    vs = _variations(spec)
    if not vs:
        return ""
    lines = []
    for v in vs:
        s = " ".join(component_sentence(c, capture) for c in v.get("components", []))
        lines.append(s if len(vs) == 1 else f"{v['key']} ({v.get('name', '')}): {s}")
    return " ".join(lines)


def variation_name(spec: dict, key: str = "B") -> str:
    for v in _variations(spec):
        if v.get("key") == key:
            return v.get("name") or f"Variation {key}"
    return f"Variation {key}"


def setup_variations(spec: dict) -> str:
    vs = _variations(spec)
    names = " · ".join(f"{v['key']}: {v.get('name', '')}" for v in vs)
    return f"A: Original (control) · {names}, split equally" if names else ""


def dev_notes_from_spec(spec: dict, capture: dict, base_notes: str | None = None) -> str:
    """1 to 3 sentences: what the developer builds, from the confirmed design."""
    out = []
    for v in _variations(spec):
        for c in v.get("components", []):
            if c.get("type") == "sticky-bar":
                native = v.get("implementation") == "native"
                out.append(("Reuse the theme's existing sticky add-to-cart component behind the flag. " if native else
                            "Add a sticky bar in a new snippet rendered only for this variation. ")
                           + "Its button clicks the page's own Add to cart control, so cart behavior, analytics and wording stay as they are today.")
            elif c.get("type") == "move-block":
                out.append(f"Move the whole {_block_label(capture, c.get('blockId'))} (the block-level container, not the inner element) behind the flag.")
            elif c.get("type") == "insert-block":
                out.append(f"Insert the {c.get('kind', 'text')} row next to the {_block_label(capture, c.get('anchorId'))} behind the flag, styled with the theme's own tokens.")
            elif c.get("type") == "custom":
                out.append(f"Build {(c.get('describe') or 'the variation').rstrip('.').lower()} behind the flag, in the theme's own components and styles; the prototype's markup and script are a reference for the behavior, not code to paste.")
            elif c.get("type") == "replace-copy":
                out.append("Change the label behind the flag; keep the element, its handlers and its analytics as they are.")
    seen, notes = set(), []
    for s in out:
        if s not in seen:
            seen.add(s)
            notes.append(s)
    text = " ".join(notes[:3])
    return text or (base_notes or "")


def build_summary(test: dict, spec: dict, capture: dict, ctx: dict) -> dict:
    """ctx: domain, goal, dataLine, origin, version, draftId, preparedBy, requestedBy, date,
    history [{v, summary}], caveats [], captureLine, builtFrom, codeRefs []."""
    origin = ctx.get("origin") or test.get("origin") or "finder"
    setup = dict(test.get("setup") or {})
    what = what_from_spec(spec, capture) if spec else (test.get("what") or "")
    edited = bool(spec) and len((spec or {}).get("editLog", [])) > 1
    original_what = test.get("what") if (edited and origin != "user" and test.get("what") and test.get("what") != what) else None
    status = ORIGIN_STATUS["draft"] if ctx.get("draftId") else ORIGIN_STATUS.get(origin, ORIGIN_STATUS["user"])
    traffic = test.get("metricVolume") or "Measured when the test is drafted in Noibu"
    if origin == "user" and not ctx.get("draftId"):
        traffic = "Measured when the test is drafted in Noibu"
    variations = setup_variations(spec) if spec else setup.get("variations", "")
    rows = [["Title", setup.get("title") or test.get("title", "")],
            ["Hypothesis", setup.get("hypothesis", "")],
            ["Success metric", setup.get("successMetric", "")],
            ["Secondary metrics", setup.get("secondaryMetrics") or "None"],
            ["Targeting", setup.get("targeting") or "Everyone"],
            ["Variations", variations]]
    evidence = [e.get("claim") for e in ((test.get("handoff") or {}).get("evidence") or test.get("evidence") or []) if e.get("claim")]
    show_why = origin == "finder" or (origin == "draft" and test.get("why"))
    return {
        "origin": "finder" if show_why else ("draft" if origin == "draft" else "user"),
        "domain": ctx.get("domain", ""),
        "version": ctx.get("version", 1),
        "status": status,
        "title": test.get("title", ""),
        "what": what,
        "originalWhat": original_what,
        "goal": ctx.get("goal") or "",
        "metric": setup.get("successMetric", ""),
        "targeting": setup.get("targeting") or "Everyone",
        "traffic": traffic,
        "why": test.get("why") if show_why else None,
        "evidence": evidence[:4] if show_why else [],
        "dataLine": ctx.get("dataLine") if show_why else None,
        "requestedBy": ctx.get("requestedBy") or "the merchant",
        "preparedBy": ctx.get("preparedBy") or "the merchant",
        "date": ctx.get("date", ""),
        "setup": [r for r in rows if r[1]],
        "devNotes": dev_notes_from_spec(spec, capture, test.get("devNotes")) if spec else (test.get("devNotes") or ""),
        "codeRefs": ctx.get("codeRefs") or [],
        "history": ctx.get("history") or [],
        "caveats": ctx.get("caveats") or ["A prototype of the idea on a simulated page. Nothing here is connected to the live store."],
        "captureLine": ctx.get("captureLine", ""),
        "builtFrom": ctx.get("builtFrom", "Built from screenshots of the live page, not from your code."),
    }


if __name__ == "__main__":
    d = Path(sys.argv[1])
    test = json.loads((d / "test.json").read_text())
    spec = json.loads((d / "prototype-spec.json").read_text())
    cap = json.loads((d / "capture.json").read_text())
    ctx = json.loads((d / "context.json").read_text())
    print(json.dumps(build_summary(test, spec, cap, ctx), indent=2, ensure_ascii=False))
