"""Video 6 thumbnail N (owner, 2026-12-15: "بهترش میتونی بکنی"): M, made richer.
  - a real stage: red velvet curtains, a lit floor spot, dust in the beam, dark vignette
  - Maya: brows, sweat drop and rim light carry the emotion (hands were tried and read as waving: removed)
  - the people around her drawn properly (hair, shoulders), faces lit cyan from below by their phones, heads down
Run:  python stories/spotlight_effect_thumbnail_v4.py
"""
from __future__ import annotations

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.illustration_kit import render_svg  # noqa: E402
from modules.thumb_kit import _mix, big_head2  # noqa: E402
from stories.spotlight_effect import MAYA  # noqa: E402
from stories.spotlight_effect_thumbnail_v2 import CX, CY, OUT, R, stain  # noqa: E402
from stories.why_we_stay_up_late_thumbnail_v3 import CYAN, INK, YELLOW, arrow, doc, ring, text  # noqa: E402

DEFS = ('<defs><radialGradient id="stage2" cx="0.5" cy="0.45" r="0.85"><stop offset="0" stop-color="#5a24a8"/>'
        '<stop offset="1" stop-color="#12052a"/></radialGradient>'
        '<linearGradient id="beam2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff8d6" stop-opacity="0.9"/>'
        '<stop offset="1" stop-color="#ffcf5a" stop-opacity="0.25"/></linearGradient>'
        '<linearGradient id="curt" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#5e0a1f"/>'
        '<stop offset="0.5" stop-color="#b3173a"/><stop offset="1" stop-color="#5e0a1f"/></linearGradient>'
        '<radialGradient id="vig2" cx="0.5" cy="0.5" r="0.75"><stop offset="0.55" stop-color="#000" stop-opacity="0"/>'
        '<stop offset="1" stop-color="#000" stop-opacity="0.55"/></radialGradient>'
        '<radialGradient id="phoneglow"><stop offset="0" stop-color="#3DE0FF" stop-opacity="0.8"/>'
        '<stop offset="1" stop-color="#3DE0FF" stop-opacity="0"/></radialGradient></defs>')


def curtain(x0, w, flip=False) -> str:
    folds = "".join(f'<rect x="{x0 + i * w / 4}" y="-10" width="{w / 4}" height="740" fill="url(#curt)"/>' for i in range(4))
    edge = x0 + (0 if flip else w)
    return folds + f'<rect x="{edge - 6}" y="-10" width="12" height="740" fill="#2a0410" opacity="0.6"/>'


def onlooker2(x, y, s, hair, skin, face_left=False) -> str:
    """Head bowed over a glowing phone; cyan light from below; nobody is looking at her."""
    d = -1 if face_left else 1
    body = (f'<path d="M{x - 120 * s},{y + 260 * s} Q{x - 115 * s},{y + 95 * s} {x},{y + 85 * s} '
            f'Q{x + 115 * s},{y + 95 * s} {x + 120 * s},{y + 260 * s} Z" fill="#1b0f33"/>')
    head = (f'<ellipse cx="{x + d * 8 * s}" cy="{y + 10 * s}" rx="{58 * s}" ry="{64 * s}" fill="{_mix(skin, 0.55)}"/>'
            # face lit from below by the phone
            f'<ellipse cx="{x + d * 14 * s}" cy="{y + 56 * s}" rx="{34 * s}" ry="{16 * s}" fill="{CYAN}" opacity="0.3"/>'
            f'<path d="M{x - 62 * s},{y + 5 * s} Q{x - 55 * s},{y - 70 * s} {x + 5 * s},{y - 62 * s} '
            f'Q{x + 66 * s},{y - 58 * s} {x + 64 * s},{y + 5 * s} Q{x + d * 20 * s},{y - 22 * s} {x - 62 * s},{y + 5 * s} Z" fill="{hair}"/>'
            # closed, downcast eye
            f'<path d="M{x + d * 14 * s},{y + 18 * s} q{d * 10 * s},{6 * s} {d * 20 * s},0" stroke="#0d0620" '
            f'stroke-width="{5 * s}" fill="none" stroke-linecap="round"/>')
    phone = (f'<circle cx="{x + d * 30 * s}" cy="{y + 110 * s}" r="{90 * s}" fill="url(#phoneglow)"/>'
             f'<rect x="{x + d * 30 * s - 24 * s}" y="{y + 90 * s}" width="{48 * s}" height="{30 * s}" rx="{6 * s}" '
             f'fill="#d9fbff" transform="rotate({d * -12} {x + d * 30 * s} {y + 105 * s})"/>'
             f'<ellipse cx="{x + d * 30 * s}" cy="{y + 128 * s}" rx="{26 * s}" ry="{12 * s}" fill="{_mix(skin, 0.55)}"/>')
    rim = (f'<path d="M{x - 120 * s},{y + 255 * s} Q{x - 115 * s},{y + 95 * s} {x},{y + 85 * s}" stroke="#8a6bff" '
           f'stroke-width="{4 * s}" fill="none" opacity="0.6"/>')
    return body + rim + head + phone


def hand(x, y, s, skin, rot=0) -> str:
    fingers = "".join(f'<rect x="{x - 34 * s + i * 18 * s}" y="{y - 46 * s - (8 if i in (1, 2) else 0) * s}" width="{16 * s}" '
                      f'height="{46 * s}" rx="{8 * s}" fill="{skin}"/>' for i in range(4))
    return (f'<g transform="rotate({rot} {x} {y})">{fingers}'
            f'<ellipse cx="{x - 6 * s}" cy="{y}" rx="{40 * s}" ry="{34 * s}" fill="{skin}"/>'
            f'<ellipse cx="{x + 34 * s}" cy="{y + 2 * s}" rx="{12 * s}" ry="{24 * s}" fill="{skin}" transform="rotate(-30 {x + 34 * s} {y})"/>'
            f'<path d="M{x - 30 * s},{y - 4 * s} q{24 * s},{8 * s} {44 * s},0" stroke="{_mix(skin, 0.25)}" stroke-width="{3 * s}" fill="none"/></g>')


def maya_pose() -> str:
    skin, shirt = MAYA["skin"], MAYA["shirt"]
    arm_l = f'<path d="M{CX - 250},{760} Q{CX - 250},{CY + 230} {CX - 120},{CY + 170}" stroke="{_mix(shirt, 0.08)}" stroke-width="70" fill="none" stroke-linecap="round"/>'
    arm_r = f'<path d="M{CX + 260},{760} Q{CX + 250},{CY + 330} {CX + 165},{CY + 268}" stroke="{_mix(shirt, 0.08)}" stroke-width="70" fill="none" stroke-linecap="round"/>'
    return ('<g filter="url(#stk)">'
            + big_head2(CX, CY, R, MAYA, "worried", rim=CYAN, sweat=True)
            + stain(CX + 70, CY + 245)
            + "</g>")


def thumb() -> str:
    rnd = random.Random(6)
    bg = DEFS + '<rect width="1280" height="720" fill="url(#stage2)"/>' + curtain(-20, 180) + curtain(1120, 180, flip=True)
    beam = ('<path d="M555,-20 L725,-20 L1010,720 L270,720 Z" fill="url(#beam2)" opacity="0.6"/>'
            '<path d="M600,-20 L680,-20 L860,720 L420,720 Z" fill="#fffbe6" opacity="0.3"/>'
            '<ellipse cx="640" cy="700" rx="400" ry="70" fill="#fff0a8" opacity="0.6" filter="url(#glow)"/>')
    dust = "".join(f'<circle cx="{rnd.uniform(420, 860)}" cy="{rnd.uniform(40, 560)}" r="{rnd.uniform(1.5, 4)}" '
                   f'fill="#fffbe6" opacity="{rnd.uniform(0.3, 0.8):.2f}"/>' for _ in range(40))
    crowd = (onlooker2(150, 520, 0.95, "#1c1410", "#8d5a3b", face_left=False)
             + onlooker2(1130, 520, 0.95, "#6b4a2b", "#e0ac86", face_left=True)
             + onlooker2(330, 590, 0.8, "#3a2a20", "#d9a07a") + onlooker2(950, 590, 0.8, "#1f1611", "#c68a5e", face_left=True))
    marks = ring(CX + 75, CY + 248, 98, 64) + arrow(1010, 420, 830, 585)
    title = text(640, 130, "EVERYONE", 130, "#ffffff", anchor="middle") + \
        f'<text x="1020" y="300" text-anchor="middle" font-family="Anton" font-size="150" fill="{YELLOW}" stroke="{INK}" ' \
        f'stroke-width="18" stroke-linejoin="round" style="paint-order:stroke" transform="rotate(6 1020 300)">SAW?</text>'
    return doc(bg + beam + dust + crowd + maya_pose() + '<rect width="1280" height="720" fill="url(#vig2)"/>' + marks + title)


if __name__ == "__main__":
    from PIL import Image
    p = OUT / "thumbnail_N_spotlight_stage.png"
    render_svg(thumb(), p, 1280, 720)
    Image.open(p).convert("RGB").save(p.with_suffix(".jpg"), quality=92)
    print(p.with_suffix(".jpg"))
