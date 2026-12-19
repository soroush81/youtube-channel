"""Channel visual style: ONE palette, ONE cast, ONE set of environment parts for every scene (style guide:
docs/style/VISUAL_STYLE_GUIDE.md). Scene generators take colours from here, never ad-hoc hex values.

Colours: WARM CINEMATIC MODERN, official palette in config/palette.yaml (owner, 2026-12-19).
"""
from __future__ import annotations

import math

# ---------------------------------------------------------------------------------------------- palette (base)
P = {
    # backgrounds: light, warm, low saturation, so characters read first
    "wall": "#f5ebdd", "wall_low": "#e9d7bf", "wainscot": "#d9c3ab", "trim": "#cdb69d",
    "floor": "#b98f6a", "floor_low": "#a27a57", "floor_line": "#9a7351",
    "wood": "#765640", "wood_top": "#96745a", "wood_dark": "#5c4231",
    "sky": "#9fc4de", "sky_low": "#cfe2ee", "cloud": "#ffffff",
    "leaf": "#6b8f71", "leaf_dark": "#5f8466", "leaf_light": "#77a07c",
    "street": "#a39486", "curb": "#8a7d70",
    # accents (story highlights, labels): use sparingly
    "accent": "#e0552b", "yellow": "#f2b84b", "pill": "#342b27", "paper": "#fffaf3",
    # ink, shadow, light
    "ink": "#342b27", "shadow": "#342b27", "light": "#fff4dc",
}

# ---------------------------------------------------------------------------------------------- cast
# Each recurring character keeps ONE clothing colour across all videos (recognisable at a glance).
CAST = {
    "lena": dict(shirt="#8271b5", skin="#e3b48c", hair="#3b2618", hair_style="bun", pants="#3a3f5c", shoes="#2a2420"),
    "jess": dict(shirt="#c96f65", skin="#9a6444", hair="#1f1611", hair_style="curly", pants="#3a3f4f", shoes="#2a2420"),
    "nora": dict(shirt="#83b5d2", skin="#e8b896", hair="#5a3a22", hair_style="long", pants="#3b4a63", shoes="#2a2420"),
    "stranger": dict(shirt="#8ba987", skin="#f1c9a5", hair="#a0522d", hair_style="short", pants="#4a3f45", shoes="#2a2420"),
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


# ------------------------------------------------------------------------------------ colour identity (2026-12-19)
# WARM CINEMATIC MODERN (owner, 2026-12-19: 70% option C + 30% option B, official palette in config/palette.yaml).
# brand(svg) is applied to a finished frame: legacy colours snap to the core palette, everything else gets the role
# grade, skin is protected. Composition and animation are untouched.
import colorsys as _cs
import re as _re
from pathlib import Path as _Path

import yaml as _yaml

PALETTE = _yaml.safe_load((_Path(__file__).resolve().parent.parent / "config" / "palette.yaml").read_text())
CORE = {k: v.lower() for k, v in PALETTE["core"].items()}
_ANCH = [(tuple(int(a[i:i + 2], 16) for i in (1, 3, 5)), tuple(int(b[i:i + 2], 16) for i in (1, 3, 5)))
         for a, b in ((k.lower(), v.lower()) for k, v in PALETTE["legacy_anchors"].items())]
_KEEP = set(CORE.values()) | {v.lower() for v in PALETTE["legacy_anchors"].values()} | {"#ffffff", "#000000"}


def _hx(rgb) -> str:
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(v))) for v in rgb)


def _grade_rgb(rgb, g: dict):
    h, l, s = _cs.rgb_to_hls(*(v / 255 for v in rgb))
    role = "bg" if l > 0.72 else ("dark" if l < 0.28 else "mid")
    rk = g[role]
    if s > 0.05 and rk.get("warm"):
        d = ((30 / 360 - h + 0.5) % 1) - 0.5                       # distance to orange
        step = min(abs(rk["warm"]), abs(d) * 360) / 360
        h = (h + (step if (d > 0) == (rk["warm"] > 0) else -step)) % 1
    skin = role == "mid" and 0.03 < h < 0.11 and l > 0.45 and s < 0.75
    cap = g["sat_cap_mid"] if role == "mid" else g["sat_cap_other"]
    s = max(0.0, min(max(cap, s), s * (1.04 if skin else rk["sat"])))  # never push past the cap (keeps given colours)
    l = 0.5 + (l + rk["light"] - 0.5) * g["contrast"]
    return tuple(v * 255 for v in _cs.hls_to_rgb(h, max(0.0, min(1.0, l)), s))


def brand_colour(hexcol: str) -> str:
    hexcol = hexcol.lower()
    if hexcol in _KEEP:
        return hexcol
    rgb = tuple(int(hexcol[i:i + 2], 16) for i in (1, 3, 5))
    R = PALETTE["anchor_radius"]
    best = min(_ANCH, key=lambda a: sum((x - y) ** 2 for x, y in zip(rgb, a[0])))
    d = sum((x - y) ** 2 for x, y in zip(rgb, best[0])) ** 0.5
    w = 0.0 if d >= R else (1 - d / R) ** 0.7
    graded = _grade_rgb(rgb, PALETTE["grade"])
    snapped = tuple(c + (n - o) for c, o, n in zip(rgb, best[0], best[1]))
    return _hx(tuple(sn * w + gr * (1 - w) for sn, gr in zip(snapped, graded)))


def mood_wash(mood: str | None, w: int = 1920, h: int = 1080) -> str:
    m = PALETTE["moods"].get(mood or "neutral")
    if not m:
        return ""
    return (f'<rect width="{w}" height="{h}" fill="{m["colour"]}" opacity="{m["opacity"]}" '
            f'style="mix-blend-mode:soft-light" pointer-events="none"/>')


def brand(svg: str, mood: str | None = None) -> str:
    """Apply the channel colour identity to one SVG frame (and an optional emotional wash)."""
    svg = _re.sub(r"#([0-9a-fA-F]{3})(?![0-9a-fA-F])", lambda m: "#" + "".join(c * 2 for c in m.group(1)), svg)
    cache: dict = {}
    svg = _re.sub(r"#[0-9a-fA-F]{6}(?![0-9a-fA-F])", lambda m: cache.setdefault(m.group(0).lower(), brand_colour(m.group(0))), svg)
    wash = mood_wash(mood)
    if wash and "</svg>" in svg:
        i = svg.rindex("</svg>")
        svg = svg[:i] + wash + svg[i:]
    return svg


cinematic = brand          # earlier name used by the first test
