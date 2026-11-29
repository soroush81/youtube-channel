"""Thumbnail for 'Why We Don't Reach Out to Old Friends' (1280x720), in the channel's warm style.

Claire holding her phone with an unsent draft; heavy outlined Anton title "SEND IT." (accent word in #E0552B).
Run:  python stories/why_we_dont_reach_out_thumbnail.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.illustration_kit import _esc, render_svg  # noqa: E402
from stories.people_who_never_ask_for_help_thumbnails import _doc  # noqa: E402
from stories.why_we_dont_reach_out import CLAIRE, up  # noqa: E402

INK = "#2a2420"


def thumbnail(with_text: bool = True) -> str:
    bg = '<rect width="1280" height="720" fill="url(#warm)"/><circle cx="960" cy="380" r="420" fill="url(#g)" opacity="0.55"/>'
    s, x, y = 1.4, 900, 640
    art = [up(CLAIRE, x, y, s, "calm")]
    px, py, pw, ph = 1000, 250, 230, 400            # big phone held up beside her
    art.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="34" fill="#14161a" stroke="{INK}" stroke-width="8"/>'
               f'<rect x="{px + 12}" y="{py + 12}" width="{pw - 24}" height="{ph - 24}" rx="26" fill="#f6f1ea"/>')
    art.append(f'<rect x="{px + 26}" y="{py + 120}" width="{pw - 52}" height="90" rx="20" fill="#ffffff" stroke="#d9cfc2" stroke-width="3"/>'
               f'<text x="{px + 44}" y="{py + 158}" font-family="Nunito" font-weight="800" font-size="26" fill="{INK}">{_esc("Hey! Thought")}</text>'
               f'<text x="{px + 44}" y="{py + 192}" font-family="Nunito" font-weight="800" font-size="26" fill="{INK}">{_esc("of you :)")}</text>')
    art.append(f'<circle cx="{px + pw - 40}" cy="{py + 260}" r="30" fill="#E0552B"/>'
               f'<path d="M{px + pw - 54},{py + 260} l28,0 m-12,-12 l12,12 l-12,12" stroke="#fff" stroke-width="7" fill="none"/>')
    art.append(f'<path d="M{x + 100 * s},{y + 80 * s} Q{px + 60},{py + ph + 160} {px + 80},{py + ph - 20}" stroke="{CLAIRE["shirt"]}" '
               f'stroke-width="{46 * s}" stroke-linecap="round" fill="none"/><ellipse cx="{px + 90}" cy="{py + ph - 10}" rx="{30 * s}" ry="{36 * s}" fill="{CLAIRE["skin"]}"/>')
    art.append('<rect width="1280" height="720" fill="url(#vig)"/>')
    text = ""
    if with_text:
        style = ('font-family="Anton" font-weight="400" font-size="230" stroke="#14161a" stroke-width="18" '
                 'stroke-linejoin="round" style="paint-order:stroke"')
        text = (f'<text x="70" y="310" {style} fill="#ffffff">SEND</text>'
                f'<text x="70" y="570" {style} fill="#E0552B">IT.</text>')
    return _doc(bg, "".join(art), text)


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "data" / "projects" / "why-we-dont-reach-out" / "thumbnails"
    out.mkdir(parents=True, exist_ok=True)
    render_svg(thumbnail(True), out / "thumbnail_B.png", 1280, 720)
    render_svg(thumbnail(False), out / "thumbnail_B_bg.png", 1280, 720)
    print(out / "thumbnail_B.png")


# ------------------------------------------------------------------ thumbnail A: before/after split
def _phone(x, y, s, lines, col="#14161a", bubble="#e3dbd0", strike=False) -> str:
    w, h = 150 * s, 250 * s
    out = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{22 * s}" fill="{col}" stroke="{INK}" stroke-width="5"/>'
           f'<rect x="{x + 9 * s}" y="{y + 9 * s}" width="{w - 18 * s}" height="{h - 18 * s}" rx="{16 * s}" fill="#f6f1ea"/>')
    by = y + 70 * s
    out += f'<rect x="{x + 18 * s}" y="{by}" width="{w - 36 * s}" height="{30 * s + 26 * s * len(lines)}" rx="{14 * s}" fill="{bubble}"/>'
    for i, l in enumerate(lines):
        deco = ' text-decoration="line-through"' if strike else ""
        out += (f'<text x="{x + 30 * s}" y="{by + 36 * s + i * 26 * s}" font-family="Nunito" font-weight="800" '
                f'font-size="{20 * s}" fill="{INK}"{deco}>{_esc(l)}</text>')
    return out


def thumbnail_split(with_text: bool = True) -> str:
    from stories.why_we_dont_reach_out import MAYA
    defs = ('<defs><filter id="grey"><feColorMatrix type="saturate" values="0.08"/></filter>'
            '<clipPath id="left"><rect width="640" height="720"/></clipPath><clipPath id="right"><rect x="640" width="640" height="720"/></clipPath></defs>')
    bg = '<rect width="640" height="720" fill="#262b35"/><rect x="640" width="640" height="720" fill="url(#warm)"/>'
    claire = ('<g clip-path="url(#left)"><g filter="url(#grey)">' + up(CLAIRE, 300, 640, 1.25, "sad")
              + _phone(400, 330, 1.25, ["Hey!", "Thought", "of you..."], strike=True) + '</g></g>')
    maya = ('<g clip-path="url(#right)"><circle cx="960" cy="470" r="320" fill="url(#g)" opacity="0.6"/>'
            + up(MAYA, 1000, 640, 1.25, "laugh")
            + _phone(700, 330, 1.25, ["Hey!", "Thought", "of you :)"]) + '</g>')
    divider = '<rect x="634" width="12" height="720" fill="#f2e6d8"/>'
    text = ""
    if with_text:
        text = ('<text x="640" y="160" text-anchor="middle" font-family="Anton" font-weight="400" font-size="150" '
                'stroke="#14161a" stroke-width="16" stroke-linejoin="round" style="paint-order:stroke">'
                '<tspan fill="#ffffff">THEY\'D </tspan><tspan fill="#E0552B">LOVE</tspan><tspan fill="#ffffff"> IT.</tspan></text>')
    return _doc(defs + bg, claire + maya + divider, text)


def render_split():
    out = Path(__file__).resolve().parent.parent / "data" / "projects" / "why-we-dont-reach-out" / "thumbnails"
    render_svg(thumbnail_split(True), out / "thumbnail_A.png", 1280, 720)
    render_svg(thumbnail_split(False), out / "thumbnail_A_bg.png", 1280, 720)
