"""Video 6 thumbnails, made with the Thumbnail Creative Director brief (docs/strategy/THUMBNAIL_BRIEF.md, owner 2026-12-15)
in the bright channel style (white-outlined "sticker" character, saturated background, red ring + arrow, yellow Anton).
Core insight: we're sure everyone saw our embarrassing moment; far fewer noticed than we think (Gilovich et al. 2000).
  J  spotlight (main)  : Maya in a huge stage spotlight, coffee stain ringed; the people around her look at their phones.
                         "EVERYONE SAW?"
  L  eyes (test)       : Maya, worried, surrounded by big staring eyes (what it feels like). "ALL EYES ON ME?"
  (third concept, not drawn: split "what you think" vs "what happened"; too busy to read in one second.)
Run:  python stories/spotlight_effect_thumbnail_v2.py
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.illustration_kit import render_svg  # noqa: E402
from modules.thumb_kit import big_head  # noqa: E402
from stories.spotlight_effect import MAYA  # noqa: E402
from stories.why_we_stay_up_late_thumbnail_v3 import CYAN, INK, YELLOW, arrow, doc, ring, text  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "data" / "projects" / "spotlight-effect" / "thumbnails"
GRADS = ('<defs><radialGradient id="stage" cx="0.5" cy="0.4" r="0.9"><stop offset="0" stop-color="#4b1d8f"/>'
         '<stop offset="1" stop-color="#14062e"/></radialGradient>'
         '<radialGradient id="red" cx="0.5" cy="0.5" r="0.8"><stop offset="0" stop-color="#ff4d5e"/>'
         '<stop offset="1" stop-color="#7a0a2a"/></radialGradient>'
         '<linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff6c8" stop-opacity="0.95"/>'
         '<stop offset="1" stop-color="#ffd166" stop-opacity="0.35"/></linearGradient></defs>')

CX, CY, R = 640, 410, 140                     # Maya's head: shirt starts ~y 585, stain at ~y 650


def stain(x, y, s=1.0) -> str:
    return (f'<path d="M{x - 38 * s},{y} q{-6 * s},{-30 * s} {24 * s},{-34 * s} q{30 * s},{-14 * s} {44 * s},{12 * s} '
            f'q{26 * s},{10 * s} {8 * s},{34 * s} q{-10 * s},{26 * s} {-40 * s},{18 * s} q{-30 * s},{4 * s} {-36 * s},{-30 * s} Z" fill="#6b3d1f"/>'
            f'<circle cx="{x + 46 * s}" cy="{y + 30 * s}" r="{8 * s}" fill="#6b3d1f"/>'
            f'<circle cx="{x - 30 * s}" cy="{y + 34 * s}" r="{6 * s}" fill="#6b3d1f"/>')


def onlooker(x, y, s=1.0) -> str:
    """A dark figure from behind/side, head down, lit by a phone: they aren't looking at her."""
    return (f'<ellipse cx="{x}" cy="{y + 120 * s}" rx="{95 * s}" ry="{80 * s}" fill="#0d0620"/>'
            f'<circle cx="{x}" cy="{y}" r="{52 * s}" fill="#0d0620"/>'
            f'<rect x="{x - 24 * s}" y="{y + 52 * s}" width="{48 * s}" height="{30 * s}" rx="{6 * s}" fill="{CYAN}"/>'
            f'<ellipse cx="{x}" cy="{y + 30 * s}" rx="{40 * s}" ry="{22 * s}" fill="{CYAN}" opacity="0.35" filter="url(#glow)"/>')


def eye(x, y, r, tx, ty) -> str:
    a = math.atan2(ty - y, tx - x)
    px, py = x + math.cos(a) * r * 0.35, y + math.sin(a) * r * 0.25
    return (f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r * 0.62}" fill="#ffffff" stroke="{INK}" stroke-width="8"/>'
            f'<circle cx="{px}" cy="{py}" r="{r * 0.3}" fill="{INK}"/>'
            f'<circle cx="{px + r * 0.1}" cy="{py - r * 0.1}" r="{r * 0.08}" fill="#ffffff"/>')


def maya(face="worried") -> str:
    sx, sy = CX + R * 0.95, CY - R * 0.15                      # cartoon sweat drop: embarrassment at a glance
    drop = (f'<path d="M{sx},{sy - 45} Q{sx + 30},{sy + 5} {sx},{sy + 20} Q{sx - 30},{sy + 5} {sx},{sy - 45} Z" '
            f'fill="#8fd3ff" stroke="{INK}" stroke-width="6"/>')
    return '<g filter="url(#stk)">' + big_head(CX, CY, R, MAYA, face) + stain(CX + 70, CY + 245) + drop + "</g>"


def spotlight() -> str:
    bg = GRADS + '<rect width="1280" height="720" fill="url(#stage)"/>'
    beam = ('<path d="M560,-20 L720,-20 L1000,720 L280,720 Z" fill="url(#beam)" opacity="0.55"/>'
            '<ellipse cx="640" cy="690" rx="380" ry="70" fill="#fff3b0" opacity="0.5" filter="url(#glow)"/>'
            '<path d="M600,-20 L680,-20 L860,720 L420,720 Z" fill="#fffbe6" opacity="0.35"/>')
    crowd = onlooker(140, 560, 1.0) + onlooker(300, 610, 0.9) + onlooker(1000, 610, 0.9) + onlooker(1150, 560, 1.0)
    marks = ring(CX + 75, CY + 248, 95, 62) + arrow(1000, 420, 820, 590)
    title = text(640, 130, "EVERYONE", 130, "#ffffff", anchor="middle") + \
        f'<text x="1020" y="300" text-anchor="middle" font-family="Anton" font-size="150" fill="{YELLOW}" stroke="{INK}" ' \
        f'stroke-width="18" stroke-linejoin="round" style="paint-order:stroke" transform="rotate(6 1020 300)">SAW?</text>'
    return doc(bg + beam + crowd + maya() + marks + title)


def eyes() -> str:
    bg = GRADS + '<rect width="1280" height="720" fill="url(#red)"/>'
    tx, ty = CX + 70, CY + 245
    ring_eyes = "".join(eye(x, y, r, tx, ty) for x, y, r in
                        [(150, 330, 70), (310, 180, 55), (1130, 330, 70), (970, 180, 55),
                         (150, 560, 60), (1130, 560, 60), (330, 470, 48), (950, 470, 48)])
    marks = ring(CX + 75, CY + 248, 95, 62)
    title = text(640, 125, "ALL EYES ON ME?", 120, YELLOW, anchor="middle")
    return doc(bg + ring_eyes + maya() + marks + title)


if __name__ == "__main__":
    from PIL import Image
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in (("J_spotlight", spotlight), ("L_eyes", eyes)):
        p = OUT / f"thumbnail_{name}.png"
        render_svg(fn(), p, 1280, 720)
        Image.open(p).convert("RGB").save(p.with_suffix(".jpg"), quality=92)
        print(p.with_suffix(".jpg"))
