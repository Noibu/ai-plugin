#!/usr/bin/env python3
"""Per-block pixel check of the code-built page against the live screenshots (spec 6.3 step 3).

Usage:
  python fidelity_diff.py <prototype-dir> [--threshold 0.04]

Expects, for each block with built/<id>.html, a screenshot of that block rendered from the built
page at the capture's viewport: built/shots/<id>.jpg (build-from-code.md says how to take it), and
the live slice blocks/<id>.jpg (slice.py). Both are scaled to the same width; a pixel "differs"
when any channel differs by more than 40. A block passes when the share of differing pixels is at
most the threshold (4% to start; tune it in check C1).

Writes, in capture.json: blocks[].fidelity {diff, pass}, blocks[].render ("code" when it passed,
"image" otherwise), and fidelity {threshold, passRate, blocks}. Prints the failing blocks so the
run can make up to two repair passes before a block falls back to its screenshot.
"""
import json
import sys
from pathlib import Path

try:
    from PIL import Image, ImageChops
except ImportError:
    sys.exit("fidelity_diff.py needs Pillow: pip install pillow")


def diff_ratio(a: Image.Image, b: Image.Image) -> float:
    w = min(a.width, b.width, 750)
    a = a.convert("RGB").resize((w, max(1, round(a.height * w / a.width))))
    b = b.convert("RGB").resize((w, max(1, round(b.height * w / b.width))))
    h = min(a.height, b.height)
    extra = abs(a.height - b.height) / max(a.height, b.height)
    a, b = a.crop((0, 0, w, h)), b.crop((0, 0, w, h))
    d = ImageChops.difference(a, b).point(lambda v: 255 if v > 40 else 0).convert("L")
    hist = d.histogram()
    return min(1.0, hist[255] / (w * h) + extra)


def main(d: Path, threshold: float):
    cap = json.loads((d / "capture.json").read_text())
    tried = passed = 0
    failing = []
    for b in cap.get("blocks", []):
        built = d / "built" / "shots" / f"{b['id']}.jpg"
        live = d / (b.get("img") or f"blocks/{b['id']}.jpg")
        if not (d / "built" / f"{b['id']}.html").exists() or not built.exists() or not live.exists():
            b["render"] = "image"
            continue
        tried += 1
        r = diff_ratio(Image.open(built), Image.open(live))
        ok = r <= threshold
        b["fidelity"] = {"diff": round(r, 4), "pass": ok}
        b["render"] = "code" if ok else "image"
        passed += ok
        if not ok:
            failing.append(f"{b['id']} ({r:.1%})")
    rate = passed / tried if tried else 0.0
    cap["fidelity"] = {"threshold": threshold, "passRate": round(rate, 3), "blocks": tried}
    cap["liveMatchesRepo"] = round(rate, 3)
    (d / "capture.json").write_text(json.dumps(cap, indent=2, ensure_ascii=False))
    print(f"{passed}/{tried} blocks pass at {threshold:.0%}" + (f"; failing: {', '.join(failing)}" if failing else "")
          + ("; under 80%: the code may not match what is live (build-from-code.md step 4)" if tried and rate < 0.8 else ""))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    t = float(sys.argv[sys.argv.index("--threshold") + 1]) if "--threshold" in sys.argv else 0.04
    main(Path(sys.argv[1]), t)
