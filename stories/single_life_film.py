"""The whole long video "Why You Feel Relieved When the Date Is Over", moving (owner, 2026-12-31: "اوکیه، بقیهٔ شات‌ها رو هم بساز").

Shots 3, 4, 35, 36 come from the approved sample (stories/single_life_motion.py); sets and people from the approved storyboard v2
(stories/single_life_anim.py). Every function takes t = seconds on the narration clock, so each action sits on its spoken word.

Run:  python stories/single_life_film.py sheet OUT [shot ...]      # three moments of every shot (or of the named ones)
      ANIM_SS=1 python stories/single_life_film.py film WORKDIR OUT.mp4 [shot ...]   # draw (only the named shots again), join, sound, captions
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import modules.character as _ch  # noqa: E402
from modules.character import _hand, _shade, _taper, character as rig  # noqa: E402
from modules.style import P, picture, shelf  # noqa: E402
from modules.svg_anim import pop, scaled  # noqa: E402
from stories import single_life_anim as S  # noqa: E402
from stories import single_life_motion as M  # noqa: E402
from stories.adhd_short import txt  # noqa: E402
from stories.doing_nothing_short import crossed, hands, mug, phone_held  # noqa: E402
from stories.single_life_anim import (AUNT, COUPLE, GUEST, HOME, INK, JESS, LENA, MAN, POLITE, SHUT, SMALL, SOFT, SPOT, STUD, WED, E, R, back, bubble, cam, city_window,  # noqa: E402
                                      counter_phone, couch, doc, floor_lamp, gallery, glow, gwindow, half, hall, handset, head_row, kitchen, living, store, walls)
from stories.single_life_motion import AUDIO, HOOK, K, REST, FINALLY, TENSE, coat, damped, fall  # noqa: E402

WORDS = json.loads((AUDIO / "manifest.json").read_text())["words"]
DOWN = (-106, 290, 106, 290)
sin, pi = math.sin, math.pi


# ------------------------------------------------------------------------------------------------ helpers
def lin(t, a, b, u=0.0, v=1.0):
    return u + (v - u) * max(0.0, min(1.0, (t - a) / (b - a)))


def bump(t, a, b, r=.3):
    """0 -> 1 around a, back to 0 around b."""
    return K(t, (a - r / 2, 0), (a + r / 2, 1), (b - r / 2, 1), (b + r / 2, 0))


def ex(bi=0, bo=0, eye=1.0, smile=.3, op=0.0) -> dict:
    return dict(brow_in=bi, brow_out=bo, eye=eye, smile=smile, open=op)


HAPPY, LAUGH = ex(2, 3, .6, .95, .22), ex(3, 4, .3, 1, .6)
CALM = ex(0, 0, 1, .4)


def P4(t, *keys):
    """Hands (lx, ly, rx, ry) between keys, each number eased."""
    return tuple(K(t, *[(a, v[i]) for a, v in keys]) for i in range(4))


_arms = _ch.arms_for                                                       # only inside this file: "@~" poses get an elbow that never jumps


def _soft_arms(pose, x, y, s, t=0.0, swing=0.0, rest="table"):
    """The elbow changes side by swinging toward us (it gets short, then long again) instead of jumping in one frame."""
    if not pose.startswith("@~"):
        return _arms(pose, x, y, s, t, swing, rest)
    v, out, L1, L2 = [float(q) for q in pose[2:].split(",")], [], 128, 112
    for d, hx, hy in ((-1, v[0], v[1]), (1, v[2], v[3])):
        dx, dy = d * hx - 92, hy - 34                                      # from the shoulder; +x = away from the body
        n = math.hypot(dx, dy) or 1e-6
        c = max(L1 - L2 + 1, min(L1 + L2 - .5, n))
        dx, dy, a = dx / n, dy / n, (L1 * L1 - L2 * L2 + c * c) / (2 * c)
        k = max(-1.0, min(1.0, sin(math.atan2(dy, dx) - math.radians(68)) / .24))
        h = math.sqrt(max(0.0, L1 * L1 - a * a)) * sin(k * pi / 2)
        at = lambda ux, uy: (x + d * (92 + ux) * s, y + (34 + uy) * s)  # noqa: E731
        out.append((at(0, 0), at(dx * a + dy * h, dy * a - dx * h), at(dx * c, dy * c)))
    return out


_ch.arms_for = _soft_arms


def fig(t, p, x, y, s, e, up=0.0, nod=0.0, sink=0.0, pose=DOWN, feet=None, half_=False, sit=False, held=None, seed=None, ground=None, **kw) -> str:
    """One person. up = shoulders (units of s), nod = head down, half_ = upper body only (behind a table, on the floor)."""
    yy = y + sink * s
    o = ""
    if not half_ and not sit:
        ft = feet or [(x + d * 58 * s, y + 732 * s) for d in (-1, 1)]
        o = E((ft[0][0] + ft[1][0]) / 2, ground or y + 770 * s, 150 * s, 22 * s, "#3a2a1e", .16) + M.legs(p, x, yy, s, ft)
    kw.setdefault("words", WORDS if kw.get("talk") else None)
    seed = seed or f"{p['shirt']}{p['hair']}"
    if sit:
        from modules.character import legs as rig_legs
        o = rig_legs(x, yy, s, p, "sit")
    o += rig(p, x, yy - up * s, s, t, expr=e, head_dy=nod + .68 * up, pose=hands(*pose).replace("@", "@~"), full=False, shadow=False, seed=seed, held=held, **kw)
    return f'<g filter="url(#lift)">{o}</g>'


def gait(x, y, s, d, amp=1.0, way=1, C=None):
    """Feet for someone who has walked d px: a planted foot stays on its place on the floor. amp 0 = standing still."""
    C, out = C or 370 * s, []
    for i, side in ((0, -1), (1, 1)):
        ph = (d / C + .5 * i) % 1
        if ph < .5:
            off, h = C * (.25 - ph), 0
        else:
            u = (ph - .5) * 2
            off, h = C * (-.25 + .5 * M.ease_io(u)), 34 * s * sin(pi * u)
        out.append((x + amp * way * off + (1 - amp) * side * 58 * s + amp * side * 14 * s, y + 732 * s - amp * h))
    return out


def walk(t, p, x, y, s, e, d, amp=1.0, way=1, pose=DOWN, **kw) -> str:
    C = 370 * s
    w = sin(2 * pi * d / C) * 30 * amp * way
    return fig(t, p, x, y - 6 * s * amp * abs(sin(2 * pi * d / C)), s, e, feet=gait(x, y, s, d, amp, way), pose=(pose[0] - w * (pose[1] > 200), pose[1], pose[2] - w * (pose[3] > 200), pose[3]), **kw)


def turn(svg, a, x, y) -> str:
    return f'<g transform="rotate({a:.2f} {x} {y})">{svg}</g>'


def move(svg, dx=0.0, dy=0.0) -> str:
    return f'<g transform="translate({dx:.2f},{dy:.2f})">{svg}</g>'


def blur(svg) -> str:
    return f'<g filter="url(#blur)">{svg}</g>'


def push(o, t, a, b, k0, k1, c0=(960, 540), c1=None) -> str:
    c1 = c1 or c0
    return cam(o, lin(t, a, b, k0, k1), lin(t, a, b, c0[0], c1[0]), lin(t, a, b, c0[1], c1[1]))


def said(t, a, b):
    """talk window for the rig."""
    return dict(talk=(a, b))


def sponge(i, rot=0.0, w=104):
    return lambda h, s: turn(R(h[i][0] - w / 2 * s, h[i][1] + 4 * s, w * s, 44 * s, "#e6b75a", 14), rot, h[i][0], h[i][1])


# ------------------------------------------------------------------------------------------------ opening
def restaurant(t, x=1350) -> str:
    o = R(-50, -50, 2020, 1180, "#7a4d40") + R(-50, 760, 2020, 400, "#5a3b34") + R(x - 20, 110, 430, 380, "#4a3128", 8) + city_window(x, 130, 390, 340, 0, True)
    return o + "".join(E(80 + k * 150, 88 + 24 * sin(k), 11, 11, "#ffd58a") + glow(80 + k * 150, 88 + 24 * sin(k), 90, .42 + .1 * sin(t * 1.3 + k * 2)) for k in range(13)) + picture(170, 180, 260, 190, "#c96f65")


def candle(t, x, y, h) -> str:
    f = sin(t * 9) * .5 + sin(t * 14.3) * .5
    return R(x - 20, y - h, 40, h, "#fffaf3", 8) + turn(E(x, y - h - 18, 10, 20 + 2.5 * f, "#ffcf5c"), 5 * f, x, y - h) + glow(x, y - h - 20, 300, .78 + .08 * f)


def s1(t):
    o = restaurant(t)
    o += fig(t, LENA, 700, 520, 1.0, K(t, (.9, HAPPY), (1.5, CALM), (2.05, HAPPY), (2.4, LAUGH)), half_=True, look=.75, tilt=K(t, (0, 2), (1.0, -3), (2.1, -2), (2.6, 7)), lean=K(t, (.2, 0), (1.3, 4), (2.1, 4), (2.6, -2)),
             up=K(t, (2.1, 0), (2.4, 10), (2.7, 3)), pose=P4(t, (.4, (-60, 190, 66, 170)), (1.2, (-60, 190, 90, 150)), (2.2, (-60, 190, 90, 150)), (2.6, (-60, 190, 30, 60))))
    o += fig(t, MAN, 1220, 520, 1.0, K(t, (0, HAPPY), (1.7, HAPPY), (2.4, LAUGH)), half_=True, look=-.75, tilt=K(t, (0, -2), (1.2, -5), (2.6, 3)), pose=P4(t, (.1, (-140, 100, 60, 190)), (.7, (-185, 40, 60, 190)), (1.3, (-150, 80, 60, 190)), (1.9, (-190, 50, 60, 190)), (2.5, (-90, 180, 60, 190))), talk=(.1, 2.0), words=None)
    o += R(330, 726, 1260, 34, "#96745a", 12) + R(370, 760, 1180, 330, "#765640") + candle(t, 960, 726, 86)
    for x in (560, 1370):
        o += E(x, 724, 110, 14, "#fffaf3") + E(x, 720, 70, 8, "#e9d7bf")
    return doc(push(o, t, 0, 2.9, 1.0, 1.07, (960, 540), (960, 520)), "relationships")


def street(d) -> str:
    o = R(-50, -50, 2020, 900, "#33435c") + E(1560, 150, 44, 44, "#f4ead8")
    for i in range(8):
        c, x = ("#6d5a63", "#54647c", "#7a5c54", "#5d6b70", "#6a5a72")[i % 5], -60 + i * 410 - .45 * d
        o += R(x, 160 + 50 * (i % 3), 400, 760, c) + "".join(R(x + 50 + a * 116, 230 + 50 * (i % 3) + b * 130, 66, 84, "#ffd98f" if (a + b + i) % 3 else "#3f4c60", 6) for a in range(3) for b in range(4))
    o += R(-50, 850, 2020, 300, "#8a7d70") + R(-50, 846, 2020, 14, "#a39486")
    for q in (420, 1510, 2600):
        q -= .6 * d
        o += R(q, 330, 12, 520, "#2a2f3a") + glow(q + 6, 320, 330, .8) + E(q + 6, 322, 26, 22, "#ffe2a0")
    return o


def s2(t):
    """She walks away from him; two steps later the smile she wore goes out."""
    s, d = .86, 265 * (t - 2.9)
    wave = 170 + 14 * sin(t * 8)
    w = K(t, (4.6, 1), (5.2, 0))
    o = street(d) + fig(t, MAN, 640 - .6 * d, 440, .56, HAPPY, look=.5, pose=(-106, 290, 106 + (wave - 106) * w, 290 - 425 * w))
    o += walk(t, LENA, 1120, 330, s, K(t, (3.7, POLITE), (4.6, SOFT), (5.2, ex(2, -1, .7, .1)), (6.2, ex(3, -1, .6, -.05, .08)), (6.9, ex(1, -1, .75, .12))), d, look=[(2, -.4), (3.6, .35)], lean=2, tilt=K(t, (4.8, 0), (5.8, 4)),
              up=K(t, (4.9, 0), (5.5, 14), (5.8, 14), (6.5, -5)), pose=(-106, 285, 40, 170), held=lambda h, q: S.with_coat(h, q))
    return doc(o)


def s5(t):
    """The mirror: she rubs her neck; the smile she wore all evening comes back once, and lets go."""
    o = walls(floor=1000) + R(520, 40, 880, 930, P["wood"], 26) + R(548, 68, 824, 874, "#dbe6e8", 14) + f'<clipPath id="mr">{R(548, 68, 824, 874, "#fff", 14)}</clipPath><g clip-path="url(#mr)">{R(548, 68, 824, 874, "#ead9c2")}{R(1130, 160, 180, 800, "#4f86a8", 6)}{glow(760, 170, 460, .7)}'
    tired = ex(2, -1, .62, .08)
    e = K(t, (15.4, SOFT), (16.4, CALM), (17.0, ex(3, 0, .85, .05)), (17.9, tired), (18.9, tired), (19.3, ex(3, 3, .95, .95)), (19.85, ex(3, 3, .95, .95)), (20.2, ex(2, -2, .55, -.05, .1)))
    rub = bump(t, 17.3, 19.0, .7)
    o += fig(t, LENA, 930, 520, 1.5, e, half_=True, tilt=3 + 7 * rub, look=K(t, (16.4, 0), (16.65, -.3), (16.95, .25), (17.2, 0)), up=K(t, (17.5, 6), (18.4, 0), (19.0, 0), (19.4, 9), (19.9, 9), (20.25, -5)),
             pose=(-108, 250, 100 - 26 * rub + 7 * rub * sin(t * 9), 250 - 288 * rub + 9 * rub * sin(t * 9))) + '<path d="M600,68 L760,68 L560,560 L548,560 V260 Z" fill="#ffffff" opacity=".25"/></g>'
    o += R(430, 960, 1060, 40, P["wood"], 8) + E(700, 954, 60, 12, "#e6b75a") + S.plant(1420, 960, t, 1.1)
    return doc(push(o, t, 15, 20.4, 1.0, 1.10, (960, 540), (955, 480)))


def s6(t):
    """The closed door from the hall. A shoe tips over; the light under the door goes out."""
    lit = K(t, (23.45, 1), (23.62, 0))
    a = K(t, (21.35, -4), (21.75, 74), fn=lambda u: u * u) - 7 * abs(damped(t, 21.75, 1, 3, 5))
    shoe = lambda x, q: turn(f'<path d="M{x - 26},{922} q-6,-30 6,-52 h26 q2,22 26,28 q22,4 22,24 Z" fill="#2a2420"/>' + R(x - 28, 918, 84, 8, "#5c4a40", 3), q, x + 40, 924)  # noqa: E731
    o = hall(False, 0, False) + coat(*HOOK, 1, damped(t, 19.6, 3.5, .7, .25)) + R(-300, -300, 2520, 1700, "#243a43", 0, .52) + R(330, 872, 330, 12, "#ffe2a0", 0, lit) + glow(495, 890, 420, .8 * lit) + shoe(700, 0) + shoe(790, a)
    return doc(push(o, t, 20.4, 26.1, 1.42, 1.62, (620, 600), (600, 650)))


def on_couch(t, e, x=960, y=545, wig=0.0, under="", **kw) -> str:
    return couch(960, 540) + under + fig(t, LENA, x, y, .62, e, half_=True, **kw) + crossed(x, y + 302 * .62, .62, wig)


def s7(t):
    dy = K(t, (26.1, -70), (26.45, 12), (26.75, 0), fn=lambda u: u * (2 - u))
    pil = lambda h, s: R(h[0][0] - 50, h[0][1] - 40, 150, 130, "#e6b75a", 30) if t >= 27.05 else ""  # noqa: E731
    o = living(1, True, True) + on_couch(t, K(t, (26.2, ex(1, 0, .6, .2)), (27.6, SOFT), (28.9, SOFT), (29.3, FINALLY)), under=R(805, 604, 150, 130, "#e6b75a", 30) if t < 27.05 else "", y=545 + dy, wig=K(t, (27.4, 0), (28.0, 1.2), (28.5, .4)), up=K(t, (27.9, 0), (28.4, 12), (28.6, 12), (29.3, -5)), look=[(26, .2), (27, -.5), (28.2, 0)],
                                          tilt=K(t, (27.5, 0), (28.6, 8)), pose=P4(t, (26.5, (-110, 200, 110, 200)), (27.05, (-170, 160, 110, 200)), (27.8, (-30, 150, 40, 170))), held=pil)
    return doc(push(o, t, 26.1, 29.8, 1.38, 1.5, (1000, 600)), "happiness")


def s8(t):
    """The promise: the same fall, in another room."""
    go = 32.45
    up = K(t, (29.8, 24), (31.6, 31), (go, 31)) - (43 * K(t, (go, 0), (go + .3, 1), fn=fall) if t > go else 0) + K(t, (34.2, 0), (35.6, 10))
    f = K(t, (go + .08, 0), (go + .42, 1), (34.0, 1), (34.8, .35))
    o = kitchen(True, .45) + counter_phone(True, .9) + fig(t, HOME, 500, 372, .70, K(t, (go, TENSE), (go + .2, M.CUT), (34.0, M.CUT), (34.6, M.NOTICE)), up=up, nod=6 + 18 * f, sink=5 * f, tilt=9 * f, lean=4 - 4 * f, look=.6, gaze_y=.7, seed="lena-kitchen")
    return doc(push(o, t, 29.8, 36.5, 1.45, 1.62, (640, 470), (600, 470)), None, "#b9c9dc", .55)


# ------------------------------------------------------------------------------------------------ her life
def s9(t):
    """Two waterings; in between she checks one leaf."""
    a = bump(t, 37.4, 38.9, .5) + bump(t, 40.7, 41.8, .5)
    x, y, s = 370, 372, .74

    def can(h, q):
        hx, hy = h[0]
        body = R(hx - 78, hy - 6, 74, 58, "#c96f65", 10) + f'<path d="M{hx - 74},{hy + 34} L{hx - 128},{hy - 6}" stroke="#c96f65" stroke-width="13" stroke-linecap="round"/>' + E(hx - 131, hy - 8, 15, 8, "#b5625a") + f'<path d="M{hx - 12},{hy + 2} q26,18 -4,42" stroke="#b5625a" stroke-width="9" fill="none"/>'
        w = ""
        if a > .8:
            w = "".join(f'<path d="M{hx - 118 - 9 * i},{hy + 52 + (t * 260 + i * 37) % 96:.1f} v20" stroke="#8fc1da" stroke-width="5" stroke-linecap="round" opacity=".85"/>' for i in range(4))
        return w + turn(body, -26 * a, hx, hy)
    look = bump(t, 39.2, 40.4, .4)
    o = living(.0) + couch(1130, 540, 760) + S.plant(120, 860, t + 2 * a, 1.7) + fig(t, HOME, x, y, s, K(t, (39, SOFT), (39.4, ex(4, 4, 1.05, .3)), (40.3, SOFT)), look=-.65, gaze_y=.5, tilt=-4 - 8 * look, lean=-2 - 4 * look, nod=6 * look, pose=(-172 - 14 * a, 96 - 34 * a, 106, 290), held=can)
    return doc(push(o, t, 36.5, 42.2, 1.12, 1.22, (800, 560), (700, 560)), "happiness")


ICONS = [((5, 0), '<path d="M0,20 q20,-24 40,0 t40,0" stroke="#4f86a8" stroke-width="9" fill="none"/>', 42.3), ((6, 0), R(8, 0, 64, 40, "#8271b5", 8), 42.75),
         ((4, 1), '<path d="M40,40 l-26,-26 a16,16 0 0 1 26,-18 a16,16 0 0 1 26,18 Z" fill="#c96f65"/>', 43.3), ((5, 1), '<path d="M8,34 h64 l-8,-26 h-48 Z" fill="#c96f65"/>', 45.0), ((6, 1), E(40, 18, 30, 30, "#e6b75a"), 45.5),
         ((5, 2), R(4, 2, 72, 44, "#2a2f3a", 6), 46.0), ((6, 2), '<path d="M4,30 h72 M10,14 h60" stroke="#8ba987" stroke-width="12" stroke-linecap="round"/>', 46.5), ((5, 3), '<path d="M10,40 L40,-6 L70,40 Z" fill="#8ba987"/>', 47.0), ((6, 3), E(40, 18, 34, 22, "#83b5d2"), 47.5)]


def s10(t):
    o = R(-50, -50, 2020, 1180, "#dfe7e4") + f'<g filter="url(#sh)" transform="rotate(-1.5 960 540)">{R(420, 90, 1080, 800, "#fffaf3", 14)}{R(420, 90, 1080, 120, "#c96f65", 14)}</g>' + txt(960, 172, "MAY", 72, "#ffffff")
    for a in range(7):
        o += txt(500 + a * 153, 262, "MTWTFSS"[a], 40, INK) + "".join(R(436 + a * 153, 286 + b * 144, 138, 130, "#fdeec9" if a > 4 else "#f5ebdd", 10) for b in range(4))
    keys, draw = [(42.2, (1560, 560))], 0.0
    for n, ((a, b), g, at) in enumerate(ICONS):
        x, y, q = 466 + a * 153, 334 + b * 144, lin(t, at, at + .32)
        if q > 0:
            o += f'<clipPath id="ic{n}">{R(-8, -14, max(.1, 96 * q), 80, "#fff")}</clipPath><g transform="translate({x},{y})"><g clip-path="url(#ic{n})">{g}</g></g>'
        keys += [(at, (x + 4, y + 26)), (at + .32, (x + 76, y + 26))]
        draw = max(draw, bump(t, at, at + .32, .06))
        if n == 2:
            keys += [(43.95, (x + 120, y + 70)), (44.6, (x + 130, y + 60))]
    px, py = (K(t, *[(k, v[i]) for k, v in keys]) for i in (0, 1))
    py += draw * 12 * sin(t * 45)
    hx, hy = px + 92, py + 108
    o += _taper((hx + 470, hy + 330), (hx + 74, hy + 60), 170, 120, LENA["shirt"]) + _hand(hx, hy, 4.4, LENA["skin"], 118, 1) + turn(R(px - 9, py, 18, 170, "#e6b75a", 6) + f'<path d="M{px - 9},{py} h18 l-9,-20 Z" fill="{INK}"/>', -40, px, py)
    return doc(push(o, t, 42.2, 48.3, 1.0, 1.05, (960, 540), (1010, 540)))


def s11(t):
    q = K(t, (48.55, 0), (49.45, 1), fn=M.ease_io)
    o = R(-50, -50, 2020, 1180, "#a27a57") + "".join(f'<path d="M{x},-50 V1130" stroke="#8d6847" stroke-width="4"/>' for x in range(60, 1920, 190)) + E(960, 560, 800, 520, "#c9a27e")
    o += f'<g filter="url(#sh)">{R(480, 40, 960, 1000, "#765640", 30)}{R(506, 70, 908, 944, "#fffaf3", 26)}</g>' + R(540, 100, 390, 180, "#e9e2f2", 60) + R(990, 100, 390, 180, "#e9e2f2", 60)
    g = _taper((40, 250), (120, 560), 92, 70, LENA["pants"]) + _taper((-40, 250), (-140, 540), 92, 70, _shade(LENA["pants"], .1))
    g += rig(LENA, 0, 0, 1.0, t, expr=ex(2, 0, .02, .3 + .3 * q, .12 * q), tilt=10 * q, pose=hands(-110 - 128 * q, 210 - 240 * q, 110 + 120 * q, 210 - 80 * q), shadow=False, breathe=True)
    o += f'<g transform="translate({760 + 170 * q},{330 + 80 * q}) rotate({-2 - 36 * q:.2f}) scale(.95)">{g}</g>'
    b = 14 * sin(pi * q)
    o += f'<g transform="translate(0,{b:.1f})"><path d="M506,700 C720,560 900,760 1130,690 S1360,800 1414,720 V990 Q1414,1014 1390,1014 H530 Q506,1014 506,990 Z" fill="#83b5d2"/><path d="M506,700 C720,560 900,760 1130,690 S1360,800 1414,720" stroke="#cfe2ee" stroke-width="26" fill="none"/><path d="M620,820 q120,-50 240,10 M960,880 q140,-60 300,0" stroke="#5f93b3" stroke-width="8" fill="none" opacity=".6"/></g>'
    return doc(o + '<path d="M1500,-50 H1970 V700 L1200,1130 H700 Z" fill="#fff1c4" opacity=".16"/>')


def s12(t):
    q = bump(t, 50.65, 51.0, .3) + bump(t, 52.3, 52.75, .3)               # spoon to the mouth, twice
    e = K(t, (50.5, CALM), (50.7, ex(3, 3, .8, .3, .5)), (51.05, ex(3, 3, .5, .6)), (52.1, SOFT), (52.35, ex(3, 3, .8, .3, .5)), (52.8, ex(3, 3, .5, .6)))
    chew = sin(t * 14) * 2 * (51.1 < t < 52.1)
    held = lambda h, s: S.bowl(h, s) + f'<path d="M{h[1][0]},{h[1][1]} l{-34 * s},{(26 - 44 * q) * s}" stroke="#9fb0ac" stroke-width="{9 * s}" stroke-linecap="round"/>'  # noqa: E731
    o = kitchen(True, 1) + fig(t, HOME, 560, 350, .78, e, nod=6 * bump(t, 51.3, 51.6, .3) + chew, look=K(t, (50, .1), (51, .4)), lean=-3, pose=(-40, 150 - 14 * q, 56 - 16 * q, 104 - 138 * q), held=held) + R(820, 520, 100, 126, "#e6b75a", 6) + R(836, 556, 68, 50, "#c96f65", 6)
    return doc(push(o, t, 50, 53, 1.12, 1.2, (760, 500), (720, 480)), "happiness")


def ocean(t, y=360) -> str:
    o = R(-50, -50, 2020, 1180, "url(#st_sky)") + E(1460, 180, 60, 60, "#fff1c4") + glow(1460, 180, 330, .6) + R(-50, y, 2020, 900, "#5b9bc4")
    return o + "".join(f'<path d="M{-290 + (t * (14 + 9 * i)) % 240:.1f},{y + 50 + 60 * i} q60,-16 120,0{" t120,0" * 19}" stroke="#8fc1da" stroke-width="{4 + i}" fill="none" opacity=".7"/>' for i in range(5))


def s13(t):
    """The town slides away, the sea opens."""
    d = (t - 53) * 420
    sea = K(t, (55.3, 0), (56.7, 1))
    town = "".join(R(560 + i * 230 - d * .9, 300 - 60 * (i % 3), 210, 500, ("#d9b98c", "#c98f70", "#a9b7a4", "#b9a0a8")[i % 4]) + "".join(R(590 + i * 230 - d * .9 + 84 * a, 340 - 60 * (i % 3) + 96 * b, 48, 62, "#fdf3dd", 5) for a in range(2) for b in range(3)) for i in range(11))
    pole = "".join(R(560 + ((i * 1500 - d * 2.4) % 3000) - 300, 100, 20, 600, "#5c4231") for i in range(2))
    hill = f'<path d="M{440 - d % 800:.1f},640' + "".join(" q200,-90 400,0 t400,0" for _ in range(4)) + ' V760 H400 Z" fill="#8ba987"/>'
    o = R(-50, -50, 2020, 1180, "#d9c3ab") + f'<clipPath id="tw">{R(560, 110, 1220, 560, "#fff", 60)}</clipPath>{R(534, 84, 1272, 612, "#765640", 80)}<g clip-path="url(#tw)">{ocean(t, 390)}{town}{hill}{pole}</g>' + '<path d="M700,110 L900,110 L640,670 L560,670 V420 Z" fill="#fff" opacity=".18"/>'
    e = K(t, (53.6, ex(1, 0, .7, .1)), (54.6, CALM), (56.0, CALM), (56.7, ex(4, 5, 1.1, .85, .12)), (58.2, SOFT))
    o += R(-50, 740, 2020, 400, "#a8876a") + R(120, 330, 480, 800, "#4f86a8", 70) + R(150, 360, 420, 300, "#5f93b3", 50) + move(fig(t, LENA, 640, 566 - 14 * sea, 1.12, e, half_=True, look=[(53, .1), (54.6, .4), (56.0, .9)], tilt=K(t, (55.8, -3), (56.8, 6)), gaze_y=-.15 * sea, up=5 * bump(t, 56.3, 57.3, .5), pose=(-70, 210, 40, 215), light=1), 0, 1.4 * sin(t * 17))
    c = LENA["pants"]
    o += _taper((560, 960), (930, 985), 150, 120, c) + _taper((700, 960), (1050, 1000), 150, 120, _shade(c, .08)) + _taper((1050, 1000), (1070, 1200), 120, 90, _shade(c, .08)) + R(1180, 700, 520, 26, '#96745a', 10) + R(1420, 726, 26, 400, '#765640') + mug(1290, 690, t, 1, .9) + R(1440, 672, 170, 22, '#c96f65', 4)
    return doc(push(o, t, 53, 59.4, 1.0, 1.06, (960, 540), (1000, 500)), "happiness")


def s14(t):
    s, v = .5, 175
    d = v * (t - 59.4) if t < 61 else v * 1.6
    hop = K(t, (61.0, 0), (61.35, 1))
    x, tide = 520 + d - 34 * hop, 30 * bump(t, 60.95, 61.7, .8) + 6 * sin(t * 1.4)
    amp = K(t, (60.8, 1), (61.1, 0))
    o = ocean(t, 420) + '<path d="M-50,760 Q500,690 1000,750 T1970,720 V1130 H-50 Z" fill="#f0d9b8"/>' + f'<path d="M-50,{752 + tide} Q500,{682 + tide} 1000,{742 + tide} T1970,{712 + tide} V640 H-50 Z" fill="#8fc1da" opacity=".75"/><path d="M-50,{752 + tide} Q500,{682 + tide} 1000,{742 + tide} T1970,{712 + tide}" stroke="#ffffff" stroke-width="16" fill="none" opacity=".85"/>'
    o += "".join(E(236 + 68 * i, 912 + (12 if i % 2 else 0), 12, 6, "#d3b88f") for i in range(12) if 236 + 68 * i < x - 40)
    shoes = lambda h, q: turn(R(h[1][0] - 14, h[1][1] + 10, 34, 18, "#2a2420", 7) + R(h[1][0] + 4, h[1][1] + 24, 34, 18, "#2a2420", 7), 10 * sin(t * 5), *h[1])  # noqa: E731
    o += walk(t, dict(LENA, shoes=LENA["skin"]), x, 530 - 26 * sin(pi * hop), s, K(t, (60.8, SOFT), (61.1, ex(6, 7, 1.2, .6, .5)), (61.5, LAUGH)), d, amp, look=[(59, .8), (61, -.1)], up=14 * bump(t, 61.0, 61.4, .2), pose=(-106 - 70 * hop, 290 - 90 * hop, 120 + 40 * hop, 262 - 60 * hop), held=shoes)
    return doc(push(o, t, 59.4, 62.2, 1.05, 1.12, (960, 560), (940, 580)), "happiness")


def s15(t):
    """The wedding: she is having a lovely time; the aunt comes in with open arms."""
    d = 250 * max(0, min(t, 67.2) - 64.4)
    ax, amp = 2020 - d, K(t, (66.9, 1), (67.25, 0))
    b = t * 2 * pi * .9
    o = S.wedding() + fig(t, WED[1], 800 + 12 * sin(b / 2), 440 - 7 * abs(sin(b)), .56, LAUGH, look=.4, feet=[(800 - 32, 850), (800 + 32, 850)], pose=(-106 - 50 * abs(sin(b / 2)), 200, 170, -110 + 24 * sin(b)))
    o += fig(t, WED[0], 960 + 12 * sin(b / 2), 440 - 7 * abs(sin(b + .6)), .56, HAPPY, look=-.4, feet=[(960 - 32, 850), (960 + 32, 850)], pose=(-168, 92 + 26 * sin(b), 168, 92 - 26 * sin(b)))
    arms = K(t, (65.4, 0), (66.2, 1), (67.4, 1), (68.2, .3))
    o += walk(t, AUNT, ax, 372, .74, K(t, (66, HAPPY), (67.3, HAPPY), (67.9, ex(6, 4, 1.05, .35))), d, amp, -1, look=-.8, lean=-3, tilt=K(t, (67.0, 0), (67.4, -6), (69.2, -6)), pose=(-106 - 74 * arms, 290 - 200 * arms, 106 + 40 * arms, 290 - 150 * arms), talk=(66.3, 67.3), words=None)
    sip = bump(t, 63.4, 64.1, .5)
    o += fig(t, LENA, 460, 330, .86, K(t, (62.4, LAUGH), (63.2, HAPPY), (64.4, LAUGH), (65.4, HAPPY), (67.6, POLITE), (68.2, POLITE)), look=[(62, .5), (65.7, .8), (68.0, .45), (68.25, .85), (68.55, .5), (68.85, .75)], tilt=3 * sin(t * 1.7) * K(t, (65.5, 1), (66.2, 0)), up=8 * bump(t, 64.4, 65.2, .3),
             pose=(-106, 290, 40 - 26 * sip, 150 - 120 * sip), held=S.with_cup, talk=(68.4, 69.1))
    return doc(push(o, t, 62.2, 69.6, 1.0, 1.14, (960, 540), (920, 520)), "happiness")


def s16(t):
    q = K(t, (70.0, 0), (71.0, 1))
    k = pop(t, 71.3, .4)
    o = cam(S.wedding(), 1.25, 1000, 480) + fig(t, LENA, 640, 540, 1.16, POLITE, look=.65, up=5 * bump(t, 71.5, 73.2, .4), nod=3 * bump(t, 69.7, 70.0, .3), pose=(-108, 280, 40, 150), held=S.with_cup)
    o += fig(t, AUNT, 1230, 550, 1.16, K(t, (69.9, ex(4, 3, 1, .4)), (70.9, ex(9, -3, .9, -.2)), (71.2, ex(9, -3, .9, -.2)), (71.4, ex(10, -4, .75, -.1, .45)), (72.2, ex(10, -4, .8, .1, .05))), look=-.7, tilt=-17 * q, nod=6 * q, lean=-3 * q, pose=P4(t, (70.2, (-120, 270, 100, 270)), (71.1, (-235, 120, 20, 70)), (71.8, (-240, 112, 20, 74))))
    return doc(push(o, t, 69.6, 73, 1.0, 1.06) + (scaled(f'<g transform="rotate(-6 1500 300)">{txt(1530, 300, "Aw.", 120, "#c96f65")}</g>', 1530, 270, k) if k else ""), "happiness")


def s17(t):
    e = K(t, (74.95, ex(4, 1, .95, .7)), (75.6, ex(6, 0, .9, .12)), (76.2, ex(6, -1, .75, -.12)))
    o = blur(cam(S.wedding(), 1.6, 700, 480)) + fig(t, LENA, 960, 640, 1.75, e, look=[(73, .3), (75.3, -.3)], gaze_y=K(t, (75.2, 0), (75.7, .7)), tilt=K(t, (75.1, 0), (76, -4)), nod=9 * K(t, (75.2, 0), (76, 1)), half_=True, up=K(t, (73, 5), (75.2, 5), (75.9, -4)))
    return doc(push(o, t, 73, 76.4, 1.0, 1.08, (960, 540), (960, 560)))


def s18(t):
    """The "aw" is a sticker on her sweater. She peels it off, looks at it, leaves it on the wall and goes."""
    x0, y, s = 640, 330, .80
    d = 330 * max(0, t - 84.35) if t < 84.7 else 330 * (t - 84.35)
    x = x0 + d
    chest, look, wall = (-12, 88), (66, 58), (137, 88)
    q = [(77.9, (106, 290)), (78.7, chest), (79.7, chest), (80.3, look), (82.2, look), (82.8, wall), (83.35, wall), (83.95, (106, 290))]
    hx, hy = (K(t, *[(a, v[i]) for a, v in q]) for i in (0, 1))
    if t < 79.7:
        st = S.sticker(x0 - 10, y + 88 * s, .62, -8)
    elif t < 82.9:
        st = S.sticker(x0 + hx * s, y + hy * s - 6, .62, -8 + 10 * K(t, (79.7, 0), (80.3, 1)))
    else:
        st = S.sticker(x0 + wall[0] * s, y + wall[1] * s - 6, .62 * (1 - .06 * bump(t, 82.95, 83.1, .1)), 2)
    e = K(t, (77.3, ex(2, 0, .8, .1)), (77.7, ex(5, 2, 1, .05)), (79.6, ex(5, 2, 1, 0)), (80.4, ex(2, 4, .95, .1)), (81.3, ex(1, 3, .85, .5)), (83.5, SOFT))
    body = walk(t, LENA, x, y, s, e, d, K(t, (84.35, 0), (84.7, 1)), look=[(76, .1), (77.4, -.1), (80.0, .3), (82.3, .75), (83.5, .85)], gaze_y=K(t, (77.3, .1), (77.6, .9), (79.7, .9), (80.2, .5), (82.2, .5), (82.7, .2)), nod=8 * bump(t, 77.6, 79.8, .4), tilt=K(t, (77.4, 0), (77.8, -6), (80.0, -5), (81.0, 5), (83, 0)), pose=(-106, 290, hx, hy))
    o = hall(True, 0, False) + coat(1010, 336, 1) + (body + st if t < 82.9 else st + body)
    return doc(push(o, t, 76.4, 86.2, 1.75, 1.62, (700, 470), (760, 480)))


# ------------------------------------------------------------------------------------------------ the opening night
def s19(t):
    b = K(t, (91.9, 0), (93.4, 1))
    g = 24 * sin(t * 2.3)
    o = gallery() + fig(t, GUEST[1], 300, 372, .66, HAPPY, look=.5) + fig(t, GUEST[2], 470, 380, .66, CALM, look=.5, pose=(-60, 150, 16, 0)) + fig(t, JESS, 960, 350, .74, K(t, (88, HAPPY), (89, LAUGH), (90.6, HAPPY)), look=[(86, -.4), (88.6, .4), (90.8, -.3)], tilt=3 * sin(t * 1.4), pose=(-168, 92 + g, 168, 92 - g), talk=(87.5, 91), words=None)
    o += fig(t, GUEST[0], 1190, 372, .68, HAPPY, look=-.6, pose=(-150, 60 + 14 * sin(t * 1.9), 106, 290)) + fig(t, GUEST[3], 1390, 380, .66, HAPPY, look=-.6) + S.drinks(1530, 850)
    o = cam(o, lin(t, 86.2, 93.6, 1.0, 1.10) + .2 * b, 960, 540 - 60 * b)
    return doc(o + move(back(LENA, 200, 470, 1.25), -60 * lin(t, 86.2, 93.6) - 150 * b, 3 * sin(t * 1.6)), "relationships")


def s20(t):
    """Midnight, months ago: the photo, "Done?", the corner, "Not yet." """
    lit = K(t, (94.6, .1), (94.9, .34))
    e = K(t, (94.8, ex(0, 0, .5, .2)), (95.3, CALM), (97.9, ex(2, 3, .9, .5)), (98.8, ex(2, 1, .8, .2)), (100.4, ex(2, 3, .8, .8)))
    o = R(-50, -50, 2020, 1180, "#26344c") + city_window(1330, 120, 390, 380, 0, True) + R(260, 420, 1000, 420, "#4a4368", 50) + R(420, 470, 640, 200, "#cfc6e2", 80)
    o += fig(t, LENA, 740, 640, 1.0, e, half_=True, look=.25, gaze_y=.7, tilt=K(t, (98.5, 9), (99.1, 3), (100.6, 11)), nod=3 * sin(t * 9) * bump(t, 99.5, 100.4, .3), pose=(-60, 170, 34, 120), held=S.with_phone) + '<path d="M150,850 Q740,760 1370,850 V1130 H150 Z" fill="#5f6fa0"/><path d="M150,850 Q740,760 1370,850" stroke="#8ea0cc" stroke-width="18" fill="none"/>'
    o += glow(790, 690, 380, lit, "gb") + R(1410, 760, 300, 370, "#5c4231", 14) + txt(1560, 850, "12:04", 60, "#ffcf8a")
    z = K(t, (98.2, 0), (98.9, 1), (99.6, 1), (100.1, 0))                  # she zooms in on the lower right corner
    ph = f'<clipPath id="pz">{R(1306, 214, 330, 230, "#fff", 14)}</clipPath><g clip-path="url(#pz)"><g transform="translate({1636},{444}) scale({1 + 1.6 * z}) translate(-1636,-444)">{S.blue_painting(1306, 214, 330, 230, False)}</g></g>'
    typed = "Not yet."[:max(0, int((t - 99.75) / .07))]
    inner = R(1276, 90, 544, 100, "#f1e5d3") + E(1340, 146, 24, 24, "#c96f65") + txt(1380, 160, "Jess", 38, INK, 900, "start") + scaled(ph, 1306, 444, pop(t, 95.3)) + scaled(bubble(1306, 466, "Done?", size=42), 1320, 510, pop(t, 97.8))
    if t < 100.45:
        inner += R(1300, 640, 480, 66, "#ffffff", 33) + txt(1330, 686, typed, 38, INK, 800, "start")
    inner += scaled(bubble(1560, 582, "Not yet.", True, 42), 1790, 620, pop(t, 100.45))
    q = K(t, (93.6, 700), (94.5, 0), fn=lambda u: 1 - (1 - u) ** 3)
    o += f'<g transform="translate({q},0) rotate(3 1540 480)"><g filter="url(#sh)">{R(1250, 64, 590, 680, "#2a2f3a", 54)}</g><clipPath id="mdn">{R(1270, 84, 550, 640, "#fff", 40)}</clipPath><g clip-path="url(#mdn)">{R(1270, 84, 550, 640, "#fffaf3")}{inner}</g></g>'
    return doc(o)


def s21(t):
    """Jess finds her over the heads and waves; a hand on her arm; the crowd closes."""
    w = bump(t, 105.0, 107.7, .5)
    a = K(t, (107.3, 0), (107.8, 1), (109.6, 1))
    off = K(t, (108.0, 0), (109.4, 1))
    e = K(t, (103.8, HAPPY), (104.6, ex(5, 5, 1.1, .8, .2)), (107.6, HAPPY), (108.0, ex(5, 5, 1, .5, .15)), (108.8, LAUGH))
    o = cam(gallery(), 1.25, 960, 450) + fig(t, GUEST[1], 500, 480, .92, HAPPY, look=.6)
    o += fig(t, JESS, 960 + 40 * off, 430, .96, e, look=[(101, .5), (104.4, -.35), (107.8, .85)], tilt=-4 * w + 4 * off, up=9 * w, pose=(-106, 290, 106 + (64 + 16 * sin(t * 9)) * w, 290 - 425 * w))
    o += fig(t, GUEST[0], 1330, 470, .94, HAPPY, look=-.8, lean=-4 * a, pose=(-106 - 144 * a, 290 - 200 * a, 108, 290), talk=(107.9, 110.4), words=None) + fig(t, GUEST[2], 1660, 490, .92, CALM, look=-.7)
    x = K(t, (108.5, 60), (110.5, 900))
    return doc(push(o, t, 101.6, 110.5, 1.0, 1.06) + blur(move(back(GUEST[3], 160, 640, 1.3), x - 60, 8 * abs(sin(t * 4)) * bump(t, 108.6, 110.4, .3)) + move(back(GUEST[4], 1900, 660, 1.3), -760 * K(t, (108.9, 0), (110.5, 1)))), "relationships")


def s22(t):
    d = 200 * lin(t, 110.5, 112.3)
    x = 360 + d
    lean = K(t, (113.8, 0), (114.4, 6), (116.3, 6), (116.8, 2))
    turn_ = K(t, (114.6, 0), (115.0, 1))
    o = gwindow() + fig(t, GUEST[1], 940, 372, .76, K(t, (114.6, LAUGH), (115.1, CALM), (116.5, HAPPY)), look=[(110, .6), (114.8, -.7)], pose=(-106, 290, 150, 40 + 26 * sin(t * 2.6) * (1 - turn_)), talk=(110.6, 113.6), words=None)
    o += fig(t, GUEST[0], 1190, 360, .76, K(t, (112, HAPPY), (113, LAUGH), (114.9, CALM), (116.4, HAPPY)), look=[(110, -.2), (114.9, -.8)], pose=(-168 + 60 * turn_, 92 + 180 * turn_, 168 - 60 * turn_, 92 + 180 * turn_), talk=(116.3, 117), words=None) + fig(t, GUEST[2], 1430, 372, .76, HAPPY, look=[(110, -.6), (115.0, -.9)], pose=(-150 + 44 * turn_, 40 + 240 * turn_, 106, 290))
    o += walk(t, LENA, x, 360, .78, K(t, (112.6, SMALL), (113.2, POLITE)), d, K(t, (111.9, 1), (112.3, 0)), lean=lean, look=.7, up=K(t, (113.2, 0), (113.9, 12), (116.2, 10), (116.9, 2)), tilt=K(t, (113, 0), (114.2, 4)), pose=(-106, 290, 40, 150), held=S.with_cup, talk=(114.5, 116.3))
    return doc(push(o, t, 110.5, 117, 1.04, 1.16, (960, 540), (930, 500)))


def s23(t):
    """The photo goes round between the three of them. It never reaches her."""
    a = K(t, (119.0, 0), (119.7, 1))
    side = K(t, (120.2, 0), (120.8, -1), (122.0, -1), (122.8, 1))
    pic = lambda h, s: turn(R(h[0][0] - 60 * s, h[0][1] - 150 * s, 210 * s, 160 * s, "#2a2f3a", 14) + R(h[0][0] - 50 * s, h[0][1] - 140 * s, 190 * s, 70 * s, "#9fc4de") + R(h[0][0] - 50 * s, h[0][1] - 72 * s, 190 * s, 36 * s, "#4f8fb0") + R(h[0][0] - 50 * s, h[0][1] - 38 * s, 190 * s, 38 * s, "#f0d9b8") + E(h[0][0] + 100 * s, h[0][1] - 110 * s, 16 * s, 16 * s, "#fff1c4"), 7 * side, *h[0]) if a > .1 else ""  # noqa: E731
    o = cam(gwindow(), 1.3, 1100, 480)
    o += fig(t, GUEST[1], 940, 470, 1.0, K(t, (118.2, HAPPY), (120.8, HAPPY), (121.2, LAUGH), (122.6, HAPPY)), look=[(117, -.7), (118.6, .7)], gaze_y=.35 * a, tilt=6 * a, talk=(117.0, 117.9), words=None)
    o += fig(t, GUEST[2], 1580, 470, 1.0, K(t, (118.4, CALM), (122.7, HAPPY), (123.1, LAUGH)), look=[(117, -.9), (119, -.7)], gaze_y=.35 * a, tilt=-6 * a)
    o += fig(t, GUEST[0], 1260, 450, 1.02, HAPPY, look=[(117, -.8), (119.0, 0), (120.4, -.35), (122.3, .35)], gaze_y=.6 * a, pose=(-106 + (62 + 26 * side) * a, 290 - 100 * a, 106 - (52 - 26 * side) * a, 290 - 100 * a), held=pic, talk=(119.2, 121), words=None)
    nod = 9 * (bump(t, 121.7, 121.95, .22) + bump(t, 122.3, 122.55, .22)) + 4 * bump(t, 123.0, 123.2, .2)
    o += fig(t, LENA, 430, 480, 1.0, K(t, (118.2, POLITE), (119.6, ex(5, 2, .95, .45)), (123.3, ex(5, 2, .95, .5)), (124.2, ex(6, 0, .85, .02))), look=[(117, .7), (124.2, .35)], gaze_y=K(t, (119, 0), (120, .2), (123.6, .2), (124.4, .8)), nod=nod, tilt=K(t, (119.6, 0), (120.4, 5), (122, 5), (124, 0)), lean=K(t, (119.8, 0), (120.4, 4), (123.2, 4), (124, -1)), pose=(-106, 290, 40, 150), held=S.with_cup)
    return doc(push(o, t, 117, 124.9, 1.0, 1.07, (960, 540), (900, 520)))


def s24(t):
    """She drinks to look busy. Nothing comes. The inside turns toward us: a dry ring."""
    up = K(t, (124.95, 0), (125.5, 1), (126.4, 1), (127.3, 0))
    see = K(t, (126.5, 0), (127.4, 1))
    tip = K(t, (125.4, 0), (125.8, 26), (126.0, 26), (126.3, 48), (126.5, 48), (127.1, 0))

    def held(h, s):
        x, y, m = (h[0][0] + h[1][0]) / 2, (h[0][1] + h[1][1]) / 2 - 6 * s, s * (.62 + .38 * see)
        ry = 10 + 30 * see
        o = f'<path d="M{x - 62 * m},{y - 62 * m} L{x - 40 * m},{y + 62 * m} Q{x},{y + 78 * m} {x + 40 * m},{y + 62 * m} L{x + 62 * m},{y - 62 * m} Z" fill="#fffaf3" stroke="#cdb69d" stroke-width="{3 * s}"/>' + E(x, y - 62 * m, 64 * m, ry * m, "#e9d7bf") + E(x, y - 60 * m, 55 * m, ry * .82 * m, "#c9b08e")
        if see > .2:
            o += f'<g opacity="{see}">' + E(x, y - 50 * m, 32 * m, 17 * m, "#dcc6a6") + f'<ellipse cx="{x}" cy="{y - 50 * m}" rx="{32 * m}" ry="{17 * m}" fill="none" stroke="#8a6a4c" stroke-width="{4 * m}" stroke-dasharray="{26 * m} {9 * m}"/></g>'
        return turn(o, -tip, x, y - 40 * m) + _hand(x - 56 * m, y + 14 * m, 1.15 * s, LENA["skin"], -70, 1) + _hand(x + 56 * m, y + 14 * m, 1.15 * s, LENA["skin"], 70, -1)
    e = K(t, (125.2, ex(4, 2, .9, .5)), (125.9, ex(4, 2, .5, .2)), (126.4, ex(6, 4, 1.05, .1)), (127.2, ex(5, 1, .8, .02)), (128.2, ex(6, 0, .75, -.12)))
    o = blur(cam(gwindow(), 1.45, 1000, 430) + fig(t, GUEST[1], 1500, 480, 1.05, LAUGH, look=.6, tilt=4 * sin(t * 2)) + fig(t, GUEST[0], 1790, 470, 1.05, HAPPY, look=-.5))
    o += fig(t, LENA, 760, 400, 1.45, e, look=K(t, (125.6, .1), (126.0, .5), (126.5, .5), (126.9, .05)), gaze_y=K(t, (124.9, .5), (125.4, .1), (126.6, .1), (127.1, .95)), tilt=K(t, (125.3, 0), (125.9, -4), (126.5, -4), (127.3, -6)), nod=-8 * up + 6 * see, up=K(t, (127.6, 0), (128.5, -6)), pose=(-52, 178 - 128 * up, 52, 178 - 128 * up), held=held)
    return doc(push(o, t, 124.9, 128.9, 1.0, 1.12, (960, 540), (880, 560)))


def s25(t):
    """She gathers herself, one step, and stops."""
    g = 26 * sin(t * 2.6)
    st = K(t, (132.1, 0), (132.6, 1), (133.1, 1), (133.7, .25))
    up = K(t, (130.2, 0), (131.6, 14), (132.6, 14), (133.7, 0))
    o = gallery() + fig(t, GUEST[1], 730, 372, .60, HAPPY, look=.6) + fig(t, JESS, 990, 360, .64, LAUGH, look=[(128, .5), (131, -.3), (133, .5)], tilt=3 * sin(t * 1.9), pose=(-168, 92 + g, 168, 92 - g), talk=(129, 134), words=None) + fig(t, GUEST[0], 1250, 372, .62, K(t, (132, HAPPY), (132.6, LAUGH)), look=-.6)
    k = 1 - .05 * st
    b = f'<g transform="translate({400 + 60 * st},{1100}) scale({k}) translate(-400,-1100)">{back(LENA, 400, 450 - .6 * up, 1.35)}</g>'
    return doc(push(o, t, 128.9, 134, 1.0, 1.07, (960, 540), (980, 510)) + b, "relationships")


def s26(t):
    a = sin((t - 134) * 3.4)
    o = cam(gallery(), 1.7, 960, 400) + fig(t, JESS, 960, 470, 1.25, K(t, (134.4, HAPPY), (135.0, LAUGH), (135.9, HAPPY), (136.3, LAUGH)), up=8 * bump(t, 135.0, 135.6, .3), pose=(-215 - 20 * a, 30 - 34 * a, 205 + 14 * a, 55 + 34 * a), look=[(134, .55), (135.2, -.4)], tilt=5 * a, talk=(134, 136.2), words=None)
    return doc(push(o, t, 134, 136.8, 1.0, 1.05) + blur(move(back(GUEST[1], 330, 640, 1.45), 0, 4 * sin(t * 5)) + move(back(GUEST[0], 1640, 640, 1.45), 0, 4 * sin(t * 4.3))), "happiness")


def s27(t):
    """The hand that wanted to wave stops at the ribs, and sinks. Then the exit."""
    go = K(t, (145.0, 0), (146.4, 1))
    e = K(t, (137.4, SMALL), (138.6, ex(6, 0, .9, .25)), (140.6, ex(5, 0, .9, .2)), (142.4, ex(7, -1, .85, -.05)), (143.8, ex(7, -1, .85, -.1)), (144.1, ex(8, -2, .6, -.32)), (145.4, SMALL))
    o = cam(gwindow(), 1.45, 560, 440) + fig(t, LENA, 1080 - 60 * go, 480, 1.3, e, look=[(136, .8), (144.2, .2), (145.0, -.8)], gaze_y=K(t, (143.9, 0), (144.3, .6), (145, .1)), tilt=K(t, (137.5, 0), (138.8, 5), (143.8, 5), (144.6, -3)), lean=-1 - 5 * go, up=K(t, (136.8, 10), (139, 5), (143.8, 5), (144.0, 12), (145.2, -4)), pose=P4(t, (136.8, (-108, 290, 130, 180)), (137.6, (-108, 290, 150, 92)), (139.6, (-108, 290, 150, 94)), (140.5, (-108, 290, 112, 190)), (141.7, (-108, 290, 46, 150)), (144.1, (-108, 290, 44, 156)), (145.2, (-108, 290, 108, 290))))
    return doc(push(o, t, 136.8, 146.4, 1.0, 1.12, (960, 540), (1000, 500)))


def s28(t):
    d = 430 * max(0, t - 146.75)
    x, off = 384 - d, K(t, (146.4, 0), (146.85, 1))
    hx, hy = (500 - x) / .84, (262 - 340) / .84
    g = 20 * sin(t * 3)
    o = gwindow(rack=((400, 0), (500, damped(t, 146.6, 26, 1.3, 1.0)), (600, 0))) + fig(t, GUEST[1], 1080, 372, .62, HAPPY, look=.5) + fig(t, JESS, 1330, 360, .66, LAUGH, look=.55, tilt=5, pose=(-168, 92 + g, 168, 92 - g)) + fig(t, GUEST[0], 1590, 372, .64, LAUGH, look=-.5)
    o += walk(t, LENA, x, 340, .84, SMALL, d, K(t, (146.75, 0), (147.0, 1)), -1, look=[(146, .4), (146.7, -.8)], gaze_y=.2, lean=-3, pose=(-106, 290, hx + (40 - hx) * off, hy + (170 - hy) * off), held=S.with_coat)
    return doc(o)


# ------------------------------------------------------------------------------------------------ the day after
def table_top() -> str:
    return R(-50, -50, 2020, 1180, "#c9a27e") + "".join(f'<path d="M-50,{y} q500,14 1000,0 t1020,0" stroke="#b18a66" stroke-width="5" fill="none" opacity=".5"/>' for y in range(90, 1080, 160))


def s29(t):
    scroll = K(t, (152.1, 0), (152.5, 1))
    th = K(t, (148.6, 0), (149.4, 1), (155.6, 1), (156.2, 0))
    inner = scaled(bubble(690, 250, "Hey. You left|without saying|anything.", size=44), 700, 330, pop(t, 150.05)) + scaled(bubble(690, 470, "That kind of hurt.", size=44), 700, 500, pop(t, 152.55)) + scaled(bubble(690, 590, "Can we talk|tonight?", size=44), 700, 640, pop(t, 154.75))
    dots = "" if any(a <= t < b for a, b in ((150.05, 150.9), (152.55, 153.2), (154.75, 160))) else "".join(E(730 + 34 * i, (250 if t < 150 else 470 if t < 152.5 else 600) + 40 - 7 * max(0, sin(t * 7 - i)), 10, 10, "#b8a68e") for i in range(3))
    inner = inner + dots + head_row("Jess", "#c96f65") + R(660, 90, 560, 1100, INK, 0, .5 * K(t, (155.9, 0), (156.4, 1)))
    o = table_top() + '<path d="M-50,-50 H700 L200,1130 H-50 Z" fill="#fff1c4" opacity=".22"/>' + mug(330, 560, t, 1, 2.0)
    return doc(push(o + move(handset(inner, thumb=(740 + 30 * th, 1050 - 60 * th - 70 * bump(t, 152.2, 152.5, .3) + 0 * scroll)), 0, 3 * sin(t * 1.5)), t, 148.3, 156.6, 1.0, 1.06, (960, 540), (960, 500)))


def phone_flat(x, lit=0.0) -> str:
    return (glow(x + 44, 627, 200, lit, "gb") if lit else "") + R(x, 631, 88, 13, "#2a2f3a", 6)


def s30(t):
    """One take: face down, two fingers push it away, and the hand is already on the sponge."""
    s, y = .80, 404
    d = 300 * K(t, (158.45, 0), (159.1, 1))
    x = 790 + d
    down = K(t, (157.3, 0), (157.95, 1))
    px = K(t, (158.05, 640), (158.4, 604))
    if t < 158.45:
        pose = (K(t, (157.3, -44), (157.95, (648 - 790) / s - 6), (158.05, (648 - 790) / s - 6), (158.4, (616 - 790) / s)), K(t, (157.3, 112), (157.95, 262)), 106, 290)
    else:
        pose = P4(t, (158.45, (-190, 262, 106, 290)), (158.9, (-106, 285, 150, 246)), (159.15, (-100, 270, 180, 236)))
    w = 26 * sin((t - 159.1) * 2 * pi * (1.6 + 1.2 * (t - 159.1))) if t > 159.1 else 0
    pose = (pose[0], pose[1], pose[2] + w, pose[3])

    def held(h, q):
        o = ""
        if t < 157.95:
            o += turn(R(h[0][0] - 26 * q + 44 * q * down, h[0][1] - 88 * q, (70 - 54 * down) * q, 126 * q, "#2a2f3a", (12 - 5 * down) * q), -4 - 82 * down, *h[0])
        if t > 158.95:
            o += sponge(1)(h, q)
        return o
    e = K(t, (156.8, ex(6, 0, .9, -.05)), (157.4, SMALL), (158.6, ex(4, 0, .8, -.05)), (159.4, SMALL))
    o = kitchen(False, .3) + (phone_flat(px) if t >= 157.95 else "") + ("" if t > 158.95 else R(1240, 604, 84, 34, "#e6b75a", 12))
    o += walk(t, HOME, x, y, s, e, d, bump(t, 158.55, 159.0, .2), look=[(156, -.35), (157.8, -.7), (158.4, .5), (159.45, -.75)], gaze_y=K(t, (157, .6), (158.4, .6), (158.8, .35)), lean=K(t, (157.4, 0), (157.9, -5), (158.5, 0), (159, 5)), up=K(t, (156.6, 12), (157.3, 16), (158.4, 8)), pose=pose, held=held)
    return doc(push(o, t, 156.6, 160, 1.16, 1.22, (860, 500)))


def s32(t):
    full = "Of course!"
    n = min(len(full), max(0, int((t - 160.75) / .085))) if t < 162.05 else len(full) - sum(t >= q for q in (162.1, 162.17, 162.24, 162.31, 162.38, 162.45, 162.52, 162.6, 162.7, 162.84))
    s = full[:max(0, n)]
    cur = 716 + 23.6 * len(s) + 4
    typing = 160.7 < t < 161.65
    th = (900 + 170 * sin(t * 17), 1010 + 24 * sin(t * 34)) if typing else (K(t, (161.65, 1000), (161.8, 1150), (162.0, 1150), (162.1, 1180)), K(t, (161.65, 1010), (161.8, 740), (162.0, 740), (162.1, 860)) + (10 * sin(t * 45) if 162.1 < t < 162.9 else 0))
    inner = head_row("Jess", "#c96f65") + bubble(690, 240, "Can we talk|tonight?", size=44) + R(680, 640, 470, 90, "#ffffff", 45) + txt(716, 700, s, 44, INK, 800, "start") + (R(cur, 660, 5, 50, "#8271b5") if int(t * 2.4) % 2 else "") + E(1182, 684, 34, 34, "#8271b5" if s else "#cbbfd8") + "".join(R(676 + 54 * a, 770 + 74 * b, 46, 62, "#ffffff", 10) for a in range(10) for b in range(4))
    return doc(push(R(-50, -50, 2020, 1180, "#c9b093") + handset(inner, bg="#eee3d2", thumb=th), t, 160, 163, 1.04, 1.1, (960, 560)))


def s33(t):
    w = 40 * sin(t * 8.5)
    o = kitchen(True, .8) + phone_flat(604) + fig(t, HOME, 1390, 408, .78, ex(2, -2, .65, -.12), look=[(163, -.2), (164.3, -.55)], gaze_y=.6, lean=-3, tilt=-3, up=5, pose=(-185 + w, 240, 100, 270), held=sponge(0), seed="lena-kitchen")
    for i, (x, y) in enumerate(((420, 600), (820, 480), (1010, 720), (1620, 460), (1500, 760))):
        k = max(0, sin(t * 3 + i * 1.7))
        o += scaled(f'<path d="M{x},{y - 22} L{x + 5},{y - 5} L{x + 22},{y} L{x + 5},{y + 5} L{x},{y + 22} L{x - 5},{y + 5} L{x - 22},{y} L{x - 5},{y - 5} Z" fill="#ffffff"/>', x, y, k)
    return doc(push(o, t, 163, 165.3, 1.0, 1.06))


def s34(t):
    """Dark counter. Light leaks out around the edges; her hand waits above it, then turns it over."""
    lit = K(t, (166.95, 0), (167.08, 1))
    f = K(t, (167.34, 0), (167.62, 1))                                     # the turn
    buzz = 5 * sin(t * 95) * (167.0 < t < 167.3)
    k = abs(math.cos(pi * f))
    o = S.counter_top() + R(-50, -50, 2020, 1180, "#22304a", 0, .60 - .12 * lit) + (glow(900, 610, 620 + 140 * f, .9 * lit, "gb") if lit else "")
    if f < .5:
        g = (R(716, 316, 368, 588, "#dcecf8", 60, .9 * lit) if lit else "") + R(730, 330, 340, 560, "#2a2f3a", 50) + R(764, 366, 104, 104, "#3a4150", 26) + E(796, 398, 17, 17, "#1b2028") + E(838, 440, 17, 17, "#1b2028")
    else:
        g = f'<g filter="url(#sh)">{R(716, 316, 368, 588, "#2a2f3a", 56)}</g>' + R(732, 332, 336, 556, "#fffaf3", 44) + txt(900, 440, "7:58", 104, INK) + scaled(E(806, 520, 22, 22, "#c96f65") + txt(842, 534, "Jess", 36, INK, 900, "start") + bubble(752, 566, "Stuck at work.|Another day?", size=34, w=304), 900, 560, pop(t, 167.6, .25))
    o += f'<g transform="translate({buzz:.1f},0) rotate(-7 900 610) translate(900,0) scale({max(.03, k):.3f},1) translate(-900,0)">{g}</g>'
    if 167.0 < t < 167.32:
        o += "".join(f'<path d="M{x},{y} q{d},60 0,120" stroke="#dcecf8" stroke-width="9" fill="none" stroke-linecap="round" opacity=".7"/>' for x, y, d in ((640, 580, -34), (600, 560, -46), (1176, 500, 34), (1216, 480, 46)))
    a = K(t, (167.0, 0), (167.2, .8), (167.3, .8), (167.42, 1.25), (167.62, 1.0))
    hx, hy = 1700 - 510 * a, 1330 - 480 * a
    return doc(push(o + _taper((hx + 470, hy + 410), (hx + 72, hy + 72), 190, 140, LENA["shirt"]) + _hand(hx, hy, 5, LENA["skin"], 122, 1), t, 165.3, 169.6, 1.0, 1.07, (960, 540), (920, 580)))


def s37(t):
    h = K(t, (181.4, 0), (182.2, 1))
    o = kitchen(True, .45) + counter_phone(True, K(t, (181, .42), (183.6, .3), (184.2, .05))) + fig(t, HOME, 420, 480, 1.1, K(t, (181.6, ex(6, 2, 1.05, -.05)), (183.0, ex(7, 1, .95, -.12)), (184.4, ex(7, -1, .7, -.2))), look=[(180, .5), (182.6, .1), (183.4, .55), (184.6, -.1)], gaze_y=K(t, (182.4, .6), (182.8, .9), (183.3, .55), (184.4, .55), (184.8, .85)), tilt=-4, up=K(t, (181, 12), (182.4, 12), (184.3, 0)), nod=5 * K(t, (184, 0), (185, 1)), pose=(-108, 290, 106 - 98 * h, 290 - 200 * h), seed="lena-kitchen")
    return doc(push(o, t, 181, 185.4, 1.13, 1.24, (700, 500), (650, 480)), None, "#cfd9e4", .35)


def fridge(rot=-3.0) -> str:
    o = walls(floor=1150) + R(800, -60, 1010, 1300, "#dfe7e4", 40) + R(800, 700, 1010, 9, "#b8c7c3") + R(1730, 380, 24, 220, "#9fb0ac", 12) + R(1730, 780, 24, 260, "#9fb0ac", 12) + R(800, -60, 60, 1300, "#c9d6d3", 30)
    o += f'<g transform="rotate({rot:.2f} 1092 316)"><g filter="url(#sh)">{R(930, 310, 320, 180, "#fffaf3", 14)}{R(930, 310, 320, 44, "#c96f65", 14)}{R(1166, 366, 4, 110, "#cdb69d")}</g>{R(962, 392, 150, 58, "#4f86a8", 18)}{"".join(R(978 + 44 * i, 404, 32, 20, "#dcecf8", 5) for i in range(3))}{E(992, 454, 9, 9, INK)}{E(1082, 454, 9, 9, INK)}<path d="M1186,412 q10,-12 20,0 t20,0 M1186,436 q10,-12 20,0 t20,0" stroke="#4f8fb0" stroke-width="6" fill="none"/></g>' + E(1092, 316, 17, 17, "#e6b75a")
    o += '<g transform="rotate(10 1390 330)"><path d="M1330,366 Q1332,276 1390,270 Q1448,276 1450,366 L1414,386 H1366 Z" fill="#f3d3bf"/><path d="M1390,276 V382 M1362,284 L1374,382 M1418,284 L1406,382 M1342,316 L1362,380 M1438,316 L1418,380" stroke="#d9a58c" stroke-width="6" fill="none"/></g>'
    return o + f'<g transform="rotate(4 1540 520)"><g filter="url(#sh)">{R(1400, 430, 270, 226, "#fffaf3", 6)}</g>{S.blue_painting(1416, 446, 238, 166, False)}{E(1535, 432, 15, 15, "#c96f65")}</g>'


def s38(t):
    q = K(t, (185.4, 0), (186.4, 1))
    h = K(t, (187.4, 0), (188.2, 1))
    rot = K(t, (188.2, -11), (188.9, 1), (189.2, 0))
    o = fridge(rot) + fig(t, LENA, 480 + 90 * q, 470, 1.35, K(t, (186.6, SMALL), (187.4, ex(4, 1, .9, .05)), (189.2, ex(3, 2, .9, .15)), (190.7, ex(3, 2, .85, .45))), look=[(185, -.3), (185.8, .75)], gaze_y=K(t, (186, .3), (187, .05), (189.6, .05), (190.3, .25)), tilt=K(t, (188.8, 0), (189.8, 6)), up=K(t, (185.4, 6), (189.4, 6), (190.6, -3)), pose=(-108, 290, 108 + 144 * h, 290 - 262 * h + 16 * (188.2 < t < 189) * (t - 188.2)))
    return doc(push(o, t, 185.4, 191.4, 1.0, 1.10, (960, 540), (1040, 500)))


def s39(t):
    """Her window; across the street a man lifts his newspaper just as she starts to talk."""
    up = K(t, (195.7, 0), (196.3, 1), (198.0, 1))
    room = living(1, True, True) + couch(960, 520, 1100) + crossed(1210, 520 + 302 * .74, .74, 0)
    room += fig(t, COUPLE[1], 1210, 520, .74, K(t, (194.4, CALM), (195.4, ex(6, 1, 1, .05)), (196.8, ex(7, -2, .8, -.4))), half_=True, look=[(191, .2), (194.8, -.8), (197.4, .1)], pose=P4(t, (194.9, (-108, 200, 40, 170)), (195.5, (-190, 90, 40, 170)), (196.7, (-190, 90, 40, 170)), (197.5, (-100, 200, 60, 180))), talk=(195.2, 196.5), words=None)
    room += fig(t, COUPLE[0], 700, 520, .74, K(t, (195, CALM), (195.6, ex(3, 3, 1.05, 0))), sit=True, look=[(191, 0), (195.3, .5), (195.9, 0)], gaze_y=.3, pose=(-96, 130 - 70 * up, 96, 130 - 70 * up))
    room += move('<path d="M560,560 L700,582 L840,560 V772 L700,794 L560,772 Z" fill="#fffaf3"/><path d="M700,582 V794" stroke="#d9c9b4" stroke-width="5"/>' + "".join(R(580 + (a * 142), 606 + b * 28, 100, 9, "#8a7d70", 4) for a in range(2) for b in range(5)), 0, 10 - 170 * up)
    o = R(-50, -50, 2020, 1180, "#263a57") + E(420, 150, 38, 38, "#f4ead8") + glow(420, 150, 160, .4, "gb") + R(560, 60, 1500, 1100, "#5a4640") + "".join(f'<path d="M560,{y} H2000" stroke="#4e3c37" stroke-width="4"/>' for y in range(90, 1100, 46)) + "".join(R(x, y, 190, 250, "#2b3447", 6) + R(x + 90, y, 9, 250, "#4a3a35") for x, y in ((640, 110), (640, 520), (1690, 110), (1690, 520)))
    o += R(884, 184, 752, 536, P["wood"], 8) + f'<clipPath id="nb">{R(906, 206, 708, 492, "#fff")}</clipPath><g clip-path="url(#nb)">{cam(room, .62, 960, 600, dx=300, dy=-60)}</g>' + glow(1260, 460, 620, .32) + R(860, 716, 800, 24, P["wood_dark"], 6)
    fr = R(-90, -90, 2100, 120, P["wood"]) + R(-90, -90, 150, 1260, P["wood"]) + R(1862, -90, 150, 1260, P["wood"]) + R(700, 0, 22, 960, P["wood"]) + R(-90, 930, 2100, 240, P["wood_top"]) + R(-90, 930, 2100, 14, P["light"], 0, .3)
    q = lin(t, 191.4, 198.5)
    br = K(t, (197.4, 0), (197.8, 12), (198.3, -4))
    return doc(cam(o, 1 + .16 * q, 960 + 130 * q, 540 - 40 * q) + cam(fr, 1 + .04 * q, 960, 540) + move(back(LENA, 330, 520, 1.5), -40 * q, 2 * sin(t * 1.6) - br))


def s39b(t):
    """"But this was Jess.": her eyes come back to the photo on the fridge."""
    return doc(push(fridge(0), t, 198.5, 199.8, 2.0, 2.9, (1480, 510), (1535, 520)))


def s40(t):
    o = R(-50, -50, 2020, 1180, "url(#st_sky)") + R(-50, 640, 2020, 500, "#9cb98f") + R(240, 220, 1440, 430, "#c98f70") + '<path d="M760,220 L960,90 L1160,220 Z" fill="#b97d60"/>' + "".join(R(300 + i * 150, 290 + b * 170, 80, 110, "#fdeec9", 8) for i in range(9) if i not in (4,) for b in range(2)) + R(890, 420, 140, 230, "#765640", 60)
    for x, c in ((130, "#d9a441"), (1790, "#c96f65")):
        o += R(x - 16, 520, 32, 260, "#765640") + turn(E(x, 430, 170, 170, c) + E(x - 60, 380, 90, 90, _shade(c, .12)), 1.2 * sin(t * 1.1 + x), x, 640)
    o += '<path d="M700,1130 Q900,760 960,650 Q1040,780 1300,1130 Z" fill="#efe0c8"/>' + R(420, 790, 1080, 30, "#96745a", 8) + R(420, 690, 1080, 26, "#96745a", 8) + "".join(R(x, 700, 22, 260, "#5c4231") for x in (470, 1430))
    pt = K(t, (201.3, 0), (201.8, 1), (203.0, 1), (203.6, .3))
    shake = .22 * sin((t - 200.6) * 11) * bump(t, 200.7, 201.4, .2)
    o += fig(t, STUD[0], 780, 520, .78, K(t, (200.6, CALM), (201.0, ex(-1, 3, .8, .4)), (202.4, HAPPY), (203.2, LAUGH)), sit=True, look=.65 + shake, gaze_y=.25, tilt=5 + 4 * bump(t, 203, 205, .4), pose=(40 - 60 * (1 - pt), 120 + 60 * (1 - pt), 100 + 84 * pt, 190 - 110 * pt), talk=(201.2, 202.6), words=None)
    o += fig(t, STUD[1], 1060, 520, .78, K(t, (200.8, HAPPY), (201.8, ex(5, 4, 1.05, .2, .1)), (203.0, ex(4, 4, 1, .5)), (203.5, LAUGH)), sit=True, look=[(199, -.7)], tilt=K(t, (202.8, -5), (203.6, 5)), pose=(-130, 128 + 3 * sin(t * 2), 70, 210), held=lambda h, s: phone_held(h[0][0] - 20 * s, h[0][1] - 100 * s, s, .8))
    leaves = ""
    for i in range(16):
        x, y = (i * 251 + 30 * sin(t * 1.4 + i) + 18 * t) % 1960 - 20, (i * 167 + 60 * (t - 199)) % 900 - 40
        if not (680 < x < 1180 and y > 330):
            leaves += turn(f'<path d="M{x:.1f},{y:.1f} q14,-12 26,2 q-12,14 -26,-2 Z" fill="{("#d9a441", "#c96f65")[i % 2]}"/>', 40 * sin(t * 2 + i), round(x, 1), round(y, 1))
    return doc(push(o + leaves, t, 199.8, 205.3, 1.22, 1.08, (940, 600), (950, 560)), "relationships")


def s41(t):
    """Alone at the desk, shoulders low; a friend's message; she sits up and goes back to work lighter."""
    lit = K(t, (206.0, 0), (206.2, 1), (209.2, 1), (209.8, 0))
    ph = K(t, (206.5, 0), (207.0, 1), (209.0, 1), (209.4, 0))
    upr = K(t, (207.6, 0), (208.6, 1))
    e = K(t, (206.0, ex(4, -2, .5, -.2)), (206.6, ex(3, 1, .9, 0)), (207.5, ex(3, 4, .95, .7)), (209.6, ex(1, 1, .75, .4)))
    held = (lambda h, s: S.with_phone(h, s)) if 206.5 <= t < 209.4 else (lambda h, s: turn(R(h[1][0] - 6, h[1][1] - 40, 9, 70, "#e6b75a", 3), 30, *h[1]))
    wr = 14 * sin(t * 10) * (1 - ph) * (t > 210 or t < 206)
    o = walls(floor=860) + city_window(1180, 150, 440, 380, .0, True) + shelf(260, 330, 360) + picture(720, 170, 200, 150, "#8ba987") + glow(560, 560, 520, .7)
    o += fig(t, STUD[0], 860, 500 - 30 * upr, 1.0, e, half_=True, look=.25, gaze_y=.6, tilt=K(t, (206.4, -3), (207.5, 6), (209.5, 2)), nod=14 * (1 - upr), lean=4 * (1 - upr), up=-4 + 4 * upr, pose=(-70, 236, 96 - 36 * ph + wr, K(t, (206.2, 236), (206.5, 300), (207.0, 130), (209.0, 130), (209.4, 300), (209.8, 236))), held=held)
    o += R(330, 770, 1160, 34, P["wood_top"], 10) + R(370, 804, 1080, 300, P["wood"]) + R(460, 560, 12, 208, P["wood_dark"]) + '<path d="M420,570 l40,-70 h60 l40,70 Z" fill="#ffe2a0"/>' + f'<path d="M{850},{762} l190,-6 l14,14 h-216 Z" fill="#fffaf3"/>' + R(1120 + 60 * (1 - upr), 744, 220, 26, "#c96f65", 4) + R(1134 + 60 * (1 - upr), 720, 190, 24, "#4f86a8", 4) + mug(640, 768, t, 1, .9)
    return doc(push(o + (glow(930, 560, 240, .28 * lit, "gb") if lit else ""), t, 205.3, 213.2, 1.02, 1.16, (940, 540), (920, 520)), "happiness")


def s42(t):
    """Midnight, one line between them, and they are close."""
    snap = K(t, (213.6, 0), (214.3, 1), (215.3, 1), (215.9, .55))
    lit = K(t, (215.4, .12), (215.7, .34))
    no = .3 * sin((t - 216.7) * 12) * bump(t, 216.7, 217.6, .2)
    el = K(t, (215.4, ex(0, 0, .45, .2)), (215.9, ex(3, 4, .95, .5)), (216.7, ex(1, 3, .8, .3)), (217.8, ex(3, 4, .7, .9)))
    a = R(-50, -50, 2020, 1180, "#26344c") + R(180, 380, 1100, 460, "#4a4368", 50) + R(400, 450, 660, 210, "#cfc6e2", 80) + fig(t, LENA, 740, 620, 1.05, el, half_=True, look=.2 + no, gaze_y=.7, tilt=10, pose=(-60 + 40 * bump(t, 216.0, 216.6, .3), 170 - 40 * bump(t, 216.0, 216.6, .3), 34, 120), held=S.with_phone) + '<path d="M100,850 Q740,760 1420,850 V1130 H100 Z" fill="#5f6fa0"/><path d="M100,850 Q740,760 1420,850" stroke="#8ea0cc" stroke-width="18" fill="none"/>' + glow(790, 680, 400, lit, "gb")
    ha = K(t, (217.6, 0), (218.0, 1))
    ej = K(t, (214.6, ex(2, 5, 1, .6)), (215.8, ex(4, 5, 1.05, .5)), (217.5, ex(5, 5, 1.1, .4)), (217.9, LAUGH))
    b = walls(floor=860) + floor_lamp(500, 900, True) + '<path d="M1000,980 L1110,110 M1600,980 L1490,110" stroke="#96745a" stroke-width="22"/>' + R(860, 756, 880, 24, "#96745a", 6) + S.blue_painting(880, 175, 837, 581, False)
    b += fig(t, JESS, 670, 380, .86, ej, look=[(213, .6), (215.5, .15)], gaze_y=K(t, (215.3, 0), (215.9, .7), (217.6, .7), (217.9, 0)), tilt=4 - 16 * ha, nod=-12 * ha, up=8 * ha, pose=(-108, 292, 108 + 30 * snap, 250 - 240 * snap + 60 * (snap < 1) * (t > 215.5)), held=lambda h, s: turn(R(h[1][0] - 24, h[1][1] - 74, 62, 116, "#2a2f3a", 12), 4, *h[1]))
    b += move("".join(E(630 + dx, 520 + dy, q, q * .8, "#5b9bc4") for dx, dy, q in ((0, 0, 13), (44, 60, 9), (70, 20, 7))), 0, -8 * ha * .86)
    if 214.75 < t < 215.0:
        b += R(-300, -300, 2600, 1800, "#ffffff", 0, .35 * (1 - (t - 214.75) / .25))
    q = lin(t, 213.2, 218.8)
    return doc(half(cam(a, 1 + .06 * q, 740, 560, dx=-480), 0, "ha") + half(cam(b, .78 + .05 * q, 1100 - 40 * q, 520, dx=480, dy=-30), 960, "hb") + R(953, 0, 14, 1080, "#fffaf3"), "relationships")


# ------------------------------------------------------------------------------------------------ the kitchen floor
def sitter(t, e, seed="lena-floor", **kw) -> str:
    x, y = SPOT
    return crossed(x, y + 302 * .72, .72, 0) + fig(t, LENA, x, y, .72, e, half_=True, seed=seed, **kw)


def doorway(warm, who="", ghost=0.0, open_=0.0) -> str:
    o = R(-446, 124, 432, 726, P["trim"]) + f'<clipPath id="dw">{R(-420, 150, 380, 700, "#fff")}</clipPath><g clip-path="url(#dw)"><g transform="translate(-628,146) scale(.8)">{hall(False, open_, True)}' + (f'<g opacity="{ghost:.3f}">{who}</g>' if ghost > .01 else "") + "</g>"
    o += R(-420, 150, 380, 700, "#22304a", 0, round(.62 * (1 - warm), 3)) + (glow(-240, 380, 460, .14 * warm)) + "</g>"
    return o + (f'<path d="M-420,850 H-40 L420,1400 H-520 Z" fill="#ffd48a" opacity="{.34 * warm:.3f}"/>' + glow(-60, 700, 700, .24 * warm) if warm > .01 else "")


def room(t, fig_, warm=0.0, k=.95, c=(440, 590), light=.5, tint=None, to=.3, phone=True, lit=.35, extra="", who="", ghost=0.0, open_=0.0, mood=None):
    o = kitchen(True, light) + doorway(warm, who, ghost, open_) + (counter_phone(True, lit) if phone and lit > .01 else phone_flat(604) if phone else "") + fig_ + extra
    return doc(cam(o, k, *c), mood, tint, to)


SHINE = E(760, 985, 120, 10, "#fff", .45) + E(330, 1010, 140, 11, "#fff", .4)


def s43(t):
    x, y1 = SPOT
    y = K(t, (218.8, 392), (219.95, y1 + 8), (220.2, y1), fn=lambda u: u * u * (3 - 2 * u))
    s = .72
    e = K(t, (219.2, ex(5, -1, .6, -.1)), (220.6, SMALL), (221.6, ex(5, 0, .8, -.05)), (226.8, SMALL), (227.6, ex(8, -1, .8, -.2)))
    kw = dict(look=[(218, 0), (224.7, -.7), (226.4, 0), (227.0, .45), (227.7, .1)], gaze_y=K(t, (220.4, .4), (221.4, .75), (222.4, .75), (223.3, 0), (226.7, 0), (227.2, -.3), (227.5, -.3), (227.9, .6)), tilt=K(t, (222, 0), (223, 4), (224.7, -5), (226.4, 0)), up=K(t, (218.8, 6), (220.0, 14), (220.9, -5), (222.4, 0), (226.9, 8), (228, 3)),
              pose=P4(t, (219.0, (-140, 250, 140, 250)), (220.3, (-120, 270, 120, 270))), seed="lena-floor")
    if y < y1 - 46:
        q = K(t, (218.8, 0), (219.8, 1))
        f = fig(t, HOME, x, y, s, e, feet=[(x + d * (64 + 20 * q) * s, 372 + 736 * s) for d in (-1, 1)], ground=372 + 772 * s, **kw)
    else:
        f = crossed(x, y + 302 * s, s, 0) + fig(t, LENA, x, y, s, e, half_=True, **kw)
    q = K(t, (220, 0), (228.7, 1), fn=lambda u: u)
    return room(t, f, .25, .95 + .10 * q, (440, 590 + 20 * q), tint="#cfd9e4", to=.28, extra=SHINE)


def s44(t):
    """Last Friday comes in on the left, and her own hands open."""
    warm = K(t, (229.3, .25), (231.4, 1))
    go = 232.9
    up = M.drop_home(t, 231.9, go, 234.6)
    f = K(t, (go + .08, 0), (go + .9, 1))
    g = fig(t, LENA, K(t, (230.6, 540), (231.7, 500)), 372, .70, K(t, (231.6, ex(2, -1, .7, .12)), (232.3, M.BREATH), (233.1, M.BREATH), (233.6, REST), (235, FINALLY)), up=up, nod=-2 + 12 * f, sink=9 * f, tilt=6 * f, seed="ghost")
    o = K(t, (231, 0), (233, 1))
    me = sitter(t, K(t, (229.4, ex(5, 0, .85, 0)), (231.6, ex(4, 1, .9, .2)), (233.4, SOFT), (235.2, SOFT)), look=[(228, 0), (229.6, -.8)], tilt=-2 - 5 * o, up=K(t, (232, 3), (234, -5)), pose=(-120 - 12 * o, 270 - 10 * o, 120 + 12 * o, 270 - 10 * o))
    return room(t, me, warm, 1.05, (440, 610), light=.4 + .3 * warm, tint="#cfd9e4", to=.28 * (1 - warm), lit=.35 - .3 * warm, who=g, ghost=K(t, (230.5, 0), (231.3, .95)), open_=K(t, (230.5, .4), (231.9, 0)))


def s45a(t):
    """The end of that dinner: he is about to ask to meet again. Her smile stays, but it stops moving."""
    o = restaurant(t, 1410)
    ask = K(t, (238.7, 0), (239.7, 1))
    nod = 9 * abs(sin((t - 241.6) * 9)) * bump(t, 241.7, 242.8, .2)
    o += fig(t, LENA, 700, 520, 1.0, K(t, (237.6, HAPPY), (238.4, ex(3, 3, .8, .8)), (239.8, ex(7, 2, 1, .62)), (241.5, ex(8, 1, 1.02, .6)), (242.9, ex(9, 0, .95, .5))), half_=True, look=[(236, .7), (240.2, .3), (241.4, .65), (243.0, .1)], gaze_y=K(t, (240, 0), (240.4, .4), (241.2, 0), (243, .5)), tilt=-5 * ask, lean=-5 * ask, nod=nod, up=K(t, (238.8, 0), (240, 14)), pose=(-60, 196, 74, 196))
    o += fig(t, MAN, 1180 - 26 * ask, 520, 1.0, K(t, (237.6, LAUGH), (238.4, CALM), (239.4, ex(6, 5, 1.05, .5)), (242.6, ex(6, 5, 1.05, .5)), (243.2, HAPPY)), half_=True, look=-.8, tilt=-5 * ask, lean=-7 * ask, pose=(-100 - 50 * ask, 186 - 6 * ask, 60, 190), talk=(239.3, 241.2), words=None)
    g = K(t, (241.0, 0), (242.2, 1))
    o += R(330, 726, 1260, 34, "#96745a", 12) + R(370, 760, 1180, 330, "#765640") + candle(t, 958, 726, 66)
    o += f'<path d="M{690 + 26 * g},734 L{742 + 14 * g},{690 - 8 * g} L770,{712 - 20 * g} L{800 - 10 * g},{684 - 6 * g} L{832 - 26 * g},730 Z" fill="#fffaf3"/><path d="M742,690 L752,730 M800,684 L786,730" stroke="#d9c9b4" stroke-width="4"/>' + _hand(774, 708 + 5 * g, 1.25 - .1 * g, LENA["skin"], 20, 1) + E(560, 724, 100, 13, "#fffaf3") + E(1370, 724, 110, 14, "#fffaf3")
    return doc(push(o, t, 236.3, 243.8, 1.28, 1.44, (930, 500), (900, 520)), "relationships")


def s45b(t):
    w = sin((t - 244.3) * 2 * pi / 1.0) * bump(t, 244.4, 245.5, .25)
    h = K(t, (243.9, 0), (244.3, 1), (245.6, 1), (246.2, 0))
    me = sitter(t, K(t, (244.2, ex(6, 1, .9, .05)), (244.8, ex(4, 2, .85, .3)), (246.2, SOFT)), look=[(243, .1), (245.8, -.7)], gaze_y=.1, tilt=K(t, (244, 0), (244.5, 5), (245.0, -5), (246, -6)) if t < 246 else -6, up=K(t, (243.8, 6), (246, 6), (247, -4)), pose=(-120, 270, 120 - 24 * h, 270 - 130 * h + 14 * w))
    return room(t, me, .85, lin(t, 243.8, 248.5, 1.66, 1.8), (520, 750), light=.7, lit=.1)


def s46(t):
    """The same picture, cold. She waits; nobody comes in."""
    a = K(t, (252.9, 0), (253.7, 1))
    wait = [(248, -.8), (252.4, -.1), (254.0, -.8), (254.7, -.45), (254.95, -.8), (255.2, -.5)]
    e = K(t, (249.8, SMALL), (251.4, ex(7, 1, 1, .05)), (252.4, SMALL), (254.4, ex(6, -2, .7, -.25)))
    kw = dict(look=wait, gaze_y=K(t, (252.3, 0), (252.7, .7), (253.7, .7), (254.1, 0)), tilt=-3, lean=K(t, (252.8, 0), (253.4, 4), (254.0, 0)), up=K(t, (249, 4), (251.4, 9), (252.4, 0), (254.6, -4)), pose=(-120, 270, 60 + 110 * bump(t, 253.0, 254.0, .6), 236 + 44 * bump(t, 253.0, 254.0, .6)), held=sponge(1, 0, 100) if a < 1 else None)
    f = sitter(t, e, **kw)
    down = R(676, 944, 74, 30, "#e6b75a", 10) if a >= 1 else ""
    return room(t, f'<g transform="translate(0,1850) scale(1,-1)" opacity=".13">{f}</g>' + f, 0, lin(t, 248.5, 255.7, 1.05, .95), (440, 610), light=.15, tint="#aebfd0", to=.5, lit=.5, extra=down)


def s47a(t):
    me = sitter(t, K(t, (256.2, ex(6, -1, .75, -.15)), (257.0, ex(8, 1, 1.02, -.15))), look=[(255, -.4), (256.7, .5)], gaze_y=K(t, (256.6, .3), (257.2, -.8)), tilt=K(t, (256.6, 0), (257.4, 5)), up=K(t, (256.6, 0), (257.6, 14)))
    return room(t, me, 0, lin(t, 255.7, 258.9, 1.45, 1.6), (570, 720), light=.2, tint="#aebfd0", to=.42, lit=.6, extra=R(676, 944, 74, 30, "#e6b75a", 10))


def s47b(t):
    """Jess on the opening night: the smile goes, she breathes in, her lips part. No word."""
    e = K(t, (259.1, ex(3, 3, .8, .6)), (259.9, ex(7, -1, .95, .05)), (260.7, ex(9, -3, .95, -.22)), (261.0, ex(9, -3, .95, -.2, .24)))
    o = R(-50, -50, 2020, 1180, "#efe6da") + blur(S.blue_painting(110, -330, 1700, 1180)) + '<path d="M860,-50 H1060 L1500,1130 H420 Z" fill="#fff4dc" opacity=".2"/>' + fig(t, JESS, 960, 600, 1.75, e, half_=True, look=[(258, .3), (259.5, -.1)], gaze_y=.1, tilt=K(t, (259.3, 2), (260.4, -4)), up=K(t, (260.3, 0), (261.1, 12)))
    return doc(push(o, t, 258.9, 261.4, 1.0, 1.08, (960, 540), (960, 520)))


def s47c(t):
    me = sitter(t, K(t, (261.4, ex(8, -1, .5, -.2)), (261.7, ex(8, -2, .03, -.22))), look=K(t, (261.4, .3), (261.9, -.1)), tilt=6, nod=12 * K(t, (261.4, 0), (262, 1)), up=6)
    return room(t, me, 0, lin(t, 261.4, 262.4, 1.7, 1.74), (570, 740), light=.2, tint="#aebfd0", to=.42, lit=.4)


def s48a(t):
    """She reaches up without looking, finds the phone, brings it down to her lap."""
    reach, lap = K(t, (263.9, 0), (264.8, 1)), K(t, (265.4, 0), (266.3, 1))
    X, Y = (650 - SPOT[0]) / .72, (636 - SPOT[1]) / .72
    feel = 9 * sin(t * 9) * bump(t, 264.8, 265.3, .2)
    r = (120 + (X - 120) * reach + (30 - X) * lap + feel, 270 + (Y - 270) * reach + (190 - Y) * lap)
    on = t < 265.35
    held = None if on else (lambda h, s: turn(R(h[1][0] - 22 * s * lap - 8 * s, h[1][1] - 80 * s, (16 + 48 * lap) * s, 112 * s, "#2a2f3a", (6 + 5 * lap) * s), -86 + 80 * lap, *h[1]))
    me = sitter(t, K(t, (263.4, ex(8, -2, .1, -.2)), (264.4, ex(6, 0, .6, -.05)), (265.6, ex(5, 1, .85, 0))), look=[(262, -.1), (265.7, .2)], gaze_y=K(t, (264, .2), (265.4, .2), (266, .8)), tilt=K(t, (263.8, 4), (264.8, -4), (266, 2)), up=K(t, (263, 0), (263.7, 12), (264.6, 2)), pose=(-110, 272, *r), held=held)
    return room(t, me, 0, lin(t, 262.4, 266.6, 1.3, 1.42), (560, 700), light=.3, tint="#cfd9e4", to=.35, lit=.4 if on else 0, phone=on)


def s48b(t):
    y = K(t, (266.6, 900), (267.4, 760), (268.0, 760), (268.5, 880), (269.2, 880), (270.0, 640), (270.4, 640), (270.7, 700))
    press = bump(t, 270.0, 270.4, .15)
    ring = "".join(f'<circle cx="940" cy="620" r="{92 + 90 * ((t * 1.4 + i * .5) % 1):.1f}" stroke="#8ba987" stroke-width="7" fill="none" opacity="{.7 * (1 - (t * 1.4 + i * .5) % 1):.2f}"/>' for i in range(2)) if t > 270.15 else ""
    inner = head_row("Jess", "#c96f65") + bubble(690, 240, "Stuck at work.|Another day?", size=44) + ring + scaled(E(940, 620, 92, 92, "#7a9a76" if press > .5 else "#8ba987") + '<path d="M902,592 q-4,-16 14,-22 l16,30 l-12,14 q10,24 34,34 l14,-12 l28,18 q-6,18 -24,16 q-58,-14 -70,-78 Z" fill="#ffffff"/>', 940, 620, 1 - .08 * press) + (txt(940, 480, "Calling...", 46) if t > 270.2 else txt(940, 770, "Call", 46))
    return doc(push(R(-50, -50, 2020, 1180, "#6f7d8c") + glow(940, 520, 900, .4, "gb") + handset(inner, thumb=(900, y)), t, 266.6, 271, 1.0, 1.1, (960, 560), (950, 600)))


# ------------------------------------------------------------------------------------------------ the call
def split(t, le, je, lk, jk, a0, b0, line=0.0) -> str:
    q = lin(t, a0, b0)
    a = kitchen(True, .5) + sitter(t, le, pose=lk.pop("pose", (-120, 270, 84, -62)), held=S.ear(0), **lk)
    b = store() + fig(t, JESS, 860, 540, .84, je, pose=jk.pop("pose", (-108, 292, 84, -62)), held=S.ear(0), **jk) + R(300, 840, 1200, 40, "#96745a", 8) + R(300, 880, 1200, 300, "#765640") + R(420, 770, 150, 72, "#d9b98c", 6)
    return doc(half(cam(a, 1.35 + .12 * q, 580, 730 - 10 * q, dx=-480), 0, "ha") + half(cam(b, 1.25 + .12 * q, 860, 560 - 10 * q, dx=480), 960, "hb") + R(953, 0, 14, 1080, "#fffaf3"))


def s49(t):
    le = K(t, (273.0, ex(6, 1, .95, 0)), (274.6, SMALL), (276.2, ex(8, -1, .7, -.2)), (277.8, ex(9, -2, .5, -.25)))
    je = K(t, (271.4, ex(3, 2, 1, .1)), (272.6, ex(1, 1, .8, -.1)), (275.8, ex(1, 1, .75, -.25)), (278.2, ex(-1, 0, .7, -.3)))
    return split(t, le, je, dict(look=[(271, .3), (276.4, -.1)], gaze_y=K(t, (272, 0), (274, .4), (276.6, .7)), tilt=5, up=K(t, (271, 12), (276, 8), (278, 2)), talk=(271.2, 276.0), pose=(-120 + 50 * bump(t, 273.2, 274.8, .5), 270 - 90 * bump(t, 273.2, 274.8, .5), 84, -62)), dict(look=[(271, .3), (272.2, -.2), (278.1, .3)], gaze_y=.2, tilt=5, up=K(t, (271, 0), (275.6, 8), (276.6, 0)), talk=(276.7, 278.1)), 271, 279.4)


def call(t, e, k, c, to=.2, hand=(-120, 270), **kw):
    return room(t, sitter(t, e, pose=(*hand, 84, -62), held=S.ear(0), **kw), 0, k, c, tint="#dfe4ea", to=to, phone=False)


def s50(t):
    e = K(t, (280.2, ex(7, 0, .85, -.05)), (281.0, ex(9, -2, .6, -.2)), (283.0, ex(8, -1, .55, -.12)), (284.5, ex(8, 0, 1, -.05)))
    return call(t, e, lin(t, 279.4, 286.4, 1.95, 2.2), (600, 740), .3, (-52 + 10 * sin(t * 3), 224 + 5 * sin(t * 3)), look=[(279, -.35), (284.4, .15)], gaze_y=K(t, (280.4, .3), (281, .8), (284, .8), (284.6, 0)), tilt=K(t, (281, 6), (284.4, 6), (285, 0)), up=K(t, (280.4, 4), (281.0, 14), (282.6, 8), (284.2, 10), (286, -2)), talk=(279.4, 285.9))


def s51(t):
    look = [(286, -.2), (286.7, -.85), (287.5, .8), (288.5, -.35)]
    o = gallery() + E(800, 960, 130, 24, "#fff4dc", .85) + fig(t, JESS, 960, 350, .76, K(t, (286.8, ex(4, 3, 1, .5, .15)), (287.6, ex(6, 3, 1.08, .3)), (288.8, ex(8, 0, 1, .02))), look=look, gaze_y=K(t, (288.5, 0), (288.9, .5)), tilt=-3, up=5, pose=(-108, 292, 30, 90 + 20 * K(t, (288.6, 0), (289.2, 1))), held=lambda h, s: R(h[1][0] - 40, h[1][1] - 46, 78, 54, "#fffaf3", 4))
    o = push(o, t, 286.4, 289.8, 1.0, 1.07, (960, 540), (960, 500))
    for i, x in enumerate((150, 430, 1180, 1470, 1760)):
        o += move(back(GUEST[i], x, 700, 1.05), 0, 3 * sin(t * 1.5 + i * 1.3))
    return doc(o + glow(800, 940, 260, .55 + .25 * lin(t, 286.4, 289)), "loneliness")


def s52(t):
    e = K(t, (290.0, ex(-3, 0, .75, -.32)), (290.5, ex(-2, 0, .8, -.25)), (292.0, ex(2, -1, .75, -.25)))
    o = cam(store(), 1.4, 960, 450) + fig(t, JESS, 1000, 590, 1.45, e, look=K(t, (290.2, .4), (290.6, 0), (292.0, 0), (292.4, .3)), gaze_y=.2, tilt=4, up=K(t, (289.8, 4), (290.4, 12), (291.8, 0)), pose=(-20, 220, 84, -62), held=S.ear(0), talk=(290.6, 292.1))
    return doc(push(o, t, 289.8, 292.6, 1.0, 1.06))


def s53(t):
    w = K(t, (292.8, .3), (293.4, 1), (296.6, 1), (297.7, .35))
    hx, hy = -120 - (92 + 16 * sin(t * 5)) * w, 270 - (200 + 26 * sin(t * 5 + 1)) * w
    return call(t, K(t, (293, ex(6, 2, .95, 0)), (296.4, ex(6, 2, .95, -.05)), (297.6, ex(6, 0, .8, -.15))), lin(t, 292.6, 297.7, 1.55, 1.68), (570, 760), .3, (hx, hy), look=[(292, -.5), (294.8, .1), (296, -.4)], tilt=-4 + 3 * sin(t * 1.8), up=6, talk=(292.8, 297.2), words=None)


def s54(t):
    o = gwindow(exit_=False) + E(1290, 930, 150, 30, "#fff4dc", .9) + glow(1290, 900, 310, .55 + .4 * lin(t, 297.7, 300.4))
    for x, g, e in ((690, 4, CALM), (880, 3, HAPPY), (1070, 2, CALM), (1510, 1, CALM), (1700, 0, HAPPY)):
        o += fig(t, GUEST[g], x, 380, .68, e, look=-.5)
    return doc(push(o, t, 297.7, 301.2, 1.0, 1.12, (960, 540), (1080, 540)) + move(back(JESS, 330, 480, 1.35), -50 * lin(t, 297.7, 301.2), 3 * sin(t * 1.5) + 8 * K(t, (300.2, 0), (300.9, 1))), "loneliness")


def s55(t):
    h = K(t, (301.6, 1), (302.8, 0))
    e = K(t, (301.4, ex(6, 2, .9, -.05, .25)), (302.5, ex(7, 0, .85, -.12)), (303.4, ex(7, -1, .55, -.1)), (304.3, ex(6, -1, .75, .02)))
    return call(t, e, lin(t, 301.2, 305.4, 2.4, 2.65), (585, 705), .2, (-120 - 40 * h, 270 - 120 * h), look=-.1, gaze_y=K(t, (302, .1), (303, .7)), tilt=K(t, (302, 0), (303.4, 5)), up=K(t, (301.4, 8), (303.2, -4)), nod=3 * bump(t, 304.4, 304.9, .3), talk=(304.3, 305.2))


def s56(t):
    """One take. Nobody hangs up."""
    le = K(t, (306, ex(5, 0, .6, 0)), (309.0, ex(6, 1, .85, 0)), (311.0, ex(7, 1, .9, -.08)), (311.4, ex(8, 0, .03, -.12)), (312.2, ex(8, 0, .03, -.12)), (312.6, ex(7, 0, .55, -.05)), (314.6, ex(5, 1, .7, .15)), (316.6, ex(5, 2, .85, .3)))
    je = K(t, (306, ex(3, 0, .6, 0)), (308.2, ex(3, 1, .85, 0)), (310.4, ex(4, 3, .95, 0)), (313.9, ex(6, 5, 1.05, 0)), (314.6, ex(1, 4, .8, .3)), (315.6, ex(2, 2, .7, .18)), (316.8, ex(2, 2, .8, .22)))
    tr = K(t, (305.8, 0), (306.4, 1), (310.8, 1), (311.4, 0))
    return split(t, le, je, dict(look=[(305, .2), (306.0, -.35), (311.0, .1), (315.8, .35)], gaze_y=K(t, (305.6, .2), (306.1, .8), (308.8, .8), (309.2, .2), (315, .3)), tilt=6, nod=8 * bump(t, 311.3, 312.4, .3), up=K(t, (305, 0), (310.8, 0), (311.3, 9), (313.2, 0)), pose=(-150 + 20 * tr * sin(t * 2.4), 272 + 8 * tr * math.cos(t * 2.4), 84, -62), talk=(312.2, 313.6)),
                 dict(look=[(305, -.1), (306.2, -.45), (308.4, .1), (314.4, -.4), (315.7, 0)], gaze_y=K(t, (306, .1), (306.5, .7), (308.2, .7), (308.6, .1)), tilt=-5, up=K(t, (313.6, 0), (314.0, 6), (315.0, -4)), pose=(-150 + 12 * tr * sin(t * 5), 262, 84, -62), talk=(308.4, 310.5) if t < 312 else (314.0, 316.8)), 305.4, 317.1)


# ------------------------------------------------------------------------------------------------ the viewer
W = S.WOMAN


def her(t, open_=0.0, lit=1.0) -> str:
    return S.her_hall(lit=lit) + (S.door(760, 880, open_, c="#e6b75a") if open_ > .001 else "")


def s58(t):
    """The one who looked so at home there comes home too, and her shoulders drop."""
    go = 318.45
    up = K(t, (317.7, 0), (318.2, 28)) - (34 * K(t, (go, 0), (go + .65, 1), fn=fall) if t > go else 0)
    f = K(t, (go + .08, 0), (go + .8, 1))
    x = K(t, (317.1, 950), (317.6, 925))
    o = her(t, K(t, (317.1, .35), (317.5, 0))) + fig(t, W, x, 372, .72, K(t, (317.7, POLITE), (318.2, M.BREATH), (318.5, M.BREATH), (318.9, REST)), up=up, nod=11 * f, tilt=5 * f, sink=8 * f) + move(S.bag(x, 372, .72), 0, -.72 * up)
    return doc(push(o, t, 317.1, 320.9, 1.16, 1.24, (900, 520)), "happiness")


def s59(t):
    bz = bump(t, 324.75, 325.7, .1)
    cov = K(t, (325.6, 0), (326.1, 1))
    e = K(t, (321.2, REST), (321.9, CALM), (322.8, CALM), (323.3, ex(3, 3, .85, .75)), (324.8, ex(3, 3, .85, .7)), (325.2, ex(7, 1, 1, .05)), (327.4, ex(6, 1, .9, .08)))
    o = her(t) + fig(t, W, 925, 372, .72, e, look=[(320, 0), (322.6, -.8), (325.0, .45), (326.7, -.75), (327.5, .4)], gaze_y=K(t, (324.9, 0), (325.3, .8), (326.6, .8), (326.9, 0), (327.4, 0), (327.7, .8)), tilt=K(t, (322.6, 0), (323.4, -4), (325, -4), (325.6, 3)), up=K(t, (320.9, -6), (324.9, -4), (325.3, 14), (327, 9)), pose=(-108, 290, 108 - 30 * cov, 290 - 28 * cov))
    o += move(S.bag(925, 372, .72), 4 * sin(t * 90) * bz, 0) + (glow(1012, 556, 140, .85 * max(bz, .35 * (t > 325.6)), "gb") if t > 324.7 else "") + (_hand(982, 560, .86, W["skin"], 10, 1) if cov > .85 else "")
    return doc(push(o, t, 320.9, 328, 1.24, 1.46, (900, 520), (820, 500)), "relationships")


def s60a(t):
    """She takes it out, reads the name (we don't), and lifts it to her ear."""
    q = K(t, (331.0, 0), (331.7, 1))
    e = K(t, (328.8, ex(6, 1, .85, -.05)), (330.4, ex(7, 0, .8, -.05)), (331.2, ex(6, 1, .9, .1)), (332.4, ex(6, 2, .95, .3)))
    held = (lambda h, s: S.ear(0)(h, s)) if q > .75 else (lambda h, s: S.with_phone(h, s))
    o = her(t, lit=.6) + R(1500, 612, 78, 88, "#96745a", 16) + fig(t, W, 1380, 462, .72, e, sit=True, look=[(328, .1), (331.2, -.45)], gaze_y=K(t, (330.9, .8), (331.4, .1)), tilt=4, up=K(t, (328, 4), (330.3, 4), (330.8, 13), (332.2, 0)), pose=(-60, 230, 34 + 50 * q, 120 - 182 * q), held=held) + (glow(1405, 545, 200, .24 * (1 - q), "gb") if q < 1 else "")
    return doc(push(o, t, 328, 333.1, 1.32, 1.5, (1200, 560), (1300, 560)), "relationships")


def s60b(t):
    """After the call: two uneven breaths, and the phone goes to the floor face up."""
    a = K(t, (336.6, 0), (337.5, 1))
    up = K(t, (333.6, 0), (334.2, 12), (334.7, 5), (335.0, 8), (335.9, -5))
    e = K(t, (334, ex(6, 0, .7, -.05, .05)), (334.8, ex(6, 0, .55, 0, .12)), (336, ex(5, 0, .7, .08)), (338, ex(4, 1, .8, .14)))
    ph = lambda k: f'<g transform="translate(700,955) skewX(-28)">{R(0, 0, 120, 46, "#2a2f3a", 10)}{R(6, 5, 108, 34, "#4a5a6a", 6)}{R(6, 5, 108, 34, "#7f9ab0", 6, round(K(t, (337.8, 1), (338.4, 0)), 3))}</g>'  # noqa: E731
    held = None if a >= 1 else (lambda h, s: turn(R(h[1][0] - 22 * s * (1 - a), h[1][1] - 74 * s, (64 - 34 * a) * s, 112 * s, "#2a2f3a", 11 * s), 6 + 80 * a, *h[1]))
    me = sitter(t, e, look=[(333, .1), (336.7, .45), (337.9, -.2)], gaze_y=K(t, (336, .75), (337.6, .8), (338.2, .1)), tilt=5, lean=7 * bump(t, 336.9, 337.7, .5), up=up, pose=(-110, 272, 20 + 150 * a - 40 * K(t, (337.7, 0), (338.3, 1)), 190 + 82 * a), held=held)
    return room(t, me, .3, lin(t, 333.1, 338.8, 1.42, 1.3), (590, 740), tint="#dfe4ea", to=.2, phone=False, extra=ph(1) if a >= 1 else "")


# ------------------------------------------------------------------------------------------------ Sunday
CROSS = (46, 118, -46, 132)


def s61(t):
    a, b = K(t, (339.0, 0), (343.2, 1), fn=lambda u: 1 - (1 - u) ** 1.6), K(t, (345.1, 0), (345.8, 1))
    d = 480 * a + 200 * b
    x = 2010 - d
    amp = K(t, (339, 1), (342.6, 1), (343.2, 0), (345.0, 0), (345.2, 1), (345.6, 1), (345.85, 0))
    o = gallery(day=True) + fig(t, JESS, 1010, 350, .74, K(t, (343, ex(-1, 1, .85, -.1)), (344.6, ex(1, 1, .85, -.08))), look=[(338, -.35), (344.3, .25), (345.9, -.2)], tilt=2, lean=1.5, pose=CROSS)
    o += walk(t, LENA, x, 350, .74, K(t, (342, SMALL), (345, ex(7, 0, .9, -.05))), d, amp, -1, look=-.75, up=K(t, (342.8, 3), (344.2, 11), (346, 6)))
    return doc(push(o, t, 338.8, 346.7, 1.0, 1.10, (980, 540), (1040, 510)), "reflection")


def s62(t):
    """Seen from the painting. Small looks that miss each other, until "awkward"."""
    ll = [(346, 0), (346.9, .15), (349.6, .7), (350.5, 0), (352.7, .55), (353.9, .2)]
    jl = [(346, 0), (351.1, -.7), (352.0, 0), (353.2, -.55), (354.1, -.1)]
    le = K(t, (348.4, ex(7, 0, .95, 0)), (349.4, ex(8, 1, 1, -.02)), (352.4, ex(7, 1, .95, 0)), (353.7, ex(6, 3, .85, .4)))
    je = K(t, (350.8, ex(-1, 1, .85, -.08)), (352.6, ex(1, 1, .9, -.03)), (353.9, ex(2, 3, .8, .25)))
    bg = blur(cam(gwindow(True), 1.2, 960, 500))
    gy = lambda ks: K(t, *ks)  # noqa: E731
    o = fig(t, LENA, 740, 510, 1.15, le, look=ll, gaze_y=gy([(349.4, -.4), (349.7, 0), (350.4, 0), (350.8, -.4), (352.6, -.4), (352.9, 0)]), tilt=K(t, (352.6, 0), (353.6, 4)), up=K(t, (346.7, 9), (353.4, 6), (354.2, -2)), talk=(346.7, 348.4) if t < 350 else (352.5, 353.9))
    o += fig(t, JESS, 1200, 500, 1.15, je, look=jl, gaze_y=gy([(351.0, -.4), (351.3, 0), (351.9, 0), (352.3, -.4), (353.1, -.4), (353.4, 0)]), pose=CROSS, talk=(348.8, 349.4))
    return doc(push(bg + o, t, 346.7, 354.4, 1.0, 1.08) + glow(960, 1150, 900, .20 + .04 * sin(t), "gb"), "reflection")


def s63(t):
    """"It is." The fingers let go, one arm falls, then the other, and points at the corner."""
    u1, u2, pt = K(t, (355.4, 0), (355.9, 1)), K(t, (355.65, 0), (356.2, 1)), K(t, (356.35, 0), (356.95, 1))
    lx, ly = 46 + (-108 - 46) * u2 + (-214 + 108) * pt, 118 + 172 * u2 - 44 * pt - 30 * sin(pi * pt)
    rx, ry = -46 + 154 * u1, 132 + 160 * u1
    je = K(t, (354.6, ex(1, 1, .85, 0)), (355.4, ex(2, 1, .7, .1)), (356.8, ex(2, 3, .95, .3)), (360.4, ex(2, 3, .85, .45)))
    up = K(t, (354.9, 0), (355.3, 10), (356.1, -6))
    o = gallery(False, day=True, left=False) + R(-300, 52, 1500, 700, "#efe6da") + S.blue_painting(150, 105, 895, 622)
    o += fig(t, LENA, 1600, 392, .90, K(t, (356.8, ex(6, 1, .95, 0)), (357.8, ex(4, 5, 1.05, .12)), (360.2, ex(5, 3, .95, .4))), look=-.8, gaze_y=K(t, (356.9, 0), (357.3, .35)), lean=-3 * pt, tilt=-4 * pt, up=5 - 5 * pt)
    o += fig(t, JESS, 1290, 380, .92, je, look=[(354, .3), (355.2, -.2), (356.4, -.8), (359.4, .5), (360.6, -.75)], up=up, tilt=K(t, (359, 0), (359.8, 5)), pose=(lx, ly, rx, ry), talk=(354.4, 355.1) if t < 356 else (357.1, 360.6))
    return doc(push(o, t, 354.4, 361.2, 1.0, 1.10, (960, 540), (1040, 520)), "reflection")


def s64(t):
    a, b = K(t, (361.4, 0), (362.3, 1)), K(t, (361.95, 0), (362.8, 1))
    o = R(-50, -50, 2020, 1180, "#efe6da") + S.blue_painting(0, -232, 1400, 972)
    f = turn(move(back(LENA, 1560, 640, 1.35), -20 * a, 10 * a), -8 * a, 1560, 1100) + turn(move(back(JESS, 760, 700, 1.35), 16 * b, 8 * b), 6 * b, 760, 1160)
    return doc(push(o, t, 361.2, 364, 1.02, 1.07, (960, 540), (1040, 580)) + f, "reflection")


def s65(t):
    """She tells him herself."""
    o = cam(R(-50, -50, 2020, 1180, "url(#st_sky)") + "".join(R(-60 + i * 330, 170 + 40 * (i % 3), 320, 640, c) + "".join(R(-20 + i * 330 + a * 92, 230 + 40 * (i % 3) + b * 130, 58, 78, "#fdf3dd", 6) for a in range(3) for b in range(4)) for i, c in enumerate(("#d9b98c", "#c98f70", "#a9b7a4", "#e3c9a0", "#b9a0a8", "#d9b98c"))) + R(-50, 800, 2020, 400, "#c9b7a2"), 1.05)
    h = K(t, (364.6, 0), (365.4, 1), (368.0, 1), (368.7, 0))
    go = max(0, t - 368.75) * 240
    o += fig(t, LENA, 720, 350, .86, K(t, (364.4, ex(6, 1, .9, .1)), (366.8, ex(7, 1, .9, .3)), (368.3, SOFT)), look=.6, tilt=4, nod=4 * bump(t, 367.2, 367.6, .3), pose=(-108, 292, 108 - 48 * h + 8 * sin(t * 4) * h, 292 - 232 * h), talk=(364.6, 367.4), words=None)
    o += walk(t, MAN, 1200 + go, 350, .86, K(t, (365.6, ex(4, 3, 1, .3)), (366.6, ex(7, -1, .85, .05)), (367.9, ex(6, 0, .85, .35))), go, K(t, (368.75, 0), (369.0, 1)), look=[(363, -.6), (368.8, .5)], nod=8 * (bump(t, 367.3, 367.5, .25) + bump(t, 367.9, 368.1, .25)), up=K(t, (365.8, 0), (366.5, 7), (367.6, -4)), tilt=-3)
    return doc(push(o, t, 364, 369.3, 1.02, 1.1, (960, 540), (960, 500)), "relationships")


def s66(t):
    """The message comes; the stomach drops; this time the phone stays in her hand."""
    st = K(t, (371.6, 0), (372.3, 1), (376.6, 1), (377.4, .5))
    up = K(t, (371.2, 0), (371.7, 26), (373.6, 26), (375.4, 14), (377.2, 0))
    e = K(t, (370.8, CALM), (371.3, ex(8, 2, 1.1, -.15)), (373.7, ex(8, -1, .9, -.25)), (375.2, ex(6, 0, .15, -.1, .1)), (376.0, ex(5, 2, .9, 0)), (377.4, ex(3, 3, .9, .1)))
    o = kitchen(False, .3) + fig(t, LENA, 700, 480, 1.08, e, look=[(369, .2), (370.9, .35), (375.8, .5)], gaze_y=K(t, (370.6, .5), (371, .8), (374.6, .8), (375.9, -.35)), tilt=-3, up=up, pose=(-108 + 94 * st, 290 - 80 * st, 60, 130), held=S.with_phone)
    o = push(o, t, 369.3, 378.3, 1.10, 1.22, (800, 500), (760, 480))
    k = pop(t, 370.95)
    return doc(o + (scaled(f'<g filter="url(#sh)">{R(1180, 300, 600, 170, "#fffaf3", 40)}</g>' + E(1262, 385, 40, 40, "#8ba987") + txt(1326, 402, "Can we talk?", 60, INK, 900, "start"), 1180, 470, k) if k else ""))


def s67(t):
    """The same door. Not leaning, not hiding: a small calm drop, eyes open, and on to the lamp."""
    s, y, go = .70, 366, 381.95
    opn = K(t, (378.9, .34), (380.55, 0))
    d = 170 * max(0, t - 383.0)
    x = 712 + d
    knob = ((330 + 294 * (1 - .62 * opn) - 712) / s, (570 + 25 * opn - y) / s)
    let = K(t, (380.9, 0), (381.6, 1))
    up = K(t, (380.8, 3), (381.5, 17)) - (24 * K(t, (go, 0), (go + .6, 1), fn=fall) if t > go else 0)
    o = hall(True, opn, False) + walk(t, LENA, x, y, s, K(t, (380.4, ex(2, 1, .85, .25)), (382.0, CALM), (382.9, ex(2, 2, .92, .6))), d, K(t, (383.0, 0), (383.3, 1)), up=up, nod=3 * K(t, (go, 0), (go + .7, 1)), look=[(378, -.6), (380.8, 0), (382.3, .8)], tilt=K(t, (382.2, 0), (383, 4)), lean=K(t, (378.9, 0), (382.6, 0), (383.2, 2)),
                                                                  pose=(knob[0] + (-108 - knob[0]) * let, knob[1] + (290 - knob[1]) * let, 60, 168), held=S.with_coat)
    return doc(push(o, t, 378.3, 383.8, 1.48, 1.58, (700, 470), (740, 470)), "happiness")


def tea(t):
    return lambda h, s: mug((h[0][0] + h[1][0]) / 2, (h[0][1] + h[1][1]) / 2 + 24 * s, t, 1, .9 * s)


PH = '<g transform="translate(1165,742) skewX(-24)">' + R(0, 0, 96, 30, "#2a2f3a", 8) + "</g>"


def s68(t):
    sip = bump(t, 389.0, 389.9, .7)
    e = K(t, (386, SOFT), (386.8, ex(3, 3, .85, .7)), (388.9, SOFT), (389.3, ex(2, 1, .3, .3)), (390.3, ex(3, 2, .75, .85)))
    o = living(1, True, True) + on_couch(t, e, look=[(383, 0), (384.0, .75), (385.3, .1), (386.4, -.75), (387.6, 0)], gaze_y=K(t, (384.9, 0), (385.3, .6), (386.1, .6), (386.5, -.1)), tilt=K(t, (384, 0), (385, 4), (387, -4), (390.4, 6)), up=K(t, (387.2, 0), (387.9, 11), (388.4, -4)), wig=1.2 * abs(sin(t * 1.4)) * bump(t, 385.4, 387.4, .5), pose=(-30, 126 - 96 * sip, 30, 126 - 96 * sip), held=tea(t)) + PH
    return doc(push(o, t, 383.8, 392.4, 1.0, 1.24, (960, 540), (980, 580)), "happiness")


def s69(t):
    sip = bump(t, 397.7, 398.6, .5)
    o = living(1, True, True) + on_couch(t, K(t, (392.6, SOFT), (393.4, ex(2, 3, 1, .6)), (396.2, ex(4, 5, 1.05, .5)), (397.8, SOFT)), look=0, tilt=K(t, (394.8, 2), (395.8, 7), (397.6, 7)), nod=3 * bump(t, 393.0, 393.3, .3), lean=K(t, (392.6, 0), (393.4, 2)), pose=(-30, 126 - 90 * sip, 30, 126 - 90 * sip), held=tea(t)) + PH
    return doc(push(o, t, 392.4, 398.4, 1.7, 1.86, (990, 610), (980, 600)), "happiness")


def s70(t):
    """She stands in her warm hall. The right side stays calm for the end screen."""
    w = bump(t, 401.9, 403.9, .6)
    send = bump(t, 398.8, 401.2, .6)
    o = hall(True, 0, False) + coat(*HOOK, 1, .6 * sin(t * 1.9)) + fig(t, LENA, 600, 340, .78, K(t, (398.8, SOFT), (400.4, ex(3, 5, .9, .8)), (402, HAPPY), (403.8, SOFT)), look=.1, tilt=K(t, (400.2, 3), (400.8, 8), (401.8, 3)), up=5 * w, pose=(-108, 292, 108 - 40 * send + 62 * w + 16 * sin(t * 9) * w, 292 - 190 * send - 420 * w))
    return doc(push(o, t, 398.4, 404.5, 1.06, 1.0, (900, 540), (960, 540)), "happiness")


SHOTS = [("1", 0, 2.9, s1), ("2", 2.9, 7.5, s2), ("3", 7.5, 10.3, M.shot3), ("4", 10.3, 15.0, M.shot4), ("5", 15.0, 20.4, s5), ("6", 20.4, 26.1, s6), ("7", 26.1, 29.8, s7), ("8", 29.8, 36.5, s8), ("9", 36.5, 42.2, s9), ("10", 42.2, 48.3, s10),
         ("11", 48.3, 50.0, s11), ("12", 50.0, 53.0, s12), ("13", 53.0, 59.4, s13), ("14", 59.4, 62.2, s14), ("15", 62.2, 69.6, s15), ("16", 69.6, 73.0, s16), ("17", 73.0, 76.4, s17), ("18", 76.4, 86.2, s18), ("19", 86.2, 93.6, s19), ("20", 93.6, 101.6, s20),
         ("21", 101.6, 110.5, s21), ("22", 110.5, 117.0, s22), ("23", 117.0, 124.9, s23), ("24", 124.9, 128.9, s24), ("25", 128.9, 134.0, s25), ("26", 134.0, 136.8, s26), ("27", 136.8, 146.4, s27), ("28", 146.4, 148.3, s28), ("29", 148.3, 156.6, s29), ("30", 156.6, 160.0, s30),
         ("32", 160.0, 163.0, s32), ("33", 163.0, 165.3, s33), ("34", 165.3, 169.6, s34), ("35", 169.6, 181.0, M.shot35_36), ("37", 181.0, 185.4, s37), ("38", 185.4, 191.4, s38), ("39", 191.4, 198.5, s39), ("39b", 198.5, 199.8, s39b), ("40", 199.8, 205.3, s40), ("41", 205.3, 213.2, s41),
         ("42", 213.2, 218.8, s42), ("43", 218.8, 228.7, s43), ("44", 228.7, 236.3, s44), ("45a", 236.3, 243.8, s45a), ("45b", 243.8, 248.5, s45b), ("46", 248.5, 255.7, s46), ("47a", 255.7, 258.9, s47a), ("47b", 258.9, 261.4, s47b), ("47c", 261.4, 262.4, s47c), ("48a", 262.4, 266.6, s48a),
         ("48b", 266.6, 271.0, s48b), ("49", 271.0, 279.4, s49), ("50", 279.4, 286.4, s50), ("51", 286.4, 289.8, s51), ("52", 289.8, 292.6, s52), ("53", 292.6, 297.7, s53), ("54", 297.7, 301.2, s54), ("55", 301.2, 305.4, s55), ("56", 305.4, 317.1, s56), ("58", 317.1, 320.9, s58),
         ("59", 320.9, 328.0, s59), ("60a", 328.0, 333.1, s60a), ("60b", 333.1, 338.8, s60b), ("61", 338.8, 346.7, s61), ("62", 346.7, 354.4, s62), ("63", 354.4, 361.2, s63), ("64", 361.2, 364.0, s64), ("65", 364.0, 369.3, s65), ("66", 369.3, 378.3, s66), ("67", 378.3, 383.8, s67),
         ("68", 383.8, 392.4, s68), ("69", 392.4, 398.4, s69), ("70", 398.4, 404.5, s70)]
for (_, _, _b, _f), (_, _a, _, _g) in zip(SHOTS, SHOTS[1:]):
    assert _b == _a


# ------------------------------------------------------------------------------------------------ output
def sheet(out, names=(), at=(.08, .5, .92), cols=6, cw=330) -> None:
    """A name can carry its own moments: 43:219,219.4,220"""
    import tempfile
    from concurrent.futures import ThreadPoolExecutor

    from modules.illustration_kit import render_svg
    own = {n.split(':')[0]: [float(x) for x in n.split(':')[1].split(',')] if ':' in n else None for n in names}
    q = [(n, t, f) for n, a, b, f in SHOTS if not own or n in own for t in own.get(n) or [a + (b - a) * u for u in at]]
    with tempfile.TemporaryDirectory() as td, ThreadPoolExecutor(4) as pool:
        fs = list(pool.map(lambda j: (f"{j[1][0]}  {j[1][1]:.1f}", render_svg(j[1][2](j[1][1]), Path(td) / f"{j[0]}.png", 1920, 1080)), enumerate(q)))
        S.sheets(fs, out, cols=cols, cw=cw, per=cols * 9)


def _part(a):
    from modules.svg_anim import render_animation
    f, t0, t1, png = a
    render_animation(f, t0, t1, png, 1920, 1080)


def film(work: Path, out: Path, only=()) -> None:
    """Draw every shot in ~2.5 s pieces (existing pieces are kept unless the shot is named), then join with narration and captions."""
    from modules.video_editor import build_ass, word_caption_events
    work.mkdir(parents=True, exist_ok=True)
    jobs = []
    for n, a, b, f in SHOTS:
        i0, i1 = round(a * 30), round(b * 30)
        cuts = list(range(i0, i1, 75)) + [i1]
        if len(cuts) > 2 and cuts[-1] - cuts[-2] < 25:
            cuts.pop(-2)
        jobs += [(f, i / 30, j / 30, work / f"s{n}_{i:05d}.png", n) for i, j in zip(cuts, cuts[1:])]
    todo = [j[:4] for j in jobs if j[4] in only or not j[3].with_suffix(".anim.json").exists()]
    print(len(todo), "pieces to draw", flush=True)
    with ProcessPoolExecutor(4) as pool:
        for k, _ in enumerate(pool.map(_part, todo), 1):
            if k % 20 == 0:
                print(k, "/", len(todo), flush=True)
    (work / "list.txt").write_text("".join(f"file '{j[3].with_suffix('.anim.mp4')}'\n" for j in jobs))
    (work / "cap.ass").write_text(build_ass(1920, 1080, [], None, False).rstrip("\n") + "\n" + "\n".join(word_caption_events(WORDS)) + "\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", work / "list.txt", "-i", AUDIO / "narration.wav", "-filter_complex", f"[0:v]ass={work / 'cap.ass'}:fontsdir={S.ROOT / 'assets/fonts'},format=yuv420p[v]",
                    "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)], check=True)


if __name__ == "__main__":
    if sys.argv[1] == "sheet":
        sheet(sys.argv[2], sys.argv[3:])
    else:
        film(Path(sys.argv[2]).resolve(), Path(sys.argv[3]), sys.argv[4:])
