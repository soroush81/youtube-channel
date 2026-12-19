"""Bright-style thumbnails for video 7 'Why You Can't Stop Imagining Fake Scenarios (Psychology)' (refresh before release,
owner 2026-12-13: "باشه، برو جلو"). Channel bright style: saturated background in the video's own colour (video 7:
electric lime green; 3 teal, 4 magenta, 5 cobalt, 6 red-orange), white-outlined sticker characters, glow behind the
key object, red ring + arrow, yellow/white tilted Anton with a heavy dark outline.
  L  metaphor     : Noah (violet sweater, like the animation) under ONE huge thought cloud holding a gold trophy:
                    he won the argument... only in his head. "I WON." / "IN MY HEAD"
  M  before_after : diagonal split: cold blue, the imagined fight (storm cloud, Noah worried) vs lime, the real
                    talk (Noah and Lauren smiling). "IT WENT FINE." (true: the real conversation was the easiest one)
Run:  python stories/fake_scenarios_thumbnail_v3.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.illustration_kit import render_svg  # noqa: E402
from modules.thumb_kit import CHEEK, FACES, _eye, _mouth, big_head  # noqa: E402
from stories.why_we_stay_up_late_thumbnail_v3 import CYAN, INK, RED, YELLOW, arrow, doc, ring, text  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "data" / "projects" / "why-we-imagine-fake-scenarios" / "thumbnails"
NOAH = dict(skin="#d9a07a", hair="#2b1d16", shirt="#6c4fd1")
LAUREN = dict(skin="#f1c9a5", hair="#8a4b2a", shirt="#3f7fbf")
LIME = ('<defs><radialGradient id="lime7" cx="0.6" cy="0.45" r="0.85"><stop offset="0" stop-color="#c6ff3d"/>'
        '<stop offset="1" stop-color="#1fa34a"/></radialGradient></defs>')


def noah_head(cx, cy, r, face="calm") -> str:
    """Thumbnail head with Noah's short hair (thumb_kit's big_head has long hood hair)."""
    skin, hair, shirt = NOAH["skin"], NOAH["hair"], NOAH["shirt"]
    eyes, mouth = FACES[face]
    b = [f'<ellipse cx="{cx}" cy="{cy + r * 2.45}" rx="{r * 1.75}" ry="{r * 1.2}" fill="{shirt}"/>',
         f'<rect x="{cx - r * 0.22}" y="{cy + r * 0.8}" width="{r * 0.44}" height="{r * 0.6}" fill="{skin}"/>',
         f'<path d="M{cx - r * 0.34},{cy + r * 1.3} Q{cx},{cy + r * 1.62} {cx + r * 0.34},{cy + r * 1.3}" fill="{skin}"/>',
         f'<ellipse cx="{cx - r * 0.86}" cy="{cy + r * 0.2}" rx="{r * 0.14}" ry="{r * 0.2}" fill="{skin}"/>',
         f'<ellipse cx="{cx + r * 0.86}" cy="{cy + r * 0.2}" rx="{r * 0.14}" ry="{r * 0.2}" fill="{skin}"/>',
         f'<ellipse cx="{cx}" cy="{cy + r * 0.12}" rx="{r * 0.84}" ry="{r * 0.92}" fill="{skin}"/>',
         f'<path d="M{cx - r * 0.88},{cy - r * 0.05} Q{cx - r * 0.95},{cy - r * 0.95} {cx},{cy - r * 0.92} Q{cx + r * 0.98},{cy - r * 0.95} {cx + r * 0.88},{cy - r * 0.05} '
         f'Q{cx + r * 0.6},{cy - r * 0.5} {cx + r * 0.1},{cy - r * 0.45} Q{cx - r * 0.5},{cy - r * 0.55} {cx - r * 0.88},{cy - r * 0.05} Z" fill="{hair}"/>']
    ey = cy + r * 0.2
    b += [_eye(cx - r * 0.34, ey, r, eyes), _eye(cx + r * 0.34, ey, r, eyes)]
    b += [f'<circle cx="{cx + d * r * 0.52}" cy="{cy + r * 0.48}" r="{r * 0.13}" fill="{CHEEK}" opacity="0.7"/>' for d in (-1, 1)]
    b.append(_mouth(cx, cy + r * 0.58, r, mouth))
    return "".join(b)


def cloud(cx, cy, w, h, fill="#ffffff", tail=None) -> str:
    b = []
    for dx, dy, rr in [(-0.38, 0.05, 0.36), (-0.15, -0.22, 0.42), (0.18, -0.2, 0.4), (0.4, 0.05, 0.34), (0.0, 0.18, 0.42), (-0.3, 0.25, 0.3), (0.3, 0.25, 0.3)]:
        b.append(f'<ellipse cx="{cx + dx * w}" cy="{cy + dy * h}" rx="{rr * w * 0.62}" ry="{rr * h}" fill="{fill}"/>')
    if tail:
        tx, ty = tail
        for f, rr in ((0.55, 26), (0.78, 17), (0.95, 11)):
            b.append(f'<circle cx="{cx + (tx - cx) * f}" cy="{cy + h * 0.35 + (ty - cy - h * 0.35) * f}" r="{rr}" fill="{fill}"/>')
    return "".join(b)


def trophy(cx, cy, s=1.0) -> str:
    g_ = "#ffcc2e"
    return (f'<path d="M{cx - 90 * s},{cy - 110 * s} L{cx + 90 * s},{cy - 110 * s} Q{cx + 90 * s},{cy + 10 * s} {cx},{cy + 30 * s} Q{cx - 90 * s},{cy + 10 * s} {cx - 90 * s},{cy - 110 * s} Z" fill="{g_}"/>'
            f'<path d="M{cx - 90 * s},{cy - 85 * s} q-60,0 -50,45 q10,40 60,35" stroke="{g_}" stroke-width="{16 * s}" fill="none"/>'
            f'<path d="M{cx + 90 * s},{cy - 85 * s} q60,0 50,45 q-10,40 -60,35" stroke="{g_}" stroke-width="{16 * s}" fill="none"/>'
            f'<rect x="{cx - 18 * s}" y="{cy + 25 * s}" width="{36 * s}" height="{50 * s}" fill="{g_}"/>'
            f'<rect x="{cx - 70 * s}" y="{cy + 70 * s}" width="{140 * s}" height="{36 * s}" rx="{8 * s}" fill="#b8860b"/>'
            f'<path d="M{cx - 50 * s},{cy - 95 * s} Q{cx - 55 * s},{cy - 30 * s} {cx - 20 * s},{cy}" stroke="#fff6c2" stroke-width="{12 * s}" fill="none" stroke-linecap="round"/>')


def metaphor() -> str:
    bg = LIME + '<rect width="1280" height="720" fill="url(#lime7)"/>'
    glow = f'<ellipse cx="900" cy="250" rx="330" ry="200" fill="{YELLOW}" opacity="0.55" filter="url(#glow)"/>'
    think = '<g filter="url(#stk)">' + cloud(900, 240, 560, 330, tail=(860, 470)) + "</g>" + trophy(900, 250, 1.1)
    noah = '<g filter="url(#stk)">' + noah_head(860, 525, 115, "happy") + "</g>"
    marks = ring(900, 245, 150, 135) + arrow(470, 300, 690, 270)
    title = text(40, 230, "I WON.", 190, "#ffffff", rot=-4) + text(40, 420, "(IN MY", 130, YELLOW, rot=-4) + text(40, 560, "HEAD)", 150, YELLOW, rot=-4)
    return doc(bg + glow + think + noah + marks + title)


def before_after() -> str:
    bg = (LIME + '<rect width="1280" height="720" fill="url(#lime7)"/>'
          '<path d="M0,0 L740,0 L520,720 L0,720 Z" fill="url(#cold)"/>'
          '<path d="M740,0 L770,0 L550,720 L520,720 Z" fill="#ffffff"/>')
    storm = (cloud(300, 220, 440, 220, fill="#5a6378")
             + f'<polyline points="360,300 320,380 370,380 330,450" stroke="{YELLOW}" stroke-width="18" fill="none" stroke-linejoin="round"/>')
    left = storm + '<g filter="url(#stk)">' + noah_head(250, 520, 105, "worried") + "</g>"
    glow = f'<ellipse cx="1000" cy="500" rx="280" ry="220" fill="{YELLOW}" opacity="0.5" filter="url(#glow)"/>'
    right = ('<g filter="url(#stk)">' + big_head(1130, 470, 95, LAUREN, "smile") + "</g>"
             + '<g filter="url(#stk)">' + noah_head(880, 500, 105, "happy") + "</g>")
    title = text(640, 150, "IT WENT", 130, "#ffffff", anchor="middle", sw=22) + text(640, 280, "FINE.", 140, YELLOW, anchor="middle", sw=22)
    marks = ring(300, 260, 250, 150) + arrow(560, 600, 760, 560)
    return doc(bg + left + glow + right + marks + title)


if __name__ == "__main__":
    from PIL import Image
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in (("L_bright_metaphor", metaphor), ("M_bright_before_after", before_after)):
        p = OUT / f"thumbnail_{name}.png"
        render_svg(fn(), p, 1280, 720)
        Image.open(p).convert("RGB").save(p.with_suffix(".jpg"), quality=92)
    print("ok")
