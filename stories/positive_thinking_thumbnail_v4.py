"""Thumbnail v4 for video 9: the before/after split drawn with the new thumbnail kit (modules/thumb_kit.py),
matching the quality of the owner's ChatGPT reference (big heads, clear expressions, detailed props).
Right side shows a market table (the story's real ending), not a shop.
Run:  python stories/positive_thinking_thumbnail_v4.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.illustration_kit import render_svg  # noqa: E402
from modules.thumb_kit import big_head, bread, chin_hand, market_table, raised_hand, shop, thought_cloud  # noqa: E402
from stories.people_who_never_ask_for_help_thumbnails import _doc  # noqa: E402
from stories.positive_thinking import NORA  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "data" / "projects" / "positive-thinking" / "thumbnails"


def split(words=("DON'T ", "JUST", " DREAM."), table=True) -> str:
    defs = ('<defs><filter id="grey"><feColorMatrix type="saturate" values="0.05"/></filter>'
            '<clipPath id="left"><rect width="640" height="720"/></clipPath><clipPath id="right"><rect x="640" width="640" height="720"/></clipPath></defs>')
    bg = ('<rect width="640" height="720" fill="#252a35"/><rect x="640" width="640" height="720" fill="url(#warm)"/>'
          '<circle cx="960" cy="520" r="330" fill="url(#g)" opacity="0.7"/>')
    left = ('<g clip-path="url(#left)"><g filter="url(#grey)">'
            + big_head(260, 500, 132, NORA, "bored") + chin_hand(260, 500, 132, NORA, side=-1) + '</g>'
            + thought_cloud(475, 340, 250, 210, '<g filter="url(#grey)" opacity="0.9">' + shop(475, 345, 0.56) + '</g>', tail=(370, 470))
            + '</g>')
    right = ('<g clip-path="url(#right)">' + (market_table(1150, 470, 0.85) if table else "")
             + big_head(900, 500, 132, NORA, "happy") + raised_hand(1120, 480, 132, NORA, from_x=1150)
             + bread(1150, 430, 0.75) + '</g>')
    divider = '<rect x="635" width="10" height="720" fill="#f6ecdf"/>'
    a, b, c = words
    text = ('<text x="640" y="165" text-anchor="middle" font-family="Anton" font-weight="400" font-size="150" letter-spacing="2" '
            'stroke="#14161a" stroke-width="20" stroke-linejoin="round" style="paint-order:stroke">'
            f'<tspan fill="#ffffff">{a}</tspan><tspan fill="#E0552B">{b}</tspan><tspan fill="#ffffff">{c}</tspan></text>')
    return _doc(defs + bg, left + right + divider + '<rect width="1280" height="720" fill="url(#vig)"/>', text)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    render_svg(split(), OUT / "thumbnail_I.png", 1280, 720)
    print("ok")
