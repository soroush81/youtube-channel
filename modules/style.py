"""Channel visual style: ONE palette, ONE cast, ONE set of environment parts for every scene (style guide:
docs/style/VISUAL_STYLE_GUIDE.md). Scene generators take colours from here, never ad-hoc hex values.

Draft (2026-12-19), pending the owner's colour direction choice (A warm-soft / B vibrant-modern / C rich-contrast).
"""
from __future__ import annotations

import math

# ---------------------------------------------------------------------------------------------- palette (base)
P = {
    # backgrounds: light, warm, low saturation, so characters read first
    "wall": "#efe1d1", "wall_low": "#e0ccb6", "wainscot": "#d9c3ab", "trim": "#cdb69d",
    "floor": "#b98f6a", "floor_low": "#a27a57", "floor_line": "#9a7351",
    "wood": "#8a6d58", "wood_top": "#a8896f", "wood_dark": "#6b5240",
    "sky": "#9fc4de", "sky_low": "#cfe2ee", "cloud": "#ffffff",
    "leaf": "#6b8f71", "leaf_dark": "#5f8466", "leaf_light": "#77a07c",
    "street": "#a39486", "curb": "#8a7d70",
    # accents (story highlights, labels): use sparingly
    "accent": "#e0552b", "yellow": "#f2b84b", "pill": "#2a2233", "paper": "#fffaf3",
    # ink, shadow, light
    "ink": "#2a2233", "shadow": "#3a2a1e", "light": "#fff4dc",
}

# ---------------------------------------------------------------------------------------------- cast
# Each recurring character keeps ONE clothing colour across all videos (recognisable at a glance).
CAST = {
    "lena": dict(shirt="#7a6fa8", skin="#e3b48c", hair="#3b2618", hair_style="bun", pants="#3a3f5c", shoes="#2a2420"),
    "jess": dict(shirt="#c9736b", skin="#9a6444", hair="#1f1611", hair_style="curly", pants="#3a3f4f", shoes="#2a2420"),
    "nora": dict(shirt="#4f8a9a", skin="#e8b896", hair="#5a3a22", hair_style="long", pants="#3b4a63", shoes="#2a2420"),
    "stranger": dict(shirt="#8aa37b", skin="#f1c9a5", hair="#a0522d", hair_style="short", pants="#4a3f45", shoes="#2a2420"),
    # extras: same design rules, palette colours not used by the main cast
    "extra_mustard": dict(shirt="#d9a441", skin="#c68a5e", hair="#2b1d16", hair_style="short", pants="#3b4a63", shoes="#2a2420"),
    "extra_slate": dict(shirt="#5b7bb0", skin="#f0c7a4", hair="#7a4a2a", hair_style="long", pants="#4a3f45", shoes="#2a2420"),
}


# ---------------------------------------------------------------------------------------------- environment parts
def defs() -> str:
    return (f'<defs><linearGradient id="st_wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{P["wall"]}"/>'
            f'<stop offset="1" stop-color="{P["wall_low"]}"/></linearGradient>'
            f'<linearGradient id="st_floor" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{P["floor"]}"/>'
            f'<stop offset="1" stop-color="{P["floor_low"]}"/></linearGradient>'
            f'<linearGradient id="st_sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{P["sky"]}"/>'
            f'<stop offset="1" stop-color="{P["sky_low"]}"/></linearGradient>'
            f'<radialGradient id="st_lamp"><stop offset="0" stop-color="{P["light"]}" stop-opacity="0.55"/>'
            f'<stop offset="1" stop-color="{P["light"]}" stop-opacity="0"/></radialGradient></defs>')


def interior(floor_y=860, rail=True, planks=True) -> str:
    out = [defs(), f'<rect width="1920" height="1080" fill="url(#st_wall)"/>']
    if rail:
        out.append(f'<rect y="{floor_y - 160}" width="1920" height="160" fill="{P["wainscot"]}"/>'
                   f'<rect y="{floor_y - 164}" width="1920" height="10" fill="{P["trim"]}"/>')
    out.append(f'<rect y="{floor_y}" width="1920" height="{1080 - floor_y}" fill="url(#st_floor)"/>')
    if planks:
        out += [f'<line x1="{x}" y1="{floor_y}" x2="{x - 120}" y2="1080" stroke="{P["floor_line"]}" stroke-width="3" opacity="0.5"/>'
                for x in range(160, 2100, 260)]
    return "".join(out)


def window(x, y, w=480, h=400, t=0.0, beam=True) -> str:
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{P["wood"]}"/>',
           f'<rect x="{x + 16}" y="{y + 16}" width="{w - 32}" height="{h - 32}" rx="4" fill="url(#st_sky)"/>',
           f'<ellipse cx="{x + 90 + (t * 6) % (w - 120)}" cy="{y + 110}" rx="60" ry="20" fill="{P["cloud"]}" opacity="0.9"/>',
           f'<rect x="{x + w / 2 - 6}" y="{y + 16}" width="12" height="{h - 32}" fill="{P["wood"]}"/>',
           f'<rect x="{x + 16}" y="{y + h / 2 - 6}" width="{w - 32}" height="12" fill="{P["wood"]}"/>',
           f'<rect x="{x - 20}" y="{y + h - 10}" width="{w + 40}" height="22" rx="6" fill="{P["wood_dark"]}"/>']
    if beam:
        out.append(f'<path d="M{x + 16},{y + h - 16} L{x + w - 16},{y + h - 16} L{x + w * 0.4},1080 L{x - w * 0.8},1080 Z" '
                   f'fill="{P["light"]}" opacity="0.16"/>')
    return "".join(out)


def picture(x, y, w=320, h=220, col="#c9736b") -> str:
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{P["wood"]}"/>'
            f'<rect x="{x + 16}" y="{y + 16}" width="{w - 32}" height="{h - 32}" rx="3" fill="{col}"/>'
            f'<path d="M{x + 16},{y + h - 16} L{x + w * 0.3},{y + h * 0.55} L{x + w * 0.52},{y + h * 0.72} L{x + w - 16},{y + h * 0.28} L{x + w - 16},{y + h - 16} Z" fill="#f2d9b0"/>'
            f'<circle cx="{x + w * 0.78}" cy="{y + h * 0.3}" r="{h * 0.09}" fill="#f6e3b8"/>')


def plant(x, y, t=0.0, k=1.0) -> str:
    """Potted plant standing on y (pot bottom)."""
    return (f'<g transform="translate({x},{y}) scale({k})">'
            f'<ellipse cx="0" cy="2" rx="34" ry="7" fill="{P["shadow"]}" opacity="0.15"/>'
            + "".join(f'<ellipse cx="0" cy="-118" rx="11" ry="44" fill="{c}" transform="rotate({a + 2 * math.sin(t * 1.3 + a / 20):.2f} 0 -72)"/>'
                      for a, c in ((-58, P["leaf_dark"]), (-30, P["leaf"]), (0, P["leaf_light"]), (28, P["leaf"]), (56, P["leaf_dark"])))
            + f'<path d="M-25,-66 L25,-66 L17,0 L-17,0 Z" fill="#c9736b"/><rect x="-29" y="-72" width="58" height="12" rx="4" fill="#b5625a"/></g>')


def pendant(x, y_top, length=200, on=True) -> str:
    y = y_top + length
    glow = f'<circle cx="{x}" cy="{y + 30}" r="170" fill="url(#st_lamp)"/>' if on else ""
    return (glow + f'<line x1="{x}" y1="{y_top}" x2="{x}" y2="{y}" stroke="{P["ink"]}" stroke-width="4"/>'
            f'<path d="M{x - 52},{y + 40} Q{x},{y - 30} {x + 52},{y + 40} Z" fill="{P["accent"]}"/>'
            f'<ellipse cx="{x}" cy="{y + 40}" rx="52" ry="8" fill="{P["light"] if on else P["wood_dark"]}"/>')


def shelf(x, y, w=360, items=("#5b7bb0", "#d9a441", "#c9736b", "#7a6fa8")) -> str:
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="14" rx="4" fill="{P["wood"]}"/>',
           f'<rect x="{x}" y="{y + 14}" width="{w}" height="8" fill="{P["shadow"]}" opacity="0.1"/>']
    bx = x + 24
    for i, c in enumerate(items):
        h = (92, 78, 104, 86)[i % 4]
        out.append(f'<rect x="{bx}" y="{y - h}" width="30" height="{h}" rx="3" fill="{c}"/>')
        bx += 36
    out.append(f'<circle cx="{x + w - 60}" cy="{y - 30}" r="28" fill="#f7f2ea"/><rect x="{x + w - 80}" y="{y - 30}" width="40" height="30" fill="#f7f2ea"/>')
    return "".join(out)


def rug(cx, cy, w=900, h=90, col="#c9a27e") -> str:
    return (f'<ellipse cx="{cx}" cy="{cy}" rx="{w / 2}" ry="{h / 2}" fill="{col}"/>'
            f'<ellipse cx="{cx}" cy="{cy}" rx="{w / 2 - 26}" ry="{h / 2 - 12}" fill="none" stroke="#f2e6d8" stroke-width="5" opacity="0.6"/>')


def label_pill(x, y, text, size=44, bg=None, col="#ffffff") -> str:
    """Story label: one consistent pill style (Nunito 900, ink background, soft shadow)."""
    w = len(text) * size * 0.6 + 2 * size
    h = size * 1.7
    return (f'<g><rect x="{x - w / 2}" y="{y - h / 2 + 5}" width="{w}" height="{h}" rx="{h / 2}" fill="{P["shadow"]}" opacity="0.18"/>'
            f'<rect x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}" rx="{h / 2}" fill="{bg or P["pill"]}"/>'
            f'<text x="{x}" y="{y + size * 0.36}" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="{size}" '
            f'letter-spacing="1" fill="{col}">{text}</text></g>')
