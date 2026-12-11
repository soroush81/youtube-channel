"""Thumbnails v2 for video 5 (refresh before release, owner 2026-12-11), drawn with modules/thumb_kit.py:
  C  metaphor     : Lena, tired, lit by a huge glowing phone; "JUST ONE MORE."
  D  before_after : left grey, Lena awake in the dark with her phone (1:14 on the clock); right warm, Lena calm
                    with her evening tea (the story's fix: her own time, earlier). "STILL UP?"
Run:  python stories/why_we_stay_up_late_thumbnail_v2.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.illustration_kit import _esc, render_svg  # noqa: E402
from modules.thumb_kit import big_head, raised_hand  # noqa: E402
from stories.people_who_never_ask_for_help_thumbnails import _doc  # noqa: E402
from stories.why_we_stay_up_late import LENA  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "data" / "projects" / "why-we-stay-up-late" / "thumbnails"
INK = "#14161a"


def title(words, y=150, size=140) -> str:
    spans = "".join(f'<tspan fill="{"#E0552B" if acc else "#ffffff"}">{_esc(t)}</tspan>' for t, acc in words)
    return (f'<text x="640" y="{y}" text-anchor="middle" font-family="Anton" font-weight="400" font-size="{size}" letter-spacing="2" '
            f'stroke="{INK}" stroke-width="20" stroke-linejoin="round" style="paint-order:stroke">{spans}</text>')


def phone(x, y, w, h, rot=0, clock="1:14") -> str:
    cx, cy, s = x + w / 2, y + h / 2, w / 300
    return (f'<g transform="rotate({rot} {cx} {cy})">'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{40 * s}" fill="{INK}"/>'
            f'<rect x="{x + 14 * s}" y="{y + 14 * s}" width="{w - 28 * s}" height="{h - 28 * s}" rx="{30 * s}" fill="#bfe3ff"/>'
            f'<rect x="{x + 14 * s}" y="{y + 14 * s}" width="{w - 28 * s}" height="{h - 28 * s}" rx="{30 * s}" fill="#ffffff" opacity="0.45"/>'
            f'<text x="{cx}" y="{y + 120 * s}" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="{70 * s}" fill="{INK}">{clock}</text>'
            # a "next video" card with a play triangle
            f'<rect x="{x + 40 * s}" y="{y + 170 * s}" width="{w - 80 * s}" height="{150 * s}" rx="{18 * s}" fill="#7a6fa8"/>'
            f'<path d="M{cx - 22 * s},{y + 215 * s} L{cx + 30 * s},{y + 245 * s} L{cx - 22 * s},{y + 275 * s} Z" fill="#fff"/>'
            f'<rect x="{x + 40 * s}" y="{y + 340 * s}" width="{w - 80 * s}" height="{22 * s}" rx="{11 * s}" fill="#9aa7b8"/>'
            f'<rect x="{x + 40 * s}" y="{y + 375 * s}" width="{(w - 80 * s) * 0.6}" height="{22 * s}" rx="{11 * s}" fill="#9aa7b8"/>'
            '</g>')


def tea(x, y, s=1.0) -> str:
    return (f'<path d="M{x - 60 * s},{y - 50 * s} L{x + 60 * s},{y - 50 * s} L{x + 50 * s},{y + 50 * s} Q{x},{y + 70 * s} {x - 50 * s},{y + 50 * s} Z" fill="#f6ecdf" stroke="{INK}" stroke-width="{6 * s}"/>'
            f'<path d="M{x + 58 * s},{y - 25 * s} q{40 * s},{5 * s} {28 * s},{40 * s} q{-8 * s},{18 * s} {-32 * s},{12 * s}" fill="none" stroke="{INK}" stroke-width="{8 * s}"/>'
            f'<ellipse cx="{x}" cy="{y - 50 * s}" rx="{60 * s}" ry="{12 * s}" fill="#b5703a"/>'
            + "".join(f'<path d="M{x + dx * s},{y - 70 * s} q{-14 * s},{-22 * s} 0,{-44 * s} q{14 * s},{-22 * s} 0,{-44 * s}" fill="none" '
                      f'stroke="#fff8e8" stroke-width="{7 * s}" stroke-linecap="round" opacity="0.9"/>' for dx in (-22, 22)))


def moon(x, y, r) -> str:
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="#f6ecdf"/><circle cx="{x + r * 0.45}" cy="{y - r * 0.3}" r="{r}" fill="#252a35"/>'


def metaphor() -> str:
    bg = ('<rect width="1280" height="720" fill="url(#warm)"/>'
          '<circle cx="860" cy="470" r="360" fill="#dff1ff" opacity="0.35"/><circle cx="860" cy="470" r="230" fill="#ffffff" opacity="0.25"/>')
    art = (big_head(400, 450, 165, LENA, "bored") + phone(720, 200, 300, 520, rot=-6)
           + raised_hand(880, 650, 140, LENA, from_x=760))
    return _doc(bg, art + '<rect width="1280" height="720" fill="url(#vig)"/>',
                title([("JUST ONE ", False), ("MORE.", True)]))


def before_after() -> str:
    defs = ('<defs><filter id="grey"><feColorMatrix type="saturate" values="0.05"/></filter>'
            '<clipPath id="left"><rect width="640" height="720"/></clipPath><clipPath id="right"><rect x="640" width="640" height="720"/></clipPath></defs>')
    bg = ('<rect width="640" height="720" fill="#252a35"/><rect x="640" width="640" height="720" fill="url(#warm)"/>'
          '<circle cx="960" cy="520" r="330" fill="url(#g)" opacity="0.75"/>')
    left = ('<g clip-path="url(#left)">' + moon(90, 300, 40) + '<g filter="url(#grey)">'
            + big_head(260, 500, 135, LENA, "bored") + phone(430, 320, 170, 300, rot=-8) + '</g></g>')
    right = ('<g clip-path="url(#right)">' + big_head(900, 500, 135, LENA, "smile")
             + tea(1140, 560, 1.1) + raised_hand(1120, 640, 135, LENA, from_x=1160) + '</g>')
    divider = '<rect x="635" width="10" height="720" fill="#f6ecdf"/>'
    return _doc(defs + bg, left + right + divider + '<rect width="1280" height="720" fill="url(#vig)"/>',
                title([("STILL ", False), ("UP?", True)], size=150, y=160))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    render_svg(metaphor(), OUT / "thumbnail_C_metaphor.png", 1280, 720)
    render_svg(before_after(), OUT / "thumbnail_D_before_after.png", 1280, 720)
    print("ok")
