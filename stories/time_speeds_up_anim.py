"""Long video "Why Time Speeds Up as You Get Older" (time-speeds-up): animated scenes on the narration clock.

Owner 2026-12-19: script v001 approved ("Approve time script"), tempo 1.2, Lena = Danielle's voice; "آره" to the
animation. Same look as video 9's animation (positive_thinking_anim): illustration-kit characters at normal size in
full environments, open eyes with blinks, talking mouths, moving objects. Running metaphor: a memory jar with one
glowing marble per remembered day.

Run:  python stories/time_speeds_up_anim.py stills [scene ...]   -> contact sheet of poster frames
      python stories/time_speeds_up_anim.py sample                -> first ~20 s as one mp4 (for the owner's OK)
      python stories/time_speeds_up_anim.py render [scene ...]   -> <scene>.anim.mp4 next to illustrations/anim/<scene>.png
      python stories/time_speeds_up_anim.py directives            -> image directives for the script
"""
from __future__ import annotations

import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.illustration_kit import render_svg  # noqa: E402
from modules.svg_anim import ease, pop, ramp, render_animation, scaled, words_between  # noqa: E402
from stories.adhd_just_focus import sticky  # noqa: E402
from stories.positive_thinking import JESS, STRANGER  # noqa: E402
from stories.positive_thinking_anim import (RED, YELLOW, anton, cam, char, digital, doc, lunch_room, pill, push,  # noqa: E402
                                            speech, street, table_front, walker)
from stories.why_we_stay_up_late import (INK, LENA, bedroom, clip_below, desk, held_phone, kitchen, laptop, mug,  # noqa: E402
                                         office, text)
from modules.character import character as _rig  # noqa: E402
from modules.style import CAST, brand  # noqa: E402

# ---------------------------------------------------------------------------------------------------------------
# Art direction migration (owner, 2026-12-19: "Yes" to applying the approved test globally). Every character in this
# video is drawn with the rig v4 (modules/character.py) in the channel cast colours, through the same char()/walker()
# calls as before (same geometry: shoulder line y, scale s, feet at y + 760 s). Every frame goes through
# modules/style.brand() (WARM CINEMATIC MODERN). The four weakest scenes use their rebuilt versions.
_CAST_OF = {id(LENA): CAST["lena"], id(JESS): CAST["jess"], id(STRANGER): CAST["stranger"]}


def char(p, x, y, s, expr, t, *, talk=None, phase=0.0, look=0.0, bob=3.0, tears=0.0, clip=None, cid="c") -> str:
    g = _rig(_CAST_OF.get(id(p), p), x, y, s, t, expr=expr, talk=talk, words=WORDS, look=look, pose="down", rest="down",
             gesture=0.6 if talk else 0.0, seed=f"{id(p) % 9973}{phase:.2f}", light=1)
    return clip_below(g, clip, cid) if clip else g


def walker(p, x, ground, s, expr, t, walking=True, look=0.0, phase=0.0) -> str:
    return _rig(_CAST_OF.get(id(p), p), x, ground - 760 * s, s, t, expr=expr, look=look, full=True, walk=walking,
                pose="down", rest="down", seed=f"w{id(p) % 9973}{phase:.2f}", light=1)


def _new(name):
    """Rebuilt scenes (stories/consistency_test.py, stories/anim_quality_test.py), imported lazily (they import this file)."""
    def f(t):
        if name == "lunch":
            from stories.anim_quality_test import scene
            return scene(t)
        import stories.consistency_test as C
        return {"viewers": C.s_viewers2, "tip2": C.s_tip2_2, "fuller": C.s_fuller2}[name](t)
    return f


# light emotional colour wash per scene (style guide: chosen by the story, never mechanical; most scenes neutral)
MOOD = {"blink": "anxiety", "viewers": "anxiety", "lunch": "reflection", "months": "reflection", "snail": "loneliness",
        "jarfull": "happiness", "ferry": "happiness", "honest": "reflection", "tip2": "relationships",
        "december": "relationships", "fuller": "happiness"}

ROOT = Path(__file__).resolve().parent.parent
PRJ = ROOT / "data" / "projects" / "time-speeds-up"
DST = PRJ / "visuals" / "illustrations" / "anim"
W, H = 1920, 1080
WORDS = json.loads((PRJ / "audio" / "manifest.json").read_text())["words"]
END = WORDS[-1]["end"]
TEAL = "#3f8f8a"
GLOW = "#ffcf5c"


def span(phrase: str) -> tuple[float, float]:
    sp = words_between(WORDS, phrase)
    if not sp:
        raise KeyError(phrase)
    return sp


def at(phrase: str) -> float:
    return span(phrase)[0]


def talk(first: str, last: str, pad: float = 0.35) -> tuple[float, float]:
    return at(first), span(last)[1] + pad


# ----------------------------------------------------------------------------------- drawing helpers
def wall_cal(x, y, month: str, s=1.0, flip=0.0) -> str:
    """Wall calendar; flip 0..1 animates a page lifting off."""
    out = [f'<rect x="{x - 150 * s}" y="{y - 20 * s}" width="{300 * s}" height="{300 * s}" rx="{14 * s}" fill="#f6f1ea" stroke="#c9bfb2" stroke-width="{5 * s}"/>',
           f'<rect x="{x - 150 * s}" y="{y - 20 * s}" width="{300 * s}" height="{80 * s}" rx="{14 * s}" fill="{RED}"/>',
           f'<text x="{x}" y="{y + 40 * s}" text-anchor="middle" font-family="Anton" font-size="{50 * s}" fill="#ffffff">{month}</text>']
    for r in range(4):
        for c in range(6):
            out.append(f'<rect x="{x - 125 * s + c * 42 * s}" y="{y + 85 * s + r * 44 * s}" width="{30 * s}" height="{30 * s}" rx="{4 * s}" fill="#e4dcd0"/>')
    if 0 < flip < 1:
        out.append(f'<g transform="translate({x},{y - 20 * s}) rotate({-120 * flip}) translate({-x},{-(y - 20 * s)})" opacity="{1 - flip}">'
                   f'<rect x="{x - 150 * s}" y="{y - 20 * s}" width="{300 * s}" height="{300 * s}" rx="{14 * s}" fill="#fbf7f1"/></g>')
    return "".join(out)


def jar(cx, cy, s, marbles: int, t, glow=1.0, label="2026", icons=None) -> str:
    """Memory jar: one glowing marble per remembered day (icons: list of svg drawn inside the first marbles)."""
    out = [f'<circle cx="{cx}" cy="{cy + 40 * s}" r="{230 * s}" fill="{GLOW}" opacity="{0.10 * glow * (1 + 0.3 * math.sin(t * 2))}"/>',
           f'<rect x="{cx - 150 * s}" y="{cy - 170 * s}" width="{300 * s}" height="{380 * s}" rx="{60 * s}" fill="#dfeef3" opacity="0.55" stroke="#ffffff" stroke-width="{8 * s}"/>',
           f'<rect x="{cx - 110 * s}" y="{cy - 215 * s}" width="{220 * s}" height="{55 * s}" rx="{14 * s}" fill="#b48a66"/>',
           f'<rect x="{cx - 95 * s}" y="{cy - 40 * s}" width="{190 * s}" height="{70 * s}" rx="{10 * s}" fill="#f6f1ea"/>',
           f'<text x="{cx}" y="{cy + 10 * s}" text-anchor="middle" font-family="Anton" font-size="{44 * s}" fill="{INK}">{label}</text>']
    for k in range(marbles):
        r, c = divmod(k, 5)
        mx = cx - 100 * s + c * 50 * s + (25 * s if r % 2 else 0)
        my = cy + 170 * s - r * 46 * s
        if marbles == 1:
            mx, my = cx, cy + 150 * s
        rr = (40 if marbles == 1 else 22) * s
        pulse = 1 + 0.08 * math.sin(t * 3 + k)
        out.append(f'<circle cx="{mx}" cy="{my}" r="{rr * 1.8 * pulse}" fill="{GLOW}" opacity="{0.25 * glow}"/>'
                   f'<circle cx="{mx}" cy="{my}" r="{rr}" fill="{GLOW}" stroke="#f0a83c" stroke-width="{3 * s}"/>')
        if icons and k < len(icons):
            out.append(icons[k](mx, my, rr / 40))
    return "".join(out)


def ico_ferry(x, y, s):
    return (f'<path d="M{x - 26 * s},{y + 4 * s} L{x + 26 * s},{y + 4 * s} L{x + 18 * s},{y + 18 * s} L{x - 18 * s},{y + 18 * s} Z" fill="#3f6f8a"/>'
            f'<rect x="{x - 12 * s}" y="{y - 12 * s}" width="{24 * s}" height="{16 * s}" fill="#f6f1ea"/>')


def ico_flower(x, y, s):
    return "".join(f'<circle cx="{x + 10 * s * math.cos(a)}" cy="{y + 10 * s * math.sin(a)}" r="{8 * s}" fill="#e0552b"/>'
                   for a in [k * math.pi / 2.5 for k in range(5)]) + f'<circle cx="{x}" cy="{y}" r="{7 * s}" fill="#ffffff"/>'


def ico_umbrella(x, y, s):
    return (f'<path d="M{x - 26 * s},{y} Q{x},{y - 30 * s} {x + 26 * s},{y} Z" fill="#4f8a9a"/>'
            f'<path d="M{x},{y} L{x},{y + 20 * s} q0,8 -8,8" stroke="{INK}" stroke-width="{3 * s}" fill="none"/>')


def ico_bread(x, y, s):
    return (f'<ellipse cx="{x}" cy="{y + 4 * s}" rx="{24 * s}" ry="{14 * s}" fill="#c98a4a"/>'
            f'<path d="M{x - 10 * s},{y - 2 * s} l6,8 M{x + 2 * s},{y - 4 * s} l6,8" stroke="#8a5a2a" stroke-width="{3 * s}"/>')


ICONS = [ico_ferry, ico_flower, ico_umbrella, ico_bread]


def stopwatch(x, y, r, t, speed=1.0, label="", col=INK) -> str:
    a = (t * speed * 2 * math.pi / 6.0) % (2 * math.pi)
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ffffff" stroke="{col}" stroke-width="{r * 0.09}"/>'
            f'<rect x="{x - r * 0.15}" y="{y - r * 1.28}" width="{r * 0.3}" height="{r * 0.22}" rx="{r * 0.05}" fill="{col}"/>'
            + "".join(f'<line x1="{x + r * 0.82 * math.sin(k * math.pi / 6)}" y1="{y - r * 0.82 * math.cos(k * math.pi / 6)}" '
                      f'x2="{x + r * 0.92 * math.sin(k * math.pi / 6)}" y2="{y - r * 0.92 * math.cos(k * math.pi / 6)}" stroke="{col}" stroke-width="{r * 0.04}"/>'
                      for k in range(12))
            + f'<line x1="{x}" y1="{y}" x2="{x + r * 0.75 * math.sin(a)}" y2="{y - r * 0.75 * math.cos(a)}" stroke="{RED}" stroke-width="{r * 0.06}" stroke-linecap="round"/>'
            + f'<circle cx="{x}" cy="{y}" r="{r * 0.07}" fill="{col}"/>'
            + (text(x, y + r + 60, label, 40, INK, weight=900) if label else ""))


def snow(t, n=40, dark=False) -> str:
    out = []
    for k in range(n):
        x = (k * 173) % 1920 + 20 * math.sin(t + k)
        y = ((k * 97) % 1080 + t * (40 + k % 5 * 12)) % 1080
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{3 + k % 4}" fill="#ffffff" opacity="{0.8 if dark else 0.9}"/>')
    return "".join(out)


def window_scene(t, snowing=True) -> str:
    out = ['<rect width="1920" height="1080" fill="#e9ded0"/>',
           '<rect x="560" y="120" width="800" height="560" rx="12" fill="#9fb8c9" stroke="#8a6d58" stroke-width="22"/>']
    if snowing:
        out.append(f'<svg x="560" y="120" width="800" height="560" viewBox="560 120 800 560">{snow(t, 30)}</svg>')
    out.append('<rect x="950" y="120" width="20" height="560" fill="#8a6d58"/><rect y="880" width="1920" height="200" fill="#b9ad9d"/>')
    return "".join(out)


def bus_inside(t, scroll) -> str:
    out = ['<rect width="1920" height="1080" fill="#c9c2b6"/>']
    win = f'<svg x="180" y="160" width="1560" height="480" viewBox="0 0 1920 1080">{street(t, scroll)}</svg>'
    out.append(win)
    out.append('<rect x="180" y="160" width="1560" height="480" fill="none" stroke="#6b6f78" stroke-width="26" rx="20"/>'
               '<rect x="940" y="160" width="40" height="480" fill="#6b6f78"/><rect y="700" width="1920" height="380" fill="#8f877c"/>'
               '<rect x="0" y="80" width="1920" height="22" fill="#6b6f78"/>')
    return "".join(out)


def card_box(x, y, w, h, inner, k, rot=0.0, label="") -> str:
    body = (f'<g transform="rotate({rot} {x + w / 2} {y + h / 2})"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" fill="#f6f1ea" '
            f'stroke="#ffffff" stroke-width="10" filter="url(#soft)"/>{inner}'
            + (text(x + w / 2, y + h - 26, label, 34, INK, weight=900) if label else "") + '</g>')
    return scaled(body, x + w / 2, y + h / 2, k)


def ferry(x, y, s, t) -> str:
    bob = 6 * math.sin(t * 2)
    return (f'<g transform="translate(0,{bob})"><path d="M{x - 260 * s},{y} L{x + 260 * s},{y} L{x + 200 * s},{y + 90 * s} L{x - 200 * s},{y + 90 * s} Z" fill="#3f6f8a"/>'
            f'<rect x="{x - 170 * s}" y="{y - 110 * s}" width="{300 * s}" height="{110 * s}" fill="#f6f1ea"/>'
            + "".join(f'<rect x="{x - 150 * s + i * 70 * s}" y="{y - 90 * s}" width="{44 * s}" height="{40 * s}" fill="#9fb8c9"/>' for i in range(4))
            + f'<rect x="{x + 60 * s}" y="{y - 180 * s}" width="{40 * s}" height="{70 * s}" fill="{RED}"/></g>')


def waves(t, y, col="#4f8a9a") -> str:
    d = " ".join(f"L{x},{y + 14 * math.sin(x / 70 + t * 3)}" for x in range(0, 1960, 40))
    return f'<path d="M0,{y} {d} L1920,1080 L0,1080 Z" fill="{col}"/>'


def flower_stall(x, y, s) -> str:
    out = [f'<rect x="{x}" y="{y}" width="{360 * s}" height="{150 * s}" fill="#8a6d58"/>',
           f'<path d="M{x - 20 * s},{y - 130 * s} L{x + 380 * s},{y - 130 * s} L{x + 350 * s},{y - 190 * s} L{x + 10 * s},{y - 190 * s} Z" fill="#6b8f71"/>']
    for i in range(7):
        out.append(ico_flower(x + 30 * s + i * 50 * s, y - 14 * s, 2.0 * s))
    return "".join(out)


def bakery_front(x, y, s, t) -> str:
    return (f'<rect x="{x}" y="{y}" width="{420 * s}" height="{380 * s}" fill="#e9dccb"/>'
            f'<path d="M{x - 20 * s},{y + 30 * s} L{x + 440 * s},{y + 30 * s} L{x + 420 * s},{y - 30 * s} L{x},{y - 30 * s} Z" fill="#c0503a"/>'
            f'<rect x="{x + 40 * s}" y="{y + 90 * s}" width="{220 * s}" height="{170 * s}" fill="#ffe3a8" opacity="{0.8 + 0.2 * math.sin(t * 2)}"/>'
            + ico_bread(x + 150 * s, y + 200 * s, 2.2 * s)
            + f'<rect x="{x + 290 * s}" y="{y + 110 * s}" width="{100 * s}" height="{270 * s}" fill="#8a6d58"/>'
            + text(x + 210 * s, y + 12 * s, "BAKERY", 34 * s, "#ffffff", weight=900))


def car(x, y, s, t, steam=0.0) -> str:
    out = [f'<rect x="{x - 220 * s}" y="{y - 90 * s}" width="{440 * s}" height="{110 * s}" rx="{30 * s}" fill="#c9736b"/>',
           f'<path d="M{x - 130 * s},{y - 90 * s} L{x - 80 * s},{y - 170 * s} L{x + 90 * s},{y - 170 * s} L{x + 140 * s},{y - 90 * s} Z" fill="#c9736b"/>',
           f'<path d="M{x - 100 * s},{y - 95 * s} L{x - 65 * s},{y - 155 * s} L{x + 80 * s},{y - 155 * s} L{x + 110 * s},{y - 95 * s} Z" fill="#9fb8c9"/>',
           f'<circle cx="{x - 130 * s}" cy="{y + 20 * s}" r="{45 * s}" fill="#2a2420"/><circle cx="{x + 130 * s}" cy="{y + 20 * s}" r="{45 * s}" fill="#2a2420"/>']
    for k in range(6):
        ph = (t * 0.8 + k / 6) % 1
        out.append(f'<circle cx="{x + 200 * s + 30 * math.sin(k + t)}" cy="{y - 100 * s - ph * 260}" r="{30 + ph * 50}" fill="#ffffff" opacity="{steam * (1 - ph) * 0.8}"/>')
    return "".join(out)


def tower(t, fall) -> str:
    out = ['<rect width="1920" height="1080" fill="#cfe0ea"/><rect y="900" width="1920" height="180" fill="#9ab07f"/>',
           '<rect x="820" y="120" width="40" height="780" fill="#8a8f99"/><rect x="1060" y="120" width="40" height="780" fill="#8a8f99"/>']
    for k in range(9):
        out.append(f'<line x1="840" y1="{150 + k * 85}" x2="1080" y2="{200 + k * 85}" stroke="#8a8f99" stroke-width="10"/>')
    out.append('<rect x="780" y="110" width="360" height="30" fill="#6b6f78"/>'
               '<path d="M700,860 Q960,930 1220,860" stroke="#3a3f4f" stroke-width="10" fill="none"/>'
               '<path d="M700,860 L700,900 M1220,860 L1220,900" stroke="#3a3f4f" stroke-width="10"/>')
    y = 120 + 700 * ease(fall)
    out.append(f'<g transform="translate(960,{y}) rotate({180 * fall})"><circle cx="0" cy="-40" r="26" fill="{LENA["skin"]}"/>'
               f'<rect x="-22" y="-14" width="44" height="80" rx="16" fill="#e0a43c"/>'
               f'<line x1="-22" y1="0" x2="-60" y2="-40" stroke="#e0a43c" stroke-width="14" stroke-linecap="round"/>'
               f'<line x1="22" y1="0" x2="60" y2="-40" stroke="#e0a43c" stroke-width="14" stroke-linecap="round"/></g>')
    return "".join(out)


def notebook(x, y, s, lines: int, open_k=1.0) -> str:
    out = [f'<rect x="{x}" y="{y}" width="{520 * s}" height="{380 * s}" rx="{12 * s}" fill="#f6f1ea" stroke="#c9bfb2" stroke-width="{5 * s}"/>',
           f'<line x1="{x + 260 * s}" y1="{y}" x2="{x + 260 * s}" y2="{y + 380 * s}" stroke="#c9bfb2" stroke-width="{4 * s}"/>']
    for i in range(min(lines, 16)):
        col, row = divmod(i, 8)
        lw = (150 + (i * 37) % 70) * s
        out.append(f'<line x1="{x + 30 * s + col * 260 * s}" y1="{y + 50 * s + row * 40 * s}" x2="{x + 30 * s + col * 260 * s + lw}" '
                   f'y2="{y + 50 * s + row * 40 * s}" stroke="#4f5b8a" stroke-width="{6 * s}" stroke-linecap="round"/>')
    return scaled("".join(out), x + 260 * s, y + 190 * s, open_k)


def park(t) -> str:
    return ('<rect width="1920" height="1080" fill="#cfe5d8"/><rect y="760" width="1920" height="320" fill="#9ab07f"/>'
            f'<circle cx="300" cy="420" r="{190 + 6 * math.sin(t)}" fill="#6f9a6b"/><rect x="285" y="560" width="30" height="220" fill="#7a5a40"/>'
            f'<circle cx="1640" cy="380" r="{170 + 6 * math.sin(t + 1)}" fill="#7fa877"/><rect x="1625" y="520" width="30" height="240" fill="#7a5a40"/>')


def bench() -> str:
    return ('<rect x="500" y="760" width="920" height="30" rx="10" fill="#8a6d58"/><rect x="500" y="660" width="920" height="24" rx="10" fill="#8a6d58"/>'
            '<rect x="540" y="790" width="24" height="120" fill="#5a4636"/><rect x="1356" y="790" width="24" height="120" fill="#5a4636"/>')


# ----------------------------------------------------------------------------------- scenes
def s_blink(t):
    a = at("blinked")
    d = at("December again")
    months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    f = ramp(t, a, d + 0.2)
    idx = min(11, int(f * 11.99))
    flip = (f * 11.99) % 1 if idx < 11 else 0
    face = "shocked" if t > d else "calm"
    body = [office(), wall_cal(1460, 220, months[idx], 1.0, flip), desk(300, 840, 1320), laptop(1100, 840, 0.95),
            char(LENA, 760, 640, 1.0, face, t, phase=0.4, look=0.8, clip=840, cid="bl"), mug(480, 840, 0.9, steam=True)]
    if a - 0.1 < t < a + 0.15:
        body.append('<rect width="1920" height="1080" fill="#14161a" opacity="0.85"/>')
    return doc(cam("".join(body), push(t, 0, d + 2, 1.0, 1.05)))


def s_jar(t):
    a = at("Out of the whole year")
    body = ['<rect width="1920" height="1080" fill="#262b3d"/>', snow(t, 20, dark=True),
            jar(1180, 560, 1.3, 1, t, glow=pop(t, at("one week") - 0.2, 0.5)),
            char(LENA, 560, 760, 1.05, "worried", t, phase=0.3, look=1)]
    body.append(scaled(pill(1180, 150, "ONE WEEK", 56, "#14161a", GLOW), 1180, 130, pop(t, at("one week"), 0.3)))
    return doc(cam("".join(body), push(t, a, a + 8, 1.0, 1.06), cx=1180))


def s_why(t):
    a = at("She just doesn't know why")
    body = ['<rect width="1920" height="1080" fill="#262b3d"/>', snow(t, 20, dark=True), jar(960, 560, 1.4, 1, t)]
    q = pop(t, a + 0.2, 0.4)
    body.append(scaled(anton(960, 250, "?", 220, YELLOW, INK, 16), 960, 200, q))
    body.append(scaled(pill(960, 960, "NEXT YEAR, LONGER", 50, "#14161a", "#ffffff"), 960, 940, pop(t, at("next year last longer") - 0.4, 0.3)))
    return doc(cam("".join(body), push(t, a, a + 6, 1.0, 1.07)))


def s_question(t):
    a = at("Why does time speed up")
    body = [window_scene(t)]
    for k in range(5):
        ph = (t * 0.35 + k / 5) % 1
        x = 200 + ph * 1600
        y = 300 + 160 * math.sin(ph * math.pi * 2 + k) - k * 30
        flap = 12 * math.sin(t * 9 + k)
        body.append(f'<g transform="translate({x},{y}) rotate({flap})"><rect x="-60" y="-50" width="120" height="110" rx="8" fill="#f6f1ea"/>'
                    f'<rect x="-60" y="-50" width="120" height="30" rx="8" fill="{RED}"/>'
                    f'<text x="0" y="-27" text-anchor="middle" font-family="Anton" font-size="22" fill="#fff">{2025 - k}</text></g>')
    body.append(char(LENA, 960, 860, 1.0, "worried", t, phase=0.2, look=0.0))
    body.append(scaled(anton(960, 1000, "WHY DOES TIME SPEED UP?", 84, YELLOW), 960, 970, pop(t, a, 0.35)))
    return doc(cam("".join(body), push(t, a, a + 6, 1.0, 1.04)))


def s_suspect(t):
    a = at("Researchers have a surprising suspect")
    body = ['<rect width="1920" height="1080" fill="#2f4a3e"/>']
    body.append(scaled(anton(760, 600, "AGE", 260, "#f2e6d8", INK, 14), 760, 520, pop(t, a, 0.4)))
    gx = 760 + 120 * math.sin(t * 1.4)
    body.append(f'<g transform="translate({gx},480)"><circle r="170" fill="#ffffff" opacity="0.12" stroke="#f2e6d8" stroke-width="22"/>'
                f'<line x1="120" y1="120" x2="260" y2="260" stroke="#f2e6d8" stroke-width="40" stroke-linecap="round"/></g>')
    k = pop(t, at("might not be") - 0.1, 0.3)
    if k > 0:
        body.append(scaled(f'<line x1="520" y1="560" x2="1000" y2="430" stroke="{RED}" stroke-width="30" stroke-linecap="round"/>', 760, 500, k))
        body.append(scaled(pill(1420, 520, "MAYBE NOT", 70, RED), 1420, 490, k))
    return doc(cam("".join(body), push(t, a, a + 6, 1.0, 1.05)))


def s_viewers(t):
    a = at("Maybe you know this")
    body = ['<rect width="1920" height="1080" fill="#e7d6c3"/><rect y="860" width="1920" height="220" fill="#b48a66"/>']
    people = [dict(shirt="#c9736b", skin="#9a6444", hair="#1f1611", hair_style="short"), LENA,
              dict(shirt="#8aa37b", skin="#f1c9a5", hair="#a0522d", hair_style="long")]
    for k, (p, x) in enumerate(zip(people, (420, 960, 1500))):
        body.append(char(p, x, 760, 0.95, "worried" if t > at("nothing comes out") else "calm", t, phase=k * 0.7))
        body.append(speech(x, 330, "...", pop(t, at("You open your mouth") + 0.2 + k * 0.25, 0.3), w=180, size=70))
    body.append(scaled(pill(960, 120, "WHAT DID YOU DO THIS YEAR?", 46), 960, 100, pop(t, a + 0.5, 0.3)))
    return doc(cam("".join(body), push(t, a, a + 6, 1.0, 1.04)))


def s_montage(t):
    a = at("Here's Lena's year")
    beats = [("Alarm", "7:10"), ("same bus", "BUS"), ("Desk", "DESK"), ("salad", "SALAD"), ("one more episode", "TV")]
    cur = 0
    for k, (ph, _) in enumerate(beats):
        if words_between(WORDS, ph) and t >= at(ph) - 0.1:
            cur = k
    lab = beats[cur][1]
    body = ['<rect width="1920" height="1080" fill="#d9d3c9"/>']
    frame = f'<rect x="460" y="150" width="1000" height="640" rx="20" fill="#f6f1ea" stroke="#ffffff" stroke-width="12" filter="url(#soft)"/>'
    body.append(frame)
    if lab == "7:10":
        body.append(digital(960, 470, 2.0, "7:10"))
    elif lab == "BUS":
        body.append(f'<rect x="620" y="330" width="680" height="300" rx="40" fill="#e0a43c"/>'
                    + "".join(f'<rect x="{660 + i * 150}" y="370" width="120" height="110" rx="10" fill="#9fb8c9"/>' for i in range(4))
                    + '<circle cx="740" cy="640" r="44" fill="#2a2420"/><circle cx="1180" cy="640" r="44" fill="#2a2420"/>')
    elif lab == "DESK":
        body.append(f'<svg x="460" y="150" width="1000" height="640" viewBox="0 0 1920 1080">{office()}{desk(300, 840, 1320)}{laptop(960, 840, 1.0)}</svg>')
    elif lab == "SALAD":
        body.append('<ellipse cx="960" cy="520" rx="300" ry="110" fill="#f6f1ea" stroke="#c9bfb2" stroke-width="8"/>'
                    + "".join(f'<circle cx="{820 + (i * 53) % 280}" cy="{480 + (i * 31) % 70}" r="34" fill="{["#7fa877", "#6f9a6b", "#c9736b"][i % 3]}"/>' for i in range(9)))
    else:
        body.append('<rect x="660" y="300" width="600" height="360" rx="14" fill="#1b2638"/>'
                    f'<rect x="690" y="330" width="540" height="300" fill="#4f8a9a" opacity="{0.6 + 0.3 * math.sin(t * 8)}"/>')
    n = int(ramp(t, a, at("Monday again") + 0.5) * 300)
    body.append(pill(1600, 130, f"DAY {max(1, n)}", 44))
    for ph, x in (("Monday. Then", 560), ("another Monday", 960), ("Monday again", 1360)):
        if words_between(WORDS, ph):
            body.append(scaled(anton(x, 960, "MONDAY", 90, YELLOW), x, 930, pop(t, at(ph) + (0.0 if x == 560 else 0.3), 0.25)))
    return doc("".join(body))


def s_photos(t):
    a = at("She opens her photos")
    body = ['<rect width="1920" height="1080" fill="#262b3d"/>',
            '<rect x="620" y="60" width="680" height="960" rx="60" fill="#14161a"/><rect x="650" y="120" width="620" height="860" rx="20" fill="#f6f1ea"/>']
    scroll = 260 * ramp(t, a, a + 3)
    cells = []
    for i in range(24):
        r, c = divmod(i, 3)
        x, y = 670 + c * 200, 140 + r * 200 - scroll
        if y < 100 or y > 960:
            continue
        if i == 16:
            cells.append(f'<rect x="{x}" y="{y}" width="180" height="180" fill="#cfd8de"/>'
                         f'<g opacity="0.7" filter="url(#soft)"><ellipse cx="{x + 90}" cy="{y + 100}" rx="50" ry="36" fill="#8a8f99"/><circle cx="{x + 120}" cy="{y + 70}" r="22" fill="#8a8f99"/></g>')
        else:
            cells.append(f'<rect x="{x}" y="{y}" width="180" height="180" fill="#e9dccb"/>' + mug(x + 90, y + 150, 0.55, steam=False))
    body.append(f'<svg x="650" y="120" width="620" height="860" viewBox="650 120 620 860">{"".join(cells)}</svg>')
    body.append(scaled(pill(1580, 300, "400 PHOTOS", 48), 1580, 280, pop(t, at("Four hundred"), 0.3)))
    body.append(scaled(pill(1580, 760, "1 PIGEON", 48, RED), 1580, 740, pop(t, at("blurry pigeon") - 0.2, 0.3)))
    return doc(body and "".join(body))


def s_lunch(t):
    a = at("At lunch, her friend Jess")
    j = talk("So what did you do this year", "So what did you do this year")
    ln = talk("Work", "Work")
    lean = 30 * ramp(t, j[0] - 0.4, j[0] + 0.3)
    body = [lunch_room(), clip_below(char(LENA, 640, 640, 1.0, "worried" if t > j[1] else "calm", t, talk=ln, phase=0.4, look=1)
                                     + f'<g transform="translate({-lean},0)">' + char(JESS, 1280, 640, 1.0, "happy", t, talk=j, phase=1.1, look=-1) + '</g>', 820, "lu"),
            table_front()]
    body.append(speech(1280, 330, "So what did you do this year?", pop(t, j[0], 0.3) * (1 if t < ln[0] + 1.5 else 0), size=40))
    body.append(speech(640, 330, "Work?", pop(t, ln[0], 0.3), size=56))
    return doc(cam("".join(body), push(t, a, a + 8, 1.0, 1.04)))


def s_months(t):
    a = at("She tries May")
    body = ['<rect width="1920" height="1080" fill="#e9ded0"/>']
    for k, (m, ph) in enumerate((("MAY", "She tries May"), ("JUNE", "June. Nothing"), ("JULY", "July is just"))):
        x = 420 + k * 540
        kk = pop(t, at(ph), 0.35)
        inner = wall_cal(x, 330, m, 1.2)
        if m == "JULY":
            inner += (f'<rect x="{x - 110}" y="470" width="220" height="110" rx="20" fill="#e0a43c"/>'
                      + "".join(f'<path d="M{x - 80 + i * 60},450 q10,-20 0,-40 q-10,-20 0,-40" stroke="{RED}" stroke-width="6" fill="none" opacity="{0.5 + 0.5 * math.sin(t * 5 + i)}"/>' for i in range(3)))
        body.append(scaled(inner, x, 480, kk))
    body.append(scaled(anton(960, 960, "12 MONTHS. 1 SENTENCE.", 90, YELLOW), 960, 930, pop(t, at("Twelve months"), 0.3)))
    return doc(cam("".join(body), push(t, a, a + 8, 1.0, 1.04)))


def digit_sheet(x, y, same: bool, t, rows=6) -> str:
    out = [f'<rect x="{x}" y="{y}" width="640" height="560" rx="16" fill="#f6f1ea" stroke="#c9bfb2" stroke-width="6"/>']
    for r in range(rows):
        ty = y + 70 + r * 80
        digits = "".join(str((r * 7 + c * 3) % 10) for c in range(12))
        out.append(f'<text x="{x + 40}" y="{ty + 20}" font-family="Nunito" font-weight="800" font-size="44" fill="{INK}" letter-spacing="6">{digits}</text>')
        hit = 5 if same else (r * 3 + 1) % 10
        pos = digits.find(str(hit))
        if pos >= 0 and t > r * 0.5:
            out.append(f'<circle cx="{x + 40 + pos * 38.5 + 14}" cy="{ty + 6}" r="28" fill="none" stroke="{RED}" stroke-width="5"/>')
    return "".join(out)


def s_digits(t):
    a = at("Researchers tried a tiny version")
    body = ['<rect width="1920" height="1080" fill="#2f4a3e"/>']
    body.append(scaled(digit_sheet(170, 260, True, t - at("Half of them") if words_between(WORDS, "Half of them") else 0), 490, 540, pop(t, at("counting digits") - 0.2, 0.4)))
    body.append(scaled(digit_sheet(1110, 260, False, t - at("The rest") if words_between(WORDS, "The rest") else 0), 1430, 540, pop(t, at("The rest") - 0.2, 0.4)))
    body.append(text(490, 220, "SAME DIGIT", 46, "#f2e6d8", weight=900) if t > at("Half of them") else "")
    body.append(text(1430, 220, "NEW DIGIT", 46, "#f2e6d8", weight=900) if t > at("The rest") else "")
    if t > at("Same task"):
        body.append(stopwatch(490, 960, 70, t) + stopwatch(1430, 960, 70, t))
    return doc(cam("".join(body), push(t, a, a + 10, 1.0, 1.03)))


def s_shrink(t):
    a = at("Afterwards")
    sh = ramp(t, at("remembered those two minutes") - 0.2, at("as shorter") + 0.6)
    body = ['<rect width="1920" height="1080" fill="#2f4a3e"/>',
            stopwatch(560, 420, 190 * (1 - 0.55 * sh), t, label="SAME" if sh > 0.3 else ""),
            stopwatch(1360, 420, 190, t, label="NEW" if sh > 0.3 else "")]
    m = ramp(t, at("Lena's bus has nine stops") , at("Her memory has one") + 0.6)
    y = 900
    body.append(f'<line x1="300" y1="{y}" x2="1620" y2="{y}" stroke="#f2e6d8" stroke-width="10" stroke-linecap="round" opacity="{min(1, m * 3)}"/>')
    for i in range(9):
        x0 = 300 + i * 165
        x = x0 + (960 - x0) * ease(m)
        body.append(f'<circle cx="{x}" cy="{y}" r="22" fill="{GLOW}" opacity="{min(1, m * 3)}"/>')
    return doc("".join(body))


def s_bus(t):
    a = at("On the bus home")
    ln = talk("Wait. Did we already", "pass the bakery")
    scroll = (t - a) * 220
    body = [bus_inside(t, scroll)]
    bx = 1700 - (t - ln[0] + 0.8) * 500
    if -500 < bx < 1900:
        body.append(f'<svg x="180" y="160" width="1560" height="480" viewBox="0 0 1920 1080">{bakery_front(bx, 450, 1.0, t)}</svg>')
    body.append(char(LENA, 700, 860, 1.0, "shocked" if t > ln[0] else "tired" if False else "calm", t, talk=ln, phase=0.5, look=1))
    body.append(speech(1250, 780, "Wait. Did we already pass the bakery?", pop(t, ln[0], 0.3), size=40))
    return doc("".join(body))


def s_snail(t):
    a = at("But wait. That's strange")
    body = [office(), desk(300, 840, 1320), laptop(1180, 840, 0.95)]
    body.append('<circle cx="1460" cy="260" r="120" fill="#f6f1ea" stroke="#2a2420" stroke-width="12"/>')
    ang = 0.4 * (t - a)
    body.append(f'<line x1="1460" y1="260" x2="{1460 + 80 * math.sin(ang)}" y2="{260 - 80 * math.cos(ang)}" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>'
                '<line x1="1460" y1="260" x2="1400" y2="300" stroke="#2a2420" stroke-width="12" stroke-linecap="round"/>')
    body.append(char(LENA, 760, 640, 1.0, "tired" if False else "sad", t, phase=0.8, look=0.6, clip=840, cid="sn"))
    sx = 1000 + 60 * (t - a)
    body.append(f'<g transform="translate({sx},812)"><ellipse cx="0" cy="14" rx="60" ry="14" fill="#c9a27a"/><circle cx="-6" cy="-10" r="30" fill="#b5523b"/>'
                f'<path d="M-6,-10 m-16,0 a16,16 0 1,1 32,0" stroke="#7a3022" stroke-width="5" fill="none"/><line x1="44" y1="6" x2="58" y2="-22" stroke="#c9a27a" stroke-width="6"/></g>')
    body.append(scaled(pill(500, 150, "3:40 P.M.", 48), 500, 130, pop(t, at("Tuesday afternoons crawl") - 0.3, 0.3)))
    body.append(scaled(anton(960, 1010, "SLOW DAYS... FAST YEAR?", 80, YELLOW), 960, 980, pop(t, at("So how can"), 0.3)))
    return doc(cam("".join(body), push(t, a, a + 8, 1.0, 1.05)))


def s_clocks(t):
    a = at("Here's the twist")
    body = ['<rect width="1920" height="1080" fill="#14161a"/>']
    k1, k2 = pop(t, at("felt longer") - 0.4, 0.4), pop(t, at("looking back, it shrank") - 0.2, 0.4)
    body.append(scaled(stopwatch(620, 460, 260, t, speed=0.15), 620, 460, k1))
    body.append(scaled(text(620, 840, "WHILE YOU'RE IN IT", 46, "#f2e6d8", weight=900), 620, 820, k1))
    body.append(scaled(stopwatch(1380, 520, 110, t, speed=3.0), 1380, 520, k2))
    body.append(scaled(text(1380, 760, "LOOKING BACK", 46, "#f2e6d8", weight=900), 1380, 740, k2))
    # QC 2026-12-19: the screen was empty for ~3.7 s before the clocks; open on a "THE TWIST" title that steps aside
    tw = pop(t, a - 0.85, 0.35) * (1 - ramp(t, at("felt longer") - 0.7, at("felt longer") - 0.3))
    if tw > 0.01:
        body.append(f'<g opacity="{min(1.0, tw):.3f}">' + scaled(anton(960, 590, "THE TWIST", 190, YELLOW, sw=16), 960, 520, tw) + '</g>')
    body.append(scaled(anton(960, 170, "SLOW DAYS. FAST YEARS.", 100, YELLOW), 960, 140, pop(t, at("Slow days"), 0.3)))
    body.append(scaled(pill(960, 1000, "TWO CLOCKS", 46, RED), 960, 980, pop(t, at("It keeps two"), 0.3)))
    return doc("".join(body))


def s_car(t):
    a = at("Which brings us back")
    steam = ramp(t, at("her car broke down") - 0.3, at("her car broke down") + 0.6)
    body = [street(t, 300), car(900, 880, 1.2, t, steam)]
    kick = at("And she hated it")
    face = "angry" if t > kick else "worried"
    hop = 20 * abs(math.sin((t - kick) * 8)) if kick < t < kick + 1.5 else 0
    body.append(f'<g transform="translate(0,{-hop})">' + walker(LENA, 1400, 930, 0.72, face, t, walking=False, look=-1) + '</g>')
    body.append(scaled(pill(320, 140, "LAST MARCH", 44), 320, 120, pop(t, at("Last March"), 0.3)))
    body.append(scaled(pill(1500, 200, "6 DAYS", 54, RED), 1500, 180, pop(t, at("For six days"), 0.3)))
    return doc(cam("".join(body), push(t, a, a + 8, 1.0, 1.05), cx=1100))


def s_days(t):
    a = at("Monday, a ferry")
    um = talk("Going my way", "Going my way")
    defs = [("Monday, a ferry", "MON", lambda x, y: ferry(x + 170, y + 190, 0.5, t) + f'<rect x="{x + 20}" y="{y + 220}" width="300" height="40" fill="#4f8a9a"/>'),
            ("Tuesday, a wrong turn", "TUE", lambda x, y: flower_stall(x + 30, y + 170, 0.78)),
            ("Wednesday, rain", "WED", lambda x, y: ico_umbrella(x + 170, y + 150, 4.0) + "".join(
                f'<line x1="{x + 30 + i * 40}" y1="{y + 40 + (t * 300 + i * 50) % 200}" x2="{x + 24 + i * 40}" y2="{y + 64 + (t * 300 + i * 50) % 200}" stroke="#4f8a9a" stroke-width="4"/>' for i in range(8))),
            ("Thursday, a tiny bakery", "THU", lambda x, y: bakery_front(x + 40, y + 60, 0.62, t))]
    body = ['<rect width="1920" height="1080" fill="#e9ded0"/>']
    for k, (ph, lab, fn) in enumerate(defs):
        x, y = 80 + k * 450, 300
        body.append(card_box(x, y, 340, 340, fn(x, y), pop(t, at(ph) - 0.1, 0.4), rot=(-3, 2, -2, 3)[k], label=lab))
    if t > um[0] - 0.2:
        body.append(char(STRANGER, 1010, 900, 0.7, "happy", t, talk=um, phase=1.0, look=-1))
        body.append(speech(1320, 760, "Going my way?", pop(t, um[0], 0.3), size=44))
    return doc(cam("".join(body), push(t, a, a + 12, 1.0, 1.03)))


def s_jarfull(t):
    a = at("It wasn't a good week")
    body = ['<rect width="1920" height="1080" fill="#262b3d"/>', snow(t, 20, dark=True)]
    body.append(jar(1200, 560, 1.5, 1, t, glow=1.0, icons=None))
    ik = ramp(t, a + 0.5, a + 2.5)
    for k, fn in enumerate(ICONS):
        ang = t * 0.8 + k * math.pi / 2
        body.append(scaled(fn(1200 + 30 * math.cos(ang), 785 + 20 * math.sin(ang), 1.0), 1200, 785, ik))
    body.append(char(LENA, 560, 800, 1.05, "happy" if t > at("Different ones") else "calm", t, phase=0.3, look=1))
    body.append(scaled(anton(1200, 180, "NOT BETTER DAYS.", 80, "#f2e6d8"), 1200, 150, pop(t, at("Not better days"), 0.3)))
    body.append(scaled(anton(1200, 290, "DIFFERENT ONES.", 96, YELLOW), 1200, 260, pop(t, at("Different ones"), 0.3)))
    return doc(cam("".join(body), push(t, a, a + 8, 1.0, 1.05), cx=1100))


def s_shelf(t):
    a = at("That's what the researchers think")
    body = ['<rect width="1920" height="1080" fill="#e9ded0"/>', '<rect x="200" y="760" width="1520" height="30" fill="#8a6d58"/>',
            '<rect x="200" y="460" width="1520" height="30" fill="#8a6d58"/>']
    new = pop(t, at("A new day leaves a mark") - 0.2, 0.4)
    for k in range(4):
        x = 260 + k * 200
        body.append(scaled(f'<rect x="{x}" y="250" width="170" height="210" rx="10" fill="#e0a43c" stroke="#b07a2a" stroke-width="6"/>'
                           + ICONS[k](x + 85, 350, 1.5), x + 85, 460, new))
    cp = ramp(t, at("A copy of yesterday") - 0.1, at("almost nothing") + 0.5)
    for k in range(6):
        x0 = 1100 + k * 100
        x = x0 + (1300 - x0) * cp
        hh = 210 * (1 - 0.85 * cp)
        body.append(f'<rect x="{x}" y="{760 - hh}" width="90" height="{hh}" rx="8" fill="#c9bfb2" stroke="#a39486" stroke-width="5" opacity="{1 - 0.6 * cp}"/>')
    body.append(text(560, 560, "NEW DAYS", 44, INK, weight=900))
    body.append(text(1340, 860, "COPIES", 44, INK, weight=900))
    return doc(cam("".join(body), push(t, a, a + 10, 1.0, 1.04)))


def s_holiday(t):
    a = at("They even asked people")
    body = ['<rect width="1920" height="1080" fill="#cfe9f0"/>', f'<circle cx="1650" cy="{170 + 6 * math.sin(t)}" r="80" fill="#f6d28b"/>',
            waves(t, 640, "#6fb2c4"), '<rect y="820" width="1920" height="260" fill="#ecd9a8"/>']
    sizes = [1.0, 0.7, 0.45, 0.28]
    sh = ramp(t, at("The end just flew") - 0.3, at("The end just flew") + 0.8)
    for k, sz in enumerate(sizes):
        s = 1 - (1 - sz) * sh if k else 1.0
        w, h = 340 * s, 240 * s
        x = 220 + sum(360 * (1 - (1 - z) * sh if j else 1.0) for j, z in enumerate(sizes[:k]))
        body.append(scaled(f'<rect x="{x}" y="{300 - h / 2}" width="{w}" height="{h}" fill="#ffffff" filter="url(#soft)"/>'
                           f'<rect x="{x + 12 * s}" y="{300 - h / 2 + 12 * s}" width="{w - 24 * s}" height="{h - 60 * s}" fill="#6fb2c4"/>'
                           f'<text x="{x + w / 2}" y="{300 + h / 2 - 16 * s}" text-anchor="middle" font-family="Anton" font-size="{34 * s}" fill="{INK}">DAY {k + 1}</text>',
                           x + w / 2, 300, pop(t, a + 0.3 + k * 0.3, 0.35)))
    body.append(scaled(pill(960, 1000, "BY DAY 3: A ROUTINE", 50, RED), 960, 980, pop(t, at("by day three"), 0.3)))
    return doc(cam("".join(body), push(t, a, a + 9, 1.0, 1.04)))


def s_ferry(t):
    a = at("Lena thinks about that ferry")
    body = ['<rect width="1920" height="1080" fill="#cfe9f0"/>', f'<circle cx="300" cy="200" r="80" fill="#f6d28b"/>', waves(t, 760, "#6fb2c4")]
    body.append('<rect x="300" y="620" width="1320" height="40" fill="#f6f1ea"/><rect x="300" y="660" width="1320" height="160" fill="#3f6f8a"/>')
    wind = 10 * math.sin(t * 4)
    body.append(f'<g transform="skewX({wind * 0.3})">' + char(LENA, 960, 500, 1.0, "happy", t, phase=0.2, look=0.5, clip=640, cid="fe") + '</g>')
    for k in range(5):
        x = ((t * 400 + k * 400) % 2200) - 140
        body.append(f'<path d="M{x},{200 + k * 70} q60,-20 120,0" stroke="#ffffff" stroke-width="6" fill="none" opacity="0.7"/>')
    body.append(scaled(pill(500, 150, "20 MINUTES", 48), 500, 130, pop(t, at("Twenty minutes"), 0.3)))
    body.append(scaled(pill(1420, 150, "= A WHOLE AFTERNOON", 48, RED), 1420, 130, pop(t, at("a whole afternoon") - 0.3, 0.3)))
    return doc(cam("".join(body), push(t, a, a + 6, 1.0, 1.05)))


def s_fall(t):
    a = at("And here's a strange one")
    f = ramp(t, at("scary free fall") - 0.2, at("scary free fall") + 1.6)
    body = [tower(t, f)]
    st = ramp(t, at("remembered it as longer") - 0.2, at("than it was") + 0.6)
    body.append(f'<g transform="translate(1520,420) scale({1 + 0.6 * st},1)">' + stopwatch(0, 0, 120, t, speed=0.6) + '</g>')
    body.append(scaled(pill(1520, 700, "IN MEMORY: LONGER", 44, RED), 1520, 680, pop(t, at("remembered it as longer"), 0.3)))
    body.append(scaled(pill(400, 300, "NO SLOW MOTION", 44), 400, 280, pop(t, at("didn't see anything in slow motion") - 0.3, 0.3)))
    body.append(scaled(anton(960, 1010, "IT STRETCHED IN THE MEMORY", 76, YELLOW), 960, 980, pop(t, at("It stretched in the memory"), 0.3)))
    return doc("".join(body))


def s_book(t):
    a = at("A psychologist wrote about this")
    body = ['<rect width="1920" height="1080" fill="#3a2f28"/>',
            '<path d="M300,200 Q960,160 960,220 Q960,160 1620,200 L1620,900 Q960,860 960,920 Q960,860 300,900 Z" fill="#efe1c4"/>',
            '<line x1="960" y1="220" x2="960" y2="920" stroke="#c9b48e" stroke-width="6"/>']
    for i in range(10):
        body.append(f'<line x1="380" y1="{300 + i * 55}" x2="{880 - (i * 37) % 120}" y2="{300 + i * 55}" stroke="#bfa985" stroke-width="10" stroke-linecap="round"/>')
    body.append(scaled(anton(1290, 330, "1890", 120, "#8a6d58", "#efe1c4", 0), 1290, 290, pop(t, at("back in 1890") if words_between(WORDS, "back in 1890") else a + 1, 0.3)))
    q = at("the years grow hollow")
    words = ["\u201cthe years", "grow hollow", "and collapse.\u201d"]
    for k, wd in enumerate(words):
        kk = pop(t, q + k * 0.45, 0.35)
        fly = 30 * math.sin(t * 1.5 + k)
        body.append(scaled(text(1290, 520 + k * 100 + fly * 0.3, wd, 62, "#5a3d2a", weight=900), 1290, 520 + k * 100, kk))
    body.append(scaled(pill(960, 1010, "HOLLOW.", 56, RED), 960, 990, pop(t, at("Hollow. That's the word"), 0.3)))
    return doc(cam("".join(body), push(t, a, a + 10, 1.0, 1.05)))


def s_honest(t):
    a = at("One honest note")
    body = ['<rect width="1920" height="1080" fill="#e4ddd2"/><rect y="880" width="1920" height="200" fill="#b9ad9d"/>']
    for k in range(5):
        x = 560 + k * 200
        body.append(f'<rect x="{x}" y="640" width="120" height="20" rx="6" fill="#8a6d58"/><rect x="{x + 10}" y="660" width="14" height="220" fill="#6b5240"/>'
                    f'<rect x="{x + 96}" y="660" width="14" height="220" fill="#6b5240"/><rect x="{x}" y="520" width="20" height="130" fill="#8a6d58"/>')
    gx = 960 + 300 * math.sin(t * 0.8)
    body.append(f'<g transform="translate({gx},420)"><circle r="150" fill="#ffffff" opacity="0.25" stroke="{INK}" stroke-width="20"/>'
                f'<line x1="105" y1="105" x2="230" y2="230" stroke="{INK}" stroke-width="34" stroke-linecap="round"/></g>')
    body.append(scaled(pill(960, 140, "SMALL STUDIES", 60, RED), 960, 120, pop(t, at("these were small studies") - 0.3, 0.3)))
    body.append(scaled(pill(960, 1010, "ONE REASON, NOT THE ONLY ONE", 44), 960, 990, pop(t, at("Nobody has proved"), 0.3)))
    return doc(cam("".join(body), push(t, a, a + 10, 1.0, 1.03)))


def board(t, n_on, starts) -> str:
    notes = [["ONE SMALL", "FIRST"], ["BREAK ONE", "ROUTINE"], ["MARK", "THE DAY"]]
    body = [kitchen(night=False), '<rect x="440" y="160" width="1040" height="760" rx="30" fill="#eef2f4" stroke="#c9cfd4" stroke-width="8"/>']
    for k in range(n_on):
        kk = pop(t, starts[k], 0.35)
        if kk > 0:
            x = 520 + k * 320
            body.append(scaled(sticky(x, 380, notes[k], rot=(-5, 3, -2)[k], w=280, h=260, size=40), x + 140, 510, kk))
    body.append(walker(LENA, 1660, 1040, 0.75, "happy", t, walking=False, look=-1))
    return "".join(body)


def s_tip1(t):
    a = at("So in January")
    body = [board(t, 1, [at("First, one small first")])]
    body.append(scaled(pill(300, 130, "JANUARY", 44), 300, 110, pop(t, a, 0.3)))
    fk = pop(t, at("The ferry, just on Fridays") - 0.2, 0.4)
    body.append(scaled(card_box(80, 640, 300, 300, ferry(230, 830, 0.42, t) + f'<rect x="100" y="850" width="260" height="30" fill="#4f8a9a"/>', 1, -3, "FRIDAYS"), 230, 790, fk))
    return doc(body and "".join(body))


def s_tip2(t):
    a = at("Second, she breaks one routine")
    j = talk("Since when do you eat outside", "Since when do you eat outside")
    ln = talk("Since Tuesday", "Since Tuesday")
    body = [park(t), bench()]
    body.append(char(LENA, 760, 690, 0.9, "happy", t, talk=ln, phase=0.3, look=1))
    jin = ramp(t, at("And Jess starts showing up") - 0.2, at("And Jess starts showing up") + 1.2)
    body.append(f'<g transform="translate({500 * (1 - jin)},0)">' + char(JESS, 1180, 690, 0.9, "happy", t, talk=j, phase=1.0, look=-1)
                + mug(1260, 760, 0.6, steam=True) + '</g>')
    body.append('<rect x="500" y="760" width="920" height="30" rx="10" fill="#8a6d58"/>')
    body.append(speech(1180, 330, "Since when do you eat outside?", pop(t, j[0], 0.3) * (1 if t < ln[0] + 0.2 else 0), size=40))
    body.append(speech(760, 330, "Since Tuesday.", pop(t, ln[0], 0.3), size=48))
    body.append(scaled(sticky(80, 80, ["BREAK ONE", "ROUTINE"], rot=-4, w=240, h=220, size=34), 200, 190, pop(t, a, 0.3)))
    return doc(cam("".join(body), push(t, a, a + 10, 1.0, 1.03)))


def s_tip3(t):
    a = at("Third, she marks the day")
    body = [bedroom(0.3), char(LENA, 760, 640, 1.0, "calm", t, phase=0.4, look=1),
            '<path d="M330,760 Q860,700 1390,760 L1390,950 L330,950 Z" fill="#4b4f72"/>']
    n = 1 + int(5 * ramp(t, a + 1.0, a + 6))
    body.append(notebook(980, 620, 0.7, n))
    for k in range(int(6 * ramp(t, at("One photo") - 0.2, at("hold on to") + 0.5))):
        body.append(f'<rect x="{1500}" y="{140 + k * 110}" width="140" height="100" fill="#ffffff" stroke="#c9cfd4" stroke-width="4"/>'
                    f'<rect x="{1510}" y="{150 + k * 110}" width="120" height="62" fill="{["#6fb2c4", "#7fa877", "#e0a43c", "#c9736b", "#9fb8c9", "#e0552b"][k]}"/>')
    body.append(scaled(sticky(80, 80, ["MARK", "THE DAY"], rot=-4, w=240, h=220, size=34), 200, 190, pop(t, a, 0.3)))
    return doc(cam("".join(body), push(t, a, a + 8, 1.0, 1.04)))


def s_march(t):
    a = at("By March")
    body = ['<rect width="1920" height="1080" fill="#e9ded0"/>', notebook(200, 320, 1.1, 16, pop(t, a, 0.4))]
    cal = wall_cal(1400, 300, "MARCH", 1.4)
    ik = ramp(t, at("feels like a real month") - 1.0, at("feels like a real month") + 0.5)
    for k in range(10):
        r, c = divmod(k, 5)
        cal += scaled(ICONS[k % 4](1230 + c * 85, 470 + r * 90, 0.8), 1230 + c * 85, 470 + r * 90, pop(t, at("feels like a real month") - 1.0 + k * 0.1, 0.3))
    body.append(cal)
    body.append(scaled(pill(960, 150, "60 LINES", 56), 960, 130, pop(t, at("sixty lines"), 0.3)))
    body.append(scaled(anton(960, 1000, "A REAL MONTH", 90, YELLOW), 960, 970, ik))
    return doc(cam("".join(body), push(t, a, a + 6, 1.0, 1.04)))


def s_december(t):
    a = at("Next December, Jess tries")
    j = talk("Okay. What did you actually", "do this year")
    ln = talk("Do you have ten minutes", "Do you have ten minutes")
    body = [lunch_room(), 
            clip_below(char(LENA, 640, 640, 1.0, "happy", t, talk=ln, phase=0.4, look=1)
                       + char(JESS, 1280, 640, 1.0, "happy", t, talk=j, phase=1.1, look=-1), 820, "de"), table_front(), jar(960, 700, 0.45, 14, t)]
    body.append(speech(1280, 330, "What did you actually do this year?", pop(t, j[0], 0.3) * (1 if t < ln[0] + 0.2 else 0), size=38))
    body.append(speech(640, 330, "Do you have ten minutes?", pop(t, ln[0], 0.3), size=44))
    body.append(scaled(pill(300, 130, "NEXT DECEMBER", 44), 300, 110, pop(t, a, 0.3)))
    return doc(cam("".join(body), push(t, a, a + 8, 1.0, 1.04)))


def s_fuller(t):
    a = at("Her year wasn't longer")
    body = [street(t, (t - a) * 150), '<rect width="1920" height="1080" fill="#ffffff" opacity="0.25"/>', snow(t, 40)]
    body.append(walker(LENA, 900, 930, 0.72, "happy", t, walking=True, look=1))
    body.append(f'<circle cx="980" cy="760" r="{40 + 6 * math.sin(t * 3)}" fill="{GLOW}" opacity="0.6"/>')
    body.append(scaled(anton(960, 220, "NOT LONGER.", 90, "#ffffff"), 960, 190, pop(t, at("Her year wasn't longer"), 0.3)))
    body.append(scaled(anton(960, 340, "FULLER.", 120, YELLOW), 960, 300, pop(t, at("It was fuller"), 0.3)))
    return doc("".join(body))


def s_follow(t):
    a = at("If you've ever lost a whole year")
    body = ['<rect width="1920" height="1080" fill="#262b3d"/>', snow(t, 20, dark=True), jar(1300, 560, 1.4, 14, t),
            char(LENA, 600, 800, 1.1, "happy", t, phase=0.3, look=0)]
    return doc(cam("".join(body), push(t, a, a + 6, 1.0, 1.04)))


def s_endcard(t):
    a = at("And if your nights")
    body = ['<rect width="1920" height="1080" fill="#161a22"/>', f'<circle cx="1420" cy="540" r="{380 + 10 * math.sin(t * 2)}" fill="#ffcf8a" opacity="0.08"/>',
            '<rect x="200" y="300" width="880" height="495" rx="24" fill="#0e1015" stroke="#3a3f55" stroke-width="6"/>',
            text(640, 560, "\u25b6", 120, "#3a3f55", weight=900)]
    body.append(char(LENA, 1440, 760, 1.05, "calm", t, phase=0.3, look=-1))
    body.append(held_phone(1440, 880, 0.9, strong=True))
    body.append(digital(1440, 200, 0.8, "1:14"))
    return doc("".join(body))


# (scene, function, phrase where it starts) in script order
SCENES = [
    ("blink", s_blink, None), ("jar", s_jar, "Out of the whole year"), ("why", s_why, "She just doesn't know why"),
    ("question", s_question, "Why does time speed up"), ("suspect", s_suspect, "Researchers have a surprising suspect"),
    ("viewers", _new("viewers"), "Maybe you know this"), ("montage", s_montage, "Here's Lena's year"), ("photos", s_photos, "She opens her photos"),
    ("lunch", _new("lunch"), "At lunch, her friend Jess"), ("months", s_months, "She tries May"), ("digits", s_digits, "Researchers tried a tiny version"),
    ("shrink", s_shrink, "Afterwards"), ("bus", s_bus, "On the bus home"), ("snail", s_snail, "But wait. That's strange"),
    ("clocks", s_clocks, "Here's the twist"), ("car", s_car, "Which brings us back"), ("days", s_days, "Monday, a ferry"),
    ("jarfull", s_jarfull, "It wasn't a good week"), ("shelf", s_shelf, "That's what the researchers think"),
    ("holiday", s_holiday, "They even asked people"), ("ferry", s_ferry, "Lena thinks about that ferry"), ("fall", s_fall, "And here's a strange one"),
    ("book", s_book, "A psychologist wrote about this"), ("honest", s_honest, "One honest note"), ("tip1", s_tip1, "So in January"),
    ("tip2", _new("tip2"), "Second, she breaks one routine"), ("tip3", s_tip3, "Third, she marks the day"), ("march", s_march, "By March"),
    ("december", s_december, "Next December, Jess tries"), ("fuller", _new("fuller"), "Her year wasn't longer"),
    ("follow", s_follow, "If you've ever lost a whole year"), ("endcard", s_endcard, "And if your nights"),
]
FN = {n: f for n, f, _ in SCENES}


def windows() -> dict[str, tuple[float, float]]:
    starts = [0.0 if ph is None else at(ph) for _, _, ph in SCENES]
    out = {}
    for k, (n, _, _) in enumerate(SCENES):
        a = max(0.0, starts[k] - 0.9)
        b = (starts[k + 1] if k + 1 < len(SCENES) else END + 0.5) + 1.2
        out[n] = (a, b)
    return out


def _render(name: str) -> str:
    a, b = windows()[name]
    DST.mkdir(parents=True, exist_ok=True)
    render_animation(lambda t: brand(FN[name](t), MOOD.get(name)), a, b, DST / f"{name}.png", w=W, h=H)
    return name


def stills(names=None) -> Path:
    from PIL import Image
    names = names or [n for n, _, _ in SCENES]
    win = windows()
    tmp = DST / "_stills"
    tmp.mkdir(parents=True, exist_ok=True)
    ims = []
    for n in names:
        a, b = win[n]
        tt = a + 0.9 + (b - a - 2.1) * 0.75
        render_svg(brand(FN[n](tt), MOOD.get(n)), tmp / f"{n}.png", W, H)
        ims.append(Image.open(tmp / f"{n}.png").convert("RGB").resize((384, 216)))
    cols = 6
    sheet = Image.new("RGB", (cols * 392, ((len(ims) + cols - 1) // cols) * 224), "white")
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % cols) * 392, (i // cols) * 224))
    sheet.save(tmp / "sheet.png")
    return tmp / "sheet.png"


def directives() -> str:
    return "\n".join(f"{n}: <!-- image: illustrations/anim/{n}.png" + (f" | from: {ph}" if ph else "") + " -->" for n, _, ph in SCENES)


if __name__ == "__main__":
    cmd, rest = (sys.argv[1], sys.argv[2:]) if len(sys.argv) > 1 else ("stills", [])
    if cmd == "stills":
        print(stills(rest or None))
    elif cmd == "render":
        with ProcessPoolExecutor(3) as ex:
            for n in ex.map(_render, rest or [n for n, _, _ in SCENES]):
                print("rendered", n, flush=True)
    elif cmd == "directives":
        print(directives())
