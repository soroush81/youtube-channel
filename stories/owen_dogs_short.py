"""Short "Why One Compliment Can Ruin Your Hobby" (short-owen-dogs): animated 9:16 scenes on the narration clock.

Owner 2026-12-26: text + audio (65 s) sent, "آره، انیمیشنشو شروع کن". WARM CINEMATIC MODERN + rig v4 (new cast member:
Owen, messy hair, denim shirt; his mustard rain jacket is a story prop). One running metaphor: a PRICE TAG that lands on
the dogs, and falls off at the end. The dogs are drawn as wobbly brush strokes (DOG_STROKES), so the purple dog can be
painted live, stroke by stroke, with the hand on the brush tip.

Run:  python stories/owen_dogs_short.py stills [scene ...]   -> contact sheet
      python stories/owen_dogs_short.py [scene ...]          -> <scene>.anim.mp4 in visuals/illustrations/anim/
      python stories/owen_dogs_short.py directives           -> script_v002 = script_v001 text + image directives
"""
from __future__ import annotations

import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.character import _hand, _shade, _taper, character as rig, pose_points  # noqa: E402
from modules.style import P, defs, pendant, picture, plant, shelf  # noqa: E402
from modules.svg_anim import ease, pop, ramp, render_animation, scaled, words_between  # noqa: E402
from stories.adhd_short import anton, cam, doc, pill, txt  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PRJ = ROOT / "data" / "projects" / "short-owen-dogs"
DST = PRJ / "visuals" / "illustrations" / "anim"
W, H = 1080, 1920
INK = P["ink"]
FLOOR = 1290
JACKET = "#e0a53c"
PURPLE = "#8271b5"
OWEN = dict(shirt="#4f86a8", skin="#eebf98", hair="#6b3f24", hair_style="messy", pants="#4a3f45", shoes="#2a2420")
OWEN_J = dict(OWEN, shirt=JACKET)
FRIEND = dict(shirt="#a8586a", skin="#8d5c3f", hair="#1f1611", hair_style="curly", pants="#3b4a63", shoes="#2a2420")

_M = json.loads((PRJ / "audio" / "manifest.json").read_text())
WORDS, SEGS, END = _M["words"], _M["segments"], _M["duration"]


def seg(i: int) -> tuple[float, float]:
    return SEGS[i]["start"], SEGS[i]["end"]


def at(phrase: str, after: float = 0.0) -> float:
    sp = words_between([w for w in WORDS if w["start"] >= after - 0.05], phrase)
    if not sp:
        raise KeyError(phrase)
    return sp[0]


# ------------------------------------------------------------------------------------------------ the dogs (brush strokes)
def _smooth(pts, n=9):
    """Catmull-Rom samples through the points."""
    P_ = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P_) - 2):
        p0, p1, p2, p3 = P_[i - 1:i + 3]
        for k in range(n):
            u = k / n
            out.append(tuple(0.5 * (2 * p1[j] + (p2[j] - p0[j]) * u + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * u * u
                                    + (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * u ** 3) for j in (0, 1)))
    return out + [pts[-1]]


BODY = _smooth([(-150, -40), (-140, -92), (-60, -112), (40, -98), (112, -104), (138, -50), (112, 0), (20, 16), (-80, 6), (-140, 0), (-152, -44)])
HEAD = _smooth([(104, -112), (92, -186), (150, -226), (214, -204), (238, -166), (296, -150), (292, -112), (226, -98), (160, -84), (106, -108)])
EAR = _smooth([(124, -212), (84, -190), (72, -126), (98, -98), (128, -132), (134, -196)])
LEGS_X = [-134, -78, 52, 106, -14]                  # the fifth one is in the middle, where no leg should be
LEG_TOP = [(-2, 0), (4, 6), (-4, 10), (4, 4), (0, 12)]
LEG_LEN = [118, 106, 122, 108, 92]


def _leg(i, wig=0.0):
    x, l = LEGS_X[i], LEG_LEN[i]
    dx, dy = LEG_TOP[i]
    return _smooth([(x + dx, dy - 6), (x - 4 + wig * 14, l * 0.5), (x + 6 + wig * 34, l), (x + 30 + wig * 36, l + 4)])


def _tail(w=0.0, droop=0.0):
    a = w * 26
    return _smooth([(-146, -58), (-186, -78 + 46 * droop), (-214 + a * 0.6, -128 + 110 * droop), (-204 + a, -178 + 190 * droop)])


def _d(pts, close=False):
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + (" Z" if close else "")


def dog(x, y, s, col="#c98a4a", t=0.0, legs=5, wag=1.0, sad=0.0, wig=0.0, leg5=1.0, bark=0.0, hop=0.0, rot=0.0) -> str:
    """A badly painted dog facing right, feet at y + 120 s. sad 0..1: tail and ear drop, frown. wig: the 5th leg wiggles."""
    dark = _shade(col, -0.38)
    out = [f'<g transform="translate({x:.1f},{y - hop:.1f}) rotate({rot:.2f}) scale({s:.4f})" stroke-linecap="round" stroke-linejoin="round" fill="none">']
    tail = _tail(math.sin(t * 13) * wag * (1 - sad), sad)
    out.append(f'<path d="{_d(tail)}" stroke="{dark}" stroke-width="25"/><path d="{_d(tail)}" stroke="{col}" stroke-width="14"/>')
    for i in range(min(legs, 5)):
        L = _leg(i, wig * math.sin(t * 15) if i == 4 else 0.0)
        g = f'<path d="{_d(L)}" stroke="{dark}" stroke-width="33"/><path d="{_d(L)}" stroke="{col}" stroke-width="21"/>'
        out.append(scaled(g, LEGS_X[i], 6, leg5) if i == 4 else g)
    # the fill sits slightly off its outline, like a quick painting
    out.append(f'<path d="{_d(BODY, True)}" fill="{col}" transform="translate(5,4)"/><path d="{_d(BODY, True)}" stroke="{dark}" stroke-width="10"/>')
    out.append(f'<path d="M-100,-64 q40,-18 84,-8 M-88,-34 q52,12 110,0" stroke="{_shade(col, 0.22)}" stroke-width="9" opacity="0.7"/>')
    br = math.sin(t * 24) * bark * 5
    out.append(f'<g transform="rotate({br - 5 * bark + 10 * sad:.2f} 120 -110)">'
               f'<path d="{_d(HEAD, True)}" fill="{col}" transform="translate(4,4)"/><path d="{_d(HEAD, True)}" stroke="{dark}" stroke-width="10"/>'
               f'<path d="{_d(EAR, True)}" fill="{_shade(col, -0.22)}" stroke="{dark}" stroke-width="9" transform="rotate({8 * sad + 5 * math.sin(t * 3) * (1 - sad):.2f} 124 -204)"/>'
               f'<ellipse cx="288" cy="-146" rx="17" ry="13" fill="{INK}"/>'
               f'<circle cx="184" cy="-168" r="19" fill="#ffffff" stroke="{dark}" stroke-width="5"/><circle cx="{188 + 0 * t}" cy="{-166 + 6 * sad}" r="9" fill="{INK}"/>'
               f'<circle cx="222" cy="-176" r="13" fill="#ffffff" stroke="{dark}" stroke-width="5"/><circle cx="225" cy="{-174 + 4 * sad}" r="6.5" fill="{INK}"/>')
    if bark > 0.3:
        out.append(f'<path d="M232,-122 L292,-118 L262,-84 Z" fill="#5a2430" stroke="{dark}" stroke-width="7"/>')
    elif sad > 0.5:
        out.append(f'<path d="M226,-108 Q250,-130 276,-112" stroke="{dark}" stroke-width="8"/>')
    else:
        out.append(f'<path d="M222,-122 Q250,-96 280,-120" stroke="{dark}" stroke-width="8"/>'
                   f'<path d="M246,-108 q4,26 20,20 q12,-6 4,-24 Z" fill="#e0707a"/>')
    return "".join(out) + "</g></g>"


def paper(x, y, w, h, inner="", rot=0.0, tape=True, col="#fffaf3") -> str:
    """Sheet of paper centred at (x, y)."""
    return (f'<g transform="rotate({rot:.2f} {x:.1f} {y:.1f})"><rect x="{x - w / 2 + 6:.1f}" y="{y - h / 2 + 10:.1f}" width="{w}" height="{h}" fill="{INK}" opacity="0.16"/>'
            f'<rect x="{x - w / 2:.1f}" y="{y - h / 2:.1f}" width="{w}" height="{h}" rx="4" fill="{col}"/>{inner}'
            + (f'<rect x="{x - w * 0.11:.1f}" y="{y - h / 2 - w * 0.03:.1f}" width="{w * 0.22:.1f}" height="{w * 0.065:.1f}" fill="#e6b75a" opacity="0.8" transform="rotate(-3 {x} {y - h / 2})"/>' if tape else "") + "</g>")


def dog_sheet(x, y, w, col, t, rot=0.0, k=1.0, **kw) -> str:
    if k <= 0.01:
        return ""
    h = w * 0.8
    return scaled(paper(x, y, w, h, dog(x - w * 0.05, y + h * 0.13, w / 620, col, t, **kw), rot), x, y, k)


def tag(x, y, s, t, k=1.0, text="$", drop=0.0, sway=1.0, fall=0.0) -> str:
    """Price tag hanging from (x, y) by a string. fall > 0: it has come loose (px below)."""
    if k <= 0.01 or fall > 1500:
        return ""
    a = math.sin(t * 5.2 + x) * 9 * sway + 9 + fall * 0.12
    g = (f'<g transform="translate({x},{y + fall:.1f}) rotate({a:.2f}) scale({s})">'
         f'<path d="M0,-34 Q-10,-14 0,16" stroke="{INK}" stroke-width="5" fill="none"/>'
         f'<path d="M-52,58 L0,0 L52,58 L52,190 Q52,200 42,200 L-42,200 Q-52,200 -52,190 Z" fill="{P["accent"]}" filter="url(#soft)"/>'
         f'<circle cx="0" cy="36" r="10" fill="#fffaf3"/>' + txt(0, 162, text, 104, "#ffffff", 900, font="Anton") + '</g>')
    return scaled(g, x, y, k)


def star(x, y, r, k, rot=0.0) -> str:
    pts = " ".join(f"{x + (r if i % 2 == 0 else r * 0.46) * math.sin(i * math.pi / 5):.1f},{y - (r if i % 2 == 0 else r * 0.46) * math.cos(i * math.pi / 5):.1f}" for i in range(10))
    return scaled(f'<polygon points="{pts}" fill="#e6b75a" stroke="#fffaf3" stroke-width="{r * 0.12}" stroke-linejoin="round" '
                  f'transform="rotate({rot:.1f} {x} {y})" filter="url(#soft)"/>', x, y, k)


def sparks(x, y, r, t, t0, col="#e6b75a", n=9, d=0.7) -> str:
    u = (t - t0) / d
    if not 0 < u < 1:
        return ""
    return "".join(f'<line x1="{x + math.cos(a) * r * (0.6 + 0.5 * u):.1f}" y1="{y + math.sin(a) * r * (0.6 + 0.5 * u):.1f}" '
                   f'x2="{x + math.cos(a) * r * (0.75 + 0.75 * u):.1f}" y2="{y + math.sin(a) * r * (0.75 + 0.75 * u):.1f}" '
                   f'stroke="{col}" stroke-width="12" stroke-linecap="round" opacity="{1 - u:.2f}"/>' for a in [k * 2 * math.pi / n for k in range(n)])


def grey(svg: str, k: float) -> str:
    """Colour drains out of a group (k = 0 full colour, 1 grey)."""
    if k <= 0.01:
        return svg
    return (f'<defs><filter id="gr" x="0" y="0" width="1" height="1"><feColorMatrix type="saturate" values="{1 - 0.88 * k:.3f}"/>'
            f'<feComponentTransfer><feFuncR type="linear" slope="{1 - 0.2 * k:.3f}"/><feFuncG type="linear" slope="{1 - 0.18 * k:.3f}"/>'
            f'<feFuncB type="linear" slope="{1 - 0.13 * k:.3f}"/></feComponentTransfer></filter></defs>'
            f'<g filter="url(#gr)"><rect width="{W}" height="{H}" fill="none"/>{svg}</g>')


# ------------------------------------------------------------------------------------------------ rooms and props
def base_room(wall=None, wains=True) -> str:
    out = [defs(), f'<rect x="-300" y="-300" width="{W + 600}" height="{H + 600}" fill="{wall or P["wall"]}"/>']
    if wains:
        out.append(f'<rect x="-300" y="{FLOOR - 190}" width="{W + 600}" height="190" fill="{P["wainscot"]}"/><rect x="-300" y="{FLOOR - 196}" width="{W + 600}" height="12" fill="{P["trim"]}"/>')
    out.append(f'<rect x="-300" y="{FLOOR}" width="{W + 600}" height="{H}" fill="{P["floor"]}"/>')
    out += [f'<line x1="{x}" y1="{FLOOR}" x2="{x - 170}" y2="{H + 200}" stroke="{P["floor_line"]}" stroke-width="3" opacity="0.45"/>' for x in range(-100, 1600, 230)]
    return "".join(out)


def win(x, y, w, h, t, rain=0.0, night=0.0) -> str:
    sky = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#st_sky)"/>'
    cloud = f'<ellipse cx="{x + w * 0.3 + (t * 6) % 60}" cy="{y + h * 0.28}" rx="60" ry="20" fill="#ffffff" opacity="0.9"/>'
    r = ""
    if rain > 0:
        r = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#5c7484" opacity="{0.8 * rain:.2f}"/>'
             + "".join(f'<line x1="{x + (k * 47) % w}" y1="{y + ((k * 83 + t * 900) % (h + 80)) - 80:.1f}" x2="{x + (k * 47) % w - 8}" y2="{y + ((k * 83 + t * 900) % (h + 80)) - 34:.1f}" '
                       f'stroke="#dbe8f0" stroke-width="4" opacity="{0.75 * rain:.2f}"/>' for k in range(20)))
    n = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#243a43" opacity="{0.88 * night:.2f}"/>' if night > 0 else ""
    return (f'<clipPath id="wn"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath>'
            f'<rect x="{x - 18}" y="{y - 18}" width="{w + 36}" height="{h + 36}" rx="10" fill="{P["wood"]}"/><g clip-path="url(#wn)">{sky}{cloud}{r}{n}</g>'
            f'<rect x="{x + w / 2 - 6}" y="{y}" width="12" height="{h}" fill="{P["wood"]}"/><rect x="{x}" y="{y + h / 2 - 6}" width="{w}" height="12" fill="{P["wood"]}"/>'
            f'<rect x="{x - 38}" y="{y + h + 8}" width="{w + 76}" height="24" rx="6" fill="{P["wood_dark"]}"/>')


def fridge(x, w, top) -> str:
    """Two-door fridge standing on the floor, left edge x."""
    h = FLOOR + 14 - top
    return (f'<ellipse cx="{x + w / 2}" cy="{FLOOR + 18}" rx="{w * 0.56}" ry="18" fill="{INK}" opacity="0.18"/>'
            f'<rect x="{x}" y="{top}" width="{w}" height="{h}" rx="34" fill="#8ba987"/><rect x="{x + w - 44}" y="{top}" width="44" height="{h}" rx="30" fill="#7b9878"/>'
            f'<rect x="{x}" y="{top + h * 0.64}" width="{w}" height="9" fill="#6d8a6b"/>'
            f'<rect x="{x + 26}" y="{top + h * 0.36}" width="20" height="{h * 0.2}" rx="10" fill="#f5ebdd"/><rect x="{x + 26}" y="{top + h * 0.69}" width="20" height="{h * 0.13}" rx="10" fill="#f5ebdd"/>')


def counter(x0, x1, y=1010) -> str:
    out = [f'<rect x="{x0}" y="{y + 26}" width="{x1 - x0}" height="{FLOOR - y - 26}" fill="#e9d7bf"/>', f'<rect x="{x0 - 10}" y="{y}" width="{x1 - x0 + 20}" height="30" rx="8" fill="{P["wood_top"]}"/>']
    n = max(1, round((x1 - x0) / 230))
    ww = (x1 - x0) / n
    out += [f'<rect x="{x0 + i * ww + 14:.0f}" y="{y + 52}" width="{ww - 28:.0f}" height="{FLOOR - y - 78}" rx="10" fill="#d9c3ab"/><circle cx="{x0 + (i + 1) * ww - 38:.0f}" cy="{y + 96}" r="9" fill="{P["wood"]}"/>' for i in range(n)]
    return "".join(out)


def kitchen(t) -> str:
    """College kitchen: counter, cabinets, a string of lights, the fridge on the right."""
    cab = "".join(f'<rect x="{x}" y="330" width="250" height="250" rx="12" fill="#c9a27e"/><rect x="{x + 18}" y="348" width="214" height="214" rx="8" fill="#d6b592"/><circle cx="{x + 214}" cy="540" r="9" fill="{P["wood"]}"/>' for x in (-40, 230))
    lights = f'<path d="M-20,250 Q270,330 540,250 T1100,250" stroke="{INK}" stroke-width="4" fill="none"/>' + "".join(
        f'<circle cx="{x}" cy="{276 + 26 * math.sin(math.pi * ((x % 540) / 540)) * (1 if x < 540 else -1)}" r="13" fill="{c}" opacity="{0.75 + 0.25 * math.sin(t * 3 + x):.2f}"/>'
        for x, c in zip(range(60, 1080, 120), ("#e6b75a", "#c96f65", "#83b5d2") * 3))
    return base_room(wains=False) + lights + cab + counter(-40, 640) + fridge(610, 440, 470)


def tv(x, y, w=430, on=0.0, t=0.0) -> str:
    h = w * 0.6
    glow = f'<rect x="{x - w / 2 + 14}" y="{y - h / 2 + 14}" width="{w - 28}" height="{h - 28}" rx="6" fill="#83b5d2" opacity="{on * (0.8 + 0.1 * math.sin(t * 7)):.2f}"/>' if on else ""
    return (f'<rect x="{x - w * 0.6}" y="{y + h / 2 + 26}" width="{w * 1.2}" height="{FLOOR - y - h / 2 - 16}" rx="12" fill="{P["wood"]}"/>'
            f'<rect x="{x - w * 0.6}" y="{y + h / 2 + 26}" width="{w * 1.2}" height="18" rx="8" fill="{P["wood_top"]}"/>'
            f'<rect x="{x - 40}" y="{y + h / 2}" width="80" height="28" fill="#1d2027"/>'
            f'<rect x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}" rx="16" fill="#1d2027"/><rect x="{x - w / 2 + 14}" y="{y - h / 2 + 14}" width="{w - 28}" height="{h - 28}" rx="6" fill="#2c333b"/>'
            f'<path d="M{x - w / 2 + 40},{y - h / 2 + 30} l70,0 l-60,{h * 0.5} l-10,0 Z" fill="#ffffff" opacity="0.06"/>' + glow)


def living(t, rain=0.0, night=0.0, tv_on=0.0) -> str:
    """Owen's living room: window, shelf, TV on its stand at the left, plant."""
    return (base_room() + win(610, 330, 330, 360, t, rain, night) + shelf(80, 480, 340)
            + tv(200, 850, 330, tv_on, t) + plant(1010, FLOOR + 6, t, 1.25))


def easel(x, g, s, canvas="", bare=True, brush=True, tw=1.0) -> str:
    """Wooden easel: feet on g, height about 760 s; `canvas` svg is drawn on the paper (centre x, g - 520 s)."""
    wood, dk = "#a8744a", "#8a5c3a"
    out = [f'<ellipse cx="{x}" cy="{g + 6}" rx="{230 * s}" ry="{20 * s}" fill="{INK}" opacity="0.16"/>',
           _taper((x, g - 700 * s), (x + 10 * s, g - 30 * s), 20 * s, 18 * s, dk),
           _taper((x - 24 * s, g - 770 * s), (x - 170 * s, g), 26 * s, 24 * s, wood), _taper((x + 24 * s, g - 770 * s), (x + 170 * s, g), 26 * s, 24 * s, wood),
           f'<rect x="{x - 150 * s}" y="{g - 210 * s}" width="{300 * s}" height="{20 * s}" rx="8" fill="{dk}"/>']
    if bare:
        out.append(paper(x, g - 530 * s, 430 * s, 350 * s, canvas, 0, tape=False))
    out.append(f'<rect x="{x - 240 * s}" y="{g - 352 * s}" width="{480 * s}" height="{30 * s}" rx="8" fill="{wood}"/><rect x="{x - 240 * s}" y="{g - 330 * s}" width="{480 * s}" height="{12 * s}" rx="5" fill="{dk}"/>'
               f'<rect x="{x - 40 * s}" y="{g - 740 * s}" width="{80 * s}" height="{40 * s}" rx="8" fill="{dk}"/>')
    if brush:
        out.append(f'<g transform="translate({x + 60 * s},{g - 364 * s}) rotate(88)">' + brush_svg(0.34 * s) + "</g>")
    return "".join(out)


def brush_svg(s, paint=PURPLE) -> str:
    """Paint brush with its tip at (0, 0), handle going up (-y)."""
    return (f'<g transform="scale({s})"><path d="M-13,-150 L13,-150 L8,-470 Q0,-500 -8,-470 Z" fill="#c96f65"/><rect x="-17" y="-160" width="34" height="74" rx="5" fill="#cfc6bb"/>'
            f'<path d="M-17,-88 L17,-88 C24,-50 10,-22 0,0 C-10,-22 -24,-50 -17,-88 Z" fill="#7a5234"/><path d="M-15,-44 C-8,-52 8,-38 16,-48 C12,-24 6,-12 0,0 C-6,-12 -14,-24 -15,-44 Z" fill="{paint}"/></g>')


def jacket(x, y, s, sway=0.0, wet=0.0, t=0.0) -> str:
    """Mustard rain jacket hanging from (x, y) (the hood loop)."""
    c, d = JACKET, _shade(JACKET, -0.2)
    drip = "".join(f'<ellipse cx="{dx}" cy="{470 + ((t * 260 + dx * 3) % 150):.1f}" rx="5" ry="9" fill="#83b5d2" opacity="{wet:.2f}"/>' for dx in (-120, -30, 70, 130)) if wet else ""
    return (f'<g transform="translate({x:.1f},{y:.1f}) rotate({sway:.2f}) scale({s})">'
            f'<path d="M-90,70 C-170,110 -200,260 -206,420 Q-180,440 -150,424 L-112,190 Z" fill="{d}"/><path d="M90,70 C170,110 200,260 206,420 Q180,440 150,424 L112,190 Z" fill="{d}"/>'
            f'<path d="M-96,62 Q0,20 96,62 C128,170 130,320 142,470 Q0,500 -142,470 C-130,320 -128,170 -96,62 Z" fill="{c}"/>'
            f'<path d="M-74,70 C-84,6 -40,-14 0,-10 C40,-14 84,6 74,70 Q0,118 -74,70 Z" fill="{d}"/><path d="M-50,66 C-54,28 -24,14 0,16 C24,14 54,28 50,66 Q0,94 -50,66 Z" fill="{_shade(JACKET, -0.42)}"/>'
            f'<line x1="0" y1="92" x2="0" y2="482" stroke="{d}" stroke-width="8"/><path d="M-104,340 l62,-8 l0,16 l-60,8 Z M104,340 l-62,-8 l0,16 l60,8 Z" fill="{d}"/>'
            f'<path d="M-70,130 C-80,230 -84,330 -92,440" stroke="{_shade(JACKET, 0.3)}" stroke-width="9" fill="none" stroke-linecap="round" opacity="0.6"/>{drip}</g>')


def owen(x, s, t, expr="calm", p=OWEN, g=FLOOR + 40, **kw) -> str:
    """Owen standing, feet on g."""
    y = g - 760 * s
    kw.setdefault("full", True)
    kw.setdefault("rest", "down")
    o = rig(p, x, y, s, t, expr=expr, words=WORDS, seed="owen", light=1, **kw)
    if p is OWEN_J:                                        # his rain jacket: zip, pocket flaps, hood behind the neck
        d = _shade(JACKET, -.22)
        o += (f'<path d="M{x},{y + 24 * s} L{x},{y + 318 * s}" stroke="{d}" stroke-width="{7 * s}"/><path d="M{x - 38 * s},{y - 10 * s} Q{x},{y + 44 * s} {x + 38 * s},{y - 10 * s}" stroke="{d}" stroke-width="{17 * s}" fill="none" stroke-linecap="round"/>'
              f'<path d="M{x - 66 * s},{y + 226 * s} l{42 * s},{-5 * s} M{x + 66 * s},{y + 226 * s} l{-42 * s},{-5 * s}" stroke="{d}" stroke-width="{11 * s}" stroke-linecap="round"/>') if not kw.get("lean") else ""
    return o


def wcam(body, k=1.0, cx=540, cy=700, dy=0.0):
    """Room camera: 1.12x, anchored high, so the floor sits just above the caption band and the people fill the frame."""
    return cam(body, 1.12 * k, cx, 700, dy=dy)


# ------------------------------------------------------------------------------------------------ scenes
def s_hook(t):
    """It was the nicest thing anyone had ever said about his dogs. / And it ruined everything."""
    t_nice, t_dogs, t_and, t_ruin = at("nicest"), at("dogs."), at("And it ruined"), at("ruined everything")
    sad = ramp(t, t_ruin, t_ruin + 0.5)
    hop = 26 * abs(math.sin((t - 0.1) * 5.2)) * (1 - ramp(t, t_and - 0.4, t_and))
    bg = (defs() + f'<rect x="-200" y="-200" width="1500" height="2400" fill="#8ba987"/><rect x="880" y="-200" width="420" height="2400" fill="#7b9878"/>'
          f'<rect x="-200" y="1440" width="1500" height="14" fill="#6d8a6b"/><rect x="40" y="1010" width="34" height="330" rx="17" fill="#f5ebdd"/><rect x="40" y="1510" width="34" height="260" rx="17" fill="#f5ebdd"/>')
    small = dog_sheet(230, 250, 300, "#c96f65", t + 1, -7, legs=4, sad=sad) + dog_sheet(860, 230, 320, "#4f86a8", t + 2, 6, legs=5, sad=sad)
    inner = dog(500, 850, 1.55, "#c98a4a", t, sad=sad, wig=0.9 * (1 - sad), hop=hop, bark=0.0)
    big = paper(540, 800, 900, 760, inner, -2 + 1.2 * math.sin(t * 1.3))
    stars = star(210, 480, 96, pop(t, t_nice, 0.35), 8 * math.sin(t * 2)) + sparks(210, 480, 130, t, t_nice + 0.15) \
        + star(170, 1130, 62, pop(t, t_dogs - 0.5, 0.3), -10) + star(900, 1130, 50, pop(t, t_dogs - 0.25, 0.3), 14)
    kt = pop(t, t_ruin - 0.1, 0.28)
    y_tag = 480 - 700 * (1 - ease(min(1, max(0, (t - t_ruin + 0.12) / 0.26))))
    shake = 16 * math.sin(t * 60) * max(0, 1 - abs(t - t_ruin - 0.2) / 0.35) if t > t_ruin else 0
    body = grey(bg + small + big + stars, sad) + (tag(600, y_tag, 2.35, t, 1.0 if kt > 0 else 0, sway=0.8) if kt > 0 else "")
    k = 1.10 - 0.06 * ramp(t, 0, 2.2) + 0.10 * ramp(t, t_ruin, t_ruin + 1.4)
    return doc(cam(body, k, 540, 800, dx=shake), "reflection" if t > t_ruin else None)


def s_college(t):
    """In college, he painted dogs. Badly. One had five legs, and he hung it in the kitchen."""
    a, b = seg(1)
    t_bad, t_one, t_five, t_hung = at("Badly."), at("One had"), at("five legs,"), at("he hung")
    k_big = pop(t, t_one - 0.25, 0.35)
    fly = ease((t - t_hung) / 0.55)
    fr = [dog_sheet(745, 640, 190, "#c96f65", t, -6, pop(t, a + 0.15, .3), legs=3), dog_sheet(930, 620, 180, "#4f86a8", t + 1, 5, pop(t, a + 0.9, .3), legs=4),
          dog_sheet(745, 1140, 190, "#8ba987", t + 2, 4, pop(t, t_bad, .3), legs=2), dog_sheet(930, 1150, 180, "#d9a441", t + 3, -5, pop(t, t_bad + 0.3, .3), legs=4)]
    ox, os_ = 345, 0.92
    oy = FLOOR + 40 - 760 * os_
    pose = [(0, "paint_r"), (t_one - 0.2, "open"), (t_hung, "explain_r")]
    body = [kitchen(t), "".join(fr), owen(ox, os_, t, [(0, "calm"), (t_bad, "happy"), (t_one, "hopeful"), (t_five, "laugh"), (t_hung + .5, "happy")], pose=pose,
                                          look=[(0, 0.7), (t_one, 0.1), (t_hung, 0.8)])]
    if t < t_one - 0.1:                                            # painting on a sheet propped on the counter
        wob = math.sin(t * 9)
        hx, hy = pose_points(t, pose, ox, oy, os_, 0, "down")[1][2]
        body.insert(2, "")
        body.append(f'<g transform="translate({hx + 92 + 6 * wob:.1f},{hy + 20 + 9 * math.cos(t * 7):.1f}) rotate(-70)">' + brush_svg(0.42, "#c98a4a") + "</g>")
        body.append(_hand(hx, hy, os_ * 1.18, OWEN["skin"], -110, -1))
    x, y, w = 540 + (838 - 540) * fly, 800 + (880 - 800) * fly - 120 * math.sin(math.pi * fly), 760 + (330 - 760) * fly
    sheet = dog_sheet(x, y, w, "#c98a4a", t, -3 + 6 * fly, k_big, leg5=pop(t, t_five, 0.4), wig=1.0 * ramp(t, t_five, t_five + .3) * (1 - fly))
    cam_ = wcam("".join(body), 1.0 + 0.04 * ramp(t, a, b), 560)
    over = sheet if fly < 1 else ""
    if fly >= 1:
        cam_ = wcam("".join(body) + sheet + sparks(838, 880, 190, t, t_hung + 0.55, "#fffaf3"), 1.0 + 0.04 * ramp(t, a, b), 560)
    if t_five - 0.05 < t < t_hung + 0.1:
        over += sparks(540 - 0.05 * 760 - 24, 1010, 120, t, t_five + 0.1, P["accent"])
    return doc(cam_ + over, "happiness")


FR = [(745, 640, 190, "#c96f65", -6, 3), (930, 620, 180, "#4f86a8", 5, 4), (838, 880, 330, "#c98a4a", 3, 5), (745, 1140, 190, "#8ba987", 4, 2), (930, 1150, 180, "#d9a441", -5, 4)]


def s_friend(t):
    """Then a friend looked at one and said, "These are great. You should sell them." """
    a, b = seg(2)
    t_said, t_great, t_should, t_sell = at("said,", a), at("These are great."), at("You should"), at("sell them.")
    talk = (t_great, b + 0.1)
    dogs = "".join(dog_sheet(x, y, w, c, t + i, r, 1, legs=l, sad=ramp(t, t_sell + .5, t_sell + .9), wig=.5) for i, (x, y, w, c, r, l) in enumerate(FR))
    tags = "".join(tag(x + w * .22, y - w * .32, w / 330, t, pop(t, t_sell + 0.08 * i, 0.28)) for i, (x, y, w, c, r, l) in enumerate(FR))
    fx = 470 - 120 * (1 - ramp(t, a - .2, a + 0.6))
    body = [kitchen(t), dogs, tags,
            owen(205, 0.92, t, [(0, "calm"), (t_great + .3, "hopeful"), (t_great + .8, "happy"), (t_sell + .2, "thinking")], pose="down", look=[(0, 0.6), (t_sell + .2, 0.9)]),
            rig(FRIEND, fx, FLOOR + 40 - 760 * .94, .94, t, expr=[(0, "calm"), (t_said - .3, "shocked"), (t_great, "happy")], talk=talk, words=WORDS, seed="friend", light=1, full=True,
                rest="down", pose=[(0, "down"), (t_said - .2, "explain_r"), (t_sell - .2, "paint_r")], look=[(0, 0.8), (t_great, -0.5), (t_should, -0.5), (t_sell, 0.6)], gesture=.7)]
    z = 1.0 + 0.14 * ramp(t, t_sell - 0.1, t_sell + 0.5)
    return doc(wcam("".join(body), z, 560 + 200 * ramp(t, t_sell - 0.1, t_sell + 0.5)))


def box(x, y, w, h, label="", col="#c9a27e") -> str:
    return (f'<rect x="{x - w / 2}" y="{y - h}" width="{w}" height="{h}" rx="8" fill="{col}"/><rect x="{x + w / 2 - w * .16}" y="{y - h}" width="{w * .16}" height="{h}" rx="6" fill="{_shade(col, -.12)}"/>'
            f'<rect x="{x - w * .07}" y="{y - h}" width="{w * .14}" height="{h * .4}" fill="#e9d7bf"/>' + (txt(x - w * .02, y - h * .22, label, min(44, w / max(4, len(label)) * 1.5), INK) if label else ""))


def s_serious(t):
    """So he bought better brushes. A real easel. A course with forty lessons. | That easel has been holding up a jacket for two years."""
    a, b = seg(3)
    t_br, t_ea, t_co, t_forty, t_that, t_hold, t_two = at("better brushes."), at("A real easel."), at("A course"), at("forty lessons."), at("That easel"), at("holding up"), at("two years.")
    if t < t_that - 0.15:
        drop = lambda t0: -900 * (1 - ease(min(1, max(0, (t - t0) / 0.3))))   # noqa: E731
        items = []
        if t > t_ea - .05:
            items.append(f'<g transform="translate(0,{drop(t_ea - .05):.1f})">' + easel(630, FLOOR + 20, .98, "", brush=False) + "</g>")
        if t > t_br - .05:
            jar = "".join(f'<g transform="translate({875 + dx},{1000 - abs(dx) * .3:.0f}) rotate({180 + dx * .35:.0f})"><g transform="translate(0,120)">' + brush_svg(.44, c) + "</g></g>" for dx, c in ((-52, "#c96f65"), (-26, "#4f86a8"), (0, "#8ba987"), (26, "#e6b75a"), (52, PURPLE)))
            items.append(f'<g transform="translate(0,{drop(t_br - .05):.1f})">' + jar + '<rect x="800" y="1000" width="150" height="170" rx="16" fill="#83b5d2"/><rect x="800" y="1040" width="150" height="50" fill="#fffaf3"/>'
                         + txt(875, 1080, "PRO", 40, INK) + "</g>")
        n = int(round(1 + 39 * ramp(t, t_forty - .1, t_forty + .75)))
        kc = pop(t, t_co, .32)
        card = scaled(f'<rect x="90" y="230" width="900" height="250" rx="34" fill="#243a43" filter="url(#soft)"/><circle cx="215" cy="355" r="66" fill="{P["accent"]}"/><path d="M194,316 L256,355 L194,394 Z" fill="#fffaf3"/>'
                      + txt(320, 335, "LESSON 1", 62, "#fffaf3", 900, "start") + txt(320, 420, f"of {n}", 78, "#e6b75a", 900, "start") + f'<rect x="620" y="392" width="310" height="16" rx="8" fill="#fffaf3" opacity=".25"/><rect x="620" y="392" width="{310 / max(1, n):.0f}" height="16" rx="8" fill="#e6b75a"/>', 540, 355, kc)
        card = f'<g transform="translate(0,-90)">{card}</g>'
        table = f'<rect x="770" y="1166" width="240" height="22" rx="8" fill="{P["wood_top"]}"/><rect x="790" y="1186" width="20" height="{FLOOR - 1170}" fill="{P["wood"]}"/><rect x="970" y="1186" width="20" height="{FLOOR - 1170}" fill="{P["wood"]}"/>'
        sh = lambda t0: 9 * math.sin(t * 55) * max(0, 1 - (t - t0 - .22) / .25) if t > t0 + .22 else 0   # noqa: E731
        body = [base_room(), win(690, 520, 260, 270, t), shelf(60, 640, 300), table,
                owen(255, .95, t, [(0, "happy"), (t_ea + .2, "hopeful"), (t_co + .1, "calm"), (t_forty + .2, "worried")], pose=[(0, "down"), (t_br - .1, "open"), (t_co, "down")],
                     look=[(0, .5), (t_co, .2)], gaze_y=[(0, 0), (t_co, -1.0)]), "".join(items)]
        return doc(wcam("".join(body), 1.05 + .04 * ramp(t, a, t_that), 540, 900, dy=sh(t_ea) + sh(t_br)) + card)
    # two years: seasons run by in the window, the light goes round, the jacket stays
    fall = ease((t - t_hold + .1) / .35)
    yrs = max(0.0, (t - t_that - .2) / (t_two + .35 - t_that - .2))
    night = 0.5 + 0.5 * math.sin(min(1.0, yrs) * 9 * 2 * math.pi - math.pi / 2)
    mon = min(24, int(yrs * 24))
    M = ("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC")[mon % 12]
    cal = (f'<rect x="140" y="480" width="250" height="250" rx="16" fill="#fffaf3" filter="url(#soft)"/><rect x="140" y="480" width="250" height="84" rx="16" fill="{P["accent"]}"/>' + txt(265, 540, M, 56, "#ffffff")
           + txt(265, 682, "2 YEARS" if yrs >= 1 else f"year {1 + min(1, mon // 12)}", 48 if yrs < 1 else 54, INK))
    dust = "".join(f'<circle cx="{(k * 131) % 1000 + 30 * math.sin(t + k):.0f}" cy="{(k * 89 + t * 22) % 900 + 380:.0f}" r="{3 + k % 3}" fill="#fff4dc" opacity=".5"/>' for k in range(22))
    web = f'<path d="M640,640 q36,70 96,84 M656,624 q60,44 74,104 M640,640 L742,734 M668,690 q16,-8 22,-28 M694,716 q20,-10 28,-36" stroke="#ffffff" stroke-width="3" fill="none" opacity="{.75 * ramp(yrs, .35, .9):.2f}"/>'
    body = [base_room(), win(690, 440, 280, 320, t, 0, night), cal, easel(665, FLOOR + 30, 1.05, "", brush=True), web,
            jacket(665, FLOOR + 30 - 800 * 1.05 - 700 * (1 - fall), 1.22, 7 * math.sin((t - t_hold) * 7) * math.exp(-max(0, t - t_hold - .2) * 2.2)) if t > t_hold - .15 else "",
            f'<rect x="-300" y="-300" width="1700" height="2600" fill="#243a43" opacity="{.24 * night * (yrs > 0) * (yrs < 1.02):.2f}"/>', dust]
    return doc(wcam("".join(body), 1.0 + .1 * ramp(t, t_that, b + .3), 560, 860), "loneliness")


def s_rain(t):
    """One Thursday, it rained, and he grabbed the jacket. | When he got home, there was the easel, with nothing on it, standing right between him and the TV."""
    a, b = seg(4)
    t_rain, t_grab, t_when, t_there, t_noth, t_right = at("it rained,"), at("grabbed the jacket."), at("When he got"), at("there was the easel,"), at("nothing on it,"), at("right between")
    if t < t_when - .12:
        u = ease((t - t_grab) / .45)
        ox, g = 830 - 40 * ramp(t, a, t_grab), FLOOR + 40
        body = [base_room(), win(110, 420, 330, 400, t, ramp(t, t_rain - .4, t_rain + .2)), easel(500, FLOOR + 20, 1.0, "", brush=True)]
        jx, jy = 500 + (ox - 500) * u, FLOOR + 20 - 800 + 40 * u - 90 * math.sin(math.pi * u)
        ow = owen(ox, .95, t, [(0, "calm"), (t_rain + .1, "shocked"), (t_grab, "calm")], p=OWEN_J if u > .85 else OWEN, g=g, pose=[(0, "down"), (t_grab - .35, "paint_l"), (t_grab + .35, "down")],
                  look=[(0, -.8)], gaze_y=[(0, 0), (t_rain, -.4), (t_grab - .3, 0)])
        body += [ow, jacket(jx, jy, 1.1 * (1 - .25 * u), 14 * math.sin(math.pi * u)) if u < .85 else ""]
        dim = f'<rect width="{W}" height="{H}" fill="#3d5566" opacity="{.22 * ramp(t, t_rain - .4, t_rain + .3):.2f}"/>'
        return doc(wcam("".join(body), 1.05, 540, 880) + dim)
    # home: Owen in the doorway on the right, the bare easel in the middle, the TV behind it on the left
    spot = ramp(t, t_there, t_there + .5)
    walk = t < t_when + .8
    ox = 1120 - 215 * ramp(t, t_when - .1, t_when + .8)
    pud = f'<ellipse cx="{ox}" cy="{FLOOR + 52}" rx="{120 * ramp(t, t_when + .6, b):.0f}" ry="16" fill="#83b5d2" opacity=".6"/>'
    drips = "".join(f'<ellipse cx="{ox + dx}" cy="{880 + ((t * 420 + dx * 7) % 430):.0f}" rx="5" ry="10" fill="#83b5d2" opacity=".85"/>' for dx in (-96, -50, 44, 92))
    dash = ramp(t, t_right, t_right + .6)
    line = f'<path d="M{ox - 90},700 L250,830" stroke="{P["accent"]}" stroke-width="12" stroke-dasharray="2 30" stroke-linecap="round" opacity="{dash:.2f}"/>'
    bam = 1 + .06 * math.sin(math.pi * min(1, max(0, (t - t_there) / .3)))
    body = [living(t, .9, .45), f'<rect x="-300" y="-300" width="1700" height="2600" fill="#243a43" opacity=".34"/>', line,
            f'<ellipse cx="540" cy="800" rx="430" ry="620" fill="url(#lamp)" opacity="{.55 * spot:.2f}"/>', scaled(easel(575, FLOOR + 30, .96, "", brush=True), 575, FLOOR, bam), pud,
            owen(ox, .95, t, [(0, "tired"), (t_there + .1, "shocked"), (t_noth + .4, "thinking")], p=OWEN_J, walk=walk, look=-.8, cadence=1.6), drips]
    return doc(wcam("".join(body), 1.04 + .07 * ramp(t, t_when, b), 560, 880))


def s_brush(t):
    """He went to move it. There was a brush in the tray."""
    a, b = seg(5)
    t_there, t_brush = at("There was a brush"), at("brush in the tray.")
    if t < t_there - .15:
        jig = 7 * math.sin(t * 22) * ramp(t, a + .3, a + .5)
        x = 575
        body = [living(t, .5, .5), f'<rect x="-300" y="-300" width="1700" height="2600" fill="#243a43" opacity=".26"/>', f'<ellipse cx="540" cy="800" rx="430" ry="620" fill="url(#lamp)" opacity=".5"/>',
                f'<g transform="rotate({jig * .25:.2f} {x} {FLOOR})">' + easel(x, FLOOR + 30, .96, "", brush=True) + "</g>",
                owen(870 + jig * .4, .95, t, [(0, "tired"), (t_there - .3, "thinking")], p=OWEN_J, pose=[(0, "down"), (a + .05, "paint_l")], look=-.7, gaze_y=.4)]
        return doc(wcam("".join(body), 1.06, 600))
    k = ramp(t, t_there - .15, b + .4)
    gl = pop(t, t_brush, .4)
    hand_in = ease((t - t_brush - .25) / .5)
    hx, hy = 1010 - 270 * hand_in, 560 + 330 * hand_in
    wood = "#a8744a"
    body = (defs() + f'<rect width="{W}" height="{H}" fill="#6f7f86"/><ellipse cx="540" cy="820" rx="760" ry="820" fill="url(#lamp)" opacity=".8"/>'
            f'<rect x="120" y="-60" width="840" height="1000" rx="6" fill="#fffaf3" filter="url(#soft)"/>'
            f'<rect x="-20" y="960" width="1120" height="190" rx="14" fill="{wood}"/><rect x="-20" y="960" width="1120" height="36" rx="12" fill="#c08c60"/><rect x="-20" y="1110" width="1120" height="60" fill="#8a5c3a"/>'
            f'<path d="M40,1040 q260,-14 520,4 t520,-6 M80,1082 q300,12 560,-2" stroke="#8a5c3a" stroke-width="5" fill="none" opacity=".5"/>'
            f'<ellipse cx="520" cy="968" rx="330" ry="14" fill="{INK}" opacity=".22"/><g transform="translate(210,942) rotate(-92)"><g transform="rotate(180)">' + brush_svg(1.35) + "</g></g>"
            + f'<path d="M680,820 q30,-30 60,-4 q30,20 56,-6 M640,800 q-20,-26 6,-46" stroke="#cfc6bb" stroke-width="5" fill="none" opacity="{1 - ramp(t, t_brush, t_brush + .5):.2f}"/>'
            + star(300, 880, 46, gl * (1 - ramp(t, t_brush + .7, t_brush + 1.0)), t * 60) + sparks(300, 900, 110, t, t_brush + .05)
            + (_taper((1200, 260), (hx + 66, hy - 80), 190, 130, OWEN_J["shirt"]) + _hand(hx, hy, 4.6, OWEN["skin"], 38, 1) if hand_in > 0 else ""))
    return doc(cam(body, 1.0 + .12 * k, 480, 920))


def _live_strokes():
    """Outline strokes of the purple dog in painting order: (points, dog-part)."""
    return [("body", BODY), ("head", HEAD), ("ear", EAR), ("tail", _tail())] + [(f"leg{i}", _leg(i)) for i in range(5)]


STROKES = _live_strokes()
_LEN = [sum(math.dist(p, q) for p, q in zip(pts, pts[1:])) for _, pts in STROKES]


def live_dog(x, y, s, u, fill_k, t) -> tuple[str, tuple[float, float]]:
    """The purple dog while it is being painted: u 0..1 along all strokes; fill_k 0..1 purple fills in. Returns (svg, pen tip)."""
    dark = _shade(PURPLE, -.38)
    left = u * sum(_LEN)
    out, tip = [], STROKES[0][1][0]
    done = {}
    for (name, pts), ln in zip(STROKES, _LEN):
        f = max(0.0, min(1.0, left / ln))
        left -= ln
        n = max(0, int(round(f * (len(pts) - 1))))
        done[name] = f
        if f > 0:
            tip = pts[n]
            if n >= 1:
                out.append((name, _d(pts[:n + 1])))
    g = [f'<g transform="translate({x},{y}) scale({s})" fill="none" stroke-linecap="round" stroke-linejoin="round">']
    if fill_k > 0:
        cid = f'<clipPath id="fillc"><rect x="-260" y="-260" width="{620 * fill_k:.0f}" height="460"/></clipPath>'
        g.append(cid + '<g clip-path="url(#fillc)">' + f'<path d="{_d(BODY, True)}" fill="{PURPLE}" transform="translate(5,4)"/><path d="{_d(HEAD, True)}" fill="{PURPLE}" transform="translate(4,4)"/>'
                 + f'<path d="{_d(EAR, True)}" fill="{_shade(PURPLE, -.22)}"/>' + "".join(f'<path d="{_d(p)}" stroke="{PURPLE}" stroke-width="30"/>' for n, p in STROKES if n.startswith(("leg", "tail"))) + "</g>")
    g += [f'<path d="{d}" stroke="{dark}" stroke-width="13"/>' for _, d in out]
    if done["head"] >= 1:
        k = pop(u, .56, .06)
        g.append(scaled(f'<circle cx="184" cy="-168" r="19" fill="#ffffff" stroke="{dark}" stroke-width="5"/><circle cx="188" cy="-166" r="9" fill="{INK}"/><circle cx="222" cy="-176" r="13" fill="#ffffff" stroke="{dark}" stroke-width="5"/>'
                        f'<circle cx="225" cy="-174" r="6.5" fill="{INK}"/><ellipse cx="288" cy="-146" rx="17" ry="13" fill="{INK}"/><path d="M222,-122 Q250,-96 280,-120" stroke="{dark}" stroke-width="8"/>', 200, -160, k))
    return "".join(g) + "</g>", (x + tip[0] * s, y + tip[1] * s)


DX, DY, DS = 500, 860, 1.72                   # the purple dog on the close-up canvas


def canvas_close(inner, warm=1.0) -> str:
    return (defs() + f'<rect x="-200" y="-200" width="1500" height="2400" fill="#8a7c74"/><ellipse cx="540" cy="760" rx="900" ry="980" fill="url(#lamp)" opacity="{.9 * warm:.2f}"/>'
            f'<rect x="50" y="250" width="980" height="1030" rx="6" fill="#fffaf3" filter="url(#soft)"/>' + inner
            + '<rect x="-60" y="1280" width="1200" height="110" rx="14" fill="#a8744a"/><rect x="-60" y="1280" width="1200" height="28" rx="10" fill="#c08c60"/>')


def s_paint(t):
    """No lesson. No plan. He just did a dog. Fast, crooked, a little purple."""
    a, b = seg(6)
    t_plan, t_he, t_purple = at("No plan."), at("He just did"), at("little purple.")
    u = .16 * ramp(t, a + .15, t_he) + .84 * min(1, max(0, (t - t_he) / (t_purple - .15 - t_he)))
    fk = ramp(t, t_purple - .1, b + .1)
    g, (px, py) = live_dog(DX, DY, DS, u, fk, t)
    if fk > 0:                                              # wide loose strokes while the colour goes in
        px, py = DX + (-260 + 620 * fk) * DS, DY + (-70 + 90 * math.sin(t * 16)) * DS
    away = ease((t - b - .05) / .35)
    px, py = px + 500 * away, py + 500 * away
    splat = "".join(f'<circle cx="{x}" cy="{y}" r="{r * pop(t, t0, .2):.1f}" fill="{PURPLE}"/>' for x, y, r, t0 in ((190, 400, 16, t_he + .6), (900, 1140, 20, t_he + 1.4), (860, 330, 11, t_he + 2.0), (160, 1180, 13, t_purple + .2)))
    # brush + hand, the hand holds the handle
    hx, hy = px + 150, py + 215
    arm = _taper((hx + 640, hy + 1250), (hx + 62, hy + 110), 230, 132, OWEN_J["shirt"]) + f'<g transform="translate({px:.1f},{py:.1f}) rotate({145 + 5 * math.sin(t * 8):.1f})">' + brush_svg(.95) + "</g>" + _hand(hx, hy, 4.3, OWEN["skin"], 152, -1)
    st = [scaled(pill(540, 190, w, 54, c), 540, 170, pop(t, t0, .25) * (1 - ramp(t, t1, t1 + .15))) for w, c, t0, t1 in (("LESSON 1 OF 40", "#8a7c74", a - .2, t_he - .1),)]
    kx = ramp(t, a + .15, a + .35)
    kx2 = ramp(t, a + .3, a + .5)
    cross = f'<path d="M260,170 L{260 + 560 * kx2:.0f},{170 - 14 * kx2:.0f}" stroke="{P["accent"]}" stroke-width="16" stroke-linecap="round" opacity="{(1 - ramp(t, t_he - .1, t_he + .05)) * (kx > 0):.2f}"/>'
    return doc(cam(canvas_close(splat + g), 1.02 + .03 * math.sin(t * .9), 540, 800) + arm + "".join(st) + cross, "happiness")


def purple_dog(t, **kw):
    return dog(DX, DY, DS, PURPLE, t, **kw)


SPLAT = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{PURPLE}"/>' for x, y, r in ((190, 400, 16), (900, 1140, 20), (860, 330, 11), (160, 1180, 13)))


def s_count(t):
    """Then he counted the legs. Five."""
    a, b = seg(7)
    t_c, t_five = at("counted the legs."), at("Five.", a)
    order = [0, 1, 4, 2, 3]                                   # left to right on the picture
    out = []
    for n, i in enumerate(order):
        t0 = t_c + .02 + n * .26 if n < 4 else t_five
        k = pop(t, t0, .22)
        big = n == 4
        x, y = DX + (LEGS_X[i] + (34 if big else 14)) * DS, DY + (LEG_LEN[i] + 58) * DS
        out.append(scaled(anton(x, y + 20, str(n + 1), 170 if big else 88, P["accent"] if big else INK, "#fffaf3", 14 if big else 10), x, y - 10, k))
    z = .98 + .08 * ramp(t, t_c - .3, t_five) + .06 * pop(t, t_five, .3)
    wig = ramp(t, t_five, t_five + .2)
    body = canvas_close(SPLAT + purple_dog(t, wag=.4 + .6 * wig, wig=wig, hop=10 * wig * abs(math.sin(t * 9))) + "".join(out) + sparks(DX + 100 * DS, DY + 150 * DS, 130, t, t_five + .05, P["accent"]))
    return doc(cam(body, z, 520, 980))


def s_laugh(t):
    """He laughed out loud, alone in his living room. Nobody on earth would buy this dog. | And that was what had been wrong with all the others.
    They were for sale before he'd even started."""
    a, b = seg(8)
    t_nob, t_buy, t_and, t_they, t_before = at("Nobody"), at("buy this dog."), at("And that was"), at("They were for sale"), at("before he'd")
    if t < t_and - .12:
        lau = 1 - ramp(t, t_nob + .3, t_nob + .9)
        shake = 4 * math.sin(t * 26) * lau
        cx, cy = 390, FLOOR + 30 - 530 * 1.08
        pd = dog(cx - 14, cy + 36, .66, PURPLE, t, wag=1, wig=.6)
        # a price tag tries to land on this dog, and slides off
        tb = t_buy - .55
        off = max(0.0, t - tb - .45)
        ty = 330 + 330 * ease((t - tb) / .4)
        tg = tag(cx + 60 + 170 * off, ty, 1.0, t, 1.0, fall=1500 * off * off) if t > tb else ""
        body = [living(t, .35, .5), f'<rect x="-300" y="-300" width="1700" height="2600" fill="#243a43" opacity=".16"/>', f'<ellipse cx="520" cy="820" rx="620" ry="720" fill="url(#lamp)" opacity=".6"/>',
                easel(cx, FLOOR + 30, 1.08, pd, brush=False), tg,
                owen(800, .98, t, p=OWEN_J, expr=[(0, "shocked"), (a + .05, "laugh"), (t_nob + .5, "happy")], pose=[(0, "down"), (a, "chin_l"), (a + 1.6, "open"), (t_buy + .2, "shrug")], look=[(0, -.6), (a + .4, 0), (t_nob, -.5)],
                     head_dy=shake, tilt=[(0, 0), (a + .1, 6), (a + .8, -5), (t_nob, 0)])]
        ha = "".join(scaled(anton(x, y, "HA", sz, "#e6b75a", INK, 12), x, y, pop(t, a + d, .2) * (1 - ramp(t, a + d + .8, a + d + 1.1))) for x, y, sz, d in ((960, 400, 86, .1), (650, 330, 70, .45), (900, 270, 104, .8)))
        return doc(wcam("".join(body), 1.04 + .05 * ramp(t, a, t_and), 600, 860) + ha, "happiness")
    # all the others: empty canvases that already wear a price tag
    pos = [(290, 470), (790, 470), (290, 900), (790, 900)]
    cols = ("#c96f65", "#4f86a8", "#8ba987", "#d9a441")
    gone = ramp(t, t_they - .1, t_they + .5)                                    # the paint rewinds: the tag was there first
    out = [base_room("#d8cdbf", False)]
    for i, (x, y) in enumerate(pos):
        k = pop(t, t_and + .02 + i * .1, .28)
        inner = f'<g opacity="{1 - gone:.2f}">' + dog(x - 16, y + 46, .62, cols[i], t + i, legs=(4, 5, 3, 4)[i], sad=1) + "</g>"
        fall = 1700 * max(0.0, t - b - .02 - i * .09) ** 2
        out.append(scaled(paper(x, y, 430, 350, inner, (-3, 3, 2, -2)[i], tape=True), x, y, k) + tag(x + 110, y - 130, 1.08 + .3 * pop(t, t_they + i * .1, .3), t + i, k, fall=fall))
    lab = scaled(pill(540, 1210, "FOR SALE", 58, P["accent"]), 540, 1190, pop(t, t_they + .35, .25))
    return doc(cam(grey("".join(out[:1]), 0) + "".join(out[1:]), 1.0 + .05 * ramp(t, t_and, b), 540, 760) + lab, "reflection")


def s_you(t):
    """Do it badly, on purpose."""
    a, b = seg(9)
    t_bad, t_pur = at("badly,"), at("on purpose.")
    lift = ease((t - a - .1) / .5)
    body = [living(t, 0, 0), easel(540, FLOOR + 30, 1.28, scaled(txt(540, FLOOR + 30 - 505 * 1.28, "YOURS", 96, "#cdb69d"), 540, 640, pop(t, a + .35, .3)), brush=False),
            jacket(540 + 620 * lift, FLOOR + 30 - 830 * 1.28 - 240 * lift, 1.35, 34 * lift) if lift < 1 else ""]
    # a brush is handed to the viewer
    k = ease((t - t_bad + .1) / .45)
    hx, hy = 540 + 60 * (1 - k), 1130 + 900 * (1 - k)
    hand = (_taper((hx + 210, hy + 760), (hx + 46, hy + 130), 210, 150, OWEN["shirt"]) + f'<g transform="translate({hx - 26:.0f},{hy - 400:.0f}) rotate({176 + 3 * math.sin(t * 5):.1f})">' + brush_svg(1.25) + "</g>" + _hand(hx, hy, 5.0, OWEN["skin"], 172, -1))
    return doc(wcam("".join(body), 1.03, 540, 800) + hand, "happiness")


def loaf(x, y, s, t) -> str:
    """A bread that went wrong: one side collapsed, a burnt patch, a crack."""
    return (f'<g transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="112" rx="210" ry="18" fill="{INK}" opacity=".18"/><rect x="-230" y="92" width="460" height="22" rx="10" fill="{P["wood_top"]}"/>'
            f'<path d="M-176,92 L-184,4 C-196,-74 -120,-104 -78,-66 C-46,-30 -14,34 30,10 C64,-14 84,-96 140,-88 C196,-78 190,-20 182,20 L174,92 Z" fill="#c98a4a"/>'
            f'<path d="M-184,4 C-196,-74 -120,-104 -78,-66 C-104,-58 -150,-40 -184,4 Z M100,-62 C120,-92 176,-92 188,-32 C164,-58 130,-66 100,-62 Z" fill="#5c4231"/>'
            f'<path d="M-140,14 l26,30 M-60,24 l22,34 M96,2 l20,34" stroke="#8a5a2a" stroke-width="10" fill="none" stroke-linecap="round"/><path d="M-40,2 l18,26 l22,-10 l16,24" stroke="#8a5a2a" stroke-width="8" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            + "".join(f'<path d="M{d * 46 - 60},{-130 - (t * 40 + d * 17) % 34:.0f} q-14,-20 0,-40 q14,-20 0,-40" stroke="#ffffff" stroke-width="8" fill="none" opacity=".5" stroke-linecap="round"/>' for d in (-1, 0, 1)) + "</g>")


def crooked_shelf(x, y, s, t, slide) -> str:
    bk = "".join(f'<rect x="{-150 + i * 46 + slide * (60 - i * 6)}" y="{-h}" width="40" height="{h}" rx="4" fill="{c}"/>' for i, (h, c) in enumerate(((120, "#4f86a8"), (100, "#c96f65"), (132, "#8ba987"), (110, "#e6b75a"))))
    return (f'<g transform="translate({x},{y}) scale({s}) rotate(13)"><g>{bk}</g><circle cx="{120 + slide * 34}" cy="-30" r="30" fill="#f5ebdd" stroke="{INK}" stroke-width="5"/><rect x="-220" y="0" width="440" height="26" rx="6" fill="{P["wood"]}"/>'
            f'<path d="M-150,26 l0,60 l46,-60 Z M150,26 l0,60 l-46,-60 Z" fill="{P["wood_dark"]}"/><circle cx="-150" cy="13" r="7" fill="#cfc6bb"/><circle cx="150" cy="13" r="7" fill="#cfc6bb"/></g>')


def s_terrible(t):
    """If it's terrible, good. Nobody's going to tell you to sell it."""
    a, b = seg(10)
    t_ter, t_good, t_nob, t_sell = at("terrible,"), at("good."), at("Nobody's going"), at("sell it.")
    kd, kb, ks = pop(t, a - .1, .3), pop(t, t_ter, .3), pop(t, t_ter + .32, .3)
    frame = (f'<rect x="270" y="210" width="540" height="450" rx="10" fill="{P["wood"]}" filter="url(#soft)"/><rect x="298" y="238" width="484" height="394" fill="#fffaf3"/>' + dog(520, 490, .74, PURPLE, t, wag=1, wig=.7, hop=12 * abs(math.sin(t * 6)) * (t > t_good)))
    ck = "".join(scaled(f'<circle cx="{x}" cy="{y}" r="52" fill="#8ba987" filter="url(#soft)"/><path d="M{x - 24},{y + 2} l17,18 l31,-36" stroke="#ffffff" stroke-width="13" fill="none" stroke-linecap="round" stroke-linejoin="round"/>', x, y, pop(t, t_good + i * .1, .25)) for i, (x, y) in enumerate(((860, 232), (480, 1190), (985, 860))))
    # a last price tag swings in at "sell it" and is flicked away
    tt = t - t_sell + .5
    tg = tag(560 + 900 * max(0, tt - .55) ** 1.5, 150 - 500 * (1 - ease(tt / .35)), 1.5, t, 1.0 if tt > 0 else 0, fall=1500 * max(0, tt - .6) ** 2)
    body = (base_room("#e9d7bf", False) + f'<circle cx="540" cy="700" r="640" fill="url(#lamp)" opacity=".7"/>' + pendant(120, -40, 200) + f'<g transform="translate(540,440) scale(1.2) translate(-540,-400)">{scaled(frame, 540, 440, kd)}</g>'
            + scaled(loaf(285, 1120, 1.1, t), 285, 1120, kb) + scaled(crooked_shelf(790, 1050, 1.05, t, ramp(t, t_ter + .6, t_nob + 1)), 790, 1050, ks))
    return doc(cam(body, 1.0 + .04 * ramp(t, a, b), 540, 760) + ck + tg, "happiness")


def s_end(t):
    """Subscribe, and I'll see you in the next one."""
    a, b = seg(11)
    t_see = at("see you in")
    out_k = ease((t - a + .1) / .5)                          # the purple dog jumps off the easel and comes to us
    pre = 1 - out_k
    x, y, s = 540 - 210 * out_k, 700 + 485 * out_k - 300 * math.sin(math.pi * out_k), .8 + .5 * out_k
    hop = 40 * abs(math.sin((t - a) * 7)) * (out_k >= 1) * (1 - .5 * ramp(t, t_see, t_see + .3))
    bk = 1.0 if a + .55 < t < a + .85 or t_see - .1 < t < t_see + .16 or t_see + .3 < t < t_see + .55 else 0.0
    body = [living(t, 0, 0), easel(540, FLOOR + 10, 1.12, "", brush=True), owen(820, .9, t, [(0, "happy"), (a + .1, "laugh"), (t_see, "happy")], pose=[(0, "down"), (t_see - .2, "wave")], look=[(0, -.6), (t_see - .2, 0)])]
    sh = f'<ellipse cx="{x}" cy="1352" rx="{270 * out_k:.0f}" ry="26" fill="{INK}" opacity="{.2 * out_k * (1 - hop / 90):.2f}"/>'
    dg = dog(x, y, s, PURPLE, t, wag=1, wig=.8, bark=bk, hop=hop)
    woof = scaled(anton(560, 720, "WOOF!", 130, "#e6b75a", INK, 14), 560, 690, bk and 1.0 + .04 * math.sin(t * 40))
    return doc(wcam("".join(body), 1.02, 540, 860) + sh + dg + woof, "happiness")


# name -> (frame fn, paragraph)
SCENES = {"hook": (s_hook, 0), "college": (s_college, 1), "friend": (s_friend, 2), "serious": (s_serious, 3), "rain": (s_rain, 4), "brush": (s_brush, 5), "paint": (s_paint, 6),
          "count": (s_count, 7), "laugh": (s_laugh, 8), "you": (s_you, 9), "terrible": (s_terrible, 10), "end": (s_end, 11)}
ORDER = list(SCENES)


def window_of(name: str) -> tuple[float, float]:
    i = ORDER.index(name)
    a = 0.0 if i == 0 else SEGS[SCENES[name][1]]["start"] - 0.3
    b = END if i == len(ORDER) - 1 else SEGS[SCENES[ORDER[i + 1]][1]]["start"] - 0.3
    return max(0.0, a - 0.5), b + 0.8


def _render(name: str) -> str:
    render_animation(SCENES[name][0], *window_of(name), DST / f"{name}.png", clear_band=True)
    return name


def build(names=None, workers=3) -> None:
    DST.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(workers) as ex:
        for n in ex.map(_render, names or ORDER):
            print("rendered", n, flush=True)


def stills(names=None, per=5, cw=250, out=None) -> Path:
    """Contact sheet: one row per scene, `per` moments each, rendered at half size in one browser."""
    import io

    from PIL import Image
    from playwright.sync_api import sync_playwright

    from modules.illustration_kit import _chrome
    from modules.svg_anim import _page_html
    names = names or ORDER
    tmp = PRJ / "visuals" / "_stills"
    tmp.mkdir(parents=True, exist_ok=True)
    ch = round(cw * H / W)
    sheet = Image.new("RGB", (per * (cw + 6), len(names) * (ch + 6)), "white")
    html = tmp / f"p{os.getpid()}.html"
    html.write_text(_page_html(W, H))
    with sync_playwright() as p:
        b_ = p.chromium.launch(executable_path=_chrome(), args=["--no-sandbox"])
        page = b_.new_page(viewport={"width": W, "height": H}, device_scale_factor=0.5)
        page.goto(html.as_uri())
        page.evaluate("document.fonts.ready")
        for r, n in enumerate(names):
            a, b = seg(SCENES[n][1])
            for c in range(per):
                tt = a + (b - a) * (c + .5) / per
                page.evaluate("s => document.getElementById('s').innerHTML = s", SCENES[n][0](tt))
                sheet.paste(Image.open(io.BytesIO(page.screenshot(type="png"))).convert("RGB").resize((cw, ch)), (c * (cw + 6), r * (ch + 6)))
        b_.close()
    out = Path(out) if out else tmp / "sheet.png"
    sheet.save(out)
    return out


def directives() -> Path:
    """script_v002 = script_v001 text unchanged + one image directive per paragraph."""
    from modules.common import atomic_write_text
    _, head, body = (PRJ / "scripts" / "script_v001.md").read_text().split("---\n", 2)
    out, idx = [], 0
    for p in body.split("\n\n"):
        lines = p.split("\n")
        if [l for l in lines if l.strip() and not l.startswith(("## ", "<!--"))]:
            k = next(i for i, l in enumerate(lines) if l.strip() and not l.startswith("## "))
            lines.insert(k, f"<!-- image: illustrations/anim/{ORDER[idx]}.png -->")
            idx += 1
        out.append("\n".join(lines))
    dst = PRJ / "scripts" / "script_v002.md"
    atomic_write_text(dst, "---\n" + head + "---\n" + "\n\n".join(out))
    return dst


if __name__ == "__main__":
    cmd = sys.argv[1:2]
    if cmd == ["stills"]:
        print(stills(sys.argv[2:] or None))
    elif cmd == ["directives"]:
        print(directives())
    else:
        build(sys.argv[1:] or None)
