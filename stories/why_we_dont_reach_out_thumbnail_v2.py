"""Thumbnails v2 for video 4 'Why We Don't Reach Out to Old Friends' (owner, 2026-12-08: "تامبنیل جالبتر").
Drawn with modules/thumb_kit.py, one per format of the new rule:
  J  metaphor     : Claire, worried, thumb over the glowing SEND button of a big phone with her unsent draft.
  K  before_after : left grey, Claire hesitating over the draft; right warm, her old friend Maya lighting up
                    as the message arrives. Honest to the study (responders appreciate it more than initiators expect).
Run:  python stories/why_we_dont_reach_out_thumbnail_v2.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.illustration_kit import _esc, render_svg  # noqa: E402
from modules.thumb_kit import big_head  # noqa: E402
from stories.people_who_never_ask_for_help_thumbnails import _doc  # noqa: E402
from stories.why_we_dont_reach_out import CLAIRE, MAYA  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "data" / "projects" / "why-we-dont-reach-out" / "thumbnails"
INK = "#14161a"


def phone(x, y, w, h, rot=0, screen="draft", glow=True) -> str:
    """A big phone (top-left x, y). screen: 'draft' (unsent text + SEND button) or 'received' (incoming bubble)."""
    cx, cy = x + w / 2, y + h / 2
    s = w / 300
    b = [f'<g transform="rotate({rot} {cx} {cy})">',
         f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{40 * s}" fill="{INK}"/>',
         f'<rect x="{x + 14 * s}" y="{y + 14 * s}" width="{w - 28 * s}" height="{h - 28 * s}" rx="{30 * s}" fill="#f6f1ea"/>',
         f'<rect x="{cx - 40 * s}" y="{y + 26 * s}" width="{80 * s}" height="{14 * s}" rx="{7 * s}" fill="{INK}"/>']
    if screen == "draft":
        by = y + h - 150 * s
        b += [f'<rect x="{x + 24 * s}" y="{by}" width="{w - 120 * s}" height="{100 * s}" rx="{24 * s}" fill="#fff" stroke="#d9cfc2" stroke-width="{3 * s}"/>',
              f'<text x="{x + 42 * s}" y="{by + 42 * s}" font-family="Nunito" font-weight="800" font-size="{24 * s}" fill="{INK}">{_esc("Hey! Thought")}</text>',
              f'<text x="{x + 42 * s}" y="{by + 78 * s}" font-family="Nunito" font-weight="800" font-size="{24 * s}" fill="{INK}">{_esc("of you :)")}</text>',
              f'<rect x="{x + 140 * s}" y="{by + 56 * s}" width="{4 * s}" height="{30 * s}" fill="#E0552B"/>']
        bx, bc = x + w - 54 * s, by + 50 * s
        if glow:
            b.append(f'<circle cx="{bx}" cy="{bc}" r="{80 * s}" fill="#ffcf8f" opacity="0.55"/>')
        b.append(f'<circle cx="{bx}" cy="{bc}" r="{36 * s}" fill="#E0552B"/>'
                 f'<path d="M{bx - 18 * s},{bc + 2 * s} L{bx},{bc - 18 * s} L{bx + 18 * s},{bc + 2 * s} M{bx},{bc - 16 * s} L{bx},{bc + 20 * s}" '
                 f'stroke="#fff" stroke-width="{8 * s}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
        # old, unanswered-looking chat history above: a faded date stamp
        b.append(f'<text x="{cx}" y="{y + 110 * s}" text-anchor="middle" font-family="Nunito" font-weight="700" font-size="{22 * s}" fill="#a39684">'
                 f'{_esc("Last text: 2 years ago")}</text>')
    else:
        b += [f'<rect x="{x + 30 * s}" y="{y + 120 * s}" width="{w - 70 * s}" height="{100 * s}" rx="{24 * s}" fill="#e8dccd"/>',
              f'<text x="{x + 50 * s}" y="{y + 162 * s}" font-family="Nunito" font-weight="800" font-size="{28 * s}" fill="{INK}">{_esc("Hey! Thought")}</text>',
              f'<text x="{x + 50 * s}" y="{y + 198 * s}" font-family="Nunito" font-weight="800" font-size="{28 * s}" fill="{INK}">{_esc("of you :)")}</text>']
        hx, hy = cx, y + h * 0.62
        b.append(_heart(hx, hy, 70 * s, "#E0552B"))
    b.append('</g>')
    return "".join(b)


def _heart(x, y, r, fill) -> str:
    return (f'<path d="M{x},{y + r * 0.9} C{x - r * 1.6},{y - r * 0.1} {x - r * 0.9},{y - r * 1.2} {x},{y - r * 0.4} '
            f'C{x + r * 0.9},{y - r * 1.2} {x + r * 1.6},{y - r * 0.1} {x},{y + r * 0.9} Z" fill="{fill}"/>')


def sparkles(pts, col="#fff8e8") -> str:
    out = []
    for x, y, r in pts:
        out.append(f'<path d="M{x},{y - r} L{x + r * 0.25},{y - r * 0.25} L{x + r},{y} L{x + r * 0.25},{y + r * 0.25} L{x},{y + r} '
                   f'L{x - r * 0.25},{y + r * 0.25} L{x - r},{y} L{x - r * 0.25},{y - r * 0.25} Z" fill="{col}"/>')
    return "".join(out)


def title(words, y=150, size=140) -> str:
    spans = "".join(f'<tspan fill="{"#E0552B" if acc else "#ffffff"}">{_esc(t)}</tspan>' for t, acc in words)
    return (f'<text x="640" y="{y}" text-anchor="middle" font-family="Anton" font-weight="400" font-size="{size}" letter-spacing="2" '
            f'stroke="{INK}" stroke-width="20" stroke-linejoin="round" style="paint-order:stroke">{spans}</text>')


def thumb_hand(x, y, r, p) -> str:
    """Arm from the bottom edge, hand with a thumb pointing up-right toward (x, y)."""
    return (f'<path d="M{x - r * 0.6},{720 + 40} Q{x - r * 0.2},{y + r * 1.4} {x - r * 0.1},{y + r * 0.55}" stroke="{p["shirt"]}" '
            f'stroke-width="{r * 0.5}" fill="none" stroke-linecap="round"/>'
            f'<ellipse cx="{x - r * 0.1}" cy="{y + r * 0.45}" rx="{r * 0.3}" ry="{r * 0.26}" fill="{p["skin"]}"/>'
            f'<path d="M{x - r * 0.18},{y + r * 0.3} L{x},{y}" stroke="{p["skin"]}" stroke-width="{r * 0.17}" stroke-linecap="round"/>')


def metaphor() -> str:
    bg = '<rect width="1280" height="720" fill="url(#warm)"/><circle cx="880" cy="470" r="380" fill="url(#g)" opacity="0.75"/>'
    art = (big_head(370, 440, 165, CLAIRE, "worried")
           + phone(690, 190, 330, 500, rot=-6)
           + thumb_hand(1010, 640, 130, CLAIRE)
           + sparkles([(1110, 520, 26), (1150, 610, 16), (1075, 445, 14)]))
    return _doc(bg, art + '<rect width="1280" height="720" fill="url(#vig)"/>',
                title([("TEXT THEM ", False), ("FIRST.", True)]))


def before_after() -> str:
    defs = ('<defs><filter id="grey"><feColorMatrix type="saturate" values="0.05"/></filter>'
            '<clipPath id="left"><rect width="640" height="720"/></clipPath><clipPath id="right"><rect x="640" width="640" height="720"/></clipPath></defs>')
    bg = ('<rect width="640" height="720" fill="#252a35"/><rect x="640" width="640" height="720" fill="url(#warm)"/>'
          '<circle cx="960" cy="520" r="330" fill="url(#g)" opacity="0.75"/>')
    left = ('<g clip-path="url(#left)"><g filter="url(#grey)">'
            + big_head(250, 500, 135, CLAIRE, "worried") + phone(420, 330, 190, 330, rot=-8, glow=False) + '</g></g>')
    right = ('<g clip-path="url(#right)">' + big_head(890, 500, 135, MAYA, "happy")
             + phone(1050, 330, 190, 330, rot=8, screen="received")
             + sparkles([(1235, 340, 22), (1060, 300, 14), (1210, 690, 16)]) + '</g>')
    divider = '<rect x="635" width="10" height="720" fill="#f6ecdf"/>'
    return _doc(defs + bg, left + right + divider + '<rect width="1280" height="720" fill="url(#vig)"/>',
                title([("THEY'D ", False), ("LOVE", True), (" IT.", False)], size=150, y=160))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    render_svg(metaphor(), OUT / "thumbnail_J_metaphor.png", 1280, 720)
    render_svg(before_after(), OUT / "thumbnail_K_before_after.png", 1280, 720)
    print("ok")
