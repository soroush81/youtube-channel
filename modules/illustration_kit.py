"""Original flat cartoon illustrations, drawn as SVG and rasterized locally (free, no licensing risk).

A small "character kit" keeps characters consistent across scenes: the same people, colors and
room appear in every image of a story, only their state changes. Scenes are composed in
Python, written as SVG, and rendered to PNG with the pre-installed Chromium (Playwright).

Assets made here are original work of The Human Side and are registered with that license.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from modules.common import ROOT

FONTS = ROOT / "assets" / "fonts"
INK = "#14161A"
WARM = "#F2E6D8"
EMBER = "#D98E5F"
DUSK = "#3B4A63"


@dataclass
class Person:
    x: float
    y: float                 # shoulder line
    s: float                 # scale
    shirt: str
    skin: str
    hair: str
    hair_style: str          # short | long | bun | curly
    face: str = "smile"      # laugh | smile | sad | look_right | look_left | calm
    opacity: float = 1.0
    ghost: bool = False      # faded, desaturated silhouette


def _person(p: Person) -> str:
    s, x, y = p.s, p.x, p.y
    if p.ghost:
        shirt = skin = hair = "#7d8799"
    else:
        shirt, skin, hair = p.shirt, p.skin, p.hair
    o = p.opacity
    g = [f'<g opacity="{o}">']
    # hair behind the head (long styles)
    if p.hair_style == "long":
        g.append(f'<rect x="{x - 72 * s}" y="{y - 150 * s}" width="{144 * s}" height="{190 * s}" rx="{60 * s}" fill="{hair}"/>')
    if p.hair_style == "bun":
        g.append(f'<circle cx="{x + 10 * s}" cy="{y - 178 * s}" r="{30 * s}" fill="{hair}"/>')
    # body
    g.append(f'<path d="M{x - 115 * s},{y + 330 * s} L{x - 115 * s},{y + 70 * s} Q{x - 112 * s},{y} {x - 40 * s},{y - 4 * s} '
             f'L{x + 40 * s},{y - 4 * s} Q{x + 112 * s},{y} {x + 115 * s},{y + 70 * s} L{x + 115 * s},{y + 330 * s} Z" fill="{shirt}"/>')
    g.append(f'<path d="M{x - 26 * s},{y - 6 * s} Q{x},{y + 26 * s} {x + 26 * s},{y - 6 * s}" fill="{skin}"/>')  # collar
    g.append(f'<rect x="{x - 18 * s}" y="{y - 40 * s}" width="{36 * s}" height="{40 * s}" fill="{skin}"/>')
    # head
    hx, hy, r = x, y - 92 * s, 64 * s
    g.append(f'<circle cx="{hx}" cy="{hy}" r="{r}" fill="{skin}"/>')
    # hair on top
    if p.hair_style in ("short", "long", "bun"):
        g.append(f'<path d="M{hx - r},{hy + 4 * s} Q{hx - r - 4 * s},{hy - r - 12 * s} {hx + 6 * s},{hy - r - 4 * s} '
                 f'Q{hx + r + 8 * s},{hy - r + 6 * s} {hx + r},{hy + 2 * s} Q{hx + r - 18 * s},{hy - 34 * s} {hx - 8 * s},{hy - 40 * s} '
                 f'Q{hx - r + 16 * s},{hy - 34 * s} {hx - r},{hy + 4 * s} Z" fill="{hair}"/>')
    elif p.hair_style == "curly":
        for dx, dy in [(-50, -30), (-30, -58), (0, -68), (30, -58), (50, -30), (-58, 0), (58, 0)]:
            g.append(f'<circle cx="{hx + dx * s}" cy="{hy + dy * s}" r="{24 * s}" fill="{hair}"/>')
    if not p.ghost:
        g.append(_face(p, hx, hy, s))
    g.append("</g>")
    return "".join(g)


def _face(p: Person, hx: float, hy: float, s: float) -> str:
    line = f'stroke="{INK}" stroke-width="{4.5 * s}" stroke-linecap="round" fill="none"'
    shift = {"look_right": 9, "look_left": -9}.get(p.face, 0) * s
    out = [f'<circle cx="{hx - 34 * s}" cy="{hy + 18 * s}" r="{10 * s}" fill="#e8907e" opacity="0.35"/>',
           f'<circle cx="{hx + 34 * s}" cy="{hy + 18 * s}" r="{10 * s}" fill="#e8907e" opacity="0.35"/>']
    ey = hy + 2 * s
    if p.face == "laugh":
        for ex in (-22, 22):
            out.append(f'<path d="M{hx + ex * s - 9 * s},{ey + 2 * s} Q{hx + ex * s},{ey - 9 * s} {hx + ex * s + 9 * s},{ey + 2 * s}" {line}/>')
        out.append(f'<path d="M{hx - 20 * s},{hy + 24 * s} Q{hx},{hy + 48 * s} {hx + 20 * s},{hy + 24 * s} Z" fill="{INK}"/>')
    elif p.face == "strain":  # forced smile: squeezed eyes, wide gritted grin
        for ex, d in ((-24, 1), (24, -1)):
            out.append(f'<path d="M{hx + ex * s - 11 * s},{ey - 6 * s} L{hx + ex * s + d * 2 * s},{ey + 1 * s} L{hx + ex * s - 11 * s},{ey + 7 * s}" '
                       f'transform="{"" if d == 1 else f"translate({2 * (hx + ex * s) - 9 * s} 0) scale(-1 1)"}" {line}/>')
        out.append(f'<path d="M{hx - 30 * s},{hy + 22 * s} Q{hx},{hy + 46 * s} {hx + 30 * s},{hy + 22 * s} Z" fill="#ffffff" stroke="{INK}" stroke-width="{4 * s}" stroke-linejoin="round"/>'
                   f'<line x1="{hx - 27 * s}" y1="{hy + 28 * s}" x2="{hx + 27 * s}" y2="{hy + 28 * s}" stroke="{INK}" stroke-width="{2.5 * s}"/>')
    elif p.face == "sad":
        for ex in (-22, 22):
            out.append(f'<path d="M{hx + ex * s - 8 * s},{ey + 4 * s} Q{hx + ex * s},{ey + 11 * s} {hx + ex * s + 8 * s},{ey + 4 * s}" {line}/>')
        out.append(f'<path d="M{hx - 12 * s},{hy + 34 * s} L{hx + 12 * s},{hy + 34 * s}" {line}/>')
    else:  # smile, calm, look_*
        for ex in (-22, 22):
            out.append(f'<circle cx="{hx + ex * s + shift}" cy="{ey}" r="{6 * s}" fill="{INK}"/>')
        curve = 12 if p.face != "calm" else 5
        out.append(f'<path d="M{hx - 15 * s + shift / 2},{hy + 28 * s} Q{hx + shift / 2},{hy + (28 + curve) * s} '
                   f'{hx + 15 * s + shift / 2},{hy + 28 * s}" {line}/>')
    return "".join(out)


def _string_lights(y: float, w: float, dim: bool) -> str:
    out = [f'<path d="M-20,{y} Q{w / 2},{y + 120} {w + 20},{y}" stroke="#2b2f38" stroke-width="3" fill="none"/>']
    for i in range(1, 12):
        t = i / 12
        bx = -20 + (w + 40) * t
        by = (1 - t) ** 2 * y + 2 * (1 - t) * t * (y + 120) + t ** 2 * y
        a = 0.25 if dim else 0.95
        out.append(f'<circle cx="{bx}" cy="{by + 16}" r="34" fill="url(#bulbglow)" opacity="{a * 0.7}"/>'
                   f'<circle cx="{bx}" cy="{by + 16}" r="9" fill="#ffd9a8" opacity="{a}"/>')
    return "".join(out)


def table_scene(mode: str, w: int = 1080, h: int = 1920) -> str:
    """mode: together | alone | connect. Portrait composition (9:16)."""
    alone, connect = mode == "alone", mode == "connect"
    faded = alone or connect
    cx, ty = w / 2, h * 0.615
    maya_face = {"together": "smile", "alone": "sad", "connect": "look_right"}[mode]
    friend_r_face = {"together": "laugh", "alone": "laugh", "connect": "look_left"}[mode]
    people = [
        Person(cx - 230, ty - 250, 0.92, "#5f8f8b", "#c68a5e", "#2b1d16", "curly", "laugh", ghost=faded, opacity=0.28 if faded else 1),
        Person(cx + 230, ty - 250, 0.92, "#8aa37b", "#f1c9a5", "#6b4a2b", "short", friend_r_face,
               ghost=alone, opacity=0.28 if alone else 1),
        Person(cx - 470, ty - 120, 1.15, "#d9a441", "#e0ac86", "#3a2a20", "bun", "laugh", ghost=faded, opacity=0.25 if faded else 1),
        Person(cx + 470, ty - 120, 1.15, "#c9736b", "#8d5a3b", "#1c1410", "short", "laugh", ghost=faded, opacity=0.25 if faded else 1),
        Person(cx, ty - 230, 1.0, EMBER, "#f0c4a0", "#3b2418", "long", maya_face),  # Maya
    ]
    wall_top, wall_bot = ("#1d222c", "#2c3445") if faded else ("#2a2f3d", "#4a3f45")
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
           "<defs>",
           f'<linearGradient id="wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{wall_top}"/>'
           f'<stop offset="1" stop-color="{wall_bot}"/></linearGradient>',
           '<radialGradient id="bulbglow"><stop offset="0" stop-color="#ffcf8f" stop-opacity="0.9"/>'
           '<stop offset="1" stop-color="#ffcf8f" stop-opacity="0"/></radialGradient>',
           '<radialGradient id="warmroom" cx="0.5" cy="0.62" r="0.6"><stop offset="0" stop-color="#ffb877" stop-opacity="0.35"/>'
           '<stop offset="1" stop-color="#ffb877" stop-opacity="0"/></radialGradient>',
           '<radialGradient id="spot" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#ffe2b8" stop-opacity="0.55"/>'
           '<stop offset="0.6" stop-color="#ffe2b8" stop-opacity="0.12"/><stop offset="1" stop-color="#ffe2b8" stop-opacity="0"/></radialGradient>',
           '<radialGradient id="between" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#ffd59e" stop-opacity="0.85"/>'
           '<stop offset="1" stop-color="#ffd59e" stop-opacity="0"/></radialGradient>',
           '<linearGradient id="cloth" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#efe1cf"/>'
           '<stop offset="1" stop-color="#c9b49c"/></linearGradient>',
           "</defs>",
           f'<rect width="{w}" height="{h}" fill="url(#wall)"/>']
    # window with a night city
    wx, wy = w * 0.62, h * 0.25
    svg.append(f'<rect x="{wx}" y="{wy}" width="300" height="330" rx="10" fill="#1b2638" stroke="#5a4a40" stroke-width="14"/>'
               f'<line x1="{wx + 150}" y1="{wy}" x2="{wx + 150}" y2="{wy + 330}" stroke="#5a4a40" stroke-width="10"/>')
    for i, (bx, bh) in enumerate([(10, 120), (60, 190), (120, 90), (170, 160), (230, 130)]):
        svg.append(f'<rect x="{wx + bx}" y="{wy + 330 - bh}" width="48" height="{bh}" fill="#24324a"/>')
        for k in range(3):
            svg.append(f'<rect x="{wx + bx + 10 + (k % 2) * 18}" y="{wy + 330 - bh + 14 + k * 30}" width="8" height="10" '
                       f'fill="#f5c77e" opacity="{0.25 if faded else 0.8}"/>')
    svg.append(_string_lights(h * 0.13, w, dim=faded))
    if not faded:
        svg.append(f'<rect width="{w}" height="{h}" fill="url(#warmroom)"/>')
    # people behind the table (back to front)
    for p in [people[2], people[3], people[0], people[1], people[4]]:
        svg.append(_person(p))
    if alone:
        svg.append(f'<ellipse cx="{cx}" cy="{ty - 230}" rx="330" ry="420" fill="url(#spot)"/>')
    if connect:
        svg.append(f'<ellipse cx="{cx + 120}" cy="{ty - 280}" rx="260" ry="260" fill="url(#between)" opacity="0.8"/>')
    # table
    svg.append(f'<path d="M{cx - 500},{ty} L{cx - 520},{ty + 330} L{cx + 520},{ty + 330} L{cx + 500},{ty} Z" fill="url(#cloth)"/>')
    svg.append(f'<ellipse cx="{cx}" cy="{ty}" rx="500" ry="110" fill="#f6ebdd"/>')
    for k in range(-4, 5):
        svg.append(f'<path d="M{cx + k * 115},{ty + 104} q10,110 0,226" stroke="#b9a189" stroke-width="3" fill="none" opacity="0.5"/>')
    # table items
    items = [(-330, 0), (-120, 30), (120, 30), (330, 0)]
    for ix, iy in items:
        svg.append(f'<ellipse cx="{cx + ix}" cy="{ty + iy}" rx="70" ry="20" fill="#ffffff" opacity="0.85"/>')
    for gx in (-220, 230):
        svg.append(f'<path d="M{cx + gx - 16},{ty - 70} L{cx + gx + 16},{ty - 70} L{cx + gx + 10},{ty - 8} L{cx + gx - 10},{ty - 8} Z" '
                   f'fill="#e9b85e" opacity="{0.4 if faded else 0.85}"/>')
    # candle
    svg.append(f'<circle cx="{cx - 30}" cy="{ty - 92}" r="90" fill="url(#bulbglow)" opacity="{0.35 if alone else 0.8}"/>'
               f'<rect x="{cx - 42}" y="{ty - 70}" width="24" height="64" rx="4" fill="#f2e6d8"/>'
               f'<path d="M{cx - 30},{ty - 98} q-10,18 0,26 q10,-8 0,-26" fill="#ffb347"/>')
    # Maya's hands and cup in the alone/connect scenes
    if alone or connect:
        mx = cx + 60
        svg.append(f'<rect x="{mx - 26}" y="{ty - 58}" width="52" height="58" rx="10" fill="{DUSK}"/>'
                   f'<ellipse cx="{mx - 34}" cy="{ty - 20}" rx="22" ry="16" fill="#f0c4a0"/>'
                   f'<ellipse cx="{mx + 34}" cy="{ty - 20}" rx="22" ry="16" fill="#f0c4a0"/>')
    # floor
    svg.append(f'<rect x="0" y="{ty + 330}" width="{w}" height="{h - ty - 330}" fill="#1a1d24"/>')
    svg.append("</svg>")
    return "".join(svg)


CHROME_CANDIDATES = ["/opt/pw-browsers/chromium/chrome-linux64/chrome", "/opt/pw-browsers/chromium-1243/chrome-linux64/chrome",
                     "chromium", "chromium-browser", "google-chrome"]


def _chrome() -> str:
    import shutil
    for c in CHROME_CANDIDATES:
        if Path(c).exists() or shutil.which(c):
            return c
    raise RuntimeError("No Chromium/Chrome found for SVG rendering.")


def render_svg(svg: str, out_png: Path, width: int, height: int) -> Path:
    """Rasterize SVG with headless Chromium (pre-installed; any Chrome works locally)."""
    import subprocess
    import tempfile

    out_png = Path(out_png).resolve()
    out_png.parent.mkdir(parents=True, exist_ok=True)
    svg = svg.replace("<svg ", f'<svg style="display:block;width:{width}px;height:{height}px" ', 1)
    with tempfile.TemporaryDirectory() as td:
        page = Path(td) / "page.html"
        faces = [("Nunito", w, f"Nunito-{w}.ttf") for w in (700, 800, 900)]
        faces += [("Montserrat", 900, "Montserrat-900.ttf"), ("Anton", 400, "Anton-400.ttf")]
        fonts = "".join(f"@font-face{{font-family:'{fam}';font-weight:{w};src:url('{(FONTS / f).as_uri()}')}}"
                        for fam, w, f in faces if (FONTS / f).exists())
        page.write_text(f"<html><head><style>{fonts}</style></head><body style='margin:0;overflow:hidden'>{svg}</body></html>",
                        encoding="utf-8")
        subprocess.run([_chrome(), "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                        f"--window-size={width},{height}", f"--screenshot={out_png}", page.as_uri()],
                       check=True, capture_output=True, timeout=120)
    return out_png


# =====================================================================================
# General-purpose primitives (landscape 1920x1080 compositions)
# =====================================================================================
CARDBOARD, CARD_DARK, TAPE = "#c9925e", "#a8743f", "#e8d3b0"
COUCH, COUCH_DARK = "#5b6b8c", "#46546f"
DEFS = """<defs>
<radialGradient id="glow"><stop offset="0" stop-color="#ffcf8f" stop-opacity="0.9"/><stop offset="1" stop-color="#ffcf8f" stop-opacity="0"/></radialGradient>
<radialGradient id="softglow"><stop offset="0" stop-color="#ffe2b8" stop-opacity="0.55"/><stop offset="1" stop-color="#ffe2b8" stop-opacity="0"/></radialGradient>
<linearGradient id="wall_day" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a3f4f"/><stop offset="1" stop-color="#5a4f55"/></linearGradient>
<linearGradient id="wall_night" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1c212b"/><stop offset="1" stop-color="#2f3444"/></linearGradient>
<linearGradient id="floor" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6b5240"/><stop offset="1" stop-color="#4a372b"/></linearGradient>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f3d9b8"/><stop offset="1" stop-color="#f6e7d2"/></linearGradient>
</defs>"""


def svg_doc(body: str, w: int = 1920, h: int = 1080) -> str:
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{DEFS}{body}</svg>'


def room(night: bool = False, window_x: float = 1380, floor_y: float = 860, lamp: bool = True) -> str:
    wall = "url(#wall_night)" if night else "url(#wall_day)"
    out = [f'<rect width="1920" height="1080" fill="{wall}"/>',
           f'<rect y="{floor_y}" width="1920" height="{1080 - floor_y}" fill="url(#floor)"/>',
           f'<rect y="{floor_y - 8}" width="1920" height="10" fill="#2a2420" opacity="0.5"/>']
    wx, wy = window_x, 170
    glass = "#1b2638" if night else "#a9c3d6"
    out.append(f'<rect x="{wx}" y="{wy}" width="360" height="380" rx="8" fill="{glass}" stroke="#5a4a40" stroke-width="16"/>'
               f'<line x1="{wx + 180}" y1="{wy}" x2="{wx + 180}" y2="{wy + 380}" stroke="#5a4a40" stroke-width="12"/>')
    if night:
        out.append(f'<circle cx="{wx + 270}" cy="{wy + 90}" r="34" fill="#f4ead8"/><circle cx="{wx + 286}" cy="{wy + 80}" r="30" fill="{glass}"/>')
        for i, bh in enumerate([110, 170, 90, 140]):
            out.append(f'<rect x="{wx + 20 + i * 82}" y="{wy + 380 - bh}" width="60" height="{bh}" fill="#24324a"/>'
                       f'<rect x="{wx + 34 + i * 82}" y="{wy + 380 - bh + 20}" width="10" height="12" fill="#f5c77e" opacity="0.7"/>')
    else:
        out.append(f'<circle cx="{wx + 90}" cy="{wy + 110}" r="40" fill="#fff4dc" opacity="0.8"/>')
    if lamp:
        lx = 220
        out.append(f'<circle cx="{lx}" cy="{floor_y - 420}" r="240" fill="url(#glow)" opacity="{0.55 if night else 0.3}"/>'
                   f'<rect x="{lx - 6}" y="{floor_y - 400}" width="12" height="400" fill="#3a2f28"/>'
                   f'<path d="M{lx - 70},{floor_y - 400} L{lx + 70},{floor_y - 400} L{lx + 45},{floor_y - 500} L{lx - 45},{floor_y - 500} Z" fill="#f2d9b0"/>'
                   f'<ellipse cx="{lx}" cy="{floor_y}" rx="70" ry="12" fill="#2a2420" opacity="0.5"/>')
    return "".join(out)


def box(x: float, y: float, w: float = 200, h: float = 160, label: bool = True) -> str:
    """Cardboard box with its bottom-left corner at (x, y)."""
    out = [f'<rect x="{x}" y="{y - h}" width="{w}" height="{h}" rx="6" fill="{CARDBOARD}"/>',
           f'<rect x="{x}" y="{y - h}" width="{w}" height="{h * 0.18}" rx="6" fill="{CARD_DARK}" opacity="0.55"/>',
           f'<rect x="{x + w / 2 - 14}" y="{y - h}" width="28" height="{h * 0.5}" fill="{TAPE}" opacity="0.9"/>']
    if label:
        out.append(f'<rect x="{x + w * 0.62}" y="{y - h * 0.45}" width="{w * 0.26}" height="{h * 0.16}" rx="3" fill="#f2e6d8" opacity="0.85"/>')
    return "".join(out)


def couch(x: float, y: float, w: float = 560, angle: float = 0, color: str = COUCH) -> str:
    """Couch with its bottom-left corner at (x, y). ``angle`` rotates around the center (degrees)."""
    h = 240
    cx, cy = x + w / 2, y - h / 2
    g = [f'<g transform="rotate({angle} {cx} {cy})">',
         f'<rect x="{x + 30}" y="{y - h}" width="{w - 60}" height="140" rx="40" fill="{COUCH_DARK}"/>',
         f'<rect x="{x + 40}" y="{y - 140}" width="{w - 80}" height="90" rx="26" fill="{color}"/>',
         f'<rect x="{x}" y="{y - 170}" width="80" height="150" rx="34" fill="{color}"/>',
         f'<rect x="{x + w - 80}" y="{y - 170}" width="80" height="150" rx="34" fill="{color}"/>',
         f'<rect x="{x + 20}" y="{y - 60}" width="{w - 40}" height="50" rx="16" fill="{COUCH_DARK}"/>',
         f'<rect x="{x + 40}" y="{y - 12}" width="22" height="16" fill="#2a2420"/><rect x="{x + w - 62}" y="{y - 12}" width="22" height="16" fill="#2a2420"/>',
         "</g>"]
    return "".join(g)


def figure(x: float, ground: float, s: float, person: dict, face: str = "smile", pose: str = "stand",
           arms: str = "down") -> str:
    """Full-body character. person = dict(shirt, skin, hair, hair_style, pants, shoes).

    pose: stand | sit_floor | sit (upper body only; caller hides legs behind furniture)
    arms: down | carry (forward, holding something at chest) | low (holding something at hip height) | wave
    """
    pants, shoes = person.get("pants", "#3b4a63"), person.get("shoes", "#2a2420")
    if pose == "stand":
        y = ground - 760 * s
    elif pose == "sit_floor":
        y = ground - 430 * s
    else:
        y = ground  # caller passes shoulder line directly
    out = []
    if pose == "stand":
        for dx in (-48, 48):
            out.append(f'<rect x="{x + dx * s - 38 * s}" y="{y + 290 * s}" width="{76 * s}" height="{ground - y - 300 * s}" rx="{30 * s}" fill="{pants}"/>'
                       f'<ellipse cx="{x + dx * s + 10 * s}" cy="{ground - 8 * s}" rx="{52 * s}" ry="{22 * s}" fill="{shoes}"/>')
    elif pose == "sit_floor":
        out.append(f'<ellipse cx="{x}" cy="{ground - 40 * s}" rx="{190 * s}" ry="{55 * s}" fill="{pants}"/>'
                   f'<ellipse cx="{x - 170 * s}" cy="{ground - 20 * s}" rx="{45 * s}" ry="{22 * s}" fill="{shoes}"/>'
                   f'<ellipse cx="{x + 170 * s}" cy="{ground - 20 * s}" rx="{45 * s}" ry="{22 * s}" fill="{shoes}"/>')
    p = Person(x, y, s, person["shirt"], person["skin"], person["hair"], person["hair_style"], face)
    out.append(_person(p).replace(f'L{x - 115 * s},{y + 330 * s} L{x - 115 * s}', f'L{x - 115 * s},{y + 330 * s} L{x - 115 * s}'))
    sleeve, skin = person["shirt"], person["skin"]
    sw = 44 * s
    if arms == "down":
        for d in (-1, 1):
            out.append(f'<path d="M{x + d * 100 * s},{y + 60 * s} Q{x + d * 135 * s},{y + 180 * s} {x + d * 120 * s},{y + 300 * s}" '
                       f'stroke="{sleeve}" stroke-width="{sw}" stroke-linecap="round" fill="none"/>'
                       f'<circle cx="{x + d * 120 * s}" cy="{y + 318 * s}" r="{24 * s}" fill="{skin}"/>')
    elif arms in ("carry", "low"):
        hy = y + (170 if arms == "carry" else 330) * s
        for d in (-1, 1):
            out.append(f'<path d="M{x + d * 100 * s},{y + 60 * s} Q{x + d * 150 * s},{hy - 40 * s} {x + d * 125 * s},{hy}" '
                       f'stroke="{sleeve}" stroke-width="{sw}" stroke-linecap="round" fill="none"/>')
        out.append(f'<g data-hands="{x},{hy}"></g>')
    elif arms == "wave":
        out.append(f'<path d="M{x - 100 * s},{y + 60 * s} Q{x - 135 * s},{y + 180 * s} {x - 120 * s},{y + 300 * s}" stroke="{sleeve}" stroke-width="{sw}" stroke-linecap="round" fill="none"/>'
                   f'<circle cx="{x - 120 * s}" cy="{y + 318 * s}" r="{24 * s}" fill="{skin}"/>'
                   f'<path d="M{x + 100 * s},{y + 60 * s} Q{x + 190 * s},{y - 20 * s} {x + 180 * s},{y - 130 * s}" stroke="{sleeve}" stroke-width="{sw}" stroke-linecap="round" fill="none"/>'
                   f'<circle cx="{x + 180 * s}" cy="{y - 150 * s}" r="{26 * s}" fill="{skin}"/>')
    return "".join(out)


def hands(x: float, y: float, s: float, skin: str, spread: float = 125) -> str:
    return "".join(f'<circle cx="{x + d * spread * s}" cy="{y}" r="{24 * s}" fill="{skin}"/>' for d in (-1, 1))


def _wrap(text: str, width: int) -> list[str]:
    lines, cur = [], ""
    for w in text.split():
        if len(cur) + len(w) + 1 > width and cur:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    return lines + ([cur] if cur else [])


def _esc(t: str) -> str:
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def phone_closeup(contact: str, messages: list[tuple[str, str]], typing: str | None = None,
                  deleted: str | None = None, skin: str = "#e9b48f", sleeve: str = EMBER, night: bool = False) -> str:
    """Big phone held in two hands. messages: [("in"|"out", text)]. typing: text in the input field."""
    bg = (f'<rect width="1920" height="1080" fill="{"url(#wall_night)" if night else "url(#wall_day)"}"/>'
          + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#glow)" opacity="0.35"/>'
                    for x, y, r in [(260, 260, 160), (1650, 220, 200), (1500, 820, 150), (420, 860, 180), (1150, 120, 120)]))
    px, py, pw, ph = 620, 40, 680, 1000
    fs, lh, wrap = 42, 54, 21
    out = [bg, f'<rect x="{px - 16}" y="{py - 16}" width="{pw + 32}" height="{ph + 32}" rx="84" fill="#14161a"/>',
           f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="68" fill="#f6f1ea"/>',
           f'<path d="M{px},{py + 140} L{px},{py + 68} Q{px},{py} {px + 68},{py} L{px + pw - 68},{py} Q{px + pw},{py} {px + pw},{py + 68} L{px + pw},{py + 140} Z" fill="#ebe3d8"/>',
           f'<circle cx="{px + 90}" cy="{py + 76}" r="36" fill="#8aa37b"/>',
           f'<text x="{px + 146}" y="{py + 92}" font-family="Nunito" font-weight="800" font-size="44" fill="#2a2420">{_esc(contact)}</text>']
    y = py + 190
    for side, text in messages:
        lines = _wrap(text, wrap)
        bh = 36 + lh * len(lines)
        bw = min(pw - 120, 52 + max(len(l) for l in lines) * 23)
        bx = px + 40 if side == "in" else px + pw - 40 - bw
        fill, col = ("#e3dbd0", "#2a2420") if side == "in" else (EMBER, "#ffffff")
        out.append(f'<rect x="{bx}" y="{y}" width="{bw}" height="{bh}" rx="32" fill="{fill}"/>')
        for i, l in enumerate(lines):
            out.append(f'<text x="{bx + 26}" y="{y + 60 + i * lh}" font-family="Nunito" font-weight="700" font-size="{fs}" fill="{col}">{_esc(l)}</text>')
        y += bh + 30
    iy = py + ph - 250
    if typing is None and not deleted:  # reading view: no input field
        iy = None
    if deleted:
        out.append(f'<text x="{px + 56}" y="{iy - 40}" font-family="Nunito" font-weight="700" font-size="36" fill="#a39686" '
                   f'text-decoration="line-through">{_esc(deleted)}</text>')
    if iy is not None:
        out.append(f'<rect x="{px + 32}" y="{iy}" width="{pw - 64}" height="100" rx="50" fill="#ffffff" stroke="#d9cfc2" stroke-width="3"/>')
    if typing is not None and iy is not None:
        tfs = min(fs, int((pw - 150) / max(len(typing), 1) / 0.52))  # shrink long drafts to fit the field
        out.append(f'<text x="{px + 70}" y="{iy + 64}" font-family="Nunito" font-weight="700" font-size="{tfs}" fill="#2a2420">{_esc(typing)}</text>'
                   f'<rect x="{px + 74 + len(typing) * tfs * 0.515}" y="{iy + 24}" width="5" height="54" fill="{EMBER}"/>')
    for hx in (px - 10, px + pw + 10):  # hands at the lower corners, below the input field
        out.append(f'<ellipse cx="{hx}" cy="{py + ph + 40}" rx="110" ry="150" fill="{skin}"/>'
                   f'<rect x="{hx - 125}" y="{py + ph + 150}" width="250" height="120" fill="{sleeve}"/>')
    return "".join(out)


def thought_bubble(cx: float, cy: float, text: str, w: float = 460, tail_to: tuple[float, float] | None = None) -> str:
    lines = _wrap(text, 22)
    h = 70 + 46 * len(lines)
    out = []
    if tail_to:
        tx, ty = tail_to
        for k, r in enumerate((14, 10, 7)):
            f = (k + 1) / 4
            out.append(f'<circle cx="{cx + (tx - cx) * f}" cy="{cy + h / 2 + (ty - cy - h / 2) * f}" r="{r}" fill="#f2e6d8" opacity="0.92"/>')
    for dx, dy, r in [(-w / 2 + 60, 0, 70), (w / 2 - 60, 0, 70), (0, -h / 2 + 20, 80), (0, h / 2 - 20, 80), (-w / 4, -h / 2 + 30, 66), (w / 4, h / 2 - 30, 66)]:
        out.append(f'<circle cx="{cx + dx}" cy="{cy + dy}" r="{r}" fill="#f2e6d8" opacity="0.92"/>')
    out.append(f'<rect x="{cx - w / 2 + 20}" y="{cy - h / 2}" width="{w - 40}" height="{h}" rx="{h / 2}" fill="#f2e6d8" opacity="0.92"/>')
    for i, l in enumerate(lines):
        out.append(f'<text x="{cx}" y="{cy - (len(lines) - 1) * 23 + i * 46 + 12}" text-anchor="middle" font-family="Nunito" '
                   f'font-weight="800" font-size="36" fill="#2a2420">{_esc(l)}</text>')
    return "".join(out)


def speech_bubble(x: float, y: float, text: str, tail: str = "down-left") -> str:
    w = 40 + len(text) * 19
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="76" rx="34" fill="#f2e6d8"/>']
    tx = x + 40 if tail == "down-left" else x + w - 40
    out.append(f'<path d="M{tx - 14},{y + 70} L{tx + (-20 if tail == "down-left" else 20)},{y + 110} L{tx + 16},{y + 70} Z" fill="#f2e6d8"/>')
    out.append(f'<text x="{x + w / 2}" y="{y + 50}" text-anchor="middle" font-family="Nunito" font-weight="800" font-size="34" fill="#2a2420">{_esc(text)}</text>')
    return "".join(out)
