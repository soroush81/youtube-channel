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


def before_after(with_text: bool = True) -> str:
    """Thumbnail C, like video 2: grey 'before' (smiling mask, sad face) | warm 'after' (honest talk on the couch)."""
    from stories.the_liking_gap import couch_pair
    from stories.why_we_say_im_fine import DANI
    defs = ('<defs><filter id="grey"><feColorMatrix type="saturate" values="0.08"/></filter>'
            '<clipPath id="left"><rect width="640" height="720"/></clipPath>'
            '<clipPath id="right"><rect x="640" width="640" height="720"/></clipPath></defs>')
    bg = '<rect width="640" height="720" fill="#262b35"/><rect x="640" width="640" height="720" fill="url(#warm)"/>'
    s, x, y = 1.25, 300, 600
    mx, my, r = 470, 300, 100
    leah = (up(LEAH, x, y, s, "sad")
            + f'<rect x="{mx - 7}" y="{my + r - 8}" width="14" height="150" rx="6" fill="#8a6d58"/>'
            + f'<circle cx="{mx}" cy="{my}" r="{r}" fill="#ffe2b8" stroke="{INK}" stroke-width="9"/>'
              f'<circle cx="{mx - 32}" cy="{my - 20}" r="11" fill="{INK}"/><circle cx="{mx + 32}" cy="{my - 20}" r="11" fill="{INK}"/>'
              f'<path d="M{mx - 50},{my + 20} Q{mx},{my + 70} {mx + 50},{my + 20}" stroke="{INK}" stroke-width="9" stroke-linecap="round" fill="none"/>'
            + f'<path d="M{x + 110 * s},{y + 80 * s} Q{mx + 40},{my + 290} {mx + 4},{my + 215}" stroke="{LEAH["shirt"]}" '
              f'stroke-width="{46 * s}" stroke-linecap="round" fill="none"/><circle cx="{mx}" cy="{my + 205}" r="{27 * s}" fill="{LEAH["skin"]}"/>')
    left = f'<g clip-path="url(#left)"><g filter="url(#grey)">{leah}</g></g>'
    right = ('<g clip-path="url(#right)"><circle cx="960" cy="470" r="300" fill="url(#g)" opacity="0.5"/>'
             '<g transform="translate(70 -107) scale(0.84)">' + couch_pair(LEAH, DANI, "laugh", "smile", x0=700) + '</g>'
             f'<path d="M960,250 c-20,-30 -60,-10 -40,20 l40,40 l40,-40 c20,-30 -20,-50 -40,-20 z" fill="#E0552B"/></g>')
    divider = '<rect x="634" width="12" height="720" fill="#f2e6d8"/>'
    text = ""
    if with_text:
        text = ('<text x="640" y="168" text-anchor="middle" font-family="Anton" font-weight="400" font-size="150" '
                'stroke="#14161a" stroke-width="16" stroke-linejoin="round" style="paint-order:stroke">'
                '<tspan fill="#ffffff">I\'M </tspan><tspan fill="#E0552B">NOT</tspan><tspan fill="#ffffff"> FINE.</tspan></text>')
    return _doc(defs + bg, left + right + divider, text)


def thumbnail_d(with_text: bool = True) -> str:
    """Thumbnail D (A/B test, 'bold but true'): Leah's forced smile with a tear, bubble "I'm fine!", title "SHE'S NOT."

    True to the story: she says she's fine all evening, two weeks after losing her job, then cries in her car.
    """
    bg = '<rect width="1280" height="720" fill="url(#warm)"/><circle cx="420" cy="430" r="400" fill="url(#g)" opacity="0.55"/>'
    s, x, y = 1.75, 430, 470
    art = [up(LEAH, x, y, s, "strain")]
    hx, hy = x, y - 92 * s                         # head centre
    art.append(f'<path d="M{hx + 44 * s},{hy + 10 * s} q{-9 * s},{18 * s} 0,{26 * s} q{9 * s},{-8 * s} 0,{-26 * s} z" fill="#7fb7e0" stroke="{INK}" stroke-width="3"/>')
    bx, by, bw, bh = 40, 40, 400, 130            # speech bubble
    art.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="60" fill="#ffffff" stroke="{INK}" stroke-width="8"/>'
               f'<path d="M{bx + 260},{by + bh - 4} L{bx + 300},{by + bh + 60} L{bx + 320},{by + bh - 4} Z" fill="#ffffff" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>'
               f'<rect x="{bx + 255}" y="{by + bh - 14}" width="70" height="14" fill="#ffffff"/>'
               f'<text x="{bx + bw / 2}" y="{by + 88}" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="64" fill="{INK}">I\'m fine!</text>')
    art.append('<rect width="1280" height="720" fill="url(#vig)"/>')
    text = ""
    if with_text:
        style = ('font-family="Anton" font-weight="400" font-size="200" stroke="#14161a" stroke-width="18" '
                 'stroke-linejoin="round" style="paint-order:stroke"')
        text = (f'<text x="1240" y="320" text-anchor="end" {style} fill="#ffffff">SHE\'S</text>'
                f'<text x="1240" y="560" text-anchor="end" {style} fill="#E0552B">NOT.</text>')
    return _doc(bg, "".join(art), text)


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "data" / "projects" / "why-we-say-im-fine" / "thumbnails"
    out.mkdir(parents=True, exist_ok=True)
    render_svg(thumbnail(True), out / "thumbnail_B.png", 1280, 720)
    render_svg(before_after(True), out / "thumbnail_C.png", 1280, 720)
    print(out)
