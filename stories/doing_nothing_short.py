"""Short "Why You Feel Guilty Doing Nothing" (short-doing-nothing): 9:16 shots on the narration clock.

Owner's production brief 2026-12-30: the ESTABLISHED channel look only (WARM CINEMATIC MODERN, rig v4, style.brand),
no storybook experiment, Lena not redesigned (CAST["lena"]: bun, lavender sweater). One apartment, one set of objects
(mug left, notebook middle, laptop right). On the couch = resting; on the floor at the coffee table = working.
Storyboard v2 approved by the owner ("خوبه", 2026-12-30). film(t) draws the whole Short on the narration clock; every shot moves by
itself (eyes, head, hands, objects), the camera only follows.

Run:  python stories/doing_nothing_short.py board OUT.png [first last] | strip OUT.png T0 T1 [N] | [scene ...] | directives | sound | final
"""
from __future__ import annotations

import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import modules.character as _ch  # noqa: E402
from modules.character import _hand, _shade, _taper, character as rig  # noqa: E402
from modules.style import CAST, P, defs, picture, plant, shelf  # noqa: E402
from modules.motion_short import text_w  # noqa: E402
from modules.svg_anim import ease, ramp, render_animation, scaled, words_between  # noqa: E402
from stories.adhd_short import cam, clock, doc, txt  # noqa: E402
from stories.owen_paints_short import cool, forearm  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PRJ = ROOT / "data" / "projects" / "short-doing-nothing"
W, H = 1080, 1920
INK = P["ink"]
LENA, JESS = CAST["lena"], CAST["jess"]
MUG = "#c96f65"
_M = json.loads((PRJ / "audio" / "manifest.json").read_text())
WORDS, SEGS, END = _M["words"], _M["segments"], _M["duration"]
# her own goals, copied from other people's posts (gym, promotion, Italian); no chores, nobody asked for any of it
TASKS = ("Online course", "Gym 5x a week", "Ask for a raise", "Learn Italian", "Read 20 books", "Catch up", "Rest (30 min)")


def kf(t, *keys) -> float:
    """Eased value through (time, value) keys: arrives at each value at its time."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if t < b:
            return va + (vb - va) * ease((t - a) / (b - a))
    return keys[-1][1]


def osc(t, a, b, hz=4.0, amp=1.0) -> float:
    """A wiggle that only lives between a and b (tapping, typing, writing, shaking)."""
    return amp * math.sin((t - a) * hz * 2 * math.pi) * min(1, max(0, (t - a) / .12), max(0, (b - t) / .12)) if a < t < b else 0.0


# Free hand positions for the rig, only inside this file: pose "@lx,ly,rx,ry" (units of s from the shoulder line; elbows by the rig's own IK).
_arms_for = _ch.arms_for


def _free_arms(pose, x, y, s, t=0.0, swing=0.0, rest="table"):
    if not pose.startswith("@"):
        return _arms_for(pose, x, y, s, t, swing, rest)
    v = [float(q) for q in pose[1:].split(",")]
    out = []
    for d, hx, hy in ((-1, v[0], v[1]), (1, v[2], v[3])):
        S, hand = (x + d * 92 * s, y + 34 * s), (x + hx * s, y + hy * s)
        if d < 0 and len(v) > 4:                                       # elbow given too (arm_swing)
            out.append((S, (x + v[4] * s, y + v[5] * s), hand))
            continue
        el, hand = _ch.solve_elbow(*S, *hand, x + d * 190 * s, y + 150 * s, s, (128 * s, 112 * s))
        out.append((S, el, hand))
    return out


_ch.arms_for = _free_arms


def hands(lx, ly, rx, ry) -> str:
    return f"@{lx:.2f},{ly:.2f},{rx:.2f},{ry:.2f}"


def arm_swing(h0, h1, k, rx, ry) -> str:
    """Pose whose left hand goes h0 -> h1 by turning shoulder and elbow, the forearm passing in front of the body: the elbow never jumps."""
    S, U, F = (-92.0, 34.0), _ch.UPPER, _ch.FORE
    ang = []
    for h in (h0, h1):
        c = [_ch.solve_elbow(*S, *h, S[0] + q, S[1] + 60, 1.0) for q in (-300, 300)]
        (ex, ey), (hx, hy) = min(c, key=lambda e: e[0][0])                # the solution with the elbow away from the body
        ang.append((math.degrees(math.atan2(ey - S[1], ex - S[0])) % 360, math.degrees(math.atan2(hy - ey, hx - ex))))
    u, w = (math.radians(p + (q - p) * k) for p, q in zip(*ang))
    e = (S[0] + U * math.cos(u), S[1] + U * math.sin(u))
    return f"@{e[0] + F * math.cos(w):.2f},{e[1] + F * math.sin(w):.2f},{rx:.2f},{ry:.2f},{e[0]:.2f},{e[1]:.2f}"


# ------------------------------------------------------------------------------------------------ the apartment
YB, YF = 1262, 1372                     # coffee table: back edge, front edge


def mix(a, b, k) -> str:
    return "#" + "".join(f"{round(int(a[i:i + 2], 16) * (1 - k) + int(b[i:i + 2], 16) * k):02x}" for i in (1, 3, 5))


def sky(x, y, w, h, t, eve) -> str:
    """Eve 0 = midday, 1 = golden evening; everything in between is a smooth mix, so the afternoon passes."""
    top, low = mix("#8fbfe0", "#e8a877", eve), mix("#dceaf0", "#f7dcb0", eve)
    roof = [mix(a, b, eve) for a, b in (("#c9a58a", "#a97862"), ("#a9b7a4", "#8b7a7a"), ("#d9bd96", "#b98f6a"))]
    o = f'<defs><linearGradient id="dnsky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{low}"/></linearGradient><clipPath id="dnw"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath></defs><g clip-path="url(#dnw)"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#dnsky)"/>'
    o += f'<circle cx="{x + w * .74}" cy="{y + h * (.2 + .32 * eve)}" r="{36 + 14 * eve}" fill="{"#fff1c4" if eve < .5 else "#ffd27a"}"/>'
    cx = x + (t * 7) % (w + 200) - 100
    o += f'<g fill="#ffffff" opacity="{.9 - .4 * eve}"><ellipse cx="{cx}" cy="{y + h * .26}" rx="64" ry="20"/><ellipse cx="{cx + 34}" cy="{y + h * .23}" rx="38" ry="22"/></g>'
    for i, (a, bw, bh) in enumerate(((-.05, .34, .34), (.27, .30, .46), (.55, .5, .30))):
        bx, by = x + w * a, y + h * (1 - bh)
        o += f'<rect x="{bx}" y="{by}" width="{w * bw}" height="{h * bh}" fill="{roof[i]}"/>' + "".join(f'<rect x="{bx + 20 + c * 42}" y="{by + 26 + r * 54}" width="20" height="28" rx="3" fill="{"#f3e6d2" if eve < .5 else "#ffe2a0"}" opacity=".8"/>' for c in range(int(w * bw / 42) - 0) for r in range(3) if bx + 20 + c * 42 < bx + w * bw - 24)
    return o + '</g>'


def curtain(x, y, w, h, side, t) -> str:
    sw, c = 7 * math.sin(t * .8 + side), "#f0d9b8"
    return (f'<path d="M{x},{y} H{x + w} Q{x + w + sw:.1f},{y + h * .5} {x + w + sw:.1f},{y + h} H{x + sw:.1f} Q{x + sw:.1f},{y + h * .5} {x},{y} Z" fill="{c}"/>'
            + "".join(f'<path d="M{x + w * k:.0f},{y} Q{x + w * k + sw:.1f},{y + h * .5} {x + w * k + sw:.1f},{y + h}" stroke="{_shade(c, -.1)}" stroke-width="6" fill="none"/>' for k in (.3, .62)))


def room(t, eve=0.0) -> str:
    """Lena's living room, always the same: window left, pictures and books right, lamp, plant, couch, coffee table."""
    o = [defs(), f'<rect x="-300" y="-300" width="{W + 600}" height="1500" fill="{P["wall"]}"/><rect x="-300" y="1010" width="{W + 600}" height="190" fill="{P["wainscot"]}"/><rect x="-300" y="1004" width="{W + 600}" height="12" fill="{P["trim"]}"/>',
         f'<rect x="-300" y="1200" width="{W + 600}" height="1100" fill="{P["floor"]}"/>'] + [f'<path d="M{x},1200 L{x - 170},2200" stroke="{P["floor_line"]}" stroke-width="3" opacity=".45"/>' for x in range(-60, 1500, 190)]
    x, y, w, h = 110, 290, 380, 520
    fr = P["wood"]
    o.append(f'<rect x="{x - 18}" y="{y - 18}" width="{w + 36}" height="{h + 36}" rx="10" fill="{fr}"/>' + sky(x, y, w, h, t, eve) + f'<rect x="{x + w / 2 - 7}" y="{y}" width="14" height="{h}" fill="{fr}"/><rect x="{x}" y="{y + h * .46}" width="{w}" height="13" fill="{fr}"/><rect x="{x - 40}" y="{y + h + 12}" width="{w + 80}" height="26" rx="7" fill="{P["wood_dark"]}"/>')
    o.append(f'<rect x="20" y="236" width="570" height="13" rx="6" fill="{P["wood_dark"]}"/>' + curtain(34, 246, 84, 640, -1, t) + curtain(486, 246, 84, 640, 1, t))
    o.append(picture(690, 330, 270, 200, "#8ba987") + shelf(670, 700, 330))
    # patch of sun that wanders along the wall during the afternoon
    sx = 600 + 190 * eve
    o.append(f'<path d="M{sx},560 L{sx + 210},520 L{sx + 210},930 L{sx},980 Z" fill="{mix("#fff4dc", "#ffc27a", eve)}" opacity="{.34 + .16 * eve:.2f}"/>')
    # floor lamp, plant
    o.append(f'<path d="M1010,560 V1236" stroke="{P["wood_dark"]}" stroke-width="11"/><path d="M930,600 L962,480 H1058 L1090,600 Z" fill="#f2d9a6"/><ellipse cx="1010" cy="1240" rx="60" ry="12" fill="{P["wood_dark"]}"/>')
    o.append(plant(72, 1236, t, 1.55))
    return "".join(o)


def couch() -> str:
    c = "#9db4a0"
    d = _shade(c, -.1)
    return (f'<ellipse cx="560" cy="1262" rx="450" ry="26" fill="{INK}" opacity=".14"/><rect x="190" y="880" width="740" height="330" rx="66" fill="{c}"/><path d="M560,896 V1090" stroke="{d}" stroke-width="6"/>'
            f'<rect x="210" y="1080" width="700" height="110" rx="36" fill="{_shade(c, .1)}"/><path d="M560,1086 V1186" stroke="{d}" stroke-width="6"/><rect x="190" y="1170" width="740" height="74" rx="22" fill="{d}"/>'
            f'<g transform="rotate(-11 300 1030)"><rect x="236" y="966" width="130" height="122" rx="28" fill="#e6b75a"/></g>')


def couch_arms() -> str:
    c = "#92aa96"
    return "".join(f'<rect x="{x}" y="1000" width="104" height="240" rx="46" fill="{c}"/><rect x="{x + 14}" y="1012" width="76" height="44" rx="22" fill="{_shade(c, .12)}"/>' for x in (150, 866))


def table(items="") -> str:
    return (f'<ellipse cx="540" cy="1560" rx="470" ry="34" fill="{INK}" opacity=".14"/><rect x="170" y="{YF + 20}" width="30" height="170" fill="{P["wood_dark"]}"/><rect x="880" y="{YF + 20}" width="30" height="170" fill="{P["wood_dark"]}"/>'
            f'<path d="M170,{YB} H910 L966,{YF} H114 Z" fill="#b07c50"/><path d="M240,{YB + 34} q200,-8 420,4 M330,{YB + 74} q220,8 440,-4" stroke="#946339" stroke-width="4" fill="none" opacity=".45"/><rect x="114" y="{YF}" width="852" height="30" rx="4" fill="#8a5c3a"/>' + items)


# ------------------------------------------------------------------------------------------------ objects
def mug(x, y, t, steam=1.0, s=1.0) -> str:
    st = "".join(f'<path d="M{-18 + i * 26},-94 q{12 * math.sin(t * 2 + i):.1f},-26 0,-50 q{-12 * math.sin(t * 2 + i):.1f},-22 0,-44" stroke="#ffffff" stroke-width="8" fill="none" stroke-linecap="round" opacity="{.75 * steam:.2f}"/>' for i in range(2)) if steam > .02 else ""
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({s})"><ellipse cx="0" cy="5" rx="58" ry="10" fill="{INK}" opacity=".18"/><path d="M46,-62 q42,0 38,28 q-4,25 -44,23" stroke="{MUG}" stroke-width="14" fill="none"/><path d="M-50,-80 H50 L44,-6 Q42,4 32,4 H-32 Q-42,4 -44,-6 Z" fill="{MUG}"/><ellipse cx="0" cy="-80" rx="50" ry="10" fill="#5c3a2a"/>{st}</g>'


def phone_flat(x, y, s=1.0, lit=0.0, down=False) -> str:
    g = f'<ellipse cx="{x}" cy="{y}" rx="{150 * s}" ry="{70 * s}" fill="url(#lamp)" opacity="{lit}"/>' if lit else ""
    return g + f'<path d="M{x - 52 * s},{y - 12 * s} L{x + 46 * s},{y - 18 * s} L{x + 58 * s},{y + 12 * s} L{x - 46 * s},{y + 20 * s} Z" fill="#2a2f3a" stroke="#2a2f3a" stroke-width="{8 * s}" stroke-linejoin="round"/>' + ("" if down else f'<path d="M{x - 46 * s},{y - 9 * s} L{x + 42 * s},{y - 14 * s} L{x + 52 * s},{y + 9 * s} L{x - 40 * s},{y + 16 * s} Z" fill="{"#fff1d0" if lit else "#4a5264"}"/>')


def book_flat(x, y, s=1.0, lines=0, closed=False) -> str:
    if closed:
        return f'<path d="M{x - 80 * s},{y - 22 * s} H{x + 74 * s} L{x + 92 * s},{y + 26 * s} H{x - 92 * s} Z" fill="#4f86a8"/><rect x="{x - 92 * s}" y="{y + 26 * s}" width="{184 * s}" height="{13 * s}" fill="#fffaf3"/><rect x="{x - 92 * s}" y="{y + 37 * s}" width="{184 * s}" height="{6 * s}" fill="#3d6c8a"/>'
    return (f'<path d="M{x - 96 * s},{y - 30 * s} H{x + 96 * s} L{x + 114 * s},{y + 34 * s} H{x - 114 * s} Z" fill="#4f86a8"/><path d="M{x - 90 * s},{y - 28 * s} H{x + 90 * s} L{x + 106 * s},{y + 28 * s} H{x - 106 * s} Z" fill="#fffaf3"/>'
            + "".join(f'<circle cx="{x + (-76 + 19 * i) * s}" cy="{y - 27 * s}" r="{4 * s}" fill="#4a5264"/>' for i in range(9))
            + "".join(f'<path d="M{x - 76 * s},{y + (-16 + 6.2 * i) * s} h{(84 + 22 * (i * 7 % 3)) * s}" stroke="{INK}" stroke-width="{3 * s}" stroke-linecap="round" opacity=".75"/>' for i in range(lines)))


def laptop_flat(x, y, s=1.0, k=1.0) -> str:
    """Laptop on the coffee table seen from behind; k = how far the lid is open."""
    if k < .05:
        return f'<path d="M{x - 104 * s},{y - 20 * s} H{x + 104 * s} L{x + 122 * s},{y + 22 * s} H{x - 122 * s} Z" fill="#5b6273"/><rect x="{x - 122 * s}" y="{y + 21 * s}" width="{244 * s}" height="{11 * s}" rx="4" fill="#3a3f4f"/>'
    h = 150 * s * k
    return f'<ellipse cx="{x}" cy="{y - 90 * s}" rx="{190 * s}" ry="{140 * s}" fill="url(#lamp)" opacity="{.4 * k:.2f}"/><rect x="{x - 128 * s}" y="{y + 2 * s}" width="{256 * s}" height="{16 * s}" rx="7" fill="#2a2f3a"/><path d="M{x - 112 * s},{y + 6 * s} L{x - 104 * s},{y - h} Q{x - 103 * s},{y - h - 8 * s} {x - 94 * s},{y - h - 8 * s} H{x + 94 * s} Q{x + 103 * s},{y - h - 8 * s} {x + 104 * s},{y - h} L{x + 112 * s},{y + 6 * s} Z" fill="#4a5264"/><circle cx="{x}" cy="{y - h * .5}" r="{12 * s}" fill="#7a8296"/>'


def mug_top(x, y, t, steam=1.0, s=1.0) -> str:
    """The same mug from above (for table shots)."""
    st = "".join(f'<path d="M{-22 + i * 44},10 q{14 * math.sin(t * 2 + i):.1f},-30 0,-60 q{-14 * math.sin(t * 2 + i):.1f},-28 0,-56" stroke="#ffffff" stroke-width="9" fill="none" stroke-linecap="round" opacity="{.6 * steam:.2f}"/>' for i in range(2)) if steam > .02 else ""
    return f'<g transform="translate({x},{y}) scale({s})"><ellipse cx="10" cy="14" rx="92" ry="90" fill="{INK}" opacity=".16"/><rect x="60" y="-19" width="74" height="38" rx="17" fill="{_shade(MUG, -.08)}"/><circle r="84" fill="{MUG}"/><circle r="68" fill="#4c2f22"/><path d="M-44,-20 A50,50 0 0 1 -8,-48" stroke="#8a5c44" stroke-width="7" fill="none" stroke-linecap="round"/>{st}</g>'


def crossed(x, y, s, wig=0.0) -> str:
    """Crossed legs with warm socks: she is really sitting (couch or floor)."""
    c, d = LENA["pants"], _shade(LENA["pants"], .14)
    return (f'<ellipse cx="{x}" cy="{y + 62 * s}" rx="{215 * s}" ry="{20 * s}" fill="{INK}" opacity=".16"/>' + _taper((x - 60 * s, y - 6 * s), (x - 168 * s, y + 26 * s), 92 * s, 78 * s, c) + _taper((x + 60 * s, y - 6 * s), (x + 168 * s, y + 26 * s), 92 * s, 78 * s, c)
            + _taper((x + 160 * s, y + 34 * s), (x - 44 * s, y + 42 * s), 62 * s, 50 * s, _shade(c, -.06)) + _taper((x - 160 * s, y + 34 * s), (x + 44 * s, y + 46 * s), 62 * s, 50 * s, d) + _taper((x + 52 * s, y + 46 * s), (x + 100 * s, y + (50 - 9 * wig) * s), 48 * s, 40 * s, "#f0d9b8") + _taper((x - 58 * s, y + 46 * s), (x - 104 * s, y + 48 * s), 46 * s, 38 * s, "#e3c9a4"))


def cup(t, tilt=0.0, steam=1.0, tap=0.0):
    """held= for the rig: the mug between both hands, wherever they are; tap lifts one finger."""
    def f(h, s):
        x, y = (h[0][0] + h[1][0]) / 2, (h[0][1] + h[1][1]) / 2
        sk = LENA["skin"]
        fing = "".join(f'<ellipse cx="{x + d * 33 * s:.1f}" cy="{y + (-34 + 13 * i - (9 * tap if d > 0 and i == 0 else 0)) * s:.1f}" rx="{17 * s}" ry="{8.5 * s}" fill="{_shade(sk, -.03 * i)}"/>' for d in (-1, 1) for i in range(4))
        return f'<g transform="rotate({tilt:.2f} {x:.1f} {y:.1f})">' + mug(x, y + 20 * s, t, steam, .92 * s) + fing + "</g>"
    return f


def two(lift=0.0, dx=0.0) -> str:
    """Pose: both hands round the mug, `lift` above the chest (about 118 = drinking)."""
    return hands(-30 + dx, 126 - lift, 30 + dx, 126 - lift)


def cell(glow=1.0, skin=None):
    """held=: the phone in the right hand, wherever the hand is."""
    def f(h, s):
        return phone_held(h[1][0] - 30 * s, h[1][1] - 126 * s, s, glow).replace(LENA["skin"], skin or LENA["skin"])
    return f


def phone_held(x, y, s, glow=1.0) -> str:
    """Back of the phone in her raised right hand (rig pose phone_r)."""
    px, py = x + 26 * s, y + 88 * s
    return (f'<circle cx="{px}" cy="{py - 70 * s}" r="{190 * s}" fill="url(#lamp)" opacity="{.4 * glow:.2f}"/><g transform="rotate(-4 {px} {py})"><rect x="{px - 35 * s}" y="{py - 62 * s}" width="{70 * s}" height="{126 * s}" rx="{12 * s}" fill="#2a2f3a"/><circle cx="{px - 18 * s}" cy="{py - 45 * s}" r="{7 * s}" fill="#5b6273"/></g>'
            + "".join(f'<ellipse cx="{px + 31 * s}" cy="{py + (14 + k * 16) * s}" rx="{13 * s}" ry="{8 * s}" fill="{LENA["skin"]}"/>' for k in range(3)))


def lena(x, y, s, t, expr="calm", **kw) -> str:
    kw.setdefault("rest", "table")
    return rig(LENA, x, y, s, t, expr=expr, words=WORDS, seed="lena", light=-1, **kw)


CONTENT = dict(brow_in=2, brow_out=2, eye=.8, smile=.85, open=0)
CX, CY, CS = 560, 934, .74              # Lena on the couch
FX, FY, FS = 540, 1150, .80             # Lena on the floor behind the coffee table


def on_couch(t, expr, items="", eve=0.0, k=1.0, cx=540, cy=960, dy=0.0, coolk=0.0, warm=0.0, extra="", **kw) -> str:
    wig, down = kw.pop("wig", 0.0), kw.pop("down", 0.0)
    b = room(t, eve) + couch() + lena(CX, CY + down, CS, t, expr, **kw) + crossed(CX, CY + 302 * CS, CS, wig)
    b += couch_arms() + table(items) + extra
    return finish(cam(b, k, cx, cy, dy=dy), coolk, warm)


def on_floor(t, expr, items="", front="", eve=0.25, k=1.0, cx=540, cy=1080, dy=0.0, coolk=0.0, warm=0.0, extra="", left=(0, 1318), right=None, pen=False, **kw) -> str:
    """Sitting on the floor behind the coffee table; left / right = where each hand rests on the table top (None = the rig poses that arm)."""
    kw.setdefault("pose", "down")
    kw.setdefault("rest", "down")
    b = room(t, eve) + couch() + couch_arms() + crossed(FX, FY + 300 * FS, FS) + f'<clipPath id="flr"><rect x="-300" y="-300" width="1700" height="{YB + 312}"/></clipPath><g clip-path="url(#flr)">{lena(FX, FY, FS, t, expr, **kw)}{extra}</g>' + table(items)
    if left:
        b += forearm(FX - 116 * FS, YB + 8, left[0] or 440, left[1], FS * .92, LENA, thumb=1)
    if right:
        if pen:
            b += f'<g transform="translate({right[0] - 8},{right[1] + 24}) rotate(24)"><rect x="-4" y="-74" width="8" height="74" rx="3" fill="#e6b75a"/></g>'
        b += forearm(FX + 116 * FS, YB + 8, right[0], right[1], FS * .92, LENA, thumb=-1)
    b += front
    return finish(cam(b, k, cx, cy, dy=dy), coolk, warm)


def finish(body, coolk=0.0, warm=0.0) -> str:
    """Restless middle a little cooler, rest a little warmer; then the channel's own brand() grade."""
    b = cool(body, coolk) if coolk else body
    if warm:
        b += f'<rect width="{W}" height="{H}" fill="#ffb867" opacity="{warm:.2f}" style="mix-blend-mode:soft-light"/>'
    return doc(b)


def items(t, steam=1.0, phone=True, lines=None, lap=0.0, down=False, mugon=True, lit=0.0, closed=None, bx=500.0) -> str:
    """The same three things in the same three places in every shot."""
    o = mug(262, 1330, t, steam, .74) if mugon else ""
    o += book_flat(bx, 1322, .86, lines or 0, closed=(lines is None) if closed is None else closed)
    o += laptop_flat(770, 1322, .95, lap)
    if phone:
        o += phone_flat(372, 1352, .62, lit, down)
    return o


# ------------------------------------------------------------------------------------------------ inserts (close-ups)
def top_down(inner, coolk=0.0, warm=0.0) -> str:
    g = "".join(f'<path d="M-60,{y} q360,{12 * math.sin(y)} 700,0 t560,0" stroke="#946339" stroke-width="5" fill="none" opacity=".35"/>' for y in range(120, 1900, 210))
    return finish(defs() + f'<rect x="-200" y="-200" width="{W + 400}" height="{H + 400}" fill="#b07c50"/>' + g + inner, coolk, warm)


def big_hand(x, y, ang, s=4.2, ex=300, ey=900, thumb=-1) -> str:
    """Lena's hand and sleeve entering from off frame."""
    a = math.radians(ang)
    wx, wy = x + 26 * s * math.sin(a), y - 26 * s * math.cos(a)
    f = 2.2                                                                    # the sleeve runs on well past the frame
    return _taper((wx + (x + ex - wx) * f, wy + (y + ey - wy) * f), (wx, wy), (34 + 40 * f) * s, 34 * s, _shade(LENA["shirt"], -.03)) + _hand(x, y, s, LENA["skin"], ang, thumb)


def pen_hand(tx, ty, s=4.0) -> str:
    hx, hy = tx + 34 * s, ty + 40 * s
    pen = f'<g transform="translate({tx},{ty}) rotate(143)"><path d="M0,0 L-12,-38 L12,-38 Z" fill="#e8d2b0"/><rect x="-12" y="-300" width="24" height="264" rx="6" fill="#e6b75a"/></g>'
    return pen + big_hand(hx, hy, 152, s, 230, 760)


def notebook_big(t, n, x=150, y=250, w=780, rot=-3, last=1.0, score=0.0) -> str:
    o = f'<g transform="rotate({rot} 540 760)"><rect x="{x - 18}" y="{y - 14}" width="{w + 36}" height="1140" rx="26" fill="#4f86a8"/><rect x="{x}" y="{y}" width="{w}" height="1112" rx="14" fill="#fffaf3"/>' + "".join(f'<circle cx="{x + 60 + i * 73}" cy="{y + 14}" r="13" fill="#4a5264"/>' for i in range(10))
    o += txt(x + 70, y + 130, "Saturday", 74, INK, 900, "start") + "".join(f'<path d="M{x + 60},{y + 246 + 112 * i} H{x + w - 50}" stroke="#d8e2e8" stroke-width="4"/>' for i in range(8))
    for i in range(n):
        q = TASKS[i][:max(1, round(len(TASKS[i]) * (last if i == n - 1 else 1)))]
        yy = y + 230 + 112 * i
        o += f'<rect x="{x + 66}" y="{yy - 42}" width="44" height="44" rx="8" fill="none" stroke="{INK}" stroke-width="6"/>' + txt(x + 138, yy, q, 62, INK, 800, "start")
        if i == 0 and score:
            o += f'<path d="M{x + 72},{yy - 24} l14,16 l30,-40" stroke="{INK}" stroke-width="9" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    if score:
        o += txt(x + 470, y + 1056, "1 / 7"[:max(1, round(5 * min(1, score / .6)))], 92, INK, 900, "start") + (f'<path d="M{x + 450},{y + 1076} q110,14 220,-4" pathLength="1" stroke-dasharray="{(score - .65) / .35:.3f} 2" stroke="{INK}" stroke-width="8" fill="none" stroke-linecap="round"/>' if score > .66 else "")
    return o + "</g>"


def lock(x, y, w, time, line, rot=0.0, lit=1.0) -> str:
    """Phone lying on the table with its lock screen: the time and whether anybody wants anything."""
    h = w * 1.86
    return (f'<g transform="rotate({rot} {x + w / 2} {y + h / 2})"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{w * .15}" fill="#2a2f3a"/><rect x="{x + 16}" y="{y + 16}" width="{w - 32}" height="{h - 32}" rx="{w * .11}" fill="#5d7f98"/>'
            + txt(x + w / 2, y + h * .27, time, w * .27, "#ffffff") + txt(x + w / 2, y + h * .36, "Saturday", w * .10, "#e8f1f4", 800) + txt(x + w / 2, y + h * .62, line[0], w * .115, "#ffffff", 800) + txt(x + w / 2, y + h * .69, line[1], w * .115, "#ffffff", 800)
            + f'<rect x="{x + 16}" y="{y + 16}" width="{w - 32}" height="{h - 32}" rx="{w * .11}" fill="#3a4252" opacity="{1 - lit:.3f}"/></g>')


def handset(inner, t, bg="#fffaf3", thumb=None, steam=.8, coolk=0.0, warm=0.0) -> str:
    """Her phone, close, over the coffee table with the mug still in frame."""
    sk = LENA["skin"]
    o = mug_top(1010, 420, t, steam, 1.55)
    o += _taper((420, 2060), (500, 1500), 470, 330, LENA["shirt"]) + f'<path d="M300,1560 C230,1330 260,1180 330,1060 H820 C870,1230 860,1420 760,1600 Z" fill="{sk}"/>'
    o += f'<g filter="url(#soft)"><rect x="206" y="150" width="708" height="1190" rx="74" fill="#2a2f3a"/></g><clipPath id="hs"><rect x="228" y="172" width="664" height="1146" rx="56"/></clipPath><g clip-path="url(#hs)"><rect x="228" y="172" width="664" height="1146" fill="{bg}"/>{inner}</g><rect x="490" y="190" width="140" height="28" rx="14" fill="#2a2f3a"/>'
    o += "".join(f'<rect x="876" y="{760 + 100 * i}" width="66" height="82" rx="33" fill="{_shade(sk, -.04)}"/>' for i in range(4))
    tx, ty = thumb or (300, 1130)
    o += _taper((250, 1500), (tx, ty), 150, 84, sk) + f'<ellipse cx="{tx + 6}" cy="{ty - 12}" rx="22" ry="26" fill="{_shade(sk, .3)}" opacity=".8"/>'
    return top_down(o, coolk, warm)


def small(p, x, y, s, t, expr="happy", **kw) -> str:
    return rig(p, x, y, s, t, expr=expr, light=1, **kw)


def gym(x=0, y=0) -> str:
    return (f'<rect x="{x - 400}" y="{y - 500}" width="2000" height="1700" fill="#cfdadd"/><rect x="{x - 400}" y="{y + 640}" width="2000" height="1600" fill="#6f7f88"/>'
            f'<rect x="{x + 40}" y="{y + 60}" width="420" height="480" rx="10" fill="#e6eff2" stroke="#9fb0b8" stroke-width="12"/><path d="M{x + 90},{y + 430} L{x + 300},{y + 100} M{x + 170},{y + 470} L{x + 400},{y + 130}" stroke="#ffffff" stroke-width="22" opacity=".7"/>'
            f'<rect x="{x + 600}" y="{y + 330}" width="440" height="20" fill="#4a5264"/><rect x="{x + 600}" y="{y + 500}" width="440" height="20" fill="#4a5264"/><rect x="{x + 610}" y="{y + 280}" width="18" height="370" fill="#4a5264"/><rect x="{x + 1010}" y="{y + 280}" width="18" height="370" fill="#4a5264"/>'
            + "".join(f'<rect x="{x + 650 + i * 122}" y="{yy + y}" width="22" height="56" rx="8" fill="{c}"/><rect x="{x + 710 + i * 122}" y="{yy + y}" width="22" height="56" rx="8" fill="{c}"/><rect x="{x + 668 + i * 122}" y="{yy + y + 22}" width="46" height="12" fill="#8a929e"/>' for yy in (274, 444) for i, c in enumerate(("#e6b75a", "#c96f65", "#4f86a8"))))


def dumbbells(hands, s) -> str:
    return "".join(f'<g transform="translate({x:.1f},{y:.1f})"><rect x="{-60 * s}" y="{-8 * s}" width="{120 * s}" height="{16 * s}" fill="#8a929e"/><rect x="{-84 * s}" y="{-32 * s}" width="{34 * s}" height="{64 * s}" rx="{8 * s}" fill="#3a3f4f"/><rect x="{50 * s}" y="{-32 * s}" width="{34 * s}" height="{64 * s}" rx="{8 * s}" fill="#3a3f4f"/></g>' for x, y in hands)


def lift_k(t) -> float:
    return .5 - .5 * math.cos(t * 2 * math.pi / 1.5)


def lift_pose(t) -> str:
    k = lift_k(t)
    return hands(-112 - 34 * k, -40 - 128 * k, 112 + 34 * k, -40 - 128 * k)


def post(kind, t, dy=0.0) -> str:
    """One original, brand-free post: small portrait, picture, one line of text."""
    who = {"gym": JESS, "job": CAST["extra_mustard"], "italian": CAST["extra_slate"]}[kind]
    cap = {"gym": "Morning workout!", "job": "Got the promotion!", "italian": "Ciao! Day 30"}[kind]
    if kind == "gym":
        pic = gym(230, 330) + small(JESS, 560, 800, .92, t, "happy", pose=lift_pose(t), held=dumbbells, head_dy=-6 * lift_k(t))
    elif kind == "job":
        pic = f'<rect x="228" y="300" width="664" height="800" fill="#dfe6df"/><rect x="620" y="360" width="220" height="330" fill="#9fc4de" stroke="#765640" stroke-width="14"/><path d="M730,360 V690" stroke="#765640" stroke-width="10"/>' + small(CAST["extra_mustard"], 520, 740, 1.0, t, "laugh", pose=hands(-150, 30 - 40 * abs(math.sin(t * 5)), 60, 138), head_dy=-6 * abs(math.sin(t * 5))) + '<rect x="228" y="890" width="664" height="230" fill="#96745a"/>' + "".join(f'<rect x="{x + 14 * math.sin(t * 3 + x):.1f}" y="{330 + (y - 330 + (t - 11.2) * 170) % 560:.1f}" width="16" height="26" rx="4" fill="{c}" transform="rotate({x + t * 160:.0f} {x} {330 + (y - 330 + (t - 11.2) * 170) % 560:.1f})"/>' for x, y, c in ((300, 420, "#c96f65"), (380, 360, "#e6b75a"), (690, 520, "#8271b5"), (300, 610, "#4f86a8"), (820, 740, "#c96f65"), (600, 400, "#8ba987"), (460, 440, "#8271b5")))
    else:
        pic = '<rect x="228" y="300" width="664" height="800" fill="#f0d9b8"/><rect x="290" y="360" width="150" height="190" rx="6" fill="#8ba987"/><circle cx="365" cy="440" r="36" fill="#f5ebdd"/>' + small(CAST["extra_slate"], 570, 740, 1.0, t, "happy", pose="phone", talk=(12.9, 14.6), words=[dict(text="ciao", start=13.0 + .5 * q, end=13.3 + .5 * q) for q in range(3)], gaze_y=.4) + '<path d="M420,830 Q500,800 570,836 Q640,800 720,830 V960 Q640,930 570,964 Q500,930 420,960 Z" fill="#c96f65"/><path d="M436,822 Q506,796 570,828 Q634,796 704,822 V840 Q634,816 570,850 Q506,816 436,840 Z" fill="#fffaf3"/><rect x="228" y="980" width="664" height="140" fill="#96745a"/>' + f'<g transform="rotate(5 770 480)"><rect x="660" y="410" width="200" height="120" rx="14" fill="#fffaf3"/>{txt(760, 490, "ciao", 62, "#4f86a8")}</g>'
    uid = f"pc{kind}"
    return (f'<g transform="translate(0,{dy:.0f})"><rect x="228" y="172" width="664" height="1146" fill="#fffaf3"/><circle cx="300" cy="276" r="36" fill="{who["shirt"]}"/><circle cx="300" cy="270" r="17" fill="{who["skin"]}"/><rect x="354" y="258" width="190" height="20" rx="10" fill="#d9c9b2"/>'
            f'<clipPath id="{uid}"><rect x="228" y="330" width="664" height="740"/></clipPath><g clip-path="url(#{uid})">{pic}</g>' + txt(262, 1164, cap, 60, INK, 900, "start") + '</g>')


# ------------------------------------------------------------------------------------------------ shots (all functions of t)
CLOSED = dict(brow_in=2, brow_out=0, eye=.08, smile=.8, open=0)
SIP = dict(brow_in=2, brow_out=1, eye=.1, smile=.3, open=0)
BLOW = dict(brow_in=3, brow_out=2, eye=.7, smile=0, open=.22)


def s_wide_sip(t):
    l = kf(t, (0, 70), (.3, 118), (.75, 118), (1.35, 0))
    return on_couch(t, [(0, SIP), (.85, CONTENT)], items(t, mugon=False, down=True), pose=two(l), held=cup(t, -8 * l / 118, 1 - min(1, l / 100)), look=[(0, 0), (1.05, -.5)], gaze_y=0, tilt=[(0, 0), (1.05, 4)], head_dy=16 * l / 118 - kf(t, (1.2, 0), (1.6, 4), (2.1, 0)),
                    k=kf(t, (0, 1.12), (2.1, 1.16)), cx=540, cy=960)


def s_flicker(t):
    tap = abs(osc(t, 3.35, 4.3, 3.2))
    return on_couch(t, [(0, CONTENT), (2.95, "thinking")], items(t, mugon=False, down=True), pose=two(kf(t, (2.1, 14), (3.1, -14))), held=cup(t, 0, 1, tap), look=[(0, -.5), (2.75, -.2)], gaze_y=[(0, 0), (2.75, 1.0)], tilt=[(0, 4), (2.95, -4)],
                    head_dy=kf(t, (2.8, 0), (3.4, 7)), wig=osc(t, 3.2, 4.4, 2.6), k=kf(t, (2.1, 1.96), (4.2, 2.06)), cx=560, cy=1000, dy=-40)


def s_mug(t):
    x, y, s = 540, 560, 3.3
    l = kf(t, (4.2, 0), (5.0, 34), (6.1, 34), (6.8, 0))
    b = cam(room(t) + couch(), 2.6, 560, 980) + rig(LENA, x, y + kf(t, (5.0, -10), (6.0, 8)), s, t, expr=[(0, CONTENT), (4.95, CLOSED), (6.25, CONTENT), (6.75, "thinking")], seed="lena", pose=two(l), light=-1, tilt=[(0, 2), (5.0, -3), (6.7, 3)], look=[(0, 0), (6.7, .45)],
                                                     gaze_y=[(0, .1), (6.7, 1.0)], head_dy=kf(t, (4.6, 0), (5.2, 6), (6.2, 0)), held=cup(t, -2 * l / 34))
    return finish(b, warm=.12)


def s_pick(t):
    """The mug goes down, the hand moves over to the phone and brings it up to us."""
    put = kf(t, (7.3, 1), (7.75, 0))
    mx, my = 880 + 60 * put, 470 + 380 * put
    up = kf(t, (9.05, 0), (9.9, 1))
    w = 330 + 378 * up
    px, py, rot = 330 - 124 * up, 330 - 180 * up, 7 * (1 - up)
    lit = ramp(t, 8.55, 8.75)
    if t < 7.95:
        hx, hy, a = mx + 96, my + 84, 165
    else:
        k = kf(t, (7.95, 0), (8.5, 1))
        hx, hy, a = 976 + (690 - 976) * k, 554 + (900 - 554) * k - 60 * math.sin(math.pi * k), 165 - 5 * k
        hx, hy = hx + 160 * up, hy + 400 * up
    return top_down(mug_top(mx + 400 * up, my, t, 1, 1.75 * (1 + .1 * put)) + lock(px, py, w, "12:40", ("No new", "messages"), rot, lit) + big_hand(hx, hy, a, 5.2 + 1.2 * up, 260, 820), warm=.08)


def s_feed(t):
    """Three posts on one feed; each swipe is a little quicker, then the thumb just hovers."""
    a, b = kf(t, (11.12, 0), (11.42, 1)), kf(t, (12.52, 0), (12.78, 1))
    scroll = 1010 * (a + b)
    inner = "".join(post(kd, t, dy=1010 * i - scroll) for i, kd in enumerate(("gym", "job", "italian")) if abs(1010 * i - scroll) < 1200)
    ty = kf(t, (10.8, 1235), (11.1, 1150), (11.4, 800), (11.8, 1235), (12.3, 1235), (12.5, 1150), (12.75, 800), (13.1, 1225), (13.7, 1225), (14.2, 1190))
    tx = kf(t, (11.1, 330), (11.4, 430), (11.8, 330), (12.5, 330), (12.75, 430), (13.1, 330), (14.2, 350))
    return handset(inner, t, thumb=(tx, ty + osc(t, 14.1, 14.8, 5, 2)), coolk=.05)


def s_react(t):
    low = kf(t, (14.9, 0), (16.2, 16), (17.5, 16), (18.4, 74))
    e = [(0, dict(brow_in=1, brow_out=1, eye=.95, smile=.15, open=0)), (15.2, "worried")]
    return on_couch(t, e, items(t, .7, phone=False), pose=hands(kf(t, (17.0, -52), (17.6, -128)), kf(t, (17.0, 138), (17.6, 236)), 30, 126 + low), held=cell(1 - low / 90), look=[(0, .12), (15.9, -.6), (16.75, .7)], gaze_y=[(0, .9), (15.9, .75), (16.75, .8)],
                    tilt=[(0, 3), (15.9, -4), (16.75, 4)], lean=kf(t, (16.8, 0), (17.6, 3), (18.5, 8)), head_dy=kf(t, (15.2, 12), (16.8, -6)), down=kf(t, (17.7, 0), (18.5, 26)), wig=osc(t, 16.9, 18.6, 3), k=kf(t, (14.7, 2.1), (18.5, 2.28)), cx=560, cy=960, dy=-10, coolk=.10)


def s_open_laptop(t):
    k = kf(t, (18.75, 0), (19.55, 1))
    pull = kf(t, (18.9, -70), (19.6, 0))
    return on_floor(t, "thinking", items(t, .5, lap=max(.06, k) if t > 18.75 else 0, lines=0, closed=t < 19.5, bx=500 + pull), look=[(0, .3), (18.8, .55), (19.7, .4)], gaze_y=.8, lean=[(0, 0), (18.7, 5)], tilt=2, left=(430 + pull, 1320), right=(666, 1310 - 118 * math.sin(math.pi * .5 * k) * (1 - ramp(t, 19.6, 19.95)) - 14 * ramp(t, 19.6, 19.95)),
                    k=kf(t, (18.5, 1.44), (20.1, 1.54)), cx=560, cy=1130, dy=-60, coolk=.12)


def s_course(t):
    o = '<rect x="-60" y="1210" width="1200" height="800" fill="#4a5264"/>' + "".join(f'<rect x="{-20 + c * 112 + (r % 2) * 26}" y="{1300 + r * 104}" width="96" height="86" rx="14" fill="#6b7488"/>' for r in range(6) for c in range(-1, 11))
    o += '<rect x="50" y="150" width="980" height="1060" rx="36" fill="#2a2f3a"/><rect x="80" y="180" width="920" height="1000" rx="14" fill="#fffaf3"/>'
    up = 120 * (1 - kf(t, (20.1, 0), (20.4, 1)))
    o += f'<clipPath id="crs"><rect x="80" y="180" width="920" height="1000"/></clipPath><g clip-path="url(#crs)"><g transform="translate(0,{up:.1f})"><rect x="130" y="300" width="820" height="380" rx="18" fill="#8ba987"/><circle cx="540" cy="490" r="72" fill="#fffaf3"/><path d="M516,450 L584,490 L516,530 Z" fill="#4f86a8"/>' + txt(130, 780, "Learn something new", 70, INK, 900, "start") + txt(130, 850, "12 weeks", 50, "#7a6a5c", 800, "start")
    press = max(0, 1 - abs(t - 20.98) / .1)
    done = t > 21.05
    o += scaled(f'<rect x="130" y="930" width="{470 if done else 380}" height="120" rx="60" fill="{"#8ba987" if done else "#e0552b"}"/>' + txt(365 if done else 320, 1010, "Signed up!" if done else "Sign up", 58, "#ffffff"), 320, 990, 1 - .07 * press) + "</g></g>"
    o += '<rect x="80" y="180" width="920" height="76" fill="#e9d7bf"/><circle cx="124" cy="218" r="12" fill="#c96f65"/><circle cx="160" cy="218" r="12" fill="#e6b75a"/><rect x="220" y="198" width="560" height="40" rx="20" fill="#fffaf3"/>'
    cx, cy = kf(t, (20.35, 330), (20.85, 0)), kf(t, (20.35, -300), (20.85, 0))
    o += f'<g transform="translate({cx:.1f},{cy:.1f})"><path d="M440,1000 l0,86 l22,-20 l16,36 l18,-8 l-16,-34 l30,-2 Z" fill="#342b27" stroke="#ffffff" stroke-width="6" stroke-linejoin="round"/></g>'
    ty = osc(t, 20.0, 20.5, 5, 20)
    return top_down(o + big_hand(330, 1560 + ty, 165, 4.6, -120, 700, 1) + big_hand(760 + .25 * cx, 1590 - ty + .12 * cy + 8 * press, 195, 4.6, 120, 700, -1), .12)


def s_shoulder(t):
    """From behind and above her: she copies the gym post into her own list. The phone stands against the laptop."""
    w = kf(t, (21.4, .1), (21.8, .5), (22.15, .5), (22.5, 1))
    o = f'<ellipse cx="260" cy="420" rx="330" ry="260" fill="url(#lamp)" opacity=".45"/><path d="M40,180 H470 L500,520 H10 Z" fill="#2a2f3a"/><path d="M62,200 H450 L474,498 H38 Z" fill="#fffaf3"/><rect x="84" y="226" width="340" height="120" rx="10" fill="#8ba987"/><rect x="84" y="376" width="240" height="22" rx="11" fill="#d9c9b2"/><rect x="84" y="420" width="130" height="44" rx="22" fill="#e0552b"/><path d="M10,520 H500 L520,690 H-10 Z" fill="#4a5264"/>'
    o += f'<g transform="translate(610,130) rotate(7) scale(.42)"><rect x="0" y="0" width="708" height="1190" rx="74" fill="#2a2f3a"/><clipPath id="osp"><rect x="22" y="22" width="664" height="1146" rx="56"/></clipPath><g clip-path="url(#osp)"><g transform="translate(-206,-150)">{post("gym", t)}</g></g></g>'
    o += mug_top(1000, 560, t, .3, 1.2) + f'<g transform="translate(330,640) scale(.62)">{notebook_big(t, 2, x=0, y=0, rot=0, last=w)}</g>'
    tx, ty = 480 + 215 * w + osc(t, 21.4, 22.5, 7, 4), 850 + osc(t, 21.4, 22.5, 9, 5)
    glance = kf(t, (21.75, 0), (21.95, 1), (22.15, 1), (22.35, 0))      # looks over at the phone, then back
    pen = f'<g transform="translate({tx},{ty}) rotate(150) scale(.8)"><path d="M0,0 L-12,-38 L12,-38 Z" fill="#e8d2b0"/><rect x="-12" y="-260" width="24" height="224" rx="6" fill="#e6b75a"/></g>'
    sh, hair = LENA["shirt"], LENA["hair"]
    o += pen + _taper((850, 1420), (tx + 88, ty + 190), 250, 120, _shade(sh, -.05)) + _hand(tx + 70, ty + 110, 3.6, LENA["skin"], 164, -1)
    o += _taper((210, 1500), (300, 1210), 250, 120, _shade(sh, -.05)) + _hand(318, 1130, 3.6, LENA["skin"], 190, 1)
    o += f'<path d="M90,2000 C80,1640 190,1500 390,1470 H690 C890,1500 1000,1640 990,2000 Z" fill="{sh}"/><path d="M430,1480 Q540,1530 650,1480 L640,1400 H440 Z" fill="{_shade(LENA["skin"], -.06)}"/>'
    o += f'<g transform="translate({26 * glance:.1f},{-10 * glance:.1f}) rotate({7 * glance:.2f} 540 1420)">' + f'<ellipse cx="540" cy="1290" rx="178" ry="190" fill="{hair}"/><circle cx="540" cy="1190" r="92" fill="{_shade(hair, .10)}"/><path d="M476,1180 Q540,1120 604,1180 M486,1216 Q540,1170 594,1216" stroke="{_shade(hair, .22)}" stroke-width="7" fill="none" stroke-linecap="round"/><ellipse cx="362" cy="1320" rx="22" ry="38" fill="{LENA["skin"]}"/><ellipse cx="718" cy="1320" rx="22" ry="38" fill="{LENA["skin"]}"/>' + '</g>'
    return top_down(o, .08)


def write(t, *spans):
    """How much of the current line is written: spans of (start, end) per line -> (line index, share)."""
    for i, (a, b) in enumerate(spans):
        if t < b or i == len(spans) - 1:
            return i, min(1.0, max(0.0, (t - a) / (b - a)))


def s_nobody_asked(t):
    """The list grows, and next to it her silent phone."""
    i, k = write(t, (22.55, 23.2), (23.4, 24.05))
    yy = 40 + 250 + 230 + 112 * (2 + i)
    n = len(TASKS[2 + i])
    x = 178 + 33 * n * k + osc(t, 22.5, 24.2, 8, 5)
    if i == 1 and t < 23.4:
        q = ease((t - 23.2) / .2)
        x, yy = 178 + 33 * len(TASKS[2]) * (1 - q), yy - 112 * (1 - q)
    lit = ramp(t, 22.6, 22.75) * (1 - ramp(t, 23.95, 24.15))
    return top_down(f'<g transform="translate(-110,40)">{notebook_big(t, 3 + i, last=k)}</g>' + lock(800, 330, 250, "2:15", ("No new", "messages"), 6, lit) + pen_hand(x + 4, yy + 4 - .05 * (x - 540) + osc(t, 22.5, 24.2, 6, 6)), .10)


def lid(t, top, expr, coolk=.16, eve=.45, warm=0.0, hands=True, **kw) -> str:
    """Table level, the laptop between her and us. `top` = height of the lid edge: lowering the lid uncovers her."""
    x, y, s = 540, 800, 2.1
    b = cam(room(t, eve) + couch(), 2.5, 540, 960) + rig(LENA, x, y, s, t, expr=expr, seed="lena", light=-1, pose="down", rest="down", **kw)
    b += '<rect x="-100" y="1250" width="1300" height="1000" fill="#b07c50"/><rect x="-100" y="1250" width="1300" height="14" fill="#c4915f"/>' + "".join(f'<path d="M-60,{q} q360,16 700,0 t560,0" stroke="#946339" stroke-width="5" fill="none" opacity=".35"/>' for q in (1420, 1600, 1780))
    glow = max(0.0, (1200 - top) / 700)
    b += f'<ellipse cx="540" cy="{top + 60}" rx="520" ry="300" fill="url(#lamp)" opacity="{.45 * glow:.2f}"/>'
    b += "".join(_taper((540 + d * 232, 900), (540 + d * 262, max(top + 10, 980)), 124, 96, _shade(LENA["shirt"], -.06)) + _taper((540 + d * 262, max(top + 10, 980)), (540 + d * 214, top - 14), 96, 70, _shade(LENA["shirt"], -.06)) for d in (-1, 1)) if hands else ""
    b += f'<rect x="60" y="1292" width="960" height="44" rx="18" fill="#2a2f3a"/><path d="M110,1300 L{128 - (top - 500) * .03:.0f},{top + 22} Q{130 - (top - 500) * .03:.0f},{top} 156,{top} H924 Q{950 + (top - 500) * .03:.0f},{top} {952 + (top - 500) * .03:.0f},{top + 22} L970,1300 Z" fill="#4a5264"/><rect x="150" y="{top}" width="780" height="9" rx="4" fill="#7a8296"/>' + (f'<circle cx="540" cy="{(top + 1300) / 2:.0f}" r="{min(34, (1300 - top) / 6):.0f}" fill="#7a8296"/>' if top < 1200 else "")
    if hands:
        b += "".join(f'<g transform="translate({540 + d * 206},{top})">' + _taper((0, -26), (-d * 6, 8), 92, 84, LENA["skin"]) + "".join(f'<rect x="{-46 + 24 * i}" y="-6" width="21" height="{54 - 6 * abs(i - 1)}" rx="10" fill="{_shade(LENA["skin"], -.03 * (i % 2))}"/>' for i in range(4)) + "</g>" for d in (-1, 1))
    return finish(b, coolk, warm)


def s_almost(t):
    """The lid comes down and uncovers her ... halfway it stops."""
    top = kf(t, (24.45, 610), (25.35, 925), (25.6, 912), (26.0, 936), (26.35, 922), (26.9, 868)) + osc(t, 25.4, 26.3, 3.2, 3)
    return lid(t, top, [(0, "tired"), (25.4, "worried")], look=[(0, 0), (24.6, -.2), (25.7, .15)], gaze_y=[(0, .8), (24.6, .2), (25.7, 1.0)], tilt=[(0, 0), (25.6, 6)], lean=1, head_dy=kf(t, (25.4, 0), (26.0, 10)))


def s_suggest(t):
    """What stops her: one more thing she could be doing. The lid opens again."""
    q_ = kf(t, (26.9, .52), (27.6, .52), (28.25, .84))                       # the lid opens again
    ty = 1189 - 1210 * q_
    click = max(0, 1 - abs(t - 27.62) / .1)
    o = '<rect x="-60" y="1130" width="1200" height="900" fill="#4a5264"/>' + "".join(f'<rect x="{-20 + c * 112 + (q % 2) * 26}" y="{1220 + q * 104}" width="96" height="86" rx="14" fill="#6b7488"/>' for q in range(7) for c in range(-1, 11))
    scr = '<rect x="80" y="180" width="920" height="1000" fill="#fffaf3"/>' + txt(130, 300, "You're in!", 84, INK, 900, "start") + txt(130, 400, "You might also like", 54, "#7a6a5c", 800, "start")
    for i, (a, c) in enumerate((("Public speaking", "#c96f65"), ("Up at 5 a.m.", "#e6b75a"), ("Speed reading", "#4f86a8"))):
        y = 450 + 230 * i
        scr += f'<rect x="120" y="{y}" width="840" height="200" rx="24" fill="{"#f6d88f" if i == 1 and t > 27.35 else "#f0e6d8"}"/><rect x="150" y="{y + 30}" width="180" height="140" rx="16" fill="{c}"/><path d="M222,{y + 74} l44,26 l-44,26 Z" fill="#fffaf3"/>' + txt(370, y + 122, a, 62, INK, 900, "start")
    scr += f'<path transform="translate({kf(t, (26.95, 60), (27.35, 0)):.1f},{kf(t, (26.95, -330), (27.35, 0)) + 8 * click:.1f})" d="M800,790 l0,86 l22,-20 l16,36 l18,-8 l-16,-34 l30,-2 Z" fill="#342b27" stroke="#ffffff" stroke-width="6" stroke-linejoin="round"/>'
    o += f'<g transform="translate(0,{ty:.1f}) scale(1,{q_:.4f})"><rect x="50" y="140" width="980" height="1070" rx="36" fill="#2a2f3a"/>{scr}<rect x="80" y="180" width="920" height="420" fill="url(#lidsh)"/></g><defs><linearGradient id="lidsh" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a2f3a" stop-opacity=".34"/><stop offset="1" stop-color="#2a2f3a" stop-opacity="0"/></linearGradient></defs>'
    k = "".join(_taper((540 + d * 640, 1960), (540 + d * 520, ty + 140 * q_ + 328), 300, 150, LENA["shirt"]) + _taper((540 + d * 516, ty + 140 * q_ + 298), (540 + d * 498, ty + 140 * q_ + 168), 118, 108, LENA["skin"])
                + "".join(f'<rect x="{540 + d * 470 - 44}" y="{ty + 140 * q_ + 84 + 34 * q:.1f}" width="88" height="30" rx="15" fill="{_shade(LENA["skin"], -.03 * (q % 2))}"/>' for q in range(4)) for d in (-1, 1))
    return top_down(o + k, .14)


def s_cold(t):
    k = ramp(t, 28.4, 29.4)
    go = kf(t, (28.75, 0), (29.25, 1), (29.4, 1), (29.95, 0))
    hx, hy = 870 + 420 * (1 - go), 1330 + 700 * (1 - go)
    got = t > 29.3
    pen = f'<g transform="translate({hx - 70 if got else 800:.1f},{hy - 75 if got else 1255:.1f}) rotate(64)"><rect x="-150" y="-9" width="300" height="18" rx="6" fill="#e6b75a"/></g>'
    b = cam(room(t, .5) + couch(), 2.3, 470, 900) + '<rect x="-100" y="900" width="1300" height="1200" fill="#b07c50"/><rect x="-100" y="900" width="1300" height="14" fill="#c4915f"/>'
    b += "".join(f'<path d="M-60,{y} q360,16 700,0 t560,0" stroke="#946339" stroke-width="5" fill="none" opacity=".35"/>' for y in (1010, 1230, 1500, 1720))
    b += f'<path d="M{-300 + 260 * k:.0f},1330 L{760 + 260 * k:.0f},960 H{1040 + 260 * k:.0f} L{120 + 260 * k:.0f},1330 Z" fill="#fff0cc" opacity=".22"/>' + laptop_flat(900, 1010, 2.3, 1) + book_flat(810, 1180, 1.9, 7)
    return finish(b + mug(330, 1190, t, .5 * (1 - k), 4.3) + '<path d="M170,846 q160,30 320,0" stroke="#7a5240" stroke-width="7" fill="none" opacity=".7"/>' + pen + big_hand(hx, hy, 168, 4.4, 230, 700), .20)


def s_clock(t):
    """Her point of view: the wall opposite the couch. Four hours are gone."""
    b = defs() + f'<rect width="{W}" height="{H}" fill="{P["wall"]}"/><rect y="1500" width="{W}" height="420" fill="{P["wainscot"]}"/><rect y="1492" width="{W}" height="16" fill="{P["trim"]}"/>'
    b += f'<g transform="translate({16 * (t - 30):.1f},{-6 * (t - 30):.1f})"><path d="M60,420 L820,250 V1130 L60,1330 Z" fill="#ffc27a" opacity=".45"/><path d="M430,336 L452,331 V1228 L430,1234 Z M60,850 L820,672 V694 L60,872 Z" fill="#f0d9b8"/></g>' + f'<circle cx="556" cy="716" r="262" fill="{INK}" opacity=".16"/>' + clock(540, 700, 240, 4 + (49 + kf(t, (30.62, 0), (30.74, 1.15), (30.84, 1))) / 60)
    return finish(cam(b + plant(960, 1510, t, 2.4), kf(t, (30, 1.0), (31.4, 1.05)), 540, 700), .14)


def s_slump(t):
    """Table level: her cheek on her arm, and the pen still writes."""
    d = kf(t, (31.3, 0), (32.1, 1))
    x, y, s = 400, 1010 - 70 * (1 - d), 1.9
    b = cam(room(t, .6) + couch(), 2.5, 560, 1010, dy=-120) + rig(LENA, x, y, s, t, expr=dict(brow_in=3, brow_out=-2, eye=kf(t, (32.0, .6), (32.3, .15), (32.5, .15), (32.8, .42)), smile=-.25, open=0), seed="lena", light=-1, pose="down", rest="down", tilt=12 + 22 * d, lean=3 + 7 * d, gaze_y=1.0, look=.5, head_dy=26 * d)
    b += '<rect x="-100" y="1040" width="1300" height="1000" fill="#b07c50"/><rect x="-100" y="1040" width="1300" height="14" fill="#c4915f"/>' + "".join(f'<path d="M-60,{q} q360,16 700,0 t560,0" stroke="#946339" stroke-width="5" fill="none" opacity=".35"/>' for q in (1300, 1560, 1760))
    w = kf(t, (31.5, .1), (32.2, .55), (32.45, .55), (33.0, 1))
    b += _taper((180, 1130), (600, 1070), 150, 104, _shade(LENA["shirt"], -.06)) + _hand(650, 1064, 3.0, LENA["skin"], -96, 1)
    b += '<path d="M520,1150 H1010 L1120,1360 H500 Z" fill="#4f86a8"/><path d="M534,1156 H1000 L1100,1346 H516 Z" fill="#fffaf3"/>' + "".join(f'<path d="M{556 - 4 * i},{1186 + 25 * i} h{190 + 40 * (i * 7 % 3)}" stroke="{INK}" stroke-width="7" stroke-linecap="round" opacity=".75"/>' for i in range(5)) + f'<path d="M536,1311 h{270 * w:.0f}" stroke="{INK}" stroke-width="7" stroke-linecap="round" opacity=".75"/>'
    px, dy = 540 + 270 * w + osc(t, 31.4, 33, 7, 4), osc(t, 31.4, 33, 9, 4)
    b += f'<g transform="translate({px:.1f},{1306 + dy:.1f}) rotate(28)"><path d="M0,0 L-9,-28 L9,-28 Z" fill="#e8d2b0"/><rect x="-9" y="-190" width="18" height="164" rx="5" fill="#e6b75a"/></g>' + _taper((1190, 1130), (px + 130, 1210 + dy), 170, 110, _shade(LENA["shirt"], -.03)) + _hand(px + 80, 1230 + dy, 3.0, LENA["skin"], 74, 1)
    return finish(b, .20)


def s_score(t):
    """Even rest becomes a task; and she gives the day a mark."""
    k = ramp(t, 32.95, 33.55)
    sc = max(0.0, (t - 33.75) / .6) if t > 33.75 else 0.0
    if t < 33.55:
        px, py = 280 + 27 * len(TASKS[6]) * k, 1152
    elif t < 33.75:
        q = ease((t - 33.55) / .2)
        px, py = 280 + 27 * len(TASKS[6]) + (620 - 280 - 27 * len(TASKS[6])) * q, 1152 + 150 * q
    elif sc < .6:
        px, py = 620 + 200 * sc / .6, 1290
    else:
        q = min(1, max(0, (sc - .65) / .35))
        px, py = 600 + 220 * q, 1326
    away = kf(t, (34.4, 0), (34.6, 1)) * 60
    return top_down(cam(notebook_big(t, 7, last=k, score=min(1, sc)) + pen_hand(px + osc(t, 32.9, 34.4, 8, 4) + away, py + osc(t, 32.9, 34.4, 7, 5) + away, 3.0), kf(t, (33, 1.38), (34.5, 1.46)), 640, 1290, dy=-330), .18)


def s_window(t):
    """From outside: she is up, but not free. She looks back at the table. Nobody else in the flat."""
    brick = "#b9826a"
    b = defs() + f'<rect width="{W}" height="{H}" fill="{brick}"/>' + "".join(f'<path d="M0,{y} H{W}" stroke="#a5705a" stroke-width="5" opacity=".6"/>' + "".join(f'<path d="M{x + (70 if (y // 90) % 2 else 0)},{y} v90" stroke="#a5705a" stroke-width="5" opacity=".6"/>' for x in range(-20, 1100, 140)) for y in range(0, 1920, 90))
    x0, y0, w, h = 150, 210, 780, 1090
    room_ = f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="#e9d3b4"/><rect x="{x0}" y="960" width="{w}" height="400" fill="{P["floor"]}"/>' + clock(330, 420, 62, 4.95) + f'<rect x="600" y="330" width="240" height="640" rx="8" fill="#cdb69d"/><rect x="628" y="364" width="184" height="260" rx="6" fill="#d9c3ab"/><rect x="628" y="660" width="184" height="270" rx="6" fill="#d9c3ab"/><circle cx="822" cy="660" r="11" fill="{P["wood_dark"]}"/>'
    room_ += f'<g transform="translate(-60,0)"><ellipse cx="760" cy="960" rx="210" ry="130" fill="url(#lamp)" opacity=".8"/>' + f'<path d="M600,1040 H960 V1078 H584 Z" fill="#a8744a"/><rect x="630" y="1078" width="20" height="150" fill="{P["wood_dark"]}"/><path d="M752,1036 L764,930 H900 L912,1036 Z" fill="#2a2f3a"/><path d="M766,1026 L776,942 H888 L898,1026 Z" fill="#fff1d0"/>' + book_flat(672, 1052, .52, 7) + '</g>'
    room_ += lena(430 + kf(t, (35.7, -8), (36.5, 8)), 800 + kf(t, (37.0, 0), (37.5, 9)), 1.42, t, [(0, "tired"), (35.9, "worried")], pose=hands(kf(t, (34.4, -60), (35.3, -26)), 140, kf(t, (34.4, 60), (35.3, 26)), kf(t, (34.4, 140), (35.3, 128), (36.6, 128), (37.1, 118))), look=[(0, -.2), (35.75, .95), (37.35, .1)], gaze_y=[(0, -.1), (35.75, .55), (37.35, .5)], tilt=[(0, -2), (35.8, 5), (37.4, -3)], lean=kf(t, (35.7, -2), (36.4, 2)), head_dy=kf(t, (37.0, 0), (37.5, 8)))
    room_ += f'<path d="M{x0},{y0} h100 q-14,500 10,1090 h-110 Z" fill="#f0d9b8"/><path d="M{x0 + w},{y0} h-84 q12,500 -10,1090 h94 Z" fill="#f0d9b8"/>'
    b += f'<clipPath id="wi"><rect x="{x0}" y="{y0}" width="{w}" height="{h}"/></clipPath><rect x="{x0 - 34}" y="{y0 - 34}" width="{w + 68}" height="{h + 68}" rx="8" fill="{P["wood_dark"]}"/><g clip-path="url(#wi)">{room_}<path d="M{x0},{y0 + 760} L{x0 + 560},{y0} H{x0 + 700} L{x0},{y0 + 960} Z M{x0 + 330},{y0 + h} L{x0 + w},{y0 + 440} V{y0 + 520} L{x0 + 390},{y0 + h} Z" fill="#ffffff" opacity=".10"/></g>'
    b += f'<rect x="{x0}" y="{y0 + 300}" width="{w}" height="18" fill="{P["wood"]}"/><rect x="{x0 - 70}" y="{y0 + h + 30}" width="{w + 140}" height="44" rx="8" fill="#e9d7bf"/>'
    return finish(cam(b, kf(t, (34.5, 1.0), (38.4, 1.12)), 540, 740), .16)


def s_buzz(t):
    j = 6 * math.sin(t * 95) * (1.0 if 39.3 < t < 39.62 or 39.8 < t < 40.12 else 0)
    lit = ramp(t, 39.28, 39.36)
    up = kf(t, (41.55, 0), (42.3, 1))
    hk = kf(t, (40.95, 0), (41.45, 1))
    o = '<g transform="rotate(8 100 1000)">' + notebook_big(t, 7, x=-240, y=330, rot=0, score=1) + '</g>'
    o += f'<circle cx="740" cy="650" r="620" fill="url(#lamp)" opacity="{.6 * lit:.2f}"/><g transform="translate({j - 180 * up:.1f},{j * .4 + 40 * up:.1f}) rotate({7 * (1 - up) + j * .1:.2f} 740 680) translate(740,680) scale({1 + .75 * up:.3f}) translate(-740,-680)"><rect x="560" y="340" width="360" height="680" rx="54" fill="#2a2f3a"/><rect x="578" y="358" width="324" height="644" rx="40" fill="#cfdadd"/><clipPath id="bz"><rect x="600" y="470" width="280" height="300" rx="20"/></clipPath><g clip-path="url(#bz)">{gym(460, 380)}{small(JESS, 740, 670, .46, 1.9, "happy", pose="arms_up", held=dumbbells)}</g>' + txt(740, 440, "Jess", 62) + f'<rect x="600" y="800" width="280" height="80" rx="30" fill="#fffaf3"/><rect x="630" y="832" width="180" height="16" rx="8" fill="#b9ab98"/><rect x="578" y="358" width="324" height="644" rx="40" fill="#3a4252" opacity="{1 - lit:.2f}"/></g>'
    return top_down("<g transform=\"translate(0,-150)\">" + o + (big_hand(880 + 120 * (1 - hk) + 60 * up, 1010 + 900 * (1 - hk) + 330 * up, 166, 5.0 + 1.4 * up, 220, 820) if hk > 0 else "") + "</g>", .14)


def bubble_row(y, s, mine, k=1.0) -> str:
    w = len(s) * 28 + 76
    x = 862 - w if mine else 258
    return scaled(f'<rect x="{x}" y="{y}" width="{w}" height="116" rx="50" fill="{"#8271b5" if mine else "#e9d7bf"}"/>' + txt(x + w / 2, y + 75, s, 54, "#ffffff" if mine else INK, 800), 862 if mine else 258, y + 100, k)


T_SEND = 47.4                           # the reply leaves while "Nothing." is being said
DRAFT = "Working on some"


def draft_at(t) -> str:
    """What stands in the text field: a better-sounding answer, deleted; then the true one."""
    if t < 45.7:
        return DRAFT[:round(len(DRAFT) * ramp(t, 45.02, 45.62))]
    if t < 46.4:
        return DRAFT[:round(len(DRAFT) * (1 - ramp(t, 45.88, 46.28)))]
    return "Nothing."


def chat(t) -> str:
    o = f'<rect x="228" y="172" width="664" height="170" fill="#f0e2cf"/><circle cx="312" cy="276" r="40" fill="{JESS["shirt"]}"/><circle cx="312" cy="268" r="20" fill="{JESS["skin"]}"/>' + txt(376, 296, "Jess", 58, INK, 900, "start")
    o += bubble_row(420, "What are you up to?", False, min(1, kf(t, (42.44, 0), (42.62, 1.05), (42.72, 1)))) + (bubble_row(580, "Nothing.", True, kf(t, (T_SEND, .2), (T_SEND + .16, 1.05), (T_SEND + .26, 1))) if t > T_SEND else "")
    if t > 48.2:                                                               # Jess is typing
        o += scaled('<rect x="258" y="740" width="170" height="104" rx="50" fill="#e9d7bf"/>' + "".join(f'<circle cx="{304 + 39 * i}" cy="{792 - 9 * max(0, math.sin(t * 9 - i * .9)):.1f}" r="11" fill="#8a7a6a"/>' for i in range(3)), 258, 844, ramp(t, 48.2, 48.35))
    o += '<rect x="228" y="900" width="664" height="430" fill="#e9dfd2"/>' + "".join(f'<rect x="{250 + c * 64 + (24 if q % 2 else 0)}" y="{1034 + q * 72}" width="54" height="58" rx="10" fill="#fffaf3"/>' for q in range(4) for c in range(10 - q % 2))
    o += '<rect x="250" y="916" width="532" height="92" rx="46" fill="#fffaf3"/>' + scaled('<circle cx="838" cy="962" r="42" fill="#8271b5"/><path d="M820,980 L838,940 L856,980 L838,970 Z" fill="#ffffff"/>', 838, 962, 1 - .15 * max(0, 1 - abs(t - T_SEND) / .1))
    d = draft_at(t) if 45 < t < T_SEND else ""
    o += txt(284, 980, d, 48, INK, 800, "start") if d else ""
    if (t * 1.7) % 1 < .6 or 45 < t < 46.3:
        o += f'<rect x="{288 + (text_w(d, 48) if d else 0):.0f}" y="934" width="5" height="56" fill="#e0552b"/>'
    return o


def s_chat(t):
    """The three phone moments: the question, the deleted answer, the true one."""
    if t < 44:
        th = (kf(t, (42.3, 300), (43.0, 300), (43.5, 470)), kf(t, (42.3, 1180), (43.0, 1180), (43.5, 1110)))
    elif t < 46.5:
        q = osc(t, 45.0, 45.65, 7, 1)
        th = (560 + 90 * math.sin(t * 13) * (1 if t < 45.62 else 0), 1110 + 18 * q) if t < 45.68 else (kf(t, (45.68, 560), (45.86, 790), (46.3, 790)), kf(t, (45.68, 1110), (45.86, 1220)) + osc(t, 45.86, 46.28, 9, 8))
    else:
        th = (kf(t, (46.9, 740), (47.36, 826), (47.6, 826), (48.1, 320)), kf(t, (46.9, 1130), (47.36, 1010), (47.6, 1030), (48.1, 1235)))
    return handset(chat(t), t, thumb=th, steam=0, coolk=.08 - .04 * ramp(t, 47, 48))


def standing(t, x, expr, k, cx, cy, eve=.72, coolk=0.0, warm=0.0, phone=True, dy=0.0, pose="phone_r", it=None, extra="", **kw) -> str:
    """On her feet between the couch and the table."""
    y, s = 716, .80
    b = room(t, eve) + couch() + couch_arms() + lena(x, y, s, t, expr, full=True, pose=pose, rest="down", held=cell() if phone else None, **kw) + extra + table(it if it is not None else items(t, 0, phone=False, lap=1, lines=7))
    return finish(cam(b, k, cx, cy, dy=dy), coolk, warm)


def s_look_list(t):
    neck = kf(t, (43.75, 0), (44.35, 1))
    p = arm_swing((-104, 262), (-72, -64), neck, 30, 126 + 14 * neck)
    return standing(t, 400 + kf(t, (43.6, -10), (44.5, 6)), [(0, "calm"), (43.9, "thinking")], kf(t, (43.6, 1.38), (45, 1.46)), 500, 1000, coolk=.10, pose=p, look=[(0, .1), (43.8, .4)], gaze_y=1.0, tilt=[(0, 0), (43.9, 8)], lean=kf(t, (43.7, 0), (44.5, 3)))


def s_hesitate(t):
    """The real answer is hard to send: eyes off the phone, lips pressed, a small breath."""
    e = [(0, "thinking"), (46.35, dict(brow_in=6, brow_out=0, eye=.85, smile=-.15, open=0))]
    b = kf(t, (46.35, 0), (46.65, -7), (47.0, 3))
    return standing(t, 400, e, kf(t, (46.3, 2.95), (47, 3.08)), 420, 700, coolk=.05, dy=150, pose=hands(-104, 262, 30, 126 + b), look=[(0, .1), (46.35, .6)], gaze_y=[(0, 1.0), (46.35, .3)], tilt=[(0, 0), (46.4, -5)], head_dy=b)


def s_jess(t):
    """The same gym as in her post, seen after the photo."""
    b = gym(0, 330) + '<rect x="230" y="1130" width="640" height="60" rx="26" fill="#3a3f4f"/><rect x="300" y="1190" width="34" height="210" fill="#4a5264"/><rect x="770" y="1190" width="34" height="210" fill="#4a5264"/>'
    b += dumbbells([(300, 1452), (830, 1462)], 1.0)
    x, y, s = 550, 830 + kf(t, (50.6, 0), (51.1, 12)), 1.0
    wipe = kf(t, (48.9, 1), (49.3, 1), (49.8, 0))
    p = arm_swing((-58, 138), (-54 + osc(t, 48.9, 49.35, 2.4, 10), -136), wipe, 30, 126 + 10 * wipe)
    towel = f'<path d="M{x - 92},{y + 20} q92,54 184,0 l14,150 q-24,10 -44,2 l-10,-96 q-54,22 -106,0 l-10,96 q-20,8 -44,-2 Z" fill="#fffaf3"/>'
    sweat = f'<path d="M{x + 74},{y - 150 + 46 * ((t - 48.9) % 1.6) / 1.6:.1f} q14,22 0,32 q-14,-10 0,-32 Z" fill="#9fd0ea" opacity="{min(1, 2 - 2 * ((t - 48.9) % 1.6) / 1.6):.2f}"/>'
    def held(h, q):
        return towel + cell(1, JESS["skin"])(h, q)
    b += rig(JESS, x, y, s, t, expr=[(0, "tired"), (49.9, "happy"), (50.75, "tired"), (51.2, "happy")], light=1, sit=True, pose=p, held=held, gaze_y=[(0, .5), (49.5, .85)], tilt=[(0, -4), (49.8, 6), (50.9, 9)], head_dy=kf(t, (48.9, 0), (50.2, 4), (50.7, 0), (51.1, 14)), lean=[(0, 1), (50.6, -3)],
             talk=(seg(11)[0], seg(11)[1]), words=WORDS, seed="jess") + sweat
    return finish(cam(b, kf(t, (48.9, 1.24), (51.9, 1.32)), 550, 900, dy=60))


def seg(i):
    return SEGS[i]["start"], SEGS[i]["end"]


def s_see_couch(t):
    """She lowers the phone and sees what Jess would give anything for: an empty couch in the sun."""
    on = kf(t, (52.2, .4), (53.2, 1))
    sun = f'<path d="M470,930 L800,890 L860,1180 H560 Z" fill="#ffe7a0" opacity="{.36 * on:.2f}"/>'
    y, s, x = 716 + kf(t, (52.5, 0), (53.1, 5)), .80, 262
    k = kf(t, (51.95, 0), (52.55, 1))
    e = [(0, "calm"), (51.9, "happy"), (52.5, dict(brow_in=3, brow_out=2, eye=.95, smile=.5, open=0))]
    b = room(t, .85) + couch() + sun + couch_arms() + lena(x, y, s, t, e, full=True, pose=hands(-104, 262, 30 + 76 * k, 126 + 138 * k), held=cell(1 - k), look=[(0, .1), (52.35, .9)], gaze_y=[(0, .9), (52.35, .45)], tilt=[(0, 0), (52.4, 6)], lean=kf(t, (52.4, 0), (53.2, 2))) + table(items(t, 0, phone=False, lap=1, lines=7))
    return finish(cam(b, kf(t, (51.9, 1.1), (53.3, 1.18)), 540, 960), warm=.14)


def s_close(t):
    """Six tasks still open. The pencil stops above them, is laid down, and the cover closes."""
    o = notebook_big(t, 7, x=150, y=330, rot=0, score=1)
    lay = kf(t, (53.45, 0), (53.8, 1))
    c = kf(t, (53.9, 0), (54.42, 1))
    yb = 316 + 1156 * c
    lift = 60 * math.sin(math.pi * c)                                        # the cover comes over in a small arc
    if c > 0:
        o += f'<rect x="132" y="{yb:.0f}" width="816" height="{max(0, 40 * (1 - c)):.0f}" fill="{INK}" opacity=".14"/><path d="M132,316 H948 L{948 + lift * .5:.1f},{yb:.1f} Q540,{yb + 10 + lift * .3:.1f} {132 - lift * .5:.1f},{yb:.1f} Z" fill="{mix("#6f9fbd", "#4f86a8", c)}"/>'
        if c > .55:
            o += f'<g opacity="{(c - .55) / .45:.2f}"><rect x="132" y="316" width="58" height="{yb - 316:.0f}" fill="#3d6c8a"/></g>'
    px, py = 640 + 370 * lay, 860 + 260 * lay
    pen = f'<g transform="translate({px:.1f},{py:.1f}) rotate({143 - 33 * lay:.1f})"><path d="M0,0 L-12,-38 L12,-38 Z" fill="#e8d2b0"/><rect x="-12" y="-300" width="24" height="264" rx="6" fill="#e6b75a"/></g>'
    if t < 53.85:
        hx, hy = px + 120 - 20 * lay, py + 150
    else:
        g = kf(t, (53.85, 0), (53.98, 1))
        hx, hy = 1110 + (640 - 1110) * g, 1270 + (yb + 60 - 1270) * g if g < 1 else yb + 50
    return top_down('<g transform="translate(0,-150)">' + o + pen + big_hand(hx, hy, 165, 5.0, 200, 1000) + "</g>", warm=.12)


def s_lid_closed(t):
    """Same frame as shot 13; this time the lid goes all the way down."""
    top = kf(t, (54.5, 800), (55.05, 1240))
    return lid(t, top, [(0, "calm"), (54.95, dict(brow_in=2, brow_out=1, eye=.75, smile=.55, open=0))], 0, .85, .16, look=[(0, 0), (55.1, -.1)], gaze_y=[(0, .9), (55.1, .3)], tilt=[(0, 0), (55.0, 4)], head_dy=kf(t, (55.0, -3), (55.4, 6)))


def s_pour(t):
    """The same mug, fresh coffee."""
    b = defs() + f'<rect width="{W}" height="{H}" fill="#eadbc4"/>' + "".join(f'<path d="M0,{y} H{W}" stroke="#d9c3ab" stroke-width="5"/>' for y in range(100, 1100, 150)) + "".join(f'<path d="M{x + (75 if j % 2 else 0)},{100 + 150 * j} v150" stroke="#d9c3ab" stroke-width="5"/>' for j in range(6) for x in range(0, 1150, 150))
    b += '<path d="M0,250 L620,60 V760 L0,980 Z" fill="#ffc27a" opacity=".28"/><rect y="1040" width="1080" height="900" fill="#96745a"/><rect y="1040" width="1080" height="20" fill="#b08a6c"/>'
    on, off = ramp(t, 55.55, 55.72), ramp(t, 56.55, 56.7)
    y0, y1 = 408 + 540 * off, 408 + 522 * on
    if on > 0 and off < 1:
        w = 1 + .12 * math.sin(t * 40)
        b += f'<clipPath id="strm"><rect x="300" y="{y0:.0f}" width="400" height="{max(0, y1 - y0):.0f}"/></clipPath><path clip-path="url(#strm)" d="M448,408 C484,520 474,740 476,930 H{476 + 28 * w:.1f} C506,740 512,520 474,398 Z" fill="#5c3a2a"/>'
    b += mug(490, 1230, t, .25 + .75 * ramp(t, 55.8, 56.6), 3.6)
    rot = kf(t, (55.4, -20), (55.62, -32), (56.45, -32), (56.8, -6))
    b += f'<g transform="translate(0,{kf(t, (56.45, 0), (57, -70)):.1f}) rotate({rot:.1f} 760 420)"><path d="M560,300 L500,250 L600,250 Z" fill="#e8f1f4"/><path d="M590,240 H920 L960,620 Q960,660 920,660 H600 Q560,660 560,620 Z" fill="#dce8ec"/><path d="M572,{430 + 60 * ramp(t, 55.6, 56.6):.0f} H944 L960,620 Q960,660 920,660 H600 Q560,660 560,620 Z" fill="#5c3a2a"/><rect x="580" y="214" width="350" height="44" rx="14" fill="#2a2f3a"/><path d="M940,290 q130,0 130,130 q0,130 -112,130" stroke="#2a2f3a" stroke-width="40" fill="none"/>'
    b += _taper((1300, 470), (1110, 400), 190, 130, LENA["shirt"]) + _taper((1090, 392), (1040, 360), 112, 100, LENA["skin"]) + "</g>"
    return finish(cam(b, kf(t, (55.4, 1.0), (57, 1.05)), 500, 1000), warm=.14)


def s_sink(t):
    """Back on the couch: she blows on it, and drinks it, hot."""
    l = kf(t, (57.0, 20), (57.35, 72), (57.85, 72), (58.2, 118), (58.95, 118), (59.5, 10))
    return on_couch(t, [(0, CONTENT), (57.3, BLOW), (57.95, SIP), (59.0, CLOSED)], items(t, mugon=False, down=True), pose=two(l), held=cup(t, -9 * max(0, l - 72) / 46, 1 - min(1, l / 100)), look=0, tilt=[(0, 0), (59.1, 5)], head_dy=16 * max(0, l - 40) / 78 + kf(t, (59.1, 0), (59.6, 8)),
                    k=kf(t, (57, 1.86), (59.6, 1.95)), cx=560, cy=1000, dy=-30, eve=.9, warm=.20)


def s_wide_evening(t):
    """The frame of shot 1. Another post lights the phone; she glances, and lets it go dark by itself."""
    lit = ramp(t, 60.7, 60.85) * (1 - ramp(t, 62.75, 63.2))
    return on_couch(t, CONTENT, items(t, mugon=False, lit=lit), pose=two(kf(t, (59.6, 8), (61.0, 0), (62.6, 0), (63.4, 22))), held=cup(t), look=[(0, -.5), (60.95, -.25), (61.85, -.55)], gaze_y=[(0, 0), (60.95, 1.0), (61.85, -.05)], tilt=[(0, 4), (60.95, 0), (61.9, 5)], head_dy=kf(t, (62, 0), (62.8, 4)),
                    k=kf(t, (59.6, 1.12), (63.7, 1.17)), cx=540, cy=960, eve=1.0, warm=.30)


def s_last(t):
    return on_couch(t, [(0, CONTENT), (64.35, CLOSED)], items(t, mugon=False), pose=two(kf(t, (63.7, 22), (64.8, 4))), held=cup(t), look=[(0, -.5), (64.3, -.1)], tilt=[(0, 4), (64.4, 8)], head_dy=kf(t, (64.2, 0), (65.2, 9)), down=kf(t, (64.2, 0), (65.4, 8)), k=kf(t, (63.7, 2.6), (66.5, 2.76)), cx=560, cy=940, eve=1.0, warm=.32)


# (name, start, end, still time, drawing), on the narration clock (script_v003: the approved longer pauses)
SHOTS = [
    ("01 wide", 0.0, 2.1, 1.7, s_wide_sip), ("02 medium", 2.1, 4.2, 3.6, s_flicker), ("03 close", 4.2, 7.3, 6.0, s_mug), ("04 insert", 7.3, 9.9, 8.8, s_pick),
    ("05 phone", 9.9, 11.3, 10.8, s_feed), ("06 phone", 11.3, 12.7, 12.2, s_feed), ("07 phone", 12.7, 14.7, 13.6, s_feed), ("08 close", 14.7, 18.5, 16.9, s_react),
    ("09 medium", 18.5, 20.1, 19.4, s_open_laptop), ("10 insert", 20.1, 21.3, 20.9, s_course), ("11 shoulder", 21.3, 22.5, 22.4, s_shoulder), ("12 insert", 22.5, 24.2, 23.8, s_nobody_asked),
    ("13 low", 24.2, 26.9, 26.0, s_almost), ("14 insert", 26.9, 28.3, 27.6, s_suggest), ("15 close", 28.3, 30.0, 29.3, s_cold), ("16 her view", 30.0, 31.4, 30.8, s_clock),
    ("17 low", 31.4, 32.9, 32.6, s_slump), ("18 insert", 32.9, 34.6, 34.4, s_score), ("19 outside", 34.6, 38.4, 36.6, s_window), ("20 insert", 38.4, 42.3, 40.2, s_buzz),
    ("21 phone", 42.3, 43.6, 43.2, s_chat), ("22 standing", 43.6, 45.0, 44.6, s_look_list), ("23 phone", 45.0, 46.3, 45.7, s_chat), ("24 close", 46.3, 47.0, 46.8, s_hesitate),
    ("25 phone", 47.0, 48.9, 48.6, s_chat), ("26 medium", 48.9, 51.9, 50.4, s_jess), ("27 wide", 51.9, 53.3, 53.0, s_see_couch), ("28 insert", 53.3, 54.5, 54.15, s_close),
    ("29 low", 54.5, 55.4, 55.2, s_lid_closed), ("30 insert", 55.4, 57.0, 56.2, s_pour), ("31 medium", 57.0, 59.6, 58.5, s_sink), ("32 wide", 59.6, 63.7, 61.4, s_wide_evening), ("33 close", 63.7, 66.6, 65.6, s_last),
]


def film(t) -> str:
    """The whole Short at time t. Scenes overlap in the editor; both sides draw this same picture, so its crossfades are invisible."""
    for _, a, b, _, f in SHOTS:
        if t < b - 1e-4:
            return f(max(t, a))
    return SHOTS[-1][4](t)


def board(out: Path, lo=1, hi=99, cols=3, cw=460) -> Path:
    """Contact sheet of real frames (one still per shot) with shot number, framing and time."""
    import tempfile

    from PIL import Image, ImageDraw, ImageFont

    from modules.illustration_kit import render_svg
    sel = [s for i, s in enumerate(SHOTS, 1) if lo <= i <= hi]
    ch, bar = cw * 16 // 9, 54
    rows = -(-len(sel) // cols)
    sheet = Image.new("RGB", (cols * (cw + 16) + 16, rows * (ch + bar + 16) + 16), "#f5ebdd")
    d, font = ImageDraw.Draw(sheet), ImageFont.truetype(str(ROOT / "assets/fonts/Nunito-900.ttf"), 30)
    with tempfile.TemporaryDirectory() as td:
        def one(k):
            return render_svg(sel[k][4](sel[k][3]), Path(td) / f"{k}.png", W, H)
        with ThreadPoolExecutor(4) as ex:
            files = list(ex.map(one, range(len(sel))))
        for k, f in enumerate(files):
            x, y = 16 + (k % cols) * (cw + 16), 16 + (k // cols) * (ch + bar + 16)
            sheet.paste(Image.open(f).convert("RGB").resize((cw, ch), Image.LANCZOS), (x, y + bar))
            d.text((x + 6, y + 8), f"{sel[k][0]}  {sel[k][1]:.1f}-{sel[k][2]:.1f}s", font=font, fill=INK)
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    return out


def strip(out: Path, t0: float, t1: float, n=24, cols=8, cw=230) -> Path:
    """Frames of film(t) in time order, to check movement."""
    import tempfile

    from PIL import Image, ImageDraw

    from modules.illustration_kit import render_svg
    ts = [t0 + (t1 - t0) * i / (n - 1) for i in range(n)]
    ch = cw * 16 // 9
    sheet = Image.new("RGB", (cols * (cw + 6), -(-n // cols) * (ch + 6)), "#ffffff")
    with tempfile.TemporaryDirectory() as td:
        with ThreadPoolExecutor(4) as ex:
            files = list(ex.map(lambda k: render_svg(film(ts[k]), Path(td) / f"{k}.png", 540, 960), range(n)))
        for k, f in enumerate(files):
            im = Image.open(f).convert("RGB").resize((cw, ch), Image.LANCZOS)
            ImageDraw.Draw(im).text((6, 4), f"{ts[k]:.2f}", fill="#d00000")
            sheet.paste(im, ((k % cols) * (cw + 6), (k // cols) * (ch + 6)))
    sheet.save(out)
    return Path(out)


KEY = {0: "feel guilty", 3: "falling behind.", 4: "feeling useless.", 6: "being nobody.", 10: "Nothing.", 11: "so jealous.", 13: "nobody's measuring.", 14: "do nothing."}
CLIPS = PRJ / "visuals" / "illustrations" / "anim"
NAMES = [f"p{i:02d}" for i in range(len(SEGS))]                         # one clip per script paragraph; the shots cut inside them
END = SEGS[-1]["end"]


def tagged(words=WORDS):
    """Caption words with hl=True on the few phrases that matter."""
    out = [dict(w, hl=False) for w in words]
    for i, ph in KEY.items():
        a, b = words_between([w for w in words if w["paragraph"] == i], ph)
        for w in out:
            if w["paragraph"] == i and a - .01 <= w["start"] and w["end"] <= b + .01:
                w["hl"] = True
    return out


def bounds():
    st = [0.0] + [SEGS[i]["start"] - .3 for i in range(1, len(SEGS))] + [END]
    return list(zip(st, st[1:]))


def _render(name):
    a, b = bounds()[NAMES.index(name)]
    render_animation(film, max(0.0, a - .5), b + .5, CLIPS / f"{name}.png", clear_band=True)
    return name


def build(names=None, workers=4):
    CLIPS.mkdir(parents=True, exist_ok=True)
    B = dict(zip(NAMES, bounds()))
    with ProcessPoolExecutor(workers) as ex:
        for n in ex.map(_render, sorted(names or NAMES, key=lambda n: B[n][0] - B[n][1])):
            print("rendered", n, flush=True)


# ------------------------------------------------------------------------------------------------ sound: all synthesized here, no samples
def sound() -> Path:
    """audio/soundtrack.wav: soft bed, room, the small sounds of the day. Almost silent for the cold coffee, the list and the reply."""
    import numpy as np

    from modules.motion_short import SR, _lp, _tone, music_bed, sfx, write_wav
    n = int(END * SR)
    tt = np.arange(n) / SR
    rng = np.random.default_rng(5)

    def gate(spans, f=.4):
        g = np.zeros(n)
        for a, b in spans:
            g = np.maximum(g, np.clip(np.minimum((tt - a) / f, (b - tt) / f), 0, 1))
        return g
    m = music_bed(71.9, [(0, "warm"), (9.9, "quiet"), (18.5, "tense"), (28.3, "quiet"), (38.4, "tense"), (47.4, "quiet"), (53.3, "end")], bpm=70, seed=7)[:n]
    m = m * (1 - .94 * gate([(28.0, 31.8), (43.6, 47.7)], .7)) * (1 - .4 * gate([(-1, 28.0)], .8)) * np.clip((END - tt) / 1.4, 0, 1)
    ns = rng.normal(0, 1, n).astype(np.float32)
    amb = _lp(ns, .03) * .09 * gate([(0, 9.9), (14.7, 47.0), (51.9, END + 1)], .3)
    amb += (_lp(ns, .10) - _lp(ns, .02)) * .035 * gate([(48.9, 51.9)], .12)                                    # the gym is busier than home
    amb += _lp(ns, .015) * .16 * (1 + .3 * np.sin(tt * .6)) * gate([(34.6, 38.4)], .15)                        # outside
    pour = _lp(ns, .30) - _lp(ns, .08)
    amb += pour * .085 * (1 + .5 * np.sin(tt * 2 * np.pi * (11 + 3 * (tt - 55.6)))) * gate([(55.66, 56.75)], .10)
    scr = (_lp(ns, .5) - _lp(ns, .2)) * .040 * (.35 + .65 * np.abs(np.sin(tt * 2 * np.pi * 4.6)))                # pencil on paper
    amb += scr * gate([(21.4, 21.75), (22.2, 22.5), (22.55, 23.2), (23.4, 24.05), (31.5, 32.2), (32.45, 33.55), (33.78, 34.14), (34.18, 34.36)], .04)
    fx = np.zeros(n + 4 * SR, np.float32)

    def put(t, x, g=1.0):
        i = int(max(0, t) * SR)
        x = x[: len(fx) - i]
        fx[i:i + len(x)] += (x * g).astype(np.float32)

    def knock(f=150, d=.05):
        """something put down on wood"""
        return _tone(f, .3, a=.002, d=d, harm=(1, .5, .2)) * .16 + np.pad(sfx("back", 2), (0, max(0, int(.3 * SR) - int(.04 * SR))))[: int(.3 * SR)] * .5
    put(1.35, knock(190, .03), .25)
    put(7.72, knock(140), .9); put(8.52, knock(240, .02), .35)                                                  # mug down, phone up
    put(11.14, sfx("whoosh", 1), .35); put(12.54, sfx("whoosh", 2), .40)                                         # swipes
    put(19.5, knock(220, .025), .5)                                                                             # laptop open
    for i, q in enumerate(np.arange(20.02, 20.5, .095)):
        put(q, sfx("tap", i), .7)
    put(20.98, sfx("tap", 40), 1.3); put(27.62, sfx("tap", 41), 1.3)
    put(25.36, knock(230, .02), .22)
    k = 28.9
    while k < 38.3:                                                                                            # the clock, loud only when she looks up
        x = rng.normal(0, 1, int(.05 * SR)) * np.exp(-np.arange(int(.05 * SR)) / SR / .005)
        put(k, _lp(x.astype(np.float32), .30 if round(k) % 2 else .22), .16 if k < 31.4 else .07 if k < 34.6 else .0)
        k += 1
    put(39.3, sfx("buzz"), .34)                                                                                # two pulses, like in the picture
    put(42.46, sfx("pop"), .55)
    for i in range(len(DRAFT)):
        put(45.03 + .6 * i / len(DRAFT), sfx("tap", 50 + i), .55)
    for i in range(len(DRAFT)):
        put(45.89 + .39 * i / len(DRAFT), sfx("back", 70 + i), .40)
    put(T_SEND, sfx("send", 3), .40)
    put(53.78, knock(420, .02), .35)                                                                           # pencil down
    put(54.38, knock(120, .05), .7); put(55.02, knock(170, .04), .95)                                             # notebook, laptop
    mixd = m * .62 + amb + fx[:n]
    out = write_wav(PRJ / "audio" / "soundtrack.wav", mixd.astype(np.float32) * .9)
    (PRJ / "audio" / "soundtrack.json").write_text(json.dumps(dict(file="soundtrack.wav", gain=.55, source="Synthesized in stories/doing_nothing_short.py (sound) with modules/motion_short.py",
                                                                    license="Original work of the channel; no samples, no third-party material"), indent=1))
    return out


def directives() -> Path:
    """script_v004 = script_v003 with the clip of each paragraph; the spoken words are identical."""
    lines, i = [], 0
    for ln in (PRJ / "scripts" / "script_v003.md").read_text().splitlines():
        lines.append(ln)
        if ln.startswith("<!-- visual:"):
            lines.append(f"<!-- image: illustrations/anim/{NAMES[i]}.png -->")
            i += 1
    assert i == len(NAMES), i
    out = PRJ / "scripts" / "script_v004.md"
    out.write_text("\n".join(lines) + "\n")
    return out


def final():
    """The normal pipeline render (audio, soundtrack, QC) with this Short's scene timing and highlighted captions."""
    import workflow.production_pipeline as pp
    plain = pp.render_video

    def render(scenes, *args, **kw):
        assert len(scenes) == len(NAMES)
        for sc, (a, b) in zip(scenes, bounds()):
            sc.start, sc.end, sc.key_text = a, b, None
        return plain(scenes, *args, **dict(kw, captions=tagged()))
    pp.render_video = render
    return pp.Project("short-doing-nothing").produce(aspect="9:16", final=True)


if __name__ == "__main__":
    if sys.argv[1:2] == ["board"]:
        print(board(Path(sys.argv[2]), *(int(v) for v in sys.argv[3:5])))
    elif sys.argv[1:2] == ["strip"]:
        print(strip(Path(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), *(int(v) for v in sys.argv[5:6])))
    elif sys.argv[1:2] == ["directives"]:
        print(directives())
    elif sys.argv[1:2] == ["sound"]:
        print(sound())
    elif sys.argv[1:2] == ["final"]:
        sound()
        r = final()
        print(r["video"], r["final_qc"]["result"])
    else:
        build(sys.argv[1:] or None)
