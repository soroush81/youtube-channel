"""Thumbnail B for 'Why We Say "I'm Fine" When We're Not' (1280x720), in the channel's warm style.

Same idea as thumbnail A (Leah holding a smiling mask in front of her real face), but with the
warm background and the heavy outlined Anton title used on videos 1 and 2.
Run:  python stories/why_we_say_im_fine_thumbnail.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.illustration_kit import render_svg  # noqa: E402
from stories.people_who_never_ask_for_help_thumbnails import _doc  # noqa: E402
from stories.why_we_say_im_fine import LEAH, up  # noqa: E402

INK = "#2a2420"


def thumbnail(with_text: bool = True) -> str:
    bg = '<rect width="1280" height="720" fill="url(#warm)"/><circle cx="960" cy="380" r="420" fill="url(#g)" opacity="0.55"/>'
    s, x, y = 1.4, 820, 640                       # Leah: shoulder line at y, real (sad) face visible
    art = [up(LEAH, x, y, s, "sad")]
    mx, my, r = 1080, 235, 130                    # the smiling mask, held up beside her face
    art.append(f'<rect x="{mx - 8}" y="{my + r - 10}" width="16" height="190" rx="7" fill="#8a6d58"/>')
    art.append(f'<circle cx="{mx}" cy="{my}" r="{r}" fill="#ffe2b8" stroke="{INK}" stroke-width="10"/>'
               f'<circle cx="{mx - 40}" cy="{my - 25}" r="13" fill="{INK}"/><circle cx="{mx + 40}" cy="{my - 25}" r="13" fill="{INK}"/>'
               f'<path d="M{mx - 62},{my + 25} Q{mx},{my + 88} {mx + 62},{my + 25}" stroke="{INK}" stroke-width="11" stroke-linecap="round" fill="none"/>')
    art.append(f'<path d="M{x + 110 * s},{y + 80 * s} Q{mx + 40},{my + 330} {mx + 4},{my + 250}" stroke="{LEAH["shirt"]}" '
               f'stroke-width="{46 * s}" stroke-linecap="round" fill="none"/><circle cx="{mx}" cy="{my + 240}" r="{27 * s}" fill="{LEAH["skin"]}"/>')
    art.append('<rect width="1280" height="720" fill="url(#vig)"/>')
    text = ""
    if with_text:
        style = ('font-family="Anton" font-weight="400" font-size="210" stroke="#14161a" stroke-width="18" '
                 'stroke-linejoin="round" style="paint-order:stroke"')
        text = (f'<text x="70" y="300" {style} fill="#ffffff">I\'M</text>'
                f'<text x="70" y="540" {style} fill="#E0552B">FINE.</text>')
    return _doc(bg, "".join(art), text)


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "data" / "projects" / "why-we-say-im-fine" / "thumbnails"
    out.mkdir(parents=True, exist_ok=True)
    render_svg(thumbnail(True), out / "thumbnail_B.png", 1280, 720)
    print(out / "thumbnail_B.png")
