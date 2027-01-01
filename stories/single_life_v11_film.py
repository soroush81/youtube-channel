"""The whole long video "Why You Feel Relieved When a Good Date Ends" (script v011), moving.

Owner, 2027-01-01, after storyboard v3: "بساز". Pictures come from stories/single_life_v11.py (the approved board); approved moving shots of the
first film are reused on a new clock (at()). Every function takes t = seconds on the narration clock, so each action sits on its spoken word.

Run:  python3 -B stories/single_life_v11_film.py sheet PREFIX [shot[:t,t,...] ...]
      ANIM_SS=1 python3 -B stories/single_life_v11_film.py film WORKDIR OUT.mp4 [shot ...]     # named shots are drawn again, the rest is kept
"""
from __future__ import annotations

import sys
from math import pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.svg_anim import pop, scaled  # noqa: E402
from stories import single_life_film as F  # noqa: E402
from stories import single_life_motion as M  # noqa: E402
from stories import single_life_v11 as V  # noqa: E402
from stories.single_life_film import CALM, HAPPY, LAUGH, P4, blur, bump, candle, ex, fig, lin, move, ocean, push, restaurant, turn  # noqa: E402
from stories.single_life_motion import HOOK, K, coat, damped  # noqa: E402
from stories.single_life_v11 import (AUNT, GUEST, HOME, INK, JESS, LENA, MAN, P, POLITE, SOFT, STUD, TWO, WED, E, R, S, back, bubble, cam, card, carriage, chair, couch, doc,  # noqa: E402
                                     facade, glow, hall2, home, living, mug, night_street, party, plate, sit, table, txt, walls)

OPEN = ex(7, 7, 1.15, .1, .2)


# ------------------------------------------------------------------------------------------------ helpers
def _hall(warm=True, open_=0.0, coat=True, floor=880):
    return hall2(open_, coat, warm)


M.hall = _hall                                                              # the enormous plant also stands behind the door shots


_WAY = [-1]                                                                 # which way the walker goes: the knees bend that way
_walk0 = F.walk


def _legs(p, x, y, s, feet) -> str:
    """M.legs, but the knees bend the way the person walks (they always bent to the left, so walking right looked like walking backwards)."""
    c, w = p["pants"], _WAY[0]
    o = f'<path d="M{x - 88 * s},{y + 284 * s} H{x + 88 * s} L{x + 82 * s},{y + 372 * s} Q{x},{y + 392 * s} {x - 82 * s},{y + 372 * s} Z" fill="{c}"/>'
    for d, (fx, fy) in zip((-1, 1), feet):
        hx, hy, col = x + d * 46 * s, y + 318 * s, c if d > 0 else M._shade(c, -.12)
        dx, dy = fx - hx, fy - hy
        q = M.math.hypot(dx, dy)
        n = min(q, 419.9 * s)
        a = (215 ** 2 - 205 ** 2) * s * s / (2 * n) + n / 2
        b = M.math.sqrt(max(0, (215 * s) ** 2 - a * a))
        side = min(1, abs(dx - d * 12 * s) / (60 * s))
        b = w * b * side - d * min(9 * s, b * side + 6 * s) * (1 - side)
        kx, ky = hx + dx / q * a + dy / q * b, hy + dy / q * a - dx / q * b
        o += M._taper((hx, hy), (kx, ky), 76 * s, 58 * s, col) + M._taper((kx, ky), (fx, fy), 58 * s, 54 * s, col)
        o += R(fx - 30 * s, fy - 10 * s, 60 * s, 12 * s, M._shade(c, -.2), 5 * s, .55) + M._shoe(fx, fy + 4 * s, s, d, p["shoes"])
    return o


def walk(t, p, x, y, s, e, d, amp=1.0, way=1, **kw) -> str:
    _WAY[0] = way
    try:
        return _walk0(t, p, x, y, s, e, d, amp, way, **kw)
    finally:
        _WAY[0] = -1


def s3(t):
    """She steps in to the right: the approved door shot with the knees the right way round."""
    _WAY[0] = 1
    try:
        return M.shot3(t)
    finally:
        _WAY[0] = -1


M.legs, F.walk = _legs, walk


def at(f, *keys):
    """An approved shot of the first film on the new clock: (new time, old time) pairs."""
    def g(t):
        for (a, u), (b, v) in zip(keys, keys[1:]):
            if t < b or b == keys[-1][0]:
                return f(u + (v - u) * (t - a) / (b - a))
    return g


def pp(svg, t, t0, x, y, d=.4):
    k = pop(t, t0, d)
    return scaled(svg, x, y, k) if k else ""


def op(svg, o):
    return f'<g opacity="{o:.3f}">{svg}</g>' if o > .004 else ""


def on(svg):
    """Something worn on the body: drawn by the rig, so it breathes and leans with the person."""
    return lambda h, s: svg


def sway(t, a=1.0, f=.9, p=0.0):
    return a * sin(t * f + p)


# ------------------------------------------------------------------------------------------------ 0:15 the message
def s5(t):
    u = K(t, (15.7, 0), (16.5, 1))
    e = K(t, (15.5, M.REST), (16.0, CALM), (17.2, ex(4, 4, 1, .5)), (18.6, ex(4, 4, 1, .5)), (19.5, ex(7, 3, 1, .25)))
    o = hall2(0, False) + coat(*HOOK, 1) + fig(t, LENA, 640, 420, .95, e, look=[(15, 0), (15.7, .3)], gaze_y=K(t, (15.7, 0), (16.1, .6)), tilt=K(t, (18.6, 0), (19.5, -4)), pose=(-106 - 2 * u, 290, 40 + 66 * (1 - u), 120 + 170 * (1 - u)), held=S.with_phone)
    o += op(glow(690, 520, 260, .3, "gb"), K(t, (15.8, 0), (16, 1)))
    b = f'<g filter="url(#sh)">{R(880, 250, 800, 290, "#fffaf3", 44)}</g>' + E(960, 322, 36, 36, MAN["shirt"]) + txt(1014, 336, "Adam", 46, INK, 900, "start")
    o += pp(b + op(txt(930, 420, "I had a really good time.", 50, INK, 800, "start"), lin(t, 16.4, 16.7)) + op(txt(930, 490, "Dinner again next Friday?", 50, INK, 800, "start"), lin(t, 18.0, 18.3)), t, 16.1, 880, 420)
    return doc(push(o, t, 15, 20.1, 1.0, 1.05, (960, 540), (980, 520)))


def s6(t):
    e = K(t, (20.3, CALM), (20.8, ex(3, 4, .95, .75)), (21.6, ex(3, 4, .95, .75)), (22.5, V.PUZZLED), (23.3, ex(8, -1, .85, 0)))
    o = hall2(0, False) + coat(*HOOK, 1) + fig(t, LENA, 640, 420, .95, e, look=[(20, .3), (21.6, -.5), (22.9, .15)], gaze_y=K(t, (21.4, .5), (21.9, -.3), (23, .2)), tilt=K(t, (21.6, 3), (22.4, -8)), up=K(t, (22.4, 0), (22.9, 9), (23.6, 2)), pose=(-108, 290, 60, 190 + 25 * K(t, (21.5, 0), (22.3, 1))), held=S.with_phone)
    return doc(push(o, t, 20.1, 23.9, 1.42, 1.56, (690, 530), (690, 515)))


def s8(t):
    """One more dinner, and a question lying on the table."""
    o = R(-50, -50, 2020, 1180, "#5c3a33") + R(1130, 110, 430, 380, "#3a2721", 8) + S.city_window(1150, 130, 390, 340, 0, True) + S.picture(200, 180, 260, 190, "#c96f65")
    a, b = 170 * (1 - K(t, (29.6, 0), (30.3, 1))), 170 * (1 - K(t, (29.9, 0), (30.7, 1)))
    o += move(chair(560, 470), -a) + move(chair(1360, 470), b) + table()
    o += op(plate(620, 724), lin(t, 30.7, 31.0)) + op(plate(1310, 724), lin(t, 30.9, 31.2)) + R(940, 616, 40, 110, "#fffaf3", 8)
    o += op(candle(t, 960, 726, 110) + glow(960, 620, 520, .5), K(t, (31.4, 0), (31.8, 1)))
    o += pp(f'<path d="M560,722 L590,590 H690 L716,722 Z" fill="#fffaf3"/><path d="M690,590 L716,722 L740,716 Z" fill="#d9cdb9"/>' + txt(638, 690, "?", 92, "#c96f65"), t, 33.25, 640, 722)
    return doc(push(o, t, 29.6, 35.5, 1.0, 1.16, (960, 540), (860, 580)), "relationships")


# ------------------------------------------------------------------------------------------------ 0:35 her life
def s9(t):
    """What people picture; then the real room comes in from the left."""
    w = K(t, (39.7, 0), (40.5, 1))

    def sad():
        sigh = bump(t, 37.6, 38.6, .7)
        f = sit(LENA, 960, 545, .62, V.SAD, look=sway(t, .1), gaze_y=.7, tilt=-8, nod=12, up=9 * sigh, pose=(-90, 210, 90, 210))
        rain = "".join(f'<path d="M{200 + 53 * i % 440 - .2 * ((97 * i + 700 * t) % 420)},{130 + (97 * i + 700 * t) % 420} l-8,40" stroke="#dbe6ee" stroke-width="5" opacity=".7"/>' for i in range(26))
        rain = f'<clipPath id="rn">{R(190, 130, 460, 430, "#fff")}</clipPath><g clip-path="url(#rn)">{rain}</g>'
        return f'<filter id="gr"><feColorMatrix type="saturate" values=".12"/></filter><g filter="url(#gr)">{cam(living(1, True, False) + rain + couch(960, 540) + f, 1.22, 960, 620)}</g>' + R(-50, -50, 2020, 1180, "#4a5a70", 0, .30)

    def real():
        f = sit(LENA, 960, 545, .62, K(t, (39.6, HAPPY), (40.3, LAUGH)), gaze_y=.2, tilt=6 + sway(t, 2, 3), up=4 * abs(sin(t * 7)) * (t > 40.1), pose=(-40, 130, 40, 130), held=V.S_book)
        return cam(home(1, False, True) + couch(960, 540) + f, 1.22, 960, 620)
    if w <= 0:
        o = sad()
    elif w >= 1:
        o = real()
    else:
        o = sad() + f'<clipPath id="wp">{R(-50, -50, 50 + 1970 * w, 1180, "#fff")}</clipPath><g clip-path="url(#wp)">{real()}</g>' + R(1970 * w - 8, -50, 12, 1180, "#fffaf3", 0, .8)
    return doc(push(o, t, 35.5, 41, 1.0, 1.06), "happiness" if w > .5 else None)


def s10(t):
    """She gives loneliness every chance. The clock runs, nothing comes. (Before the big plant: no plant yet.)"""
    run = K(t, (41.2, 0), (44.8, 1), fn=lambda u: u)
    o = living(1, True, True) + E(1196, 176, 50, 50, P["wood"]) + E(1196, 176, 40, 40, "#fffaf3") + turn(R(1193, 148, 6, 30, INK, 3), 1440 * run, 1196, 176) + turn(R(1193, 156, 7, 22, INK, 3), 120 + 120 * run, 1196, 176) + couch(960, 540)
    sh = bump(t, 44.4, 45.0, .5)
    e = K(t, (42.9, CALM), (43.5, ex(5, 5, 1.1, 0)), (44.3, ex(7, 4, 1.05, .05)), (44.8, ex(5, 6, 1, .5)))
    o += sit(LENA, 960, 545, .62, e, look=[(41, .1), (42.9, .55), (43.5, -.6), (44.1, .6), (44.5, 0)], gaze_y=K(t, (42.9, 0), (43.2, -.5), (44.4, 0)), up=16 * sh, tilt=7 * sh, pose=(-90 - 70 * sh, 215 - 90 * sh, 90 + 70 * sh, 215 - 90 * sh))
    return doc(push(o, t, 41, 45.2, 1.18, 1.34, (1000, 540), (1010, 520)))


def s11(t):
    d = 210 * K(t, (45.2, 0), (47.3, 1), fn=lambda u: u)
    x = 500 + d
    amp = K(t, (47.1, 1), (47.4, 0))
    heave = 8 * abs(sin(d / 30)) * amp
    o = S.hall(True, 1, True) + walk(t, LENA, x, 360, .8, K(t, (45.4, ex(6, -1, .6, .3, .2)), (46.6, HAPPY)), d, amp, look=.6, lean=5 + sway(t, 2, 5), tilt=sway(t, 4, 5), pose=(40, 210, 150, 200))
    o += turn(move(V.big_plant(x + 140, 850, 3.9), 0, -heave), sway(t, 3, 5), x + 140, 850)
    return doc(push(o, t, 45.2, 47.6, 1.1, 1.16, (760, 560), (800, 560)), "happiness")


def s14(t):
    """Wakes up, stretches, has an idea."""
    st = K(t, (53.2, 0), (53.8, 1), (54.6, 1), (55.2, .0))
    e = K(t, (53.3, ex(2, 0, .02, .3)), (53.8, ex(4, 5, .4, .5, .35)), (54.5, CALM), (55.2, ex(5, 6, 1.1, .5, .1)), (55.7, ex(5, 6, 1.1, .95, .25)))
    o = R(-50, -50, 2020, 1180, "#f5ebdd") + '<path d="M1970,-50 L1970,500 L900,1130 L300,1130 Z" fill="#ffe7b0" opacity=".35"/>' + S.city_window(60, 90, 300, 290, .2, False) + R(1480, 700, 250, 30, P["wood_top"], 10) + R(1505, 730, 200, 400, P["wood_dark"]) + S.plant(1600, 702, t, 1.5) + R(260, 380, 1000, 460, "#96745a", 50) + R(330, 450, 860, 220, "#e9e2f2", 80)
    low = 70 * (1 - K(t, (53.2, 0), (53.8, 1)))
    o += fig(t, LENA, 740, 520 + low, .95, e, half_=True, look=[(52, 0), (54.5, .6)], gaze_y=K(t, (54.4, 0), (54.8, -.5)), tilt=K(t, (53, -8), (53.8, 4), (55, 5)), pose=(-120 - 110 * st, 260 - 350 * st, 120 + 110 * st, 260 - 370 * st))
    o += '<path d="M150,800 Q740,720 1370,800 V1130 H150 Z" fill="#83b5d2"/><path d="M150,800 Q740,720 1370,800" stroke="#cfe2ee" stroke-width="18" fill="none"/>'
    o += pp(E(1010, 400, 12, 12, "#fffaf3"), t, 54.9, 1010, 400, .25) + pp(E(1060, 350, 20, 20, "#fffaf3"), t, 55.0, 1060, 350, .25) + pp(card(1110, 70, 420, 315, move(V.V_SEA, 0, 2 * sin(t * 2)), 3, "a"), t, 55.15, 1090, 360)
    return doc(push(o, t, 52.1, 56.3, 1.0, 1.06), "happiness")


def s17(t):
    o = R(-50, -50, 2020, 1180, "#e9d7bf") + "".join(R(-50, 250 + 210 * b, 2020, 18, "#96745a") + "".join(R(20 + 96 * a, 250 + 210 * b - 110 + 10 * (a % 2), 72, 110 - 10 * (a % 2), ("#c96f65", "#e6b75a", "#8ba987", "#83b5d2")[(a + b) % 4], 10) + R(20 + 96 * a, 250 + 210 * b - 72, 72, 36, "#fffaf3") for a in range(21)) for b in range(4))
    wind, go = K(t, (63.2, 0), (63.65, 1), (63.8, 1), (63.95, 0)), bump(t, 63.95, 64.3, .25)
    no = damped(t, 62.05, .6, 2.2, 2.2)
    show = K(t, (64.5, 0), (65.2, 1))

    def held(h, s):
        sc = '<path d="M850,440 Q960,520 1070,440 L1082,500 Q960,590 838,500 Z" fill="#e6b75a"/><path d="M880,520 l-16,190 h70 l10,-170 Z" fill="#d9a441"/>'
        return sc + R(h[1][0] - 42 * s, h[1][1] - 96 * s, 84 * s, 118 * s, "#c96f65", 10) + R(h[1][0] - 42 * s, h[1][1] - 60 * s, 84 * s, 46 * s, "#fffaf3") + txt(h[1][0], h[1][1] - 28 * s, "SOUP", 26 * s, INK) + f'<path d="M{h[0][0] - 40 * s},{h[0][1] - 10 * s} l26,-46 l20,22 l26,-26 l16,50 Z" fill="#ffffff"/>'
    e = K(t, (62.0, ex(5, 2, .8, .2)), (62.4, ex(5, -3, .5, -.25)), (63.2, ex(5, -3, .5, -.25)), (63.65, ex(11, 3, .15, 0, .5)), (63.95, ex(-6, -2, .02, -.2, .3)), (64.5, ex(5, -3, .45, -.2)), (65.3, ex(6, -1, .7, .12)))
    f = fig(t, LENA, 960, 470, 1.35, e, look=no + .3 * show, gaze_y=.5 * show, tilt=-7 + 6 * wind, nod=6 - 16 * wind + 30 * go, up=14 * wind, lean=-3 * wind + 3 * go, pose=(-70 + 40 * go, 60 - 90 * go, 90, 190 - 70 * show), held=held)
    return doc(push(blur(o), t, 60.9, 65.8, 1.05, 1.1) + push(f, t, 60.9, 65.8, 1.0, 1.05))


def s18(t):
    """She unlocks the door; the room she likes is behind it."""
    a = 1 - K(t, (67.75, 0), (68.9, 1)) * .97
    o = cam(home() + couch(960, 540), 1.12, 960, 560) + R(386, 60, 1154, 1100, "#2a211f", 0, .75 * (1 - K(t, (67.75, 0), (68.9, 1))))
    leaf = R(0, 0, 1154, 1100, "#4f86a8") + R(90, 90, 974, 360, "#457896", 20) + R(90, 540, 974, 600, "#457896", 20) + E(1076, 500, 30, 30, "#e6b75a")
    o += f'<g transform="translate(386,60) skewY({10 * (1 - a):.2f}) scale({a:.3f},1)">{leaf}{R(0, 0, 1154, 1100, "#2a211f", 0, .35)}</g>'
    o += R(-50, -50, 420, 1200, "#3a2c28") + R(1560, -50, 420, 1200, "#3a2c28") + R(-50, -50, 2020, 110, "#3a2c28") + R(360, 50, 26, 1100, P["wood"]) + R(1540, 50, 26, 1100, P["wood"]) + R(360, 44, 1206, 26, P["wood"])
    up = K(t, (67, 6), (69.3, 10)) - 18 * K(t, (69.55, 0), (70.3, 1), fn=M.fall)
    o += back(LENA, 960 + sway(t, 3), 560 - up, 1.25, up) + op(glow(960, 420, 700, .25), 1 - a)
    return doc(push(o, t, 65.8, 71.5, 1.0, 1.1, (960, 540), (960, 500)), "happiness")


def typed(s, t, a, b):
    return s[:int(round(len(s) * lin(t, a, b)))]


def box(s, t, x=680, y=690):
    n = sum(.27 if c in " ,.'!lit" else .565 for c in s) * 42
    return R(x, y, 480, 90, "#ffffff", 45) + txt(x + 36, y + 60, s, 42, INK, 800, "start") + (R(x + 42 + n, y + 20, 5, 50, "#8271b5") if int(t * 2.4) % 2 == 0 else "")


def s19(t):
    s = typed("That's so kind, but", t, 71.9, 73.3)
    tap = abs(sin(t * 11)) * (71.9 < t < 73.3)
    o = V.phone("Adam", MAN["shirt"], bubble(690, 240, "I had a really|good time.", size=44) + bubble(690, 400, "Dinner again|next Friday?", size=44) + box(s, t), deco=mug(330, 620, t, 1, 1.9), thumb=(960 + 40 * sin(t * 7) * (71.9 < t < 73.3), 900 + 22 * tap))
    return o


# ------------------------------------------------------------------------------------------------ 1:29 the aw
def s23(t):
    k = pop(t, 90.5, .35) or 0
    tug = bump(t, 91.3, 91.75, .25) + bump(t, 92.0, 92.5, .25)
    e = K(t, (89.8, ex(5, 1, .95, .1)), (90.6, ex(9, 3, 1.15, -.05)), (91.6, ex(4, -3, .75, -.2)), (92.9, ex(8, 0, .85, -.2)))
    st = lambda h, s: scaled(S.sticker(1010 + 22 * tug, 726 - 6 * tug, 1.55 * (1 + .05 * bump(t, 93.1, 93.7, .3)), -6 - 9 * tug), 1010, 726, k) if k else ""  # noqa: E731
    rch = K(t, (90.8, 0), (91.2, 1), (92.9, 1), (93.6, 0))
    f = fig(t, LENA, 960, 470, 1.35, e, nod=10 * K(t, (90.4, 0), (90.9, 1)), gaze_y=.9 * K(t, (90.4, 0), (90.7, 1)), look=[(89, -.2), (90.5, .2)], tilt=-4, up=6 * bump(t, 90.5, 90.8, .2), pose=(-108, 280, 108 - 18 * rch + 26 * tug, 290 - 100 * rch - 8 * tug), held=st)
    return doc(blur(cam(S.wedding(), 1.12, 960, 480)) + push(f, t, 89.6, 94.2, 1.0, 1.08, (960, 540), (970, 560)))


def s24(t):
    o = V.b24(t)
    return zoom(o, lin(t, 94.2, 100.3, 1.0, 1.16), 1000, 500)


def zoom(svg, k, cx, cy):
    """Camera move on a finished board picture (everything between the outer svg tags)."""
    i, j = svg.index(">", svg.index("<svg")) + 1, svg.rindex("</svg>")
    return svg[:i] + R(0, 0, 1920, 1080, "#22304a") + f'<g transform="translate(960,540) scale({k:.4f}) translate({-(960 + (cx - 960) * (1 - 1 / k))},{-(540 + (cy - 540) * (1 - 1 / k))})">' + svg[i:j] + "</g>" + svg[j:]


def s25(t):
    o = blur(cam(S.wedding(), 1.2, 960, 480))
    dn = K(t, (106.5, 0), (107.3, 1))
    e = K(t, (101, ex(6, 0, .9, -.1)), (103.3, V.THINK), (104.8, ex(4, 3, .95, .4)), (105.9, ex(4, 4, .9, .6)), (106.9, ex(8, 1, 1, .05)))
    o += fig(t, LENA, 740, 530, 1.1, e, look=[(100, -.2), (101.4, .7), (106.7, .1)], gaze_y=K(t, (101.4, .1), (101.9, -.5), (106.6, -.5), (107.1, .5)), tilt=K(t, (101, 0), (102, -7), (106.6, -7), (107.4, 4)), nod=3 * bump(t, 103.5, 103.9, .3), half_=True, pose=(-60, 230, 40 + 8 * dn, 14 + 130 * dn + 5 * sin(t * 2.3)), held=on(S.sticker(745, 745, 1.2)))
    o += R(200, 830, 1560, 300, "#fffaf3", 14) + V.cake(1290, 835)
    face = lambda e_, tl: R(0, 0, 400, 300, "#7a4d40") + f'<g transform="translate(200,190) scale(1.05)">{fig(t, MAN, 0, 0, 1, e_, half_=True, tilt=tl, look=-.3)}</g>'  # noqa: E731
    y = 3 * sin(t * 1.6)
    o += pp(card(1010, 100 + y, 300, 225, face(V.KIND, -4), -3, "k1"), t, 104.3, 1160, 210) + pp(card(1420, 130 - y, 300, 225, face(LAUGH, 7 + sway(t, 3, 9)), 3, "k2"), t, 105.45, 1570, 240)
    return doc(push(o, t, 100.3, 108.9, 1.0, 1.08, (960, 540), (1000, 520)), "happiness")


def s26(t):
    s = typed("Friday sounds great!", t, 110.0, 111.4) if t < 111.75 else ""
    go = 110 < t < 111.4
    d = R(-50, -50, 2020, 1180, "#fbf3e6") + E(330, 720, 210, 210, "#ffffff") + E(330, 720, 150, 150, "#f1e5d3") + '<path d="M270,770 L330,640 L400,770 Z" fill="#fffaf3"/><path d="M262,770 h146 v24 h-146 Z" fill="#e9b8a8"/>' + "".join(E(x, y, 16, 16, c) for x, y, c in ((1560, 300, "#c96f65"), (1620, 340, "#8271b5"), (1580, 380, "#e6b75a")))
    press = bump(t, 111.6, 111.8, .2)
    up = 900 * (1 - K(t, (108.7, 0), (109.7, 1)))
    inner = bubble(690, 240, "Dinner again|next Friday?", size=44) + pp(bubble(760, 420, "Friday sounds|great!", True, 46), t, 111.75, 1150, 560, .35) + box(s, t)
    ph = S.handset(S.head_row("Adam", MAN["shirt"]) + inner, thumb=(960 + 40 * sin(t * 7) * go + 120 * press, 900 + 22 * abs(sin(t * 11)) * go - 120 * press))
    return doc(cam(d + move(ph, 0, up), lin(t, 108.9, 113.2, 1.04, 1.1), 960, 560))


# ------------------------------------------------------------------------------------------------ 1:53 dinner two
def pizza(a):
    """Seen at a low angle; a = how far it has been turned (degrees). The olive half starts on her side."""
    from math import cos, radians
    o = E(955, 716, 196, 20, "#c9a27e") + E(955, 704, 180, 36, "#d9a05a") + E(955, 700, 158, 29, "#f0c46c")
    q = [(r, b, 0) for r, b in ((120, 10), (125, 60), (70, 35), (120, 110), (118, 165), (75, 130), (122, 215), (75, 230), (120, 265), (122, 320), (70, 310))] + [(r, b, 1) for r, b in ((100, 120), (55, 165), (100, 190), (105, 240), (40, 205), (130, 145))]
    for r, b, ol in sorted(q, key=lambda v: sin(radians(v[1] + a))):
        x, y = 955 + r * cos(radians(b + a)), 700 + .18 * r * sin(radians(b + a))
        o += E(x, y - 2, 12, 7, "#4d5b34") + E(x, y - 3, 4, 2.5, "#f0c46c") if ol else E(x, y, 20, 7, "#c96f65")
    return o


def s27(t):
    a = 180 * K(t, (115.1, 0), (116.5, 1))
    g = bump(t, 114.9, 116.5, .5)
    le = K(t, (113.6, HAPPY), (114.9, CALM), (115.4, ex(5, 6, 1.1, .3)), (116.7, ex(5, 7, 1.15, .8, .15)))
    return V.duo(t, le, K(t, (113.8, HAPPY), (115, V.KIND), (116.8, ex(4, 4, .9, .85))), dict(tilt=K(t, (115, 0), (116.8, 7)), look=[(113, .75), (115, .6), (116.8, .8)], gaze_y=K(t, (114.9, 0), (115.3, .6), (116.5, .6), (116.9, 0))), dict(pose=(-66 - 105 * g, 190 - 26 * g + 8 * sin(t * 6) * g, 60, 190), look=-.7, gaze_y=.4 * g),
                 plate(520, 724, .8) + plate(1400, 724, .8) + pizza(a), lin(t, 113.2, 117.6, 1.2, 1.36), (960, 560), cn=0)


def s28(t):
    q = bump(t, 118.0, 120.6, .5)
    b = 7 * abs(sin(t * 8)) * q
    n = K(t, (119.5, 0), (120.0, 1))
    bg = "".join(fig(t, p, x, 340 - 8 * bump(t, 119.7, 120, .2), .5, K(t, (119.4, CALM), (119.9, ex(8, 7, 1.15, .05, .2)), (120.8, ex(6, 6, 1, .7))), half_=True, look=lk * (1 - n) + (.5 if x < 950 else -.5) * n * -1, gaze_y=.5 * n) for p, x, lk in ((GUEST[2], 880, .7), (V.GUEST[3], 1030, -.7))) + R(790, 470, 330, 16, "#a87a58", 6) + R(820, 486, 270, 330, "#5c4231") + R(-50, -50, 2020, 1180, "#5c3a33", 0, .22)
    return V.duo(t, K(t, (117.7, HAPPY), (118.2, LAUGH)), K(t, (117.6, HAPPY), (118.0, LAUGH)), dict(tilt=12 * q + sway(t, 2, 8), lean=-7 * q, up=8 + b, pose=(-60, 190, 66 - 46 * q, 190 - 130 * q)), dict(tilt=-10 * q - sway(t, 2, 8), lean=7 * q, up=8 + b, pose=(-66 - 84 * q, 190 - 70 * q, 60, 190)), plate(560, 724) + plate(1390, 724), lin(t, 117.6, 121, 1.0, 1.06), (960, 530), bg)


def s29(t):
    rows = ""
    for i, (q, a) in enumerate((("kind", 121.6), ("funny", 122.3), ("no olives", 123.0))):
        c = lin(t, a, a + .25)
        rows += op(R(1240, 300 + 90 * i, 46, 46, "#8ba987", 10) + f'<path d="M1250,{322 + 90 * i} l10,12 l18,-24" stroke="#fffaf3" stroke-width="7" fill="none" stroke-dasharray="60" stroke-dashoffset="{60 - 60 * c:.1f}"/>' + txt(1310, 340 + 90 * i, q, 44, INK, 800, "start"), lin(t, a - .15, a))
    dots = "." * (1 + int((t - 123.7) * 2.5) % 3) if t < 125.0 else "?"
    rows += op(R(1240, 570, 46, 46, "#eadbc4", 10) + txt(1310, 610, "problem: " + dots, 44, "#a39486", 800, "start"), lin(t, 123.5, 123.7))
    sl = 700 * (1 - K(t, (121.0, 0), (121.5, 1)))
    sheet_ = move(f'<g filter="url(#sh)" transform="rotate(3 1400 440)">{R(1190, 170, 480, 560, "#fffaf3", 18)}{txt(1430, 250, "Adam", 54, INK)}{rows}</g>', sl)
    e = K(t, (121.4, ex(9, -1, .62, .2)), (123.6, ex(9, -1, .62, .2)), (124.6, ex(9, 2, .95, 0)), (125.2, ex(8, 5, 1.05, .15)))
    o = push(blur(restaurant(t, 1500)), t, 121, 125.8, 1, 1.05) + fig(t, LENA, 620, 470, 1.35, e, look=.8, gaze_y=K(t, (121.5, -.3), (123.6, .25)), tilt=K(t, (121, -6), (123.5, -6), (124.8, 5)), lean=K(t, (121, 3), (124.6, 3), (125.2, -1)), pose=(-60, 230, 30, 40 + 6 * sin(t * 3)))
    return doc(o + sheet_, "relationships")


def s30(t):
    """Two-shot, then Adam, then both again while she thinks."""
    k, c = (lin(t, 125.8, 130.4, 1.1, 1.2), (960, 540)) if t < 130.4 else (lin(t, 130.4, 132.4, 1.85, 1.95), (1210, 500)) if t < 132.4 else (lin(t, 132.4, 134.2, 1.9, 2.0), (710, 500))
    le = K(t, (126, CALM), (128.5, ex(4, 4, 1, .5)), (132.9, ex(5, 5, 1.05, .2)), (133.7, ex(4, 6, 1.1, .7)))
    me = K(t, (126.5, CALM), (127.6, ex(5, 5, 1, .6)))
    g = P4(t, (127.9, (-66, 190, 60, 190)), (128.5, (-130, 120, 60, 186)), (129.4, (-110, 150, 60, 186)), (130.6, (-170, 90, 70, 180)), (131.6, (-120, 130, 60, 186)), (132.6, (-165, 100, 60, 186)), (133.6, (-90, 180, 60, 190)))
    return V.duo(t, le, me, dict(tilt=K(t, (128, 0), (133, -5)), look=[(125, .6), (127.4, .75), (132.9, .2)], gaze_y=K(t, (126, .5), (127.3, 0), (132.8, 0), (133.3, -.5)), pose=P4(t, (126, (-60, 190, 66, 190)), (132.6, (-60, 190, 66, 190)), (133.3, (-60, 190, 40, 30)))), dict(lean=-6, tilt=K(t, (127, 0), (128.5, -5), (131.5, 3)), pose=g, talk=(128.4, 133.6)), V.dessert(560) + V.dessert(1390), k, c)


POPS = (136.5, 137.4, 139.8, 140.9, 142.6, 144.1)


def s31(t):
    o = blur(restaurant(t, 1410)) + R(-50, -50, 2020, 1180, "#3a2721", 0, .25) + glow(960, 480, 760, .55)
    for i, ((x, y, v, r), a) in enumerate(zip(V.SAT, POPS)):
        o += pp(card(x, y + 4 * sin(t * 1.4 + i), 320, 240, v(), r, f"s{i}"), t, a, x + 160, y + 120)
    g = P4(t, (134.5, (-60, 190, 66, 190)), (135.6, (-60, 190, 150, 60)), (136.5, (-215, 20, 120, 90)), (137.5, (-215, 80, 90, 120)), (138.7, (-150, 60, 90, 130)), (139.9, (-205, -20, 70, 150)), (140.9, (-90, 160, 205, -10)), (142.4, (-60, 180, 150, 60)), (142.9, (-60, 180, 215, 10)), (143.6, (-120, 90, 170, 60)), (144.5, (-215, 10, 215, -10)))
    e = K(t, (134.3, ex(4, 5, 1.05, .6)), (135.1, HAPPY), (137.4, ex(4, 6, 1.05, .9, .3)), (138.6, SOFT), (139.9, LAUGH), (141.1, HAPPY), (142.8, SOFT), (144.5, LAUGH))
    o += fig(t, LENA, 960, 520, 1.25, e, half_=True, tilt=K(t, (134.5, -4), (136.5, 4), (138.5, -5), (141, 4), (143, -3), (144.5, 6)), look=[(134, .1), (136.3, -.6), (138.3, -.1), (139.7, -.5), (140.9, .6), (143.9, .6), (144.7, 0)], pose=g) + table(330, 1260, 860) + V.dessert2(620) + V.dessert2(1330)
    return doc(push(o, t, 134.2, 145.1, 1.0, 1.05), "happiness")


def s32(t):
    a = 24 * K(t, (147.45, 0), (147.7, 1), (147.95, 1), (148.5, 0), fn=M.ease_io) + damped(t, 148.5, 7, 2, 3)
    w = K(t, (145.3, 0), (145.8, 1), (147.0, 1), (147.4, 0))
    g = (-150 - 40 * sin(t * 5.5) * w, 80 - 60 * w * abs(sin(t * 4)), 150 + 40 * sin(t * 5 + 1) * w, 70 - 50 * w * abs(sin(t * 4.4 + 1)))
    hit = K(t, (147.2, 0), (147.5, 1), (148.1, 1), (148.7, 0))
    pose = (g[0] + (-170 - g[0]) * hit, g[1] + (60 - g[1]) * hit, g[2] + (215 - g[2]) * hit, g[3] + (165 - g[3]) * hit)
    le = K(t, (145.2, LAUGH), (147.35, HAPPY), (147.6, ex(9, 9, 1.3, .2, .5)), (148.5, ex(9, 9, 1.2, .3, .3)), (149.0, LAUGH))
    return V.duo(t, le, K(t, (147.5, HAPPY), (147.9, ex(8, 8, 1.2, .4, .4)), (148.8, LAUGH)), dict(look=[(145, .7), (147.5, .6)], gaze_y=.5 * bump(t, 147.5, 148.6, .2), up=12 * bump(t, 147.5, 148.3, .2), pose=pose), dict(pose=(-66 - 84 * hit, 190 - 40 * hit, 60, 190), up=5 * abs(sin(t * 8)) * (t > 148.6)),
                 turn(candle(t, 955, 726, 110), a, 975, 726) + V.dessert(560) + V.dessert(1390), lin(t, 145.1, 149.4, 1.25, 1.42), (930, 580), cn=0)


def s33(t):
    """He means both lines kindly. The second one takes him a moment."""
    me = K(t, (149.6, HAPPY), (151.6, ex(3, 3, .9, .7)), (152.5, ex(6, 1, .9, .3)), (153.4, ex(6, 1, .95, .3)))
    return V.duo(t, CALM, me, dict(pose=(-60, 190, 66, 190)), dict(tilt=K(t, (149.5, 2), (152.4, -5)), look=[(149, -.75), (151.9, -.35), (153.1, -.75)], gaze_y=K(t, (151.9, 0), (152.3, .5), (153, .5), (153.3, 0)), nod=3 * bump(t, 150.9, 151.3, .3), pose=(-66, 196, 60, 190), talk=(150.3, 151.7)), V.dessert(1390), lin(t, 149.4, 153.5, 1.75, 1.95), (1210, 500))


def s33b(t):
    o = R(-50, -50, 2020, 1180, "#4a2f29") + glow(960, 500, 900, .45)
    step = "".join(E(90 + 34 * i, 258 - 5 * i + (7 if i % 2 else 0), 9, 5, "#c9ab7c") for i in range(8) if t > 154.4 + .12 * i)
    vs = (V.v_train(LENA), V.V_SEA + step, V.V_CEREAL, V.V_BED)
    for i, v in enumerate(vs):
        x, y = 430 + 620 * (i % 2), 90 + 400 * (i // 2)
        o += pp(card(x, y, 440, 330, v, (-2, 2, 1, -2)[i], f"n{i}"), t, 153.35 + .18 * i, x + 220, y + 165)
    o += op(f'<circle cx="753" cy="330" r="92" fill="none" stroke="#fffaf3" stroke-width="7" stroke-dasharray="18 14"/>', bump(t, 154.9, 156.6, .5))
    return doc(push(o, t, 153.5, 156.4, 1.0, 1.06, (960, 540), (960, 530)))


def s34(t):
    """Somebody could come. She tries to picture it; the outline never gets a face."""
    gh = K(t, (159.5, 0), (160.1, 1), (161.3, 1), (162.0, 0))
    jig = 3 * sin(t * 6)
    g = f'<g transform="translate({25 + jig},190)">' + f'<g opacity=".38" filter="url(#blur)">{R(1120, 560, 220, 420, "#fffaf3", 90)}{E(1230, 480, 78, 84, "#fffaf3")}</g>' + '<path d="M1120,980 V650 Q1120,580 1180,566 Q1140,520 1152,470 Q1170,392 1230,392 Q1290,392 1308,470 Q1320,520 1280,566 Q1340,580 1340,650 V980" stroke="#fffaf3" stroke-width="8" stroke-dasharray="20 16" fill="none" stroke-linecap="round"/>' + txt(1230, 790, "?", 150, "#fffaf3") + "</g>"
    sh = bump(t, 161.2, 162.6, .6)
    e = K(t, (156.6, V.CALM), (157.3, ex(7, 5, 1.05, .1, .55)), (158.0, ex(7, 5, 1.05, .1, .3)), (159.2, ex(6, 2, .95, .3)), (160.3, ex(8, 0, .8, 0)), (161.6, ex(7, 5, 1, .15)), (162.8, ex(4, 3, 1, .3)))
    f = fig(t, LENA, 665, 770, 1.2, e, half_=True, look=[(156, .2), (158.8, .85), (161.2, .2), (162.6, .7)], tilt=K(t, (158.4, 0), (160, -7), (161.4, 4)), up=14 * sh, pose=(-60 - 60 * sh, 220 - 80 * sh, 60 + 60 * sh, 220 - 80 * sh))
    return doc(push(carriage(t) + move(f, 0, 1.4 * sin(t * 17)) + op(g, gh), t, 156.4, 163.2, 1.0, 1.06, (960, 540), (960, 580)))


def s35(t):
    e = K(t, (163.4, ex(4, 2, .95, .25)), (164.8, SOFT), (166.3, ex(5, 2, .95, .2)), (166.9, ex(8, 8, 1.2, .1, .15)), (167.8, ex(5, 5, 1.05, .35)))
    o = restaurant(t, 1410) + fig(t, LENA, 680, 510, 1.0, e, half_=True, look=[(163, .5), (164.4, -.2), (166.5, .1)], gaze_y=K(t, (163.4, .2), (164.6, -.35), (166.6, -.1)), tilt=K(t, (163.5, 4), (166.2, 4), (167, 0)), up=7 * bump(t, 166.7, 167.4, .4), pose=(-60, 190, 66, 190)) + table() + candle(t, 955, 726, 110)
    return doc(push(o, t, 163.2, 168, 2.0, 2.45, (710, 490), (690, 465)), "relationships")


# ------------------------------------------------------------------------------------------------ 2:53 homesick
def s37(t):
    e = K(t, (173.3, M.FINALLY), (174.0, ex(2, 1, .7, .4)), (175.1, ex(5, 5, 1.05, .35)), (176.0, ex(3, 4, 1, .75)))
    o = hall2(0, False) + coat(*HOOK, 1) + fig(t, LENA, 690, 366, .84, e, look=[(172, 0), (173.9, .9)], tilt=K(t, (173.5, 0), (175.5, 6)), lean=K(t, (174, 0), (176.5, 4)), nod=3 * bump(t, 175.9, 176.2, .3))
    return doc(push(o, t, 172.9, 177.4, 1.3, 1.12, (760, 520), (1080, 560)), "happiness")


def s38(t):
    d = 260 * K(t, (177.4, 0), (179.0, 1))
    amp = K(t, (178.7, 1), (179.05, 0))
    r = K(t, (178.5, 0), (179.5, 1))
    e = K(t, (178.2, SOFT), (179.4, ex(5, 3, 1, .4)), (180.1, M.FINALLY), (181.6, M.FINALLY), (182.1, ex(4, 5, 1, .5)), (182.9, LAUGH))
    o = home() + couch(1060, 540, 760) + walk(t, HOME, 920 - d, 380, .8, e, d, amp, -1, tilt=K(t, (179.3, 0), (180.2, -10), (182.0, -4)), lean=-5 * r, look=[(177, -.7), (181.9, -.1)], up=K(t, (179.3, 4), (179.8, 12)) - 16 * K(t, (179.9, 0), (180.6, 1)), pose=(-106 - 44 * r, 290 - 170 * r + 8 * sin(t * 1.6) * r, 106, 290))
    return doc(push(o, t, 177.4, 183.7, 1.08, 1.3, (960, 560), (740, 560)), "happiness")


# ------------------------------------------------------------------------------------------------ 3:04 the question nobody asks
def s39(t):
    o = R(-50, -50, 2020, 1180, "url(#st_wall)") + R(-50, 860, 2020, 300, "#c9a27e")
    for i, (p, x, s, lk) in enumerate(((AUNT, 230, .9, .8), (WED[0], 560, .9, .7), (GUEST[0], 1380, .92, -.7), (STUD[0], 1690, .9, -.8))):
        a = 183.9 + .22 * i
        side = -1 if x < 960 else 1
        go = 620 * (1 - K(t, (a, 0), (a + .9, 1)))
        o += walk(t, p, x + side * go, 1080 - 660 * s, s, K(t, (186.6, CALM), (187.0 + .1 * i, ex(6, 5, 1, .5, .1))), 620 - go, min(1, go / 60), -side, look=lk, lean=-side * 4 * K(t, (186.6, 0), (187.1, 1)), talk=(186.9 + .08 * i, 188.1), words=None)
    for i, (x, y) in enumerate(((70, 150), (420, 40), (1060, 60), (1400, 170))):
        o += pp(f'<g filter="url(#sh)">{R(x, y, 468, 117, "#fffaf3", 45)}</g>' + txt(x + 234, y + 72, "Are you seeing anyone?", 39, INK), t, 186.9 + .15 * i, x + 234, y + 117, .35)
    sq = K(t, (186.8, 0), (187.6, 1))
    o += fig(t, LENA, 960, 440, .86, K(t, (185, CALM), (186.8, POLITE), (187.7, ex(8, 0, 1, .3))), look=[(184, .2), (185, -.6), (186, .6), (187.1, -.5), (187.7, .5)], up=12 * sq)
    return doc(push(o, t, 183.7, 188.2, 1.0, 1.05))


def s40(t):
    o = R(-50, -50, 2020, 1180, "url(#st_wall)") + R(-50, 860, 2020, 300, "#c9a27e")
    e = K(t, (189.6, ex(4, 0, .9, .1)), (190.7, ex(6, 6, 1.1, .2)), (191.6, ex(4, 5, 1.05, .6)))
    o += fig(t, LENA, 960, 440, .86, e, look=[(188, -.3), (190.6, .5)], gaze_y=K(t, (190.4, .2), (190.8, -.4)), tilt=K(t, (190.5, 0), (191.4, 5)), up=-4 * K(t, (190.6, 0), (191.4, 1)))
    o += op(glow(1340, 300, 420, .5), K(t, (190.4, 0), (191, 1))) + pp(f'<g filter="url(#sh)">{R(1090, 230, 500, 140, "#fff1c4", 54)}</g>' + txt(1340, 318, "Do you want to?", 56, "#b5462a"), t, 190.5, 1120, 360, .5)
    return doc(push(o, t, 188.2, 192.2, 1.25, 1.38, (1090, 560), (1130, 550)))


def s41(t):
    o = R(-50, -50, 2020, 1180, "#f5ebdd")
    for g in range(10):
        cx, cy = 230 + 365 * (g % 5), 270 + 370 * (g // 5)
        a = 192.0 + .2 * g
        b = E(cx, cy + 30, 160, 135, "#e9d7bf") + "".join(V.mini(cx - 88 + 58 * (i % 4) + 28 * (i // 4 % 2), cy - 40 + 62 * (i // 4) - 7 * abs(sin(t * 3 + g + i * 1.7)) * bump(t, 195.3, 198.9, .6), .72, *V.PEOPLE[(g * 7 + i * 3) % 130]) for i in range(11))
        o += pp(b, t, a, cx, cy + 30)
    o += pp(f'<g filter="url(#sh)">{R(640, 390, 640, 110, "#fffaf3", 55)}</g>' + txt(960, 464, "nearly 6,000 single adults", 46, INK), t, 195.2, 960, 445)
    return doc(push(o, t, 192.2, 198.5, 1.0, 1.04, (960, 540), (960, 500)))


def dots():
    import random
    rnd, pts = random.Random(7), []
    while len(pts) < 46:                                                   # a clear tendency with a wide scatter, like r of about -.5; an illustration, not the data
        x = rnd.uniform(370, 1660)
        y = 690 - 400 * (x - 340) / 1320 + rnd.gauss(0, 105)
        if 190 < y < 720 and all(abs(x - a) > 46 or abs(y - b) > 62 for a, b in pts):
            pts.append((x, y))
    return sorted(pts, key=lambda q: q[1])


DOTS = dots()


def s42(t):
    ax = K(t, (198.5, 0), (199.3, 1))
    b = K(t, (203.9, 0), (205.8, 1))
    o = R(-50, -50, 2020, 1180, "#f5ebdd") + f'<path d="M300,800 V{800 - 660 * ax:.0f} M300,800 H{300 + 1400 * ax:.0f}" stroke="{P["wood"]}" stroke-width="9" fill="none" stroke-linecap="round"/>'
    o += f'<path d="M340,720 Q960,560 1660,250" stroke="#e6b75a" stroke-width="60" fill="none" opacity=".35" stroke-linecap="round" pathLength="1" stroke-dasharray="1 2" stroke-dashoffset="{1 - b:.3f}"/>' if b > 0 else ""
    for i, (x, y) in enumerate(DOTS):
        a = 199.2 + 3.2 * (x - 370) / 1290
        hop = 9 * bump(t, 204.0 + 1.8 * (x - 370) / 1290, 204.3 + 1.8 * (x - 370) / 1290, .25)
        o += pp(V.mini(x, y - hop, .74, *V.PEOPLE[i * 3 % 130]), t, a, x, y + 30, .3)
    o += op(txt(330, 866, "wants a partner very much", 42, INK, 800, "start"), lin(t, 198.9, 199.3)) + op(txt(1690, 866, "hardly at all", 42, INK, 800, "end"), lin(t, 201.2, 201.6)) + op(txt(330, 120, "satisfied with being single", 42, INK, 800, "start"), lin(t, 204.3, 204.7))
    return doc(cam(o, lin(t, 198.5, 207.1, 1.0, 1.03), 960, 500))


def s43(t):
    """Lena is fine. The aunt looks, and draws an empty chair next to her."""
    k = K(t, (210.9, 0), (211.8, 1))
    dash = K(t, (211.7, 0), (212.5, 1))
    go = 560 * (1 - K(t, (209.3, 0), (210.4, 1)))
    eat = bump(t, 208.0, 208.8, .4)
    o = cam(S.wedding(), 1.15, 960, 500) + R(-50, -50, 2020, 1180, "#3a2c28", 0, .42 * k) + op(glow(820, 480, 520, .5), k) + op(chair(1130, 430, 1.1, dash=True), dash) + chair(790, 430, 1.1)
    o += fig(t, LENA, 790, 440, 1.0, K(t, (207.9, HAPPY), (208.3, LAUGH), (209, HAPPY)), half_=True, look=[(207, -.4), (211, -.1)], tilt=sway(t, 4, 1.4), pose=(-60, 200, 60 - 40 * eat, 200 - 150 * eat)) + R(400, 760, 1080, 30, "#fffaf3", 12) + R(430, 790, 1020, 340, "#f1e5d3") + plate(790, 758) + op(plate(1130, 758), dash)
    o += op(txt(1130, 590, "?", 120, "#fffaf3"), bump(t, 213.9, 216, .4))
    return doc(push(o + turn(back(AUNT, 1660 + go, 520, 1.35), -4 * K(t, (213.3, 0), (214, 1)), 1660, 1000), t, 207.1, 215.5, 1.0, 1.05, (960, 540), (980, 560)))


# ------------------------------------------------------------------------------------------------ 3:35 two apartments
def flat(t, side):
    wait = side == 0
    c = pop(t, 217.4, .45)
    o = walls(floor=820) + S.picture(840, 190, 240, 170, "#8ba987") + R(470, 200, 250, 620, P["wood"], 6) + R(490, 220, 210, 600, "#c96f65", 4) + E(674, 530, 11, 11, "#e6b75a")
    o += (scaled(couch(1020, 540, 620), 1020, 860, c) if c else "") + op(S.floor_lamp(1390, 870, t > 218.55), lin(t, 218.1, 218.4))
    a = 220.9 if wait else 224.1
    if t > a:
        if wait:
            p = sit(TWO[0], 960, 545, .62, K(t, (221.6, CALM), (222.3, ex(8, 4, 1.1, 0)), (223.2, ex(7, 0, .95, -.1))), look=[(220, .1), (222.1, -.95), (223.5, -.5), (225.0, -.95)], tilt=K(t, (221.8, 0), (222.5, -9)), lean=K(t, (221.8, 0), (222.5, -7)), up=6 * bump(t, 222.2, 223, .4), pose=(-70, 200, 60, 200))
        else:
            p = sit(TWO[1], 1010, 545, .62, K(t, (225, SOFT), (225.8, HAPPY)), look=sway(t, .15, 2), gaze_y=.5, tilt=4, pose=(-34, 130, 34, 130), held=V.S_book)
        o += op(p, lin(t, a, a + .5))
    dim = .38 * (bump(t, 223.6, 300, .4) if wait else bump(t, 220.3, 223.7, .4))
    return F.half(cam(o, lin(t, 215.5, 226.3, 1.03, 1.1), 950, 560, dx=-480 if wait else 480), 960 * side, f"t{'pq'[side]}") + R(960 * side, 0, 960, 1080, "#3a2c28", 0, dim)


def s44(t):
    return doc(flat(t, 0) + flat(t, 1) + R(953, 0, 14, 1080, "#fffaf3"))


def s46(t):
    sh = lambda x, a: op(R(x + 120 + 60 * sin(t * 2), 851, 60, 11, "#8a6a4a"), bump(t, a, a + .9, .4))  # noqa: E731
    return doc(push(V.corridor() + sh(430, 227.3) + sh(1160, 228.3), t, 226.3, 229.7, 1.0, 1.1, (960, 540), (960, 560)))


def s47a(t):
    sip = bump(t, 234.3, 235.2, .5)
    e = K(t, (230.3, ex(8, 1, 1, -.05)), (231.7, ex(8, 0, .9, -.1)), (233.1, ex(5, 2, .9, .25)), (236.2, ex(3, 3, .9, .55)))
    o = walls(floor=820) + R(300, 200, 250, 620, P["wood"], 6) + R(320, 220, 210, 600, "#c96f65", 4) + E(504, 530, 11, 11, "#e6b75a") + couch(1020, 540, 760) + S.floor_lamp(1520, 870, True) + sit(TWO[0], 1020, 545, .62, e, look=[(229, -.9), (232.2, -.1), (235.6, .1)], tilt=K(t, (231.5, -7), (233, 3)), up=K(t, (230, 6), (232.3, 8), (233.2, -2)), pose=(-34, 140 - 96 * sip, 34, 140 - 96 * sip), held=V.F_mug)
    return doc(push(o, t, 229.7, 237.2, 1.3, 1.55, (900, 590), (960, 590)), "happiness")


def s47b(t):
    o = night_street() + facade(300, 120, 1320, 900, "#6a5a72", 6, 4, ((2, 1), (3, 1), (0, 3), (5, 2), (1, 0))) + R(-50, 1020, 2020, 200, "#4a4450")
    for x, p, e, lk in ((850, TWO[0], ex(5, 2, .9, .3), -.5), (1070, TWO[1], SOFT, .2)):
        o += f'<clipPath id="w{x}">{R(x - 62, 390, 124, 136, "#fff", 6)}</clipPath><g clip-path="url(#w{x})">{fig(t, p, x, 482, .40, e, half_=True, look=lk)}</g>'
    return doc(push(o + glow(960, 455, 360, .5), t, 237.2, 239.5, 2.3, 1.05, (960, 455), (960, 520)))


# ------------------------------------------------------------------------------------------------ 4:00 Jess
def s48(t):
    r = K(t, (239.6, 0), (240.3, 1))
    a = cam(hall2(0, False) + coat(*HOOK, 1) + fig(t, LENA, 700, 366, .84, K(t, (240, CALM), (241.2, ex(5, 4, 1, .5)), (242.6, ex(5, 1, 1, .3))), look=.4, pose=(-108, 290, 106 - 22 * r, 290 - 352 * r), held=S.ear(0)), 1.25, 720, 560, dx=-480)
    jo = K(t, (240.4, 0), (240.9, 1))
    b = V.studio(t, K(t, (240.9, CALM), (241.1, ex(7, 7, 1.1, .8, .1))), 1.25, (720, 580), 480, look=-.3, tilt=-6 + 4 * bump(t, 241.7, 242.4, .3), up=5 * bump(t, 241.0, 241.5, .2), talk=(240.9, 242.6))
    return doc(F.half(a, 0, "ja") + F.half(b, 960, "jb") + R(960, 0, 960, 1080, "#3a2c28", 0, .5 * (1 - jo)) + R(953, 0, 14, 1080, "#fffaf3"))


def s49a(t):
    q = K(t, (244.5, 0), (246.1, 1), fn=M.ease_io)
    e = K(t, (243.3, ex(3, 4, .95, .55)), (244.3, ex(4, 2, .9, .3)), (245.4, ex(7, 0, .5, .05)))
    o = hall2(0, False) + coat(*HOOK, 1) + fig(t, LENA, 920, 390, .78, e, look=[(243, .3), (244.6, -.2)], gaze_y=.3 * q, feet=[(850, 950), (1010, 950)], sink=205 * q, nod=4 * q, pose=(-120 - 20 * sin(pi * q), 270 - 40 * sin(pi * q), 84, -62), held=S.ear(0), talk=(243.0, 244.3))
    return doc(push(o, t, 243.1, 246.3, 1.2, 1.3, (900, 560), (900, 620)))


def s49b(t):
    e = K(t, (246.4, ex(6, 0, .6, .05)), (247.3, ex(8, 3, 1, .05)), (248.9, ex(9, 5, 1.1, .1)))
    return doc(V.floor_call(t, e, lin(t, 246.3, 249.3, 1.5, 1.72), (900, 680), look=[(246, .3), (247.3, -.3), (248.9, .1)], gaze_y=K(t, (246.9, .5), (247.4, -.2)), tilt=-4, up=K(t, (247, 8), (248.8, 10), (249.2, 0)), talk=(246.6, 249.0)))


def s50(t):
    e = K(t, (249.5, ex(6, 5, 1.1, .1)), (250.2, ex(4, 3, .9, .5)), (250.7, ex(6, 4, .8, .7)), (253.5, ex(5, 5, .7, .95)))
    return doc(V.studio(t, e, lin(t, 249.3, 254.2, 1.75, 1.98), (720, 470), look=[(249, .2), (250.0, -.4)], tilt=K(t, (249.6, 0), (250.4, 7), (252.9, 3)), nod=3 * bump(t, 253.3, 253.6, .3), up=-3, talk=(250.5, 253.8)), "happiness")


def s51(t):
    """One lit window is not the whole picture."""
    j = K(t, (259.9, 0), (260.5, 1))
    ln = K(t, (260.4, 0), (261.7, 1))
    o = night_street() + facade(60, 330, 620, 700, "#3b4560", 4, 4) + facade(760, 470, 420, 560, "#46415e", 3, 3) + facade(1250, 260, 600, 770, "#3f4a58", 4, 4) + R(-50, 1020, 2020, 200, "#333a4a")
    if ln > 0:
        n = int(44 * ln)
        for i in range(n):
            u = i / 43
            o += E((1 - u) ** 2 * 420 + 2 * u * (1 - u) * 960 + u * u * 1500, (1 - u) ** 2 * 330 + 2 * u * (1 - u) * 60 + u * u * 290, 5 + 2 * sin(t * 5 - i * .6), 5 + 2 * sin(t * 5 - i * .6), "#ffd98f")
    lau = K(t, (261.5, 0), (262, 1))
    for x, y, p, e, lk, l in ((370, 470, LENA, K(t, (256, CALM), (261, SOFT), (261.8, LAUGH)), .5, 1), (1550, 430, JESS, K(t, (261, HAPPY), (261.8, LAUGH)), -.5, j)):
        w = R(x - 142, y - 132, 284, 264, "#765640", 10) + R(x - 128, y - 118, 256, 236, "#31405a", 6)
        w += op(glow(x, y, 360, .7) + f'<clipPath id="v{x}">{R(x - 128, y - 118, 256, 236, "#fff", 6)}</clipPath><g clip-path="url(#v{x})">{R(x - 128, y - 118, 256, 236, "#ffe3ae")}{fig(t, p, x, y + 36, .62, e, half_=True, look=lk, up=5 * abs(sin(t * 7)) * lau, pose=(-108, 290, 84, -62), held=S.ear(0))}</g>', l)
        o += w
    return doc(push(o, t, 254.2, 263.9, 1.0, 1.0) if t > 259.6 else cam(o, K(t, (254.2, 2.5), (256.6, 2.3), (259.6, 1.0)), K(t, (256.6, 420), (259.6, 960)), K(t, (256.6, 480), (259.6, 540))))


# ------------------------------------------------------------------------------------------------ 4:24 the question to borrow
def pencil(x, y, a=18):
    return turn(R(x - 13, y - 420, 26, 380, "#e6b75a", 8) + f'<path d="M{x - 13},{y - 42} h26 l-13,42 Z" fill="{INK}"/>', a, x, y)


def s52(t):
    """A blank page, a title, a frame: room for one day."""
    dy = 900 * (1 - K(t, (263.9, 0), (264.7, 1)))
    w = typed("My Saturday", t, 266.3, 268.2)
    fr = K(t, (268.1, 0), (269.1, 1), fn=lambda u: u)
    inner = (txt(742, 170, w, 84, INK, 900, "start") if w else "") + f'<clipPath id="fr">{R(500, 200, 920 * fr, 620, "#fff")}</clipPath><rect x="530" y="230" width="860" height="560" rx="24" fill="none" stroke="#cdbfa9" stroke-width="7" stroke-dasharray="26 18" clip-path="url(#fr)"/>'
    pg = V.page(inner)
    bg, pg = pg[:pg.index('<g filter')], pg[pg.index('<g filter'):]
    px = K(t, (265.6, 1560), (266.2, 760), (268.2, 1180), (268.4, 540), (269.1, 1390), fn=lambda u: u)
    py = K(t, (265.6, 700), (266.2, 180), (268.1, 180), (268.4, 250), (269.1, 250)) + 9 * sin(t * 19) * (266.2 < t < 268.2)
    return doc(push(bg + mug(230, 560, t, 1, 1.8) + move(pg, 0, dy) + pencil(px, py, 24), t, 263.9, 269.2, 1.0, 1.06, (960, 540), (960, 480)))


def s53(t):
    """An ordinary morning: the suitcase goes back under the bed."""
    q = K(t, (269.9, 0), (270.9, 1))
    o = R(-50, -50, 2020, 1180, "#f5ebdd") + R(-50, 830, 2020, 320, "#c9a27e") + S.city_window(1180, 150, 440, 400, .1, False) + R(190, 470, 860, 360, "#96745a", 40) + R(230, 540, 780, 200, "#e9e2f2", 60)
    o += move(R(560, 800, 330, 180, "#c96f65", 22) + R(690, 774, 70, 34, "#765640", 10) + "".join(R(x, 800, 16, 180, "#9c4f47") for x in (610, 824)), 40 * (1 - q), -46 * q if t > 269.9 else 0)
    bed = '<path d="M150,660 Q600,600 1100,660 V880 H150 Z" fill="#83b5d2"/>' + R(190, 850, 30, 80, "#765640") + R(1020, 850, 30, 80, "#765640")
    o += bed
    a = (t - 269.2) * 25
    o += R(1150, 700, 230, 200, "#765640", 12) + R(1170, 720, 190, 70, "#96745a", 8) + E(1265, 640, 62, 62, "#e6b75a") + E(1265, 640, 48, 48, "#fffaf3") + turn(R(1262, 606, 7, 36, INK, 3), a, 1265, 640) + turn(R(1262, 614, 7, 28, INK, 3), -60 + a / 12, 1265, 640)
    o += f'<path d="M1180,560 L1620,560 L{1480 - 20 * (t - 269):.0f},1100 L{780 - 20 * (t - 269):.0f},1100 Z" fill="#ffe7b0" opacity="{.28 + .04 * sin(t):.3f}"/>'
    o += "".join(E(900 + 90 * i + 14 * sin(t * .7 + i), 1000 - (40 * t + 77 * i) % 420, 5, 5, "#fff7df", .8) for i in range(7))
    return doc(push(o, t, 269.2, 273.6, 1.12, 1.2, (880, 620), (960, 600)))


def s54(t):
    o = R(-50, -50, 2020, 1180, "#e9d7bf")
    ph = R(0, 0, 400, 300, "#c9b093") + R(130, 20, 140, 260, "#2a2f3a", 22) + R(140, 34, 120, 232, "#fffaf3", 14) + op(R(150, 70, 74, 34, "#eadbc4", 14), lin(t, 277.5, 277.6)) + op(R(176, 116, 74, 34, "#8271b5", 14), lin(t, 277.9, 278)) + op(R(150, 162, 60, 34, "#eadbc4", 14), lin(t, 278.5, 278.6))
    steam = "".join(f'<path d="M{170 + 30 * i},130 q{8 * sin(t * 3 + i):.1f},-20 0,-40" stroke="#c9b093" stroke-width="5" fill="none" opacity=".7" stroke-linecap="round"/>' for i in range(3))
    di = R(0, 0, 400, 300, "#96745a") + E(200, 160, 120, 110, "#fffaf3") + E(200, 160, 84, 76, "#f1e5d3") + steam + R(40, 80, 12, 160, "#dfe7e4", 5) + R(346, 80, 12, 160, "#dfe7e4", 5)
    for i, (v, q, a) in enumerate(((V.V_BED, "Where do you wake up?", 275.5), (ph, "Who do you text?", 276.9), (di, "What's for dinner?", 278.3))):
        lift = -14 * bump(t, a, a + 1.4, .4)
        dashed = f'<rect x="{110 + 600 * i}" y="230" width="500" height="375" rx="20" fill="none" stroke="#cdbfa9" stroke-width="9" stroke-dasharray="24 16" stroke-dashoffset="{-45 * (t - 273.6):.1f}"/>'
        o += op(dashed, lin(t, 273.5 + .2 * i, 273.8 + .2 * i) * (t < a + .1)) + pp(move(card(110 + 600 * i, 230, 500, 375, v, (-2, 1.5, -1)[i], f"q{i}"), 0, lift), t, a, 360 + 600 * i, 420) + op(txt(360 + 600 * i, 730, q, 46, INK), lin(t, a, a + .3))
    return doc(push(o, t, 273.6, 279.8, 1.0, 1.03))


def s55(t):
    """The eraser comes in, stops, and goes back down."""
    q = K(t, (279.8, 0), (280.5, 1), (280.9, 1), (281.6, 0))
    doodle = card(560, 260, 340, 255, V.V_CEREAL, -2, "d1") + card(980, 300, 340, 255, V.V_BOOK, 2, "d2") + card(760, 540, 340, 255, V.V_SEA, 1, "d3")
    er = turn(R(1540, 640, 190, 100, "#e9b8a8", 18) + R(1540, 640, 80, 100, "#4f86a8", 18), -12, 1630, 690)
    hand = V._taper((1930, 1180), (1740, 840), 150, 110, "#4f86a8") + V._hand(1700, 770, 3.0, "#c68a5e", -30, 1)
    off = K(t, (281.6, 0), (282.2, 1))
    return doc(V.page(V.sky_strip() + doodle) + move(er, -330 * q, -40 * q) + move(hand, -330 * q + 260 * off, -40 * q + 260 * off))


def s56(t):
    """The same seat twice: someone you like next to you, or nobody, and both are answers."""
    w = K(t, (290.0, 0), (290.7, 1))
    inn = K(t, (284.2, 0), (284.9, 1))
    a, b = K(t, (283.0, CALM), (284.9, HAPPY), (286.2, LAUGH), (288, HAPPY)), K(t, (290.5, CALM), (292.2, SOFT), (293.8, ex(3, 4, .95, .75)))
    bob = 1.4 * sin(t * 17)
    o = carriage(t) + move(fig(t, TWO[1], 665, 770, 1.2, a if t < 290.2 else b, half_=True, look=[(282, .4), (284.3, .75), (288.2, .3), (288.8, .75), (290.4, .7), (291.5, -.1), (292.8, .4)], gaze_y=K(t, (291.5, 0), (292.5, -.25)), tilt=K(t, (284.5, 0), (286.3, 6), (290.2, 6), (291.5, 1)), up=5 * abs(sin(t * 7)) * bump(t, 286, 287, .4), pose=(-60, 220, 60, 220)), 0, bob)
    o += op(move(fig(t, GUEST[0], 1255, 770, 1.2, K(t, (285, HAPPY), (286.2, LAUGH), (287.6, HAPPY)), half_=True, look=-.75, tilt=-6 + sway(t, 2, 2), pose=P4(t, (285.3, (-60, 220, 60, 220)), (286, (-150, 110, 60, 220)), (287.2, (-60, 220, 60, 220))), up=5 * abs(sin(t * 7 + 1)) * bump(t, 286, 287, .4)), 0, bob), inn * (1 - w))
    o += op(move(R(1160, 860, 190, 150, "#c96f65", 26) + '<path d="M1200,864 q55,-90 110,0" stroke="#9c4f47" stroke-width="16" fill="none"/>', 0, bob), w)
    return doc(push(o, t, 282.2, 294.5, 1.0, 1.07, (960, 540), (960, 580)), "happiness")


def s58(t):
    """The aunt leans in to look. The page moves away: it's yours."""
    a = K(t, (295.2, 0), (296.3, 1), (299.1, 1), (300.0, .55))
    pull = K(t, (297.9, 0), (298.6, 1))
    pic = V.v_train(TWO[1]) + op(R(255, 205, 60, 70, "#c96f65", 12), lin(t, 296.9, 297.2))
    pg = V.page(V.sky_strip() + card(620, 260, 680, 510, pic, 0, "yy"), "#c9b093")
    bg, pg = pg[:pg.index('<g filter')], pg[pg.index('<g filter'):]
    hand = V._taper((120, 1180), (360, 900), 170, 120, STUD[0]["shirt"]) + V._hand(410, 850, 3.6, STUD[0]["skin"], 40, -1)
    au = fig(t, AUNT, 1730 + 420 * (1 - a), 470, 1.3, K(t, (297.8, ex(8, -2, .85, -.1)), (298.6, ex(9, 5, 1.1, 0, .1)), (300, ex(5, 3, .9, .2))), look=-.9, gaze_y=.2, tilt=-15 * a, lean=-6 * a, pose=(-90, 250, 90, 270))
    return doc(bg + au + turn(move(pg + hand, -170 * pull, 10 * pull), -3 * pull, 400, 900))


# ------------------------------------------------------------------------------------------------ 5:01 coffee
def s59(t):
    a = K(t, (303.2, 0), (304, 1))
    return V.cafe(t, K(t, (301, CALM), (303.3, ex(6, 1, .95, .15))), K(t, (301, HAPPY), (303.6, V.KIND)), dict(look=[(300, .7), (302.4, .2), (304, .7)], gaze_y=K(t, (302.3, 0), (302.7, .5), (303.8, .5), (304.2, 0)), up=8 * bump(t, 303.3, 304.4, .6)), dict(tilt=-3 * a), lin(t, 300.7, 305.3, 1.0, 1.12), (960, 540))


def s60(t):
    g = P4(t, (305.2, (-60, 196, 60, 196)), (305.8, (-60, 196, 130, 110)), (306.8, (-60, 196, 80, 160)), (307.8, (-60, 196, 120, 90)), (309.2, (-60, 196, 70, 170)), (310.0, (-60, 196, 30, 90)), (312.0, (-60, 196, 30, 84)))
    le = K(t, (305.3, ex(8, 1, 1, .1)), (307.2, ex(6, 1, .95, .15)), (309.5, ex(5, 2, .95, .25)), (310.8, ex(4, 4, 1, .6)))
    me = K(t, (305.6, ex(6, 1, .95, .15)), (307.5, ex(8, -1, .9, -.1)), (311, ex(6, 0, .85, .05)))
    return V.cafe(t, le, me, dict(pose=g, tilt=K(t, (305.5, -3), (309.6, 4)), look=[(305, .7), (309.6, .4), (310.6, .7)], nod=3 * bump(t, 306.1, 306.5, .3), talk=(305.2, 312.2)), dict(gaze_y=K(t, (308, 0), (309, .5), (310.2, 0))), lin(t, 305.3, 312.7, 1.55, 1.85), (760, 500))


def s61(t):
    d = bump(t, 312.9, 314.9, .5)
    me = K(t, (313, ex(6, -1, .8, -.1)), (315.0, ex(6, 0, .85, .05)), (316.1, ex(5, 0, .85, .15)), (316.7, ex(5, 3, .9, .6)), (318.8, ex(5, 2, .85, .5)))
    return V.cafe(t, K(t, (315.5, ex(6, 1, .95, .05)), (318.3, ex(5, 4, 1.05, .25))), me, None, dict(look=[(312, -.3), (315, -.5), (316.9, -.75)], gaze_y=.85 * d, nod=10 * d, tilt=K(t, (315, -2), (317, -6)), up=K(t, (312.8, 0), (314.4, 10), (315.1, -3)), talk=(314.9, 318.9) if t < 315.45 or t > 316.9 else None), lin(t, 312.7, 319.5, 1.7, 1.95), (1190, 510))


def s62(t):
    sip = bump(t, 322.2, 323.0, .5)
    return V.cafe(t, ex(6, -1, .85, 0), K(t, (319.7, ex(5, 2, .85, .4)), (320.5, ex(7, -2, .7, -.12)), (323, ex(5, -1, .8, .1))), dict(gaze_y=.3, look=[(319, .7), (321.6, .5)], tilt=-3, up=K(t, (320, 6), (323, 0)), pose=(-60, 196, 60, 196)), dict(gaze_y=K(t, (319.6, 0), (320.2, .7)), nod=8 * K(t, (319.6, 0), (320.3, 1)), look=[(319, -.7), (320.0, -.1)], lean=2 * sip), lin(t, 319.5, 323.8, 1.15, .98), (960, 540), "loneliness")


# ------------------------------------------------------------------------------------------------ 5:24 the party, and home
def s63(t):
    d = 330 * K(t, (324.6, 0), (326.3, 1), fn=lambda u: u)
    amp = K(t, (326.0, 1), (326.35, 0))
    sip = bump(t, 324.6, 325.4, .5)
    ask = bump(t, 326.9, 328.4, .5)
    o = party(t) + fig(t, LENA, 720, 370, .86, K(t, (326, HAPPY), (327.2, ex(4, 4, 1, .4)), (328.2, ex(3, 4, 1, .7))), look=[(323, -.3), (326.0, .7)], tilt=K(t, (328.2, 0), (328.8, 5)), up=9 * bump(t, 328.7, 329.6, .3), pose=(-108 - 50 * bump(t, 328.7, 329.8, .4), 290 - 80 * bump(t, 328.7, 329.8, .4), 40 - 22 * sip, 150 - 115 * sip), held=S.with_cup, talk=(328.2, 329.9))
    o += walk(t, AUNT, 1540 - d, 400, .82, K(t, (326, HAPPY), (327.1, ex(6, 5, 1.05, .5))), d, amp, -1, look=-.7, lean=-4, pose=(-106 - 44 * ask, 290 - 160 * ask, 108, 290), talk=(327.1, 328.1), words=None)
    return doc(push(o, t, 323.8, 330, 1.0, 1.14, (960, 540), (960, 520)), "happiness")


def s64(t):
    q = K(t, (330.3, 0), (331.5, 1))
    o = party(t, 1.3, (960, 480)) + fig(t, LENA, 650, 540, 1.16, K(t, (331, CALM), (332.9, ex(6, 4, 1, .25))), look=.65, tilt=K(t, (333, 0), (333.6, -3)), pose=(-108, 280, 40, 150), held=S.with_cup)
    o += fig(t, AUNT, 1250, 550, 1.16, K(t, (330.4, ex(5, 4, 1, .4)), (331.5, ex(10, -4, .85, -.15)), (332.4, ex(10, -4, .8, -.15)), (332.6, ex(10, -4, .8, -.1, .35)), (333.5, ex(10, -4, .8, .1, .05))), look=-.7, tilt=-17 * q, nod=6 * q, lean=-3 * q, pose=P4(t, (330.6, (-106, 290, 106, 290)), (331.6, (-235, 120, 20, 74)), (332.6, (-240, 112, 20, 74))))
    o = push(o, t, 330, 334.1, 1.0, 1.06)
    return doc(o + pp(f'<g transform="rotate(-6 1500 300)">{txt(1540, 300, "Aw.", 120, "#c96f65")}</g>', t, 332.5, 1540, 270), "happiness")


def s65(t):
    """It lands. She waits. It slides, and drops off."""
    a = K(t, (334.1, 0), (334.6, 1))
    slip = K(t, (336.2, 0), (336.8, .12), (337.2, .18), (337.45, .3))
    fl = max(0, t - 337.45)
    k = pop(t, 334.1, .3) or 0

    def st(h, s):
        return scaled(S.sticker(1010 + 560 * (1 - a), 726 - 330 * (1 - a) + 60 * slip, 1.5 + .25 * (1 - a), 4 + 60 * slip), 1010, 726, k) if k and fl == 0 else ""
    e = K(t, (334.3, ex(6, 2, 1, .1)), (335.4, ex(5, 3, .95, .05)), (336.5, ex(7, 5, 1.1, 0)), (337.7, ex(6, 7, 1.15, .3)), (338.2, ex(4, 5, .95, .95)))
    f = fig(t, LENA, 960, 470, 1.35, e, nod=K(t, (334.3, 0), (334.9, 8), (338, 3)), gaze_y=K(t, (334.3, 0), (334.7, .9), (338.0, .9), (338.3, .1)), look=[(334, .4), (334.5, .2), (335.5, .15)], tilt=K(t, (335.2, 0), (336.2, 6), (338, 3)), up=K(t, (334.3, 4), (334.7, 8), (337.5, 6), (338.1, -4)), held=st)
    o = blur(party(t, 1.12, (960, 520))) + f
    if fl > 0:
        o += S.sticker(1010 + 200 * fl, 744 + 1500 * fl * fl, 1.5, 22 + 190 * fl)
    return doc(push(o, t, 334.1, 338.6, 1.0, 1.07, (960, 540), (970, 560)), "happiness")


def s67(t):
    """An open seat in the sun. Gulls pass; the seat stays what it is."""
    e = K(t, (339.3, SOFT), (340.4, ex(4, 3, 1, .45)), (342, SOFT), (343.5, ex(3, 2, .95, .5)), (344.6, ex(4, 5, 1, .85)))
    o = R(-50, -50, 2020, 1180, "#d9c3ab") + carriage(t)
    gull = "".join(f'<path d="M{x:.0f},{y:.0f} q18,{-16 - 9 * sin(t * 7 + i):.1f} 34,0 q16,{-16 - 9 * sin(t * 7 + i):.1f} 34,0" stroke="#fffaf3" stroke-width="7" fill="none" stroke-linecap="round"/>' for i, (x, y) in enumerate(((1700 - 150 * (t - 338.6), 230 + 14 * sin(t)), (1850 - 150 * (t - 338.6), 290 + 12 * sin(t + 1)), (2500 - 170 * (t - 338.6), 200 + 12 * sin(t + 2)))))
    o += f'<clipPath id="gl">{R(330, 70, 1260, 450, "#fff", 50)}</clipPath><g clip-path="url(#gl)">{gull}</g>'
    o += move(fig(t, LENA, 665, 770, 1.2, e, half_=True, look=[(338, .2), (339.9, .8), (341.9, .2), (343.0, -.1), (344.4, .4)], gaze_y=K(t, (341.8, 0), (342.5, -.25)), tilt=K(t, (339.8, 0), (341, 4), (344.3, 4), (345.3, -2)), up=K(t, (339, 3), (343, -2)), pose=(-60, 220, 60, 220)), 0, 1.4 * sin(t * 17))
    b = 30 * sin(t * .5)
    o += f'<path d="M{1100 + b},80 L{1500 + b},80 L{1420 + b},1130 L{900 + b},1130 Z" fill="#fff1c4" opacity="{.25 + .05 * sin(t * .9):.3f}"/>'
    return doc(push(o, t, 338.6, 347.5, 1.0, 1.08, (960, 540), (1000, 590)), "happiness")


def s69(t):
    """Lamp, couch, plant: each on its word."""
    lit = t > 352.5
    r = K(t, (351.9, 0), (352.4, 1), (352.9, 1), (353.6, 0))
    o = home(1, True, lit) + couch(960, 540) + fig(t, LENA, 1440, 380, .78, K(t, (352.2, CALM), (353, SOFT), (355.2, ex(3, 4, .9, .9))), look=[(351, .5), (352.9, -.6)], tilt=K(t, (353, 0), (354.5, 4)), pose=(-108, 290, 106 + 64 * r, 290 - 250 * r)) + R(-50, -50, 2020, 1180, "#2a2f45", 0, 0 if lit else .30)
    return doc(cam(o, K(t, (351.8, 1.45), (352.9, 1.4), (353.7, 1.3), (354.4, 1.35), (355.3, 1.55)), K(t, (351.8, 1300), (352.8, 1270), (353.6, 1000), (354.2, 960), (355.3, 620)), K(t, (351.8, 560), (353.6, 600), (355.3, 620))), "happiness")


def s70(t):
    sip = bump(t, 357.0, 357.8, .5)
    e = K(t, (356.4, SOFT), (357.8, ex(3, 2, .6, .5)), (358.5, ex(4, 5, 1, .7)), (359.6, ex(2, 3, .5, .95)))
    o = home() + couch(960, 540) + sit(HOME, 960, 545, .62, e, look=[(355, -.6), (356.6, 0), (358.2, .2)], tilt=K(t, (358, 0), (359.6, 6)), up=K(t, (358.9, 3), (359.3, 9)) - 14 * K(t, (359.4, 0), (360.2, 1)), pose=(-34, 130 - 92 * sip, 34, 130 - 92 * sip), held=V.F_mug)
    return doc(push(o, t, 355.9, 361.4, 1.5, 1.14, (930, 600), (900, 570)), "happiness")


def s71(t):
    dy = 950 * (1 - K(t, (361.4, 0), (362.1, 1)))
    q = lambda x, a: pp(txt(x, 225, "?", 90, "#fffaf3"), t, a, x, 200, .35)  # noqa: E731
    pic = V.v_train(None) + q(105, 365.2) + q(285, 365.55)
    pg = V.page(V.sky_strip() + op(card(620, 250, 680, 510, pic, 0, "em"), lin(t, 363.2, 363.7)))
    bg, pg = pg[:pg.index('<g filter')], pg[pg.index('<g filter'):]
    return doc(push(bg + mug(230, 560, t, 1, 1.8) + move(pg, 0, dy) + pencil(1640 + 3 * sin(t), 820, 18), t, 361.4, 366.6, 1.0, 1.06), "happiness")


def s72(t):
    w = bump(t, 371.0, 372.9, .5)
    send = bump(t, 367.0, 369.9, .6)
    e = K(t, (366.9, SOFT), (368.3, ex(5, 4, .95, .6)), (370.3, ex(3, 5, 1, .8)), (371, HAPPY), (373.2, SOFT))
    o = hall2(0, False) + coat(*HOOK, 1) + fig(t, LENA, 600, 340, .78, e, look=.1, tilt=K(t, (367, 0), (368.6, 6), (370.3, 2), (371.2, 6)), up=5 * w, pose=(-108, 292, 108 - 50 * send + 62 * w + 16 * sin(t * 9) * w, 292 - 170 * send - 420 * w))
    return doc(push(o, t, 366.6, 374, 1.08, 1.0, (900, 540), (960, 540)), "happiness")


END = 374.0
SHOTS = [("1", 0, at(F.s1, (0, 0), (1.9, 1.7), (2.8, 2.4), (3.7, 2.9))), ("2", 3.7, at(F.s2, (3.7, 2.9), (7.5, 6.9))), ("3", 7.5, s3), ("4", 10.3, M.shot4), ("5", 15.0, s5), ("6", 20.1, s6),
         ("7", 23.9, at(F.s5, (23.9, 15.0), (29.6, 20.4))), ("8", 29.6, s8), ("9", 35.5, s9), ("10", 41.0, s10), ("11", 45.2, s11), ("12", 47.6, at(F.s11, (47.6, 48.3), (49.1, 49.9))), ("13", 49.1, at(F.s12, (49.1, 50), (52.1, 53))),
         ("14", 52.1, s14), ("15", 56.3, at(F.s13, (56.3, 54.6), (58.5, 57.6))), ("16", 58.5, at(F.s14, (58.5, 59.5), (60.9, 61.9))), ("17", 60.9, s17), ("18", 65.8, s18), ("19", 71.5, s19),
         ("20", 74.2, at(F.s15, (74.2, 62.2), (76.0, 64.2), (78.3, 66.3), (79.3, 67.3), (80.1, 68.1))), ("21", 80.1, at(F.s16, (80.1, 69.6), (82.2, 70.0), (83.2, 70.95), (83.6, 71.35), (85.1, 72.9))), ("22", 85.1, at(F.s17, (85.1, 73), (87.0, 74.9), (88.3, 75.9), (89.6, 76.4))),
         ("23", 89.6, s23), ("24", 94.2, s24), ("25", 100.3, s25), ("26", 108.9, s26), ("27", 113.2, s27), ("28", 117.6, s28), ("29", 121.0, s29), ("30", 125.8, s30), ("31", 134.2, s31), ("32", 145.1, s32), ("33a", 149.4, s33), ("33b", 153.5, s33b),
         ("34", 156.4, s34), ("35", 163.2, s35), ("36", 168.0, at(M.shot4, (168.0, 9.9), (169.4, 10.45), (171.1, 11.8), (172.9, 13.6))), ("37", 172.9, s37), ("38", 177.4, s38), ("39", 183.7, s39), ("40", 188.2, s40), ("41", 192.2, s41), ("42", 198.5, s42), ("43", 207.1, s43),
         ("44", 215.5, s44), ("46", 226.3, s46), ("47a", 229.7, s47a), ("47b", 237.2, s47b), ("48", 239.5, s48), ("49a", 243.1, s49a), ("49b", 246.3, s49b), ("50", 249.3, s50), ("51", 254.2, s51), ("52", 263.9, s52), ("53", 269.2, s53), ("54", 273.6, s54), ("55", 279.8, s55),
         ("56", 282.2, s56), ("58", 294.5, s58), ("59", 300.7, s59), ("60", 305.3, s60), ("61", 312.7, s61), ("62", 319.5, s62), ("63", 323.8, s63), ("64", 330.0, s64), ("65", 334.1, s65), ("67", 338.6, s67),
         ("68", 347.5, at(M.shot4, (347.5, 9.9), (349.4, 10.45), (350.9, 11.75), (351.8, 12.7))), ("69", 351.8, s69), ("70", 355.9, s70), ("71", 361.4, s71), ("72", 366.6, s72)]


class Shot:
    """f(t) with the board's clock set, so its idle movements run. A class, so the drawing processes can receive it by name."""
    def __init__(self, n):
        self.n = n

    def __call__(self, t):
        V.T = t
        return FN[self.n](t)


FN = {n: f for n, _, f in SHOTS}
F.SHOTS = [(n, a, b, Shot(n)) for (n, a, _), b in zip(SHOTS, [a for _, a, _ in SHOTS[1:]] + [END])]

def _whole_frame_tiles():
    """At 2x, Chromium drew blurred backgrounds tile by tile and sometimes lost one (black bars for one frame). One tile per frame avoids it."""
    from playwright.sync_api import BrowserType, Page
    launch = BrowserType.launch

    def go(self, *a, **kw):
        kw["args"] = [*(kw.get("args") or []), "--default-tile-width=4096", "--default-tile-height=4096", "--force-gpu-mem-available-mb=2048"]
        return launch(self, *a, **kw)
    BrowserType.launch = go
    shot = Page.screenshot

    def sure(self, **kw):
        """Accept a frame only when two drawings in a row are the same."""
        last = shot(self, **kw)
        for _ in range(6):
            new = shot(self, **kw)
            if new == last:
                return new
            last = new
        raise RuntimeError("the frame is drawn differently every time")
    Page.screenshot = sure


_whole_frame_tiles()

if __name__ == "__main__":
    if sys.argv[1] == "sheet":
        F.sheet(sys.argv[2], sys.argv[3:])
    else:
        F.film(Path(sys.argv[2]).resolve(), Path(sys.argv[3]), sys.argv[4:])
