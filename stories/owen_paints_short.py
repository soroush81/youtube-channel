"""Short "Why You Stopped Doing What You Loved" (short-owen-paints): animated 9:16 scenes on the narration clock.

Owner 2026-12-26: own story idea (he painted for himself; praise made him serious; perfectionism took the joy), script
"آره عالی", audio "عالی". WARM CINEMATIC MODERN + rig v4, mostly close shots of face, hands and paper.
Two running images: the LIGHT cools as painting gets serious and warms again at the end; a TANGLE of thoughts over
Owen's head goes quiet while he paints for himself, comes back with "is this good enough?", and lets go at the end.

Run:  python stories/owen_paints_short.py stills OUT.png [scene ...] | [scene ...] | directives
"""
from __future__ import annotations

import math
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import json  # noqa: E402

from modules.character import _hand, _shade, _taper, character as rig  # noqa: E402
from modules.style import P, defs, plant  # noqa: E402
from modules.svg_anim import ease, pop, ramp, render_animation, scaled, words_between  # noqa: E402
from stories.adhd_short import cam, doc, pill, txt  # noqa: E402
from stories.owen_dogs_short import FRIEND, OWEN, _d, _smooth, brush_svg, star  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PRJ = ROOT / "data" / "projects" / "short-owen-paints"
DST = PRJ / "visuals" / "illustrations" / "anim"
W, H = 1080, 1920
INK = P["ink"]
SKIN = OWEN["skin"]
_M = json.loads((PRJ / "audio" / "manifest.json").read_text())
WORDS, SEGS, END = _M["words"], _M["segments"], _M["duration"]


def seg(i):
    return SEGS[i]["start"], SEGS[i]["end"]


def at(phrase, after=0.0):
    sp = words_between([w for w in WORDS if w["start"] >= after - 0.05], phrase)
    if not sp:
        raise KeyError(phrase)
    return sp[0]


# ------------------------------------------------------------------------------------------------ light and thoughts
def cool(svg: str, k: float) -> str:
    """The light goes out of the scene: colours fade toward a cool grey-blue (k 0..1)."""
    if k <= 0.01:
        return svg
    return (f'<defs><filter id="cool" x="0" y="0" width="1" height="1"><feColorMatrix type="saturate" values="{1 - .72 * k:.3f}"/><feComponentTransfer>'
            f'<feFuncR type="linear" slope="{1 - .26 * k:.3f}"/><feFuncG type="linear" slope="{1 - .17 * k:.3f}"/><feFuncB type="linear" slope="{1 - .06 * k:.3f}"/></feComponentTransfer></filter></defs>'
            f'<g filter="url(#cool)"><rect width="{W}" height="{H}" fill="none"/>{svg}</g>')


def _tangle_pts():
    r = random.Random(11)
    pts = [(-330, 60)]
    for i in range(26):
        a = i * 2.4 + r.uniform(-.5, .5)
        q = r.uniform(.45, 1.0)
        pts.append((math.cos(a) * 190 * q, math.sin(a) * 105 * q))
    return _smooth(pts + [(330, 30)], 8)


TANGLE = _tangle_pts()


def tangle(x, y, s, k, t, col=INK) -> str:
    """Scribble of thoughts. k = 1 a dense knot; as k falls it loosens into one calm line and fades out."""
    if k <= 0.02:
        return ""
    n = len(TANGLE)
    out = []
    for i, (px, py) in enumerate(TANGLE):
        lx = -330 + 660 * i / (n - 1)
        ly = 16 * math.sin(i * .09 + t * 1.5)
        j = 5 * math.sin(t * 5 + i * .7) * k
        e = ease(k)
        out.append((lx * (1 - e) + px * e + j, ly * (1 - e) + py * e + j * .6))
    return (f'<path d="{_d(out)}" transform="translate({x:.1f},{y:.1f}) scale({s})" fill="none" stroke="{col}" stroke-width="9" stroke-linecap="round" '
            f'stroke-linejoin="round" opacity="{min(1, k * 4) * .82:.2f}"/>')


# ------------------------------------------------------------------------------------------------ the view and his painting of it
def view(x, y, w, h, t) -> str:
    """What he sees every night: dusk sky, moon, a hill, one house with a light on, one tree."""
    cid = f"v{int(x)}{int(y)}{int(w)}"
    u = w / 600
    return (f'<defs><linearGradient id="dusk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2f4a66"/><stop offset=".62" stop-color="#7d7fa6"/><stop offset="1" stop-color="#e0a878"/></linearGradient>'
            f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath></defs><g clip-path="url(#{cid})"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#dusk)"/>'
            f'<g transform="translate({x + w / 2},{y + h / 2}) scale({u})">'
            + "".join(f'<circle cx="{a}" cy="{b}" r="3.5" fill="#fff4dc" opacity="{.5 + .4 * math.sin(t * 2 + a):.2f}"/>' for a, b in ((-230, -170), (-90, -200), (40, -150), (250, -90), (-160, -90)))
            + f'<circle cx="150" cy="-130" r="70" fill="#fff4dc" opacity=".16"/><circle cx="150" cy="-130" r="38" fill="#fff4dc"/>'
            f'<ellipse cx="{-120 + 14 * math.sin(t * .4)}" cy="-60" rx="120" ry="16" fill="#cfa9a0" opacity=".45"/>'
            f'<path d="M-320,140 Q-120,40 90,110 T320,90 L320,420 L-320,420 Z" fill="#3f5a55"/><path d="M-320,210 Q0,140 320,200 L320,420 L-320,420 Z" fill="#324a47"/>'
            f'<path d="M-190,180 L-190,90 L-110,30 L-30,90 L-30,180 Z" fill="#6a4a4a"/><path d="M-210,96 L-110,18 L-10,96 L-30,104 L-110,42 L-190,104 Z" fill="#4a3538"/>'
            f'<rect x="-132" y="104" width="46" height="46" fill="#f2b84b"/><circle cx="-109" cy="127" r="80" fill="#f2b84b" opacity=".16"/>'
            f'<rect x="166" y="60" width="18" height="150" fill="#4a3538"/><g transform="rotate({1.6 * math.sin(t * .9):.2f} 175 170)"><ellipse cx="175" cy="20" rx="72" ry="88" fill="#4c6f5c"/><ellipse cx="150" cy="-4" rx="38" ry="48" fill="#5c8069"/></g></g></g>')


def kitchen_window(x, y, w, h, t) -> str:
    return (f'<rect x="{x - 20}" y="{y - 20}" width="{w + 40}" height="{h + 40}" rx="10" fill="{P["wood"]}"/>' + view(x, y, w, h, t)
            + f'<rect x="{x + w / 2 - 8}" y="{y}" width="16" height="{h}" fill="{P["wood"]}"/><rect x="{x}" y="{y + h * .45}" width="{w}" height="14" fill="{P["wood"]}"/>'
            f'<rect x="{x - 44}" y="{y + h + 12}" width="{w + 88}" height="28" rx="7" fill="{P["wood_dark"]}"/>')


def _stroke(pts, col, w, f, op=1.0):
    if f <= 0:
        return ""
    s = _smooth(pts, 10)
    return f'<path d="{_d(s[:max(2, int(len(s) * min(1, f)))])}" stroke="{col}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="{op}"/>'


ELEMS = 10


def art(prog=1.0, wob=1.0, mud=1.0) -> str:
    """His painting of the view, 600 x 460 around (0, 0): drawn in ELEMS steps (prog 0..1). wob = 1 crooked and happy, 0 stiff and correct."""
    f = lambda i: max(0.0, min(1.0, prog * ELEMS - i))   # noqa: E731
    q = lambda a, b: a * wob + b * (1 - wob)              # noqa: E731
    out = ['<g>']
    sky = (("#5b7ba6", -168), ("#83a5c4", -108), ("#a89a94" if mud else "#9fb3c4", -48), ("#cfa27a" if mud else "#c9c0b4", 12))
    for i, (c, yy) in enumerate(sky):
        out.append(_stroke([(-262, yy + q(14, 0)), (-120, yy - q(16, 0)), (20, yy + q(18, 0)), (150, yy - q(10, 0)), (262, yy + q(16, 0))], c, 70, f(i)))
    if mud and f(3) > .5:
        out.append(_stroke([(-60, -96), (30, -70), (120, -92), (190, -60)], "#8a7c74", 30, f(4), .55))
    out.append(_stroke([(-262, q(120, 104)), (-100, q(84, 104)), (80, q(128, 104)), (262, q(96, 104))], "#5f8466", 80, f(4)))
    out.append(_stroke([(-262, 178), (0, 172), (262, 180)], "#4c6f5c", 78, f(4)))
    k = ease(f(5))
    out.append(scaled(f'<path d="M-178,{q(150, 142)} L{q(-190, -178)},62 L-60,{q(44, 62)} L-58,142 Z" fill="#c96f65"/><path d="M{q(-212, -196)},{q(72, 62)} L{q(-140, -118)},{q(-26, 0)} L{q(-34, -40)},{q(48, 62)} Z" fill="#765640"/>'
                      f'<rect x="-140" y="82" width="44" height="42" fill="#f2b84b" transform="rotate({q(-9, 0)} -118 103)"/>', -118, 80, k))
    out.append(_stroke([(172, 150), (q(160, 172), 90), (q(182, 172), 40)], "#765640", 22, f(6)))
    k = ease(f(7))
    out.append(scaled(f'<path d="M{q(100, 112)},10 C{q(84, 112)},-60 {q(150, 140)},-104 190,-78 C{q(256, 236)},-84 {q(262, 236)},0 {q(226, 230)},30 C190,66 118,60 {q(100, 112)},10 Z" fill="#6b8f71"/><path d="M130,-20 q26,-34 60,-26 M150,20 q34,-22 62,-6" stroke="#8fb592" stroke-width="12" fill="none" stroke-linecap="round"/>', 175, 0, k))
    out.append(scaled(f'<circle cx="{q(36, 40)}" cy="{q(-148, -150)}" r="{q(34, 30)}" fill="#f2d58a"/>', 36, -148, ease(f(8))))
    if f(9) > 0:                                               # the window frame, crooked, last and proudest
        fr = [(-274, q(-190, -206)), (q(262, 274), q(-216, -206)), (q(280, 274), q(200, 206)), (q(-262, -274), q(214, 206)), (-274, q(-190, -206))]
        ff = f(9)
        L = [math.dist(a, b) for a, b in zip(fr, fr[1:])]
        left = ff / .7 * sum(L)
        for (a, b), ln in zip(zip(fr, fr[1:]), L):
            u = max(0, min(1, left / ln))
            left -= ln
            if u > 0:
                out.append(f'<path d="M{a[0]},{a[1]} L{a[0] + (b[0] - a[0]) * u:.1f},{a[1] + (b[1] - a[1]) * u:.1f}" stroke="#7a5234" stroke-width="26" stroke-linecap="round"/>')
        u = max(0, min(1, (ff - .7) / .3))
        if u > 0:
            out.append(f'<path d="M{q(-14, 0)},-200 L{q(-14, 0) + q(26, 0) * u:.1f},{-200 + 406 * u:.1f}" stroke="#7a5234" stroke-width="20" stroke-linecap="round"/>'
                       f'<path d="M-268,{q(-6, 10)} L{-268 + 538 * u:.1f},{q(-6, 10) + q(28, 0) * u:.1f}" stroke="#7a5234" stroke-width="18" stroke-linecap="round"/>')
    return "".join(out) + "</g>"


def sheet(x, y, w, inner="", rot=0.0, sy=1.0, k=1.0, col="#fffaf3", extra="") -> str:
    """Sheet of paper (640 x 500 units) centred at (x, y), w px wide; sy < 1 = lying on the table."""
    if k <= .01:
        return ""
    u = w / 640
    return (f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.2f}) scale({u * k:.4f},{u * sy * k:.4f})"><rect x="-314" y="-240" width="640" height="500" fill="{INK}" opacity=".18"/>'
            f'<rect x="-320" y="-250" width="640" height="500" rx="4" fill="{col}"/>{inner}{extra}</g>')


# ------------------------------------------------------------------------------------------------ the kitchen table shot
def wall(t, night=1.0) -> str:
    out = [defs(), f'<rect x="-300" y="-300" width="{W + 600}" height="{H + 600}" fill="#e6cfae"/>',
           f'<rect x="-300" y="-300" width="{W + 600}" height="{H + 600}" fill="#4a3d3a" opacity="{.34 * night:.2f}"/>']
    return "".join(out)


def lamp(x, y, t, on=1.0) -> str:
    return (f'<circle cx="{x}" cy="{y + 60}" r="760" fill="url(#lamp)" opacity="{.62 * on:.2f}"/><line x1="{x}" y1="-300" x2="{x}" y2="{y - 60}" stroke="{INK}" stroke-width="7"/>'
            f'<path d="M{x - 110},{y + 34} Q{x - 92},{y - 70} {x},{y - 74} Q{x + 92},{y - 70} {x + 110},{y + 34} Z" fill="{P["accent"]}"/><ellipse cx="{x}" cy="{y + 34}" rx="110" ry="16" fill="{"#fff4dc" if on > .3 else "#8a7c74"}"/>')


def hang_shelf(x, y) -> str:
    cups = "".join(f'<rect x="{x + 26 + i * 88}" y="{y - 58}" width="56" height="58" rx="10" fill="{c}"/><path d="M{x + 82 + i * 88},{y - 44} q24,2 22,20 q-2,16 -24,14" stroke="{c}" stroke-width="9" fill="none"/>' for i, c in enumerate(("#c96f65", "#f5ebdd", "#8ba987")))
    return cups + f'<rect x="{x}" y="{y}" width="300" height="20" rx="6" fill="{P["wood"]}"/>'


def kitchen(t, on=1.0) -> str:
    return wall(t) + kitchen_window(80, 330, 400, 430, t) + hang_shelf(740, 500) + lamp(890, 190, t, on)


def table_top(yb, yf=2300) -> str:
    """Table seen a little from above: back edge yb, front edge yf, then its front."""
    return (f'<path d="M-60,{yb} L{W + 60},{yb} L{W + 200},{yf} L-200,{yf} Z" fill="#a8744a"/><path d="M-60,{yb} L{W + 60},{yb} L{W + 64},{yb + 14} L-64,{yb + 14} Z" fill="#c08c60" opacity=".7"/>'
            f'<path d="M20,{yb + 70} q300,-10 620,6 M420,{yb + 150} q260,10 560,-4 M-20,{yf - 60} q240,-12 460,4" stroke="#8a5c3a" stroke-width="4" fill="none" opacity=".4"/>'
            f'<rect x="-200" y="{yf}" width="{W + 400}" height="34" fill="#8a5c3a"/><rect x="-200" y="{yf + 34}" width="{W + 400}" height="700" fill="#6b4630"/>')


def paint_box(x, y, s=1.0) -> str:
    cols = ("#c96f65", "#e6b75a", "#8ba987", "#5b7ba6", "#8271b5", "#765640")
    return (f'<g transform="translate({x},{y}) scale({s})"><rect x="-120" y="-34" width="240" height="78" rx="14" fill="#3a3f4f"/><rect x="-110" y="-26" width="220" height="62" rx="10" fill="#f5ebdd"/>'
            + "".join(f'<ellipse cx="{-80 + (i % 3) * 80}" cy="{-10 + (i // 3) * 30}" rx="30" ry="11" fill="{c}"/>' for i, c in enumerate(cols)) + "</g>")


def glass(x, y, s=1.0, water="#83b5d2", brush=False) -> str:
    b = f'<g transform="translate({x + 6 * s},{y - 26 * s}) rotate(14)">' + brush_svg(.44 * s) + "</g>" if brush else ""
    return b + (f'<g transform="translate({x},{y}) scale({s})"><path d="M-44,-120 L44,-120 L36,0 L-36,0 Z" fill="#e8f1f4" opacity=".55"/><path d="M-41,-78 L41,-78 L36,0 L-36,0 Z" fill="{water}" opacity=".75"/><ellipse cx="0" cy="-120" rx="44" ry="9" fill="none" stroke="#ffffff" stroke-width="5" opacity=".8"/></g>')


def forearm(ex, ey, hx, hy, s, p=OWEN, ang=None, thumb=-1) -> str:
    """Forearm lying on the table from the elbow at the table edge to the hand on the paper."""
    a = math.degrees(math.atan2(hy - ey, hx - ex)) - 90 if ang is None else ang
    cx, cy = hx - (hx - ex) * .2, hy - (hy - ey) * .2
    sl = _shade(p["shirt"], -.05)
    return _taper((ex, ey), (cx, cy), 54 * s, 40 * s, sl) + _hand(hx, hy, s * 1.25, p["skin"], a, thumb) + f'<circle cx="{cx}" cy="{cy}" r="{21 * s}" fill="{_shade(p["shirt"], -.1)}"/>'


def table_shot(t, expr, paper="", hand=None, brush=True, on=1.0, s=1.9, x=560, y=800, look=0.0, gaze=.9, knot=0.0, props=True, paint_col="#5b7ba6", bg=None, talk=None, tilt=0.0, extra="", left=True) -> str:
    """Owen at his kitchen table, facing us, close: head and shoulders behind the table, the paper in front of him.
    hand = (x, y) of the brush tip on the paper, or None (both hands rest)."""
    yb = y + 150 * s
    out = [bg if bg is not None else kitchen(t, on), tangle(x - 40, y - 300 * s, .92 * s / 1.9, knot, t)]
    out.append(rig(OWEN, x, y, s, t, expr=expr, talk=talk, words=WORDS, seed="owen", light=1, look=look, gaze_y=gaze, tilt=tilt, pose="down", rest="down"))
    out.append(table_top(yb))
    if props:
        out += [paint_box(170, yb + 96, 1.0), glass(960, yb + 110, 1.1, "#9a8fb5", brush=not brush)]
    out.append(paper)
    if left:
        out.append(forearm(x - 118 * s, yb + 14, x - 118 * s + 40, yb + 120, s * .92, thumb=1))
    if hand:
        hx, hy = hand
        gx, gy = hx + 74, hy - 40
        out.append(f'<g transform="translate({hx:.1f},{hy:.1f}) rotate(48)">' + brush_svg(.62, paint_col) + "</g>")
        out.append(forearm(x + 122 * s, yb + 10, gx, gy, s * .92))
    elif hand is None:
        out.append(forearm(x + 118 * s, yb + 14, x + 118 * s - 40, yb + 120, s * .92, thumb=-1))
    return "".join(out) + extra


COLS = ("#5b7ba6", "#83a5c4", "#a89a94", "#cfa27a", "#5f8466", "#c96f65", "#765640", "#6b8f71", "#f2d58a", "#7a5234")


def paper_close(t, prog, wob=1.0, cx=540, cy=720, w=980, mud=1.0, hand=True, sway=1.0, rot=-2.0, wear="") -> str:
    """Close on the paper on the table, a hand painting on it."""
    u = w / 640
    st = prog * ELEMS
    i = min(ELEMS - 1, int(st))
    fr = st - i
    tips = [(-262 + 524 * fr, -168 + 60 * i + 14 * math.sin(fr * 9)) for _ in (0,)]
    tip = tips[0] if i < 4 else {4: (-262 + 524 * fr, 110), 5: (-118 + 60 * math.sin(t * 11), 80 + 40 * math.cos(t * 13)), 6: (172, 150 - 110 * fr), 7: (175 + 60 * math.cos(t * 10), 70 * math.sin(t * 12)), 8: (36 + 20 * math.cos(t * 14), -148 + 16 * math.sin(t * 14)), 9: (-274 + 540 * min(1, fr * 1.4), -200 + 380 * max(0, fr - .5) * 2)}[i]
    body = (defs() + f'<rect x="-200" y="-200" width="1500" height="2400" fill="#a8744a"/><path d="M-40,180 q500,-20 1200,10 M-40,1250 q400,18 1200,-10 M-40,1560 q520,-14 1200,8" stroke="#8a5c3a" stroke-width="6" fill="none" opacity=".45"/>'
            f'<circle cx="560" cy="560" r="980" fill="url(#lamp)" opacity=".6"/>' + sheet(cx, cy, w, art(prog, wob, mud), rot, extra=wear) + paint_box(210, 1270, 1.5) + glass(930, 1330, 1.5, "#9a8fb5"))
    if hand:
        tx, ty = cx + tip[0] * u, cy + tip[1] * u
        hx, hy = tx + 128, ty + 170
        body += (_taper((hx + 520, hy + 1050), (hx + 56, hy + 104), 220, 124, OWEN["shirt"]) + f'<g transform="translate({tx:.1f},{ty:.1f}) rotate({146 + 4 * math.sin(t * 7) * sway:.1f})">' + brush_svg(.86, COLS[i]) + "</g>" + _hand(hx, hy, 4.0, SKIN, 152, -1))
    return body


# ------------------------------------------------------------------------------------------------ scenes
def s_hook(t):
    """Owen used to paint every night. Then someone told him he was good at it."""
    a, b = seg(0)
    t_then, t_good = at("Then someone"), at("good at it.")
    if t < t_then - .25:
        pr = .34 + .62 * min(1, max(0, t / (t_then - .1)))
        return doc(cam(paper_close(t, pr), 1.16 - .1 * ramp(t, 0, t_then), 540, 720), "happiness")
    k = ramp(t, t_good - .1, t_good + .8)
    stop = t > t_good - .5
    tip = (600 + (0 if stop else 46 * math.sin(t * 6)), 1215 + (0 if stop else 14 * math.cos(t * 7)))
    p = sheet(560, 1235, 620, art(1, 1), 0, .52)
    body = table_shot(t, [(0, "calm"), (t_then + .1, "happy"), (t_good + .3, "thinking")], p, tip, look=[(0, 0), (t_then + .5, .5), (t_good + .4, 0)], gaze=[(0, .9), (t_then + .4, -.2), (t_good + .4, .9)], knot=.5 * ramp(t, t_good + .1, b + .5), y=790)
    body += star(400, 1150, 62, pop(t, t_good, .3), -10)
    return doc(cool(cam(body, 1.06 + .22 * ramp(t, t_then, b + .4), 560, 720), .55 * k), "reflection" if k > .5 else "happiness")


def s_nobody(t):
    """Before that, he painted for nobody. After work, at the kitchen table, the same view from his window.
    Some nights it came out terrible. He didn't care. For one hour, his head went quiet."""
    a, b = seg(1)
    t_after, t_same, t_some, t_care, t_hour, t_quiet = at("After work,"), at("the same view"), at("Some nights"), at("He didn't care."), at("For one hour,"), at("his head", at("For one hour,"))
    if t < t_same - .1:                                            # home, tired, a head full of the day
        body = table_shot(t, [(0, "tired"), (t_after + 1.2, "calm")], sheet(560, 1235, 620, art(.12 * ramp(t, t_after + .8, t_same), 1), 0, .52), (420 + 60 * math.sin(t * 3), 1170) if t > t_after + .7 else None,
                          brush=t > t_after + .7, knot=1.0, y=790, gaze=[(0, .3), (t_after + .7, .9)], look=[(0, .3), (t_after + .7, 0)])
        return doc(cam(body, 1.0 + .06 * ramp(t, a, t_same), 540, 760))
    if t < t_some - .1:                                            # the view
        body = wall(t) + kitchen_window(110, 300, 860, 880, t) + plant(930, 1210, t, 1.7) + f'<rect x="-200" y="1330" width="1500" height="900" fill="#6b4630"/><rect x="-200" y="1310" width="1500" height="30" fill="#a8744a"/>'
        return doc(cam(body, 1.0 + .14 * ramp(t, t_same, t_some), 470, 760))
    if t < t_hour - .1:                                            # he holds up a terrible one, and loves it
        kc = ramp(t, t_care - .1, t_care + .3)
        drip = f'<path d="M-60,-80 L-60,{-40 + 60 * ramp(t, t_some, t_care):.0f}" stroke="#a89a94" stroke-width="18" stroke-linecap="round"/><path d="M110,-40 L110,{0 + 90 * ramp(t, t_some, t_care):.0f}" stroke="#cfa27a" stroke-width="16" stroke-linecap="round"/><path d="M-200,120 q60,50 130,8" stroke="#5f8466" stroke-width="24" fill="none" stroke-linecap="round"/>'
        py = 860 + 230 * kc
        body = (kitchen(t) + rig(OWEN, 560, 800, 1.9, t, expr=[(0, "thinking"), (t_care - .2, "laugh"), (t_hour - .4, "happy")], words=WORDS, seed="owen", light=1, gaze_y=[(0, .8), (t_care, .3)], tilt=[(0, 0), (t_some + .4, -6), (t_care, 5)], pose="down", rest="down") + table_top(1085)
                + sheet(560, py, 800, art(1, 1.25), -4 + 3 * math.sin(t * 2), extra=drip) + _hand(170, py + 30, 2.6, SKIN, -70, 1) + _hand(950, py + 10, 2.6, SKIN, 70, -1))
        return doc(cam(body, 1.05, 560, 760), "happiness")
    k = 1 - ramp(t, t_quiet - .5, t_quiet + 1.1)                   # the knot loosens into one line, and goes
    pr = .3 + .6 * (t - t_hour) / (b - t_hour + .6)
    body = table_shot(t, [(0, "calm"), (t_quiet + .4, "hopeful")], sheet(560, 1235, 620, art(pr, 1), 0, .52), (560 + 90 * math.sin(t * 2.2), 1220 + 16 * math.cos(t * 3)), knot=k, y=790, gaze=.9, tilt=[(0, 0), (t_quiet, 4)])
    return doc(cam(body, 1.04 + .2 * ramp(t, t_hour, b + .3), 560, 640), "happiness")


def s_friend(t):
    """Then a friend saw one. "Wait, you made this? You're really good. You should take this seriously." """
    a, b = seg(2)
    t_wait, t_good, t_should, t_ser = at("Wait,"), at("You're really good."), at("You should"), at("seriously.")
    if t < t_should - .05:
        body = (kitchen(t) + rig(FRIEND, 470, 800, 1.95, t, expr=[(0, "calm"), (t_wait - .3, "shocked"), (t_good - .1, "happy")], talk=(t_wait, b + .1), words=WORDS, seed="friend", light=1, look=[(0, 0), (t_wait + .7, .8)], gaze_y=[(0, .9), (t_wait + .6, 0), (t_wait + 1.2, .6), (t_good, 0)], tilt=[(0, 0), (t_wait, 4), (t_good, -3)], pose="down", rest="down")
                + table_top(1100) + sheet(500, 1080, 700, art(1, 1), 3 + 2 * math.sin(t * 2.4)) + _hand(160, 1090, 2.6, FRIEND["skin"], -70, 1) + _hand(842, 1110, 2.6, FRIEND["skin"], 70, -1))
        return doc(cam(body, 1.02 + .08 * ramp(t, t_wait, t_should), 480, 720), "happiness")
    k = ramp(t, t_ser - .1, b + .4)
    body = (kitchen(t) + tangle(520, 235, .92, .55 * k, t) + rig(OWEN, 560, 820, 2.1, t, expr=[(0, "happy"), (t_ser + .1, "thinking")], words=WORDS, seed="owen", light=1, look=[(0, -.7), (t_ser + .2, 0)], gaze_y=[(0, 0), (t_ser + .2, .7)], pose="down", rest="down") + table_top(1140) + sheet(560, 1280, 620, art(1, 1), 0, .52))
    return doc(cool(cam(body, 1.08 + .14 * ramp(t, t_should, b + .3), 560, 660), .2 * k))


def card(x, y, title, sub, col, k, rot) -> str:
    """Class sign-up card."""
    g = (f'<g transform="rotate({rot} {x} {y})"><rect x="{x - 300}" y="{y - 105}" width="600" height="210" rx="26" fill="#fffaf3" filter="url(#soft)"/><rect x="{x - 300}" y="{y - 105}" width="26" height="210" rx="12" fill="{col}"/>'
         + txt(x - 240, y - 8, title, 54, INK, 900, "start") + txt(x - 240, y + 56, sub, 40, "#8a7f76", 800, "start")
         + f'<circle cx="{x + 224}" cy="{y}" r="42" fill="{col}"/><path d="M{x + 204},{y + 2} l14,16 l26,-32" stroke="#ffffff" stroke-width="11" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>')
    return scaled(g, x, y, k)


def s_class(t):  # the knot of thoughts turns into the question
    """So he did. He signed up for a class. Then a better class. And every night, a new question. Is this good enough?"""
    a, b = seg(3)
    t_sign, t_better, t_every, t_is = at("He signed up"), at("Then a better"), at("And every night,"), at("Is this good")
    if t < t_every - .1:
        body = table_shot(t, [(0, "hopeful"), (t_better + .3, "calm")], sheet(560, 1235, 620, art(.5, .5, 0), 0, .52), None, brush=False, y=930, s=1.8, look=[(0, 0)], gaze=[(0, .6), (t_sign, -.8)], knot=0)
        over = card(540, 160, "Painting Class", "Tuesdays, 7 p.m.", "#8ba987", pop(t, t_sign + .3, .3), -2) + card(540, 385, "Advanced Class", "Improve your skills", "#5b7bb0", pop(t, t_better + .25, .3), 2.5)
        return doc(cool(cam(body, 1.02, 540, 800), .25 + .15 * ramp(t, t_better, t_every)) + over)
    k = ramp(t, t_every, t_is + .6)
    body = table_shot(t, [(0, "thinking"), (t_is, "worried")], sheet(560, 1235, 620, art(1, .12, 0), 0, .52), (640 + 8 * math.sin(t * 9), 1200), knot=(.45 + .55 * k) * (1 - ramp(t, t_is - .25, t_is + .1)), y=830, gaze=.9, tilt=[(0, 0), (t_is, -4)])
    q = "Is this good enough?"
    n = int(len(q) * ramp(t, t_is, t_is + .9))
    over = (f'<g opacity="{ramp(t, t_is - .1, t_is + .1):.2f}">' + pill(540, 190, q[:max(1, n)] if n < len(q) else q, 62, INK) + "</g>") if t > t_is - .1 else ""
    return doc(cool(cam(body, 1.04 + .10 * k, 560, 720), .4 + .25 * k) + over, "anxiety")


def s_fixing(t):
    """He started fixing more than he painted. Then he started waiting. For a free weekend. For a better idea."""
    a, b = seg(4)
    t_wait, t_free, t_idea = at("Then he started"), at("For a free"), at("For a better")
    if t < t_wait - .1:                                            # the same spot, over and over, until it is grey
        g = ramp(t, a, t_wait)
        n = int(3 + 15 * g)
        wear = "".join(f'<path d="M{100 + 22 * math.sin(i * 2.1):.0f},{-78 + i * 7} q{60 + 10 * math.cos(i):.0f},{-14 + 6 * math.sin(i * 1.7):.0f} {150},{4 * math.cos(i * 1.3):.0f}" stroke="{("#9a958f", "#b7b0a8", "#7f7a76")[i % 3]}" stroke-width="22" fill="none" stroke-linecap="round" opacity=".62"/>' for i in range(n))
        u = 980 / 640
        body = paper_close(t, 1.0, 0, hand=False, mud=0, rot=0, wear=wear)
        tx, ty = 540 + (175 + 74 * math.sin(t * 13)) * u, 720 + (-20 + 50 * math.sin(t * 3.1)) * u
        hx, hy = tx + 128, ty + 170
        body += _taper((hx + 520, hy + 1050), (hx + 56, hy + 104), 220, 124, OWEN["shirt"]) + f'<g transform="translate({tx:.1f},{ty:.1f}) rotate(146)">' + brush_svg(.86, "#9a958f") + "</g>" + _hand(hx, hy, 4.0, SKIN, 152, -1)
        return doc(cool(cam(body, 1.0 + .12 * g, 560, 700, dx=-130), .6 + .15 * g), "anxiety")
    u = (t - t_wait) / (b + .5 - t_wait)                           # nobody at the table; the lamp goes off; days pass in the window
    day = .5 + .5 * math.sin(u * 7 * math.pi - math.pi / 2)
    on = 1 - ramp(t, t_wait + .1, t_wait + .4)
    yb = 1090
    body = (wall(t, .7) + kitchen_window(80, 330, 400, 430, t) + f'<rect x="80" y="330" width="400" height="430" fill="#cfe2ee" opacity="{.75 * day:.2f}"/><rect x="272" y="330" width="16" height="430" fill="{P["wood"]}"/><rect x="80" y="523" width="400" height="14" fill="{P["wood"]}"/>'
            + hang_shelf(740, 560) + lamp(890, 190, t, on)
            + f'<rect x="420" y="700" width="290" height="420" rx="40" fill="#765640"/><rect x="456" y="740" width="218" height="60" rx="20" fill="#5c4231"/><rect x="456" y="840" width="218" height="60" rx="20" fill="#5c4231"/><rect x="456" y="940" width="218" height="60" rx="20" fill="#5c4231"/>'
            + table_top(yb) + paint_box(200, yb + 110, 1.1) + glass(900, yb + 120, 1.25, "#9a8fb5", True) + sheet(560, 1250, 620, "", 0, .52)
            + "".join(f'<circle cx="{(k * 131) % 1000 + 26 * math.sin(t + k):.0f}" cy="{(k * 89 + t * 24) % 900 + 400:.0f}" r="{3 + k % 3}" fill="#fff4dc" opacity=".6"/>' for k in range(24)))
    notes = scaled(f'<g transform="rotate(-4 885 720)"><rect x="770" y="625" width="230" height="200" fill="#e6b75a" filter="url(#soft)"/>' + txt(885, 712, "free", 50, INK) + txt(885, 768, "weekend", 50, INK) + "</g>", 885, 725, pop(t, t_free, .3)) \
        + scaled(f'<g transform="rotate(3 885 950)"><rect x="770" y="850" width="230" height="200" fill="#83b5d2" filter="url(#soft)"/>' + txt(885, 940, "better", 50, INK) + txt(885, 996, "idea", 50, INK) + "</g>", 885, 940, pop(t, t_idea, .3))
    return doc(cool(cam(body + notes, 1.0 + .08 * u, 560, 800), .85), "loneliness")


def s_find(t):
    """One night, looking for a pen, he finds an old painting. A crooked window. A muddy sky. And he remembers how good that night felt."""
    a, b = seg(5)
    t_pen, t_finds, t_win, t_mud, t_and = at("looking for a pen,"), at("he finds"), at("A crooked"), at("A muddy"), at("And he remembers")
    if t < t_win - .1:                                             # the drawer from above
        op = ramp(t, a - .2, a + .7)
        found = ramp(t, t_finds, t_finds + .7)
        dy = 520 * (1 - op)
        stuff = "".join(f'<g transform="translate({x},{y}) rotate({r})"><rect x="-10" y="-120" width="20" height="230" rx="9" fill="{c}"/><path d="M-10,110 L0,142 L10,110 Z" fill="#e8d2b0"/></g>' for x, y, r, c in ((250, 900, 24, "#c96f65"), (820, 830, -34, "#e6b75a"), (330, 1130, 80, "#5b7bb0")))
        rummage = 60 * math.sin(t * 5) * (1 - found) * (t > t_pen - .3)
        inner = (f'<rect x="90" y="560" width="900" height="760" rx="22" fill="#5c4231"/><rect x="120" y="590" width="840" height="700" rx="14" fill="#8a6a50"/>'
                 + sheet(560, 930 - 60 * found, 560 + 160 * found, art(1, 1), -11 + 9 * found) + stuff
                 + f'<rect x="700" y="1060" width="170" height="120" rx="12" fill="#f5ebdd" transform="rotate(12 785 1120)"/><rect x="160" y="620" width="130" height="170" rx="10" fill="#8ba987" transform="rotate(-9 225 705)"/>')
        front = f'<rect x="50" y="1300" width="980" height="180" rx="20" fill="#765640"/><rect x="50" y="1300" width="980" height="26" rx="12" fill="#96745a"/><rect x="430" y="1385" width="220" height="30" rx="15" fill="#e6b75a"/>'
        hx, hy = 760 + rummage - 40 * found, 1110 - 40 * found + 700 * (1 - ramp(t, t_pen - .5, t_pen + .1))
        hand = _taper((hx + 330, hy + 900), (hx + 40, hy + 110), 210, 126, OWEN["shirt"]) + _hand(hx, hy, 4.0, SKIN, 160, -1)
        body = defs() + f'<rect x="-200" y="-200" width="1500" height="2400" fill="#4a3528"/><rect x="0" y="-200" width="1080" height="760" fill="#765640"/><rect x="0" y="536" width="1080" height="26" fill="#96745a"/><defs><clipPath id="drw"><rect x="0" y="540" width="1080" height="{max(1, 770 - dy * 1.4):.0f}"/></clipPath></defs><g clip-path="url(#drw)">' + inner + f'</g><g transform="translate(0,{-dy * 1.4:.0f})">' + front + "</g>" + hand \
            + f'<circle cx="560" cy="900" r="760" fill="url(#lamp)" opacity="{.25 + .55 * found:.2f}"/>'
        return doc(cam(cool(body, .45 - .35 * found), 1.0 + .08 * found, 560, 900))
    if t < t_and - .1:                                             # the old painting fills the frame
        m = ramp(t, t_mud - .25, t_mud + .35)
        body = defs() + f'<rect x="-900" y="-900" width="3000" height="3800" fill="#5c4231"/>' + sheet(540, 760, 1060, art(1, 1), -3) + _hand(60, 900, 4.0, SKIN, -62, 1) + f'<circle cx="540" cy="700" r="980" fill="url(#lamp)" opacity=".5"/>'
        return doc(cam(cool(body, .2), 1.12 + .32 * m, 420 + 160 * m, 860 - 380 * m, dy=40 * m), "happiness")
    k = ramp(t, t_and, b)
    body = (kitchen(t, .5 + .5 * k) + rig(OWEN, 560, 800, 2.1, t, expr=[(0, "calm"), (t_and + .5, "hopeful"), (b - .3, "calm")], words=WORDS, seed="owen", light=1, gaze_y=.85, tilt=[(0, 0), (t_and + .5, 5)], pose="down", rest="down") + table_top(1130)
            + sheet(560, 1130, 640, art(1, 1), -2 + math.sin(t * 1.4)) + _hand(226, 1160, 2.7, SKIN, -70, 1) + _hand(888, 1150, 2.7, SKIN, 70, -1) + f'<circle cx="560" cy="900" r="640" fill="url(#lamp)" opacity="{.5 * k:.2f}"/>')
    return doc(cool(cam(body, 1.05 + .2 * k, 560, 760), .35 * (1 - k)), "happiness")


def s_date(t):
    """Then he sees the date. Two years ago."""
    a, b = seg(6)
    t_date, t_two = at("the date."), at("Two years")
    lift = ease((t - t_date + .35) / .45)                          # his thumb was covering it
    body = defs() + f'<rect x="-900" y="-900" width="3000" height="3800" fill="#5c4231"/>' + sheet(180, 560, 1500, art(1, 1), -3, extra='<rect x="-320" y="200" width="640" height="118" fill="#fffaf3"/>' + art(1, 1))
    wx, wy = 600, 1186
    body += (f'<g transform="rotate(-3 {wx} {wy})">' + f'<text x="{wx}" y="{wy}" text-anchor="middle" font-family="Nunito" font-weight="800" font-style="italic" font-size="104" fill="{INK}">Owen, 2024</text>'
             f'<path d="M{wx - 210},{wy + 26} q200,16 {430 * ramp(t, t_two, t_two + .4):.0f},-4" stroke="{P["accent"]}" stroke-width="10" fill="none" stroke-linecap="round" opacity="{ramp(t, t_two - .05, t_two + .05):.2f}"/></g>')
    hx, hy = 700 + 620 * lift, 1190 + 420 * lift
    body += _taper((hx + 560, hy + 620), (hx + 90, hy + 100), 250, 150, OWEN["shirt"]) + _hand(hx, hy, 5.2, SKIN, 128, -1)
    k = ramp(t, t_two, b + .4)
    return doc(cool(cam(body, 1.0 + .3 * ramp(t, t_date - .2, b + .3), 640, 1080), .15 + .5 * k), "loneliness" if k > .4 else None)


def ball(x, y, r) -> str:
    """Crumpled paper."""
    return (f'<ellipse cx="{x}" cy="{y + r * .86}" rx="{r}" ry="{r * .2}" fill="{INK}" opacity=".2"/><path d="M{x - r},{y} L{x - r * .6},{y - r * .7} L{x},{y - r * .92} L{x + r * .7},{y - r * .6} L{x + r},{y + r * .1} L{x + r * .6},{y + r * .8} L{x - r * .3},{y + r * .9} L{x - r * .9},{y + r * .5} Z" fill="#f5ebdd"/>'
            f'<path d="M{x - r * .6},{y - r * .7} L{x - r * .1},{y - r * .1} L{x + r * .7},{y - r * .6} M{x - r * .1},{y - r * .1} L{x - r * .3},{y + r * .9} M{x - r * .1},{y - r * .1} L{x + r},{y + r * .1}" stroke="#b7a999" stroke-width="{r * .07:.1f}" fill="none"/>')


def s_quit(t):
    """He never decided to quit. He just stopped letting himself be bad at it."""
    a, b = seg(7)
    t_just, t_bad = at("He just"), at("be bad at it.")
    p = sheet(560, 1250, 560, art(1, 1), -4, .52)
    body = (kitchen(t, .45) + tangle(520, 215, .92, .8 - .25 * ramp(t, t_bad, b), t) + rig(OWEN, 560, 830, 2.25, t, expr=[(0, "calm"), (a + .3, "sad"), (t_bad + .4, "thinking")], words=WORDS, seed="owen", light=1, look=[(0, 0), (t_just, -.5), (t_bad, 0)], gaze_y=[(0, 0), (a + .5, .5), (t_bad + .3, .9)], tilt=[(0, 0), (t_just, -4)], pose="down", rest="down")
            + table_top(1160) + p + "".join(scaled(ball(x, y, r), x, y, pop(t, t_just + .2 + i * .22, .3)) for i, (x, y, r) in enumerate(((130, 1230, 78), (950, 1210, 70), (850, 1330, 84), (240, 1350, 66), (990, 1345, 60)))))
    return doc(cool(cam(body, 1.02 + .2 * ramp(t, a, b + .4), 560, 660), .62 - .15 * ramp(t, t_bad, b + .3)), "loneliness")


def s_again(t):
    """So he sits down at the kitchen table. Same window. He doesn't fix a thing. And his head goes quiet."""
    a, b = seg(8)
    t_same, t_fix, t_and = at("Same window."), at("He doesn't fix"), at("And his head", a)
    if t < t_same - .1:                                            # he turns the lamp on
        on = ramp(t, a + .5, a + .75)
        body = table_shot(t, [(0, "calm"), (a + .8, "hopeful")], sheet(560, 1235, 620, "", 0, .52), None, brush=False, on=on, y=790 + 90 * (1 - ramp(t, a - .2, a + .6)), knot=.6, gaze=[(0, -.5), (a + .9, .8)])
        return doc(cool(cam(body, 1.02, 540, 760), .65 * (1 - on)))
    if t < t_fix - .1:
        body = wall(t) + kitchen_window(110, 300, 860, 880, t) + plant(930, 1210, t, 1.7) + f'<rect x="-200" y="1330" width="1500" height="900" fill="#6b4630"/><rect x="-200" y="1310" width="1500" height="30" fill="#a8744a"/>'
        return doc(cam(body, 1.06 + .06 * ramp(t, t_same, t_fix), 470, 760))
    if t < t_and - .1:
        pr = .3 + .7 * min(1, (t - t_fix) / (t_and - .2 - t_fix))
        return doc(cam(paper_close(t, pr), 1.02 + .05 * ramp(t, t_fix, t_and), 540, 720), "happiness")
    k = .7 * (1 - ramp(t, t_and - .1, t_and + 1.0))
    body = table_shot(t, [(0, "calm"), (t_and + .7, "happy")], sheet(560, 1235, 620, art(1, 1), 0, .52), (640 + 40 * math.sin(t * 2.2), 1215 + 10 * math.cos(t * 3)), knot=k, y=790, gaze=.9, tilt=[(0, 0), (t_and + .5, 5)])
    return doc(cam(body, 1.06 + .2 * ramp(t, t_and, b + .3), 560, 640), "happiness")


def s_you(t):
    """What did you love, before you tried to be good at it?"""
    a, b = seg(9)
    yb = 1000
    k = ramp(t, a - .3, a + .5)
    roll = ease((t - a - .3) / .9)
    body = (kitchen(t) + f'<rect x="395" y="620" width="290" height="420" rx="40" fill="#765640"/><rect x="431" y="660" width="218" height="60" rx="20" fill="#5c4231"/><rect x="431" y="760" width="218" height="60" rx="20" fill="#5c4231"/><rect x="431" y="860" width="218" height="60" rx="20" fill="#5c4231"/>'
            + table_top(yb) + paint_box(190, yb + 120, 1.25) + glass(930, yb + 130, 1.3) + sheet(540, 1230, 760, "", 0, .56)
            + f'<g transform="translate({330 + 130 * roll:.0f},{1130 + 90 * roll:.0f}) rotate({-62 + 14 * roll:.1f})">' + brush_svg(.7, "#c96f65") + "</g>" + f'<circle cx="540" cy="1100" r="640" fill="url(#lamp)" opacity="{.45 * k:.2f}"/>')
    return doc(cam(body, 1.0 + .16 * ramp(t, a - .3, b + .4), 540, 1000), "happiness")



def s_bad(t):
    """Subscribe. Then go be bad at it again. (added 2026-12-28; ends on the same close-up the Short opens with, so it loops)"""
    a, b = seg(10)
    pr = .02 + .93 * min(1, max(0, (t - a + .2) / (END - a - .1)))
    return doc(cam(paper_close(t, pr, 1.3), 1.16 - .08 * ramp(t, a, END), 540, 720), "happiness")


SCENES = {"hook": (s_hook, 0), "nobody": (s_nobody, 1), "friend": (s_friend, 2), "class": (s_class, 3), "fixing": (s_fixing, 4), "find": (s_find, 5), "date": (s_date, 6), "quit": (s_quit, 7), "again": (s_again, 8), "you": (s_you, 9), "bad": (s_bad, 10)}
ORDER = list(SCENES)


def window_of(name):
    i = ORDER.index(name)
    a = 0.0 if i == 0 else SEGS[SCENES[name][1]]["start"] - 0.3
    b = END if i == len(ORDER) - 1 else SEGS[SCENES[ORDER[i + 1]][1]]["start"] - 0.3
    return max(0.0, a - 0.5), b + 0.8


def _render(name):
    render_animation(SCENES[name][0], *window_of(name), DST / f"{name}.png", clear_band=True)
    return name


def build(names=None, workers=4):
    DST.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(workers) as ex:
        for n in ex.map(_render, names or ORDER):
            print("rendered", n, flush=True)


def main():
    import stories.owen_dogs_short as base                         # same contact-sheet and directive tools, this project's data
    base.PRJ, base.SCENES, base.ORDER, base.SEGS = PRJ, SCENES, ORDER, SEGS
    cmd = sys.argv[1:2]
    if cmd == ["stills"]:
        print(base.stills(sys.argv[3:] or None, per=7, cw=220, out=sys.argv[2]))
    elif cmd == ["directives"]:
        print(base.directives())
    else:
        build(sys.argv[1:] or None)


if __name__ == "__main__":
    main()
