"""Colour test (owner, 2026-12-19): the SAME frame of the lunch scene (stories/anim_quality_test.py) in three colour
treatments. Only colours change: every hex colour in the SVG is graded by its role (background, clothing/skin,
outline/shadow). Composition, characters and animation are identical.

A. Warm and soft   B. Slightly more vibrant and modern   C. Richer contrast, deeper colours
python stories/color_test.py  -> exports/previews/color_test/
"""
from __future__ import annotations

import colorsys
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

OUT = ROOT / "exports" / "previews" / "color_test"

# per treatment: saturation x, lightness shift for light colours (backgrounds) / mid colours (clothes, skin, props) /
# dark colours (outline, shadow), warm hue shift (degrees toward orange), contrast around mid-grey
TREAT = {
    "A_warm_soft":      dict(sat=0.78, bg=+0.03, mid=+0.05, dark=+0.08, warm=8, contrast=0.88),
    "B_vibrant_modern": dict(sat=1.38, bg=+0.035, mid=+0.01, dark=-0.03, warm=-6, contrast=1.06),
    "C_rich_contrast":  dict(sat=1.22, bg=-0.12, mid=-0.09, dark=-0.12, warm=3, contrast=1.22),
}


def grade(hexcol: str, k: dict) -> str:
    r, g, b = (int(hexcol[i:i + 2], 16) / 255 for i in (1, 3, 5))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    if s > 0.05:                                            # hue: pull toward orange (30 deg) or away from it
        target = 30 / 360
        d = ((target - h + 0.5) % 1) - 0.5
        h = (h + max(-abs(k["warm"]), min(abs(k["warm"]), d * 360)) / 360 * (1 if k["warm"] > 0 else -1)) % 1
    s = max(0.0, min(1.0, s * k["sat"]))
    role = "bg" if l > 0.72 else ("dark" if l < 0.28 else "mid")
    l = l + k[role]
    l = 0.5 + (l - 0.5) * k["contrast"]
    l = max(0.0, min(1.0, l))
    r, g, b = colorsys.hls_to_rgb(h, l, s)
    return "#%02x%02x%02x" % tuple(round(v * 255) for v in (r, g, b))


def treat_svg(svg: str, k: dict) -> str:
    svg = re.sub(r"#([0-9a-fA-F]{3})\b(?![0-9a-fA-F])", lambda m: "#" + "".join(c * 2 for c in m.group(1)), svg)
    return re.sub(r"#[0-9a-fA-F]{6}\b", lambda m: grade(m.group(0).lower(), k), svg)


if __name__ == "__main__":
    from PIL import Image, ImageDraw, ImageFont

    import stories.anim_quality_test as Q
    from modules.illustration_kit import render_svg

    OUT.mkdir(parents=True, exist_ok=True)
    t = Q.T0 + 6.2
    svg = Q.scene(t)
    imgs = {"original": render_svg(svg, OUT / "original.png", 1920, 1080)}
    for name, k in TREAT.items():
        imgs[name] = render_svg(treat_svg(svg, k), OUT / f"{name}.png", 1920, 1080)
    f = ImageFont.truetype(str(ROOT / "assets/fonts/Nunito-900.ttf"), 34)
    sheet = Image.new("RGB", (1920, 2 * 590), "white")
    d = ImageDraw.Draw(sheet)
    labels = {"original": "NOW (original)", "A_warm_soft": "A · Warm and soft",
              "B_vibrant_modern": "B · Slightly more vibrant, modern", "C_rich_contrast": "C · Richer contrast, deeper"}
    for i, (name, p) in enumerate(imgs.items()):
        x, y = (i % 2) * 965, (i // 2) * 590
        sheet.paste(Image.open(p).resize((955, 537)), (x, y + 46))
        d.text((x + 10, y + 6), labels[name], fill="#222", font=f)
    sheet.save(OUT / "color_test_v2.png")
    print(OUT / "color_test_v2.png")
