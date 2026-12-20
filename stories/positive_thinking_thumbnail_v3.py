"""Thumbnail v3 for video 9 in the channel's approved before/after split (videos 2, 3, 4: grey 'before' | warm 'after',
same character big on both sides, three words of Anton across the top). Owner, 2026-12-07: v1 and v2 rejected.

Left (grey): Nora, sad, with only a dream bubble of her bakery. Right (warm): Nora laughing, holding her own bread.
E text: DON'T JUST DREAM. (true: the video's message, dream + obstacle + if-then plan)
F text: THINK POSITIVE? (same image; pairs with the title, the grey side shows it alone didn't work)
Run:  python stories/positive_thinking_thumbnail_v3.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.illustration_kit import render_svg, thought_bubble  # noqa: E402
from stories.people_who_never_ask_for_help_thumbnails import _doc  # noqa: E402
from stories.positive_thinking import NORA, dream_cloud, loaf, mini_bakery  # noqa: E402
from stories.why_we_stay_up_late import up  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "data" / "projects" / "positive-thinking" / "thumbnails"


def split(with_text: bool = True, words=("DON'T ", "JUST", " DREAM.")) -> str:
    defs = ('<defs><filter id="grey"><feColorMatrix type="saturate" values="0.08"/></filter>'
            '<clipPath id="left"><rect width="640" height="720"/></clipPath><clipPath id="right"><rect x="640" width="640" height="720"/></clipPath></defs>')
    bg = '<rect width="640" height="720" fill="#262b35"/><rect x="640" width="640" height="720" fill="url(#warm)"/>'
    before = ('<g clip-path="url(#left)"><g filter="url(#grey)">' + up(NORA, 250, 640, 1.25, "sad")
              + dream_cloud(480, 330, 260, 190, mini_bakery(480, 330, 0.3))
              + '<circle cx="380" cy="440" r="14" fill="#f2e6d8"/><circle cx="355" cy="470" r="9" fill="#f2e6d8"/></g></g>')
    after = ('<g clip-path="url(#right)"><circle cx="960" cy="470" r="320" fill="url(#g)" opacity="0.6"/>'
             + up(NORA, 1000, 640, 1.25, "laugh")
             + '<path d="M1110,700 Q1180,600 1130,540" stroke="#4f8a9a" stroke-width="56" stroke-linecap="round" fill="none"/>'
             + '<circle cx="1125" cy="585" r="32" fill="#e8b896"/>' + loaf(1130, 560, 1.0) + '</g>')
    divider = '<rect x="634" width="12" height="720" fill="#f2e6d8"/>'
    text = ""
    if with_text:
        a, b, c = words
        text = ('<text x="640" y="160" text-anchor="middle" font-family="Anton" font-weight="400" font-size="150" '
                'stroke="#14161a" stroke-width="16" stroke-linejoin="round" style="paint-order:stroke">'
                f'<tspan fill="#ffffff">{a}</tspan><tspan fill="#E0552B">{b}</tspan><tspan fill="#ffffff">{c}</tspan></text>')
    return _doc(defs + bg, before + after + divider, text)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    render_svg(split(True), OUT / "thumbnail_E.png", 1280, 720)
    render_svg(split(True, ("THINK ", "POSITIVE", "?")), OUT / "thumbnail_F.png", 1280, 720)
    print("ok")
