"""Bright-style thumbnails (owner, 2026-12-13: video 4 stalled at CTR 3.2%, old cream/grey style) for videos 3 and 4,
in the style of video 5's E (saturated background, white-outlined "sticker" character, red ring + arrow, yellow Anton).
Each video gets its own background colour so the channel page isn't all blue.
  video 4  H : Claire, worried, phone with an unsent "Hey! Thought of you" and a big Send button (ringed); "SEND IT?"
  video 3  I : Leah, sad, holding a smiley mask on a stick in front of her (ringed); "I'M "FINE.""
Run:  python stories/bright_thumbnails_v3_v4.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.illustration_kit import render_svg  # noqa: E402
from modules.thumb_kit import big_head, raised_hand  # noqa: E402
from stories.why_we_dont_reach_out import CLAIRE  # noqa: E402
from stories.why_we_say_im_fine import LEAH  # noqa: E402
from stories.why_we_stay_up_late_thumbnail_v3 import CYAN, INK, RED, YELLOW, arrow, doc, ring, text  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent / "data" / "projects"
GRADS = ('<defs><radialGradient id="mag" cx="0.6" cy="0.55" r="0.85"><stop offset="0" stop-color="#c13cff"/>'
         '<stop offset="1" stop-color="#3a0a6b"/></radialGradient>'
         '<radialGradient id="teal" cx="0.6" cy="0.55" r="0.85"><stop offset="0" stop-color="#00c2a8"/>'
         '<stop offset="1" stop-color="#03384a"/></radialGradient></defs>')


def msg_phone(x, y, w, h, rot=0) -> str:
    s, cx = w / 300, x + w / 2
    return (f'<g transform="rotate({rot} {cx} {y + h / 2})">'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{40 * s}" fill="{INK}"/>'
            f'<rect x="{x + 14 * s}" y="{y + 14 * s}" width="{w - 28 * s}" height="{h - 28 * s}" rx="{30 * s}" fill="#f4f7ff"/>'
            f'<rect x="{x + 36 * s}" y="{y + 60 * s}" width="{w - 72 * s}" height="{210 * s}" rx="{22 * s}" fill="#dfe6f5"/>'
            f'<text x="{x + 58 * s}" y="{y + 118 * s}" font-family="Nunito" font-weight="900" font-size="{44 * s}" fill="{INK}">Hey!</text>'
            f'<text x="{x + 58 * s}" y="{y + 172 * s}" font-family="Nunito" font-weight="900" font-size="{44 * s}" fill="{INK}">Thought</text>'
            f'<text x="{x + 58 * s}" y="{y + 226 * s}" font-family="Nunito" font-weight="900" font-size="{44 * s}" fill="{INK}">of you :)</text>'
            f'<rect x="{x + 60 * s}" y="{y + h - 170 * s}" width="{w - 120 * s}" height="{90 * s}" rx="{45 * s}" fill="#2f7bff"/>'
            f'<text x="{cx}" y="{y + h - 110 * s}" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="{48 * s}" fill="#fff">SEND</text>'
            '</g>')


def smiley_mask(cx, cy, r) -> str:
    return (f'<rect x="{cx - 9}" y="{cy + r - 5}" width="18" height="260" fill="#8a5a3a"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#ffffff" stroke="{INK}" stroke-width="10"/>'
            f'<circle cx="{cx - r * 0.33}" cy="{cy - r * 0.2}" r="{r * 0.1}" fill="{INK}"/>'
            f'<circle cx="{cx + r * 0.33}" cy="{cy - r * 0.2}" r="{r * 0.1}" fill="{INK}"/>'
            f'<path d="M{cx - r * 0.5},{cy + r * 0.2} Q{cx},{cy + r * 0.75} {cx + r * 0.5},{cy + r * 0.2}" fill="none" '
            f'stroke="{INK}" stroke-width="12" stroke-linecap="round"/>')


def stars(pts) -> str:
    return "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ffffff" opacity="0.7"/>' for x, y, r in pts)


def video4() -> str:
    bg = GRADS + '<rect width="1280" height="720" fill="url(#mag)"/>' + stars([(90, 340, 4), (620, 60, 3), (1230, 420, 4)])
    glow = f'<ellipse cx="910" cy="430" rx="250" ry="300" fill="{CYAN}" opacity="0.45" filter="url(#glow)"/>'
    claire = '<g filter="url(#stk)">' + big_head(450, 450, 175, CLAIRE, "worried") + "</g>"
    ph = ('<g filter="url(#stk)">' + msg_phone(770, 190, 290, 520, rot=7)
          + raised_hand(900, 660, 145, CLAIRE, from_x=760) + "</g>")
    marks = ring(905, 600, 135, 60) + arrow(1180, 400, 1060, 560)
    title = text(40, 160, "SEND", 160, YELLOW, rot=-4) + text(40, 290, "IT?", 130, "#ffffff", rot=-4)
    return doc(bg + glow + claire + ph + marks + title)


def video3() -> str:
    bg = GRADS + '<rect width="1280" height="720" fill="url(#teal)"/>'
    glow = '<ellipse cx="820" cy="380" rx="260" ry="260" fill="#fff3b0" opacity="0.45" filter="url(#glow)"/>'
    leah = '<g filter="url(#stk)">' + big_head(470, 450, 175, LEAH, "sad") + "</g>"
    mask = ('<g filter="url(#stk)">' + smiley_mask(860, 360, 150)
            + raised_hand(860, 640, 140, LEAH, from_x=820) + "</g>")
    marks = ring(860, 360, 195, 185, w=14) + arrow(1200, 620, 1040, 470)
    title = text(40, 160, "I'M", 150, "#ffffff", rot=-4) + text(40, 300, "“FINE.”", 140, YELLOW, rot=-4)
    return doc(bg + glow + leah + mask + marks + title)


if __name__ == "__main__":
    from PIL import Image
    for vid, name, fn in (("why-we-dont-reach-out", "H_bright", video4), ("why-we-say-im-fine", "I_bright", video3)):
        p = ROOT / vid / "thumbnails" / f"thumbnail_{name}.png"
        p.parent.mkdir(parents=True, exist_ok=True)
        render_svg(fn(), p, 1280, 720)
        Image.open(p).convert("RGB").save(p.with_suffix(".jpg"), quality=92)
        print(p.with_suffix(".jpg"))
