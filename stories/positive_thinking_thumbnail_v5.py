"""Bright-style thumbnails for video 9 (animated refresh, owner 2026-12-13). Video 9's own colour: warm amber
(3 teal, 4 magenta, 5 cobalt, 6 red-orange, 7 lime, 8 violet). Sticker characters, glow behind the key object,
red ring + arrow, white/yellow tilted Anton with a heavy dark outline.
  P  metaphor     : Nora (teal sweater, like the animation) under ONE huge glowing thought cloud holding her bakery.
                    "STUCK IN" / "THE DREAM"  (true: two years of dreaming, no step)
  Q  before_after : cold blue, Nora asleep dreaming vs amber, Nora at her market table with loaves and the "If..." note.
                    "IT STARTED" / "WITH IF."  (true: the if-then note got her baking)
Run:  python stories/positive_thinking_thumbnail_v5.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.illustration_kit import render_svg  # noqa: E402
from modules.thumb_kit import big_head  # noqa: E402
from stories.fake_scenarios_thumbnail_v3 import cloud  # noqa: E402
from stories.why_we_stay_up_late_thumbnail_v3 import INK, YELLOW, arrow, doc, ring, text  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "data" / "projects" / "positive-thinking" / "thumbnails"
NORA = dict(skin="#e8b896", hair="#5a3a22", shirt="#1f9fb8")
AMBER = ('<defs><radialGradient id="amb9" cx="0.6" cy="0.45" r="0.85"><stop offset="0" stop-color="#ffc23d"/>'
         '<stop offset="1" stop-color="#e86a00"/></radialGradient></defs>')


def loaf(x, y, s=1.0) -> str:
    return (f'<g transform="translate({x} {y}) scale({s})"><ellipse cx="0" cy="0" rx="70" ry="40" fill="#c8742a"/>'
            '<ellipse cx="0" cy="-8" rx="60" ry="28" fill="#eaa557"/>'
            + "".join(f'<path d="M{-36 + k * 24},-22 q10,12 0,26" stroke="#9c5a1c" stroke-width="6" fill="none" stroke-linecap="round"/>' for k in range(4))
            + "</g>")


def shop(cx, cy, s=1.0) -> str:
    b = ['<rect x="-210" y="-90" width="420" height="230" fill="#fff1dc"/>']
    for k in range(8):
        b.append(f'<path d="M{-210 + k * 52.5},-90 l52.5,0 l-4,50 q-22,16 -44,0 Z" fill="{"#E0552B" if k % 2 == 0 else "#ffffff"}"/>')
    b.append('<rect x="-150" y="-150" width="300" height="56" rx="12" fill="#3a2f55"/>'
             f'<text x="0" y="-108" text-anchor="middle" font-family="Anton" font-size="40" fill="{YELLOW}">NORA\'S</text>'
             '<rect x="-180" y="-10" width="210" height="130" rx="8" fill="#ffd27e"/><rect x="60" y="-20" width="110" height="160" rx="6" fill="#8a5d3f"/>')
    b += [loaf(-130, 80, 0.55), loaf(-60, 80, 0.55), loaf(-95, 40, 0.55)]
    return f'<g transform="translate({cx} {cy}) scale({s})">' + "".join(b) + "</g>"


def note(cx, cy, s=1.0, rot=-6) -> str:
    return (f'<g transform="translate({cx} {cy}) rotate({rot}) scale({s})"><rect x="-90" y="-70" width="180" height="140" fill="#ffe66d" stroke="#ffffff" stroke-width="6"/>'
            f'<text x="0" y="20" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="54" fill="{INK}">If...</text></g>')


def metaphor() -> str:
    bg = AMBER + '<rect width="1280" height="720" fill="url(#amb9)"/>'
    glow = f'<ellipse cx="880" cy="270" rx="360" ry="230" fill="#fff3b0" opacity="0.7" filter="url(#glow)"/>'
    dream = '<g filter="url(#stk)">' + cloud(880, 260, 620, 380, tail=(760, 520)) + "</g>" + shop(880, 270, 0.95)
    nora = '<g filter="url(#stk)">' + big_head(700, 560, 110, NORA, "happy") + "</g>"
    marks = ring(880, 250, 260, 170) + arrow(440, 160, 600, 200)
    title = text(40, 300, "STUCK IN", 150, "#ffffff", rot=-4) + text(40, 470, "THE DREAM", 150, YELLOW, rot=-4)
    return doc(bg + glow + dream + nora + marks + title)


def before_after() -> str:
    bg = (AMBER + '<rect width="1280" height="720" fill="url(#amb9)"/>'
          '<path d="M0,0 L620,0 L480,720 L0,720 Z" fill="url(#cold)"/>'
          '<path d="M620,0 L650,0 L510,720 L480,720 Z" fill="#ffffff"/>')
    left = (cloud(300, 330, 380, 230, fill="#dfe6f5") + f'<g opacity="0.6">{shop(300, 340, 0.55)}</g>'
            + '<g filter="url(#stk)">' + big_head(230, 600, 95, NORA, "tired") + "</g>")
    glow = f'<ellipse cx="930" cy="520" rx="320" ry="220" fill="#fff3b0" opacity="0.6" filter="url(#glow)"/>'
    table = ('<rect x="640" y="600" width="600" height="40" rx="10" fill="#8a5d3f"/><rect x="660" y="640" width="560" height="100" fill="#b77b52"/>'
             + "".join(loaf(720 + i * 100, 575, 0.6) for i in range(5)))
    right = ('<g filter="url(#stk)">' + big_head(930, 420, 110, NORA, "happy") + "</g>" + table + note(1160, 360, 0.95))
    title = text(640, 120, "IT STARTED", 110, "#ffffff", anchor="middle", sw=22) + text(640, 230, "WITH IF.", 120, YELLOW, anchor="middle", sw=22)
    marks = ring(1160, 360, 120, 95) + arrow(1250, 600, 1200, 470)
    return doc(bg + left + glow + right + marks + title)


if __name__ == "__main__":
    from PIL import Image
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in (("P_bright_metaphor", metaphor), ("Q_bright_before_after", before_after)):
        p = OUT / f"thumbnail_{name}.png"
        render_svg(fn(), p, 1280, 720)
        Image.open(p).convert("RGB").save(p.with_suffix(".jpg"), quality=92)
    print("ok")
