"""Bright-style thumbnails for video 8 'Why "Just Focus" Doesn't Work for Adults With ADHD' (animated refresh before
release, owner 2026-12-13). Video 8's own colour: electric violet (3 teal, 4 magenta, 5 cobalt, 6 red-orange, 7 lime).
White-outlined sticker characters, glow behind the key object, red ring + arrow, yellow/white tilted Anton.
  N  metaphor     : Ellie (teal sweater, like the animation) in front of ONE huge brick wall with a tiny "Send" button
                    on top: the five-minute email that felt like a wall. "NOT" / "LAZY."
  O  before_after : diagonal split: cold blue, Ellie worried at "Hi Mark." with a LAZY label vs violet, Ellie and Ben
                    smiling, "Sent ✓". "IT TOOK" / "ONE LINE." (true: "Read me the first line." got it sent)
Run:  python stories/adhd_just_focus_thumbnail_v3.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.illustration_kit import render_svg  # noqa: E402
from modules.thumb_kit import CHEEK, FACES, _eye, _mouth, big_head  # noqa: E402
from stories.why_we_stay_up_late_thumbnail_v3 import INK, RED, YELLOW, arrow, doc, ring, text  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "data" / "projects" / "adhd-just-focus" / "thumbnails"
ELLIE = dict(skin="#f0c4a0", hair="#7a4a2a", shirt="#2fae8a")
BEN = dict(skin="#b9825c", hair="#2a1a12", shirt="#4f6f9f")
VIOLET = ('<defs><radialGradient id="vio8" cx="0.6" cy="0.45" r="0.85"><stop offset="0" stop-color="#b56bff"/>'
          '<stop offset="1" stop-color="#4a12b8"/></radialGradient></defs>')


def ben_head(cx, cy, r, face="calm") -> str:
    """Thumbnail head with Ben's curly hair."""
    skin, hair, shirt = BEN["skin"], BEN["hair"], BEN["shirt"]
    eyes, mouth = FACES[face]
    b = [f'<ellipse cx="{cx}" cy="{cy + r * 2.45}" rx="{r * 1.75}" ry="{r * 1.2}" fill="{shirt}"/>',
         f'<rect x="{cx - r * 0.22}" y="{cy + r * 0.8}" width="{r * 0.44}" height="{r * 0.6}" fill="{skin}"/>',
         f'<ellipse cx="{cx - r * 0.86}" cy="{cy + r * 0.2}" rx="{r * 0.14}" ry="{r * 0.2}" fill="{skin}"/>',
         f'<ellipse cx="{cx + r * 0.86}" cy="{cy + r * 0.2}" rx="{r * 0.14}" ry="{r * 0.2}" fill="{skin}"/>']
    for dx, dy in [(-0.8, -0.2), (-0.62, -0.62), (-0.25, -0.85), (0.15, -0.9), (0.52, -0.7), (0.8, -0.3), (-0.4, -0.45), (0.3, -0.5)]:
        b.append(f'<circle cx="{cx + dx * r}" cy="{cy + dy * r}" r="{r * 0.34}" fill="{hair}"/>')
    b.append(f'<ellipse cx="{cx}" cy="{cy + r * 0.18}" rx="{r * 0.8}" ry="{r * 0.86}" fill="{skin}"/>')
    for dx in (-0.45, -0.1, 0.25, 0.55):
        b.append(f'<circle cx="{cx + dx * r}" cy="{cy - r * 0.6}" r="{r * 0.26}" fill="{hair}"/>')
    ey = cy + r * 0.22
    b += [_eye(cx - r * 0.32, ey, r, eyes), _eye(cx + r * 0.32, ey, r, eyes)]
    b += [f'<circle cx="{cx + d * r * 0.5}" cy="{cy + r * 0.5}" r="{r * 0.13}" fill="{CHEEK}" opacity="0.6"/>' for d in (-1, 1)]
    b.append(_mouth(cx, cy + r * 0.6, r, mouth))
    return "".join(b)


def wall(x, y, cols, rows, bw=118, bh=58) -> str:
    b = []
    for r in range(rows):
        off = bw / 2 if r % 2 else 0
        for c in range(cols + 1):
            bx = x + c * bw - off
            w = bw - 6
            if bx < x:
                w -= x - bx
                bx = x
            if bx + w > x + cols * bw:
                w = x + cols * bw - bx
            if w > 8:
                b.append(f'<rect x="{bx:.0f}" y="{y + r * bh}" width="{w:.0f}" height="{bh - 6}" rx="6" fill="#d9773f" stroke="#9c4a22" stroke-width="4"/>')
    return "".join(b)


def send_btn(cx, cy, s=1.0, label="Send", fill="#2f80ed") -> str:
    w, h = 190 * s, 74 * s
    return (f'<rect x="{cx - w / 2}" y="{cy - h / 2}" width="{w}" height="{h}" rx="{h / 2}" fill="{fill}"/>'
            f'<text x="{cx}" y="{cy + 14 * s}" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="{40 * s}" fill="#fff">{label}</text>')


def laptop(cx, cy, s, typed, label="Send", fill="#2f80ed") -> str:
    w, h = 420 * s, 270 * s
    return (f'<rect x="{cx - w / 2 - 16 * s}" y="{cy - h / 2 - 16 * s}" width="{w + 32 * s}" height="{h + 32 * s}" rx="{18 * s}" fill="#2b2f3a"/>'
            f'<rect x="{cx - w / 2}" y="{cy - h / 2}" width="{w}" height="{h}" rx="{6 * s}" fill="#ffffff"/>'
            f'<text x="{cx - w / 2 + 26 * s}" y="{cy - h / 2 + 80 * s}" font-family="Nunito" font-weight="900" font-size="{46 * s}" fill="{INK}">{typed}</text>'
            + send_btn(cx + w / 2 - 110 * s, cy + h / 2 - 50 * s, 0.85 * s, label, fill))


def lazy_tag(cx, cy, rot=-8) -> str:
    return (f'<g transform="translate({cx} {cy}) rotate({rot})"><rect x="-120" y="-50" width="240" height="100" rx="10" fill="{RED}" stroke="#ffffff" stroke-width="6"/>'
            f'<text x="0" y="28" text-anchor="middle" font-family="Anton" font-size="78" fill="#fff">LAZY</text></g>')


def metaphor() -> str:
    bg = VIOLET + '<rect width="1280" height="720" fill="url(#vio8)"/>'
    glow = f'<ellipse cx="930" cy="130" rx="260" ry="140" fill="{YELLOW}" opacity="0.6" filter="url(#glow)"/>'
    brick = '<g filter="url(#stk)">' + wall(640, 200, 5, 9) + "</g>"
    btn = '<g filter="url(#stk)">' + send_btn(930, 150, 1.15) + "</g>"
    ellie = '<g filter="url(#stk)">' + big_head(520, 470, 120, ELLIE, "worried") + "</g>"
    marks = ring(930, 150, 150, 80) + arrow(560, 120, 770, 140)
    title = text(40, 250, "NOT", 190, "#ffffff", rot=-4) + text(30, 450, "LAZY.", 200, YELLOW, rot=-4)
    return doc(bg + glow + brick + btn + ellie + marks + title)


def before_after() -> str:
    bg = (VIOLET + '<rect width="1280" height="720" fill="url(#vio8)"/>'
          '<path d="M0,0 L740,0 L520,720 L0,720 Z" fill="url(#cold)"/>'
          '<path d="M740,0 L770,0 L550,720 L520,720 Z" fill="#ffffff"/>')
    left = (laptop(300, 330, 0.8, "Hi Mark.") + '<g filter="url(#stk)">' + big_head(220, 560, 100, ELLIE, "worried") + "</g>"
            + lazy_tag(430, 520))
    glow = f'<ellipse cx="1000" cy="470" rx="300" ry="230" fill="{YELLOW}" opacity="0.5" filter="url(#glow)"/>'
    right = (laptop(1030, 330, 0.75, "Hi Mark,", "Sent ✓", "#1fa34a")
             + '<g filter="url(#stk)">' + ben_head(1160, 560, 92, "happy") + "</g>"
             + '<g filter="url(#stk)">' + big_head(900, 570, 100, ELLIE, "smile") + "</g>")
    title = text(640, 130, "IT TOOK", 120, "#ffffff", anchor="middle", sw=22) + text(640, 250, "ONE LINE.", 130, YELLOW, anchor="middle", sw=22)
    marks = ring(1110, 380, 120, 60) + arrow(640, 470, 960, 400)
    return doc(bg + left + glow + right + marks + title)


if __name__ == "__main__":
    from PIL import Image
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in (("N_bright_metaphor", metaphor), ("O_bright_before_after", before_after)):
        p = OUT / f"thumbnail_{name}.png"
        render_svg(fn(), p, 1280, 720)
        Image.open(p).convert("RGB").save(p.with_suffix(".jpg"), quality=92)
    print("ok")
