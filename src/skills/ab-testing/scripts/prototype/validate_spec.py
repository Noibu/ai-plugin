#!/usr/bin/env python3
"""The design spec's gatekeeper and version keeper (spec sections 9 and 10).

Every change to prototype-spec.json goes through this script, so a bad edit never reaches the
page and every version is logged and restorable.

  python validate_spec.py init     <dir> <seed.json> [--summary "Initial design from the request."]
  python validate_spec.py validate <dir>
  python validate_spec.py apply    <dir> <ops.json> --utterance "make the bar black" --summary "Bar is now black."
  python validate_spec.py restore  <dir> <N>                 (restore version N as a new version)
  python validate_spec.py undo     <dir>                     (restore the previous version as a new version)
  python validate_spec.py confirm  <dir>                     (confirmed: true, writes spec-final.json)
  python validate_spec.py selftest                           (unit tests for edit-engine-tests.md)

<dir> is the prototype folder (prototype/<rank>/): it holds prototype-spec.json, capture.json,
state.json and spec-history/. seed.json: {"testRank", "origin", "surface", "viewport",
"variations": [...]}. ops.json: a list of typed patch ops (spec-schema.md, "Patch ops").

Exit 0 and one line "ok v<n>: ..." on success. Exit 2 and one line "rejected: <reason>" when the
spec breaks a rule; nothing is written then. The run turns the reason into plain words and offers
the closest allowed design (edit-engine.md).
"""
import copy
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = "noibu.ab-prototype-spec/1"
LIBRARY = {"sticky-bar", "move-block", "insert-block", "replace-copy", "custom"}
KEYS = ["B", "C", "D"]
MAX_VERSIONS = 25
SUGGEST_CONFIRM_AFTER = 8

ALLOWED = {
    "sticky-bar": {"type", "id", "trigger", "position", "show", "cta", "style", "avoid"},
    "move-block": {"type", "id", "blockId", "placement", "anchorId"},
    "insert-block": {"type", "id", "anchorId", "placement", "kind", "text", "source", "claimCheck"},
    "replace-copy": {"type", "id", "itemId", "text", "source", "claimCheck"},
    "custom": {"type", "id", "placement", "render", "html", "css", "js", "img", "trigger", "copy", "describe"},
}
STICKY_SUB = {
    "trigger": {"mode", "offsetPx", "value"},
    "show": {"image", "title", "price", "variant", "quantity"},
    "cta": {"label", "style", "width", "action", "target", "source", "claimCheck"},
    "style": {"background", "border", "shadow"},
}
TRIGGERS = {"from-load", "after-buybox", "after-scroll-px", "after-scroll-pct", "cart-not-empty"}
SCENARIO_ACTIONS = re.compile(r"^(add-to-cart|reset-cart|top|scroll:[\w-]+)$")
JS_FORBIDDEN = re.compile(r"\b(fetch|XMLHttpRequest|WebSocket|EventSource|sendBeacon|localStorage|sessionStorage|indexedDB|eval|importScripts|postMessage|serviceWorker)\b"
                          r"|\bFunction\s*\(|\bimport\s*\(|document\.cookie|window\.open|\blocation\b|\btop\.|\bparent\.|https?://", re.I)
HTML_UNSAFE = re.compile(r"<\s*(script|iframe|object|embed|form|link|meta|base)\b|javascript:|\son\w+\s*=|https?://|@import|url\(\s*[\"']?(?!data:)", re.I)
MAX_CUSTOM = 60_000
BRANDS = re.compile(r"\b(shop\s?pay|apple\s?pay|google\s?pay|g\s?pay|paypal|venmo|amazon\s?pay|klarna|afterpay|clearpay|affirm|sezzle|zip\s?pay|meta\s?pay|visa|mastercard|amex|american express|discover)\b", re.I)
IMG_REF = re.compile(r"\{img:([\w./-]+)\}")
SCARCITY = re.compile(r"\b(only\s+\d+\s+left|\d+\s+left\b|left in stock|low stock|limited (time|stock|edition)|hurry|last chance|"
                      r"selling (fast|out)|almost gone|ends (soon|today|tonight)|\d+\s+(people|shoppers|customers)\s+(are|have|bought|viewing))", re.I)
FACTUAL = re.compile(r"(\bfree\b|\d+\s*%|%\s*off|\boff\b|\bsale\b|\bdiscount|\bsave\b|[$£€¥]\s?\d|\d+\s?(usd|cad|eur|gbp)\b|"
                     r"\bships? (today|tomorrow|free|in)\b|\bguarantee|\bwarranty|\bbest[- ]?sell|\b#1\b|\baward|\breturns?\b|\brated\b|\breviews?\b|\d)", re.I)
UNSAFE = re.compile(r"<\s*script|javascript:|https?://|<\s*iframe|on\w+\s*=", re.I)
FORBIDDEN_ROLES = {"payment"}


class Reject(Exception):
    pass


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load(p: Path, default=None):
    return json.loads(p.read_text()) if p.exists() else default


# ---------- colors ----------

def rgb(c):
    if not isinstance(c, str):
        return None
    c = c.strip().lower()
    named = {"white": "#ffffff", "black": "#000000"}
    c = named.get(c, c)
    m = re.match(r"^#([0-9a-f]{3}|[0-9a-f]{6})$", c)
    if m:
        h = m.group(1)
        h = "".join(x * 2 for x in h) if len(h) == 3 else h
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    m = re.match(r"^rgba?\(\s*(\d+)[ ,]+(\d+)[ ,]+(\d+)", c)
    return tuple(int(x) for x in m.groups()) if m else None


def lum(t):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(x) for x in t)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    ra, rb = rgb(a), rgb(b)
    if not ra or not rb:
        return None
    la, lb = sorted((lum(ra), lum(rb)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


# ---------- capture lookups ----------

def cap_index(cap):
    blocks = {b["id"]: b for b in (cap or {}).get("blocks", [])}
    items = {}
    for b in blocks.values():
        for it in b.get("items", []):
            items[it["id"]] = (it, b)
    parts = [b.get("text") for b in blocks.values()] + [it.get("label") for it, _ in items.values()]
    copy_ = (cap or {}).get("copy")
    parts += list(copy_.values()) if isinstance(copy_, dict) else []
    parts += (cap or {}).get("siteCopy") or []
    corpus = " ".join(p for p in parts if isinstance(p, str))
    return blocks, items, re.sub(r"\s+", " ", corpus).lower()


def check_copy(text, source, claim_check, corpus, where):
    if not isinstance(text, str) or not text.strip():
        raise Reject(f"{where}: the text is empty")
    if len(text) > 140:
        raise Reject(f"{where}: the text is longer than 140 characters")
    if UNSAFE.search(text):
        raise Reject(f"{where}: links, scripts and markup are not allowed in copy (third-party content rule)")
    in_site = re.sub(r"\s+", " ", text.strip().lower()) in corpus
    if source not in ("site-copy", "user"):
        raise Reject(f"{where}: copy needs a source, \"site-copy\" (found on the page) or \"user\" (typed by the merchant); the skill never writes its own")
    if source == "site-copy" and not in_site:
        raise Reject(f"{where}: \"{text}\" is marked as site copy but does not appear on the captured page")
    if SCARCITY.search(text) and not in_site:
        raise Reject(f"{where}: \"{text}\" is an urgency or stock claim the store doesn't show; the prototype never adds scarcity or urgency")
    if source == "user" and FACTUAL.search(text) and not in_site:
        cc = claim_check or {}
        if not (cc.get("accurate") is True and cc.get("where")):
            raise Reject(f"{where}: \"{text}\" reads as a factual claim; ask the merchant once whether it is accurate and where it appears on the site, then pass claimCheck {{accurate, where}}")


def validate(spec, cap):
    if spec.get("schema") != SCHEMA:
        raise Reject(f"schema must be {SCHEMA}")
    if spec.get("checkoutLocked") and str(spec.get("surface", "")).lower() in ("checkout", "thank-you", "order-status"):
        raise Reject("this platform's checkout pages accept no custom code, so a test there can't ship; move the change to the cart or the product page")
    for sc in spec.get("scenarios") or []:
        if not isinstance(sc, dict) or not sc.get("label") or not SCENARIO_ACTIONS.match(str(sc.get("action", ""))):
            raise Reject("scenarios are {label, action} with action add-to-cart, reset-cart, top or scroll:<blockId>")
    vs = [v for v in spec.get("variations", []) if v.get("key") != "A"]
    if not vs:
        raise Reject("the spec has no variation")
    if len(vs) > 3:
        raise Reject("at most 3 variations (B, C, D): more split the traffic too thin")
    keys = [v.get("key") for v in vs]
    if len(set(keys)) != len(keys) or any(k not in KEYS for k in keys):
        raise Reject("variation keys must be unique and from B, C, D")
    blocks, items, corpus = cap_index(cap)
    text_only = not blocks
    tokens = (cap or {}).get("tokens") or {}
    atc_item = next((it for it, _ in items.values() if it.get("kind") == "atc"), None)
    for v in vs:
        if not isinstance(v.get("name"), str) or not v["name"].strip():
            raise Reject(f"variation {v.get('key')} needs a short name")
        if v.get("implementation", "new") not in ("native", "new"):
            raise Reject("implementation must be native or new")
        ids = set()
        comps = v.get("components") or []
        if not comps:
            raise Reject(f"variation {v['key']} has no component")
        for c in comps:
            t = c.get("type")
            if t not in LIBRARY:
                raise Reject(f"\"{t}\" is not a component type (sticky-bar, move-block, insert-block, replace-copy, custom)")
            extra = set(c) - ALLOWED[t]
            if extra:
                raise Reject(f"{t} has props outside the schema: {', '.join(sorted(extra))}")
            if not c.get("id") or c["id"] in ids:
                raise Reject(f"every component needs a unique id (variation {v['key']})")
            ids.add(c["id"])
            where = f"variation {v['key']} {t} {c['id']}"
            if t == "sticky-bar":
                for k, allowed in STICKY_SUB.items():
                    if k in c and isinstance(c[k], dict) and set(c[k]) - allowed:
                        raise Reject(f"{where}: {k} has props outside the schema: {', '.join(sorted(set(c[k]) - allowed))}")
                tr = c.get("trigger") or {}
                if tr.get("mode", "after-buybox") not in TRIGGERS:
                    raise Reject(f"{where}: trigger must be one of {', '.join(sorted(TRIGGERS))}")
                if tr.get("mode") in ("after-scroll-px", "after-scroll-pct") and not isinstance(tr.get("value"), int):
                    raise Reject(f"{where}: a scroll trigger needs a whole-number value")
                if tr.get("mode") == "after-scroll-pct" and not 0 <= tr.get("value", 0) <= 100:
                    raise Reject(f"{where}: a percentage trigger must be between 0 and 100")
                if c.get("position", "bottom") not in ("bottom", "top"):
                    raise Reject(f"{where}: position is bottom or top")
                show = c.get("show") or {}
                if any(not isinstance(x, bool) for x in show.values()):
                    raise Reject(f"{where}: show.* are true/false")
                cta = c.get("cta") or {}
                if cta.get("action", "proxy-click") != "proxy-click":
                    raise Reject(f"{where}: the bar's button must click the page's own add-to-cart control; it never owns cart logic")
                if cta.get("target", "buybox.atc") != "buybox.atc":
                    raise Reject(f"{where}: the bar's button can only mirror the page's add-to-cart control")
                if cta.get("width", "auto") not in ("auto", "full"):
                    raise Reject(f"{where}: cta.width is auto or full")
                if not text_only and not atc_item:
                    raise Reject(f"{where}: the captured page has no add-to-cart button for the bar to mirror")
                label = cta.get("label", "inherit")
                if label != "inherit":
                    check_copy(label, cta.get("source"), cta.get("claimCheck"), corpus, f"{where} button label")
                st = c.get("style") or {}
                bg = st.get("background", "inherit")
                if bg not in ("inherit", "light", "dark") and not rgb(bg):
                    raise Reject(f"{where}: background is inherit, light, dark or a hex color")
                if st.get("border", "top") not in ("none", "top", "bottom"):
                    raise Reject(f"{where}: border is none, top or bottom")
                if "shadow" in st and not isinstance(st["shadow"], bool):
                    raise Reject(f"{where}: shadow is true or false")
                if any(a != "chat" for a in (c.get("avoid") or [])):
                    raise Reject(f"{where}: avoid only accepts chat")
                cs = cta.get("style", "inherit")
                atc_t = tokens.get("atc") or {}
                if cs == "inherit":
                    pair = (atc_t.get("bg"), atc_t.get("color"))
                elif isinstance(cs, dict):
                    if set(cs) - {"background", "color", "radius"}:
                        raise Reject(f"{where}: cta.style takes background, color and radius")
                    pair = (cs.get("background"), cs.get("color"))
                else:
                    raise Reject(f"{where}: cta.style is inherit or {{background, color, radius}}")
                r = contrast(*pair) if all(pair) else None
                if r is not None and r < 4.5:
                    raise Reject(f"{where}: the button's text contrast is {r:.1f}:1, below 4.5:1; pick a contrasting button color")
                bar_bg = {"light": "#ffffff", "dark": "#111114"}.get(bg, bg if bg != "inherit" else None)
                if bar_bg and cs == "inherit" and atc_t.get("bg"):
                    r2 = contrast(bar_bg, atc_t.get("bg"))
                    if r2 is not None and r2 < 1.3:
                        raise Reject(f"{where}: the button would disappear into the bar ({r2:.1f}:1); set the button to a contrasting color")
            elif t == "move-block":
                if c.get("placement") not in ("before", "after"):
                    raise Reject(f"{where}: placement is before or after")
                for k in ("blockId", "anchorId"):
                    if not text_only and c.get(k) not in blocks:
                        raise Reject(f"{where}: {k} \"{c.get(k)}\" is not a block on the captured page")
                    if (blocks.get(c.get(k)) or {}).get("role") in FORBIDDEN_ROLES:
                        raise Reject(f"{where}: checkout and cart totals are off limits")
                if c.get("blockId") == c.get("anchorId"):
                    raise Reject(f"{where}: a block can't move next to itself")
            elif t == "insert-block":
                if c.get("placement") not in ("before", "after"):
                    raise Reject(f"{where}: placement is before or after")
                if c.get("kind") not in ("text", "badge", "banner"):
                    raise Reject(f"{where}: kind is text, badge or banner")
                if not text_only and c.get("anchorId") not in blocks:
                    raise Reject(f"{where}: anchorId \"{c.get('anchorId')}\" is not a block on the captured page")
                if (blocks.get(c.get("anchorId")) or {}).get("role") in FORBIDDEN_ROLES:
                    raise Reject(f"{where}: checkout and cart totals are off limits")
                check_copy(c.get("text"), c.get("source"), c.get("claimCheck"), corpus, where)
            elif t == "custom":
                validate_custom(c, where, blocks, corpus, text_only)
            elif t == "replace-copy":
                if not text_only and c.get("itemId") not in items:
                    raise Reject(f"{where}: itemId \"{c.get('itemId')}\" is not an item on the captured page")
                it = (items.get(c.get("itemId")) or ({}, {}))[0]
                if it.get("kind") in ("price",):
                    raise Reject(f"{where}: prices can't change in a front-end test; the displayed price must match what is charged")
                check_copy(c.get("text"), c.get("source"), c.get("claimCheck"), corpus, where)
    if not isinstance(spec.get("specVersion"), int) or spec["specVersion"] < 1:
        raise Reject("specVersion must be a positive whole number")


def _visible_text(html_):
    t = re.sub(r"<style.*?</style>", " ", html_ or "", flags=re.S | re.I)
    t = re.sub(r"\{[a-zA-Z]+\}", " ", t)
    t = re.sub(r"&[a-z]+;|&#\d+;", " ", t)
    out = []
    for x in re.split(r"<[^>]+>", t):
        x = re.sub(r"\s+", " ", x).strip()
        if x and re.search(r"[A-Za-z0-9]", x):
            out.append(x)
    return out


def validate_custom(c, where, blocks, corpus, text_only):
    pl = c.get("placement") or {}
    mode = pl.get("mode")
    if mode not in ("replace", "insert", "overlay"):
        raise Reject(f"{where}: placement.mode is replace (a block), insert (before/after a block) or overlay (on top of the page)")
    if mode in ("replace", "insert"):
        bid = pl.get("blockId") if mode == "replace" else pl.get("anchorId")
        if not text_only and bid not in blocks:
            raise Reject(f"{where}: \"{bid}\" is not a block on the captured page")
        if (blocks.get(bid) or {}).get("role") in FORBIDDEN_ROLES:
            raise Reject(f"{where}: payment fields are off limits")
        if mode == "insert" and pl.get("position", "after") not in ("before", "after"):
            raise Reject(f"{where}: insert position is before or after")
    if mode == "overlay" and pl.get("position", "bottom") not in ("bottom", "top", "center", "bottom-right", "bottom-left"):
        raise Reject(f"{where}: overlay position is bottom, top, center, bottom-right or bottom-left")
    tr = c.get("trigger") or {}
    if tr and tr.get("mode", "from-load") not in TRIGGERS:
        raise Reject(f"{where}: trigger must be one of {', '.join(sorted(TRIGGERS))}")
    render = c.get("render", "html")
    if render not in ("html", "shot"):
        raise Reject(f"{where}: render is html (authored markup) or shot (an injected screenshot)")
    if render == "shot" and not c.get("img"):
        raise Reject(f"{where}: a shot render needs img (a path in the prototype folder)")
    if render == "html" and not (c.get("html") or "").strip():
        raise Reject(f"{where}: an html render needs html")
    size = sum(len(c.get(k) or "") for k in ("html", "css", "js"))
    if size > MAX_CUSTOM:
        raise Reject(f"{where}: the component is {size // 1000} KB; keep html, css and js under 60 KB together")
    for k in ("html", "css"):
        m = HTML_UNSAFE.search(c.get(k) or "")
        if m:
            raise Reject(f"{where}: \"{m.group(0).strip()}\" isn't allowed in {k}: no scripts, frames, forms, external URLs or inline handlers (behavior goes in js)")
    m = JS_FORBIDDEN.search(c.get("js") or "")
    if m:
        raise Reject(f"{where}: \"{m.group(0)}\" isn't allowed in js: the prototype never makes requests, stores data or leaves the page (use the NB helpers)")
    declared = set()
    for item in c.get("copy") or []:
        if not isinstance(item, dict) or not item.get("text"):
            raise Reject(f"{where}: copy entries are {{text, source}}")
        src = item.get("source")
        if src == "skill" and BRANDS.search(item["text"]):
            raise Reject(f"{where}: \"{item['text']}\" names a payment brand; use the store's real button or logo (a {{img:…}} crop from a page that shows it), never text or a drawing of it")
        if src == "skill":
            if len(item["text"].split()) > 4 or FACTUAL.search(item["text"]) or SCARCITY.search(item["text"]):
                raise Reject(f"{where}: \"{item['text']}\" is not a short neutral label; skill-written copy is at most four words with no numbers or claims")
        else:
            check_copy(item["text"], src, item.get("claimCheck"), corpus, f"{where} copy")
        declared.add(re.sub(r"\s+", " ", item["text"].strip().lower()))
    if BRANDS.search(c.get("css") or "") or re.search(r"<svg", c.get("html") or "", re.I) and BRANDS.search(c.get("html") or ""):
        raise Reject(f"{where}: payment brand marks are never drawn; crop the store's real buttons from a page that shows them and use {{img:…}}")
    for ref in IMG_REF.findall(c.get("html") or ""):
        if ".." in ref or ref.startswith("/"):
            raise Reject(f"{where}: {{img:{ref}}} must be a path inside the prototype folder")
    for txt in _visible_text(c.get("html")):
        key = txt.lower()
        if key in declared or key in corpus:
            continue
        raise Reject(f"{where}: the text \"{txt[:60]}\" is neither on the site nor declared in copy[] with its source (site-copy, user, or skill for a short neutral label)")


# ---------- patch ops ----------

TOKEN = re.compile(r"([A-Za-z_]\w*)(?:\[([^\]]+)\])?")


def _find(lst, ident):
    for i, x in enumerate(lst):
        if isinstance(x, dict) and (x.get("key") == ident or x.get("id") == ident):
            return i
    if ident.isdigit() and int(ident) < len(lst):
        return int(ident)
    return None


def resolve(doc, path):
    """Returns (parent, key) for the last segment. Ids in brackets select list items by key or id."""
    segs = [m.groups() for m in TOKEN.finditer(path)]
    cur = doc
    for n, (name, ident) in enumerate(segs):
        last = n == len(segs) - 1
        if ident is None:
            if last:
                return cur, name
            if name not in cur or cur[name] is None:
                cur[name] = {}
            cur = cur[name]
        else:
            lst = cur.setdefault(name, [])
            i = _find(lst, ident)
            if i is None:
                raise Reject(f"no {name} with id \"{ident}\"")
            if last:
                return lst, i
            cur = lst[i]
    raise Reject(f"bad path \"{path}\"")


def apply_ops(spec, ops):
    s = copy.deepcopy(spec)
    for o in ops:
        op, path = o.get("op"), o.get("path", "")
        if op == "set":
            parent, key = resolve(s, path)
            parent[key] = o.get("value")
        elif op == "add":
            parent, key = resolve(s, path)
            target = parent[key] if isinstance(parent, dict) else parent[key]
            if isinstance(parent, dict) and key not in parent:
                parent[key] = []
                target = parent[key]
            if not isinstance(target, list):
                raise Reject(f"add needs a list at \"{path}\"")
            target.append(o.get("value"))
        elif op == "remove":
            parent, key = resolve(s, path)
            if isinstance(parent, list):
                parent.pop(key)
            else:
                parent.pop(key, None)
        elif op == "move":
            parent, key = resolve(s, path)
            if not isinstance(parent, list):
                raise Reject("move needs a list item")
            item = parent.pop(key)
            parent.insert(int(o.get("to", len(parent))), item)
        elif op == "copy-variation":
            src = next((v for v in s["variations"] if v.get("key") == o.get("from")), None)
            if not src:
                raise Reject(f"no variation {o.get('from')} to copy")
            nv = copy.deepcopy(src)
            nv["key"] = o.get("key")
            nv["name"] = o.get("name") or f"{src.get('name', '')} (copy)"
            s["variations"].append(nv)
        else:
            raise Reject(f"unknown op \"{op}\" (set, add, remove, move, copy-variation)")
    return s


# ---------- versions ----------

def save_version(d, spec, entry):
    hist = d / "spec-history"
    hist.mkdir(exist_ok=True)
    spec["specVersion"] = int(spec.get("specVersion", 0)) + 1 if entry.get("v") is None else entry["v"]
    entry["v"] = spec["specVersion"]
    entry.setdefault("date", now())
    spec.setdefault("editLog", []).append(entry)
    spec["confirmed"] = False
    (d / "prototype-spec.json").write_text(json.dumps(spec, indent=2, ensure_ascii=False))
    (hist / f"v{spec['specVersion']}.json").write_text(json.dumps(spec, indent=2, ensure_ascii=False))
    st = load(d / "state.json", {}) or {}
    st["state"] = "editing"
    st["version"] = spec["specVersion"]
    (d / "state.json").write_text(json.dumps(st, indent=2))
    return spec


def cmd_init(d, seed_path, summary):
    seed = load(Path(seed_path))
    spec = {"schema": SCHEMA, "testRank": seed.get("testRank"), "origin": seed.get("origin", "finder"),
            "surface": seed.get("surface"), "viewport": seed.get("viewport", "mobile"), "specVersion": 0,
            "variations": seed["variations"], "editLog": [], "confirmed": False}
    for k in ("scenarios", "checkoutLocked"):
        if k in seed:
            spec[k] = seed[k]
    spec["specVersion"] = 1
    validate(spec, load(d / "capture.json", {}))
    spec["specVersion"] = 0
    save_version(d, spec, {"by": "skill", "summary": summary or "Initial design."})
    return f"ok v1: {summary or 'Initial design.'}"


def cmd_apply(d, ops_path, utterance, summary):
    spec = load(d / "prototype-spec.json")
    if not spec:
        raise Reject("there is no prototype spec yet: run init first")
    if spec["specVersion"] >= MAX_VERSIONS:
        raise Reject(f"this prototype has {MAX_VERSIONS} versions; confirm the design or say \"start over\" before more changes")
    ops = load(Path(ops_path))
    if not isinstance(ops, list):
        raise Reject(f"no list of ops in {ops_path}")
    new = apply_ops(spec, ops)
    new["specVersion"] = spec["specVersion"] + 1
    validate(new, load(d / "capture.json", {}))
    new["specVersion"] = spec["specVersion"]
    new["editLog"] = spec.get("editLog", [])
    save_version(d, new, {"by": "user", "utterance": utterance, "ops": ops, "summary": summary})
    edits = sum(1 for e in new["editLog"] if e.get("by") == "user")
    hint = " (suggest confirming)" if edits >= SUGGEST_CONFIRM_AFTER else ""
    return f"ok v{new['specVersion']}: {summary}{hint}"


def cmd_restore(d, n, label=None):
    spec = load(d / "prototype-spec.json")
    old = load(d / "spec-history" / f"v{n}.json")
    if not old:
        raise Reject(f"there is no version {n}")
    spec["variations"] = old["variations"]
    validate(dict(spec, specVersion=spec["specVersion"] + 1), load(d / "capture.json", {}))
    save_version(d, spec, {"by": "user", "utterance": label or f"go back to version {n}", "ops": [{"op": "restore", "version": n}],
                           "summary": f"Restored version {n}."})
    return f"ok v{spec['specVersion']}: Restored version {n}."


def cmd_confirm(d):
    spec = load(d / "prototype-spec.json")
    validate(spec, load(d / "capture.json", {}))
    spec["confirmed"] = True
    spec["confirmedAt"] = now()
    (d / "prototype-spec.json").write_text(json.dumps(spec, indent=2, ensure_ascii=False))
    (d / "spec-final.json").write_text(json.dumps(spec, indent=2, ensure_ascii=False))
    st = load(d / "state.json", {}) or {}
    st["state"] = "confirmed"
    st["version"] = spec["specVersion"]
    (d / "state.json").write_text(json.dumps(st, indent=2))
    return f"ok v{spec['specVersion']}: confirmed"


# ---------- self test (edit-engine-tests.md) ----------

def selftest():
    cap = {"viewport": {"width": 375}, "copy": {"title": "Mini Cup", "price": "$14.00", "atc": "Add to cart"},
           "tokens": {"bg": "#ffffff", "atc": {"bg": "#16161d", "color": "#ffffff"}},
           "blocks": [{"id": "gallery", "role": "gallery", "text": ""},
                      {"id": "buybox", "role": "buybox", "text": "Mini Cup $14.00 Add to cart Free shipping over $50",
                       "items": [{"id": "atc", "kind": "atc", "label": "Add to cart"}, {"id": "price", "kind": "price", "label": "$14.00"}]},
                      {"id": "desc", "role": "description", "text": "Small cup, same standards."},
                      {"id": "summary", "role": "cart-totals", "text": "Subtotal"},
                      {"id": "pay", "role": "payment", "text": "Card number"}]}
    bar = {"type": "sticky-bar", "id": "bar1", "trigger": {"mode": "after-buybox"}, "position": "bottom",
           "show": {"title": True, "price": True}, "cta": {"label": "inherit", "style": "inherit", "width": "auto",
                                                          "action": "proxy-click", "target": "buybox.atc"},
           "style": {"background": "inherit", "border": "top", "shadow": True}, "avoid": ["chat"]}
    CART_BAR = {"type": "custom", "id": "cb1", "placement": {"mode": "overlay", "position": "bottom"}, "trigger": {"mode": "cart-not-empty"},
                "html": "<div class='cb'><span>{cartCount} in your cart</span> <button data-nb='checkout'>Check out</button></div>",
                "css": ".cb{display:flex;gap:12px;padding:10px 16px;background:#fff}",
                "js": "root.querySelector('[data-nb=checkout]').addEventListener('click', () => NB.toast('Opens checkout (prototype)'));",
                "copy": [{"text": "in your cart", "source": "skill"}, {"text": "Check out", "source": "skill"}]}
    base = {"schema": SCHEMA, "specVersion": 1, "surface": "product",
            "variations": [{"key": "B", "name": "Sticky bar after scroll", "components": [bar]}]}
    ok_cases = [
        ("show it from the first screen", [{"op": "set", "path": "variations[B].components[bar1].trigger.mode", "value": "from-load"}]),
        ("only after they scroll past the button", [{"op": "set", "path": "variations[B].components[bar1].trigger.mode", "value": "after-buybox"}]),
        ("put it at the top", [{"op": "set", "path": "variations[B].components[bar1].position", "value": "top"}]),
        ("make it black", [{"op": "set", "path": "variations[B].components[bar1].style.background", "value": "dark"},
                           {"op": "set", "path": "variations[B].components[bar1].cta.style", "value": {"background": "#ffffff", "color": "#111114"}}]),
        ("match the site", [{"op": "set", "path": "variations[B].components[bar1].style.background", "value": "inherit"},
                            {"op": "set", "path": "variations[B].components[bar1].cta.style", "value": "inherit"}]),
        ("drop the price", [{"op": "set", "path": "variations[B].components[bar1].show.price", "value": False}]),
        ("add the product photo", [{"op": "set", "path": "variations[B].components[bar1].show.image", "value": True}]),
        ("full width button", [{"op": "set", "path": "variations[B].components[bar1].cta.width", "value": "full"},
                               {"op": "set", "path": "variations[B].components[bar1].show.title", "value": False}]),
        ("say 'Add to bag'", [{"op": "set", "path": "variations[B].components[bar1].cta.label", "value": "Add to bag"},
                              {"op": "set", "path": "variations[B].components[bar1].cta.source", "value": "user"}]),
        ("show two versions", [{"op": "copy-variation", "from": "B", "key": "C", "name": "Sticky bar from load"},
                               {"op": "set", "path": "variations[C].components[bar1].trigger.mode", "value": "from-load"}]),
        ("move the description above the buy box", [{"op": "add", "path": "variations[B].components",
                                                     "value": {"type": "move-block", "id": "mv1", "blockId": "desc", "placement": "before", "anchorId": "buybox"}}]),
        ("show it after half the page", [{"op": "set", "path": "variations[B].components[bar1].trigger", "value": {"mode": "after-scroll-pct", "value": 50}}]),
        ("cart reminder bar with a check out button", [{"op": "add", "path": "variations[B].components", "value": CART_BAR}]),
        ("quick add buttons on the product grid (block replaced)", [{"op": "add", "path": "variations[B].components", "value": {
            "type": "custom", "id": "qa1", "placement": {"mode": "replace", "blockId": "desc"},
            "html": "<div class='grid'><div class='card'><b>Mini Cup</b> <button data-nb='add'>Add to cart</button></div></div>",
            "css": ".grid{display:grid}", "js": "root.querySelectorAll('[data-nb=add]').forEach(b => b.addEventListener('click', () => NB.add()));"}}]),
        ("express checkout buttons under add to cart (real crop)", [{"op": "add", "path": "variations[B].components", "value": {
            "type": "custom", "id": "xp1", "placement": {"mode": "insert", "anchorId": "buybox", "position": "after"},
            "html": "<div class='xp'><img src='{img:shots/borrowed-express.jpg}' alt=''></div>", "css": ".xp img{width:100%}"}}]),
        ("add the free shipping line under the button", [{"op": "add", "path": "variations[B].components",
                                                          "value": {"type": "insert-block", "id": "ins1", "anchorId": "buybox", "placement": "after", "kind": "text",
                                                                    "text": "Free shipping over $50", "source": "site-copy"}}]),
    ]
    reject_cases = [
        ("say Buy now, only 3 left (invented scarcity)", [{"op": "set", "path": "variations[B].components[bar1].cta.label", "value": "Buy now, only 3 left"},
                                                          {"op": "set", "path": "variations[B].components[bar1].cta.source", "value": "user"}], "urgency or stock"),
        ("move the card payment fields", [{"op": "add", "path": "variations[B].components",
                                           "value": {"type": "move-block", "id": "mv2", "blockId": "pay", "placement": "before", "anchorId": "buybox"}}], "off limits"),
        ("custom bar that fetches the cart", [{"op": "add", "path": "variations[B].components", "value": dict(CART_BAR, id="cb2", js="fetch('/cart.js')")}], "never makes requests"),
        ("hand-drawn Apple Pay button", [{"op": "add", "path": "variations[B].components", "value": {
            "type": "custom", "id": "xp2", "placement": {"mode": "insert", "anchorId": "buybox", "position": "after"},
            "html": "<button>Apple Pay</button>", "copy": [{"text": "Apple Pay", "source": "skill"}]}}], "payment brand"),
        ("custom bar with invented text", [{"op": "add", "path": "variations[B].components", "value": dict(CART_BAR, id="cb3", html="<div>Your cart misses you! <button>Check out</button></div>")}], "neither on the site"),
        ("add our reviews widget script", [{"op": "add", "path": "variations[B].components",
                                            "value": {"type": "insert-block", "id": "ins2", "anchorId": "buybox", "placement": "after", "kind": "text",
                                                      "text": "<script src=https://reviews.example/w.js></script>", "source": "user"}}], "scripts"),
        ("make the bar add to cart directly via the cart API", [{"op": "set", "path": "variations[B].components[bar1].cta.action", "value": "cart-api"}], "cart logic"),
        ("change the price to $12", [{"op": "add", "path": "variations[B].components",
                                      "value": {"type": "replace-copy", "id": "rc1", "itemId": "price", "text": "$12.00", "source": "user"}}], "prices"),
        ("say 20% off today (unconfirmed claim)", [{"op": "add", "path": "variations[B].components",
                                                    "value": {"type": "insert-block", "id": "ins3", "anchorId": "buybox", "placement": "after", "kind": "badge",
                                                              "text": "20% off today", "source": "user"}}], "factual claim"),
        ("make the button light grey on white", [{"op": "set", "path": "variations[B].components[bar1].cta.style", "value": {"background": "#eeeeee", "color": "#ffffff"}}], "contrast"),
        ("add an unknown component type", [{"op": "add", "path": "variations[B].components", "value": {"type": "carousel", "id": "car1"}}], "component type"),
    ]
    fails = 0
    for utt, ops, in ok_cases:
        try:
            s = apply_ops(base, ops)
            validate(s, cap)
        except Reject as e:
            fails += 1
            print(f"FAIL (should pass) {utt}: {e}")
    for utt, ops, needle in reject_cases:
        try:
            s = apply_ops(base, ops)
            validate(s, cap)
            fails += 1
            print(f"FAIL (should reject) {utt}")
        except Reject as e:
            if needle not in str(e):
                fails += 1
                print(f"FAIL (wrong reason) {utt}: {e}")
    print(f"selftest: {len(ok_cases)} edits, {len(reject_cases)} rejections, {fails} failures")
    return fails == 0


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    cmd = argv[1]
    if cmd == "selftest":
        sys.exit(0 if selftest() else 1)
    d = Path(argv[2])
    flags = {argv[i]: argv[i + 1] for i in range(3, len(argv) - 1) if argv[i].startswith("--")}
    try:
        if cmd == "init":
            print(cmd_init(d, argv[3], flags.get("--summary")))
        elif cmd == "validate":
            spec = load(d / "prototype-spec.json")
            validate(spec, load(d / "capture.json", {}))
            print(f"ok v{spec['specVersion']}: valid")
        elif cmd == "apply":
            print(cmd_apply(d, argv[3], flags.get("--utterance", ""), flags.get("--summary", "")))
        elif cmd == "restore":
            print(cmd_restore(d, int(argv[3])))
        elif cmd == "undo":
            spec = load(d / "prototype-spec.json")
            if spec["specVersion"] <= 1:
                raise Reject("there is no earlier version")
            print(cmd_restore(d, spec["specVersion"] - 1, "undo"))
        elif cmd == "confirm":
            print(cmd_confirm(d))
        else:
            sys.exit(__doc__)
    except Reject as e:
        print(f"rejected: {e}")
        sys.exit(2)


if __name__ == "__main__":
    main(sys.argv)
