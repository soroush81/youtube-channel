"""Before/after thumbnail for 'They Probably Liked You More Than You Think' (1280x720)."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.illustration_kit import render_svg, thought_bubble  # noqa: E402
from stories.people_who_never_ask_for_help_thumbnails import _doc  # noqa: E402
from stories.the_liking_gap import JESS, ROOMIE, couch_pair, lying, bed, blanket, SAM  # noqa: E402


FONTS = {"nunito": ("Nunito", 900, 128), "montserrat": ("Montserrat", 900, 112), "anton": ("Anton", 400, 150)}


def thumbnail(with_text=True, font="nunito") -> str:
    defs = ('<defs><filter id="grey"><feColorMatrix type="saturate" values="0.08"/></filter>'
            '<clipPath id="left"><rect width="640" height="720"/></clipPath><clipPath id="right"><rect x="640" width="640" height="720"/></clipPath></defs>')
    bg = ('<rect width="640" height="720" fill="#262b35"/>'
          '<rect x="640" width="640" height="720" fill="url(#warm)"/>')
    sam = ('<g clip-path="url(#left)"><g filter="url(#grey)" transform="translate(-260 -120) scale(1.05)">'
           + bed(300, 760) + lying(SAM, 480, 700, 1.0, "sad") + blanket(560, 720, 820) + '</g>'
           + '<g filter="url(#grey)">' + thought_bubble(300, 300, "Was I weird?", w=380, tail_to=(250, 470)) + '</g></g>')
    jess = ('<g clip-path="url(#right)"><circle cx="960" cy="470" r="300" fill="url(#g)" opacity="0.5"/>'
            '<g transform="translate(70 -107) scale(0.84)">' + couch_pair(JESS, ROOMIE, "laugh", "laugh", x0=700) + '</g></g>')
    divider = '<rect x="634" width="12" height="720" fill="#f2e6d8"/>'
    text = ""
    if with_text:
        fam, weight, size = FONTS[font]
        text = (f'<text x="640" y="150" text-anchor="middle" font-family="{fam}" font-weight="{weight}" font-size="{size}" '
                'stroke="#14161a" stroke-width="16" stroke-linejoin="round" style="paint-order:stroke">'
                '<tspan fill="#ffffff">THEY </tspan><tspan fill="#E0552B">LIKED</tspan><tspan fill="#ffffff"> YOU.</tspan></text>')
    return _doc(defs + bg, sam + jess + divider, text)


if __name__ == "__main__":
    out = Path("data/projects/the-liking-gap/thumbnails"); out.mkdir(parents=True, exist_ok=True)
    render_svg(thumbnail(True), out / "thumbnail.png", 1280, 720)
    render_svg(thumbnail(False), out / "thumbnail_bg.png", 1280, 720)
    print(out)


def thumbnail_b(with_text=True) -> str:
    """Thumbnail B (A/B test, 'bolder but true'): one big worried face + the answer.

    Sam awake in bed, thought bubble "Was I weird?"; Anton title "YOU WEREN'T." (accent in #E0552B).
    In the story Jess thought he was really nice, so the answer is what the video shows.
    """
    bg = '<rect width="1280" height="720" fill="url(#warm)"/><circle cx="420" cy="470" r="380" fill="url(#g)" opacity="0.55"/>'
    art = ('<g transform="translate(-370 -600) scale(1.55)">' + bed(300, 760, w=900) + lying(SAM, 480, 700, 1.0, "sad")
           + blanket(560, 720, 700) + '</g>'
           + '<g transform="translate(400 175) scale(1.45) translate(-360 -150)">' + thought_bubble(360, 150, "Was I weird?", w=430, tail_to=(380, 290)) + '</g>'
           + '<rect width="1280" height="720" fill="url(#vig)"/>')
    text = ""
    if with_text:
        style = ('font-family="Anton" font-weight="400" font-size="180" stroke="#14161a" stroke-width="18" '
                 'stroke-linejoin="round" style="paint-order:stroke"')
        text = (f'<text x="1230" y="420" text-anchor="end" {style} fill="#ffffff">YOU</text>'
                f'<text x="1230" y="620" text-anchor="end" {style} fill="#E0552B">WEREN\'T.</text>')
    return _doc(bg, art, text)


def render_b():
    out = Path("data/projects/the-liking-gap/thumbnails"); out.mkdir(parents=True, exist_ok=True)
    render_svg(thumbnail_b(True), out / "thumbnail_B.png", 1280, 720)
    render_svg(thumbnail_b(False), out / "thumbnail_B_bg.png", 1280, 720)
    return out / "thumbnail_B.png"
