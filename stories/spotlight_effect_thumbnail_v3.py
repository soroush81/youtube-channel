"""Bright-style thumbnails for video 6 (owner, 2026-12-13: "قرار بود رنگا شاد باشه"), in the channel's new bright style
(videos 3-5: saturated background in the video's own colour, white-outlined "sticker" character, red ring + arrow,
yellow tilted Anton). Video 6 colour: hot red-orange (3 = teal, 4 = magenta, 5 = cobalt).
  J  metaphor     : Maya, worried, under ONE huge stage spotlight; the coffee stain ringed; "EVERYONE SAW?"
  K  before_after : diagonal split: cold blue, Maya worried with the stain while big eyes stare (how it felt) vs
                    hot orange, Maya happy (the ending); "MOST DIDN'T NOTICE." (Study 1: ~3 in 4 could not say
                    what was on the shirt)
Run:  python stories/spotlight_effect_thumbnail_v3.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.illustration_kit import render_svg  # noqa: E402
from modules.thumb_kit import big_head  # noqa: E402
from stories.spotlight_effect_thumbnail_v2 import MAYA, eye, stage_light, stain  # noqa: E402
from stories.why_we_stay_up_late_thumbnail_v3 import CYAN, INK, RED, YELLOW, arrow, doc, ring, text  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "data" / "projects" / "spotlight-effect" / "thumbnails"
HOT = ('<defs><radialGradient id="hot6" cx="0.65" cy="0.5" r="0.85"><stop offset="0" stop-color="#ff8a1f"/>'
       '<stop offset="1" stop-color="#d4142a"/></radialGradient>'
       '<linearGradient id="beam6" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff7c2" stop-opacity="0.95"/>'
       '<stop offset="1" stop-color="#ffe066" stop-opacity="0.55"/></linearGradient></defs>')


def metaphor() -> str:
    bg = HOT + '<rect width="1280" height="720" fill="url(#hot6)"/>'
    beam = ('<path d="M790,110 L1010,110 L1240,760 L560,760 Z" fill="url(#beam6)"/>'
            f'<ellipse cx="900" cy="430" rx="250" ry="280" fill="{YELLOW}" opacity="0.5" filter="url(#glow)"/>')
    maya = '<g filter="url(#stk)">' + big_head(900, 380, 160, MAYA, "worried") + stain(870, 660, 0.95) + "</g>"
    light = stage_light(900, 50, 0.95)
    marks = ring(880, 660, 120, 70) + arrow(500, 640, 700, 660)
    title = text(40, 200, "EVERYONE", 150, "#ffffff", rot=-4) + text(40, 370, "SAW?", 190, YELLOW, rot=-4)
    return doc(bg + beam + light + maya + marks + title)


def before_after() -> str:
    bg = (HOT + '<rect width="1280" height="720" fill="url(#hot6)"/>'
          '<path d="M0,0 L740,0 L520,720 L0,720 Z" fill="url(#cold)"/>'
          '<path d="M740,0 L770,0 L550,720 L520,720 Z" fill="#ffffff"/>')
    glow = (f'<ellipse cx="330" cy="470" rx="210" ry="230" fill="{CYAN}" opacity="0.45" filter="url(#glow)"/>'
            f'<ellipse cx="1000" cy="470" rx="230" ry="250" fill="{YELLOW}" opacity="0.45" filter="url(#glow)"/>')
    left = ('<g filter="url(#stk)">' + big_head(300, 470, 145, MAYA, "worried") + stain(280, 725, 0.8) + "</g>"
            + eye(80, 330, 46, 1) + eye(560, 360, 44, -1) + eye(90, 610, 40, 1))
    right = '<g filter="url(#stk)">' + big_head(1010, 470, 150, MAYA, "happy") + "</g>"
    title = text(640, 150, "MOST DIDN'T", 120, "#ffffff", anchor="middle", sw=22) + \
        text(640, 275, "NOTICE.", 130, YELLOW, anchor="middle", sw=22)
    return doc(bg + glow + left + right + title)


if __name__ == "__main__":
    from PIL import Image
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in (("J_bright_metaphor", metaphor), ("K_bright_before_after", before_after)):
        p = OUT / f"thumbnail_{name}.png"
        render_svg(fn(), p, 1280, 720)
        Image.open(p).convert("RGB").save(p.with_suffix(".jpg"), quality=92)
    print("ok")
