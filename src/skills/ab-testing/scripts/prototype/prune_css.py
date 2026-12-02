#!/usr/bin/env python3
"""Prune the theme's CSS to the rules the code-built page can use (spec 6.3 step 2).

Usage:
  python prune_css.py <prototype-dir> <theme.css> [<more.css> ...]

Dependency-free fallback for prune_css.mjs (which uses Chromium's CSS coverage and is more exact
when Playwright is available). Keeps a rule when every class, id and custom-element name in at
least one of its selectors appears in built/*.html; keeps @font-face only for families the kept
rules use, and drops @keyframes nothing references. Writes built/styles.css and prints its size.
"""
import re
import sys
from pathlib import Path


def blocks(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    i, n = 0, len(css)
    while i < n:
        b = css.find("{", i)
        if b == -1:
            return
        depth, j = 0, b
        while j < n:
            depth += css[j] == "{"
            depth -= css[j] == "}"
            if depth == 0:
                break
            j += 1
        yield css[i:b].strip(), css[b + 1:j]
        i = j + 1


def tokens_of(sel):
    return set(re.findall(r"\.([\w-]+)", sel)) | {"#" + x for x in re.findall(r"#([\w-]+)", sel)} | \
        {"<" + x for x in re.findall(r"(?:^|[\s>+~])([a-z]+-[a-z-]+)", sel)}


def prune(css, present):
    out = []
    for head, body in blocks(css):
        if head.startswith(("@media", "@supports", "@container", "@layer")):
            inner = prune(body, present)
            if inner.strip():
                out.append(f"{head}{{{inner}}}")
        elif head.startswith("@"):
            out.append(f"{head}{{{body}}}")
        else:
            keep = [s for s in head.split(",") if tokens_of(s) <= present]
            if keep:
                out.append(f"{','.join(k.strip() for k in keep)}{{{body}}}")
    return "\n".join(out)


def main(d, files):
    html = " ".join(p.read_text() for p in (d / "built").glob("*.html"))
    present = set(re.findall(r'class="([^"]*)"', html))
    present = {c for group in present for c in group.split()}
    present |= {"#" + x for x in re.findall(r'id="([^"]+)"', html)}
    present |= {"<" + x for x in re.findall(r"<([a-z]+-[a-z-]+)", html)}
    css = prune("\n".join(Path(f).read_text() for f in files), present)
    used = set(re.findall(r"animation(?:-name)?\s*:\s*([\w-]+)", css))
    css = re.sub(r"@keyframes\s+([\w-]+)\s*\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}", lambda m: m.group(0) if m.group(1) in used else "", css)
    (d / "built" / "styles.css").write_text(css)
    print(f"built/styles.css: {len(css) / 1024:.0f} KB")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(Path(sys.argv[1]), sys.argv[2:])
