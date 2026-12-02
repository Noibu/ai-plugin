#!/usr/bin/env python3
"""Crop the scroll-and-shoot screenshots into per-block slices (spec section 6.2).

Usage:
  python slice.py <prototype-dir>

Reads <prototype-dir>/capture.json, which capture.md fills in from capture_blocks.js plus the
screenshot list:
  viewport {width, height}, docHeight, header {height, img?, badgeRect?}, blocks [{id, top, height}],
  copy {imageRect?}, headerShot "shots/header.jpg" (scroll 0, header visible),
  shots [{"file": "shots/s1.jpg", "scrollY": 0}, ...]   (header and fixed overlays hidden,
  full-scale screenshots, scrollY as window.scrollY read after each scroll)
Writes header.jpg, blocks/<id>.jpg, thumb.jpg (when copy.imageRect is known) and updates
capture.json (each block gets "img" and "render": "image" unless it is already "code").

Needs Pillow (pip install pillow). JPEG quality 78, width capped at 2 x viewport width.
"""
import json
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw
except ImportError:
    sys.exit("slice.py needs Pillow: pip install pillow")


def main(d: Path):
    cap = json.loads((d / "capture.json").read_text())
    vw, vh = cap["viewport"]["width"], cap["viewport"]["height"]
    shots = []
    for s in cap.get("shots", []):
        p = d / s["file"]
        if p.exists():
            shots.append((s["scrollY"], Image.open(p).convert("RGB")))
    if not shots:
        sys.exit("no screenshots listed in capture.json shots[] were found")
    shots.sort(key=lambda x: x[0])
    k = shots[0][1].width / vw
    max_w = 2 * vw

    def region(top, height):
        """Assemble doc rows [top, top+height) from the shots, at shot scale."""
        out = Image.new("RGB", (round(vw * k), max(1, round(height * k))), "white")
        y = top
        end = top + height
        while y < end:
            src = None
            for sy, img in shots:
                if sy <= y < sy + vh:
                    src = (sy, img)
            if not src:
                break
            sy, img = src
            take = min(end, sy + vh) - y
            box = (0, round((y - sy) * k), img.width, round((y - sy + take) * k))
            out.paste(img.crop(box), (0, round((y - top) * k)))
            y += take
        return out

    def save(img, path):
        if img.width > max_w:
            img = img.resize((max_w, round(img.height * max_w / img.width)))
        path.parent.mkdir(parents=True, exist_ok=True)
        img.save(path, "JPEG", quality=78, optimize=True)

    hdr = cap.get("header") or {}
    if cap.get("headerShot") and hdr.get("height"):
        hs = Image.open(d / cap["headerShot"]).convert("RGB")
        hk = hs.width / vw
        top = hdr.get("top", 0)
        h = hs.crop((0, round(top * hk), hs.width, round((top + hdr["height"]) * hk)))
        br = hdr.get("badgeRect")
        if br:
            draw = ImageDraw.Draw(h)
            bg = h.getpixel((max(0, round((br["x"] - 4) * hk)), min(h.height - 1, max(0, round(br["y"] * hk)))))
            draw.rectangle([round(br["x"] * hk), round(br["y"] * hk), round((br["x"] + br["w"]) * hk), round((br["y"] + br["h"]) * hk)], fill=bg)
        save(h, d / "header.jpg")
        hdr["img"] = "header.jpg"
        cap["header"] = hdr
    for b in cap.get("blocks", []):
        if b.get("height", 0) < 2:
            continue
        img = region(b["top"], b["height"])
        save(img, d / "blocks" / f"{b['id']}.jpg")
        b["img"] = f"blocks/{b['id']}.jpg"
        b.setdefault("render", "image")
    ir = (cap.get("copy") or {}).get("imageRect")
    if ir and ir.get("w") and ir.get("h"):
        img = region(ir["y"], ir["h"]).crop((round(ir["x"] * k), 0, round((ir["x"] + ir["w"]) * k), round(ir["h"] * k)))
        img.thumbnail((120, 120))
        save(img, d / "thumb.jpg")
    (d / "capture.json").write_text(json.dumps(cap, indent=2, ensure_ascii=False))
    print(f"sliced {sum(1 for b in cap.get('blocks', []) if b.get('img'))} blocks at {k:.2f}x" + (", header" if hdr.get("img") else ""))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(Path(sys.argv[1]))
