"""Long video "Why You Feel Relieved When the Date Is Over" (people-who-prefer-being-single): 16:9 shots.

STAGE: STORYBOARD v2 (direction notes approved by the owner, 2026-12-31: "اوکیه، قاب‌های اصلاح‌شده رو بکش و بفرست").
Before that: (owner, 2026-12-31: "اول استوری بردو‌که دراوردی بفرست اگه اوکی دادم بساز"). Each shot function draws one real
frame in the channel's established look (WARM CINEMATIC MODERN, rig v4, style.brand). The owner allowed a light polish
("میتونی سبک‌و بهترش کنیا ولی کلیاتش یکی باشه"): soft light pools, contact shadows and a foreground layer; characters, palette and pipeline
stay as they are. Movement for each shot is written in responses/storyboard_v1.md and is built only after the owner's OK.

Run:  python stories/single_life_anim.py board OUT_PREFIX [first last]
"""
from __future__ import annotations

import itertools
import math
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.character import _hand, _shade, _taper, character as rig  # noqa: E402
from modules.illustration_kit import svg_doc  # noqa: E402
from modules.style import CAST, P, brand, defs, picture, plant, shelf  # noqa: E402
from stories.adhd_short import txt  # noqa: E402
from stories.doing_nothing_short import crossed, hands, mug, phone_held, sky  # noqa: E402  (also adds the free "@" hand poses)

_ids = itertools.count(1)
ROOT = Path(__file__).resolve().parent.parent
W, H = 1920, 1080
INK = P["ink"]
LENA, JESS, MAN = CAST["lena"], CAST["jess"], CAST["stranger"]
AUNT = dict(shirt="#b5625a", skin="#e8b896", hair="#8a7a72", grey="#c9bdb4", hair_style="bob", pants="#5c4231", shoes="#2a2420")
GUEST = [dict(shirt="#d9a441", skin="#c68a5e", hair="#2b1d16", hair_style="short", pants="#3b4a63", shoes="#2a2420"),
         dict(shirt="#4f86a8", skin="#f0c7a4", hair="#7a4a2a", hair_style="long", pants="#4a3f45", shoes="#2a2420"),
         dict(shirt="#a8876a", skin="#8a5a3c", hair="#1f1611", hair_style="messy", pants="#3a3f4f", shoes="#2a2420")]
GUEST += [dict(shirt="#6b8f71", skin="#f0c7a4", hair="#3a2a1e", hair_style="short", pants="#3a3f4f", shoes="#2a2420"),
          dict(shirt="#7d7672", skin="#d9a07a", hair="#8a7a72", hair_style="bob", pants="#4a3f45", shoes="#2a2420")]      # gallery only
WED = [dict(shirt="#6b8f71", skin="#e8b896", hair="#b98a4a", hair_style="short", pants="#4a3f45", shoes="#2a2420"),
       dict(shirt="#e3a48f", skin="#8a5a3c", hair="#1f1611", hair_style="long", pants="#5c4231", shoes="#2a2420")]
COUPLE = [dict(shirt="#6b8f71", skin="#d9a07a", hair="#3a2a1e", hair_style="messy", pants="#4a3f45", shoes="#2a2420"),
          dict(shirt="#d98b5f", skin="#f0c7a4", hair="#a8672f", hair_style="bob", pants="#3a3f4f", shoes="#2a2420")]
STUD = [dict(shirt="#7f9c5a", skin="#c68a5e", hair="#2b1d16", hair_style="bob", pants="#3b4a63", shoes="#2a2420"),
        dict(shirt="#d98b5f", skin="#f0c7a4", hair="#a8672f", hair_style="messy", pants="#4a3f45", shoes="#2a2420")]
HOME = {**LENA, "shoes": "#e3b48c"}                                       # bare feet at home
SOFT = dict(brow_in=3, brow_out=1, eye=.8, smile=.55, open=0)            # content, not grinning
SHUT = dict(brow_in=3, brow_out=0, eye=.05, smile=.45, open=0)           # eyes closed, breath out
POLITE = dict(brow_in=3, brow_out=2, eye=.9, smile=.75, open=0)          # the smile she wears for others
SMALL = dict(brow_in=6, brow_out=-1, eye=.85, smile=-.12, open=0)        # uneasy, kept in
HURT = dict(brow_in=7, brow_out=-3, eye=.85, smile=-.35, open=0)


# ------------------------------------------------------------------------------------------------ frame helpers
def R(x, y, w, h, c, r=0, o=1.0) -> str:
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" opacity="{o}"/>'


def E(x, y, rx, ry, c, o=1.0) -> str:
    return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{c}" opacity="{o}"/>'


def glow(x, y, r, o=.6, c="gw") -> str:
    return f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r}" fill="url(#{c})" opacity="{o}"/>'


def cam(b, k=1.0, cx=960, cy=540, dx=0, dy=0) -> str:
    return f'<g transform="translate({960 + dx},{540 + dy}) scale({k}) translate({-cx},{-cy})">{b}</g>'


def doc(b, mood=None, tint=None, to=.2) -> str:
    pre = ('<defs><radialGradient id="vg" cx=".5" cy=".46" r=".85"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".26"/></radialGradient>'
           '<radialGradient id="gw"><stop offset="0" stop-color="#ffe3a8" stop-opacity=".95"/><stop offset=".45" stop-color="#ffd48a" stop-opacity=".38"/><stop offset="1" stop-color="#ffd48a" stop-opacity="0"/></radialGradient>'
           '<radialGradient id="gb"><stop offset="0" stop-color="#cfe6f4" stop-opacity=".9"/><stop offset="1" stop-color="#9fc4de" stop-opacity="0"/></radialGradient>'
           '<radialGradient id="lamp" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fff4dc" stop-opacity=".75"/><stop offset="1" stop-color="#fff4dc" stop-opacity="0"/></radialGradient>'
           '<filter id="lift" x="-30%" y="-10%" width="160%" height="120%"><feDropShadow dx="12" dy="8" stdDeviation="11" flood-color="#342b27" flood-opacity=".24"/></filter><filter id="blur"><feGaussianBlur stdDeviation="9"/></filter><filter id="sh" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="0" dy="10" stdDeviation="14" flood-color="#342b27" flood-opacity=".28"/></filter></defs>')
    t = f'<rect width="{W}" height="{H}" fill="{tint}" opacity="{to}" style="mix-blend-mode:multiply"/>' if tint else ""
    return brand(svg_doc(pre + defs() + b + t + f'<rect width="{W}" height="{H}" fill="url(#vg)"/>', W, H), mood)


def ch(p, x, y, s, e="calm", **kw) -> str:
    kw.setdefault("rest", "down")
    kw.setdefault("full", True)
    kw.setdefault("seed", f"{p['shirt']}{int(x)}")
    # soft shadow behind the figure: it lifts the characters off the set (polish, 2026-12-31)
    return f'<g filter="url(#lift)">{rig(p, x, y, s, kw.pop("t", .5), expr=e, **kw)}</g>'


def back(p, x, y, s, up=0.0) -> str:
    """A person seen from behind (foreground shoulders): same body, hair instead of a face."""
    hx, hy, k = x, y - 92 * s, s * 1.12
    h = E(hx, hy, 66 * k, 70 * k, p["hair"])
    if p["hair_style"] == "bun":
        h += E(hx + 3 * k, hy - 66 * k, 30 * k, 29 * k, p["hair"]) + f'<path d="M{hx - 14 * k},{hy - 74 * k} q14,-14 32,-2" stroke="{_shade(p["hair"], .2)}" stroke-width="{4 * k}" fill="none"/>'
    if p["hair_style"] == "curly":
        h = E(hx, hy, 62 * s, 64 * s, p["hair"]) + "".join(E(hx + 60 * s * math.cos(a), hy + 58 * s * math.sin(a), 21 * s, 21 * s, p["hair"]) for a in [i * math.pi / 6 for i in range(12)])
        h += "".join(f'<path d="M{hx + dx * s - 11 * s},{hy + dy * s} q{11 * s},{-15 * s} {22 * s},0" stroke="{_shade(p["hair"], .16)}" stroke-width="{4.5 * s}" fill="none" stroke-linecap="round"/>' for dx, dy in ((-38, -34), (0, -52), (38, -34), (-18, -12), (22, -8), (-42, 12), (2, 22), (44, 18)))
    c = p["shirt"]
    strands = "".join(f'<path d="M{hx + d * k},{hy - 60 * k} Q{hx + 1.5 * d * k},{hy - 10 * k} {hx + d * k},{hy + 48 * k}" stroke="{_shade(p["hair"], .12)}" stroke-width="{4 * k}" fill="none" opacity=".6"/>' for d in (-32, -10, 14, 36)) if p["hair_style"] != "curly" else ""
    h += strands
    return (legs_back(p, x, y, s) + R(x - 17 * s, y - 50 * s, 34 * s, 60 * s, _shade(p["skin"], -.08), 8) + _taper((x - 88 * s, y + 40 * s), (x - 112 * s, y + 250 * s), 58 * s, 46 * s, _shade(c, -.1)) + _taper((x + 88 * s, y + 40 * s), (x + 112 * s, y + 250 * s), 58 * s, 46 * s, _shade(c, -.1))
            + f'<path d="M{x - 106 * s},{y + 44 * s} C{x - 104 * s},{y} {x - 60 * s},{y - 8 * s} {x - 34 * s},{y - 10 * s} H{x + 34 * s} C{x + 60 * s},{y - 8 * s} {x + 104 * s},{y} {x + 106 * s},{y + 44 * s} L{x + 90 * s},{y + 326 * s} H{x - 90 * s} Z" fill="{c}"/>'
            f'<path d="M{x - 30 * s},{y - 8 * s} Q{x},{y + 8 * s} {x + 30 * s},{y - 8 * s}" stroke="{_shade(c, -.14)}" stroke-width="{9 * s}" fill="none"/>' + h)


def legs_back(p, x, y, s) -> str:
    c = p["pants"]
    return E(x, y + 768 * s, 150 * s, 20 * s, INK, .16) + "".join(_taper((x + d * 46 * s, y + 320 * s), (x + d * 54 * s, y + 730 * s), 84 * s, 58 * s, c) + R(x + d * 54 * s - 36 * s, y + 726 * s, 72 * s, 34 * s, p["shoes"], 14 * s) for d in (-1, 1))


def bubble(x, y, s, mine=False, size=46, w=None) -> str:
    lines = s.split("|")
    w = w or max(len(q) for q in lines) * size * .54 + 70
    h = len(lines) * size * 1.25 + 44
    return R(x, y, w, h, "#8271b5" if mine else "#eadbc4", 34) + "".join(txt(x + 36, y + 22 + size * (1.0 + 1.25 * i), q, size, "#ffffff" if mine else INK, 800, "start") for i, q in enumerate(lines))


def handset(inner, x=640, y=70, w=600, h=1120, bg="#fffaf3", hand=True, thumb=(840, 900), sk=None) -> str:
    sk = sk or LENA["skin"]
    o = (_taper((x + 330, 1500), (x + 320, 1130), 380, 290, LENA["shirt"]) + f'<path d="M{x - 10},1140 C{x - 60},960 {x - 40},820 {x + 40},720 H{x + w} C{x + w + 40},880 {x + w + 20},1050 {x + w - 50},1180 Z" fill="{sk}"/>') if hand else ""
    o += f'<g filter="url(#sh)">{R(x, y, w, h, "#2a2f3a", 66)}</g><clipPath id="hs">{R(x + 20, y + 20, w - 40, h - 40, "#fff", 50)}</clipPath><g clip-path="url(#hs)">{R(x + 20, y + 20, w - 40, h - 40, bg)}{inner}</g>' + R(x + w / 2 - 62, y + 34, 124, 24, "#2a2f3a", 12)
    if hand:
        o += "".join(R(x + w - 26, 640 + 92 * i, 58, 76, _shade(sk, -.04), 30) for i in range(4))
        if thumb:
            o += _taper((x + 10, 1190), thumb, 130, 74, sk) + E(thumb[0] + 5, thumb[1] - 10, 19, 23, _shade(sk, .3), .8)
    return o


def head_row(name, col, x=640, y=70, w=600) -> str:
    return R(x + 20, y + 20, w - 40, 120, "#f1e5d3") + E(x + 88, y + 92, 28, 28, col) + txt(x + 134, y + 106, name, 42, INK, 900, "start")


# ------------------------------------------------------------------------------------------------ Lena's flat: one place, always the same
def city_window(x, y, w, h, eve=0.0, night=False) -> str:
    o = R(x - 18, y - 18, w + 36, h + 36, P["wood"], 10)
    if not night:
        q = sky(x, y, w, h, 1.2, eve)
        for i in set(re.findall(r'id="([^"]+)"', q)):       # several windows can stand in one frame: ids must differ
            n = f"{i}w{next(_ids)}"
            q = q.replace(f'id="{i}"', f'id="{n}"').replace(f"url(#{i})", f"url(#{n})")
        o += q
    if night:
        o += R(x, y, w, h, "#263a57") + R(x, y + h * .5, w, h * .5, "#34507a", 0, .6) + "".join(R(x + a * w, y + b * h, c * w, (1 - b) * h, k) for a, b, c, k in ((0, .7, .27, "#1b2536"), (.25, .57, .24, "#222f45"), (.49, .74, .22, "#1b2536"), (.7, .66, .3, "#212d42")))
        o += "".join(E(x + a * w, y + b * h, 2.5, 2.5, "#f4ead8", .8) for a, b in ((.12, .16), (.3, .3), (.42, .12), (.6, .34), (.9, .4))) + glow(x + w * .76, y + h * .22, min(w, h) * .2, .35, "gb") + E(x + w * .76, y + h * .22, 26, 26, "#f4ead8") + "".join(R(x + a * w, y + b * h, 17, 24, "#ffd98f", 2) for a, b in ((.08, .74), (.2, .82), (.36, .62), (.44, .75), (.62, .8), (.7, .88), (.86, .8), (.3, .9)))
    return o + R(x + w / 2 - 7, y, 14, h, P["wood"]) + R(x, y + h * .46, w, 13, P["wood"]) + R(x - 34, y + h + 12, w + 68, 24, P["wood_dark"], 7)


def curtains(x, y, w, h, c="#f0d9b8") -> str:
    o = R(x - 90, y - 48, w + 180, 12, P["wood_dark"], 6)
    for a in (x - 74, x + w - 6):
        o += f'<path d="M{a},{y - 38} H{a + 80} Q{a + 86},{y + h * .5} {a + 84},{y + h + 90} H{a - 4} Q{a - 2},{y + h * .5} {a},{y - 38} Z" fill="{c}"/>' + "".join(f'<path d="M{a + 80 * k},{y - 38} V{y + h + 90}" stroke="{_shade(c, -.1)}" stroke-width="5"/>' for k in (.3, .62))
    return o


def floor_lamp(x, y, on=True) -> str:
    return (glow(x, y - 480, 420, .75) if on else "") + E(x, y, 62, 12, P["wood_dark"]) + R(x - 5, y - 440, 10, 440, P["wood_dark"]) + f'<path d="M{x - 82},{y - 400} L{x - 48},{y - 530} H{x + 48} L{x + 82},{y - 400} Z" fill="{"#ffe2a0" if on else "#e3cfae"}"/>'


def couch(x=960, y=560, w=900) -> str:
    c, a = "#9db4a0", x - w / 2
    d = _shade(c, -.1)
    return (E(x, y + 372, w * .54, 26, INK, .16) + R(a + 30, y, w - 60, 330, c, 62) + R(x - 3, y + 16, 6, 190, d) + R(a + 60, y + 190, w - 120, 104, _shade(c, .1), 34) + R(a + 30, y + 278, w - 60, 78, d, 22)
            + "".join(R(q, y + 118, 104, 236, "#92aa96", 46) + R(q + 14, y + 130, 76, 42, _shade("#92aa96", .12), 21) for q in (a, a + w - 104)) + f'<g transform="rotate(-10 {a + 190} {y + 140})">{R(a + 126, y + 84, 126, 116, "#e6b75a", 28)}</g>')


def walls(night=False, floor=820) -> str:
    o = R(-900, -300, 3400, 1500, "url(#st_wall)") + R(-900, floor - 170, 3400, 170, P["wainscot"]) + R(-900, floor - 176, 3400, 12, P["trim"]) + R(-900, floor, 3400, 700, "url(#st_floor)")
    return o + "".join(f'<path d="M{x},{floor} L{x + (x - 960) * .22},1160" stroke="{P["floor_line"]}" stroke-width="3" opacity=".5"/>' for x in range(-730, 2200, 210))


def living(eve=0.0, night=False, lamp=False, floor=820) -> str:
    o = walls(night, floor) + city_window(190, 130, 460, 430, eve, night) + curtains(190, 130, 460, 430)
    if not night:
        o += f'<path d="M650,560 L980,{floor + 260} L380,{floor + 260} L200,560 Z" fill="#ffe7b0" opacity=".20"/>'
    o += E(960, floor + 92, 720, 74, "#c9a27e") + f'<ellipse cx="960" cy="{floor + 92}" rx="684" ry="60" fill="none" stroke="#f5ebdd" stroke-width="5" opacity=".6"/>'
    return o + picture(830, 170, 300, 210, "#8ba987") + shelf(1230, 330, 360) + floor_lamp(1660, floor + 40, lamp) + plant(120, floor + 40, 1, 1.7) + side_table(1500, floor + 30) + picture(1270, 40, 150, 130, "#83b5d2") + picture(1450, 24, 120, 160, "#c96f65")


def side_table(x, y) -> str:
    return E(x, y + 6, 90, 12, INK, .15) + R(x - 74, y - 150, 148, 16, P["wood_top"], 8) + "".join(R(q, y - 136, 10, 140, P["wood_dark"]) for q in (x - 58, x + 48)) + R(x - 50, y - 166, 92, 16, "#c96f65", 3) + R(x - 42, y - 180, 80, 14, "#4f86a8", 3) + f'<path d="M{x + 2},{y - 216} h34 l-4,36 h-26 Z" fill="#fffaf3"/>'


def door(x, floor, open_=0.0, h=620, w=330, c="#4f86a8") -> str:
    """The front door: the video's motif. open_ 0..1 swings toward us; the panels turn with the leaf, so it can close on screen."""
    y = floor - h
    leaf = R(x, y, w, h, c, 4) + "".join(R(x + 40, y + a, w - 80, b, _shade(c, -.1), 8) + R(x + 48, y + a + 8, w - 96, b - 16, _shade(c, .05), 6) for a, b in ((50, 210), (330, 220))) + E(x + w - 36, y + h * .5, 14, 14, "#e6b75a") + E(x + w / 2, y + 160, 9, 9, "#e6b75a")
    o = R(x - 26, y - 26, w + 52, h + 26, P["wood"], 6)
    if open_ <= .001:
        return o + leaf
    k, sk = 1 - .62 * open_, 28 * open_ / w
    return o + R(x, y, w, h, "#d9b98c") + glow(x + w / 2, y + 150, 260, .8 * min(1, open_ * 3)) + f'<g transform="translate({x},{y}) matrix({k:.4f},{sk:.4f},0,1,0,0) translate({-x},{-y})">{leaf}{R(x, y, w, h, INK, 4, round(.10 * open_, 3))}</g>'


def hall(warm=True, open_=0.0, coat=True, floor=880) -> str:
    """Hallway behind the front door; the living room and its lamp are visible on the right."""
    o = walls(floor=floor) + door(330, floor, open_)
    o += R(780, 300, 250, 16, P["wood_dark"], 6) + "".join(R(806 + 66 * i, 312, 12, 34, "#e6b75a", 6) for i in range(4))
    if coat:
        o += f'<path d="M812,336 q-54,30 -58,120 l-8,220 h140 l-8,-220 q-6,-90 -52,-120 Z" fill="#a8876a"/><path d="M816,350 V676" stroke="{_shade("#a8876a", -.16)}" stroke-width="5"/>'
    o += E(500, floor + 60, 250, 28, "#c9a27e") + R(770, floor - 26, 270, 26, P["wood"], 6)
    # opening to the living room
    o += R(1150, 90, 720, floor - 90, P["trim"]) + f'<clipPath id="op">{R(1176, 116, 668, floor - 116, "#fff")}</clipPath><g clip-path="url(#op)"><g transform="translate(1000,{floor - 700}) scale(.78)">{living(1, warm, warm, 820)}{couch(700, 520, 800)}</g></g>'
    if warm:
        o += f'<path d="M1176,{floor} L1844,{floor} L1500,1160 L700,1160 Z" fill="#ffd48a" opacity=".22"/>' + glow(1480, 520, 620, .5)
    return o


PHONE = (604, 631)          # the phone's one place on the counter
SPOT = (560, 700)           # Lena's place on the kitchen floor, below the phone


def counter_phone(up=False, lit=0.0) -> str:
    x, y = PHONE
    return (glow(x + 44, y - 4, 200, lit, "gb") if lit else "") + R(x, y, 88, 13, "#2a2f3a", 6) + (R(x + 4, y - 1, 80, 5, "#dce8f4", 2) if up else "")


def doorway(warm=1.0, who="") -> str:
    """Left of the kitchen: the hall and the front door. warm 1 = last Friday comes back, 0 = tonight."""
    o = R(-446, 124, 432, 726, P["trim"]) + f'<clipPath id="dw">{R(-420, 150, 380, 700, "#fff")}</clipPath><g clip-path="url(#dw)"><g transform="translate(-628,146) scale(.8)">{hall(False, 0, True)}{who}</g>'
    o += R(-420, 150, 380, 700, "#22304a", 0, .62 * (1 - warm)) + (glow(-240, 380, 460, .3 * warm)) + "</g>"
    return o + (f'<path d="M-420,850 H-40 L420,1400 H-520 Z" fill="#ffd48a" opacity="{.34 * warm:.2f}"/>' + glow(-60, 700, 700, .5 * warm) if warm else "")


def kitchen(night=True, light=1.0, floor=850) -> str:
    c = "#8ba987"
    o = walls(floor=floor) + "".join(R(560 + a * 118, 380 + b * 62, 112, 56, ("#f3e6d2", "#efdfc6")[(a + b) % 2], 5) for a in range(12) for b in range(4))
    o += R(300, 640, 1700, 30, "#c9a27e", 6) + R(300, 670, 1700, floor - 670, _shade(c, -.04)) + "".join(R(330 + i * 235, 694, 205, floor - 722, _shade(c, .08), 8) + R(400 + i * 235, 712, 64, 10, "#e6b75a", 5) for i in range(7))
    o += city_window(690, 130, 380, 290, 0, night) + R(1190, 120, 640, 200, _shade(c, .05), 10) + "".join(R(1206 + i * 208, 136, 194, 168, _shade(c, .13), 8) for i in range(3))
    o += R(20, 220, 270, floor - 212, "#dfe7e4", 24) + R(20, 470, 270, 8, "#b8c7c3") + R(250, 330, 14, 90, "#9fb0ac", 7) + R(250, 520, 14, 120, "#9fb0ac", 7)
    o += f'<path d="M1440,632 v-90 q0,-54 54,-54 q50,0 50,44" stroke="#9fb0ac" stroke-width="18" fill="none"/>' + R(1330, 626, 270, 18, "#dfe7e4", 6) + plant(1120, 640, 1, .75) + mug(1720, 632, 1, 0, .7)
    o += R(330, 470, 210, 10, P["wood_dark"], 5) + "".join(R(350 + 50 * i, 480, 7, 52 + 10 * (i % 2), "#9fb0ac", 3) + E(353 + 50 * i, 546 + 10 * (i % 2), 14, 18, ("#96745a", "#9fb0ac")[i % 2]) for i in range(4))
    o += "".join(R(350 + 62 * i, 572 - 10 * i, 50, 68 + 10 * i, c, 8) + R(354 + 62 * i, 562 - 10 * i, 42, 13, P["wood"], 4) for i, c in enumerate(("#e6b75a", "#f3e6d2", "#c96f65")))
    o += R(1290, 690, 78, 118, "#fffaf3", 6) + R(1290, 772, 78, 10, "#c96f65") + "".join(E(1470 + 38 * i, 60 - 0 * i, 0, 0, "#fff") for i in range(1)) + f'<path d="M300,676 H2000" stroke="{INK}" stroke-width="10" opacity=".10"/>'
    return o + (glow(1000, 60, 760, .5 * light) if light else "")


# ------------------------------------------------------------------------------------------------ gallery
BLUE = "#3f7fae"


def blue_painting(x, y, w, h, frame=True, gap=True) -> str:
    """Jess's big painting: water at night. The lower right corner is the one Lena kept calling not done."""
    o = R(x - 16, y - 16, w + 32, h + 32, "#fffaf3", 4) if frame else ""
    cid = f"bp{int(x)}{int(w)}"
    o += f'<clipPath id="{cid}">{R(x, y, w, h, "#fff")}</clipPath><g clip-path="url(#{cid})">' + R(x, y, w, h, BLUE)
    for i, c in enumerate(("#5b9bc4", "#2f6690", "#7fb3cc", "#285a80", "#4f8fb0")):
        yy = y + h * (.18 + .17 * i)
        o += f'<path d="M{x - 20},{yy} C{x + w * .25},{yy - h * .13} {x + w * .45},{yy + h * .12} {x + w * .7},{yy - h * .02} S{x + w},{yy + h * .05} {x + w + 20},{yy - h * .04} V{yy + h * .11} C{x + w * .8},{yy + h * .16} {x + w * .5},{yy + h * .02} {x + w * .3},{yy + h * .13} S{x},{yy + h * .06} {x - 20},{yy + h * .13} Z" fill="{c}" opacity=".9"/>'
    o += E(x + w * .3, y + h * .2, h * .075, h * .075, "#f6e3b8") + "".join(R(x + w * (.24 + .02 * (i % 3)), y + h * (.36 + .1 * i), w * .12, h * .016, "#f6e3b8", 4, .7) for i in range(5))
    if gap:
        o += f'<path d="M{x + w * .82},{y + h} Q{x + w * .86},{y + h * .86} {x + w},{y + h * .8} V{y + h} Z" fill="#8fb9cf"/>' + "".join(f'<path d="M{x + w * (.87 + .035 * i)},{y + h * .985} l{w * .03},-{h * (.05 + .02 * i)}" stroke="#d6e6ee" stroke-width="{max(2, h * .012)}" stroke-linecap="round"/>' for i in range(3))
    return o + "</g>"


def small_art(x, y, w, h, c, k) -> str:
    return R(x - 10, y - 10, w + 20, h + 20, "#fffaf3", 3) + R(x, y, w, h, c) + (E(x + w * .5, y + h * .55, w * .26, h * .24, _shade(c, .25)) if k % 2 else f'<path d="M{x},{y + h * .7} Q{x + w * .4},{y + h * .3} {x + w},{y + h * .62} V{y + h} H{x} Z" fill="{_shade(c, -.2)}"/>')


def gallery(big=True, floor=840, day=False, left=True) -> str:
    o = R(-300, -300, 2520, 1500, "#efe6da") + R(-300, floor, 2520, 700, "#c9ae90") + R(-300, floor - 16, 2520, 16, "#d9c9b4") + "".join(f'<path d="M{x},{floor} L{x + (x - 960) * .3},1160" stroke="#b3977a" stroke-width="3" opacity=".5"/>' for x in range(-100, 2200, 260))
    o += R(-300, 40, 2520, 12, "#5c4231") + "".join(R(q - 14, 52, 28, 40, "#342b27", 6) + f'<path d="M{q - 12},92 L{q - 190},{floor - 120} H{q + 190} L{q + 12},92 Z" fill="#fff4dc" opacity=".26"/>' for q in (330, 960, 1560))
    if big:
        o += blue_painting(600, 130, 720, 500)
    for i, (x, y, w, h, c) in enumerate(((90, 240, 190, 240, "#e6b75a"), (350, 290, 210, 160, "#c96f65"), (1400, 230, 170, 230, "#8ba987"), (1610, 300, 170, 150, "#d9a441"), (1820, 230, 180, 240, "#8271b5"))):
        if i < 2 and not left:
            continue
        o += small_art(x, y, w, h, c, i)
    o += "".join(R(x, 520, 46, 26, "#fffaf3", 2) + R(x + 7, 528, 32, 4, "#a39486") + R(x + 7, 536, 22, 4, "#a39486") for x in (296, 572, 1336, 1586))
    o += "".join(E(q, floor + 90, 210, 26, "#fff4dc", .4) for q in (330, 960, 1560))
    if day:
        o += '<path d="M1500,-20 L1920,-20 V620 L1180,1080 H700 Z" fill="#fff1c4" opacity=".28"/>'
    return o


def cup(x, y, s=1.0) -> str:
    return f'<path d="M{x - 22 * s},{y - 54 * s} H{x + 22 * s} L{x + 16 * s},{y} H{x - 16 * s} Z" fill="#fffaf3" stroke="#cdb69d" stroke-width="{3 * s}"/>'


def coat_on(x, y, s) -> str:
    return f'<path d="M{x - 70 * s},{y - 26 * s} Q{x},{y - 60 * s} {x + 74 * s},{y - 22 * s} L{x + 60 * s},{y + 250 * s} Q{x},{y + 276 * s} {x - 62 * s},{y + 246 * s} Z" fill="#a8876a"/><path d="M{x + 8 * s},{y - 20 * s} L{x + 2 * s},{y + 250 * s}" stroke="{_shade("#a8876a", -.14)}" stroke-width="{5 * s}"/>'


def with_coat(h, s):
    return coat_on(h[1][0], h[1][1], s)


def with_cup(h, s):
    return cup(h[1][0] + 2 * s, h[1][1] + 16 * s, 1.25 * s)


def with_phone(h, s):
    return phone_held(h[1][0] - 30 * s, h[1][1] - 126 * s, s, .8)


def ear(sk):
    def f(h, s):
        x, y = h[1]
        return f'<g transform="rotate(10 {x} {y})">{R(x - 20 * s, y - 60 * s, 34 * s, 112 * s, "#2a2f3a", 10 * s)}</g>'
    return f


def drinks(x, floor) -> str:
    return R(x, floor - 190, 330, 22, "#fffaf3", 5) + f'<path d="M{x + 8},{floor - 168} H{x + 322} L{x + 306},{floor + 40} H{x + 24} Z" fill="#efe1cc"/>' + "".join(cup(x + 50 + i * 46, floor - 190, .8) for i in range(4)) + R(x + 250, floor - 280, 34, 92, "#6b8f71", 8) + R(x + 259, floor - 312, 16, 36, "#6b8f71", 5)


# ------------------------------------------------------------------------------------------------ shots
def s_date():
    o = R(-50, -50, 2020, 1180, "#7a4d40") + R(-50, 760, 2020, 400, "#5a3b34") + R(1330, 110, 430, 380, "#4a3128", 8) + city_window(1350, 130, 390, 340, 0, True)
    o += "".join(E(80 + k * 150, 88 + 24 * math.sin(k), 11, 11, "#ffd58a") + glow(80 + k * 150, 88 + 24 * math.sin(k), 90, .5) for k in range(13)) + picture(170, 180, 260, 190, "#c96f65")
    o += ch(LENA, 700, 520, 1.0, "laugh", full=False, look=.75, tilt=5, pose=hands(-60, 190, 66, 150)) + ch(MAN, 1220, 520, 1.0, "happy", full=False, look=-.75, tilt=-4, pose=hands(-150, 70, 60, 190))
    o += R(330, 726, 1260, 34, "#96745a", 12) + R(370, 760, 1180, 330, "#765640") + E(960, 730, 50, 8, INK, .3) + R(940, 640, 40, 86, "#fffaf3", 8) + E(960, 622, 10, 20, "#ffcf5c") + glow(960, 620, 300, .85)
    for x in (560, 1370):
        o += E(x, 724, 110, 14, "#fffaf3") + E(x, 720, 70, 8, "#e9d7bf")
    return doc(o, "relationships")


def street_night(shift=0) -> str:
    o = R(-50, -50, 2020, 900, "#33435c") + E(1560, 150, 44, 44, "#f4ead8")
    for i, c in enumerate(("#6d5a63", "#54647c", "#7a5c54", "#5d6b70", "#6a5a72")):
        x = -60 + i * 410 - shift
        o += R(x, 160 + 50 * (i % 3), 400, 760, c) + "".join(R(x + 50 + a * 116, 230 + 50 * (i % 3) + b * 130, 66, 84, "#ffd98f" if (a + b + i) % 3 else "#3f4c60", 6) for a in range(3) for b in range(4))
    return o + R(-50, 850, 2020, 300, "#8a7d70") + R(-50, 846, 2020, 14, "#a39486") + "".join(R(q, 330, 12, 520, "#2a2f3a") + glow(q + 6, 320, 330, .8) + E(q + 6, 322, 26, 22, "#ffe2a0") for q in (420, 1510))


def s_bye():
    o = street_night() + ch(MAN, 500, 440, .56, "happy", pose="wave", look=.4) + ch(LENA, 1180, 330, .86, SOFT, walk=True, t=1.18, look=.25, lean=2, pose=hands(-108, 285, 40, 170), held=with_coat)
    return doc(o)


def s_enter():
    o = hall(True, .55, coat=False) + ch(LENA, 660, 330, .76, "tired", look=.5, pose=hands(-108, 285, 186, -10), t=1.2, held=with_coat)
    return doc(o)


def shoulders(e=SHUT, k=1.55, warm=True, coat=True, one_shoe=True) -> str:
    """SIGNATURE FRAME A: back against the closed front door, shoulders come down."""
    o = hall(warm, 0, coat) + ch(LENA, 500, 372, .70, e, tilt=6, head_dy=10, pose=hands(-108, 292, 108, 292))
    if one_shoe:
        o += R(640, 900, 62, 26, "#2a2420", 12)
    return doc(cam(o, k, 640, 470), "happiness")


def s_shoulders1():
    return shoulders()


def s_mirror():
    o = walls(floor=1000) + R(520, 40, 880, 930, P["wood"], 26) + R(548, 68, 824, 874, "#dbe6e8", 14) + f'<clipPath id="mr">{R(548, 68, 824, 874, "#fff", 14)}</clipPath><g clip-path="url(#mr)">{R(548, 68, 824, 874, "#ead9c2")}{R(1130, 160, 180, 800, "#4f86a8", 6)}{glow(760, 170, 460, .7)}'
    o += ch(LENA, 930, 520, 1.5, dict(brow_in=1, brow_out=-1, eye=.7, smile=.25, open=0), full=False, tilt=3, pose=hands(-108, 250, 62, -40)) + '<path d="M600,68 L760,68 L560,560 L548,560 V260 Z" fill="#ffffff" opacity=".25"/></g>'
    o += R(430, 960, 1060, 40, P["wood"], 8) + E(700, 954, 60, 12, "#e6b75a") + plant(1420, 960, 1, 1.1)
    return doc(o)


def s_dooralone():
    o = hall(False, 0, True) + R(-300, -300, 2520, 1700, "#243a43", 0, .52) + R(330, 872, 330, 12, "#ffe2a0") + glow(495, 890, 420, .8) + R(700, 900, 62, 26, "#2a2420", 12)
    return doc(cam(o, 1.5, 620, 600))


def sit_couch(e, x=960, extra="", eve=1.0, night=True, lamp=True, k=1.0, cx=960, cy=600, wig=0, **kw) -> str:
    o = living(eve, night, lamp) + couch(960, 540) + ch(LENA, x, 545, .62, e, full=False, **kw) + crossed(x, 545 + 302 * .62, .62, wig) + extra
    return cam(o, k, cx, cy)


def s_couch():
    return doc(sit_couch(SOFT, k=1.45, cx=1000, cy=600, look=-.3, tilt=7, pose=hands(-30, 150, 40, 170), held=lambda h, s: R(h[0][0] - 50, h[0][1] - 40, 150, 130, "#e6b75a", 30)), "happiness")


def kitchen_shoulders(e=None, k=1.55, lit=0.0, up=True, sponge=False, rise=0, **kw) -> str:
    """SIGNATURE FRAME B: same place in frame as A, but the body falls instead of resting: head forward, brows still tight, flat mouth."""
    e = e or dict(brow_in=7, brow_out=-1, eye=.05, smile=-.1, open=0)
    a = dict(tilt=9, head_dy=22, lean=4, pose=hands(-108, 292, 100, 292)) | kw
    if sponge:
        a["held"] = lambda h, s: R(h[1][0] - 50 * s, h[1][1] + 6 * s, 100 * s, 42 * s, "#e6b75a", 12)
    return cam(kitchen(True, .45) + counter_phone(up, lit) + ch(HOME, 500, 372 - rise, .70, e, **a), k, 640, 470)


def s_tease():
    return doc(kitchen_shoulders(lit=.9), None, "#b9c9dc", .55)


def s_morning():
    o = living(.0) + couch(1130, 540, 760) + ch(HOME, 345, 372, .74, SOFT, look=-.6, tilt=-5, gaze_y=.5, pose=hands(-190, 90, 108, 292), held=lambda h, s: f'<path d="M{h[0][0] - 70},{h[0][1] - 8} h64 v52 h-64 Z M{h[0][0] - 70},{h[0][1] + 6} l-46,-34" fill="#c96f65" stroke="#c96f65" stroke-width="10"/>') + plant(120, 860, 1, 1.7)
    return doc(o, "happiness")


def s_calendar():
    o = R(-50, -50, 2020, 1180, "#dfe7e4") + f'<g filter="url(#sh)" transform="rotate(-1.5 960 540)">{R(420, 90, 1080, 800, "#fffaf3", 14)}{R(420, 90, 1080, 120, "#c96f65", 14)}</g>' + txt(960, 172, "MAY", 72, "#ffffff")
    for a in range(7):
        o += txt(500 + a * 153, 262, "MTWTFSS"[a], 40, INK)
        for b in range(4):
            wk = a > 4
            o += R(436 + a * 153, 286 + b * 144, 138, 130, "#fdeec9" if wk else "#f5ebdd", 10)
    ic = {(5, 0): '<path d="M0,20 q20,-24 40,0 t40,0" stroke="#4f86a8" stroke-width="9" fill="none"/>', (6, 0): R(8, 0, 64, 40, "#8271b5", 8), (5, 1): '<path d="M8,34 h64 l-8,-26 h-48 Z" fill="#c96f65"/>', (6, 1): E(40, 18, 30, 30, "#e6b75a"),
          (5, 2): R(4, 2, 72, 44, "#2a2f3a", 6), (6, 2): '<path d="M4,30 h72 M10,14 h60" stroke="#8ba987" stroke-width="12" stroke-linecap="round"/>', (5, 3): '<path d="M10,40 L40,-6 L70,40 Z" fill="#8ba987"/>', (6, 3): E(40, 18, 34, 22, "#83b5d2"), (4, 1): '<path d="M40,40 l-26,-26 a16,16 0 0 1 26,-18 a16,16 0 0 1 26,18 Z" fill="#c96f65"/>'}
    for (a, b), g in ic.items():
        o += f'<g transform="translate({466 + a * 153},{334 + b * 144})">{g}</g>'
    o += _taper((1880, 1180), (1500, 900), 170, 120, LENA["shirt"]) + _hand(1420, 836, 4.4, LENA["skin"], 118, 1) + f'<g transform="translate(1394,800) rotate(-40)">{R(-9, -10, 18, 170, "#e6b75a", 6)}</g>'
    return doc(o)


def s_bed():
    o = R(-50, -50, 2020, 1180, "#a27a57") + "".join(f'<path d="M{x},-50 V1130" stroke="#8d6847" stroke-width="4"/>' for x in range(60, 1920, 190)) + E(960, 560, 800, 520, "#c9a27e")
    o += f'<g filter="url(#sh)">{R(480, 40, 960, 1000, "#765640", 30)}{R(506, 70, 908, 944, "#fffaf3", 26)}</g>' + R(540, 100, 390, 180, "#e9e2f2", 60) + R(990, 100, 390, 180, "#e9e2f2", 60)
    g = _taper((40, 250), (120, 560), 92, 70, LENA["pants"]) + _taper((-40, 250), (-140, 540), 92, 70, _shade(LENA["pants"], .1)) 
    g += ch(LENA, 0, 0, 1.0, dict(brow_in=2, brow_out=0, eye=0.02, smile=.5, open=.12), full=False, tilt=10, pose=hands(-320, -30, 300, 130))
    o += f'<g transform="translate(930,410) rotate(-38) scale(.95)">{g}</g>'
    o += '<path d="M506,700 C720,560 900,760 1130,690 S1360,800 1414,720 V990 Q1414,1014 1390,1014 H530 Q506,1014 506,990 Z" fill="#83b5d2"/><path d="M506,700 C720,560 900,760 1130,690 S1360,800 1414,720" stroke="#cfe2ee" stroke-width="26" fill="none"/><path d="M620,820 q120,-50 240,10 M960,880 q140,-60 300,0" stroke="#5f93b3" stroke-width="8" fill="none" opacity=".6"/>'
    return doc(o + '<path d="M1500,-50 H1970 V700 L1200,1130 H700 Z" fill="#fff1c4" opacity=".16"/>')


def bowl(h, s):
    x, y = h[0][0] + 14 * s, h[0][1] + 4 * s
    return f'<path d="M{x - 62 * s},{y - 34 * s} H{x + 62 * s} Q{x + 56 * s},{y + 32 * s} {x},{y + 32 * s} Q{x - 56 * s},{y + 32 * s} {x - 62 * s},{y - 34 * s} Z" fill="#83b5d2"/>' + E(x, y - 34 * s, 62 * s, 12 * s, "#fffaf3") + "".join(E(x + d * s, y - 36 * s, 9 * s, 5 * s, "#d9a441") for d in (-30, -8, 16, 36))


def s_cereal():
    o = kitchen(True, 1) + ch(HOME, 560, 350, .78, dict(brow_in=3, brow_out=3, eye=.7, smile=.6, open=.25), look=.3, lean=-3, pose=hands(-40, 150, 40, -34), held=lambda h, s: bowl(h, s) + f'<path d="M{h[1][0]},{h[1][1]} l{-34 * s},{-18 * s}" stroke="#9fb0ac" stroke-width="{9 * s}" stroke-linecap="round"/>') + R(820, 520, 100, 126, "#e6b75a", 6) + R(836, 556, 68, 50, "#c96f65", 6)
    return doc(cam(o, 1.12, 760, 500), "happiness")


def ocean(y=360) -> str:
    return R(-50, -50, 2020, 1180, "url(#st_sky)") + E(1460, 180, 60, 60, "#fff1c4") + glow(1460, 180, 330, .6) + R(-50, y, 2020, 900, "#5b9bc4") + "".join(f'<path d="M-50,{y + 50 + 60 * i} q60,-16 120,0 t120,0 t120,0 t120,0 t120,0 t120,0 t120,0 t120,0 t120,0 t120,0 t120,0 t120,0 t120,0 t120,0 t120,0 t120,0 t120,0" stroke="#8fc1da" stroke-width="{4 + i}" fill="none" opacity=".7"/>' for i in range(5))


def s_train():
    o = R(-50, -50, 2020, 1180, "#d9c3ab") + f'<clipPath id="tw">{R(560, 110, 1220, 560, "#fff", 60)}</clipPath>{R(534, 84, 1272, 612, "#765640", 80)}<g clip-path="url(#tw)">{ocean(390)}<path d="M500,640 Q900,560 1300,650 T1900,600 V760 H500 Z" fill="#8ba987"/></g>' + '<path d="M700,110 L900,110 L640,670 L560,670 V420 Z" fill="#fff" opacity=".18"/>'
    o += R(-50, 740, 2020, 400, "#a8876a") + R(120, 330, 480, 800, "#4f86a8", 70) + R(150, 360, 420, 300, "#5f93b3", 50) + ch(LENA, 640, 560, 1.12, SOFT, full=False, look=.85, tilt=6, gaze_y=-.15, pose=hands(-70, 210, 40, 215), light=1)
    o += _taper((560, 960), (930, 985), 150, 120, LENA['pants']) + _taper((700, 960), (1050, 1000), 150, 120, _shade(LENA['pants'], .08)) + _taper((1050, 1000), (1070, 1200), 120, 90, _shade(LENA['pants'], .08)) + R(1180, 700, 520, 26, '#96745a', 10) + R(1420, 726, 26, 400, '#765640') + mug(1290, 690, 1, 1, .9) + R(1440, 672, 170, 22, '#c96f65', 4)
    return doc(o, "happiness")


def s_beach():
    o = ocean(420) + '<path d="M-50,760 Q500,690 1000,750 T1970,720 V1130 H-50 Z" fill="#f0d9b8"/><path d="M-50,752 Q500,682 1000,742 T1970,712" stroke="#ffffff" stroke-width="16" fill="none" opacity=".8"/>' + ch(LENA, 700, 520, .46, "happy", look=.8, walk=True, t=1.18, pose=hands(-108, 292, 130, 250), held=lambda h, s: R(h[1][0] - 14, h[1][1] + 10, 34, 18, "#2a2420", 7) + R(h[1][0] + 4, h[1][1] + 24, 34, 18, "#2a2420", 7))
    o += "".join(E(240 + 66 * i, 916 - 4 * i + (12 if i % 2 else 0), 12, 6, "#d3b88f") for i in range(6))
    return doc(o, "happiness")


def wedding(cx=0) -> str:
    o = R(-50, -50, 2020, 1180, "#f0dfca") + R(-50, 800, 2020, 330, "#c9a27e") + E(960, 930, 900, 130, "#dcbc96")
    o += "".join(f'<path d="M{-40 + i * 400},40 q200,170 400,0" stroke="#765640" stroke-width="4" fill="none"/>' + "".join(E(-40 + i * 400 + 66 * j, 40 + 85 * (1 - ((j - 3) / 3) ** 2), 10, 10, "#ffd58a") + glow(-40 + i * 400 + 66 * j, 40 + 85 * (1 - ((j - 3) / 3) ** 2), 60, .6) for j in range(7)) for i in range(5))
    for x in (260, 1690):
        o += R(x - 120, 640, 240, 200, "#fffaf3", 12) + E(x, 640, 140, 26, "#ffffff") + "".join(E(x - 26 + 26 * i, 590 - 16 * (i % 2), 24, 24, c) for i, c in enumerate(("#c96f65", "#f2d9b0", "#8271b5"))) + R(x - 12, 600, 24, 36, "#83b5d2", 5)
    return o


def s_wedding():
    o = wedding() + ch(WED[1], 760, 440, .56, "laugh", look=.4, pose="wave_r") + ch(WED[0], 930, 440, .56, "happy", look=-.4, pose="open") + ch(AUNT, 1300, 372, .74, dict(brow_in=5, brow_out=4, eye=1, smile=.8, open=.2), walk=True, t=1.18, look=-.8, lean=-4, pose="open_l")
    o += ch(LENA, 420, 330, .86, "happy", look=.6, pose="phone_r", held=with_cup)
    return doc(o, "happiness")


def s_aw():
    o = cam(wedding(), 1.25, 1000, 480) + ch(LENA, 640, 540, 1.16, POLITE, look=.6, pose=hands(-108, 280, 40, 150), held=with_cup) + ch(AUNT, 1230, 550, 1.16, dict(brow_in=9, brow_out=-3, eye=.9, smile=-.2, open=.22), look=-.7, tilt=-17, pose=hands(-240, 120, 20, 70))
    return doc(o + f'<g transform="rotate(-6 1500 300)">{txt(1530, 300, "Aw.", 120, "#c96f65")}</g>', "happiness")


def s_after_aw():
    o = f'<g filter="url(#blur)">{cam(wedding(), 1.6, 700, 480)}</g>' + ch(LENA, 960, 640, 1.75, dict(brow_in=5, brow_out=0, eye=.95, smile=.32, open=0), look=-.35, gaze_y=.35, tilt=-3)
    return doc(o)


def sticker(x, y, k=1.0, r=-8) -> str:
    return f'<g filter="url(#sh)" transform="rotate({r} {x} {y})">{R(x - 72 * k, y - 38 * k, 144 * k, 76 * k, "#c96f65", 20 * k)}{txt(x, y + 18 * k, "aw", 56 * k, "#ffffff")}</g>'


def s_sticker():
    o = hall(True, 0, True) + ch(LENA, 640, 330, .80, dict(brow_in=4, brow_out=3, eye=.95, smile=.2, open=0), look=-.35, gaze_y=.8, tilt=-7, pose=hands(-108, 292, 6, 110)) + sticker(630, 400, .62)
    return doc(cam(o, 1.75, 700, 470))


def s_gallery_wide():
    o = gallery() + ch(GUEST[1], 300, 372, .66, "happy", look=.5) + ch(GUEST[2], 470, 380, .66, "calm", look=.5, pose="chin") + ch(JESS, 960, 350, .74, "laugh", pose="open", look=-.3) + ch(GUEST[0], 1190, 372, .68, "happy", look=-.6, pose="explain_l") + ch(GUEST[3], 1390, 380, .66, "happy", look=-.6)
    o += drinks(1530, 850) + cam(back(LENA, 200, 470, 1.25), 1, 960, 540)
    return doc(o, "relationships")


def s_midnight():
    o = R(-50, -50, 2020, 1180, "#26344c") + city_window(1330, 120, 390, 380, 0, True) + R(260, 420, 1000, 420, "#4a4368", 50) + R(420, 470, 640, 200, "#cfc6e2", 80) + ch(LENA, 740, 640, 1.0, "smile", full=False, look=.25, gaze_y=.7, tilt=9, pose=hands(-60, 170, 34, 120), held=with_phone) + '<path d="M150,850 Q740,760 1370,850 V1130 H150 Z" fill="#5f6fa0"/><path d="M150,850 Q740,760 1370,850" stroke="#8ea0cc" stroke-width="18" fill="none"/>'
    o += glow(790, 690, 380, .55, "gb") + R(1410, 760, 300, 370, "#5c4231", 14) + txt(1560, 850, "12:04", 60, "#ffcf8a")
    inner = R(1276, 90, 544, 100, "#f1e5d3") + E(1340, 146, 24, 24, "#c96f65") + txt(1380, 160, "Jess", 38, INK, 900, "start") + blue_painting(1306, 214, 330, 230, False) + bubble(1306, 466, "Done?", size=42) + bubble(1560, 582, "Not yet.", True, 42)
    o += f'<g transform="rotate(3 1540 480)"><g filter="url(#sh)">{R(1250, 64, 590, 680, "#2a2f3a", 54)}</g><clipPath id="mdn">{R(1270, 84, 550, 640, "#fff", 40)}</clipPath><g clip-path="url(#mdn)">{R(1270, 84, 550, 640, "#fffaf3")}{inner}</g></g>'
    return doc(o)


def s_wave():
    o = cam(gallery(), 1.25, 960, 450) + ch(GUEST[1], 520, 480, .92, "happy", look=.6) + ch(JESS, 960, 430, .96, "happy", pose="wave", look=-.35, tilt=-4) + ch(GUEST[0], 1290, 470, .94, "happy", look=-.8, pose=hands(-250, 90, 108, 292)) + ch(GUEST[2], 1600, 490, .92, "calm", look=-.7)
    return doc(o + f'<g filter="url(#blur)">{back(GUEST[3], 160, 640, 1.3)}</g>', "relationships")


def gwindow(day=False, rack=((400, 0), (500, 0), (600, 0)), exit_=True) -> str:
    """The wall opposite the paintings: exit, coat rack, window. No art here: all six paintings hang on the other wall."""
    o = R(-300, -300, 2520, 1500, "#efe6da") + R(-300, 840, 2520, 700, "#c9ae90") + R(-300, 824, 2520, 16, "#d9c9b4") + "".join(f'<path d="M{x},840 L{x + (x - 960) * .3},1160" stroke="#b3977a" stroke-width="3" opacity=".5"/>' for x in range(-100, 2200, 260)) + R(-300, 40, 2520, 12, "#5c4231")
    o += city_window(980, 150, 620, 470, 0, not day) + plant(1760, 850, 1, 1.7)
    o += R(340, 230, 320, 16, "#5c4231", 6) + "".join(f'<g transform="rotate({a} {x} 246)"><path d="M{x},246 v26 l-46,34 h92 l-46,-34" stroke="#5c4231" stroke-width="8" fill="none"/></g>' for x, a in rack)
    if exit_:
        o += R(20, 236, 262, 604, P["wood"], 6) + R(44, 260, 214, 580, "#5f93b3") + E(232, 560, 11, 11, "#e6b75a") + txt(151, 214, "EXIT", 40, "#8ba987")
    if day:
        o += '<path d="M980,150 H1600 L1300,1080 H380 Z" fill="#fff1c4" opacity=".26"/>'
    return o


def s_gap():
    o = gwindow() + ch(GUEST[1], 940, 372, .76, "happy", look=.6, pose="explain_r") + ch(GUEST[0], 1190, 360, .76, "laugh", look=-.2, pose="open") + ch(GUEST[2], 1430, 372, .76, "happy", look=-.6, pose="explain_l")
    o += ch(LENA, 560, 360, .78, POLITE, look=.65, lean=4, pose="phone_r", held=with_cup)
    return doc(o)


def s_beachphoto():
    pic = lambda h, s: f'<g transform="rotate(-5 {h[0][0]} {h[0][1]})">{R(h[0][0] - 70 * s, h[0][1] - 150 * s, 230 * s, 160 * s, "#2a2f3a", 14)}{R(h[0][0] - 60 * s, h[0][1] - 140 * s, 210 * s, 70 * s, "#9fc4de")}{R(h[0][0] - 60 * s, h[0][1] - 72 * s, 210 * s, 36 * s, "#4f8fb0")}{R(h[0][0] - 60 * s, h[0][1] - 38 * s, 210 * s, 38 * s, "#f0d9b8")}{E(h[0][0] + 100 * s, h[0][1] - 110 * s, 16 * s, 16 * s, "#fff1c4")}</g>'
    o = cam(gwindow(), 1.3, 1100, 480) + ch(GUEST[1], 940, 470, 1.0, "laugh", look=.7) + ch(GUEST[2], 1580, 470, 1.0, "laugh", look=-.7) + ch(GUEST[0], 1260, 450, 1.02, "happy", look=0, gaze_y=.6, pose=hands(-40, 190, 50, 190), held=pic)
    o += ch(LENA, 430, 480, 1.0, dict(brow_in=5, brow_out=2, eye=.95, smile=.45, open=0), look=.7, gaze_y=.2, pose="phone_r", held=with_cup)
    return doc(o)


def s_cup():
    def dry(h, s):
        x, y = (h[0][0] + h[1][0]) / 2, h[0][1] - 6 * s
        o = f'<path d="M{x - 62 * s},{y - 62 * s} L{x - 40 * s},{y + 62 * s} Q{x},{y + 78 * s} {x + 40 * s},{y + 62 * s} L{x + 62 * s},{y - 62 * s} Z" fill="#fffaf3" stroke="#cdb69d" stroke-width="{3 * s}"/>'
        o += E(x, y - 62 * s, 64 * s, 40 * s, "#e9d7bf") + E(x, y - 60 * s, 55 * s, 33 * s, "#c9b08e") + E(x, y - 50 * s, 32 * s, 17 * s, "#dcc6a6") + f'<ellipse cx="{x}" cy="{y - 50 * s}" rx="{32 * s}" ry="{17 * s}" fill="none" stroke="#8a6a4c" stroke-width="{4 * s}" stroke-dasharray="{26 * s} {9 * s}"/>'
        return o + _hand(x - 58 * s, y + 14 * s, 1.15 * s, LENA["skin"], -70, 1) + _hand(x + 58 * s, y + 14 * s, 1.15 * s, LENA["skin"], 70, -1)
    o = f'<g filter="url(#blur)">{cam(gwindow(), 1.45, 1000, 430)}{ch(GUEST[1], 1500, 480, 1.05, "laugh", look=.6)}{ch(GUEST[0], 1790, 470, 1.05, "happy", look=-.5)}</g>'
    return doc(o + ch(LENA, 760, 400, 1.45, dict(brow_in=5, brow_out=1, eye=.8, smile=-.02, open=0), look=.05, gaze_y=.95, tilt=-6, pose=hands(-56, 178, 56, 178), held=dry))


def s_ten_steps():
    o = gallery() + ch(GUEST[1], 730, 372, .60, "happy", look=.6) + ch(JESS, 990, 360, .64, "laugh", pose="open", look=.5) + ch(GUEST[0], 1250, 372, .62, "laugh", look=-.6)
    o += back(LENA, 400, 450, 1.35)
    return doc(o, "relationships")


def s_jess_story():
    o = cam(gallery(), 1.7, 960, 400) + ch(JESS, 960, 470, 1.25, "laugh", pose=hands(-230, 20, 200, 60), look=.55, tilt=5) + f'<g filter="url(#blur)">{back(GUEST[1], 330, 640, 1.45)}{back(GUEST[0], 1640, 640, 1.45)}</g>'
    return doc(o, "happiness")


def s_decide():
    o = cam(gwindow(), 1.45, 560, 440) + ch(LENA, 1080, 480, 1.3, SMALL, look=.75, tilt=4, lean=-3, pose=hands(-108, 290, 150, 96))
    return doc(o)


def s_coat():
    o = gwindow(rack=((400, 0), (500, 17), (600, 0))) + ch(GUEST[1], 1080, 372, .62, "happy", look=.5) + ch(JESS, 1330, 360, .66, "laugh", look=.55, tilt=5, pose="open") + ch(GUEST[0], 1590, 372, .64, "laugh", look=-.5)
    o += ch(LENA, 260, 340, .84, SMALL, look=-.8, gaze_y=.2, walk=True, t=1.18, lean=-3, pose=hands(-108, 285, 40, 170), held=with_coat)
    return doc(o)


def s_msg():
    inner = head_row("Jess", "#c96f65") + bubble(690, 250, "Hey. You left|without saying|anything.", size=44) + bubble(690, 470, "That kind of hurt.", size=44) + bubble(690, 590, "Can we talk|tonight?", size=44)
    o = R(-50, -50, 2020, 1180, "#c9a27e") + "".join(f'<path d="M-50,{y} q500,14 1000,0 t1020,0" stroke="#b18a66" stroke-width="5" fill="none" opacity=".5"/>' for y in range(90, 1080, 160)) + '<path d="M-50,-50 H700 L200,1130 H-50 Z" fill="#fff1c4" opacity=".22"/>' + mug(330, 560, 1, 1, 2.0)
    return doc(o + handset(inner, thumb=(760, 1010)))


def s_facedown():
    o = kitchen(False, .3) + ch(HOME, 806, 404, .80, SMALL, look=-.7, gaze_y=.6, lean=-4, pose=hands(-196, 240, 108, 292)) + counter_phone()
    return doc(cam(o, 1.2, 860, 500))


def s_clean1():
    o = kitchen(False, .3) + ch(HOME, 1090, 404, .80, SMALL, look=-.7, gaze_y=.25, lean=5, pose=hands(-100, 270, 200, 236), held=lambda h, s: R(h[1][0] - 50 * s, h[1][1] + 4 * s, 104 * s, 44 * s, "#e6b75a", 14)) + counter_phone()
    return doc(cam(o, 1.2, 860, 500))


def s_delete():
    inner = head_row("Jess", "#c96f65") + bubble(690, 240, "Can we talk|tonight?", size=44) + R(680, 640, 470, 90, "#ffffff", 45) + txt(716, 700, "Of course!", 44, INK, 800, "start") + R(918, 660, 5, 50, "#8271b5") + E(1182, 684, 34, 34, "#8271b5") + "".join(R(676 + 54 * a, 770 + 74 * b, 46, 62, "#ffffff", 10) for a in range(10) for b in range(4))
    return doc(R(-50, -50, 2020, 1180, "#c9b093") + handset(inner, bg="#eee3d2", thumb=(1150, 960)))


def s_clean2():
    o = kitchen(True, .8) + ch(HOME, 1390, 408, .78, dict(brow_in=2, brow_out=-2, eye=.7, smile=-.1, open=0), look=-.3, gaze_y=.6, pose=hands(-200, 236, 100, 270), held=lambda h, s: R(h[0][0] - 50 * s, h[0][1] + 4 * s, 104 * s, 44 * s, "#e6b75a", 14)) + counter_phone()
    o += "".join(f'<path d="M{x},{y - 22} L{x + 5},{y - 5} L{x + 22},{y} L{x + 5},{y + 5} L{x},{y + 22} L{x - 5},{y + 5} L{x - 22},{y} L{x - 5},{y - 5} Z" fill="#ffffff"/>' for x, y in ((420, 600), (820, 480), (1010, 720), (1620, 460), (1500, 760)))
    return doc(o)


def counter_top() -> str:
    return R(-50, -50, 2020, 1180, "#c9a27e") + "".join(f'<path d="M-50,{y} q500,14 1000,0 t1020,0" stroke="#b18a66" stroke-width="5" fill="none" opacity=".5"/>' for y in range(290, 1080, 160)) + "".join(R(-20 + a * 200, -30, 190, 190, ("#f3e6d2", "#efdfc6")[a % 2], 6) for a in range(10)) + R(-50, 160, 2020, 14, INK, 0, .14) + E(1610, 330, 130, 116, "#c9736b") + E(1610, 330, 106, 94, "#5c4231") + "".join(f'<ellipse cx="1610" cy="250" rx="26" ry="96" fill="{c}" transform="rotate({a} 1610 330)"/>' for a, c in ((0, "#6b8f71"), (72, "#5f8466"), (144, "#77a07c"), (216, "#6b8f71"), (288, "#5f8466")))


def s_buzz():
    """Face down, where she left it: the light leaks out around the edges."""
    o = counter_top() + R(-50, -50, 2020, 1180, "#22304a", 0, .52)
    o += f'<g transform="rotate(-7 900 610)">{glow(900, 610, 620, .95, "gb")}{R(716, 316, 368, 588, "#dcecf8", 60, .9)}{R(730, 330, 340, 560, "#2a2f3a", 50)}{R(764, 366, 104, 104, "#3a4150", 26)}{E(796, 398, 17, 17, "#1b2028")}{E(838, 440, 17, 17, "#1b2028")}</g>'
    o += "".join(f'<path d="M{x},{y} q{d},60 0,120" stroke="#dcecf8" stroke-width="9" fill="none" stroke-linecap="round" opacity=".7"/>' for x, y, d in ((640, 580, -34), (600, 560, -46), (1176, 500, 34), (1216, 480, 46)))
    return doc(o + _taper((1720, 1240), (1356, 890), 190, 140, LENA["shirt"]) + _hand(1290, 830, 5, LENA["skin"], 122, 1))


def s_stuck():
    inner = txt(900, 440, "7:58", 104, INK) + E(806, 520, 22, 22, "#c96f65") + txt(842, 534, "Jess", 36, INK, 900, "start") + bubble(752, 566, "Stuck at work.|Another day?", size=34, w=304)
    o = counter_top() + R(-50, -50, 2020, 1180, "#22304a", 0, .46) + glow(900, 610, 760, .8, "gb")
    o += f'<g transform="rotate(-7 900 610)"><g filter="url(#sh)">{R(716, 316, 368, 588, "#2a2f3a", 56)}</g>{R(732, 332, 336, 556, "#fffaf3", 44)}{inner}</g>'
    o += _taper((1660, 1260), (1262, 922), 190, 140, LENA["shirt"]) + _hand(1190, 850, 5, LENA["skin"], 122, 1)
    return doc(o)


def s_shoulders2():
    return doc(kitchen_shoulders(lit=.55, sponge=True), None, "#cfd9e4", .35)


def half(svg, x, cid) -> str:
    return f'<clipPath id="{cid}">{R(x, 0, 960, 1080, "#fff")}</clipPath><g clip-path="url(#{cid})">{svg}</g>'


def s_split():
    a = cam(hall(True, 0, True) + ch(LENA, 500, 372, .70, SHUT, tilt=6, head_dy=10, pose=hands(-108, 292, 108, 292)), 1.4, 500, 500, dx=-480)
    b = cam(kitchen(True, .45) + counter_phone(True, .5) + ch(HOME, 500, 364, .70, dict(brow_in=7, brow_out=0, eye=.8, smile=-.15, open=0), look=.6, gaze_y=.7, tilt=3, head_dy=16, lean=3, pose=hands(-104, 288, 104, 288)), 1.4, 500, 500, dx=480)
    return doc(half(a, 0, "ha") + half(b + R(960, 0, 960, 1080, "#5d7f98", 0, .26), 960, "hb") + R(952, 0, 16, 1080, "#fffaf3"))


def s_notice():
    o = kitchen(True, .45) + counter_phone(True, .4) + ch(HOME, 420, 480, 1.1, dict(brow_in=6, brow_out=2, eye=1.05, smile=-.05, open=0), look=.5, gaze_y=.6, tilt=-4, pose=hands(-108, 290, 8, 90))
    return doc(cam(o, 1.15, 700, 500), None, "#cfd9e4", .35)


def s_fridge():
    """Her own four years: the train ticket (13), a shell from the beach (14), a small photo of the blue painting (20)."""
    o = walls(floor=1150) + R(800, -60, 1010, 1300, "#dfe7e4", 40) + R(800, 700, 1010, 9, "#b8c7c3") + R(1730, 380, 24, 220, "#9fb0ac", 12) + R(1730, 780, 24, 260, "#9fb0ac", 12) + R(800, -60, 60, 1300, "#c9d6d3", 30)
    o += f'<g filter="url(#sh)" transform="rotate(-3 1090 400)">{R(930, 310, 320, 180, "#fffaf3", 14)}{R(930, 310, 320, 44, "#c96f65", 14)}{R(1166, 366, 4, 110, "#cdb69d")}</g><g transform="rotate(-3 1090 400)">{R(962, 392, 150, 58, "#4f86a8", 18)}{"".join(R(978 + 44 * i, 404, 32, 20, "#dcecf8", 5) for i in range(3))}{E(992, 454, 9, 9, INK)}{E(1082, 454, 9, 9, INK)}<path d="M1186,412 q10,-12 20,0 t20,0 M1186,436 q10,-12 20,0 t20,0" stroke="#4f8fb0" stroke-width="6" fill="none"/></g>' + E(1092, 316, 17, 17, "#e6b75a")
    o += '<g transform="rotate(10 1390 330)"><path d="M1330,366 Q1332,276 1390,270 Q1448,276 1450,366 L1414,386 H1366 Z" fill="#f3d3bf"/><path d="M1390,276 V382 M1362,284 L1374,382 M1418,284 L1406,382 M1342,316 L1362,380 M1438,316 L1418,380" stroke="#d9a58c" stroke-width="6" fill="none"/></g>'
    o += f'<g transform="rotate(4 1540 520)"><g filter="url(#sh)">{R(1400, 430, 270, 226, "#fffaf3", 6)}</g>{blue_painting(1416, 446, 238, 166, False)}{E(1535, 432, 15, 15, "#c96f65")}</g>'
    return doc(o + ch(LENA, 560, 470, 1.35, dict(brow_in=3, brow_out=2, eye=.9, smile=.3, open=0), look=.75, gaze_y=.05, tilt=5, pose=hands(-108, 290, 258, 30)))


def s_married():
    """Her kitchen window; across the street another couple does what she just did."""
    room = living(1, True, True) + couch(960, 520, 1100) + crossed(1210, 520 + 302 * .74, .74, 0) + ch(COUPLE[1], 1210, 520, .74, "sad", full=False, look=-.75, pose=hands(-108, 200, 40, 170)) + ch(COUPLE[0], 700, 520, .74, "calm", full=False, look=-.5, gaze_y=.3, pose=hands(-96, 120, 96, 120))
    room += '<path d="M560,560 L700,582 L840,560 V772 L700,794 L560,772 Z" fill="#fffaf3"/><path d="M700,582 V794" stroke="#d9c9b4" stroke-width="5"/>' + "".join(R(580 + (a * 142), 606 + b * 28, 100, 9, "#8a7d70", 4) for a in range(2) for b in range(5))
    o = R(-50, -50, 2020, 1180, "#263a57") + E(420, 150, 38, 38, "#f4ead8") + glow(420, 150, 160, .4, "gb") + R(560, 60, 1500, 1100, "#5a4640") + "".join(f'<path d="M560,{y} H2000" stroke="#4e3c37" stroke-width="4"/>' for y in range(90, 1100, 46)) + "".join(R(x, y, 190, 250, "#2b3447", 6) + R(x + 90, y, 9, 250, "#4a3a35") for x, y in ((640, 110), (640, 520), (1690, 110), (1690, 520)))
    o += R(884, 184, 752, 536, P["wood"], 8) + f'<clipPath id="nb">{R(906, 206, 708, 492, "#fff")}</clipPath><g clip-path="url(#nb)">{cam(room, .62, 960, 600, dx=300, dy=-60)}</g>' + R(1254, 206, 12, 492, P["wood"]) * 0 + glow(1260, 460, 620, .32) + R(860, 716, 800, 24, P["wood_dark"], 6)
    o += R(-50, -50, 2020, 80, P["wood"]) + R(-50, -50, 110, 1180, P["wood"]) + R(1862, -50, 110, 1180, P["wood"]) + R(700, 0, 22, 960, P["wood"], 0, 1) + R(-50, 930, 2020, 200, P["wood_top"]) + R(-50, 930, 2020, 14, P["light"], 0, .3)
    return doc(o + back(LENA, 330, 520, 1.5))


def s_campus():
    o = R(-50, -50, 2020, 1180, "url(#st_sky)") + R(-50, 640, 2020, 500, "#9cb98f") + R(240, 220, 1440, 430, "#c98f70") + '<path d="M760,220 L960,90 L1160,220 Z" fill="#b97d60"/>' + "".join(R(300 + i * 150, 290 + b * 170, 80, 110, "#fdeec9", 8) for i in range(9) if i not in (4,) for b in range(2)) + R(890, 420, 140, 230, "#765640", 60)
    for x, c in ((130, "#d9a441"), (1790, "#c96f65")):
        o += R(x - 16, 520, 32, 260, "#765640") + E(x, 430, 170, 170, c) + E(x - 60, 380, 90, 90, _shade(c, .12))
    o += '<path d="M700,1130 Q900,760 960,650 Q1040,780 1300,1130 Z" fill="#efe0c8"/>' + R(420, 790, 1080, 30, "#96745a", 8) + R(420, 690, 1080, 26, "#96745a", 8) + "".join(R(x, 700, 22, 260, "#5c4231") for x in (470, 1430))
    o += ch(STUD[0], 780, 520, .78, "laugh", sit=True, full=False, look=.7, tilt=5, pose=hands(40, 120, 178, 70)) + ch(STUD[1], 1060, 520, .78, "happy", sit=True, full=False, look=-.7, tilt=-5, pose=hands(-130, 128, 70, 210), held=lambda h, s: phone_held(h[0][0] - 20 * s, h[0][1] - 100 * s, s, .8))
    return doc(o + "".join(f'<path d="M{(i * 251) % 1900},{(i * 167) % 700} q14,-12 26,2 q-12,14 -26,-2 Z" fill="{("#d9a441", "#c96f65")[i % 2]}"/>' for i in range(16) if not (680 < (i * 251) % 1900 < 1180 and (i * 167) % 700 > 330)), "relationships")


def s_studio():
    """One midnight, two ends: the same split line as the call later (49), but here they are close."""
    a = R(-50, -50, 2020, 1180, "#26344c") + R(180, 380, 1100, 460, "#4a4368", 50) + R(400, 450, 660, 210, "#cfc6e2", 80) + ch(LENA, 740, 620, 1.05, dict(brow_in=3, brow_out=4, eye=.85, smile=.75, open=0), full=False, look=.2, gaze_y=.7, tilt=10, pose=hands(-60, 170, 34, 120), held=with_phone) + '<path d="M100,850 Q740,760 1420,850 V1130 H100 Z" fill="#5f6fa0"/><path d="M100,850 Q740,760 1420,850" stroke="#8ea0cc" stroke-width="18" fill="none"/>' + glow(790, 680, 400, .5, "gb")
    b = walls(floor=860) + floor_lamp(500, 900, True) + '<path d="M1000,980 L1110,110 M1600,980 L1490,110" stroke="#96745a" stroke-width="22"/>' + R(860, 756, 880, 24, "#96745a", 6) + blue_painting(880, 175, 837, 581, False) + ch(JESS, 670, 380, .86, dict(brow_in=2, brow_out=5, eye=1, smile=.7, open=.2), look=.5, tilt=4, pose=hands(-108, 292, 132, 10), held=lambda h, s: f'<g transform="rotate(4 {h[1][0]} {h[1][1]})">{R(h[1][0] - 24, h[1][1] - 74, 62, 116, "#2a2f3a", 12)}</g>')
    b += "".join(E(630 + dx, 520 + dy, q, q * .8, "#5b9bc4") for dx, dy, q in ((0, 0, 13), (44, 60, 9), (70, 20, 7)))
    return doc(half(cam(a, 1.0, 740, 560, dx=-480), 0, "ha") + half(cam(b, .78, 1100, 520, dx=480, dy=-30), 960, "hb") + R(953, 0, 14, 1080, "#fffaf3"), "relationships")


def lena_floor(e, **kw) -> str:
    x, y = SPOT
    return crossed(x, y + 302 * .72, .72, 0) + ch(LENA, x, y, .72, e, full=False, **kw)


def floor_room(warm=0.0, k=.95, cx=440, cy=590, light=.5, tint=None, to=.3, who="", phone=True, lit=.35, extra="", fig="") -> str:
    """The whole sequence plays in one room: the way home on the left, the phone above her on the right."""
    o = kitchen(True, light) + doorway(warm, who) + (counter_phone(True, lit) if phone else "") + fig + extra
    return doc(cam(o, k, cx, cy), None, tint, to)


def s_floor():
    return floor_room(.25, tint="#cfd9e4", to=.28, fig=lena_floor(SMALL, look=-.65, gaze_y=.05, tilt=-5, pose=hands(-120, 270, 120, 270)), extra=E(760, 985, 120, 10, "#fff", .45) + E(330, 1010, 140, 11, "#fff", .4))


def s_q_home():
    ghost = ch(LENA, 500, 372, .70, SHUT, tilt=6, head_dy=10, pose=hands(-108, 292, 108, 292))
    return floor_room(1.0, light=.7, who=ghost, lit=.1, fig=lena_floor(SOFT, look=-.8, tilt=-6, pose=hands(-130, 262, 130, 262)))


def s_q_man():
    """The end of the dinner in shot 1: he is about to ask her out again."""
    o = R(-50, -50, 2020, 1180, "#7a4d40") + R(-50, 760, 2020, 400, "#5a3b34") + R(1390, 90, 430, 380, "#4a3128", 8) + city_window(1410, 110, 390, 340, 0, True) + "".join(E(80 + k * 150, 88 + 24 * math.sin(k), 11, 11, "#ffd58a") + glow(80 + k * 150, 88 + 24 * math.sin(k), 90, .5) for k in range(13)) + picture(170, 180, 260, 190, "#c96f65")
    o += ch(LENA, 700, 520, 1.0, dict(brow_in=7, brow_out=2, eye=1, smile=.6, open=0), full=False, look=.5, tilt=-5, lean=-4, pose=hands(-60, 196, 74, 196)) + ch(MAN, 1180, 520, 1.0, dict(brow_in=6, brow_out=5, eye=1.05, smile=.55, open=.2), full=False, look=-.8, tilt=-5, lean=-6, pose=hands(-150, 180, 60, 190))
    o += R(330, 726, 1260, 34, "#96745a", 12) + R(370, 760, 1180, 330, "#765640") + R(938, 660, 40, 66, "#fffaf3", 8) + E(958, 642, 9, 17, "#ffcf5c") + glow(958, 640, 260, .75)
    o += '<path d="M690,734 L742,690 L770,712 L800,684 L832,730 Z" fill="#fffaf3"/><path d="M742,690 L752,730 M800,684 L786,730" stroke="#d9c9b4" stroke-width="4"/>' + _hand(774, 708, 1.25, LENA["skin"], 20, 1) + E(560, 724, 100, 13, "#fffaf3") + E(1370, 724, 110, 14, "#fffaf3")
    return doc(cam(o, 1.35, 930, 500), "relationships")


def s_bothof():
    return floor_room(.85, 1.75, 520, 750, light=.7, lit=.1, fig=lena_floor(dict(brow_in=4, brow_out=1, eye=.85, smile=.28, open=0), look=-.6, gaze_y=.1, tilt=-6, pose=hands(-120, 270, 96, 150)))


def s_tonight():
    sponge = lambda h, s: R(h[1][0] - 50 * s, h[1][1] + 2 * s, 100 * s, 42 * s, "#e6b75a", 12)
    ref = f'<g transform="translate(0,1850) scale(1,-1)" opacity=".13">{lena_floor(SMALL, look=-.8, tilt=-3, pose=hands(-120, 270, 60, 236))}</g>'
    return floor_room(0, light=.15, tint="#aebfd0", to=.5, lit=.5, extra="", fig=ref + lena_floor(SMALL, look=-.8, tilt=-3, pose=hands(-120, 270, 60, 236), held=sponge))


def s_jess_hurt():
    o = R(-50, -50, 2020, 1180, "#efe6da") + f'<g filter="url(#blur)">{blue_painting(110, -330, 1700, 1180)}</g><path d="M860,-50 H1060 L1500,1130 H420 Z" fill="#fff4dc" opacity=".2"/>' + ch(JESS, 960, 600, 1.75, dict(brow_in=8, brow_out=-3, eye=.95, smile=-.2, open=.16), look=-.1, gaze_y=.1, tilt=-4)
    return doc(o)


def s_reach():
    return floor_room(0, 1.35, 560, 700, light=.3, tint="#cfd9e4", to=.35, fig=lena_floor(dict(brow_in=6, brow_out=0, eye=.6, smile=-.05, open=0), look=-.1, gaze_y=.6, tilt=-4, pose=hands(-110, 272, 120, -78)))


def s_hover():
    inner = head_row("Jess", "#c96f65") + bubble(690, 240, "Stuck at work.|Another day?", size=44) + E(940, 620, 92, 92, "#8ba987") + '<path d="M902,592 q-4,-16 14,-22 l16,30 l-12,14 q10,24 34,34 l14,-12 l28,18 q-6,18 -24,16 q-58,-14 -70,-78 Z" fill="#ffffff"/>' + txt(940, 770, "Call", 46)
    return doc(R(-50, -50, 2020, 1180, "#6f7d8c") + glow(940, 520, 900, .4, "gb") + handset(inner, thumb=(900, 830)))


def store(k=1.0) -> str:
    """Jess's work: a small stockroom, one lamp."""
    o = R(-50, -50, 2020, 1180, "#b7a48e") + R(-50, 850, 2020, 300, "#8a6d58") + "".join(R(60 + a * 480, 170 + b * 210, 420, 16, "#765640", 4) + "".join(R(80 + a * 480 + c * 128, 74 + b * 210, 104, 96, ("#d9b98c", "#c9a27e", "#e3c9a0")[(a + b + c) % 3], 6) + R(120 + a * 480 + c * 128, 74 + b * 210, 22, 96, "#b98f6a", 0, .6) for c in range(3)) for b in range(3) for a in range(4))
    return o + glow(960, 40, 800, .55)


def call_split(le, je, lk=None, jk=None, line=True) -> str:
    lk, jk = lk or {}, jk or {}
    a = kitchen(True, .5) + lena_floor(le, pose=lk.pop("pose", hands(-120, 270, 84, -62)), held=ear(0), **lk)
    b = store() + ch(JESS, 860, 540, .84, je, pose=jk.pop("pose", hands(-108, 292, 84, -62)), held=ear(0), **jk) + R(300, 840, 1200, 40, "#96745a", 8) + R(300, 880, 1200, 300, "#765640") + R(420, 770, 150, 72, "#d9b98c", 6)
    return half(cam(a, 1.35, 580, 730, dx=-480), 0, "ha") + half(cam(b, 1.25, 860, 560, dx=480), 960, "hb") + R(953, 0, 14, 1080, "#fffaf3")


def s_call():
    return doc(call_split(SMALL, dict(brow_in=1, brow_out=1, eye=.75, smile=-.2, open=0), dict(look=.3, tilt=5), dict(look=-.2, tilt=5, gaze_y=.2)))


def on_phone(e, k, cx, cy, to=.2, hand=(-120, 270), **kw) -> str:
    """Lena on the kitchen floor with the phone at her ear: same place as the split call, closer."""
    return floor_room(0, k, cx, cy, tint="#dfe4ea", to=to, phone=False, fig=lena_floor(e, pose=hands(*hand, 84, -62), held=ear(0), **kw))


def s_admit():
    return on_phone(dict(brow_in=8, brow_out=-1, eye=.85, smile=-.1, open=.25), 2.1, 600, 740, .3, (-40, 230), look=-.35, gaze_y=.55, tilt=6)


def s_speech():
    o = gallery() + ch(JESS, 960, 350, .76, dict(brow_in=6, brow_out=3, eye=1.05, smile=.35, open=.2), look=-.8, tilt=-3, pose=hands(-108, 292, 30, 90), held=lambda h, s: R(h[1][0] - 40, h[1][1] - 46, 78, 54, "#fffaf3", 4))
    for i, x in enumerate((150, 430, 1180, 1470, 1760)):
        o += back(GUEST[(0, 1, 2, 3, 4)[i]], x, 700, 1.05)
    o += E(800, 960, 130, 24, "#fff4dc", .85) + glow(800, 940, 260, .8)
    return doc(o, "loneliness")


def s_mad():
    o = cam(store(), 1.4, 960, 450) + ch(JESS, 1000, 590, 1.45, dict(brow_in=-2, brow_out=0, eye=.8, smile=-.3, open=0), look=.35, gaze_y=.25, tilt=4, pose=hands(-20, 220, 84, -62), held=ear(0))
    return doc(o)


def s_explain():
    return on_phone(dict(brow_in=6, brow_out=2, eye=.95, smile=-.05, open=.3), 1.6, 570, 760, .3, (-220, 60), look=-.5, tilt=-4)


def s_fair():
    return on_phone(dict(brow_in=6, brow_out=-1, eye=.55, smile=.05, open=0), 2.6, 585, 700, look=-.1, gaze_y=.7, tilt=5)


def s_quiet():
    return doc(call_split(dict(brow_in=5, brow_out=0, eye=.6, smile=0, open=0), dict(brow_in=3, brow_out=0, eye=.6, smile=0, open=0), dict(look=.45, tilt=7, gaze_y=.5), dict(look=-.45, tilt=-6, gaze_y=.5)))


def s_blueone():
    return doc(call_split(dict(brow_in=7, brow_out=0, eye=.03, smile=-.1, open=0), dict(brow_in=3, brow_out=4, eye=.9, smile=.12, open=0), dict(look=.1, tilt=8, head_dy=8), dict(look=-.5, tilt=5)))


WOMAN = GUEST[1]              # from the group in shot 22: she comes home the same evening


def her_hall(extra="", lit=1.0) -> str:
    o = walls(floor=880) + door(760, 880, 0, c="#e6b75a") + R(1220, 300, 210, 16, P["wood_dark"], 6) + "".join(R(1250 + 66 * i, 312, 12, 34, "#e6b75a", 6) for i in range(3)) + R(1200, 700, 360, 26, P["wood_top"], 8) + "".join(R(q, 726, 18, 160, P["wood"]) for q in (1216, 1526)) + R(1600, 870, 74, 26, "#4a3f45", 10) + R(1690, 870, 74, 26, "#4a3f45", 10) + picture(1290, 450, 200, 150, "#8ba987")
    o += R(20, 110, 560, 770, P["trim"]) + f'<clipPath id="hr">{R(46, 136, 508, 744, "#fff")}</clipPath><g clip-path="url(#hr)">{R(46, 136, 508, 744, "#ead0a8")}{R(46, 740, 508, 140, "#b98f6a")}{glow(330, 340, 420, .9)}{shelf(80, 330, 300)}{R(60, 560, 330, 240, "#b5625a", 50)}{R(50, 690, 350, 110, "#c96f65", 30)}{floor_lamp(460, 800, True)}</g>'
    return o + f'<path d="M46,880 H554 L900,1160 H20 Z" fill="#ffd48a" opacity="{.25 * lit}"/>' + extra


def bag(x, y, s) -> str:
    return f'<path d="M{x - 70 * s},{y + 20 * s} L{x + 96 * s},{y + 210 * s}" stroke="#765640" stroke-width="{11 * s}"/>' + R(x + 62 * s, y + 200 * s, 92 * s, 104 * s, "#96745a", 18 * s)


def s_doors():
    o = her_hall() + ch(WOMAN, 925, 372, .72, SHUT, tilt=5, head_dy=10, pose=hands(-108, 292, 108, 292)) + bag(925, 372, .72)
    return doc(cam(o, 1.2, 900, 520), "happiness")


def s_two():
    o = her_hall() + ch(WOMAN, 925, 366, .72, dict(brow_in=6, brow_out=1, eye=.95, smile=.12, open=0), look=-.7, tilt=-3, pose=hands(-108, 292, 78, 262)) + bag(925, 366, .72) + glow(985, 556, 130, .8, "gb") + _hand(982, 556, .86, WOMAN["skin"], 10, 1)
    return doc(cam(o, 1.45, 800, 500), "relationships")


def s_worthcall():
    o = her_hall(lit=.6) + ch(WOMAN, 1380, 462, .72, dict(brow_in=7, brow_out=1, eye=.9, smile=.05, open=0), sit=True, look=-.4, gaze_y=.3, tilt=4, pose=hands(-60, 230, 84, -62), held=ear(0)) + R(1500, 612, 78, 88, "#96745a", 16)
    return doc(cam(o, 1.35, 1180, 560), "relationships")


def s_aftercall():
    ph = f'<g transform="translate(700,955) skewX(-28)">{R(0, 0, 120, 46, "#2a2f3a", 10)}{R(6, 5, 108, 34, "#7f9ab0", 6)}</g>'
    return floor_room(.3, 1.45, 590, 740, tint="#dfe4ea", to=.2, phone=False, extra=ph, fig=lena_floor(dict(brow_in=6, brow_out=0, eye=.7, smile=.05, open=.12), look=.35, gaze_y=.75, tilt=5, pose=hands(-110, 272, 160, 262)))


def s_sunday_wide():
    o = gallery(day=True) + ch(JESS, 1010, 350, .74, dict(brow_in=-1, brow_out=1, eye=.85, smile=-.1, open=0), look=-.35, pose=hands(46, 118, -46, 132)) + ch(LENA, 1600, 350, .74, SMALL, look=-.75, walk=True, t=1.18)
    return doc(o, "reflection")


def s_side():
    """Seen from the painting: both look past us at it; its blue light is on their faces."""
    o = gwindow(True)
    o = f'<g filter="url(#blur)">{cam(o, 1.2, 960, 500)}</g>' + ch(LENA, 740, 510, 1.15, SMALL, look=.15, gaze_y=-.4, pose=hands(-108, 290, 108, 290)) + ch(JESS, 1200, 500, 1.15, dict(brow_in=-1, brow_out=1, eye=.85, smile=-.05, open=0), look=-.1, gaze_y=-.4, pose=hands(46, 118, -46, 132))
    return doc(o + glow(960, 1150, 900, .22, "gb"))


def s_corner():
    o = gallery(False, day=True, left=False) + R(-300, 52, 1500, 700, "#efe6da") + blue_painting(150, 105, 895, 622) + ch(JESS, 1290, 380, .92, dict(brow_in=2, brow_out=3, eye=.95, smile=.3, open=.2), look=-.75, pose=hands(-214, 246, 108, 292)) + ch(LENA, 1600, 392, .90, dict(brow_in=5, brow_out=3, eye=1, smile=.2, open=0), look=-.8, lean=-3)
    return doc(o, "reflection")


def s_lean():
    o = R(-50, -50, 2020, 1180, "#efe6da") + blue_painting(0, -232, 1400, 972) + f'<g transform="rotate(-7 1560 1100)">{back(LENA, 1560, 640, 1.35)}</g>' + back(JESS, 760, 700, 1.35)
    return doc(o, "reflection")


def s_dorm():
    o = walls(floor=860) + city_window(1180, 150, 440, 380, .0, True) + shelf(260, 330, 360) + picture(720, 170, 200, 150, "#8ba987") + glow(560, 560, 520, .7)
    o += ch(STUD[0], 860, 470, 1.0, dict(brow_in=3, brow_out=4, eye=.95, smile=.7, open=0), full=False, look=.35, gaze_y=.4, tilt=5, pose=hands(-70, 236, 60, 130), held=with_phone)
    o += R(330, 770, 1160, 34, P["wood_top"], 10) + R(370, 804, 1080, 300, P["wood"]) + R(460, 560, 12, 208, P["wood_dark"]) + '<path d="M420,570 l40,-70 h60 l40,70 Z" fill="#ffe2a0"/>' + R(1120, 744, 220, 26, "#c96f65", 4) + R(1134, 720, 190, 24, "#4f86a8", 4) + mug(640, 768, 1, 1, .9)
    return doc(o, "happiness")


def s_empty_spot():
    """From the front of the room, over Jess's shoulder: everybody she knows, and one empty place (mirror image of 51)."""
    o = gwindow(exit_=False) + E(1290, 930, 150, 30, "#fff4dc", .9) + glow(1290, 900, 310, .8)
    for x, g, e in ((690, 4, "calm"), (880, 3, "happy"), (1070, 2, "smile"), (1510, 1, "calm"), (1700, 0, "happy")):
        o += ch(GUEST[g], x, 380, .68, e, look=-.5)
    return doc(o + back(JESS, 330, 480, 1.35), "loneliness")


def s_ask():
    return doc(sit_couch("smile", extra='<g transform="translate(1165,742) skewX(-24)">' + R(0, 0, 96, 30, "#2a2f3a", 8) + "</g>", k=1.75, cx=990, cy=610, look=0, tilt=4, pose=hands(-30, 126, 30, 126), held=lambda h, s: mug((h[0][0] + h[1][0]) / 2, h[0][1] + 24 * s, 1, 1, .9 * s)), "happiness")


def s_nodate():
    o = cam(R(-50, -50, 2020, 1180, "url(#st_sky)") + "".join(R(-60 + i * 330, 170 + 40 * (i % 3), 320, 640, c) + "".join(R(-20 + i * 330 + a * 92, 230 + 40 * (i % 3) + b * 130, 58, 78, "#fdf3dd", 6) for a in range(3) for b in range(4)) for i, c in enumerate(("#d9b98c", "#c98f70", "#a9b7a4", "#e3c9a0", "#b9a0a8", "#d9b98c"))) + R(-50, 800, 2020, 400, "#c9b7a2"), 1.05)
    o += ch(LENA, 720, 350, .86, dict(brow_in=6, brow_out=1, eye=.9, smile=.4, open=.2), look=.6, tilt=4, pose=hands(-108, 292, 66, 60)) + ch(MAN, 1200, 350, .86, dict(brow_in=5, brow_out=1, eye=.9, smile=.35, open=0), look=-.6, tilt=-3)
    return doc(o, "relationships")


def s_stomach():
    o = kitchen(False, .3) + ch(LENA, 700, 480, 1.08, SMALL, look=.45, gaze_y=.8, tilt=-3, pose=hands(-14, 210, 60, 130), held=with_phone)
    o = cam(o, 1.12, 800, 500) + f'<g filter="url(#sh)">{R(1180, 300, 600, 170, "#fffaf3", 40)}</g>' + E(1262, 385, 40, 40, "#8ba987") + txt(1326, 402, "Can we talk?", 60, INK, 900, "start")
    return doc(o)


def s_home_door():
    """The same door at the end: not leaning, not hiding. Eyes open, already turning to the lamp."""
    o = hall(True, 0, False) + ch(LENA, 712, 366, .70, dict(brow_in=2, brow_out=2, eye=.95, smile=.5, open=0), look=.8, tilt=4, lean=2, pose=hands(-118, 262, 60, 168), held=with_coat)
    return doc(cam(o, 1.55, 700, 470), "happiness")


def s_home_wide():
    return doc(sit_couch(extra=f'<g transform="translate(1165,742) skewX(-24)">{R(0, 0, 96, 30, "#2a2f3a", 8)}</g>', e=SOFT, look=-.2, tilt=5, pose=hands(-30, 126, 30, 126), held=lambda h, s: mug((h[0][0] + h[1][0]) / 2, h[0][1] + 24 * s, 1, 1, .9 * s)), "happiness")


def s_end():
    o = hall(True, 0, True) + ch(LENA, 940, 340, .78, SOFT, look=-.4, tilt=4, pose=hands(-108, 292, 60, 90))
    return doc(cam(o, 1.0, 960, 540) + R(1130, 120, 660, 371, "#342b27", 22, .22) + txt(1460, 322, "end screen", 46, "#fffaf3", 800), "happiness")


# (number, start, end, framing, drawing). Numbers follow storyboard v1; "a"/"b" are two moments of one shot. * = redrawn in v2
SHOTS = [
    ("1", 0.0, 2.9, "medium two-shot", s_date), ("2*", 2.9, 7.5, "wide", s_bye), ("3*", 7.5, 10.2, "wide", s_enter), ("4", 10.2, 15.0, "medium - HOME", s_shoulders1), ("5", 15.0, 20.4, "close, mirror", s_mirror), ("6", 20.4, 26.1, "insert", s_dooralone),
    ("7", 26.1, 29.8, "medium", s_couch), ("8*", 29.8, 36.5, "medium, tease", s_tease), ("9*", 36.5, 42.2, "wide", s_morning), ("10*", 42.2, 48.3, "insert", s_calendar), ("11", 48.3, 50.0, "top-down", s_bed), ("12*", 50.0, 53.0, "medium", s_cereal),
    ("13", 53.0, 59.4, "medium", s_train), ("14", 59.4, 62.2, "wide", s_beach), ("15*", 62.2, 69.6, "wide", s_wedding), ("16", 69.6, 73.0, "medium two-shot", s_aw), ("17", 73.0, 76.4, "close", s_after_aw), ("18", 76.4, 86.2, "medium", s_sticker),
    ("19*", 86.2, 93.6, "wide, over shoulder", s_gallery_wide), ("20", 93.6, 101.6, "medium + phone", s_midnight), ("21*", 101.6, 110.5, "medium", s_wave), ("22*", 110.5, 117.0, "wide", s_gap), ("23*", 117.0, 125.0, "medium", s_beachphoto), ("24*", 125.0, 128.9, "medium to cup", s_cup),
    ("25*", 128.9, 134.0, "over shoulder", s_ten_steps), ("26*", 134.0, 136.8, "medium, her view", s_jess_story), ("27*", 136.8, 146.4, "medium", s_decide), ("28*", 146.4, 148.3, "wide", s_coat), ("29", 148.3, 156.6, "phone", s_msg), ("30a*", 156.6, 160.0, "medium, one take", s_facedown),
    ("30b*", 156.6, 160.0, "same take, end", s_clean1), ("32", 160.0, 163.0, "phone", s_delete), ("33*", 163.0, 165.3, "wide", s_clean2), ("34a*", 165.3, 170.0, "insert", s_buzz), ("34b*", 165.3, 170.0, "insert, turned", s_stuck), ("35*", 170.0, 174.1, "medium - ESCAPE", s_shoulders2),
    ("36*", 174.1, 181.0, "split", s_split), ("37*", 181.0, 185.4, "medium", s_notice), ("38*", 185.4, 191.4, "medium, fridge", s_fridge), ("39*", 191.4, 199.8, "over shoulder", s_married), ("40*", 199.8, 205.3, "wide", s_campus), ("41*", 205.3, 213.2, "medium", s_dorm),
    ("42*", 213.2, 218.8, "split, midnight", s_studio), ("43*", 218.8, 228.7, "wide", s_floor), ("44*", 228.7, 236.3, "same frame, warm", s_q_home), ("45A*", 236.3, 243.8, "two-shot, memory", s_q_man), ("45B*", 243.8, 248.5, "close", s_bothof), ("46*", 248.5, 255.7, "same frame, cold", s_tonight),
    ("47*", 255.7, 262.4, "close", s_jess_hurt), ("48a*", 262.4, 271.0, "medium", s_reach), ("48b", 262.4, 271.0, "insert", s_hover), ("49*", 271.0, 279.4, "split call", s_call), ("50*", 279.4, 286.4, "close", s_admit), ("51*", 286.4, 289.8, "wide, memory", s_speech),
    ("52", 289.8, 292.6, "close", s_mad), ("53*", 292.6, 297.7, "medium", s_explain), ("54*", 297.7, 301.2, "over shoulder, memory", s_empty_spot), ("55*", 301.2, 305.4, "close", s_fair), ("56a*", 305.4, 317.1, "split call, one take", s_quiet), ("56b*", 305.4, 317.1, "same take, later", s_blueone),
    ("58*", 317.1, 320.9, "medium", s_doors), ("59*", 320.9, 328.0, "same take", s_two), ("60A*", 328.0, 333.1, "medium", s_worthcall), ("60B*", 333.1, 338.8, "medium", s_aftercall), ("61*", 338.8, 346.7, "wide", s_sunday_wide), ("62*", 346.7, 354.4, "medium, from painting", s_side),
    ("63*", 354.4, 361.2, "medium", s_corner), ("64*", 361.2, 364.0, "close, from behind", s_lean), ("65", 364.0, 369.3, "wide", s_nodate), ("66", 369.3, 378.3, "medium", s_stomach), ("67*", 378.3, 383.8, "medium - RETURN", s_home_door), ("68*", 383.8, 392.4, "wide", s_home_wide),
    ("69*", 392.4, 398.4, "close", s_ask), ("70", 398.4, 404.5, "wide + end screen", s_end),
]


def moves():
    """The three shoulder drops, three moments each (before, the drop, after): one motif, three meanings."""
    H1, H2 = hands(-104, 286, 104, 286), hands(-108, 292, 108, 292)
    a = lambda e, up, **kw: doc(cam(hall(True, 0, True) + ch(LENA, 500, 372 - up, .70, e, **kw), 1.55, 640, 470), "happiness")
    b = lambda e, up, lit=.55, **kw: doc(kitchen_shoulders(e, lit=lit, sponge=True, rise=up, **kw), None, "#cfd9e4", .35)
    c = lambda e, up, x, coat, **kw: doc(cam(hall(True, 0, False) + ch(LENA, x, 366 - up, .70, e, held=with_coat, **kw), 1.55, 700, 470), "happiness")
    tense = dict(brow_in=7, brow_out=2, eye=1.1, smile=-.2, open=0)
    return [("4  before: breath in", a("tired", 12, head_dy=14, pose=H1)), ("4  the drop: slow, eyes close", a(SHUT, 0, head_dy=10, tilt=6, pose=H2)), ("4  after: stays, rests on the door", a(SHUT, -4, head_dy=14, tilt=8, pose=H2)),
            ("35  before: shoulders at her ears", b(tense, 18, head_dy=24, tilt=0, lean=5, look=.6, gaze_y=.7, pose=hands(-100, 276, 96, 262))), ("35  the drop: sudden, head falls", b(None, 0)), ("35  after: creeps up, looks at phone", b(dict(brow_in=7, brow_out=0, eye=.85, smile=-.15, open=0), 9, head_dy=16, tilt=3, look=.6, gaze_y=.7)),
            ("67  before: hand on the knob", c(dict(brow_in=2, brow_out=1, eye=.8, smile=.2, open=0), 8, 712, 1, head_dy=8, look=.2, pose=hands(-118, 262, 60, 168))), ("67  the drop: small, eyes open", c(dict(brow_in=2, brow_out=2, eye=.95, smile=.5, open=0), 0, 712, 1, look=.8, tilt=4, pose=hands(-118, 262, 60, 168))), ("67  after: walks to the lamp", c(SOFT, 0, 830, 1, look=.8, tilt=5, lean=3, walk=True, t=1.18, pose=hands(-108, 285, 60, 168)))]


def check() -> None:
    prev, seen = 0.0, None
    for n, a, b, *_ in SHOTS:
        if (a, b) != seen:
            assert abs(a - prev) < .01 and 0 < b - a <= 12, (n, a, b, prev)
            prev, seen = b, (a, b)
    assert abs(prev - 404.5) < .1


def sheets(items, prefix, cols=3, cw=640, per=12) -> list[Path]:
    """items = [(label, png path)] -> numbered contact sheets."""
    from PIL import Image, ImageDraw, ImageFont
    hh, bar, out = cw * 9 // 16, 50, []
    font = ImageFont.truetype(str(ROOT / "assets/fonts/Nunito-900.ttf"), 26)
    for n in range(0, len(items), per):
        part = items[n:n + per]
        sheet = Image.new("RGB", (cols * (cw + 14) + 14, -(-len(part) // cols) * (hh + bar + 14) + 14), "#f5ebdd")
        d = ImageDraw.Draw(sheet)
        for k, (label, f) in enumerate(part):
            x, y = 14 + (k % cols) * (cw + 14), 14 + (k // cols) * (hh + bar + 14)
            sheet.paste(Image.open(f).convert("RGB").resize((cw, hh), Image.LANCZOS), (x, y + bar))
            d.text((x + 4, y + 8), label, font=font, fill="#b5462a" if "*" in label else INK)
        out.append(Path(f"{prefix}_{n // per + 1}.png"))
        out[-1].parent.mkdir(parents=True, exist_ok=True)
        sheet.save(out[-1])
    return out


def board(prefix) -> None:
    """All shots, the redrawn shots alone, and the shoulder-drop sheet."""
    import tempfile

    from modules.illustration_kit import render_svg
    check()
    jobs = [(f"{n}  {int(a // 60)}:{a % 60:04.1f}  {fr}", fn()) for n, a, b, fr, fn in SHOTS]
    with tempfile.TemporaryDirectory() as td:
        with ThreadPoolExecutor(4) as ex:
            done = list(ex.map(lambda q: (q[1][0], render_svg(q[1][1], Path(td) / f"{q[0]}.png", W, H)), enumerate(jobs + moves())))
        shots, mv = done[:len(jobs)], done[len(jobs):]
        sheets(shots, f"{prefix}_all")
        sheets([q for q in shots if "*" in q[0]], f"{prefix}_changed")
        sheets(mv, f"{prefix}_shoulders")


if __name__ == "__main__":
    board(sys.argv[2])
