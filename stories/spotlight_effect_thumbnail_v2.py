"""Thumbnails v2 for video 6 (refresh of the animated re-make, owner 2026-12-13: "چرا تامبنیل مطابق قانون جدید نیست"),
drawn with modules/thumb_kit.py, following the rule "one metaphor + one before_after":
  C  metaphor     : Maya, worried, caught in ONE huge stage spotlight, coffee stain on her sweater; "EVERYONE SAW?"
  D  before_after : left grey, Maya worried with the stain while big eyes stare (how it felt); right warm, Maya
                    relaxed, small stain on her sleeve, nobody staring (the ending); "MOST DIDN'T NOTICE."
                    Verified: in Study 1 about three in four observers could not say what was on the shirt.
Run:  python stories/spotlight_effect_thumbnail_v2.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.illustration_kit import _esc, render_svg  # noqa: E402
from modules.thumb_kit import big_head  # noqa: E402
from stories.people_who_never_ask_for_help_thumbnails import _doc  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "data" / "projects" / "spotlight-effect" / "thumbnails"
INK = "#14161a"
STAIN = "#6e3f22"
MAYA = dict(shirt="#8fb7d6", skin="#f0c4a0", hair="#3b2418")


def title(words, y=150, size=140, x=640, anchor="middle") -> str:
    spans = "".join(f'<tspan fill="{"#E0552B" if acc else "#ffffff"}">{_esc(t)}</tspan>' for t, acc in words)
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Anton" font-weight="400" font-size="{size}" letter-spacing="2" '
            f'stroke="{INK}" stroke-width="20" stroke-linejoin="round" style="paint-order:stroke">{spans}</text>')


def stain(cx, cy, s) -> str:
    return (f'<path d="M{cx - 60 * s},{cy} q{10 * s},{-58 * s} {66 * s},{-50 * s} q{58 * s},{6 * s} {54 * s},{60 * s} '
            f'q{-6 * s},{52 * s} {-58 * s},{48 * s} q{-58 * s},{2 * s} {-62 * s},{-58 * s} z" fill="{STAIN}"/>'
            f'<circle cx="{cx + 62 * s}" cy="{cy + 74 * s}" r="{13 * s}" fill="{STAIN}"/><circle cx="{cx - 40 * s}" cy="{cy + 70 * s}" r="{8 * s}" fill="{STAIN}"/>')


def stage_light(x, y, s=1.0, rot=0) -> str:
    """A big theatre spotlight (the one symbolic object)."""
    return (f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">'
            f'<rect x="-14" y="-170" width="28" height="120" fill="{INK}"/>'
            f'<path d="M-95,-60 L95,-60 L130,60 L-130,60 Z" fill="#2b2f3a" stroke="{INK}" stroke-width="8"/>'
            f'<rect x="-150" y="-20" width="300" height="20" rx="10" fill="#3d4250"/>'
            f'<ellipse cx="0" cy="62" rx="128" ry="26" fill="#fff6d8" stroke="{INK}" stroke-width="8"/></g>')


def beam(x0, y0, x1, y1, w0, w1, op=0.85) -> str:
    return (f'<defs><linearGradient id="bm" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fffbe6" stop-opacity="{op}"/>'
            f'<stop offset="1" stop-color="#fff2c4" stop-opacity="{op * 0.55}"/></linearGradient></defs>'
            f'<path d="M{x0 - w0 / 2},{y0} L{x0 + w0 / 2},{y0} L{x1 + w1 / 2},{y1} L{x1 - w1 / 2},{y1} Z" fill="url(#bm)"/>')


def eye(x, y, r, gx=0.0) -> str:
    return (f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r * 0.62}" fill="#ffffff" stroke="{INK}" stroke-width="{r * 0.14}"/>'
            f'<circle cx="{x + gx * r * 0.35}" cy="{y}" r="{r * 0.34}" fill="{INK}"/>')


def metaphor() -> str:
    bg = ('<rect width="1280" height="720" fill="url(#warm)"/>'
          '<circle cx="900" cy="420" r="520" fill="#5a2a14" opacity="0.18"/>')
    art = (beam(900, 110, 900, 760, 230, 700) + stage_light(900, 50, 0.9)
           + big_head(900, 360, 148, MAYA, "worried") + stain(870, 640, 1.0))
    return _doc(bg, art + '<rect width="1280" height="720" fill="url(#vig)"/>',
                title([("EVERYONE", False)], y=330, size=150, x=40, anchor="start")
                + title([("SAW?", True)], y=500, size=170, x=40, anchor="start"))


def before_after() -> str:
    defs = ('<defs><filter id="grey"><feColorMatrix type="saturate" values="0.05"/></filter>'
            '<clipPath id="left"><rect width="640" height="720"/></clipPath><clipPath id="right"><rect x="640" width="640" height="720"/></clipPath></defs>')
    bg = ('<rect width="640" height="720" fill="#3a3f4c"/><rect x="640" width="640" height="720" fill="url(#warm)"/>'
          '<circle cx="960" cy="520" r="330" fill="url(#g)" opacity="0.75"/>')
    left = ('<g clip-path="url(#left)"><g filter="url(#grey)">'
            + big_head(320, 430, 135, MAYA, "worried") + stain(300, 685, 0.8)
            + eye(90, 330, 46, 1) + eye(560, 300, 46, -1) + eye(80, 560, 40, 1) + eye(560, 560, 40, -1) + '</g></g>')
    right = ('<g clip-path="url(#right)">' + big_head(960, 430, 135, MAYA, "smile")
             + f'<circle cx="1060" cy="690" r="11" fill="{STAIN}"/></g>')
    divider = '<rect x="635" width="10" height="720" fill="#f6ecdf"/>'
    return _doc(defs + bg, left + right + divider + '<rect width="1280" height="720" fill="url(#vig)"/>',
                title([("MOST DIDN'T ", False), ("NOTICE.", True)], size=118, y=150))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    render_svg(metaphor(), OUT / "thumbnail_C_metaphor.png", 1280, 720)
    render_svg(before_after(), OUT / "thumbnail_D_before_after.png", 1280, 720)
    print("ok")
