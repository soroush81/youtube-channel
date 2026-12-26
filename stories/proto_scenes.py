"""Animation prototype (owner master prompt 2026-12-19, docs/style/ANIMATION_MASTER_PROMPT.md).

Scenes built with rig v5 (modules/rig5.py) in layered environments (background / middle ground / foreground with
parallax and depth-of-field), colours only from modules/color_palette.py, every frame through style.brand().

    python stories/proto_scenes.py stills      -> exports/previews/prototype/*.png (environment + one still per scene)
    python stories/proto_scenes.py anim        -> exports/previews/prototype/prototype_sequence_v1.mp4 (1080p30)
"""
from __future__ import annotations

import math
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from modules import rig5 as R  # noqa: E402
from modules.character import _shade, bubble, ease, ease_io  # noqa: E402
from modules.color_palette import C  # noqa: E402
from modules.style import brand  # noqa: E402

OUT = ROOT / "exports" / "previews" / "prototype"
W, H = 1920, 1080
WOOD, WOOD_TOP, WOOD_DK = C.warm_brown, _shade(C.warm_brown, 0.22), _shade(C.warm_brown, -0.25)
LEAF, LEAF_DK, LEAF_LT = "#6f9473", "#5a7d5f", "#86ab85"


def svg(body: str) -> str:
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{body}</svg>'


def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def words_for(text: str, t0: float, t1: float) -> list[dict]:
    """Synthetic word timings for lip-sync (syllable-weighted), until the real narration timings are used."""
    ws = text.replace("…", " ").split()
    wt = [max(1, len([c for c in w.lower() if c in "aeiouy"])) + 0.6 for w in ws]
    tot, cur, out = sum(wt), t0, []
    for w, k in zip(ws, wt):
        d = (t1 - t0) * k / tot
        out.append(dict(text=w.strip(".,?!"), start=cur, end=cur + d * 0.86))
        cur += d
    return out


def blur_defs() -> str:
    return ('<defs><filter id="dof" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="7"/></filter>'
            '<filter id="dof2" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="3"/></filter>'
            '<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="18"/></filter>'
            f'<radialGradient id="lampglow"><stop offset="0" stop-color="{C.golden_yellow}" stop-opacity="0.55"/>'
            f'<stop offset="1" stop-color="{C.golden_yellow}" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="vign" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{C.dark_outline}" stop-opacity="0.10"/>'
            f'<stop offset="0.25" stop-color="{C.dark_outline}" stop-opacity="0"/><stop offset="0.8" stop-color="{C.dark_outline}" stop-opacity="0"/>'
            f'<stop offset="1" stop-color="{C.dark_outline}" stop-opacity="0.16"/></linearGradient></defs>')


def layer(body: str, cam: float, depth: float, zoom: float = 1.0) -> str:
    """Parallax: deeper layers (small depth) move and zoom less with the camera."""
    z = 1 + (zoom - 1) * depth
    return f'<g transform="translate({960 - cam * depth:.2f},540) scale({z:.4f}) translate(-960,-540)">{body}</g>'


# ============================================================================================ café environment
def cafe_bg(t: float) -> str:
    """Background: back wall, two arched windows onto a sunny street, menu board, shelves, pendant lamps."""
    o = [f'<rect x="-200" width="2320" height="1080" fill="{C.soft_cream}"/>',
         f'<rect x="-200" y="610" width="2320" height="470" fill="{C.warm_beige}"/>',
         f'<rect x="-200" y="604" width="2320" height="12" fill="{_shade(C.warm_beige, -0.12)}"/>']
    # vertical panelling on the lower wall
    o += [f'<line x1="{x}" y1="616" x2="{x}" y2="1080" stroke="{_shade(C.warm_beige, -0.08)}" stroke-width="3"/>' for x in range(-160, 2100, 70)]
    for wx in (180, 1240):                                  # arched windows with the street outside
        ww, wh, top = 520, 520, 90
        arch = f"M{wx},{top + wh} L{wx},{top + ww / 2} A{ww / 2},{ww / 2} 0 0 1 {wx + ww},{top + ww / 2} L{wx + ww},{top + wh} Z"
        cid = f"win{wx}"
        street = [f'<rect x="{wx}" y="{top}" width="{ww}" height="{wh}" fill="#cfe0e6"/>',
                  f'<rect x="{wx}" y="{top + 300}" width="{ww}" height="{wh - 300}" fill="#e9dccb"/>']
        rnd = random.Random(wx)
        bx = wx - 40
        while bx < wx + ww:                                 # houses across the street
            bw = rnd.randint(120, 190)
            bh = rnd.randint(200, 300)
            col = rnd.choice([_shade(C.sage_green, 0.25), _shade(C.warm_coral, 0.35), _shade(C.soft_blue, 0.2), _shade(C.golden_yellow, 0.3)])
            street.append(f'<rect x="{bx}" y="{top + 400 - bh}" width="{bw}" height="{bh}" fill="{col}"/>')
            for r in range(3):
                for c in range(2):
                    street.append(f'<rect x="{bx + 22 + c * (bw - 64) / 1.0 * 0.9:.0f}" y="{top + 430 - bh + r * 62}" width="26" height="36" '
                                  f'fill="{_shade(col, -0.18)}" opacity="0.7"/>')
            bx += bw + 8
        street.append(f'<rect x="{wx}" y="{top + 400}" width="{ww}" height="120" fill="#cbbba7"/>')
        # a passer-by silhouette crosses the street (life in the background)
        px = wx - 60 + ((t * 70 + wx) % (ww + 120))
        street.append(f'<g opacity="0.55"><circle cx="{px:.1f}" cy="{top + 352}" r="11" fill="{_shade(C.warm_brown, 0.1)}"/>'
                      f'<rect x="{px - 12:.1f}" y="{top + 364}" width="24" height="46" rx="10" fill="{_shade(C.deep_blue, 0.35)}"/></g>')
        o.append(f'<clipPath id="{cid}"><path d="{arch}"/></clipPath><g clip-path="url(#{cid})">{"".join(street)}'
                 f'<path d="M{wx + 60},{top} L{wx + 200},{top} L{wx + 80},{top + wh} L{wx - 60},{top + wh} Z" fill="#ffffff" opacity="0.22"/></g>')
        o.append(f'<path d="{arch}" fill="none" stroke="{WOOD}" stroke-width="18"/>'
                 f'<line x1="{wx + ww / 2}" y1="{top}" x2="{wx + ww / 2}" y2="{top + wh}" stroke="{WOOD}" stroke-width="10"/>'
                 f'<line x1="{wx}" y1="{top + 300}" x2="{wx + ww}" y2="{top + 300}" stroke="{WOOD}" stroke-width="10"/>'
                 f'<rect x="{wx - 24}" y="{top + wh}" width="{ww + 48}" height="22" rx="6" fill="{WOOD_TOP}"/>')
    # menu board (deep blue accent)
    o.append(f'<rect x="790" y="120" width="340" height="230" rx="14" fill="{C.deep_blue}" stroke="{WOOD}" stroke-width="12"/>'
             f'<text x="960" y="180" text-anchor="middle" font-family="Nunito" font-weight="800" font-size="34" fill="{C.soft_cream}">MENU</text>'
             + "".join(f'<line x1="830" y1="{215 + k * 34}" x2="{980 + (k % 2) * 40}" y2="{215 + k * 34}" stroke="{C.soft_cream}" stroke-width="6" '
                       f'stroke-linecap="round" opacity="0.6"/><circle cx="1080" cy="{215 + k * 34}" r="6" fill="{C.golden_yellow}"/>' for k in range(4)))
    # shelf with jars and cups
    o.append(f'<rect x="800" y="420" width="320" height="16" rx="4" fill="{WOOD}"/>')
    for k, (col, h) in enumerate(((C.sage_green, 62), (C.golden_yellow, 48), (C.warm_coral, 70), (C.soft_blue, 54), (C.deep_lavender, 44))):
        x = 820 + k * 60
        o.append(f'<rect x="{x}" y="{420 - h}" width="42" height="{h}" rx="8" fill="{_shade(col, 0.05)}" stroke="{_shade(col, -0.35)}" stroke-width="3"/>'
                 f'<rect x="{x + 4}" y="{420 - h - 8}" width="34" height="10" rx="3" fill="{WOOD_DK}"/>')
    # pendant lamps (sway a little, glow)
    for k, lx in enumerate((560, 1460)):
        sw = math.sin(t * 0.9 + k) * 2.5
        o.append(f'<g transform="rotate({sw:.2f} {lx} -20)"><line x1="{lx}" y1="-20" x2="{lx}" y2="130" stroke="{C.dark_outline}" stroke-width="3"/>'
                 f'<ellipse cx="{lx}" cy="200" rx="150" ry="110" fill="url(#lampglow)"/>'
                 f'<path d="M{lx - 46},176 Q{lx},112 {lx + 46},176 Z" fill="{C.golden_yellow}" stroke="{_shade(C.golden_yellow, -0.4)}" stroke-width="3"/>'
                 f'<ellipse cx="{lx}" cy="178" rx="20" ry="7" fill="#fff6d8"/></g>')
    return "".join(o)


def cafe_mid(t: float) -> str:
    """Middle ground: counter with an espresso machine, potted plants, another table with a customer silhouette."""
    o = [f'<rect x="1540" y="560" width="520" height="300" fill="{WOOD}"/>',
         f'<rect x="1520" y="545" width="560" height="26" rx="6" fill="{WOOD_TOP}"/>',
         f'<rect x="1580" y="600" width="420" height="10" fill="{WOOD_DK}" opacity="0.5"/>',
         f'<rect x="1640" y="455" width="150" height="92" rx="12" fill="{_shade(C.soft_blue, -0.25)}" stroke="{C.dark_outline}" stroke-width="3"/>',
         f'<rect x="1660" y="475" width="110" height="20" rx="4" fill="{C.soft_cream}" opacity="0.7"/>']
    for k in range(2):                                      # espresso steam
        ph = (t * 0.7 + k * 0.5) % 1
        o.append(f'<path d="M{1690 + k * 40},{445 - ph * 60} q10,-15 0,-30 q-10,-15 0,-30" stroke="#ffffff" stroke-width="5" fill="none" '
                 f'stroke-linecap="round" opacity="{0.45 * math.sin(math.pi * ph):.2f}"/>')
    for px, sc in ((-10, 1.0), (1480, 0.8)):                # potted plants
        sway = math.sin(t * 0.8 + px) * 2
        leaves = "".join(f'<path d="M0,0 Q{-40 + k * 20},{-120 - (k % 2) * 40} {-70 + k * 35},{-200 + abs(k - 3) * 22}" stroke="{LEAF if k % 2 else LEAF_DK}" '
                         f'stroke-width="18" fill="none" stroke-linecap="round"/>' for k in range(7))
        o.append(f'<g transform="translate({px + 90},{860}) scale({sc})"><g transform="rotate({sway:.2f} 0 -40)">'
                 f'<g transform="translate(0,-110)">{leaves}</g></g>'
                 f'<path d="M-55,-120 L55,-120 L42,0 L-42,0 Z" fill="{C.warm_coral}" stroke="{_shade(C.warm_coral, -0.4)}" stroke-width="3"/></g>')
    o.append(f'<rect x="-200" y="860" width="2320" height="220" fill="{_shade(C.warm_brown, 0.32)}"/>')
    o += [f'<line x1="{x}" y1="860" x2="{x - 160}" y2="1080" stroke="{_shade(C.warm_brown, 0.18)}" stroke-width="3" opacity="0.6"/>' for x in range(-100, 2200, 220)]
    return "".join(o)


def cafe_fg_blur(t: float) -> str:
    """Out-of-focus foreground (depth of field): a big leaf at the left edge, a chair back at the right."""
    sw = math.sin(t * 0.7) * 1.5
    return (f'<g filter="url(#dof)" opacity="0.92"><g transform="rotate({sw:.2f} -40 1100)">'
            f'<path d="M-60,1100 Q40,820 210,760 Q120,930 -60,1100 Z" fill="{LEAF_DK}"/>'
            f'<path d="M-80,1000 Q-10,700 120,600 Q80,820 -80,1000 Z" fill="{LEAF}"/></g>'
            f'<rect x="1800" y="700" width="40" height="400" rx="16" fill="{WOOD_DK}"/>'
            f'<rect x="1760" y="760" width="220" height="36" rx="14" fill="{WOOD}"/></g>')


def cafe_environment(t: float, cam: float = 0.0, zoom: float = 1.0) -> str:
    return (blur_defs() + layer(cafe_bg(t), cam, 0.35, zoom) + layer(cafe_mid(t), cam, 0.6, zoom)
            + layer(cafe_fg_blur(t), cam, 1.5, zoom) + f'<rect width="{W}" height="{H}" fill="url(#vign)"/>')


# ============================================================================================ scene 1: conversation
def chair_back(x, y, s, flip=1) -> str:
    return (f'<g transform="translate({x},{y}) scale({s * flip},{s})"><rect x="-120" y="-330" width="34" height="330" rx="12" fill="{WOOD_DK}"/>'
            f'<rect x="-128" y="-340" width="150" height="34" rx="14" fill="{WOOD}"/>'
            f'<rect x="-128" y="-250" width="150" height="20" rx="8" fill="{WOOD}"/></g>')


def table_front(t: float) -> str:
    """Café table at eye level: thin top surface, front edge, pedestal; two cups with rising steam, a plate."""
    o = [f'<ellipse cx="960" cy="868" rx="600" ry="24" fill="{WOOD_TOP}"/>',
         f'<path d="M360,868 L1560,868 L1560,890 Q960,920 360,890 Z" fill="{WOOD}"/>',
         f'<rect x="930" y="900" width="60" height="200" fill="{WOOD_DK}"/>',
         f'<ellipse cx="960" cy="862" rx="560" ry="9" fill="#ffffff" opacity="0.12"/>']
    for cx, col in ((760, C.soft_cream), (1160, C.sage_green)):
        o.append(f'<ellipse cx="{cx}" cy="868" rx="62" ry="10" fill="{_shade(C.dark_outline, 0.5)}" opacity="0.3"/>'
                 f'<ellipse cx="{cx}" cy="864" rx="56" ry="10" fill="#fffaf3" stroke="{C.dark_outline}" stroke-width="3"/>'
                 f'<path d="M{cx - 34},800 L{cx + 34},800 L{cx + 28},860 Q{cx},868 {cx - 28},860 Z" fill="{col}" stroke="{C.dark_outline}" stroke-width="3"/>'
                 f'<path d="M{cx + 32},812 q26,2 22,22 q-4,16 -26,14" stroke="{C.dark_outline}" stroke-width="7" fill="none"/>'
                 f'<path d="M{cx + 32},812 q26,2 22,22 q-4,16 -26,14" stroke="{col}" stroke-width="3" fill="none"/>'
                 f'<ellipse cx="{cx}" cy="801" rx="33" ry="7" fill="{WOOD_DK}"/>')
        for k in range(3):
            ph = (t * 0.45 + k / 3 + cx / 700) % 1
            o.append(f'<path d="M{cx - 14 + k * 14},{790 - ph * 90} q12,-14 0,-28 q-12,-14 0,-28" stroke="#ffffff" stroke-width="5" '
                     f'fill="none" stroke-linecap="round" opacity="{0.55 * math.sin(math.pi * ph):.2f}"/>')
    o.append(f'<ellipse cx="960" cy="866" rx="70" ry="11" fill="#fffaf3" stroke="{C.dark_outline}" stroke-width="3"/>'
             f'<path d="M920,858 Q960,820 1000,858 Z" fill="{C.golden_yellow}" stroke="{_shade(C.golden_yellow, -0.45)}" stroke-width="3"/>'
             f'<path d="M935,850 q8,-14 14,0 M955,846 q8,-16 14,0 M975,850 q6,-12 12,0" stroke="{_shade(C.golden_yellow, -0.3)}" stroke-width="2.5" fill="none"/>')
    return "".join(o)


CONV = [  # speaker, line, start, end
    ("lena", "Where did this whole year even go?", 0.7, 2.6),
    ("jess", "Same café. Same table. Same order.", 3.0, 5.0),
    ("lena", "So the days just… blur together.", 5.5, 7.4),
]


def scene_conversation(t: float) -> str:
    cam = -30 + 60 * ease_io(t / 8)
    zoom = 1.0 + 0.05 * ease_io(t / 8)
    talk = {who: [(a, b, txt) for w, txt, a, b in CONV if w == who] for who in ("lena", "jess")}

    def cur(who):
        for a, b, txt in talk[who]:
            if a - 0.05 <= t <= b + 0.05:
                return (a, b), words_for(txt, a, b)
        return None, None
    lt, lw = cur("lena")
    jt, jw = cur("jess")
    lena = R.figure(R.LENA, 650, 911, 1.0, t, turn=0.45, sit=True, talk=lt, words=lw, seed="lena",
                    expr=[(0, "thinking"), (0.6, "calm"), (3.0, "calm"), (4.2, "shocked"), (5.3, "sad"), (7.5, "thinking")],
                    look=[(0, 0.2), (0.6, 0.5)], gaze_y=[(0, 0.7), (0.6, 0.0), (7.5, 0.5)],
                    pose=[(0, "table"), (0.9, "explain"), (2.8, "table"), (5.6, "heart"), (7.6, "table")], head_turn=[(0, 0.0), (3.0, 0.12)])
    jess = R.figure(R.JESS, 1290, 911, 1.0, t, turn=-0.45, sit=True, talk=jt, words=jw, seed="jess",
                    expr=[(0, "calm"), (2.9, "happy"), (5.2, "calm"), (7.2, "happy")], look=[(0, -0.5)],
                    pose=[(0, "table"), (3.1, "open"), (5.2, "table")], head_turn=[(0, 0.0), (5.6, -0.1)], tilt=[(0, 0), (5.6, -4)])
    chars = (f'<clipPath id="tbl"><rect x="-300" y="-200" width="2520" height="1078"/></clipPath>'
             f'<g clip-path="url(#tbl)">{chair_back(560, 900, 1.0)}{chair_back(1380, 900, 1.0, -1)}{lena}{jess}</g>')
    world = chars + table_front(t)
    bubbles = ""
    for who, txt, a, b in CONV:
        k = clamp((t - a + 0.15) / 0.3) * clamp((b + 0.6 - t) / 0.3)
        x = 560 if who == "lena" else 1380
        bubbles += bubble(x, 250, txt, k, tail_to=(650 if who == "lena" else 1290, 400), size=40, maxw=800)
    body = (cafe_environment(t, cam, zoom) + layer(world, cam, 1.0, zoom) + layer(bubbles, cam, 1.0, zoom)
            + f'<rect width="{W}" height="{H}" fill="url(#vign)"/>')
    return svg(body)


# ============================================================================================ scene 2: infographic
DAYS = [("same", "cup"), ("same", "cup"), ("new", "boat"), ("same", "cup"), ("same", "cup"), ("same", "cup"), ("new", "mountain"),
        ("same", "cup")]


def day_icon(kind: str, cx: float, cy: float, col: str) -> str:
    if kind == "cup":
        return (f'<path d="M{cx - 22},{cy - 18} L{cx + 22},{cy - 18} L{cx + 18},{cy + 20} L{cx - 18},{cy + 20} Z" fill="{col}"/>'
                f'<path d="M{cx + 20},{cy - 10} q16,2 12,16 q-3,8 -14,8" stroke="{col}" stroke-width="6" fill="none"/>')
    if kind == "boat":
        return (f'<path d="M{cx - 40},{cy + 6} L{cx + 40},{cy + 6} L{cx + 28},{cy + 26} L{cx - 28},{cy + 26} Z" fill="{C.warm_coral}"/>'
                f'<path d="M{cx},{cy - 40} L{cx},{cy + 4} L{cx + 30},{cy + 4} Z" fill="#ffffff" stroke="{C.dark_outline}" stroke-width="3"/>'
                f'<path d="M{cx - 50},{cy + 34} q12,-8 25,0 t25,0 t25,0 t25,0" stroke="{C.soft_blue}" stroke-width="5" fill="none"/>')
    return (f'<path d="M{cx - 46},{cy + 28} L{cx - 10},{cy - 30} L{cx + 8},{cy - 4} L{cx + 20},{cy - 18} L{cx + 48},{cy + 28} Z" fill="{C.sage_green}" '
            f'stroke="{C.dark_outline}" stroke-width="3"/><path d="M{cx - 18},{cy - 17} L{cx - 10},{cy - 30} L{cx - 2},{cy - 17} Z" fill="#ffffff"/>'
            f'<circle cx="{cx + 30}" cy="{cy - 30}" r="10" fill="{C.golden_yellow}"/>')


def scene_infographic(t: float) -> str:
    cam = 20 - 40 * ease_io(t / 6.5)
    zoom = 1.03
    o = []
    # string with clips across the wall
    o.append(f'<path d="M560,250 Q1180,300 1820,250" stroke="{WOOD}" stroke-width="5" fill="none"/>')
    same_idx = [i for i, d in enumerate(DAYS) if d[0] == "same"]
    merge = ease_io(clamp((t - 1.8) / 1.5))
    for i, (kind, icon) in enumerate(DAYS):
        pop = ease(clamp((t - 0.15 - i * 0.12) / 0.35))
        if pop <= 0:
            continue
        x0 = 640 + i * 152
        y0 = 290 + 22 * math.sin(math.pi * (x0 - 560) / 1260)
        if kind == "same":
            j = same_idx.index(i)
            tx, ty = 820 + j * 6, 330 + j * 6               # routine days slide into one stack
            x = x0 + (tx - x0) * merge
            y = y0 + (ty - y0) * merge + math.sin(math.pi * merge) * -30
            sc = 1 - 0.1 * merge
            fill, ink, glow = "#ece2d4", _shade(C.warm_beige, -0.38), ""
            op = 1 - 0.55 * merge * (j < len(same_idx) - 1)
        else:
            x, y = x0 + (1300 + (i == 6) * 240 - x0) * merge, y0 + 40 * merge
            sc = 1 + 0.32 * merge
            fill, ink, op = "#fffaf3", C.dark_outline, 1
            glow = (f'<rect x="-82" y="-8" width="164" height="200" rx="16" fill="{C.golden_yellow}" filter="url(#glow)" opacity="{0.8 * merge:.2f}"/>')
        sway = math.sin(t * 1.6 + i) * 2.2 * (1 - merge * 0.6)
        o.append(f'<g opacity="{op * pop:.2f}" transform="translate({x:.1f},{y:.1f}) rotate({sway:.2f}) scale({sc * (0.6 + 0.4 * pop):.3f})">{glow}'
                 f'<rect x="-66" y="6" width="132" height="168" rx="10" fill="{fill}" stroke="{_shade(fill, -0.3)}" stroke-width="3"/>'
                 f'<rect x="-52" y="22" width="104" height="96" rx="6" fill="{_shade(fill, -0.06)}"/>'
                 + day_icon(icon, 0, 70, ink if icon == "cup" else ink)
                 + f'<line x1="-40" y1="142" x2="40" y2="142" stroke="{_shade(fill, -0.25)}" stroke-width="7" stroke-linecap="round"/>'
                 f'<rect x="-10" y="-8" width="20" height="26" rx="4" fill="{C.golden_yellow if kind == "new" else WOOD}"/></g>')
    lab = ease(clamp((t - 3.6) / 0.5))
    if lab > 0:
        o.append(f'<g opacity="{lab:.2f}"><text x="830" y="600" text-anchor="middle" font-family="Nunito" font-weight="800" font-size="40" '
                 f'fill="{_shade(C.warm_beige, -0.5)}">ROUTINE DAYS</text>'
                 f'<text x="830" y="644" text-anchor="middle" font-family="Nunito" font-weight="700" font-size="30" fill="{_shade(C.warm_beige, -0.45)}">blur into one</text>'
                 f'<text x="1420" y="640" text-anchor="middle" font-family="Nunito" font-weight="800" font-size="40" fill="{C.dark_outline}">NEW DAYS</text>'
                 f'<text x="1420" y="684" text-anchor="middle" font-family="Nunito" font-weight="700" font-size="30" fill="{_shade(C.golden_yellow, -0.45)}">stay sharp</text></g>')
    lena = R.figure(R.LENA, 330, 1010, 0.86, t, turn=0.5, seed="lena2",
                    expr=[(0, "calm"), (2.0, "shocked"), (3.2, "happy")], look=[(0, 0.6)], gaze_y=[(0, -0.5)],
                    pose=[(0, "down"), (1.6, "point_r"), (4.6, "chin_r")], head_turn=[(0, 0.1)], tilt=[(0, 0), (3.2, 5)])
    body = (cafe_environment(t, cam, zoom) + layer(f'<rect x="-200" width="2400" height="1080" fill="{C.soft_cream}" opacity="0.35"/>', cam, 0.5, zoom)
            + layer("".join(o), cam, 0.8, zoom) + layer(lena, cam, 1.0, zoom) + f'<rect width="{W}" height="{H}" fill="url(#vign)"/>')
    return svg(body)


# ============================================================================================ scene 3: emotional
def night_room(t: float, warm: float) -> str:
    """Lena's room at night: big window with rain over a deep-blue city, warm desk lamp (warm = lamp strength)."""
    o = [f'<defs><linearGradient id="nwall" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{_shade(C.warm_brown, 0.25)}"/>'
         f'<stop offset="0.35" stop-color="{_shade(C.deep_blue, 0.22)}"/><stop offset="1" stop-color="{_shade(C.deep_blue, 0.08)}"/></linearGradient></defs>',
         f'<rect x="-200" width="2400" height="1080" fill="url(#nwall)"/>',
         f'<rect x="-200" y="760" width="2400" height="320" fill="{_shade(C.deep_blue, -0.1)}"/>']
    wx, wy, ww, wh = 700, 110, 900, 600
    city = [f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" fill="{C.deep_blue}"/>',
            f'<rect x="{wx}" y="{wy + 380}" width="{ww}" height="{wh - 380}" fill="{_shade(C.deep_blue, -0.25)}"/>']
    rnd = random.Random(7)
    bx = wx - 30
    while bx < wx + ww:
        bw, bh = rnd.randint(90, 160), rnd.randint(160, 330)
        city.append(f'<rect x="{bx}" y="{wy + 470 - bh}" width="{bw}" height="{bh + 200}" fill="{_shade(C.deep_blue, 0.12 + rnd.random() * 0.1)}"/>')
        for r in range(int(bh / 50)):
            for c in range(int(bw / 40)):
                if rnd.random() < 0.35:
                    on = 1 if (rnd.random() > 0.15 or t > 3.6) else 0
                    city.append(f'<rect x="{bx + 12 + c * 40}" y="{wy + 490 - bh + r * 50}" width="18" height="24" fill="{C.golden_yellow}" opacity="{0.75 * on:.2f}"/>')
        bx += bw + 10
    # rain: streaks on the glass
    for k in range(70):
        r2 = random.Random(k)
        x = wx + r2.random() * ww
        sp = 700 + r2.random() * 400
        y = wy + ((r2.random() * wh + t * sp) % (wh + 80)) - 40
        city.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x - 6:.1f}" y2="{y + 38:.1f}" stroke="#cfe0ea" stroke-width="2.4" opacity="0.45"/>')
    for k in range(26):                                     # slow drops sliding down
        r2 = random.Random(100 + k)
        x = wx + r2.random() * ww
        y = wy + ((r2.random() * wh + t * (30 + r2.random() * 40)) % wh)
        city.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="4" ry="6" fill="#e6f0f5" opacity="0.55"/>')
    o.append(f'<clipPath id="nwin"><rect x="{wx}" y="{wy}" width="{ww}" height="{wh}"/></clipPath><g clip-path="url(#nwin)">{"".join(city)}</g>')
    o.append(f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" fill="none" stroke="{_shade(WOOD, -0.2)}" stroke-width="22"/>'
             f'<line x1="{wx + ww / 2}" y1="{wy}" x2="{wx + ww / 2}" y2="{wy + wh}" stroke="{_shade(WOOD, -0.2)}" stroke-width="12"/>'
             f'<rect x="{wx - 40}" y="{wy + wh}" width="{ww + 80}" height="28" rx="6" fill="{WOOD}"/>')
    # curtain
    o.append(f'<path d="M{wx - 120},60 L{wx + 20},60 Q{wx + 50},400 {wx},760 L{wx - 150},760 Q{wx - 110},400 {wx - 120},60 Z" '
             f'fill="{_shade(C.deep_lavender, -0.32)}"/>'
             f'<path d="M{wx - 120},60 L{wx - 60},60 Q{wx - 50},400 {wx - 90},760 L{wx - 150},760 Q{wx - 110},400 {wx - 120},60 Z" fill="{C.golden_yellow}" opacity="{0.10 + 0.12 * warm:.2f}"/>'
             + "".join(f'<path d="M{wx - 100 + k * 30},70 Q{wx - 80 + k * 30},400 {wx - 120 + k * 30},750" stroke="{_shade(C.deep_lavender, -0.4)}" '
                       f'stroke-width="4" fill="none" opacity="0.6"/>' for k in range(4)))
    # desk + lamp (left)
    lamp = 0.35 + 0.65 * warm
    o.append(f'<ellipse cx="300" cy="520" rx="{360 * (0.7 + 0.3 * warm):.0f}" ry="{300 * (0.7 + 0.3 * warm):.0f}" fill="url(#lampglow)" opacity="{lamp:.2f}"/>'
             f'<rect x="60" y="640" width="440" height="24" rx="6" fill="{WOOD}"/><rect x="90" y="664" width="30" height="300" fill="{WOOD_DK}"/>'
             f'<rect x="440" y="664" width="30" height="300" fill="{WOOD_DK}"/>'
             f'<path d="M280,640 L280,520 L340,450" stroke="{C.dark_outline}" stroke-width="8" fill="none" stroke-linecap="round"/>'
             f'<path d="M300,430 L380,420 L370,480 Z" fill="{C.golden_yellow}" stroke="{_shade(C.golden_yellow, -0.45)}" stroke-width="3"/>'
             f'<ellipse cx="280" cy="640" rx="40" ry="8" fill="{C.dark_outline}"/>'
             f'<rect x="140" y="610" width="90" height="30" rx="4" fill="{C.warm_coral}"/><rect x="150" y="590" width="74" height="22" rx="4" fill="{C.sage_green}"/>')
    return "".join(o)


def window_seat_front() -> str:
    return (f'<rect x="640" y="760" width="1020" height="340" fill="{_shade(C.deep_blue, 0.05)}"/>'
            f'<rect x="620" y="738" width="1060" height="30" rx="10" fill="{WOOD}"/>'
            f'<rect x="640" y="768" width="1020" height="18" fill="{C.dark_outline}" opacity="0.35"/>'
            + "".join(f'<rect x="{680 + k * 250}" y="806" width="200" height="300" rx="10" fill="none" stroke="{_shade(C.deep_blue, 0.15)}" stroke-width="4"/>'
                      for k in range(4)))


def scene_emotional(t: float) -> str:
    cam = 0
    zoom = 1.0 + 0.07 * ease_io(t / 7)
    warm = ease_io(clamp((t - 3.4) / 1.6))
    lena = R.figure(R.LENA, 1080, 760, 0.95, t, turn=[(0, 0.75), (4.0, 0.35)], sit=True, seed="lena3",
                    expr=[(0, "sad"), (4.0, "thinking"), (5.0, "hopeful" if "hopeful" in _exprs() else "happy")],
                    look=[(0, 0.8), (4.0, -0.2)], gaze_y=[(0, -0.2), (4.0, 0.3)], pose=[(0, "hold"), (4.2, "heart")],
                    tilt=[(0, -6), (4.0, 2)], head_turn=[(0, 0.15), (4.0, -0.1)])
    rim = f'<ellipse cx="760" cy="520" rx="520" ry="420" fill="url(#lampglow)" opacity="{0.25 + 0.45 * warm:.2f}" style="mix-blend-mode:screen"/>'
    cushion = (f'<rect x="700" y="690" width="900" height="56" rx="26" fill="{_shade(C.deep_lavender, 0.15)}"/>'
               f'<rect x="1380" y="560" width="160" height="150" rx="30" fill="{C.golden_yellow}" transform="rotate(-8 1460 640)"/>')
    clipped = f'<clipPath id="seat"><rect x="-300" y="-200" width="2520" height="950"/></clipPath><g clip-path="url(#seat)">{lena}</g>'
    body = (blur_defs() + layer(night_room(t, warm), cam, 0.4, zoom) + layer(cushion + clipped + window_seat_front() + rim, cam, 1.0, zoom)
            + layer(f'<g filter="url(#dof)"><path d="M1700,1100 Q1820,820 2000,760 L2000,1100 Z" fill="{_shade(C.deep_blue, -0.1)}"/></g>', cam, 1.4, zoom)
            + f'<rect width="{W}" height="{H}" fill="url(#vign)"/>')
    return svg(body)


def _exprs():
    from modules.character import EXPR
    return EXPR


# ============================================================================================ output
SCENES = [("conversation", scene_conversation, 8.0, "relationships"),
          ("infographic", scene_infographic, 6.5, None),
          ("emotional", scene_emotional, 7.0, "loneliness")]


def environment_still() -> str:
    return svg(cafe_environment(2.0, 0, 1.0))


def stills(tag="v1"):
    from modules.illustration_kit import render_svg
    OUT.mkdir(parents=True, exist_ok=True)
    print(render_svg(brand(environment_still()), OUT / f"environment_cafe_{tag}.png", W, H))
    for name, fn, dur, mood in SCENES:
        tt = {"conversation": 4.2, "infographic": 4.6, "emotional": 5.8}[name]
        print(render_svg(brand(fn(tt), mood), OUT / f"scene_{name}_{tag}.png", W, H))


def anim(tag="v1"):
    from modules.svg_anim import render_animation
    clips = []
    for name, fn, dur, mood in SCENES:
        png = OUT / f"clip_{name}_{tag}.png"
        if name == "emotional":
            def frm(t, fn=fn):
                m = "loneliness" if t < 4.0 else "reflection"
                return brand(fn(t), m)
        else:
            def frm(t, fn=fn, mood=mood):
                return brand(fn(t), mood)
        render_animation(frm, 0, dur, png, W, H, 30)
        clips.append((png.with_suffix(".anim.mp4"), dur))
    # join with short cinematic crossfades -> H.264 yuv420p 1080p30
    xf = 0.5
    inputs, filt, last, off = [], [], "[0:v]", 0.0
    for i, (p, d) in enumerate(clips):
        inputs += ["-i", str(p)]
    for i in range(1, len(clips)):
        off += clips[i - 1][1] - xf
        out = f"[x{i}]"
        filt.append(f"{last}[{i}:v]xfade=transition=fade:duration={xf}:offset={off:.2f}{out}")
        last = out
    final = OUT / f"prototype_sequence_{tag}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(filt), "-map", last,
                    "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-r", "30", "-movflags", "+faststart",
                    str(final)], check=True)
    print(final)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "stills"
    tag = sys.argv[2] if len(sys.argv) > 2 else "v1"
    {"stills": stills, "anim": anim}[cmd](tag)
