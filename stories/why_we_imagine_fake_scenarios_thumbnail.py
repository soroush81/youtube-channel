"""Thumbnails for 'Why You Can't Stop Imagining Fake Scenarios' (1280x720), channel style (Anton, warm, heavy outline).

A (safe):  Noah in the shower, three thought bubbles with versions of the same argument. "ROUND 47."
B (bold but true): Noah's face, fist raised in triumph, alone. "IT NEVER HAPPENED." (true: the hook's argument never happened)
Run:  python stories/why_we_imagine_fake_scenarios_thumbnail.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.illustration_kit import render_svg, thought_bubble  # noqa: E402
from stories.people_who_never_ask_for_help_thumbnails import _doc  # noqa: E402
from stories.why_we_imagine_fake_scenarios import LAUREN, NOAH  # noqa: E402
from stories.why_we_stay_up_late import up  # noqa: E402

STYLE = ('font-family="Anton" font-weight="400" font-size="{fs}" stroke="#14161a" stroke-width="18" '
         'stroke-linejoin="round" style="paint-order:stroke"')


def _steam():
    return "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ffffff" opacity="0.35"/>' for x, y, r in [(120, 120, 110), (620, 640, 140), (80, 600, 120)])


def thumb_a(with_text=True) -> str:
    bg = '<rect width="1280" height="720" fill="url(#warm)"/>'
    tiles = '<rect width="780" height="720" fill="#bcd3db"/>' + "".join(
        f'<rect x="{c * 130 + (65 if r % 2 else 0) - 65}" y="{r * 110}" width="122" height="102" rx="10" fill="#cfe0e6"/>' for r in range(7) for c in range(7) if c * 130 + (65 if r % 2 else 0) - 65 + 122 <= 780)
    art = [tiles, '<rect x="760" width="20" height="720" fill="#14161a" opacity="0.15"/>', _steam(), up(NOAH, 300, 470, 1.25, "strain"),
           f'<g transform="translate(330 140) scale(1.25) translate(-330 -140)">{thought_bubble(200, 140, "Then I say...", w=260)}</g>',
           f'<g opacity="0.45">{up(LAUREN, 640, 540, 0.85, "sad")}</g>',
           '<rect width="1280" height="720" fill="url(#vig)"/>']
    text = ""
    if with_text:
        text = (f'<text x="1245" y="300" text-anchor="end" {STYLE.format(fs=170)} fill="#ffffff">ROUND</text>'
                f'<text x="1245" y="520" text-anchor="end" {STYLE.format(fs=210)} fill="#E0552B">47.</text>')
    return _doc(bg, "".join(art), text)


def thumb_b(with_text=True) -> str:
    bg = '<rect width="1280" height="720" fill="url(#warm)"/><circle cx="360" cy="420" r="380" fill="url(#g)" opacity="0.5"/>'
    x, y, s = 360, 340, 1.5
    art = ['<circle cx="360" cy="420" r="330" fill="#3a4766"/>', up(NOAH, x, y, s, "laugh"),
           f'<path d="M{x + 140 * s},{y + 40 * s} Q{x + 230 * s},{y - 40 * s} {x + 210 * s},{y - 150 * s}" stroke="{NOAH["shirt"]}" '
           f'stroke-width="{44 * s}" stroke-linecap="round" fill="none"/><circle cx="{x + 210 * s}" cy="{y - 170 * s}" r="{34 * s}" fill="{NOAH["skin"]}"/>',
           '<rect width="1280" height="720" fill="url(#vig)"/>']
    text = ""
    if with_text:
        text = (f'<text x="1250" y="200" text-anchor="end" {STYLE.format(fs=140)} fill="#ffffff">IT NEVER</text>'
                f'<text x="1250" y="400" text-anchor="end" {STYLE.format(fs=140)} fill="#E0552B">HAPPENED.</text>')
    return _doc(bg, "".join(art), text)


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "data" / "projects" / "why-we-imagine-fake-scenarios" / "thumbnails"
    out.mkdir(parents=True, exist_ok=True)
    for name, fn in (("A", thumb_a), ("B", thumb_b)):
        render_svg(fn(True), out / f"thumbnail_{name}.png", 1280, 720)
        render_svg(fn(False), out / f"thumbnail_{name}_bg.png", 1280, 720)
    print(out)


def thumb_c(with_text=True) -> str:
    """C (bold but true): Noah in the shower, fist up, winning against a faded, speechless imagined manager. 'I WON.' + '(in my head)'."""
    tiles = '<rect width="1280" height="720" fill="#bcd3db"/>' + "".join(
        f'<rect x="{c * 130 + (65 if r % 2 else 0) - 65}" y="{r * 110}" width="122" height="102" rx="10" fill="#cfe0e6"/>' for r in range(7) for c in range(11))
    x, y, s = 330, 360, 1.35
    art = [tiles, '<rect width="1280" height="720" fill="#e0552b" opacity="0.18"/>', _steam(),
           f'<g opacity="0.35">{up(LAUREN, 760, 470, 1.0, "sad")}</g>',
           f'<circle cx="760" cy="380" r="120" fill="none" stroke="#ffffff" stroke-width="6" stroke-dasharray="16 12" opacity="0.8"/>',
           up(NOAH, x, y, s, "laugh"),
           f'<path d="M{x + 140 * s},{y + 40 * s} Q{x + 230 * s},{y - 40 * s} {x + 205 * s},{y - 150 * s}" stroke="{NOAH["shirt"]}" '
           f'stroke-width="{44 * s}" stroke-linecap="round" fill="none"/><circle cx="{x + 205 * s}" cy="{y - 170 * s}" r="{36 * s}" fill="{NOAH["skin"]}"/>',
           '<rect width="1280" height="720" fill="url(#vig)"/>']
    text = ""
    if with_text:
        text = (f'<text x="1250" y="250" text-anchor="end" {STYLE.format(fs=200)} fill="#ffffff">I WON.</text>'
                f'<text x="1250" y="400" text-anchor="end" {STYLE.format(fs=96)} fill="#E0552B">(IN MY HEAD)</text>')
    return _doc(bg_c(), "".join(art), text)


def bg_c() -> str:
    return '<rect width="1280" height="720" fill="url(#warm)"/>'


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "data" / "projects" / "why-we-imagine-fake-scenarios" / "thumbnails"
    render_svg(thumb_c(True), out / "thumbnail_C.png", 1280, 720)
    render_svg(thumb_c(False), out / "thumbnail_C_bg.png", 1280, 720)


def thumb_b2(with_text=True) -> str:
    """B2: B's art (warm theme), text 'I WON.' + '(IN MY HEAD)'. True: the hook's argument happened only in his head."""
    svg = thumb_b(False)
    if not with_text:
        return svg
    t = (f'<text x="1250" y="250" text-anchor="end" {STYLE.format(fs=200)} fill="#ffffff">I WON.</text>'
         f'<text x="1250" y="400" text-anchor="end" {STYLE.format(fs=100)} fill="#E0552B">(IN MY HEAD)</text>')
    return svg.replace("</svg>", t + "</svg>")


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "data" / "projects" / "why-we-imagine-fake-scenarios" / "thumbnails"
    render_svg(thumb_b2(True), out / "thumbnail_B2.png", 1280, 720)
