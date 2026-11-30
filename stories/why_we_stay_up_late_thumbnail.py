"""Thumbnail for 'Why We Stay Up Late When We're Exhausted' (1280x720), in the channel's warm style.

Lena under her blanket, face lit by the phone, bedside clock 1:14; heavy outlined Anton title
"JUST ONE MORE." (accent word in #E0552B).
Run:  python stories/why_we_stay_up_late_thumbnail.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.illustration_kit import render_svg  # noqa: E402
from stories.people_who_never_ask_for_help_thumbnails import _doc  # noqa: E402
from stories.why_we_stay_up_late import LENA, up  # noqa: E402

INK = "#2a2420"


def thumbnail(with_text: bool = True) -> str:
    bg = '<rect width="1280" height="720" fill="url(#warm)"/><circle cx="930" cy="400" r="430" fill="url(#g)" opacity="0.6"/>'
    s, x, y = 1.45, 900, 500
    art = ['<rect x="620" y="300" width="560" height="230" rx="90" fill="#fbe6cf" stroke="#2a2420" stroke-width="6"/>',  # pillow
           up(LENA, x, y, s, "sad")]
    # phone held up beside her, glowing onto her face
    px, py = 1110, 660
    art.append(f'<path d="M{x + 100 * s},{y + 90 * s} Q{px - 40},{py + 40} {px - 20},{py - 30}" stroke="{LENA["shirt"]}" stroke-width="{44 * s}" stroke-linecap="round" fill="none"/>'
               f'<ellipse cx="{px - 10}" cy="{py - 20}" rx="40" ry="50" fill="{LENA["skin"]}"/>')
    art.append(f'<circle cx="{px}" cy="{py - 120}" r="200" fill="#ffffff" opacity="0.1"/>'
               f'<rect x="{px - 70}" y="{py - 150}" width="140" height="230" rx="22" fill="#14161a" stroke="{INK}" stroke-width="6"/>'
               f'<rect x="{px - 58}" y="{py - 138}" width="116" height="206" rx="16" fill="#e8f1fb"/>')
    # blanket
    art.append('<path d="M560,680 Q930,630 1300,680 L1300,720 L560,720 Z" fill="#4b4f72" stroke="#2a2420" stroke-width="6"/>')
    # bedside clock
    art.append('<rect x="1050" y="90" width="200" height="96" rx="18" fill="#14161a" stroke="#2a2420" stroke-width="6"/>'
               '<text x="1150" y="160" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="62" fill="#ff8a5c">1:14</text>')
    art.append('<rect width="1280" height="720" fill="url(#vig)"/>')
    text = ""
    if with_text:
        style = ('font-family="Anton" font-weight="400" font-size="190" stroke="#14161a" stroke-width="18" '
                 'stroke-linejoin="round" style="paint-order:stroke"')
        text = (f'<text x="60" y="250" {style} fill="#ffffff">JUST ONE</text>'
                f'<text x="60" y="470" {style} fill="#E0552B">MORE.</text>')
    return _doc(bg, "".join(art), text)


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "data" / "projects" / "why-we-stay-up-late" / "thumbnails"
    out.mkdir(parents=True, exist_ok=True)
    render_svg(thumbnail(True), out / "thumbnail_A.png", 1280, 720)
    render_svg(thumbnail(False), out / "thumbnail_A_bg.png", 1280, 720)
    print(out / "thumbnail_A.png")
