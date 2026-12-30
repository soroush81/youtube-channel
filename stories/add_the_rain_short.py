"""Short "Why Your New Year's Goal Never Gets Past Day One" (short-add-the-rain): animated 9:16 scenes on the narration clock.

Owner 2026-12-29: text and ending agreed ("آره خوبه، با همین پایان ضبطش کن"), audio "اره". WARM CINEMATIC MODERN + rig v4.
One object from hook to ending: the orange running shoes and their box. Gold light = the dream, blue rain = January second,
both together at the end. The dream shows Nora (the long video's lead), so the linked story starts with a face viewers know.

Run:  python stories/add_the_rain_short.py stills OUT.png [scene ...] | [scene ...] | directives
"""
from __future__ import annotations

import json
import math
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.character import RUN_CADENCE, _hand, _taper, character as rig  # noqa: E402
from modules.style import P, defs  # noqa: E402
from modules.svg_anim import ease, pop, ramp, render_animation, scaled, words_between  # noqa: E402
from stories.adhd_short import cam, doc, txt  # noqa: E402
from stories.owen_paints_short import cool, hang_shelf, table_top  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PRJ = ROOT / "data" / "projects" / "short-add-the-rain"
DST = PRJ / "visuals" / "illustrations" / "anim"
W, H = 1080, 1920
INK, SHOE, BOX, BOX_D, RAINCOAT = P["ink"], "#e0552b", "#4a6a8c", "#38536f", "#e6b035"
NORA = dict(shirt="#6f9cc4", skin="#e8b896", hair="#5a3a22", hair_style="long", pants="#3b4a63", shoes="#2a2420")
RUNNER = dict(NORA, shoes=SHOE)
_M = json.loads((PRJ / "audio" / "manifest.json").read_text())
WORDS, SEGS, END = _M["words"], _M["segments"], _M["duration"]


def seg(i):
    return SEGS[i]["start"], SEGS[i]["end"]


def at(phrase, after=0.0):
    sp = words_between([w for w in WORDS if w["start"] >= after - 0.05], phrase)
    if not sp:
        raise KeyError(phrase)
    return sp[0]


def nora(x, y, s, t, expr, p=NORA, **kw):
    kw.setdefault("pose", "down")
    kw.setdefault("rest", "down")
    return rig(p, x, y, s, t, expr=expr, seed="nora", light=1, **kw)


# ------------------------------------------------------------------------------------------------ the shoes and the box
def shoe(x, y, s=1.0, rot=0.0, flip=1, wag=0.0) -> str:
    """Running shoe from the side, toe to the right, sole on y. No brand marks."""
    return (f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.2f}) scale({s * flip:.3f},{s:.3f})">'
            '<path d="M-150,-26 C-158,-70 -150,-128 -138,-146 C-122,-158 -98,-150 -84,-134 C-66,-122 -46,-128 -30,-146 L-4,-160 C26,-128 62,-92 112,-78 C146,-70 162,-52 160,-26 Z" fill="%s"/>' % SHOE +
            '<path d="M-150,-26 C-156,-62 -152,-100 -146,-126 C-126,-92 -110,-58 -96,-26 Z" fill="#b8421f"/><path d="M84,-84 C128,-76 160,-62 160,-26 L104,-26 C108,-50 100,-70 84,-84 Z" fill="#b8421f"/>'
            '<path d="M-84,-40 C-40,-46 -10,-66 14,-104" stroke="#ffe9b8" stroke-width="13" fill="none" stroke-linecap="round"/>'
            '<path d="M-160,-28 H164 Q172,-12 158,0 H-148 Q-166,-6 -160,-28 Z" fill="#fffaf3"/><path d="M-154,-12 H164" stroke="#d9c3ab" stroke-width="5"/>'
            '<path d="M-26,-132 L8,-150 M-8,-114 L28,-134 M12,-98 L48,-116 M34,-84 L68,-100" stroke="#fffaf3" stroke-width="9" stroke-linecap="round"/>'
            f'<path d="M-10,-152 q-34,{-30 + wag:.1f} -46,-4 q-2,18 40,8 q20,-44 44,-26 q12,18 -36,20" stroke="#fffaf3" stroke-width="8" fill="none" stroke-linecap="round"/></g>')


def box_back(x, y, w=470, h=200) -> str:
    return f'<rect x="{x - w / 2 + 16}" y="{y - h - 46}" width="{w - 32}" height="70" fill="{BOX_D}"/><rect x="{x - w / 2 + 30}" y="{y - h - 34}" width="{w - 60}" height="58" fill="#2b4159"/>'


def box_front(x, y, w=470, h=200) -> str:
    c = y - h / 2
    return (f'<ellipse cx="{x}" cy="{y + 4}" rx="{w * .56}" ry="20" fill="{INK}" opacity=".22"/><rect x="{x - w / 2}" y="{y - h}" width="{w}" height="{h}" rx="8" fill="{BOX}"/><rect x="{x - w / 2}" y="{y - h}" width="{w}" height="14" fill="#ffffff" opacity=".14"/>'
            f'<rect x="{x - w / 2 + 40}" y="{c - 34}" width="{w - 80}" height="68" rx="10" fill="#f5ebdd"/>' + shoe(x, c + 24, .3) )


def lid(x, y, w=470, h=200, lift=0.0, rot=0.0, dx=0.0) -> str:
    return f'<g transform="translate({x + dx:.1f},{y - h - lift:.1f}) rotate({rot:.2f})"><rect x="{-w / 2 - 14}" y="-44" width="{w + 28}" height="62" rx="9" fill="{BOX_D}"/><rect x="{-w / 2 - 14}" y="-44" width="{w + 28}" height="16" rx="8" fill="{BOX}"/></g>'


def pair(x, y, s=1.0, wag=0.0, rot=0.0) -> str:
    return shoe(x + 44 * s, y - 22 * s, s, rot - 3, wag=wag) + shoe(x - 30 * s, y, s, rot, wag=wag)


def sparkles(x, y, t, n=9, r=260, k=1.0, seed=3, col="#fff4dc") -> str:
    q = random.Random(seed)
    o = ""
    for i in range(n):
        a, d, ph = q.uniform(-2.9, -.25), q.uniform(.55, 1.15) * r, q.random() * 6
        z = max(0, math.sin(t * 2.6 + ph)) * q.uniform(12, 24) * k
        cx, cy = x + d * math.cos(a), y + d * math.sin(a)
        o += f'<path d="M{cx:.0f},{cy - z:.1f} Q{cx:.0f},{cy:.0f} {cx + z:.1f},{cy:.0f} Q{cx:.0f},{cy:.0f} {cx:.0f},{cy + z:.1f} Q{cx:.0f},{cy:.0f} {cx - z:.1f},{cy:.0f} Q{cx:.0f},{cy:.0f} {cx:.0f},{cy - z:.1f} Z" fill="{col}"/>'
    return o


def glow(x, y, r, k, cid="gold") -> str:
    return f'<defs><radialGradient id="{cid}"><stop offset="0" stop-color="#ffd98a" stop-opacity=".95"/><stop offset=".45" stop-color="#ffc861" stop-opacity=".4"/><stop offset="1" stop-color="#ffc861" stop-opacity="0"/></radialGradient></defs><circle cx="{x}" cy="{y}" r="{r:.0f}" fill="url(#{cid})" opacity="{k:.2f}"/>'


# ------------------------------------------------------------------------------------------------ places
def rain(t, n=60, x=0, y=0, w=W, h=H, v=1500, col="#cfe0ea", op=.55, ln=62, sw=5, seed=8) -> str:
    q = random.Random(seed)
    o = ""
    for _ in range(n):
        a, b, u = q.random() * (w + 160), q.random() * h, q.uniform(.8, 1.25)
        yy = (b + t * v * u) % (h + ln) - ln
        o += f"M{x + a - 160 * yy / h:.0f},{y + yy:.0f} l{-ln * .15:.0f},{ln} "
    return f'<path d="{o}" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" opacity="{op:.2f}" fill="none"/>'


def home(t, warm=1.0) -> str:
    """Her place on New Year's evening: warm wall, window with fireworks, a page that says January 1."""
    x, y, w, h = 90, 190, 330, 400
    fw = ""
    for i, (cx, cy, c, ph) in enumerate(((180, 300, "#f2b84b", 0), (330, 360, "#e0776b", .9), (250, 260, "#8fc6e0", 1.7))):
        k = ((t + ph) % 2.4) / 1.5
        if k < 1:
            fw += "".join(f'<circle cx="{cx + 96 * ease(k) * math.cos(a * math.pi / 5):.1f}" cy="{cy + 96 * ease(k) * math.sin(a * math.pi / 5) + 14 * k * k:.1f}" r="{9 * (1 - k * .5):.1f}" fill="{c}" opacity="{1 - k:.2f}"/>' for a in range(10))
    page = (f'<g transform="translate(760,190)"><rect x="8" y="10" width="220" height="240" rx="12" fill="{INK}" opacity=".18"/><rect width="220" height="240" rx="12" fill="#fffaf3"/><path d="M0,12 q0,-12 12,-12 H208 q12,0 12,12 V64 H0 Z" fill="{SHOE}"/>'
            + txt(110, 48, "JANUARY", 38, "#ffffff") + txt(110, 200, "1", 140, INK) + "</g>")
    return (defs() + f'<rect x="-300" y="-300" width="{W + 600}" height="{H + 700}" fill="#ecd3a8"/><rect x="{x - 20}" y="{y - 20}" width="{w + 40}" height="{h + 40}" rx="10" fill="{P["wood"]}"/><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#2a3a5c"/>'
            f'<path d="M{x},{y + h} v-70 h50 v-50 h60 v80 h40 v-110 h54 v90 h50 v-40 h76 v100 Z" fill="#1d2a45"/>' + fw + f'<rect x="{x + w / 2 - 7}" y="{y}" width="14" height="{h}" fill="{P["wood"]}"/><rect x="{x - 36}" y="{y + h + 14}" width="{w + 72}" height="24" rx="7" fill="{P["wood_dark"]}"/>'
            + page + hang_shelf(720, 620) + f'<circle cx="540" cy="700" r="900" fill="url(#lamp)" opacity="{.5 * warm:.2f}"/>')


HZ = 760


def road(t, speed=1.0, wet=0.0, arch=None, crowd=0.0) -> str:
    """Sunrise road coming toward us. wet 0..1 brings the rain. arch: distance scale of the finish arch (0 far .. 1 here)."""
    o = [f'<defs><linearGradient id="dawn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f2a65a"/><stop offset=".6" stop-color="#ffd08a"/><stop offset="1" stop-color="#ffe9b8"/></linearGradient>'
         f'<linearGradient id="wetsky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5d7488"/><stop offset="1" stop-color="#b7c4c8"/></linearGradient></defs>',
         f'<rect x="-300" y="-300" width="{W + 600}" height="{HZ + 310}" fill="url(#dawn)"/>', glow(540, HZ - 60, 620, .95, "sun"), f'<circle cx="540" cy="{HZ - 90}" r="120" fill="#fff4dc"/>',
         f'<path d="M-300,{HZ + 10} Q-60,{HZ - 150} 220,{HZ - 30} T700,{HZ - 40} T1380,{HZ - 70} V{HZ + 40} H-300 Z" fill="#c98a5a" opacity=".8"/>', f'<rect x="-300" y="{HZ}" width="{W + 600}" height="1500" fill="#8ba36a"/>',
         f'<path d="M500,{HZ} L580,{HZ} L1500,2300 L-420,2300 Z" fill="#7a6a62"/><path d="M500,{HZ} L506,{HZ} L-340,2300 L-420,2300 Z M574,{HZ} L580,{HZ} L1500,2300 L1420,2300 Z" fill="#fff4dc" opacity=".8"/>']
    for i in range(9):                                                      # centre dashes
        z = ((i + t * 1.9 * speed) % 9) / 9
        y0, y1 = HZ + 1500 * z ** 2.4, HZ + 1500 * min(1.1, z + .05) ** 2.4
        w0, w1 = 3 + 34 * z ** 2.4, 3 + 34 * (z + .05) ** 2.4
        o.append(f'<path d="M{540 - w0:.1f},{y0:.1f} L{540 + w0:.1f},{y0:.1f} L{540 + w1:.1f},{y1:.1f} L{540 - w1:.1f},{y1:.1f} Z" fill="#fff4dc" opacity=".85"/>')
    trees = []
    for i in range(8):
        z = ((i + t * .8 * speed) % 8) / 8
        k = z ** 2.4
        for d in (-1, 1):
            trees.append((z, f'<g transform="translate({540 + d * (130 + 1500 * k):.1f},{HZ + 1350 * k:.1f}) scale({.12 + 2.3 * k:.3f})" opacity="{min(1, z * 5):.2f}"><rect x="-14" y="-150" width="28" height="150" fill="#6b4a34"/><ellipse cx="0" cy="-230" rx="92" ry="120" fill="#6f8f56"/><ellipse cx="-24" cy="-262" rx="46" ry="60" fill="#87a769"/></g>'))
    o += [g for _, g in sorted(trees)]
    if crowd > 0:
        for i, (x, c) in enumerate(((40, "#8271b5"), (170, "#c96f65"), (912, "#5b7bb0"), (1040, "#d9a441"))):
            yy = 1010 + 30 * (i % 3 == 0) - 16 * abs(math.sin(t * 7 + i * 1.4)) + 400 * (1 - crowd)
            o.append(f'<g transform="translate({x},{yy:.1f})"><path d="M-56,190 V20 Q-56,-26 0,-26 Q56,-26 56,20 V190 Z" fill="{c}"/><path d="M-50,10 L-78,-96 M50,10 L78,-96" stroke="{c}" stroke-width="26" stroke-linecap="round"/><circle cx="0" cy="-66" r="40" fill="{("#e8b896", "#8d5a3a", "#f1c9a5", "#c68a5e")[i]}"/><path d="M-42,-70 Q-40,-116 0,-114 Q40,-116 42,-70 Q0,-92 -42,-70 Z" fill="{("#3a2a20", "#1f1712", "#a0522d", "#2b1d16")[i]}"/></g>')
    if arch is not None:
        o.append(f'<g transform="translate(540,{HZ + 20 + 560 * arch:.1f}) scale({.12 + 1.0 * arch:.3f})"><rect x="-500" y="-900" width="60" height="900" fill="#c8503c"/><rect x="440" y="-900" width="60" height="900" fill="#c8503c"/><rect x="-530" y="-1010" width="1060" height="190" rx="22" fill="{SHOE}"/>' + txt(0, -868, "FINISH", 150, "#ffffff") + "</g>")
    if wet > 0:
        o.append(f'<rect x="-300" y="-300" width="{W + 600}" height="{HZ + 310}" fill="url(#wetsky)" opacity="{.6 * wet:.2f}"/><rect x="-300" y="{HZ}" width="{W + 600}" height="1500" fill="#4a6476" opacity="{.38 * wet:.2f}"/>'
                 + glow(540, HZ - 60, 460, .8 * wet, "sun2") + f'<circle cx="540" cy="{HZ - 90}" r="104" fill="#fff4dc" opacity="{.85 * wet:.2f}"/>')
    return "".join(o)


def cloud(x, y, s, col="#8496a6", hi="#a9b8c4") -> str:
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({s})"><ellipse cx="0" cy="0" rx="210" ry="66" fill="{col}"/><circle cx="-86" cy="-44" r="78" fill="{col}"/><circle cx="26" cy="-72" r="104" fill="{col}"/><circle cx="122" cy="-26" r="66" fill="{col}"/><ellipse cx="6" cy="-108" rx="60" ry="34" fill="{hi}" opacity=".7"/></g>'


def confetti(t, t0, n=46) -> str:
    q = random.Random(5)
    u = t - t0
    if u < 0:
        return ""
    o = ""
    for i in range(n):
        x, v, ph = q.random() * W, q.uniform(330, 620), q.random() * 6
        y = -120 - q.random() * 500 + v * u * 1.5
        o += f'<rect x="{x + 34 * math.sin(u * 3 + ph):.0f}" y="{y:.0f}" width="20" height="13" rx="3" fill="{("#f2b84b", "#c96f65", "#83b5d2", "#fff4dc", "#8271b5")[i % 5]}" transform="rotate({(u * 200 + i * 40) % 360:.0f} {x:.0f} {y:.0f})"/>'
    return o


def runner(x, y, s, t, expr, coat=0.0, **kw):
    p = dict(RUNNER, shirt=RAINCOAT) if coat > .5 else RUNNER
    return nora(x, y, s, t, expr, p, full=True, walk=True, cadence=RUN_CADENCE, pose=kw.pop("pose", "run"), **kw)


def puffs(x, y, t) -> str:
    o = ""
    for i in range(3):
        k = (t * .9 + i / 3) % 1
        o += f'<g opacity="{.75 * (1 - k):.2f}"><circle cx="{x + 46 + 130 * k:.0f}" cy="{y + 10 - 50 * k:.0f}" r="{12 + 34 * k:.0f}" fill="#ffffff"/><circle cx="{x + 74 + 150 * k:.0f}" cy="{y - 6 - 54 * k:.0f}" r="{8 + 24 * k:.0f}" fill="#ffffff"/></g>'
    return o


def alarm(x, y, s, text="6:00", lit="#ffcf6b", face="#2a2f3b", body="#c96f65", shake=0.0) -> str:
    return f'<g transform="translate({x},{y}) rotate({shake:.2f}) scale({s})"><ellipse cx="0" cy="86" rx="210" ry="16" fill="{INK}" opacity=".25"/><rect x="-190" y="-84" width="380" height="166" rx="34" fill="{body}"/><rect x="-164" y="-62" width="328" height="122" rx="18" fill="{face}"/>' + txt(0, 34, text, 108, lit) + f'<rect x="-60" y="-104" width="120" height="24" rx="12" fill="{body}"/></g>'


# ------------------------------------------------------------------------------------------------ scenes
def s_hook(t):
    """The best you'll ever feel about your New Year's goal is right before you start."""
    a, b = seg(0)
    t_right = at("right before")
    k = .45 + .55 * ease(min(1, (t + .15) / .9))
    bx, by = 540, 1370
    lift = 250 * k
    body = home(t) + nora(540, 860, 1.6, t, [(0, "hopeful"), (.5, "happy"), (t_right + .2, "laugh")], look=0, gaze_y=[(0, .8), (t_right + .1, .1)], tilt=[(0, -3), (1.4, 5), (t_right, -4)])
    body += table_top(1240)
    body += glow(bx, by - 230, 560 + 24 * math.sin(t * 3), .6 * k)
    body += box_back(bx, by) + pair(bx - 6, by - 130 - 50 * k + 6 * math.sin(t * 2.4), 1.0, 5 * math.sin(t * 3)) + box_front(bx, by) + sparkles(bx, by - 170, t + .8, 12, 330)
    body += lid(bx, by, lift=lift - 130, rot=16 * k, dx=360 * k)
    return doc(cam(body, 1.0 + .1 * ramp(t, 0, b), 540, 1020), "happiness")


def s_dream(t):
    """You buy the running shoes. You picture it all. Up at six. Cold air. The finish line. And it feels amazing, like you've already done it."""
    a, b = seg(1)
    t_pic, t_up, t_cold, t_fin, t_feel, t_like = at("You picture it"), at("Up at six."), at("Cold air."), at("The finish line."), at("And it feels"), at("like you've")
    if t < t_up - .12:
        k = ramp(t, t_pic - .1, t_up - .1)
        body = home(t) + nora(540, 1000, 1.6, t, [(0, "happy"), (t_pic, "hopeful")], look=[(0, 0), (t_pic, .5)], gaze_y=[(0, .5), (t_pic, -.9)], tilt=[(0, 4), (t_pic, -6)], pose="phone", rest="table")
        body += shoe(540, 1262 - 6 * math.sin(t * 3), 1.12, -8 + 3 * math.sin(t * 2)) + table_top(1300) + glow(540, 1100, 520, .5) + sparkles(540, 1130, t, 7, 330)
        body += f'<circle cx="800" cy="300" r="{1700 * k ** 2:.0f}" fill="#ffe9b8"/>'
        return doc(cam(body, 1.04 + .16 * k, 600, 700), "happiness")
    if t < t_cold - .12:
        u = t - t_up
        ring = 7 * math.sin(t * 60) * (1 - ramp(t, t_up + .35, t_up + .55))
        body = f'<rect x="-300" y="-300" width="{W + 600}" height="{H + 600}" fill="#f6c27a"/>' + glow(540, 760, 1000, 1, "sun")
        body += "".join(f'<path d="M540,780 L{540 + 1700 * math.cos(q):.0f},{780 + 1700 * math.sin(q):.0f} L{540 + 1700 * math.cos(q + .13):.0f},{780 + 1700 * math.sin(q + .13):.0f} Z" fill="#fff4dc" opacity=".35"/>' for q in [i * math.pi / 7 + t * .15 for i in range(14)])
        body += table_top(1010) + pair(800, 1240, .85) + scaled(alarm(470, 890, 1.75, shake=ring), 470, 890, .8 + .2 * pop(t, t_up - .1, .35))
        return doc(cam(body, 1.02 + .05 * u, 500, 860), "happiness")
    fin = ramp(t, t_fin - .35, t_feel + .1)
    if t < t_feel - .05:
        body = road(t, 1, arch=None if t < t_fin - .35 else .08 + .5 * fin, crowd=ramp(t, t_fin - .1, t_fin + .4))
        body += runner(540, 890, 1.02, t, [(0, "hopeful"), (t_fin, "happy")], tilt=[(0, 0)])
        body += puffs(560, 850, t) if t < t_fin - .1 else ""
        return doc(cam(body, 1.05 + .05 * fin, 540, 1000), "happiness")
    if t < t_like - .1:
        g = ramp(t, t_feel, t_feel + .3)
        body = road(t_feel, 0, arch=.62, crowd=1)
        body += f'<g transform="translate(0,{-46 * abs(math.sin((t - t_feel) * 6)):.1f})">' + nora(540, 860, 1.06, t, "laugh", RUNNER, full=True, pose="arms_up", tilt=[(0, 0), (t_feel + .5, 6), (t_feel + 1.2, -6)]) + '</g>'
        rib = f'<path d="M{540 - 250 * (1 + g)},{1060 + 90 * g:.0f} q120,{40 * math.sin(t * 6):.0f} 240,-10 M{540 + 250 * (1 + g)},{1060 + 90 * g:.0f} q-120,{40 * math.sin(t * 6 + 1):.0f} -240,-10" stroke="#fff4dc" stroke-width="26" fill="none" stroke-linecap="round"/>'
        return doc(cam(body + rib + confetti(t, t_feel - .5), 1.1 + .06 * ramp(t, t_feel, t_like), 540, 900), "happiness")
    k = ramp(t, t_like - .1, t_like + .45)                                   # the whole dream shrinks into a thought above her head
    cx, cy, r = 540, 900 - 480 * k, 1500 - 1130 * k
    z = 1.1 - .55 * k
    inner = road(t_feel, 0, arch=.62, crowd=1) + nora(540, 860, 1.06, t, "laugh", RUNNER, full=True, pose="arms_up") + confetti(t, t_feel - .5)
    body = home(t) + nora(540, 1080, 1.5, t, [(0, "happy")], gaze_y=-.6, tilt=[(0, -5), (t_like + .8, 5)], pose="chin", rest="table") + table_top(1300) + box_back(270, 1410, 330, 130) + pair(264, 1334, .72) + box_front(270, 1410, 330, 130)
    body += f'<clipPath id="th"><ellipse cx="{cx}" cy="{cy:.0f}" rx="{r * 1.18:.0f}" ry="{r * .92:.0f}"/></clipPath><ellipse cx="{cx}" cy="{cy:.0f}" rx="{r * 1.18 + 18:.0f}" ry="{r * .92 + 18:.0f}" fill="#fffaf3"/>'
    body += f'<g clip-path="url(#th)"><g transform="translate({cx},{cy:.0f}) scale({z:.3f}) translate(-540,-880)">{inner}</g></g>'
    body += "".join(f'<circle cx="{x}" cy="{y}" r="{q}" fill="#fffaf3" opacity="{k:.2f}"/>' for x, y, q in ((720, 806, 26), (700, 866, 15)))
    return doc(cam(body, 1.0 + .03 * ramp(t, t_like, b), 540, 800), "happiness")


def week(x, y, w, full, t, label, bgc, fg="#ffffff") -> str:
    """Seven day tiles in a row; full = how many carry a tick (fraction pops in)."""
    q = w / 7
    o = f'<rect x="{x - 26}" y="{y - 96}" width="{w + 52}" height="{q + 124}" rx="30" fill="{bgc}"/>' + txt(x + w / 2, y - 34, label, 50, fg)
    for i, d in enumerate("MTWTFSS"):
        cx, cy = x + q * (i + .5), y + q * .5
        k = max(0, min(1, full - i))
        o += f'<rect x="{cx - q / 2 + 6:.1f}" y="{cy - q / 2 + 6:.1f}" width="{q - 12:.1f}" height="{q - 12:.1f}" rx="16" fill="{"#fffaf3" if k > 0 else "#d5d3cf"}"/>' + txt(cx, cy - 16, d, 32, "#8a7f76")
        if k > 0:
            o += scaled(f'<path d="M{cx - 26:.1f},{cy + 18:.1f} l18,20 l36,-42" stroke="#d9912b" stroke-width="13" fill="none" stroke-linecap="round" stroke-linejoin="round"/>', cx, cy + 16, .4 + .6 * k)
    return o


PEOPLE = (dict(shirt="#8ba987", skin="#c68a5e", hair="#2b1d16", hair_style="short", pants="#3b4a63", shoes="#2a2420"),
          dict(shirt="#d9a441", skin="#f1c9a5", hair="#a0522d", hair_style="long", pants="#4a3f45", shoes="#2a2420"),
          dict(shirt="#8271b5", skin="#8d5a3a", hair="#1f1712", hair_style="short", pants="#3b4a63", shoes="#2a2420"))


def s_problem(t):
    """And that's the problem. In one experiment, people who pictured a perfect week actually got less done."""
    a, b = seg(2)
    t_in, t_pic, t_got, t_less = at("In one experiment,"), at("pictured a", 14), at("actually got"), at("less done.")
    if t < t_in - .15:                                                      # the dream pops; she is still on her chair, slippers on
        k = ramp(t, a - .1, a + .3)
        body = home(t, 1 - .6 * k) + nora(540, 1080, 1.5, t, [(0, "happy"), (a + .45, "tired")], gaze_y=[(0, -.6), (a + .4, .5)], look=[(0, 0), (a + .5, -.7)], pose="chin", rest="table", tilt=[(0, 5), (a + .5, 8)]) + table_top(1300) + box_back(270, 1410, 330, 130) + pair(264, 1334, .72) + box_front(270, 1410, 330, 130)
        body += "".join(f'<circle cx="{540 + (400 + 170 * k) * math.cos(q * .42):.0f}" cy="{420 + (310 + 150 * k) * math.sin(q * .42):.0f}" r="{16 * (1 - k):.1f}" fill="#fffaf3"/>' for q in range(15)) if k < 1 else ""
        return doc(cool(cam(body, 1.03 + .06 * ramp(t, a, t_in), 540, 1000), .4 * k))
    body = defs() + f'<rect x="-300" y="-300" width="{W + 600}" height="{H + 700}" fill="#e4cfae"/><circle cx="540" cy="600" r="900" fill="url(#lamp)" opacity=".55"/>'
    dream = 7 * ramp(t, t_pic - .1, t_pic + 1.05)
    real = 3 * ramp(t, t_got, t_less + .1)
    g = ramp(t, t_got - .1, t_got + .3)
    for i, (x, p) in enumerate(zip((210, 540, 870), PEOPLE)):
        body += rig(p, x, 1080, 1.0, t, expr=[(0, "calm"), (t_pic, "happy"), (t_got + .2, "tired")], pose="down", seed=f"p{i}", look=[(0, 0), (t_got + .2, (.4, 0, -.4)[i])], gaze_y=[(0, -.2), (t_pic, -1), (t_got + .2, .7)], tilt=[(0, 0), (t_pic + .2, (-6, 5, 6)[i]), (t_got + .3, 0)])
    body += table_top(1250)
    up = scaled(week(140, 300, 800, dream, t, "the week they pictured", "#d9912b"), 540, 370, pop(t, t_in, .35))
    body += f'<g opacity="{1 - .35 * g:.2f}">' + up + "</g>" + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#d9912b" opacity="{min(1, pop(t, t_in + .1, .3)):.2f}"/>' for x, y, r in ((540, 512, 20), (540, 560, 13), (540, 596, 8)))
    if g > 0:
        body += scaled(week(140, 716, 800, real, t, "the week they had", "#5d7488"), 540, 780, pop(t, t_got - .15, .35))
    return doc(cam(body, 1.0 + .04 * ramp(t, t_in, b), 540, 700))


def night_room(t, k=1.0, wx=560, wy=150, ww=440, wh=560) -> str:
    """Her bedroom, January second, six in the morning."""
    cid = "nw"
    pane = f'<clipPath id="{cid}"><rect x="{wx}" y="{wy}" width="{ww}" height="{wh}"/></clipPath><rect x="{wx - 20}" y="{wy - 20}" width="{ww + 40}" height="{wh + 40}" rx="10" fill="#46505f"/><g clip-path="url(#{cid})"><rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" fill="#2c4257"/>'
    pane += f'<path d="M{wx},{wy + wh} v-150 h90 v-60 h80 v110 h70 v-170 h90 v130 h110 v140 Z" fill="#1c2c3c"/><circle cx="{wx + 330}" cy="{wy + 300}" r="90" fill="#ffcf6b" opacity=".16"/><rect x="{wx + 326}" y="{wy + 300}" width="9" height="260" fill="#14202c"/><circle cx="{wx + 330}" cy="{wy + 296}" r="17" fill="#ffd98a"/>'
    pane += rain(t, int(16 + 60 * k), wx - 40, wy, ww + 200, wh, 1300, "#b9d0de", .75, 58, 5) + f'</g><rect x="{wx + ww / 2 - 8}" y="{wy}" width="16" height="{wh}" fill="#46505f"/><rect x="{wx}" y="{wy + wh * .44}" width="{ww}" height="14" fill="#46505f"/><rect x="{wx - 40}" y="{wy + wh + 14}" width="{ww + 80}" height="26" rx="7" fill="#333c49"/>'
    return f'<defs><radialGradient id="coolg"><stop offset="0" stop-color="#6f8fa8" stop-opacity=".45"/><stop offset="1" stop-color="#6f8fa8" stop-opacity="0"/></radialGradient></defs><rect x="-300" y="-300" width="{W + 600}" height="{H + 700}" fill="#27323f"/><circle cx="{wx + ww / 2}" cy="{wy + wh / 2}" r="900" fill="url(#coolg)"/>' + pane


def quilt(y) -> str:
    return f'<path d="M-60,{y} Q540,{y - 90} 1140,{y} V2300 H-60 Z" fill="#46597a"/><path d="M-60,{y} Q540,{y - 90} 1140,{y} v70 Q540,{y - 20} -60,{y + 70} Z" fill="#5c7096"/><path d="M120,{y + 130} q90,240 20,560 M560,{y + 90} q-60,260 30,620 M940,{y + 120} q-90,240 0,560" stroke="#384a68" stroke-width="10" fill="none" opacity=".7"/>'


def s_rain(t):
    """January second. Six a.m. It's dark. It's pouring. You never pictured the rain."""
    a, b = seg(3)
    t_six, t_dark, t_pour, t_you = at("Six a.m."), at("It's dark."), at("It's pouring."), at("You never")
    if t < t_dark - .12:
        k = ramp(t, a, t_six)
        ring = 6 * math.sin(t * 60) * ramp(t, t_six - .05, t_six) * (1 - ramp(t, t_six + .8, t_six + .95))
        body = night_room(t, .5) + f'<rect x="-60" y="1130" width="1200" height="1100" fill="#3a3037"/><rect x="-60" y="1130" width="1200" height="26" fill="#55464c"/>'
        body += glow(430, 1000, 420, .22, "clk") + alarm(430, 1010, 1.75, lit="#ffb84d", face="#141a22", body="#6b4a50", shake=ring)
        pg = f'<rect x="-120" y="-90" width="240" height="190" rx="14" fill="#d5dbe0"/><path d="M-120,-76 q0,-14 14,-14 H106 q14,0 14,14 V-36 H-120 Z" fill="#8c4632"/>' + txt(0, -48, "JANUARY", 34, "#f0e6dc") + txt(0, 72, "2", 124, "#2a2f3b")
        body += f'<g transform="translate(230,430) scale(1.25)">{pg}</g>'
        return doc(cam(body, 1.03 + .1 * ramp(t, a, t_dark), 420, 900), "loneliness")
    if t < t_you - .3:
        k = ramp(t, t_dark, t_pour + .3)
        body = night_room(t, .4 + 1.0 * k) + '<rect x="90" y="900" width="560" height="500" rx="50" fill="#1f2833"/><rect x="150" y="960" width="440" height="200" rx="80" fill="#8a97a8"/>'
        body += nora(370, 1130, 1.25, t, [(0, "tired"), (t_pour, "worried")], look=[(0, -.2), (t_dark + .5, .9)], gaze_y=[(0, .2), (t_dark + .5, -.6)], tilt=[(0, -8), (t_dark + .6, 3)]) + quilt(1360)
        return doc(cool(cam(body, 1.02 + .16 * k, 700, 640), .3), "loneliness")
    body = night_room(t, 1.6, 120, 60, 840, 900) + nora(540, 1130, 2.1, t, [(0, "worried"), (t_you + .9, "tired")], look=0, gaze_y=[(0, 0), (t_you + 1.1, .7)], tilt=[(0, 0), (t_you + 1.0, 7)]) + quilt(1480)
    return doc(cool(cam(body, 1.0 + .1 * ramp(t, t_you - .3, b), 540, 1000), .3), "loneliness")


def bedside(t, k_rain=1.4) -> str:
    return night_room(t, k_rain, 560, 60, 440, 520) + '<rect x="-300" y="900" width="1700" height="1500" fill="#352c33"/><rect x="-300" y="886" width="1700" height="22" fill="#465262"/>' + "".join(f'<path d="M{x},908 L{x - (540 - x) * .9:.0f},2300" stroke="#282127" stroke-width="5"/>' for x in range(-100, 1300, 170)) + '<path d="M480,908 L1080,908 L1380,2100 L420,2100 Z" fill="#8fb0c8" opacity=".10"/>'


def s_box(t):
    """So the shoes stay in the box."""
    a, b = seg(4)
    t_stay, t_box = at("stay in"), at("the box.", 28)
    k = ease(min(1, max(0, (t - t_stay + .1) / (t_box - t_stay + .15))))
    bx, by = 540, 1300
    z = 1.35
    L = lid(0, 0, lift=250 * (1 - k), rot=-14 * (1 - k), dx=-60 * (1 - k))
    sh = 1.5 * math.sin(t * 50) * (1 - ramp(t, t_box + .05, t_box + .3)) if k >= 1 else 0
    body = bedside(t) + f'<g transform="translate({bx + sh:.1f},{by}) scale({z})">' + box_back(0, 0) + pair(-6, -96 + 78 * k, .98) + box_front(0, 0) + L + "</g>"
    hy = by - 1.35 * (200 + 250 * (1 - k)) - 70 - 500 * ramp(t, t_box + .15, b + .2)
    body += _taper((bx + 560, hy - 560), (bx + 60, hy - 90), 230, 118, "#56789a") + _hand(bx + 30, hy, 3.6, "#c9a088", 18, -1)
    return doc(cool(cam(body, 1.0 + .06 * ramp(t, a, b), 540, 1100), .25), "loneliness")


def s_keep(t):
    """Keep the dream. Just add the rain."""
    a, b = seg(5)
    t_just, t_rain = at("Just add"), at("the rain.", 31)
    w = ramp(t, t_just - .05, t_rain + .2)
    c = pop(t, t_just + .05, .4)
    body = road(t, 1, wet=w) + cloud(-420 + 640 * ramp(t, t_just - .15, t_rain), 330, 1.35) + cloud(1500 - 640 * ramp(t, t_just - .05, t_rain + .1), 250, 1.2, "#93a4b2")
    body += runner(540, 890, 1.02, t, [(0, "hopeful"), (t_just, "happy"), (t_rain + .1, "laugh")], coat=1.0 if t > t_just + .1 else 0, tilt=[(0, 0), (t_rain, 5)])
    if w > 0:
        body += rain(t, int(80 * w), op=.7 * w) + "".join(f'<ellipse cx="{x}" cy="{y}" rx="{70 * ((t * 1.6 + i * .37) % 1):.0f}" ry="{16 * ((t * 1.6 + i * .37) % 1):.0f}" fill="none" stroke="#dbe8f0" stroke-width="5" opacity="{w * (1 - (t * 1.6 + i * .37) % 1):.2f}"/>' for i, (x, y) in enumerate(((210, 1640), (860, 1700), (380, 1800), (720, 1560))))
    if 0 < c < 1.3 and t < t_just + .5:
        body += f'<circle cx="540" cy="980" r="{120 + 260 * ramp(t, t_just + .05, t_just + .45):.0f}" fill="none" stroke="#fff4dc" stroke-width="{18 * (1 - ramp(t, t_just + .05, t_just + .45)):.1f}"/>'
    return doc(cam(body, 1.05 + .06 * ramp(t, a, b), 540, 1000), "happiness")


def s_sub(t):
    """Subscribe if your shoes are still in the box."""
    a, b = seg(6)
    t_if = at("if your", 33)
    k = ramp(t, t_if, t_if + .5) * (.8 + .2 * math.sin(t * 5))
    x, y, z = 540, 1290, 1.5
    hop = 26 * abs(math.sin((t - a) * 7)) * (1 - ramp(t, a + .3, a + .6))
    day = home(t, 1) + table_top(1130)
    body = day + f'<g transform="translate({x},{y - hop:.1f}) scale({z})">' + box_back(0, 0) + glow(0, -220, 300 * k + 20, .9 * k, "peek") + pair(-6, -14 - 104 * k, .98, 6 * math.sin(t * 5)) + box_front(0, 0) + lid(0, 0, lift=86 * k, rot=-7 * k, dx=-10 * k)
    body += f'<path d="M150,-196 q34,60 {18 + 8 * math.sin(t * 4):.1f},104 q-20,36 8,64" stroke="#fffaf3" stroke-width="10" fill="none" stroke-linecap="round"/></g>'
    return doc(cam(body, 1.0 + .07 * ramp(t, a, b), 540, 1080), "happiness")


def note(x, y, s, col, inner, rot, n) -> str:
    return f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.2f}) scale({s:.3f})"><rect x="-134" y="-140" width="280" height="300" rx="10" fill="{INK}" opacity=".18"/><rect x="-140" y="-150" width="280" height="300" rx="10" fill="{col}"/><circle cx="-98" cy="-108" r="28" fill="{INK}"/>' + txt(-98, -95, str(n), 38, "#ffffff") + inner + "</g>"


def arrow(x, y, s, t) -> str:
    y += 24 * math.sin(t * 6)
    return f'<g transform="translate({x},{y:.1f}) scale({s:.3f})" filter="url(#soft)"><path d="M-46,-170 H46 V10 H112 L0,150 L-112,10 H-46 Z" fill="{SHOE}" stroke="#fffaf3" stroke-width="16" stroke-linejoin="round"/></g>'


def s_how(t):
    """How do you add the rain? Three steps, and the last one starts with the word "if." Tap the link right below to watch the full story before you write your goals."""
    a, b = seg(7)
    t_three, t_last, t_if, t_tap, t_right, t_before = at("Three steps,"), at("and the last"), at('"if."'), at("Tap the"), at("right below"), at("before you", 44)
    if t < t_tap - .2:
        n1 = '<circle cx="8" cy="-20" r="46" fill="#f2a83b"/><path d="M-108,64 Q-40,4 20,44 T116,30 V96 H-108 Z" fill="#8ba36a"/>' + txt(0, 134, "the dream", 42, INK)
        n2 = cloud(14, 6, .4) + "".join(f'<path d="M{x},{44 + (t * 120 + x * 3) % 34:.0f} l-7,26" stroke="#5d7488" stroke-width="8" stroke-linecap="round"/>' for x in (-50, -10, 30, 70)) + txt(0, 134, "the rain", 42, INK)
        q = ramp(t, t_last, t_if - .1)
        n3 = txt(0, 66, "If…", 146, SHOE)
        body = home(t)
        body = f'<g opacity="1">{body}</g>' + nora(540, 1080, 1.4, t, [(0, "thinking"), (t_three, "hopeful"), (t_if, "happy")], look=[(0, 0), (t_three + .2, -.5), (t_last, .7)], gaze_y=[(0, -.2), (t_three, -.9)], tilt=[(0, -5), (t_three, 4)], pose="chin", rest="table")
        body += table_top(1290) + box_back(250, 1410, 330, 130) + pair(244, 1334, .72) + box_front(250, 1410, 330, 130)
        dim = 1 - .45 * q
        for i, (x, col, inner, r) in enumerate(((210, "#ffe3a3", n1, -4), (540, "#cfdde6", n2, 2))):
            body += f'<g opacity="{dim:.2f}">' + note(x, 430, 1.02 * pop(t, t_three + .05 + i * .28, .35), col, inner, r, i + 1) + "</g>"
        s3 = 1.02 * pop(t, t_three + .61, .35) * (1 + .62 * q + .08 * math.sin(max(0, t - t_if) * 7) * ramp(t, t_if, t_if + .1))
        body += note(870 - 190 * q, 430 + 60 * q, s3, "#fff0b3", n3, 4 - 6 * q, 3)
        return doc(cam(body, 1.0 + .03 * ramp(t, a, t_tap), 540, 700), "happiness")
    k = pop(t, t_tap - .1, .4)
    g = ramp(t, t_before - .15, t_before + .35)
    body = home(t) + nora(540, 930, 1.45, t, [(0, "happy"), (t_before, "hopeful")], look=[(0, 0)], gaze_y=[(0, .1), (t_right, .9), (t_before + .1, .3)], tilt=[(0, 4), (t_before, -5)], rest="table", pose="table") + table_top(1150)
    # the full story, as a little screen: the same three notes on a fridge door, the third one lit
    scr = '<rect x="-330" y="-206" width="660" height="412" rx="34" fill="#2a2420"/><rect x="-308" y="-184" width="616" height="368" rx="20" fill="#f3d9a6"/><path d="M-308,90 H308 V164 q0,20 -20,20 H-288 q-20,0 -20,-20 Z" fill="#a8744a"/>'
    scr += '<path d="M-250,90 q0,-96 70,-96 q70,0 70,96 Z" fill="#c98a4a"/><path d="M-214,24 l20,40 M-180,14 l12,46 M-146,24 l4,40" stroke="#f0cf96" stroke-width="9" stroke-linecap="round"/><g transform="translate(180,-20) rotate(4)"><rect x="-86" y="-86" width="172" height="164" rx="8" fill="#fff0b3"/>' + txt(0, 24, "If…", 84, SHOE) + '</g>'
    scr += '<circle cx="0" cy="-10" r="72" fill="#fffaf3" opacity=".95"/><path d="M-22,-48 L42,-10 L-22,28 Z" fill="%s"/>' % SHOE
    body += f'<g transform="translate(540,350) scale({k:.3f})" filter="url(#soft)">{scr}</g>'
    lines = "".join(f'<rect x="-120" y="{-40 + i * 46}" width="240" height="8" rx="4" fill="#d9c3ab"/>' for i in range(3))
    body += f'<g transform="translate(846,{1290 + 860 * (1 - g):.0f}) rotate(7)"><rect x="-160" y="-150" width="320" height="270" rx="14" fill="#fffaf3"/>' + txt(0, -84, "2027 goals", 50, INK) + lines + "</g>"
    body += pair(230, 1270, .7)
    body += arrow(540, 1205, .95 * pop(t, t_right - .15, .35), t) if t > t_right - .15 else ""
    return doc(cam(body, 1.0 + .03 * ramp(t, t_tap, b), 540, 700), "happiness")


SCENES = {n: (f, i) for i, (n, f) in enumerate((("hook", s_hook), ("dream", s_dream), ("problem", s_problem), ("rain", s_rain), ("box", s_box), ("keep", s_keep), ("sub", s_sub), ("how", s_how)))}
ORDER = list(SCENES)
HARD_CUTS = ("rain", "keep", "sub")                              # dream -> January second etc.: a sudden cut, not the editor's crossfade


def frame_of(name):
    """Scene function; around a hard cut both neighbours draw the same picture, so the crossfade between them is invisible."""
    i = ORDER.index(name)
    nxt = ORDER[i + 1] if i + 1 < len(ORDER) else None

    def f(t):
        if name in HARD_CUTS and t < SEGS[i]["start"] - .1:
            return SCENES[ORDER[i - 1]][0](t)
        if nxt in HARD_CUTS and t >= SEGS[i + 1]["start"] - .1:
            return SCENES[nxt][0](t)
        return SCENES[name][0](t)
    return f


def window_of(name):
    i = ORDER.index(name)
    a = 0.0 if i == 0 else SEGS[i]["start"] - 0.3
    b = END if i == len(ORDER) - 1 else SEGS[i + 1]["start"] - 0.3
    return max(0.0, a - 0.5), b + 0.8


def _render(name):
    render_animation(frame_of(name), *window_of(name), DST / f"{name}.png", clear_band=True)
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
