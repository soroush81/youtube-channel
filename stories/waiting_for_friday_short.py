"""Short "Why Your Year Went By So Fast" (short-waiting-for-friday): animated 9:16 scenes on the narration clock.

Owner 2026-12-27: picked "always waiting for Friday", script "اره خوبه", audio "خوبه بساز". WARM CINEMATIC MODERN + rig v4.
One object from hook to ending: Nora's kitchen calendar (the real 2026 calendar). The X means "one down" at first, "crossed out"
in the middle, and one written square at the end. Light cools while she waits, comes back on the ordinary Tuesday.

Run:  python stories/waiting_for_friday_short.py stills OUT.png [scene ...] | [scene ...] | directives
"""
from __future__ import annotations

import calendar
import json
import math
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.character import _hand, _taper, character as rig  # noqa: E402
from modules.style import P, defs, plant  # noqa: E402
from modules.svg_anim import ease, pop, ramp, render_animation, scaled, words_between  # noqa: E402
from stories.adhd_short import cam, doc, pill, txt  # noqa: E402
from stories.owen_paints_short import cool, hang_shelf, lamp, table_top  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PRJ = ROOT / "data" / "projects" / "short-waiting-for-friday"
DST = PRJ / "visuals" / "illustrations" / "anim"
W, H = 1080, 1920
INK, RED = P["ink"], "#d0492f"
NORA = dict(shirt="#6f9cc4", skin="#e8b896", hair="#5a3a22", hair_style="long", pants="#3b4a63", shoes="#2a2420")
_M = json.loads((PRJ / "audio" / "manifest.json").read_text())
WORDS, SEGS, END = _M["words"], _M["segments"], _M["duration"]
YEAR = 2026
MON = ["", "January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
BAND = ["", "#5b7bb0", "#8271b5", "#6b8f71", "#c98aa0", "#8ba987", "#e0a93f", "#d98a4a", "#c96f65", "#a8744a", "#c8643c", "#765640", "#4a6a8c"]


def seg(i):
    return SEGS[i]["start"], SEGS[i]["end"]


def at(phrase, after=0.0):
    sp = words_between([w for w in WORDS if w["start"] >= after - 0.05], phrase)
    if not sp:
        raise KeyError(phrase)
    return sp[0]


# ------------------------------------------------------------------------------------------------ the calendar
CW, CH, X0, Y0 = 137, 122, 20.5, 236


def cell(month, day):
    """Centre of a day's square in page units (page is 1000 x 990, origin top-left)."""
    first = (calendar.weekday(YEAR, month, 1) + 1) % 7                     # Sunday-first, as on a US calendar
    i = first + day - 1
    return X0 + CW * (i % 7 + .5), Y0 + CH * (i // 7 + .5)


def ndays(month):
    return calendar.monthrange(YEAR, month)[1]


def xmark(cx, cy, k=1.0, seed=0, r=44, w=11, col=RED):
    """Hand-drawn X; k 0..1 draws the first stroke, then the second."""
    if k <= 0:
        return ""
    j = random.Random(seed)
    q = lambda: j.uniform(-7, 7)                                             # noqa: E731
    a, b = (cx - r + q(), cy - r * .8 + q()), (cx + r + q(), cy + r * .8 + q())
    c, d = (cx + r + q(), cy - r * .8 + q()), (cx - r + q(), cy + r * .8 + q())
    out = ""
    for (p1, p2), kk in (((a, b), min(1, k * 2)), ((c, d), max(0, k * 2 - 1))):
        if kk > 0:
            e = (p1[0] + (p2[0] - p1[0]) * kk, p1[1] + (p2[1] - p1[1]) * kk)
            m = ((p1[0] + e[0]) / 2 + 4, (p1[1] + e[1]) / 2 - 4)
            out += f"M{p1[0]:.1f},{p1[1]:.1f} Q{m[0]:.1f},{m[1]:.1f} {e[0]:.1f},{e[1]:.1f} "
    return f'<path d="{out}" stroke="{col}" stroke-width="{w}" fill="none" stroke-linecap="round"/>'


def ring(cx, cy, k, r=60, col=RED, w=9):
    if k <= 0:
        return ""
    n = max(2, int(40 * k))
    pts = [(cx + (r + i * .15) * math.cos(-1.9 + i / 40 * 6.7), cy + (r * .86 + i * .12) * math.sin(-1.9 + i / 40 * 6.7)) for i in range(n)]
    return '<path d="M' + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + f'" stroke="{col}" stroke-width="{w}" fill="none" stroke-linecap="round"/>'


def page(month, crossed=0.0, circle=None, ck=1.0, extra="", glow=()):
    """One month. crossed = number of days with an X (fraction = the X being drawn)."""
    out = [f'<rect x="0" y="0" width="1000" height="990" rx="10" fill="#fffaf3"/><path d="M0,10 q0,-10 10,-10 H990 q10,0 10,10 V160 H0 Z" fill="{BAND[month]}"/>',
           txt(500, 112, MON[month], 92, "#ffffff")]
    out += [txt(X0 + CW * (i + .5), 214, d, 40, "#8a7f76", 900) for i, d in enumerate("SMTWTFS")]
    for d in range(1, ndays(month) + 1):
        cx, cy = cell(month, d)
        out.append(f'<rect x="{cx - CW / 2 + 3:.1f}" y="{cy - CH / 2 + 3:.1f}" width="{CW - 6}" height="{CH - 6}" rx="8" fill="{"#ffe9b8" if d in glow else "#f7ecdc"}"/>'
                   + txt(cx - 42, cy - 22, str(d), 34, INK, 900))
        k = min(1, crossed - d + 1)
        if k > 0:
            out.append(xmark(cx, cy, k, month * 40 + d))
    if circle:
        out.append(ring(*cell(month, circle), ck))
    return "".join(out) + extra


def cal(x, y, w, inner, below=None, turn=0.0, rot=0.0):
    """Wall calendar, top-left (x, y), w px wide. turn 0..1 lifts the page away over the rings and shows `below`."""
    u = w / 1000
    body = f'<rect x="10" y="14" width="1000" height="1000" rx="12" fill="{INK}" opacity=".2"/><rect x="-6" y="0" width="1012" height="1002" rx="12" fill="#e8d9c2"/>'
    if turn > 0 and below is not None:
        body += below + f'<g transform="scale(1,{max(.001, 1 - turn):.4f})">{inner}<rect width="1000" height="990" fill="{INK}" opacity="{.35 * turn:.2f}"/></g>'
    else:
        body += inner
    rings = "".join(f'<rect x="{70 + i * 82}" y="-24" width="16" height="50" rx="8" fill="#5c4f4a"/>' for i in range(11))
    return f'<g transform="translate({x},{y}) rotate({rot}) scale({u:.4f})">{body}{rings}</g>'


def hand_pen(tx, ty, s=4.0, t=0.0, lift=0.0):
    """Nora's hand with the pen tip at (tx, ty)."""
    tx, ty = tx + 50 * lift, ty + 40 * lift
    hx, hy = tx + 32 * s, ty + 42 * s
    pen = (f'<g transform="translate({tx:.1f},{ty:.1f}) rotate(143) scale({s / 4:.3f})"><path d="M0,0 L-13,-40 L13,-40 Z" fill="#e8d2b0"/><path d="M0,0 L-5,-15 L5,-15 Z" fill="{RED}"/>'
           f'<rect x="-13" y="-330" width="26" height="292" rx="6" fill="{RED}"/><rect x="-13" y="-330" width="8" height="292" rx="4" fill="#ffffff" opacity=".3"/></g>')
    return _taper((hx + 260 * s, hy + 524 * s), (hx + 14 * s, hy + 26 * s), 72 * s, 31 * s, NORA["shirt"]) + pen + _hand(hx, hy, s, NORA["skin"], 152, -1)


# ------------------------------------------------------------------------------------------------ the kitchen
def wall(night=0.0, col="#ecd6b4"):
    return defs() + f'<rect x="-300" y="-300" width="{W + 600}" height="{H + 700}" fill="{col}"/>' + (f'<rect x="-300" y="-300" width="{W + 600}" height="{H + 700}" fill="#3d3a48" opacity="{.42 * night:.2f}"/>' if night else "")


def sky(x, y, w, h, t, kind):
    """Window with the season outside: rain / spring / autumn / night / snow."""
    top, bot, hill = {"rain": ("#9fb0bd", "#c5ccd0", "#7d8c86"), "spring": ("#8cc4e6", "#dcecf0", "#7fae7c"), "autumn": ("#e0b98c", "#f2dcb8", "#b9824a"),
                      "night": ("#24324c", "#4a5a7c", "#2c3d4c"), "snow": ("#c3d3e0", "#eaf0f3", "#f4f7f9")}[kind]
    cid = f"w{int(x)}{int(y)}{kind}"
    o = [f'<defs><linearGradient id="{cid}g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bot}"/></linearGradient><clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath></defs>',
         f'<rect x="{x - 20}" y="{y - 20}" width="{w + 40}" height="{h + 40}" rx="10" fill="{P["wood"]}"/><g clip-path="url(#{cid})"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#{cid}g)"/>',
         f'<ellipse cx="{x + w * .4}" cy="{y + h * 1.08}" rx="{w * .9}" ry="{h * .34}" fill="{hill}"/>']
    leaf = {"spring": "#6fa36c", "autumn": "#d07a3a", "night": "#33485a"}.get(kind)
    tx, ty = x + w * .72, y + h * .5
    o.append(f'<rect x="{tx - 9}" y="{ty}" width="18" height="{h * .4}" fill="#5c4a40"/>')
    if leaf:
        o.append(f'<g transform="rotate({1.5 * math.sin(t):.2f} {tx} {ty + 60})"><ellipse cx="{tx}" cy="{ty - 20}" rx="{w * .2}" ry="{h * .24}" fill="{leaf}"/></g>')
    else:
        o.append(f'<path d="M{tx},{ty + 30} l-52,-70 M{tx},{ty + 10} l48,-74 M{tx},{ty + 50} l58,-40 M{tx},{ty} l-8,-80" stroke="#5c4a40" stroke-width="9" stroke-linecap="round"/>')
    r = random.Random(4)
    for i in range({"rain": 34, "snow": 46, "autumn": 9, "night": 14}.get(kind, 0)):
        a, b, v = r.random() * w, r.random() * h, r.uniform(.7, 1.3)
        if kind == "rain":
            yy = (b + t * 620 * v) % h
            o.append(f'<path d="M{x + a:.0f},{y + yy:.0f} l-7,34" stroke="#eef3f5" stroke-width="4" opacity=".6"/>')
        elif kind == "snow":
            o.append(f'<circle cx="{x + (a + 22 * math.sin(t + i)) % w:.1f}" cy="{y + (b + t * 62 * v) % h:.1f}" r="{4 + i % 4}" fill="#ffffff"/>')
        elif kind == "autumn":
            o.append(f'<ellipse cx="{x + (a + 40 * math.sin(t * 1.2 + i)) % w:.1f}" cy="{y + (b + t * 90 * v) % h:.1f}" rx="11" ry="6" fill="#c8643c"/>')
        else:
            o.append(f'<circle cx="{x + a:.0f}" cy="{y + b * .5:.0f}" r="3" fill="#fff4dc" opacity="{.5 + .4 * math.sin(t * 2 + i):.2f}"/>')
    o.append(f'</g><rect x="{x + w / 2 - 8}" y="{y}" width="16" height="{h}" fill="{P["wood"]}"/><rect x="{x}" y="{y + h * .46}" width="{w}" height="14" fill="{P["wood"]}"/><rect x="{x - 40}" y="{y + h + 14}" width="{w + 80}" height="26" rx="7" fill="{P["wood_dark"]}"/>')
    return "".join(o)


def clock(x, y, h, m, r=74):
    a, b = math.radians((h % 12 + m / 60) * 30), math.radians(m * 6)
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fffaf3" stroke="{P["wood_dark"]}" stroke-width="12"/>' + "".join(f'<circle cx="{x + (r - 20) * math.sin(i * math.pi / 2):.0f}" cy="{y - (r - 20) * math.cos(i * math.pi / 2):.0f}" r="5" fill="{INK}"/>' for i in range(4))
            + f'<path d="M{x},{y} L{x + r * .42 * math.sin(a):.1f},{y - r * .42 * math.cos(a):.1f}" stroke="{INK}" stroke-width="11" stroke-linecap="round"/><path d="M{x},{y} L{x + r * .64 * math.sin(b):.1f},{y - r * .64 * math.cos(b):.1f}" stroke="{INK}" stroke-width="8" stroke-linecap="round"/>')


def mug(x, y, t, steam=1.0, s=1.0):
    st = "".join(f'<path d="M{-18 + i * 24},-96 q{12 * math.sin(t * 2 + i):.1f},-26 0,-50 q{-12 * math.sin(t * 2 + i):.1f},-22 0,-44" stroke="#ffffff" stroke-width="8" fill="none" stroke-linecap="round" opacity="{.45 * steam:.2f}"/>' for i in range(2))
    return f'<g transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="6" rx="66" ry="12" fill="{INK}" opacity=".18"/><path d="M48,-60 q44,0 40,28 q-4,26 -46,24" stroke="#c96f65" stroke-width="14" fill="none"/><path d="M-52,-80 H52 L46,-6 Q44,4 34,4 H-34 Q-44,4 -46,-6 Z" fill="#c96f65"/><ellipse cx="0" cy="-80" rx="52" ry="10" fill="#5c3a2a"/>{st}</g>'


def nora(x, y, s, t, expr, **kw):
    kw.setdefault("pose", "down")
    kw.setdefault("rest", "down")
    return rig(NORA, x, y, s, t, expr=expr, words=WORDS, seed="nora", light=1, **kw)


def shot(t, wallsvg, expr, yb=1190, x=560, y=960, s=1.75, props="", **kw):
    """Nora behind the counter, facing us."""
    return wallsvg + nora(x, y, s, t, expr, **kw) + table_top(yb) + props


# ------------------------------------------------------------------------------------------------ scenes
FEB = 2


def s_hook(t):
    """Nora couldn't wait for Friday. It was Monday, eight a.m."""
    a, b = seg(0)
    t_mon, t_eight = at("It was Monday,"), at("eight a.m.")
    fx, fy = cell(FEB, 6)
    mx, my = cell(FEB, 2)
    here = scaled(f'<path d="M{mx - 60},{my + 128} L{mx + 60},{my + 128} L{mx + 60},{my + 78} L{mx + 18},{my + 78} L{mx},{my + 52} L{mx - 18},{my + 78} L{mx - 60},{my + 78} Z" fill="{INK}"/>' + txt(mx, my + 117, "today", 38, "#ffffff"), mx, my + 60, pop(t, t_mon + .1, .3))
    inner = page(FEB, 1, 6, 1, glow=(6,), extra=scaled(txt(fx + 8, fy + 34, "★", 50, "#e0a93f"), fx, fy + 20, 1 + .12 * math.sin(t * 6)) + here)
    w = wall() + cal(70, 90, 700, inner, rot=-1) + clock(920, 230, 8, 0) + hang_shelf(800, 560)
    body = shot(t, w, [(0, "hopeful"), (t_mon + .1, "calm"), (t_eight + .3, "tired")], x=600, y=1060, yb=1290, s=1.6, pose="chin", rest="table", look=[(0, -.7), (t_eight + .2, 0)], gaze_y=[(0, -.9), (t_eight + .2, .1)],
                props=mug(200, 1390, t, 1, 1.25))
    return doc(cam(body, 1.0 + .07 * ramp(t, 0, b), 520, 640))


def s_cross(t):
    """She kept a calendar in her kitchen, and every night, she crossed off the day. One down. Four to go."""
    a, b = seg(1)
    t_night, t_x, t_one, t_four = at("every night,"), at("she crossed off"), at("One down."), at("Four to go.")
    k = min(1, max(0, (t - t_x) / .85))
    left = [d for i, d in enumerate((3, 4, 5, 6)) if t > t_four + i * .13]
    inner = page(FEB, 1 + k, 6, 1, glow=left)                        # Sunday the 1st is already crossed
    cx, cy = cell(FEB, 2)
    x, y, w = 60, 210, 960
    u = w / 1000
    if k <= .5:
        px, py = cx - 44 + 88 * k * 2, cy - 35 + 70 * k * 2
    else:
        px, py = cx + 44 - 88 * (k * 2 - 1), cy - 35 + 70 * (k * 2 - 1)
    away = 1 - ramp(t, t_night - .2, t_x - .02) + ramp(t, t_x + 1.0, t_one + .7)
    body = wall(ramp(t, t_night - .4, t_night + .3)) + cal(x, y, w, inner) + table_top(1300) + hand_pen(x + px * u + 520 * away, y + py * u + 900 * away, 3.6)
    body += f'<circle cx="540" cy="640" r="900" fill="url(#lamp)" opacity=".35"/>'
    return doc(cam(body, 1.0 + .2 * ramp(t, a, t_x + .4) - .16 * ramp(t, t_one, t_four + .5), 330, 640))


def bulbs(t, on):
    out = [f'<path d="M-40,120 Q270,330 540,150 T1120,140" stroke="{INK}" stroke-width="6" fill="none"/>']
    for i in range(9):
        q = i / 8
        x = 30 + 1020 * q
        y = 150 + 95 * math.sin(q * 2 * math.pi) * (.95 if q < .5 else .55) + 30
        c = ("#f2b84b", "#e0776b", "#8fc08a", "#83b5d2")[i % 4] if on > .5 else "#8a8580"
        out.append((f'<circle cx="{x:.0f}" cy="{y + 16:.0f}" r="{58 + 7 * math.sin(t * 5 + i):.0f}" fill="{c}" opacity=".22"/>' if on > .5 else "") + f'<ellipse cx="{x:.0f}" cy="{y + 14:.0f}" rx="17" ry="24" fill="{c}"/>')
    return "".join(out)


def pizza(x, y, eaten):
    col = lambda i: i >= eaten                                                # noqa: E731
    sl = "".join(f'<path d="M{x},{y} L{x + 170 * math.cos(i * math.pi / 3):.0f},{y + 62 * math.sin(i * math.pi / 3):.0f} A170,62 0 0,1 {x + 170 * math.cos((i + 1) * math.pi / 3):.0f},{y + 62 * math.sin((i + 1) * math.pi / 3):.0f} Z" fill="#f0c05a" stroke="#b9743a" stroke-width="7"/>'
                 f'<ellipse cx="{x + 105 * math.cos((i + .5) * math.pi / 3):.0f}" cy="{y + 38 * math.sin((i + .5) * math.pi / 3):.0f}" rx="22" ry="9" fill="#c8503c"/>' for i in range(6) if col(i))
    return f'<ellipse cx="{x}" cy="{y + 14}" rx="215" ry="80" fill="{INK}" opacity=".16"/><ellipse cx="{x}" cy="{y}" rx="205" ry="76" fill="#f5ebdd"/>' + sl


def s_friday(t):
    """Friday came, and it was great. Until Sunday night. Then she was waiting for the next one."""
    a, b = seg(2)
    t_sun, t_then, t_next = at("Until Sunday"), at("Then she", 14), at("the next one.")
    if t < t_sun + .55:
        body = shot(t, wall(.35) + sky(620, 430, 330, 330, t, "night") + bulbs(t, 1), [(0, "happy"), (a + .9, "laugh")], x=520, y=970, tilt=[(0, 5), (a + .8, -6), (a + 1.7, 6), (t_sun, -3)], pose="wave",
                    props=pizza(330, 1330, 1) + mug(830, 1330, t, .6, 1.2))
        return doc(cam(body, 1.02 + .05 * ramp(t, a, t_sun), 540, 800), "happiness")
    k = ramp(t, t_sun + .55, t_then)
    n = ramp(t, t_next - .1, t_next + .5)
    w = wall(.9) + cal(60, 280, 420, page(FEB, 8, 13, n)) + sky(660, 330, 320, 330, t, "night") + bulbs(t, 0) + clock(560, 420, 9, 40, 58)
    body = shot(t, w, [(0, "sad"), (t_then, "tired"), (t_next, "thinking")], x=560, y=990, look=[(0, 0), (t_then + .6, -.8)], gaze_y=[(0, .7), (t_then + .6, -.4)], pose="chin", rest="table", props=pizza(820, 1350, 5) + mug(230, 1360, t, 0, 1.15))
    return doc(cool(cam(body, 1.02 + .06 * ramp(t, t_sun, b), 480, 800), .35 + .15 * k), "loneliness")


def tag(cx, cy, s, col, k):
    wd = 34 + 27 * len(s)
    return scaled(f'<rect x="{cx - wd / 2}" y="{cy - 40}" width="{wd}" height="74" rx="37" fill="{col}"/>' + txt(cx, cy + 14, s, 46, "#ffffff"), cx, cy, k)


def s_months(t):
    """Then for payday. Then for summer. Then for things to finally calm down."""
    a, b = seg(3)
    t2, t3, t_calm = at("Then for summer."), at("Then for things"), at("calm down.")
    flip = lambda s, e, m0, m1: (m0, m1, (t - s) / (e - s))                    # noqa: E731
    x, y, w = 60, 230, 960

    def pg(m):
        if m == 2:
            return page(2, 28)
        if m == 3:
            return page(3, 31 * ramp(t, a + .1, t2 - .1), 31, ramp(t, a, a + .4), extra=tag(cell(3, 31)[0] + 30, cell(3, 31)[1] - 96, "payday", "#6b8f71", pop(t, at("payday."), .3)))
        if m in (4, 5):
            return page(m, ndays(m))
        if m == 6:
            return page(6, 21 * ramp(t, t2 + .5, t3 - .05), 21, ramp(t, t2 + .35, t2 + .7), extra=tag(cell(6, 21)[0] + 90, cell(6, 21)[1] - 96, "summer!", "#e08a2f", pop(t, at("summer."), .3)))
        if m in (7, 8):
            return page(m, ndays(m))
        return page(9, 30 * ramp(t, t3 + .7, b + .1), 30, ramp(t, t3 + .6, t3 + .9), extra=tag(cell(9, 30)[0], cell(9, 30)[1] - 96, "calm?", "#5b7bb0", pop(t, t_calm - .1, .3)))
    seqs = [(a - .3, a + .05, 2, 3), (t2, t2 + .15, 3, 4), (t2 + .15, t2 + .28, 4, 5), (t2 + .28, t2 + .45, 5, 6), (t3, t3 + .2, 6, 7), (t3 + .2, t3 + .38, 7, 8), (t3 + .38, t3 + .6, 8, 9)]
    cur, body_cal = 2, None
    for s, e, m0, m1 in seqs:
        if t >= e:
            cur = m1
        elif t >= s:
            body_cal = cal(x, y, w, pg(m0), pg(m1), ease((t - s) / (e - s)))
            break
    body = wall(.15) + (body_cal or cal(x, y, w, pg(cur))) + table_top(1300)
    return doc(cool(cam(body, 1.0 + .06 * ramp(t, a, b), 540, 700), .15 + .4 * ramp(t, a, b)))


def s_week(t):
    """"I just need to get through this week." She said it in February. She said it in May. She said it in October."""
    a, b = seg(4)
    f, m, o = at("She said it in February."), at("She said it in May."), at("She said it in October.")
    i = 0 if t < m - .08 else 1 if t < o - .08 else 2
    month, kind, day, start = ((2, "rain", 11, f), (5, "spring", 19, m), (10, "autumn", 14, o))[i]
    ex = (("tired", "sad"), ("tired", "worried"), ("tired", "angry"))[i]
    hit = pop(t, start + .35, .28)
    w = wall() + cal(60, 250, 440, page(month, day)) + sky(620, 260, 380, 430, t, kind)
    talk = (a, a + 1.75)
    body = shot(t, w, [(0, ex[0]), (f, "tired"), (start + .5, ex[0])], x=560, y=990 + 12 * i, s=1.8, talk=talk, tilt=[(0, 0), (a + .4, -4), (f, 0), (m, 4), (o, -6)], gaze_y=[(0, 0), (f, .5), (m, .3), (o, .8)], pose="chin" if i == 2 else "down", rest="table" if i == 2 else "down",
                props=mug(210, 1360, t, max(0, 1 - i * .5), 1.25) + "".join(f'<rect x="{800 - j * 9}" y="{1330 - j * 26}" width="230" height="24" rx="5" fill="{("#f5ebdd", "#83b5d2", "#e6b75a")[j % 3]}"/>' for j in range(2 + 4 * i)))
    over = scaled(pill(540, 150, MON[month], 72, BAND[month]), 540, 150, hit) if t > start + .3 else ""
    return doc(cool(cam(body, 1.02 + .05 * ramp(t, a, f) + .03 * i, 560, 820), .3 + .12 * i) + over, "anxiety")


def s_stop(t):
    """Then one night in December, she stops, pen in hand. "Where did this year go?" """
    a, b = seg(5)
    t_stop, t_where = at("she stops,"), at("Where did")
    w = wall(.9) + cal(60, 130, 640, page(12, 27)) + sky(790, 170, 230, 300, t, "night") + f'<circle cx="420" cy="500" r="620" fill="url(#lamp)" opacity=".4"/>'
    s = 1.75
    x, y = 610, 1050
    px, py = 60 + cell(12, 28)[0] * .64, 130 + cell(12, 28)[1] * .64
    if t < t_stop + .35:                                       # her hand goes to Monday the 28th, and stops
        k = ramp(t, a, t_stop - .1)
        body = wall(.75) + cal(60, 210, 960, page(12, 27)) + table_top(1300) + f'<circle cx="540" cy="700" r="900" fill="url(#lamp)" opacity=".35"/>'
        hx, hy = 60 + cell(12, 28)[0] * .96 - 40, 210 + cell(12, 28)[1] * .96 - 30
        body += hand_pen(hx + 460 * (1 - k), hy + 700 * (1 - k), 3.6)
        return doc(cool(cam(body, 1.0 + .16 * k, 300, 800), .5), "loneliness")
    body = shot(t, w, [(0, "tired"), (t_where - .5, "thinking"), (b, "sad")], x=x, y=y, s=s, yb=1280, talk=(t_where, b + .1), look=[(0, -.8), (t_where - .4, -.5), (b, 0)], gaze_y=[(0, -.8), (t_where - .2, -.2)], tilt=[(0, 0), (t_where, -4)])
    return doc(cool(cam(body, 1.02 + .14 * ramp(t, t_stop, b + .3), 560, 800), .5), "loneliness")


def year_wall(x, y, w, n12=28):
    """All twelve months, every day crossed."""
    gw = w / 3
    return "".join(cal(x + (m % 3) * gw + 8, y + (m // 3) * gw * 1.06, gw - 16, page(m + 1, ndays(m + 1) if m < 11 else n12)) for m in range(12))


def s_flip(t):
    """She flips back. September. June. March. An X on every single day. In her own hand."""
    a, b = seg(6)
    ts, tj, tm, tx, th = at("September."), at("June."), at("March."), at("An X"), at("In her own")
    x, y, w = 60, 230, 960
    full = lambda m: page(m, ndays(m) if m < 12 else 27)                         # noqa: E731
    if t < tx - .15:
        steps = []
        for s, m0, m1 in ((a + .3, 12, 9), (tj - .35, 9, 6), (tm - .35, 6, 3)):
            n = m0 - m1
            steps += [(s + i * .22, s + (i + 1) * .22, m0 - i, m0 - i - 1) for i in range(n)]
        cur, c = 12, None
        for s, e, m0, m1 in steps:                                # going back: the earlier page comes down over the later one
            if t >= e:
                cur = m1
            elif t >= s:
                c = cal(x, y, w, full(m1), full(m0), 1 - ease((t - s) / (e - s)) + .001)
                break
        body = wall(.7) + (c or cal(x, y, w, full(cur))) + table_top(1300)
        return doc(cool(cam(body, 1.06, 540, 720), .5), "loneliness")
    k = ease((t - tx + .15) / 2.0)                                 # pull back from March to the whole year
    z = 3.05 - 2.05 * k
    gx, gy = 40 + 1000 / 3 * 2.5, 70 + 180
    fx, fy = gx + (540 - gx) * k, gy + (720 - gy) * k
    body = f'<g transform="translate(540,{700 + 20 * k:.1f}) scale({z:.3f}) translate({-fx:.1f},{-fy:.1f})">' + wall(.7) + year_wall(40, 70, 1000) + "</g>"
    hk = ramp(t, th - .1, th + .6)
    body += hand_pen(560 + 500 * (1 - hk), 960 + 900 * (1 - hk), 3.8) if hk > 0 else ""
    return doc(cool(body, .5 + .1 * k), "loneliness")


def s_nobody(t):
    """Nobody took her year. She'd crossed it out herself."""
    a, b = seg(7)
    t_x, t_self = at("crossed it out"), at("herself.")
    k = min(1, max(0, (t - t_x + .1) / .75))
    big = f'<text x="540" y="560" text-anchor="middle" font-family="Anton" font-size="430" fill="#fffaf3" opacity=".95">2026</text>'
    w = wall(.9) + f'<g opacity=".28">{year_wall(40, 60, 1000)}</g>' + big + xmark(540, 400, k, 3, r=400, w=52) .replace('fill="none"', 'fill="none" opacity=".95"')
    body = shot(t, w, [(0, "sad"), (t_x, "shocked"), (t_self + .2, "sad")], x=540, y=1060, s=1.85, yb=1330, look=[(0, 0)], gaze_y=[(0, .2), (t_x - .2, -.5), (t_self + .1, .6)], tilt=[(0, 0), (t_self, -5)])
    return doc(cool(cam(body, 1.0 + .10 * ramp(t, a, b + .3), 540, 860), .55), "loneliness")


def phone_at(x, y, s, rot):
    return f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><rect x="-22" y="-44" width="44" height="88" rx="9" fill="#2f3440"/><rect x="-16" y="-36" width="32" height="70" rx="4" fill="#83b5d2"/></g>'


def s_tuesday(t):
    """The next day is a Tuesday. Nothing special. It snows a little. She calls her mom. She burns the soup."""
    a, b = seg(8)
    t_snow, t_mom, t_soup = at("It snows"), at("She calls"), at("She burns")
    if t < t_mom - .1:
        k = ramp(t, t_snow - .4, t_snow + .3)
        w = wall() + sky(150, 200, 780, 560, t, "snow") + plant(960, 760, t, .8)
        body = shot(t, w, [(0, "calm"), (t_snow + .2, "hopeful")], x=540, y=1010, s=1.7, look=[(0, 0), (t_snow - .2, -.6)], gaze_y=[(0, .4), (t_snow - .2, -.8)], yb=1240, props=mug(250, 1390, t, 1, 1.3))
        over = scaled(pill(540, 110, "Tuesday", 66, BAND[12]), 540, 110, pop(t, at("a Tuesday."), .3))
        return doc(cool(cam(body, 1.0 + .06 * ramp(t, a, t_mom), 540, 700), .3 * (1 - k)) + over, "happiness")
    if t < t_soup - .1:
        w = wall() + sky(110, 260, 400, 440, t, "snow") + hang_shelf(720, 560)
        body = shot(t, w, [(0, "happy"), (t_mom + .5, "laugh")], x=560, y=970, s=1.85, tilt=[(0, 7), (t_mom + .6, 11)], look=[(0, .3)], talk=None, props=mug(230, 1340, t, 1, 1.25))
        s, x, y = 1.85, 560, 970
        ph = phone_at(x + 94 * s, y - 150 * s, 1.6, 12)
        arm = _taper((x + 128 * s, y + 70 * s), (x + 116 * s, y - 62 * s), 46 * s, 36 * s, NORA["shirt"]) + _hand(x + 108 * s, y - 104 * s, 1.0 * s, NORA["skin"], 182, -1)
        return doc(cam(body + ph + arm, 1.04, 560, 800), "happiness")
    u = t - t_soup
    smoke = "".join(f'<circle cx="{330 + 46 * math.sin(i * 1.7 + t * 1.6) + 6 * i:.0f}" cy="{1010 - ((u * 210 + i * 74) % 640):.0f}" r="{34 + ((u * 210 + i * 74) % 640) * .13:.0f}" fill="#7f7a76" opacity="{.5 * (1 - ((u * 210 + i * 74) % 640) / 640):.2f}"/>' for i in range(9))
    pot = ('<ellipse cx="330" cy="1318" rx="200" ry="30" fill="#2a2420" opacity=".35"/><path d="M150,1080 H510 L494,1290 Q490,1316 460,1316 H200 Q170,1316 166,1290 Z" fill="#c96f65"/><path d="M150,1130 h-46 q-14,0 -14,16 q0,16 16,16 h48 M510,1130 h46 q14,0 14,16 q0,16 -16,16 h-48" stroke="#8a4a42" stroke-width="16" fill="none"/>'
           '<ellipse cx="330" cy="1080" rx="180" ry="34" fill="#8a4a42"/><ellipse cx="330" cy="1082" rx="158" ry="25" fill="#3a2a22"/>')
    w = wall() + sky(640, 250, 340, 400, t, "snow")
    body = shot(t, w, [(0, "shocked"), (t_soup + 1.0, "laugh")], x=690, y=960, s=1.75, yb=1220, look=[(0, -.8), (t_soup + 1.1, 0)], gaze_y=[(0, .7), (t_soup + 1.1, 0)], tilt=[(0, 0), (t_soup + 1.0, 7)], props=pot + smoke, pose="shrug" if u > 1.1 else "down", rest="down")
    return doc(cam(body, 1.03, 540, 850), "happiness")


LINES = (("Snow.", "Snow."), ("Mom.", "Mom."), ("Burnt soup.", "Burnt soup."))


def written(t, full=False):
    """The line she writes in the square of Tuesday the 29th (page units): "Snow. Mom." and "Burnt soup." under the date."""
    cx, cy = cell(12, 29)
    out, tip = "", None
    for text, ph, dx, dy, adv, dur in (("Snow.", "Snow.", -61, 14, 11.6, .5), ("Mom.", "Mom.", 7, 14, 11.6, .5), ("Burnt soup.", "Burnt soup.", -61, 46, 10.6, .95)):
        t0 = at(ph, 57)
        k = 1 if full else min(1, max(0, (t - t0 + .05) / dur))
        if k <= 0:
            continue
        n = max(1, round(len(text) * k))
        out += f'<text x="{cx + dx}" y="{cy + dy}" font-family="Nunito" font-style="italic" font-weight="900" font-size="21.5" letter-spacing="-.4" fill="#b5381c">{text[:n]}</text>'
        tip = (cx + dx + adv * n, cy + dy - 3)
    return out, tip


def s_write(t):
    """That night, she picks up the pen. But instead of an X, she writes: "Snow. Mom. Burnt soup." """
    a, b = seg(9)
    t_pick, t_but, t_x, t_writes = at("she picks up"), at("But instead"), at("an X,", 57), at("she writes:")
    if t < t_but - .1:
        w = wall(.55) + cal(60, 130, 640, page(12, 28)) + sky(790, 170, 230, 300, t, "snow") + f'<circle cx="420" cy="560" r="760" fill="url(#lamp)" opacity=".55"/>'
        body = shot(t, w, [(0, "calm"), (t_pick, "hopeful")], x=610, y=1050, s=1.75, yb=1280, look=[(0, 0), (t_pick + .3, -.7)], gaze_y=[(0, .5), (t_pick + .3, -.6)])
        k = ramp(t, t_pick - .2, t_pick + .5)
        sx, sy = 610 + 116 * 1.75, 1050                          # her own arm comes up with the pen
        up = 420 * (1 - k)
        hx, hy = sx + 6, sy - 60 + up
        pen = f'<g transform="translate({hx - 10:.0f},{hy:.0f}) rotate(-14)"><rect x="-11" y="-120" width="22" height="190" rx="6" fill="{RED}"/><path d="M-11,-120 L0,-156 L11,-120 Z" fill="#e8d2b0"/></g>' if k > 0 else ""
        hd = _taper((sx + 26, sy + 210 + up), (sx + 16, hy + 74), 80, 62, NORA["shirt"]) + _hand(hx, hy, 1.75, NORA["skin"], 182, -1) if k > 0 else ""
        table = table_top(1280) + ("" if k > 0 else f'<g transform="translate(860,1400) rotate(78)"><rect x="-12" y="-120" width="24" height="210" rx="6" fill="{RED}"/><path d="M-12,-120 L0,-160 L12,-120 Z" fill="#e8d2b0"/></g>')
        return doc(cam(body + pen + hd + table, 1.02, 540, 800))
    ink, tip = written(t)
    cx, cy = cell(12, 29)
    x, y, w = 60, 210, 960
    u = w / 1000
    if tip is None:                                              # the pen hovers where the X would start
        q = ramp(t, t_x - .5, t_x)
        tip = (cx - 40 - 10 * q, cy - 36)
        lift = .35 + .5 * ramp(t, t_x, t_writes) - .7 * ramp(t, t_writes, at("Snow.", 57))
    else:
        lift = 0
        tip = (tip[0] + 2 * math.sin(t * 24), tip[1] - 4 + 4 * math.cos(t * 21))
    z = 1.5 + 2.3 * ramp(t, t_but - .1, t_writes + .5)
    fx, fy = x + cx * u, y + cy * u
    body = wall(.35) + cal(x, y, w, page(12, 28, glow=(29,), extra=ink)) + table_top(1300)
    hx, hy = 470 + (tip[0] - cx) * u * z, 760 + (tip[1] - cy) * u * z
    done = ramp(t, b + .05, b + .6)
    out = f'<g transform="translate(470,760) scale({z:.3f}) translate({-fx:.1f},{-fy:.1f})">{body}</g>' + hand_pen(hx + 600 * done, hy + 500 * done, 4.3, t, lift)
    return doc(out, "happiness")


def s_kept(t):
    """It was only a Tuesday. But this one, she kept."""
    a, b = seg(10)
    t_this = at("But this one,")
    ink, _ = written(t, True)
    x, y, w = 60, 210, 960
    cx, cy = cell(12, 29)
    if t < t_this - .1:
        k = ease((t - a + .3) / (t_this - a))
        z = 3.8 - 2.75 * k
        fx, fy = x + cx * .96, y + cy * .96
        body = wall(.3) + cal(x, y, w, page(12, 28, glow=(29,), extra=ink)) + table_top(1300)
        px, py = 470 + (fx - 470) * k, 760 + (fy - 760) * k
        return doc(f'<g transform="translate({px:.1f},{py:.1f}) scale({z:.3f}) translate({-fx:.1f},{-fy:.1f})">{body}</g>', "happiness")
    g = .7 + .15 * math.sin(t * 3)
    gx, gy = 60 + cx * .7, 100 + cy * .7
    w_ = wall(.25) + cal(60, 100, 700, page(12, 28, glow=(29,), extra=ink)) + sky(840, 150, 190, 300, t, "snow") + f'<circle cx="{gx:.0f}" cy="{gy:.0f}" r="300" fill="url(#lamp)" opacity="{g * .45:.2f}"/>' + f'<rect x="{gx - 50:.0f}" y="{gy - 45:.0f}" width="100" height="90" rx="10" fill="none" stroke="#f2b84b" stroke-width="{7 + 2 * math.sin(t * 3):.1f}" opacity="{ramp(t, t_this, t_this + .5):.2f}"/>'
    body = shot(t, w_, [(0, "hopeful"), (t_this + .7, "happy")], x=640, y=1080, s=1.6, yb=1300, look=[(0, -.8)], gaze_y=[(0, -.7)], tilt=[(0, 0), (t_this + .5, 6)], pose="chin", rest="table", props=mug(230, 1400, t, 1, 1.25))
    return doc(cam(body, 1.02 + .2 * ramp(t, t_this, END), 430, 640), "happiness")


SCENES = {n: (f, i) for i, (n, f) in enumerate((("hook", s_hook), ("cross", s_cross), ("friday", s_friday), ("months", s_months), ("week", s_week), ("stop", s_stop), ("flip", s_flip), ("nobody", s_nobody), ("tuesday", s_tuesday), ("write", s_write), ("kept", s_kept)))}
ORDER = list(SCENES)


def window_of(name):
    i = ORDER.index(name)
    a = 0.0 if i == 0 else SEGS[i]["start"] - 0.3
    b = END if i == len(ORDER) - 1 else SEGS[i + 1]["start"] - 0.3
    return max(0.0, a - 0.5), b + 0.8


def _render(name):
    render_animation(SCENES[name][0], *window_of(name), DST / f"{name}.png", clear_band=True)
    return name


def build(names=None, workers=3):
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
