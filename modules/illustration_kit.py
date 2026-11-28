"""Original flat cartoon illustrations, drawn as SVG and rasterized locally (free, no licensing risk).

A small "character kit" keeps characters consistent across scenes: the same people, colors and
room appear in every image of a story, only their state changes. Scenes are composed in
Python, written as SVG, and rendered to PNG with the pre-installed Chromium (Playwright).

Assets made here are original work of The Human Side and are registered with that license.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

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
        page.write_text(f"<html><body style='margin:0;overflow:hidden'>{svg}</body></html>", encoding="utf-8")
        subprocess.run([_chrome(), "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                        f"--window-size={width},{height}", f"--screenshot={out_png}", page.as_uri()],
                       check=True, capture_output=True, timeout=120)
    return out_png
