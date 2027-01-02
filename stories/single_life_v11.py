"""Storyboard v3 for script v011, "Why You Feel Relieved When a Good Date Ends" (owner, 2027-01-01: "بساز" after listening to the recording).

STAGE: STILL FRAMES ONLY. Nothing here is animated until the owner approves the board.
New story, same world: sets, people, colours and rig come from single_life_anim / _motion / _film; approved shots that still fit are reused
(called with their old clock time). Every new shot is already a function of t, so it can be animated in place later.

Run:  python3 -B stories/single_life_v11.py board PREFIX [shot ...]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.character import _hand, _shade, _taper  # noqa: E402
from stories import single_life_anim as S  # noqa: E402
from stories import single_life_film as F  # noqa: E402
from stories import single_life_motion as M  # noqa: E402
from stories.adhd_short import txt  # noqa: E402
from stories.doing_nothing_short import crossed, hands, mug  # noqa: E402
from stories.single_life_anim import (AUNT, GUEST, HOME, INK, JESS, LENA, MAN, POLITE, SOFT, STUD, WED, E, P, R, back, bubble, cam, city_window, couch, doc,  # noqa: E402
                                      floor_lamp, glow, hall, handset, head_row, kitchen, living, store, walls)
from stories.single_life_film import CALM, DOWN, HAPPY, LAUGH, blur, candle, ex, fig, ocean, restaurant, turn  # noqa: E402
from stories.single_life_motion import FINALLY, HOOK, REST, coat  # noqa: E402

T = .5
PUZZLED, THINK, KIND = ex(7, 0, .95, .05), ex(6, 2, .9, -.05), ex(4, 3, .9, .6)
OPEN, SAD = ex(8, 6, 1.1, .1, .35), ex(7, -3, .7, -.3)
BED = "#5f6fa0"


# ------------------------------------------------------------------------------------------------ props and places
def big_plant(x, y, k=3.4):
    return S.plant(x, y, T, k)


def home(eve=1, night=True, lamp=True):
    """Her living room, with the enormous plant: it stands there in every home shot after shot 11."""
    return living(eve, night, lamp) + big_plant(330, 930)


def hall2(open_=0.0, c=True, warm=True):
    return hall(warm, open_, c) + f'<clipPath id="pl">{R(1176, 116, 668, 780, "#fff")}</clipPath><g clip-path="url(#pl)">{big_plant(1310, 900, 2.5)}</g>'


def sit(p, x, y, s, e, legs=True, **kw):
    """On the couch or the floor: crossed legs in the person's own trousers."""
    return (crossed(x, y + 302 * s, s, 0).replace(LENA["pants"], p["pants"]) if legs else "") + fig(T, p, x, y, s, e, half_=True, **kw)


def table(x=330, w=1260, y=726, cloth=None):
    return R(x, y, w, 34, cloth or "#96745a", 12) + R(x + 40, y + 34, w - 80, 400, _shade(cloth, -.06) if cloth else "#765640")


def plate(x, y, k=1.0, food=""):
    return E(x, y, 110 * k, 14 * k, "#fffaf3") + E(x, y - 4 * k, 70 * k, 8 * k, "#e9d7bf") + food


def chair(x, y, k=1.0, c="#96745a", dash=False):
    """An empty chair from the front."""
    if dash:
        return f'<g fill="none" stroke="#fffaf3" stroke-width="{8 * k}" stroke-dasharray="{22 * k} {14 * k}" stroke-linecap="round"><rect x="{x - 90 * k}" y="{y}" width="{180 * k}" height="{230 * k}" rx="{34 * k}"/><path d="M{x - 110 * k},{y + 250 * k} H{x + 110 * k} M{x - 90 * k},{y + 250 * k} V{y + 470 * k} M{x + 90 * k},{y + 250 * k} V{y + 470 * k}"/></g>'
    return R(x - 90 * k, y, 180 * k, 230 * k, c, 34 * k) + R(x - 62 * k, y + 28 * k, 124 * k, 150 * k, _shade(c, .14), 22 * k) + R(x - 110 * k, y + 226 * k, 220 * k, 40 * k, _shade(c, -.1), 14 * k) + "".join(R(x + d * 90 * k - 12 * k, y + 260 * k, 24 * k, 220 * k, _shade(c, -.16), 6) for d in (-1, 1))


def card(x, y, w, h, inner, r=0, cid=""):
    """A small picture with a cream border (memories, the parts of her Saturday)."""
    return f'<g filter="url(#sh)" transform="rotate({r} {x + w / 2} {y + h / 2})">{R(x - 12, y - 12, w + 24, h + 24, "#fffaf3", 22)}<clipPath id="kp{cid}">{R(x, y, w, h, "#fff", 14)}</clipPath><g clip-path="url(#kp{cid})"><g transform="translate({x},{y}) scale({w / 400})">{inner}</g></g></g>'


# small pictures, each drawn on a 400 x 300 field
def v_train(p=None, other=None):
    o = R(0, 0, 400, 300, "#d9c3ab") + R(150, 30, 230, 130, "#8fc1da", 20) + R(150, 100, 230, 60, "#5b9bc4") + E(330, 62, 16, 16, "#fff1c4") + R(0, 190, 400, 120, "#a8876a")
    o += R(40, 130, 130, 190, "#4f86a8", 24) + R(220, 130, 130, 190, "#4f86a8", 24)
    if p:
        o += f'<g transform="translate(105,170) scale(.62)">{fig(T, p, 0, 0, .52, SOFT, half_=True, look=.7)}</g>'
    if other:
        o += f'<g transform="translate(285,170) scale(.62)">{fig(T, other, 0, 0, .52, HAPPY, half_=True, look=-.6)}</g>'
    return o


V_SEA = R(0, 0, 400, 300, "#bfe0ee") + E(310, 70, 30, 30, "#fff1c4") + R(0, 120, 400, 110, "#5b9bc4") + '<path d="M0,140 q40,-14 80,0 t80,0 t80,0 t80,0 t80,0 M0,175 q40,-14 80,0 t80,0 t80,0 t80,0 t80,0" stroke="#8fc1da" stroke-width="6" fill="none"/><path d="M0,225 Q120,195 230,215 T400,205 V300 H0 Z" fill="#f0d9b8"/>'
V_SHOES = R(0, 0, 400, 300, "#f0d9b8") + "".join(f'<g transform="translate({x},0)"><path d="M0,200 q-10,-60 20,-84 h48 q6,40 60,52 q36,8 36,32 Z" fill="#2a2420"/><path d="M-4,200 h172" stroke="#fffaf3" stroke-width="12"/><path d="M14,118 q28,-22 58,0 l-6,12 h-46 Z" fill="#e0c391"/></g>' for x in (50, 210)) + "".join(E(40 + 37 * i, 232 + 14 * (i % 3), 6, 4, "#d3b88f") for i in range(9))
V_CEREAL = R(0, 0, 400, 300, "#efdfc6") + R(0, 210, 400, 90, "#96745a") + '<path d="M110,120 H290 Q280,215 200,215 Q120,215 110,120 Z" fill="#83b5d2"/>' + E(200, 120, 90, 18, "#fffaf3") + "".join(E(145 + 22 * i, 118 + 5 * (i % 2), 9, 6, "#e6b75a") for i in range(6)) + txt(330, 70, "10:00", 44, INK)
V_BOOK = R(0, 0, 400, 300, "#f5ebdd") + R(20, 120, 360, 180, "#9db4a0", 40) + R(50, 180, 300, 120, _shade("#9db4a0", .1), 30) + '<path d="M130,150 L200,170 L270,150 V230 L200,250 L130,230 Z" fill="#fffaf3"/><path d="M200,170 V250 M146,174 l40,10 M146,194 l40,10 M214,184 l40,-10 M214,204 l40,-10" stroke="#a39486" stroke-width="5"/>'
V_BED = R(0, 0, 400, 300, "#a27a57") + R(50, 20, 300, 290, "#fffaf3", 20) + R(70, 36, 120, 60, "#e9e2f2", 20) + R(210, 36, 120, 60, "#e9e2f2", 20) + '<path d="M50,150 Q200,110 350,150 V310 H50 Z" fill="#83b5d2"/><path d="M50,150 Q200,110 350,150" stroke="#cfe2ee" stroke-width="12" fill="none"/>'


def phone(name, col, inner, bg="#a8876a", thumb=(840, 1000), deco=""):
    return doc(cam(R(-50, -50, 2020, 1180, bg) + deco + handset(head_row(name, col) + inner, thumb=thumb), 1.06, 960, 560))


def night_street():
    return R(-50, -50, 2020, 1180, "#22304a") + "".join(E(100 + 173 * i % 1900, 40 + 71 * i % 220, 3, 3, "#f4ead8", .8) for i in range(22)) + E(1640, 130, 46, 46, "#f4ead8")


def facade(x, y, w, h, c, cols, rows, lit=()):
    o = R(x, y, w, h, c, 6)
    cw, rh = w / cols, h / rows
    for a in range(cols):
        for b in range(rows):
            o += R(x + cw * (a + .22), y + rh * (b + .2), cw * .56, rh * .6, "#ffd98f" if (a, b) in lit else "#31405a", 6)
    return o


def apartment(who, x0, cid, waiting):
    """One half of the two apartments: everything is the same, only the person differs."""
    o = walls(floor=820) + S.picture(840, 190, 240, 170, "#8ba987") + R(470, 200, 250, 620, P["wood"], 6) + R(490, 220, 210, 600, "#c96f65", 4) + E(674, 530, 11, 11, "#e6b75a") + couch(1020, 540, 620) + floor_lamp(1390, 870, True)
    if waiting:
        o += sit(who, 960, 545, .62, ex(7, 2, 1.05, -.05), look=-.95, tilt=-9, lean=-7, pose=(-70, 200, 60, 200))
    else:
        o += sit(who, 1010, 545, .62, SOFT, look=.1, gaze_y=.5, tilt=4, pose=(-34, 130, 34, 130), held=lambda h, s: S_book(h, s))
    return F.half(cam(o, 1.05, 950, 560, dx=-480 if x0 == 0 else 480), x0, cid)


def S_book(h, s):
    x, y = (h[0][0] + h[1][0]) / 2, (h[0][1] + h[1][1]) / 2
    return f'<path d="M{x - 74 * s},{y - 54 * s} L{x},{y - 40 * s} L{x + 74 * s},{y - 54 * s} V{y + 40 * s} L{x},{y + 54 * s} L{x - 74 * s},{y + 40 * s} Z" fill="#c96f65"/><path d="M{x},{y - 40 * s} V{y + 54 * s}" stroke="#9c4f47" stroke-width="{6 * s}"/>'


# ------------------------------------------------------------------------------------------------ 0:15 the message
def b5(t):
    o = hall2(0, False) + coat(*HOOK, 1) + fig(t, LENA, 640, 420, .95, ex(5, 4, 1, .25), look=.3, gaze_y=.6, pose=(-108, 290, 40, 120), held=S.with_phone) + glow(690, 520, 260, .3, "gb")
    o += f'<g filter="url(#sh)">{R(880, 250, 800, 290, "#fffaf3", 44)}</g>' + E(960, 322, 36, 36, MAN["shirt"]) + txt(1014, 336, "Adam", 46, INK, 900, "start") + txt(930, 420, "I had a really good time.", 50, INK, 800, "start") + txt(930, 490, "Dinner again next Friday?", 50, INK, 800, "start")
    return doc(o)


def b6(t):
    return doc(cam(hall2(0, False) + coat(*HOOK, 1) + fig(t, LENA, 640, 420, .95, PUZZLED, look=-.5, gaze_y=-.3, tilt=-8, pose=(-108, 290, 60, 190), held=S.with_phone), 1.5, 690, 520))


def b8(t):
    o = R(-50, -50, 2020, 1180, "#5c3a33") + R(1130, 110, 430, 380, "#3a2721", 8) + city_window(1150, 130, 390, 340, 0, True) + S.picture(200, 180, 260, 190, "#c96f65")
    o += chair(560, 470) + chair(1360, 470) + table() + candle(t, 960, 726, 110) + plate(620, 724) + plate(1310, 724) + glow(960, 620, 520, .5)
    return doc(o, "relationships")


# ------------------------------------------------------------------------------------------------ 0:35 her life
def b9(t, real=False):
    o = home(1, not real, real) if real else living(1, True, False)
    f = sit(LENA, 960, 545, .62, LAUGH if real else SAD, look=0, gaze_y=.2 if real else .7, tilt=6 if real else -8, nod=0 if real else 12, pose=(-40, 130, 40, 130) if real else (-90, 210, 90, 210), held=S_book if real else None)
    o = cam(o + couch(960, 540) + f, 1.22, 960, 620)
    if not real:
        rain = "".join(f'<path d="M{200 + 53 * i % 460},{140 + 97 * i % 380} l-8,40" stroke="#dbe6ee" stroke-width="5" opacity=".7"/>' for i in range(26))
        o = f'<filter id="gr"><feColorMatrix type="saturate" values=".12"/></filter><g filter="url(#gr)">{o}{cam(rain, 1.22, 960, 620)}</g>' + R(-50, -50, 2020, 1180, "#4a5a70", 0, .30)
        return doc(o)
    return doc(o, "happiness")


def b10(t):
    o = home() + E(1196, 176, 50, 50, P["wood"]) + E(1196, 176, 40, 40, "#fffaf3") + f'<path d="M1196,176 V150 M1196,176 L1214,184" stroke="{INK}" stroke-width="8" stroke-linecap="round"/>' + couch(960, 540)
    o += sit(LENA, 960, 545, .62, ex(5, 5, 1.1, 0), look=.55, gaze_y=-.5, pose=(-90, 215, 90, 215))
    return doc(cam(o, 1.3, 1010, 530))


def b11(t):
    o = hall(True, 1, True) + fig(t, LENA, 620, 360, .8, HAPPY, look=.6, lean=5, feet=[(560, 950), (690, 935)], pose=(40, 210, 150, 200)) + big_plant(760, 860, 3.9)
    return doc(cam(o, 1.1, 760, 560), "happiness")


def b14(t):
    o = R(-50, -50, 2020, 1180, "#f5ebdd") + '<path d="M1970,-50 L1970,500 L900,1130 L300,1130 Z" fill="#ffe7b0" opacity=".35"/>' + city_window(60, 90, 300, 290, .2, False) + R(1480, 700, 250, 30, P["wood_top"], 10) + R(1505, 730, 200, 400, P["wood_dark"]) + S.plant(1600, 702, T, 1.5) + R(260, 380, 1000, 460, "#96745a", 50) + R(330, 450, 860, 220, "#e9e2f2", 80)
    o += fig(t, LENA, 740, 520, .95, ex(6, 7, 1.15, .85, .1), half_=True, look=.6, gaze_y=-.5, tilt=5, pose=(-230, -90, 230, -110)) + f'<path d="M150,800 Q740,720 1370,800 V1130 H150 Z" fill="#83b5d2"/><path d="M150,800 Q740,720 1370,800" stroke="#cfe2ee" stroke-width="18" fill="none"/>'
    o += E(1040, 330, 12, 12, "#fffaf3") + E(1076, 290, 20, 20, "#fffaf3") + card(1110, 90, 420, 315, V_SEA, 3, "a")
    return doc(o, "happiness")


def b17(t):
    """The flu: a scarf, a red nose, one can of soup."""
    o = R(-50, -50, 2020, 1180, "#e9d7bf") + "".join(R(-50, 250 + 210 * b, 2020, 18, "#96745a") + "".join(R(20 + 96 * a, 250 + 210 * b - 110 + 10 * (a % 2), 72, 110 - 10 * (a % 2), ("#c96f65", "#e6b75a", "#8ba987", "#83b5d2")[(a + b) % 4], 10) + R(20 + 96 * a, 250 + 210 * b - 72, 72, 36, "#fffaf3") for a in range(21)) for b in range(4))
    o = blur(o)
    can = lambda h, s: R(h[1][0] - 42 * s, h[1][1] - 96 * s, 84 * s, 118 * s, "#c96f65", 10) + R(h[1][0] - 42 * s, h[1][1] - 60 * s, 84 * s, 46 * s, "#fffaf3") + txt(h[1][0], h[1][1] - 28 * s, "SOUP", 26 * s, INK) + f'<path d="M{h[0][0] - 40 * s},{h[0][1] - 10 * s} l26,-46 l20,22 l26,-26 l16,50 Z" fill="#ffffff"/>'  # noqa: E731
    f = fig(t, LENA, 960, 470, 1.35, ex(5, -3, .5, -.25), look=.3, gaze_y=.5, tilt=-7, nod=6, pose=(-70, 60, 90, 120), held=can)
    sc = '<path d="M850,440 Q960,520 1070,440 L1082,500 Q960,590 838,500 Z" fill="#e6b75a"/><path d="M880,520 l-16,190 h70 l10,-170 Z" fill="#d9a441"/>'
    return doc(o + f + sc + E(953, 352, 17, 12, "#d9695c", .7))


def b18(t):
    """From the dark hall: the lit room, seen past her own shoulders."""
    o = cam(home() + couch(960, 540), 1.12, 960, 560)
    o += R(-50, -50, 420, 1200, "#3a2c28") + R(1560, -50, 420, 1200, "#3a2c28") + R(-50, -50, 2020, 110, "#3a2c28") + R(360, 50, 26, 1100, P["wood"]) + R(1540, 50, 26, 1100, P["wood"]) + R(360, 44, 1206, 26, P["wood"])
    return doc(o + back(LENA, 960, 560, 1.25, 0) + glow(960, 420, 700, .25), "happiness")


def b19(t):
    return phone("Adam", MAN["shirt"], bubble(690, 240, "I had a really|good time.", size=44) + bubble(690, 400, "Dinner again|next Friday?", size=44) + R(680, 690, 470, 90, "#ffffff", 45) + txt(716, 750, "That's so kind, but", 42, INK, 800, "start") + R(1096, 710, 5, 50, "#8271b5"), deco=mug(330, 620, t, 1, 1.9), thumb=(960, 900))


# ------------------------------------------------------------------------------------------------ 1:14 the wedding
def aw_lena(t, e, k=1.2, **kw):
    return fig(t, LENA, 960, 470, k, e, **kw) + S.sticker(1010, 470 + 190 * k, 1.15 * k)


def b23(t):
    return doc(blur(cam(S.wedding(), 1.12, 960, 480)) + aw_lena(t, ex(8, 1, .9, -.15), 1.35, nod=10, gaze_y=.9, look=.25, tilt=-4, pose=(-108, 280, 96, 150)))


def b24(t):
    """Her own life, seen from the street: one window, one small woman, one bowl."""
    o = night_street() + facade(560, 60, 1060, 900, "#4a3f52", 5, 4, ((0, 1), (4, 0), (3, 3))) + R(-50, 960, 2020, 200, "#5d5560")
    w = f'<clipPath id="lw">{R(880, 300, 430, 340, "#fff", 8)}</clipPath>{R(862, 282, 466, 376, "#765640", 10)}<g clip-path="url(#lw)"><g transform="translate(880,300) scale(.46)">{cam(living(1, True, True) + couch(960, 540) + sit(LENA, 960, 545, .62, CALM, pose=(-34, 150, 34, 150)), 1.0, 1430, 910, dx=-960 + 960, dy=0)}</g></g>'
    o += w + glow(1095, 470, 420, .5) + back(LENA, 420, 420, 1.15)
    return doc(o, "loneliness")


def cake(x, y):
    o = E(x, y + 6, 190, 20, "#c9a27e")
    for i, w in enumerate((300, 220, 140)):
        yy = y - 100 * (i + 1)
        o += R(x - w / 2, yy, w, 100, "#fffaf3", 12) + R(x - w / 2, yy + 74, w, 14, "#e9b8a8") + "".join(E(x - w / 2 + 20 + 40 * j, yy + 6, 20, 13, "#f1e5d3") for j in range(w // 40))
    return o + E(x - 20, y - 318, 20, 20, "#c96f65") + E(x + 16, y - 314, 16, 16, "#8271b5")


def b25(t):
    o = blur(cam(S.wedding(), 1.2, 960, 480)) + fig(t, LENA, 740, 530, 1.1, THINK, look=.7, gaze_y=-.5, tilt=-7, half_=True, pose=(-60, 230, 40, 14)) + S.sticker(745, 745, 1.2) + R(200, 830, 1560, 300, "#fffaf3", 14) + cake(1290, 835)
    return doc(o, "happiness")


def b26(t):
    d = R(-50, -50, 2020, 1180, "#fbf3e6") + E(330, 720, 210, 210, "#ffffff") + E(330, 720, 150, 150, "#f1e5d3") + f'<path d="M270,770 L330,640 L400,770 Z" fill="#fffaf3"/><path d="M262,770 h146 v24 h-146 Z" fill="#e9b8a8"/>' + "".join(E(x, y, 16, 16, c) for x, y, c in ((1560, 300, "#c96f65"), (1620, 340, "#8271b5"), (1580, 380, "#e6b75a")))
    return phone("Adam", MAN["shirt"], bubble(690, 240, "Dinner again|next Friday?", size=44) + bubble(760, 420, "Friday sounds|great!", True, 46), deco=d, thumb=(1000, 690))


# ------------------------------------------------------------------------------------------------ 1:53 dinner two
def duo(t, le, me, lk=None, mk=None, props="", kz=1.0, c=(960, 540), bg="", cn=110):
    lk, mk = dict(look=.75, pose=(-60, 190, 66, 190)) | (lk or {}), dict(look=-.75, pose=(-66, 190, 60, 190)) | (mk or {})
    o = restaurant(t, 1410) + bg + fig(t, LENA, 680, 510, 1.0, le, half_=True, **lk) + fig(t, MAN, 1230, 510, 1.0, me, half_=True, **mk) + table() + (candle(t, 955, 726, cn) if cn else "") + props
    return doc(cam(o, kz, *c), "relationships")


def b27(t):
    """A shared pizza: olives only on his half."""
    o = E(955, 716, 196, 20, "#c9a27e") + E(955, 704, 180, 36, "#d9a05a") + E(955, 700, 158, 29, "#f0c46c") + "".join(E(955 + dx, 700 + dy, 20, 7, "#c96f65") for dx, dy in ((-110, 0), (-60, -12), (-56, 12), (-14, 2), (50, -13), (70, 12), (120, 0)))
    o += "".join(E(955 + dx, 698 + dy, 12, 7, "#4d5b34") + E(955 + dx, 697 + dy, 4, 2.5, "#f0c46c") for dx, dy in ((24, -8), (30, 12), (62, 0), (92, -10), (98, 9), (128, -9)))
    return duo(t, ex(5, 6, 1.05, .8), KIND, dict(tilt=5, look=.6, gaze_y=.6), dict(pose=(-120, 150, 60, 190), look=-.7), plate(520, 724, .8) + plate(1400, 724, .8) + o, 1.3, (960, 560), cn=0)


def b28(t):
    bg = "".join(fig(t, p, x, 340, .5, ex(8, 7, 1.15, .05, .2), half_=True, look=lk) for p, x, lk in ((GUEST[2], 880, -.5), (GUEST[3], 1030, .5))) + R(790, 470, 330, 16, "#a87a58", 6) + R(820, 486, 270, 330, "#5c4231") + R(-50, -50, 2020, 1180, "#5c3a33", 0, .22)
    return duo(t, LAUGH, LAUGH, dict(tilt=12, lean=-7, up=8, pose=(-60, 190, 20, 60)), dict(tilt=-10, lean=7, up=8, pose=(-150, 120, 60, 190)), plate(560, 724) + plate(1390, 724), 1.0, (960, 540), bg)


def b29(t):
    rows = "".join(R(1240, 300 + 90 * i, 46, 46, "#8ba987", 10) + f'<path d="M1250,{322 + 90 * i} l10,12 l18,-24" stroke="#fffaf3" stroke-width="7" fill="none"/>' + txt(1310, 340 + 90 * i, q, 44, INK, 800, "start") for i, q in enumerate(("kind", "funny", "no olives")))
    sheet = f'<g filter="url(#sh)" transform="rotate(3 1400 440)">{R(1190, 170, 480, 560, "#fffaf3", 18)}{txt(1430, 250, "Adam", 54, INK)}{rows}{R(1240, 570, 46, 46, "#eadbc4", 10)}{txt(1310, 610, "problem: ...", 44, "#a39486", 800, "start")}</g>'
    o = blur(restaurant(t, 1500)) + fig(t, LENA, 620, 470, 1.35, ex(9, -1, .62, .2), look=.8, tilt=-6, lean=3, pose=(-60, 230, 30, 40)) + sheet
    return doc(o, "relationships")


def dessert(x):
    return plate(x, 724, 1, f'<path d="M{x - 50},716 L{x + 46},716 L{x + 46},672 L{x - 50},690 Z" fill="#765640"/><path d="M{x - 50},690 L{x + 46},672 V684 L{x - 50},702 Z" fill="#f1e5d3"/>')


def dessert2(x):
    return f'<g transform="translate(0,134)">{dessert(x)}</g>'


def b30(t):
    return duo(t, ex(4, 4, 1, .5), ex(5, 5, 1, .6, .25), dict(tilt=-3), dict(lean=-8, tilt=-4, pose=(-120, 130, 60, 186)), dessert(560) + dessert(1390), 1.3, (1010, 540))


SAT = ((70, 90, lambda: v_train(LENA), -4), (70, 440, lambda: V_SEA, 3), (430, 30, lambda: V_SHOES, 3), (1180, 30, lambda: V_CEREAL, -3), (1520, 90, lambda: V_BOOK, 4), (1520, 440, lambda: V_BED, -3))


def b31(t, n=6):
    o = blur(restaurant(t, 1410)) + R(-50, -50, 2020, 1180, "#3a2721", 0, .25) + glow(960, 480, 760, .55)
    o += "".join(card(x, y, 320, 240, v(), r, f"s{i}") for i, (x, y, v, r) in enumerate(SAT[:n]))
    o += fig(t, LENA, 960, 520, 1.25, LAUGH if n == 6 else ex(4, 6, 1.05, .9, .3), half_=True, tilt=5 if n == 6 else -5, pose=(-210, 20, 215, -10) if n == 6 else (-60, 190, 190, 30)) + table(330, 1260, 860) + dessert2(620) + dessert2(1330)
    return doc(o, "happiness")


def b32(t):
    o = restaurant(t, 1410) + fig(t, LENA, 680, 510, 1.0, ex(9, 9, 1.3, .2, .5), half_=True, look=.7, gaze_y=.5, pose=(-170, 60, 215, 165)) + fig(t, MAN, 1230, 510, 1.0, LAUGH, half_=True, look=-.75, pose=(-150, 150, 60, 190)) + table() + turn(candle(t, 955, 726, 110), 24, 975, 726) + dessert(560) + dessert(1390)
    return doc(cam(o, 1.45, 930, 600), "relationships")


def b33(t, close=True):
    if close:
        return duo(t, ex(4, 6, 1.0, .8, .1), ex(5, 2, .9, .42), dict(pose=(-60, 190, 66, 190)), dict(tilt=-5, nod=3, pose=(-66, 196, 60, 190)), dessert(1390), 1.9, (1210, 500))
    o = R(-50, -50, 2020, 1180, "#4a2f29") + glow(960, 500, 900, .45)
    vs = (v_train(LENA), V_SEA + "".join(E(90 + 34 * i, 258 - 5 * i + (7 if i % 2 else 0), 9, 5, "#c9ab7c") for i in range(8)), V_CEREAL, V_BED)
    o += "".join(card(430 + 620 * (i % 2), 90 + 400 * (i // 2), 440, 330, v, (-2, 2, 1, -2)[i], f"n{i}") for i, v in enumerate(vs))
    return doc(o)


def carriage(t):
    """The two seats by the sea: shots 34, 56, 57 and 67 share it, so the empty seat is always the same seat."""
    o = R(-50, -50, 2020, 1180, "#d9c3ab") + f'<clipPath id="tr">{R(330, 70, 1260, 560, "#fff", 50)}</clipPath>{R(306, 46, 1308, 608, "#765640", 70)}<g clip-path="url(#tr)">{ocean(t, 400)}</g>' + R(-50, 880, 2020, 400, "#a8876a")
    return o + "".join(R(x, 520, 470, 760, "#4f86a8", 74) + R(x + 38, 558, 394, 300, "#5f93b3", 48) for x in (430, 1020))


def b34(t):
    o = carriage(t)
    ghost = f'<g opacity=".38" filter="url(#blur)">{R(1120, 560, 220, 420, "#fffaf3", 90)}{E(1230, 480, 78, 84, "#fffaf3")}</g>' + f'<path d="M1120,980 V650 Q1120,580 1180,566 Q1140,520 1152,470 Q1170,392 1230,392 Q1290,392 1308,470 Q1320,520 1280,566 Q1340,580 1340,650 V980" stroke="#fffaf3" stroke-width="8" stroke-dasharray="20 16" fill="none" stroke-linecap="round"/>' + txt(1230, 790, "?", 150, "#fffaf3")
    ghost = f'<g transform="translate(25,190)">{ghost}</g>'
    return doc(o + fig(t, LENA, 665, 770, 1.2, ex(7, 1, 1, 0, .2), half_=True, look=.85, tilt=-4, pose=(-60, 220, 60, 220)) + ghost)


def b35(t):
    o = restaurant(t, 1410) + fig(t, LENA, 680, 510, 1.0, ex(5, 5, 1.1, .35), half_=True, look=.1, gaze_y=-.25, pose=(-60, 190, 66, 190)) + table() + candle(t, 955, 726, 110)
    return doc(cam(o, 2.3, 690, 470), "relationships")


# ------------------------------------------------------------------------------------------------ 2:48 the answer
def b37(t):
    o = hall2(0, False) + coat(*HOOK, 1) + fig(t, LENA, 690, 366, .84, ex(4, 5, 1, .5), look=.9, tilt=5, lean=3)
    return doc(cam(o, 1.12, 1060, 560), "happiness")


def b38(t):
    o = home() + couch(1060, 540, 760) + fig(t, HOME, 660, 380, .8, FINALLY, tilt=-10, lean=-5, pose=(-150, 120, 106, 290))
    return doc(cam(o, 1.18, 820, 570), "happiness")


# ------------------------------------------------------------------------------------------------ 3:04 the question nobody asks
def b39(t, q=True):
    o = R(-50, -50, 2020, 1180, "url(#st_wall)") + R(-50, 860, 2020, 300, "#c9a27e")
    if q:
        for p, x, s, lk in ((AUNT, 230, .9, .8), (WED[0], 560, .9, .7), (GUEST[0], 1380, .92, -.7), (STUD[0], 1690, .9, -.8)):
            o += fig(t, p, x, 1080 - 660 * s, s, ex(6, 5, 1, .5, .3), look=lk, pose=(-108, 290, 108, 290))
        for x, y, k in ((70, 150, .9), (420, 40, .9), (1060, 60, .9), (1400, 170, .9)):
            o += f'<g filter="url(#sh)">{R(x, y, 520 * k, 130 * k, "#fffaf3", 50 * k)}</g>' + txt(x + 260 * k, y + 80 * k, "Are you seeing anyone?", 43 * k, INK)
        o += fig(t, LENA, 960, 440, .86, POLITE, look=-.3)
    else:
        o += fig(t, LENA, 960, 440, .86, ex(6, 6, 1.1, .35), look=.5, gaze_y=-.4, tilt=4) + f'<g filter="url(#sh)">{R(1090, 230, 500, 140, "#fff1c4", 54)}</g>' + txt(1340, 318, "Do you want to?", 56, "#b5462a") + glow(1340, 300, 420, .5)
        o = cam(o, 1.35, 1130, 560)
    return doc(o)


def mini(x, y, k, c, hair="#3a2a1e", skin="#e0aa84"):
    return f'<g transform="translate({x},{y}) scale({k})">{R(-26, 0, 52, 74, c, 22)}{E(0, -24, 23, 25, skin)}<path d="M-25,-24 Q-24,-54 0,-54 Q24,-54 25,-24 Q0,-42 -25,-24 Z" fill="{hair}"/></g>'


PEOPLE = [(c, h, s) for c, h, s in zip(("#8271b5", "#c96f65", "#8ba987", "#83b5d2", "#e6b75a", "#4f86a8", "#b9a0a8") * 20, ("#3a2a1e", "#8a4b2c", "#2b1d16", "#b98a4a", "#8a7a72") * 28, ("#e0aa84", "#c68a5e", "#8a5a3c", "#f0c9a8") * 35)]


def b41(t):
    """Ten groups of people become one crowd."""
    o = R(-50, -50, 2020, 1180, "#f5ebdd")
    for g in range(10):
        cx, cy = 230 + 365 * (g % 5), 270 + 370 * (g // 5)
        o += E(cx, cy + 30, 160, 135, "#e9d7bf") + "".join(mini(cx - 88 + 58 * (i % 4) + 28 * (i // 4 % 2), cy - 40 + 62 * (i // 4), .72, *PEOPLE[(g * 7 + i * 3) % 130]) for i in range(11))
    return doc(o + f'<g filter="url(#sh)">{R(640, 390, 640, 110, "#fffaf3", 55)}</g>' + txt(960, 464, "nearly 6,000 single adults", 46, INK))


def b42(t):
    """A tendency, not a law: the line climbs, the people sit loosely around it."""
    o = R(-50, -50, 2020, 1180, "#f5ebdd") + f'<path d="M300,140 V800 H1700" stroke="{P["wood"]}" stroke-width="9" fill="none" stroke-linecap="round"/>' + '<path d="M340,720 Q960,560 1660,250" stroke="#e6b75a" stroke-width="60" fill="none" opacity=".35" stroke-linecap="round"/>'
    rnd = random.Random(7)
    pts = []
    while len(pts) < 46:                                                   # r is about -.5 in the study: a clear tendency with a wide scatter
        x = rnd.uniform(370, 1660)
        y = 690 - 400 * (x - 340) / 1320 + rnd.gauss(0, 105)
        if 190 < y < 720 and all(abs(x - a) > 46 or abs(y - b) > 62 for a, b in pts):
            pts.append((x, y))
    o += "".join(mini(x, y, .74, *PEOPLE[i * 3 % 130]) for i, (x, y) in enumerate(sorted(pts, key=lambda q: q[1])))
    o += txt(330, 866, "wants a partner very much", 42, INK, 800, "start") + txt(1690, 866, "hardly at all", 42, INK, 800, "end") + txt(330, 120, "satisfied with being single", 42, INK, 800, "start")
    return doc(o)


def b43(t):
    o = cam(S.wedding(), 1.15, 960, 500) + R(-50, -50, 2020, 1180, "#3a2c28", 0, .42) + glow(820, 480, 520, .5) + chair(1130, 430, 1.1, dash=True) + chair(790, 430, 1.1) + fig(t, LENA, 790, 440, 1.0, HAPPY, half_=True, look=-.1, pose=(-60, 200, 60, 200)) + R(400, 760, 1080, 30, "#fffaf3", 12) + R(430, 790, 1020, 340, "#f1e5d3") + plate(790, 758) + plate(1130, 758)
    return doc(o + back(AUNT, 1660, 520, 1.35))


# ------------------------------------------------------------------------------------------------ 3:35 two apartments
TWO = (GUEST[1], STUD[0])


def b44(t):
    empty = walls(floor=820) + S.picture(840, 190, 240, 170, "#8ba987") + R(470, 200, 250, 620, P["wood"], 6) + R(490, 220, 210, 600, "#c96f65", 4) + E(674, 530, 11, 11, "#e6b75a") + couch(1020, 540, 620) + floor_lamp(1390, 870, True)
    return doc(F.half(cam(empty, 1.05, 950, 560, dx=-480), 0, "ta") + F.half(cam(empty, 1.05, 950, 560, dx=480), 960, "tb") + R(953, 0, 14, 1080, "#fffaf3"))


def b45(t):
    return doc(apartment(TWO[0], 0, "ta", True) + apartment(TWO[1], 960, "tb", False) + R(953, 0, 14, 1080, "#fffaf3"))


def corridor():
    o = R(-50, -50, 2020, 1180, "#d9c3ab") + R(-50, 860, 2020, 300, "#96745a") + R(-50, 846, 2020, 16, P["wood"]) + R(-50, 60, 2020, 12, P["wood"])
    for x, n in ((430, "4A"), (1160, "4B")):
        o += R(x - 26, 214, 382, 646, P["wood"], 6) + R(x, 240, 330, 620, "#c96f65", 4) + R(x + 44, 290, 242, 210, _shade("#c96f65", -.1), 8) + R(x + 44, 560, 242, 220, _shade("#c96f65", -.1), 8) + E(x + 294, 550, 14, 14, "#e6b75a") + txt(x + 165, 200, n, 46, INK) + R(x, 852, 330, 9, "#ffe2a0") + f'<path d="M{x},861 H{x + 330} L{x + 400},980 H{x - 70} Z" fill="#ffe2a0" opacity=".4"/>' + R(x + 30, 872, 270, 40, "#a8876a", 6)
    return o + glow(960, 60, 620, .5)


def b46(t):
    return doc(corridor())


def b47(t, wide=False):
    if not wide:
        o = walls(floor=820) + R(300, 200, 250, 620, P["wood"], 6) + R(320, 220, 210, 600, "#c96f65", 4) + couch(1020, 540, 760) + floor_lamp(1520, 870, True) + sit(TWO[0], 1020, 545, .62, ex(5, 2, .9, .3), look=-.4, tilt=-4, pose=(-34, 140, 34, 140), held=F_mug)
        return doc(cam(o, 1.4, 920, 600), "happiness")
    o = night_street() + facade(300, 120, 1320, 900, "#6a5a72", 6, 4, ((2, 1), (3, 1), (0, 3), (5, 2), (1, 0))) + R(-50, 1020, 2020, 200, "#4a4450")
    for x, p, e, lk in ((850, TWO[0], ex(5, 2, .9, .3), -.5), (1070, TWO[1], SOFT, .2)):
        o += f'<clipPath id="w{x}">{R(x - 62, 390, 124, 136, "#fff", 6)}</clipPath><g clip-path="url(#w{x})">{fig(t, p, x, 482, .40, e, half_=True, look=lk)}</g>'
    return doc(o + glow(960, 455, 360, .5))


def F_mug(h, s):
    return mug((h[0][0] + h[1][0]) / 2, (h[0][1] + h[1][1]) / 2 + 44 * s, T, 1, .9 * s)


# ------------------------------------------------------------------------------------------------ 4:00 Jess
def studio(t, e, k, c, dx=0, **kw):
    o = walls(floor=860) + floor_lamp(420, 900, True) + '<path d="M1000,980 L1110,110 M1600,980 L1490,110" stroke="#96745a" stroke-width="22"/>' + S.blue_painting(880, 175, 837, 581, False)
    return cam(o + fig(t, JESS, 690, 400, .9, e, pose=kw.pop("pose", (-108, 290, 84, -62)), held=S.ear(0), **kw), k, *c, dx=dx)


def floor_call(t, e, k, c, dx=0, y=640, **kw):
    """She sits on the hall floor, back against the wall, under the coat hooks."""
    return cam(hall2(0, False) + coat(*HOOK, 1) + sit(LENA, 920, y, .72, e, pose=(-110, 265, 84, -62), held=S.ear(0), **kw), k, *c, dx=dx)


def b48(t):
    a = cam(hall2(0, False) + coat(*HOOK, 1) + fig(t, LENA, 700, 366, .84, ex(5, 4, 1, .4), look=.4, pose=(-108, 290, 84, -62), held=S.ear(0)), 1.25, 720, 560, dx=-480)
    return doc(F.half(a, 0, "ja") + F.half(studio(t, ex(7, 7, 1.1, .8, .35), 1.25, (720, 580), 480, look=-.3, tilt=-6), 960, "jb") + R(953, 0, 14, 1080, "#fffaf3"))


def b49(t, down=True):
    if not down:
        return doc(cam(hall2(0, False) + coat(*HOOK, 1) + fig(t, LENA, 920, 430, .78, ex(4, 2, .9, .5), look=.3, feet=[(840, 950), (1010, 950)], sink=40, pose=(-150, 230, 84, -62), held=S.ear(0)), 1.3, 900, 600))
    return doc(floor_call(t, ex(8, 3, 1, .05, .2), 1.55, (900, 690), look=-.3, gaze_y=-.2, tilt=-4))


def b50(t):
    return doc(studio(t, ex(6, 4, .8, .7), 1.9, (720, 470), look=-.4, tilt=7), "happiness")


def b51(t):
    """Two lit windows in one dark town."""
    o = night_street() + facade(60, 330, 620, 700, "#3b4560", 4, 4) + facade(760, 470, 420, 560, "#46415e", 3, 3) + facade(1250, 260, 600, 770, "#3f4a58", 4, 4) + R(-50, 1020, 2020, 200, "#333a4a")
    o += f'<path d="M420,330 Q960,60 1500,290" stroke="#ffd98f" stroke-width="7" stroke-dasharray="4 22" stroke-linecap="round" fill="none"/>'
    for x, y, p, e, lk in ((370, 470, LENA, LAUGH, .5), (1550, 430, JESS, LAUGH, -.5)):
        o += glow(x, y, 360, .7) + R(x - 142, y - 132, 284, 264, "#765640", 10) + f'<clipPath id="v{x}">{R(x - 128, y - 118, 256, 236, "#fff", 6)}</clipPath><g clip-path="url(#v{x})">{R(x - 128, y - 118, 256, 236, "#ffe3ae")}{fig(t, p, x, y + 36, .62, e, half_=True, look=lk, pose=(-108, 290, 84, -62), held=S.ear(0))}</g>'
    return doc(o)


# ------------------------------------------------------------------------------------------------ 4:24 the question to borrow
def page(inner, bg="#a8876a"):
    return R(-50, -50, 2020, 1180, bg) + f'<g filter="url(#sh)" transform="rotate(-1.5 960 540)">{R(430, 60, 1060, 860, "#fffaf3", 16)}{inner}</g>'


def sky_strip():
    return txt(960, 170, "My Saturday", 84, INK)


def b52(t):
    return doc(page(sky_strip() + f'<rect x="530" y="230" width="860" height="560" rx="24" fill="none" stroke="#cdbfa9" stroke-width="7" stroke-dasharray="26 18"/>') + mug(230, 560, t, 1, 1.8) + turn(R(1610, 380, 26, 380, "#e6b75a", 8) + f'<path d="M1610,760 h26 l-13,42 Z" fill="{INK}"/>', 18, 1620, 560))


def b53(t):
    o = R(-50, -50, 2020, 1180, "#f5ebdd") + R(-50, 830, 2020, 320, "#c9a27e") + city_window(1180, 150, 440, 400, .1, False) + R(190, 470, 860, 360, "#96745a", 40) + R(230, 540, 780, 200, "#e9e2f2", 60) + "<!--case-->" + '<path d="M150,660 Q600,600 1100,660 V880 H150 Z" fill="#83b5d2"/>' + R(190, 850, 30, 80, "#765640") + R(1020, 850, 30, 80, "#765640")
    case = R(560, 800, 330, 180, "#c96f65", 22) + R(690, 774, 70, 34, "#765640", 10) + "".join(R(x, 800, 16, 180, "#9c4f47") for x in (610, 824))
    clock = R(1150, 700, 230, 200, "#765640", 12) + R(1170, 720, 190, 70, "#96745a", 8) + E(1265, 640, 62, 62, "#e6b75a") + E(1265, 640, 48, 48, "#fffaf3") + f'<path d="M1265,640 V606 M1265,640 L1242,626" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>'
    return doc(cam(o.replace("<!--case-->", case) + clock + f'<path d="M1180,560 L1620,560 L1500,1100 L800,1100 Z" fill="#ffe7b0" opacity=".28"/>', 1.15, 900, 620))


def b54(t):
    a = V_BED
    b = R(0, 0, 400, 300, "#c9b093") + R(130, 20, 140, 260, "#2a2f3a", 22) + R(140, 34, 120, 232, "#fffaf3", 14) + R(150, 70, 74, 34, "#eadbc4", 14) + R(176, 116, 74, 34, "#8271b5", 14) + R(150, 162, 60, 34, "#eadbc4", 14)
    c = R(0, 0, 400, 300, "#96745a") + E(200, 160, 120, 110, "#fffaf3") + E(200, 160, 84, 76, "#f1e5d3") + R(40, 80, 12, 160, "#dfe7e4", 5) + R(346, 80, 12, 160, "#dfe7e4", 5)
    o = R(-50, -50, 2020, 1180, "#e9d7bf")
    for i, (v, q) in enumerate(((a, "Where do you wake up?"), (b, "Who do you text?"), (c, "What's for dinner?"))):
        o += card(110 + 600 * i, 230, 500, 375, v, (-2, 1.5, -1)[i], f"q{i}") + txt(360 + 600 * i, 730, q, 46, INK)
    return doc(o)


def b55(t):
    doodle = card(560, 260, 340, 255, V_CEREAL, -2, "d1") + card(980, 300, 340, 255, V_BOOK, 2, "d2") + card(760, 540, 340, 255, V_SEA, 1, "d3")
    o = page(sky_strip() + doodle) + turn(R(1540, 640, 190, 100, "#e9b8a8", 18) + R(1540, 640, 80, 100, "#4f86a8", 18), -12, 1630, 690)
    return doc(o + _taper((1930, 1180), (1740, 840), 150, 110, "#4f86a8") + _hand(1700, 770, 3.0, "#c68a5e", -30, 1))


def seats(t, two):
    o = carriage(t)
    o += fig(t, TWO[1], 665, 770, 1.2, LAUGH if two else SOFT, half_=True, look=.75 if two else .5, gaze_y=0 if two else -.2, tilt=6 if two else 2, pose=(-60, 220, 60, 220))
    if two:
        o += fig(t, GUEST[0], 1255, 770, 1.2, HAPPY, half_=True, look=-.75, tilt=-6, pose=(-60, 220, 60, 220))
    else:
        o += R(1160, 860, 190, 150, "#c96f65", 26) + f'<path d="M1200,864 q55,-90 110,0" stroke="#9c4f47" stroke-width="16" fill="none"/>'
    return doc(o, "happiness")


def b58(t):
    o = page(sky_strip() + card(620, 260, 680, 510, v_train(TWO[1]), 0, "yy"), "#c9b093")
    o += fig(t, AUNT, 1730, 470, 1.3, ex(8, -2, .85, -.1), look=-.9, gaze_y=.2, tilt=-15, pose=(-90, 250, 90, 270))
    return doc(o + _taper((120, 1180), (360, 900), 170, 120, STUD[0]["shirt"]) + _hand(410, 850, 3.6, STUD[0]["skin"], 40, -1))


# ------------------------------------------------------------------------------------------------ 5:01 coffee
def cafe(t, le, me, lk=None, mk=None, k=1.0, c=(960, 540), mood="relationships"):
    lk, mk = dict(look=.7, pose=(-60, 196, 60, 196)) | (lk or {}), dict(look=-.7, pose=(-40, 176, 40, 176)) | (mk or {})
    o = walls(floor=900) + R(300, 90, 1320, 520, P["wood"], 14) + f'<clipPath id="cf">{R(326, 116, 1268, 468, "#fff", 6)}</clipPath><g clip-path="url(#cf)">{R(300, 90, 1320, 560, "#cfe6ee")}' + "".join(R(300 + 230 * i, 200 + 40 * (i % 3), 220, 460, q) + "".join(R(330 + 230 * i + 84 * a, 240 + 40 * (i % 3) + 110 * b, 54, 70, "#fdf3dd", 5) for a in range(2) for b in range(3)) for i, q in enumerate(("#d9b98c", "#c98f70", "#a9b7a4", "#e3c9a0", "#b9a0a8", "#d9b98c"))) + "</g>"
    o += fig(t, LENA, 680, 510, 1.0, le, half_=True, **lk) + fig(t, MAN, 1230, 510, 1.0, me, half_=True, **mk) + table() + mug(600, 726, t, 1, .95) + mug(1226, 726, t, 1, .95)
    return doc(cam(o, k, *c), mood)


# ------------------------------------------------------------------------------------------------ 5:24 the party, and home
def party(t, k=1.0, c=(960, 540)):
    o = walls(floor=860) + "".join(f'<path d="M{x},0 L{x + 130},0 L{x + 65},110 Z" fill="{q}"/>' for x, q in zip(range(-40, 1960, 150), ("#c96f65", "#e6b75a", "#8ba987", "#83b5d2", "#8271b5") * 3))
    for x, y, q in ((170, 250, "#c96f65"), (290, 190, "#e6b75a"), (1740, 220, "#83b5d2"), (1640, 300, "#8271b5")):
        o += f'<path d="M{x},{y + 90} Q{x + 20},{y + 300} {x - 10},{y + 560}" stroke="#a39486" stroke-width="4" fill="none"/>' + E(x, y, 74, 90, q) + E(x - 24, y - 34, 14, 22, "#ffffff", .5)
    return cam(o, k, *c)


def b63(t):
    o = party(t) + fig(t, LENA, 720, 370, .86, ex(3, 3, 1, .7, .15), look=.7, pose=(-108, 290, 40, 150), held=S.with_cup) + fig(t, AUNT, 1210, 400, .82, ex(6, 5, 1.05, .5, .2), look=-.7, lean=-4, pose=(-150, 130, 108, 290))
    return doc(o, "happiness")


def b64(t):
    o = party(t, 1.3, (960, 480)) + fig(t, LENA, 650, 540, 1.16, CALM, look=.65, pose=(-108, 280, 40, 150), held=S.with_cup) + fig(t, AUNT, 1250, 550, 1.16, ex(10, -4, .8, -.1, .35), look=-.7, tilt=-17, nod=6, lean=-3, pose=(-240, 112, 20, 74))
    return doc(o + f'<g transform="rotate(-6 1500 300)">{txt(1540, 300, "Aw.", 120, "#c96f65")}</g>', "happiness")


def b65(t, on=True):
    o = blur(party(t, 1.12, (960, 520))) + fig(t, LENA, 960, 470, 1.35, ex(5, 3, .95, .1) if on else ex(4, 5, .95, .75), nod=8 if on else 3, gaze_y=.9 if on else .5, look=.25, pose=(-108, 290, 108, 290))
    return doc(o + (S.sticker(1010, 726, 1.5, 4) if on else turn(S.sticker(1190, 900, 1.5), 34, 1190, 900) + '<path d="M1040,720 Q1130,740 1170,820" stroke="#fffaf3" stroke-width="7" stroke-dasharray="6 20" stroke-linecap="round" fill="none"/>'), "happiness")


def b67(t):
    o = carriage(t)
    o += fig(t, LENA, 665, 770, 1.2, SOFT, half_=True, look=.45, gaze_y=-.2, tilt=3, pose=(-60, 220, 60, 220)) + f'<path d="M1100,90 L1500,90 L1420,1130 L900,1130 Z" fill="#fff1c4" opacity=".28"/>'
    return doc(o, "happiness")


def b69(t):
    return doc(cam(home() + couch(960, 540) + fig(t, LENA, 1440, 380, .78, SOFT, look=-.6, pose=(-108, 290, 170, 40)), 1.0, 960, 540), "happiness")


def b70(t):
    o = home() + couch(960, 540) + sit(HOME, 960, 545, .62, ex(2, 3, .55, .8), look=.1, tilt=5, pose=(-34, 130, 34, 130), held=F_mug)
    return doc(cam(o, 1.28, 900, 590), "happiness")


def b71(t):
    return doc(page(sky_strip() + card(620, 250, 680, 510, v_train(None) + txt(105, 225, "?", 90, "#fffaf3") + txt(285, 225, "?", 90, "#fffaf3"), 0, "em")), "happiness")


def b72(t):
    o = hall2(0, False) + coat(*HOOK, 1) + fig(t, LENA, 600, 340, .78, HAPPY, look=.1, tilt=5, pose=(-108, 292, 176, -110))
    return doc(cam(o, 1.03), "happiness")


# number, start, title, drawing. * = new; the others are approved pictures from storyboard v2 / the first film
B = [
    ("1", 0, "restaurant", lambda: F.s1(2.5)), ("2", 3.7, "walking home", lambda: F.s2(5.9)),
    ("3", 7.5, "coat, door", lambda: M.shot3(8.7)), ("4", 11.2, "SHOULDERS 1", lambda: M.shot4(13.6)),
    ("5*", 15.0, "Adam's message", lambda: b5(T)), ("6*", 20.1, "close, puzzled", lambda: b6(T)),
    ("7", 23.9, "mirror", lambda: F.s5(18.2)), ("8*", 29.6, "table for next Friday", lambda: b8(T)),
    ("9a*", 35.5, "what people picture", lambda: b9(T)), ("9b*", 39.6, "how it really is", lambda: b9(T, True)),
    ("10*", 41.0, "waiting to feel lonely", lambda: b10(T)), ("11*", 45.2, "the bigger plant", lambda: b11(T)),
    ("12", 47.6, "diagonally", lambda: F.s11(49.4)), ("13", 49.1, "cereal, standing", lambda: F.s12(50.6)),
    ("14*", 52.1, "wants the ocean", lambda: b14(T)), ("15", 56.3, "train", lambda: F.s13(57.4)), ("16", 58.5, "nobody to ask", lambda: F.s14(61.5)),
    ("17*", 60.9, "flu, her own soup", lambda: b17(T)), ("18*", 65.8, "her own room, lit", lambda: b18(T)),
    ("19*", 71.5, "almost a no", lambda: b19(T)), ("20", 74.2, "wedding, aunt", lambda: F.s15(68.0)),
    ("21", 80.1, "the aw", lambda: F.s16(72.3)), ("22", 85.1, "smile goes", lambda: F.s17(75.9)),
    ("23*", 89.6, "the aw sticks", lambda: b23(T)), ("24*", 94.2, "her life from outside", lambda: b24(T)),
    ("25*", 100.3, "by the cake", lambda: b25(T)), ("26*", 108.9, "says yes", lambda: b26(T)),
    ("27*", 113.2, "he remembered", lambda: b27(T)), ("28*", 117.6, "next table looks", lambda: b28(T)),
    ("29*", 121.0, "looking for a problem", lambda: b29(T)), ("30*", 125.8, "he asks", lambda: b30(T)),
    ("31a*", 134.2, "Saturday appears", lambda: b31(T, 3)), ("31b*", 140.8, "and fills up", lambda: b31(T, 6)),
    ("32*", 145.1, "the candle", lambda: b32(T)), ("33a*", 149.4, "Adam, kindly", lambda: b33(T)), ("33b*", 152.3, "nobody else in it", lambda: b33(T, False)),
    ("34*", 156.4, "tries to add someone", lambda: b34(T)), ("35*", 163.2, "already full", lambda: b35(T)),
    ("36", 168.0, "SHOULDERS 2, same frame", lambda: M.shot4(13.9)), ("37*", 172.9, "she looks in", lambda: b37(T)), ("38*", 177.4, "HOMESICK", lambda: b38(T)),
    ("39*", 183.7, "everyone asks", lambda: b39(T)), ("40*", 188.2, "the other question", lambda: b39(T, False)),
    ("41*", 192.2, "ten groups", lambda: b41(T)), ("42*", 198.5, "the finding", lambda: b42(T)), ("43*", 207.1, "what the aunt saw", lambda: b43(T)),
    ("44*", 215.5, "two apartments", lambda: b44(T)), ("45*", 220.0, "door / home", lambda: b45(T)), ("46*", 226.3, "from the hallway", lambda: b46(T)),
    ("47a*", 229.7, "nothing wrong with you", lambda: b47(T)), ("47b*", 237.2, "a different apartment", lambda: b47(T, True)),
    ("48*", 239.5, "calls Jess", lambda: b48(T)), ("49a*", 243.1, "slides down", lambda: b49(T, False)), ("49b*", 246.7, "says it", lambda: b49(T)),
    ("50*", 249.3, "Jess knew", lambda: b50(T)), ("51*", 254.2, "two lit windows", lambda: b51(T)),
    ("52*", 263.9, "the question", lambda: b52(T)), ("53*", 269.2, "not a vacation", lambda: b53(T)), ("54*", 273.6, "go slowly", lambda: b54(T)), ("55*", 279.8, "don't fix it", lambda: b55(T)),
    ("56*", 282.2, "someone next to you", lambda: seats(T, True)), ("57*", 290.0, "no one, and fine", lambda: seats(T, False)), ("58*", 294.5, "it's yours", lambda: b58(T)),
    ("59*", 300.7, "Sunday coffee", lambda: cafe(T, CALM, KIND)), ("60*", 305.3, "she tells him", lambda: cafe(T, ex(6, 1, .95, .35, .2), ex(7, 0, .95, 0), dict(pose=(-60, 196, 40, 110)), None, 1.65, (760, 500))),
    ("61*", 312.7, "the train", lambda: cafe(T, ex(5, 1, .9, .2), ex(5, 0, .8, .4), None, dict(look=-.5, tilt=-4), 1.8, (1190, 510))), ("62*", 319.5, "it stings", lambda: cafe(T, ex(6, -1, .85, 0), ex(6, -2, .7, -.08), dict(gaze_y=.3), dict(gaze_y=.7, nod=8), .96, (960, 540), "loneliness")),
    ("63*", 323.8, "same aunt", lambda: b63(T)), ("64*", 330.0, "aw again", lambda: b64(T)), ("65*", 334.1, "waits for it to stick", lambda: b65(T)), ("66*", 337.4, "it didn't", lambda: b65(T, False)),
    ("67*", 338.6, "an open seat", lambda: b67(T)), ("68", 347.5, "SHOULDERS 3, same frame", lambda: M.shot4(14.9)), ("69*", 351.8, "lamp, couch, plant", lambda: b69(T)), ("70*", 355.9, "she's home", lambda: b70(T)),
    ("71*", 361.4, "who's in yours?", lambda: b71(T)), ("72*", 366.6, "goodbye", lambda: b72(T)),
]


def board(prefix, names=(), cols=3, cw=640):
    import tempfile
    from concurrent.futures import ThreadPoolExecutor

    from modules.illustration_kit import render_svg
    q = [b for b in B if not names or b[0].strip("*") in names]
    with tempfile.TemporaryDirectory() as td, ThreadPoolExecutor(4) as pool:
        fs = list(pool.map(lambda j: (f"{j[1][0]}  {int(j[1][1] // 60)}:{j[1][1] % 60:04.1f}  {j[1][2]}", render_svg(j[1][3](), Path(td) / f"{j[0]}.png", 1920, 1080)), enumerate(q)))
        print(*S.sheets(fs, prefix, cols=cols, cw=cw, per=12 if cols == 3 else cols * 6))


if __name__ == "__main__":
    board(sys.argv[2], sys.argv[3:])
