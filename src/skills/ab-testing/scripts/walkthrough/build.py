#!/usr/bin/env python3
"""Build the paste-ready walkthrough scripts.

Two kinds of file come out of src/, both written to scripts/walkthrough/:

* A single script (SINGLES): one stage, wrapped as

      await (async () => { try { ... } catch (e) { return JSON.stringify({scriptError}) } })()

  which is exactly what `javascript_tool` evaluates (top-level await, last expression
  returned). It returns chunk 1 of its JSON and leaves the whole string on window.__nw.

* A per-page bundle (BUNDLES): the stages that always run together on one page, in order, in
  one paste. The shared helpers go in once instead of once per stage. Each stage runs in its
  own try/catch, so one failing stage never loses the others, and the bundle returns ONE JSON
  object keyed by stage name ({"probe_theme": {...}, "read_home": {...}, ...}), chunked the
  same way as a single script.

Every file is self-contained (it carries the helpers it uses), so nothing depends on another
script having run first and a store's CSP cannot break the read. No file throws, so a
`browser_batch` containing it never stops on a missing element.

Comment lines and blank lines are dropped from the output: the model reads every file and
types it back, so they are paid for twice. The code itself is left as written, never
minified: the plugin directory's security scan holds minified code for manual review.
Comments belong in src/.

A stage that only ever runs inside a bundle gets no single file (dismiss_consent,
settle_capture, read_policy, capture_blocks, shoot_prep).

Run from anywhere:  python scripts/walkthrough/build.py
"""
import math
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "src"

SINGLES = [
    "read_home", "probe_theme", "read_collection", "read_pdp", "add_to_cart", "read_cart",
    "click_checkout", "read_checkout_entry", "clear_cart", "shoot_header",
]
# Output file -> the stages it runs, in order.
BUNDLES = {
    "home": ["probe_theme", "read_home", "read_policy"],
    "pdp_cart": ["read_pdp", "add_to_cart"],
    "settle": ["dismiss_consent", "settle_capture"],
    "capture": ["dismiss_consent", "settle_capture", "probe_theme", "capture_blocks", "shoot_prep"],
}
DEFAULT_CAP = 3600
# Inside a bundle, stages whose result is always small get a tighter cap, so the bundle needs
# fewer chunk items. A stage that passes its own cap to emit() (capture_blocks) keeps it.
BUNDLE_CAPS = {"probe_theme": 600, "dismiss_consent": 900, "settle_capture": 600, "shoot_prep": 900}
OWN_CAP_RE = re.compile(r"\bemit\([^;]*?,\s*(\d+)\)")
HELPER_RE = re.compile(r"^const (\w+) = ", re.M)


def strip(text: str) -> str:
    """Drop comment-only lines and blank lines. Code lines are kept exactly as written."""
    return "\n".join(l for l in text.splitlines() if l.strip() and not l.strip().startswith("//"))


def split_helpers(common: str) -> dict[str, str]:
    """Map helper name -> its full `const name = ...;` statement (top-level only)."""
    starts = [(m.start(), m.group(1)) for m in HELPER_RE.finditer(common)]
    helpers = {}
    for i, (pos, name) in enumerate(starts):
        end = starts[i + 1][0] if i + 1 < len(starts) else len(common)
        helpers[name] = strip(common[pos:end]) + "\n"
    return helpers


def needed(texts: list[str], helpers: dict[str, str], skip: tuple[str, ...] = ()) -> list[str]:
    want, queue = set(), list(texts)
    while queue:
        text = queue.pop()
        for name in helpers:
            if name not in want and name not in skip and re.search(rf"\b{name}\b", text):
                want.add(name)
                queue.append(helpers[name])
    return [n for n in helpers if n in want]  # keep definition order


def single(name: str, body: str, helpers: dict[str, str]) -> str:
    prelude = "".join(helpers[n] for n in needed([body], helpers))
    return (f"await (async () => {{\ntry {{\n{prelude}{body}\n}} catch (e) {{ "
            f"return JSON.stringify({{ scriptError: String(e && e.message || e), stage: '{name}' }}); }}\n}})()\n")


def stage_cap(name: str, body: str) -> int:
    own = OWN_CAP_RE.search(body)
    return int(own.group(1)) if own else BUNDLE_CAPS.get(name, DEFAULT_CAP)


def bundle(stages: list[str], bodies: dict[str, str], helpers: dict[str, str]) -> tuple[str, int]:
    """One paste for one page. Returns (code, chunk items the batch needs after it)."""
    # Stage bodies call emit(); here each gets a local emit that only packs, and the bundle
    # sends the combined object once. So the helper `emit` is left out and its two halves forced in.
    names = needed([bodies[s] for s in stages] + ["nwPack nwSend"], helpers, skip=("emit",))
    parts = ["await (async () => {\n", "".join(helpers[n] for n in names),
             "const nwParts = [];\n"
             "const nwStage = async (name, cap, fn) => {\n"
             "  let s;\n"
             "  try { s = await fn((o, m = cap) => nwPack(o, m)); } catch (e) { s = JSON.stringify({ scriptError: String(e && e.message || e).slice(0, 200), stage: name }); }\n"
             "  try { JSON.parse(s); } catch (e) { s = JSON.stringify({ capped: true, stage: name, head: String(s).slice(0, 300) }); }\n"
             "  nwParts.push(JSON.stringify(name) + ':' + s);\n"
             "};\n"]
    total = 2
    for s in stages:
        cap = stage_cap(s, bodies[s])
        total += cap + len(s) + 4
        parts.append(f"await nwStage('{s}', {BUNDLE_CAPS.get(s, DEFAULT_CAP)}, async (emit) => {{\n{bodies[s]}\n}});\n")
    parts.append("return nwSend('{' + nwParts.join(',') + '}');\n})()\n")
    return "".join(parts), math.ceil(total / 900) - 1


def build() -> list[tuple[str, int, int | None, str]]:
    helpers = split_helpers((SRC / "_common.js").read_text())
    stages = sorted({s for group in BUNDLES.values() for s in group} | set(SINGLES))
    bodies = {n: strip((SRC / f"{n}.js").read_text()) for n in stages}
    out = {}
    for name in SINGLES:
        out[name] = (single(name, bodies[name], helpers), None, f"src/{name}.js")
    for name, group in BUNDLES.items():
        code, chunks = bundle(group, bodies, helpers)
        out[name] = (code, chunks, " + ".join(group))
    written = []
    for name, (code, chunks, source) in out.items():
        tail = f"; chunk items k = 1 to {chunks}" if chunks else ""
        text = (f"// GENERATED by build.py from {source}. Edit src/ and rebuild. "
                f"Paste this whole file into javascript_tool's `text`{tail}.\n{code}")
        (HERE / f"{name}.js").write_text(text)
        written.append((name, len(text), chunks, source))
    for stale in HERE.glob("*.js"):
        if stale.stem not in out:
            stale.unlink()
    return written


if __name__ == "__main__":
    for name, size, chunks, source in build():
        print(f"{name + '.js':24s} {size:6d} bytes  {'chunk items 1-' + str(chunks) if chunks else '':18s}  {source}")
