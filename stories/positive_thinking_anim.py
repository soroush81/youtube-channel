"""Video 9 "Why Positive Thinking Doesn't Work (And What Does)": animated version (script v007, tempo 1.25).

Owner, 2026-12-17/19: "بکنش الان" (animate it), shorter research without researcher names, new writing standard.
Same look as Short k v2 (owner-approved): illustration-kit characters at normal size in full environments, small open
eyes with blinks, talking mouths, moving objects. 16:9, one frame function per scene on the narration clock.

Run:  python stories/positive_thinking_anim.py stills [scene ...]   -> contact sheet of poster frames
      python stories/positive_thinking_anim.py render [scene ...]   -> <scene>.anim.mp4 next to illustrations/<scene>.png
      python stories/positive_thinking_anim.py directives            -> image directives for the script
"""
from __future__ import annotations

import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.illustration_kit import EMBER, figure, render_svg, svg_doc  # noqa: E402
from modules.svg_anim import ease, pop, ramp, render_animation, scaled, words_between  # noqa: E402
from stories.adhd_just_focus import sticky  # noqa: E402
from stories.k_short_v2 import head  # noqa: E402
from stories.positive_thinking import BREAD, JESS, NORA, STRANGER, dream_cloud, loaf, mini_bakery  # noqa: E402
from stories.why_we_stay_up_late import (INK, LENA, MUTED, bedroom, clip_below, desk, held_phone, kitchen, laptop,  # noqa: E402
                                         mug, office, text, up)

ROOT = Path(__file__).resolve().parent.parent
PRJ = ROOT / "data" / "projects" / "positive-thinking"
DST = PRJ / "visuals" / "illustrations" / "anim"
W, H = 1920, 1080
WORDS = json.loads((PRJ / "audio" / "manifest.json").read_text())["words"]
END = WORDS[-1]["end"]
YELLOW = "#f2d16b"
RED = "#e0552b"


def at(phrase: str) -> float:
    sp = words_between(WORDS, phrase)
    if not sp:
        raise KeyError(phrase)
    return sp[0]


def span(phrase: str) -> tuple[float, float]:
    sp = words_between(WORDS, phrase)
    if not sp:
        raise KeyError(phrase)
    return sp


# ----------------------------------------------------------------------------------- drawing helpers
def doc(*parts) -> str:
    vig = ('<defs><radialGradient id="vig" cx="0.5" cy="0.5" r="0.75"><stop offset="0.6" stop-color="#000" stop-opacity="0"/>'
           '<stop offset="1" stop-color="#000" stop-opacity="0.45"/></radialGradient>'
           '<filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="8" stdDeviation="12" '
           'flood-color="#000" flood-opacity="0.25"/></filter></defs>')
    return svg_doc(vig + "".join(parts) + f'<rect width="{W}" height="{H}" fill="url(#vig)"/>', W, H)


def cam(body: str, k: float = 1.0, cx: float = W / 2, cy: float = H / 2, dx: float = 0, dy: float = 0) -> str:
    return f'<g transform="translate({cx + dx},{cy + dy}) scale({k}) translate({-cx},{-cy})">{body}</g>'


def push(t: float, a: float, b: float, k0: float = 1.0, k1: float = 1.06) -> float:
    return k0 + (k1 - k0) * ramp(t, a, b)


def anton(x, y, s, size=90, col="#ffffff", stroke=INK, sw=12) -> str:
    return (f'<text x="{x}" y="{y}" text-anchor="middle" font-family="Anton" font-size="{size}" fill="{col}" '
            f'stroke="{stroke}" stroke-width="{sw}" style="paint-order:stroke">{s}</text>')


def pill(x, y, s, size=48, bgc="#14161a", col="#ffffff") -> str:
    w = len(s) * size * 0.58 + 80
    return (f'<rect x="{x - w / 2}" y="{y - size - 10}" width="{w}" height="{size + 40}" rx="{(size + 40) / 2}" fill="{bgc}" opacity="0.9"/>'
            + text(x, y + 4, s, size, col, weight=900))


def char(p, x, y, s, expr, t, *, talk=None, phase=0.0, look=0.0, bob=3.0, tears=0.0, clip=None, cid="c") -> str:
    """Upper body (illustration_kit.up geometry: shoulder line y, scale s) with open eyes, blinks, breathing."""
    dy = bob * math.sin(t * 2.1 + phase)
    body = up(p, x, y, s, "calm") + head(x, y, s, p, expr, t, talk=talk, blink_phase=phase, look=look, tears=tears)
    if p.get("hair_style") == "curly":   # head() redraws only short/long/bun hair: add the curls back on top
        hx, hy, r = x, y - 92 * s, 64 * s
        body += "".join(f'<circle cx="{hx + r * 0.95 * math.cos(a)}" cy="{hy - 6 * s + r * 0.95 * math.sin(a)}" r="{20 * s}" fill="{p["hair"]}"/>'
                        for a in [math.pi * (1.0 + k / 7) for k in range(8)])
    g = f'<g transform="translate(0,{dy:.2f})">{body}</g>'
    return clip_below(g, clip, cid) if clip else g


def walker(p, x, ground, s, expr, t, walking=True, look=0.0, phase=0.0) -> str:
    step = abs(math.sin(t * 7)) * 10 * s if walking else 0
    y = ground - 760 * s
    return (f'<g transform="translate(0,{-step:.1f})">' + figure(x, ground, s, p, "calm", arms="down")
            + head(x, y, s, p, expr, t, blink_phase=phase, look=look) + '</g>')


def bubble_puffs(cx, cy, w, h, k=1.0, col="#f2e6d8") -> str:
    return scaled(dream_cloud(cx, cy, w, h, "", 1.0).replace("#f2e6d8", col), cx, cy, k)


def dream(cx, cy, w, h, inner, k=1.0, trail=None) -> str:
    """Dream bubble that pops in with scale k; trail = (x, y) of the dreamer's head for the small dots."""
    if k <= 0.01:
        return ""
    dots = ""
    if trail:
        tx, ty = trail
        dots = "".join(f'<circle cx="{tx + (cx - tx) * f}" cy="{ty + (cy + h / 2 - ty) * f}" r="{r}" fill="#f2e6d8" opacity="0.9"/>'
                       for f, r in ((0.35, 12), (0.6, 18)))
    return dots + scaled(dream_cloud(cx, cy, w, h, inner), cx, cy, k)


def speech(x, y, s, k, w=None, size=44, tail="down") -> str:
    if k <= 0.01:
        return ""
    w = w or len(s) * size * 0.55 + 80
    h = size + 50
    tl = (f'<path d="M{x - 20},{y + h / 2 - 4} l-10,44 l50,-44 Z" fill="#ffffff"/>' if tail == "down" else
          f'<path d="M{x - 20},{y - h / 2 + 4} l-10,-44 l50,44 Z" fill="#ffffff"/>')
    body = (f'<g filter="url(#soft)"><rect x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}" rx="{h / 2}" fill="#ffffff"/>{tl}</g>'
            + text(x, y + size * 0.35, s, size, INK, weight=900))
    return scaled(body, x, y, k)


def phone_glow_bed(t, face, talk=None, lit=0.0, phase=0.0, look=0.0) -> str:
    """Nora sitting up in bed at night with her phone (bed top ~700)."""
    out = [bedroom(lit), char(NORA, 860, 640, 1.0, face, t, talk=talk, phase=phase, look=look)]
    out.append(held_phone(860, 760, 1.05, strong=True))
    out.append('<path d="M330,760 Q860,700 1390,760 L1390,950 L330,950 Z" fill="#4b4f72"/>'
               '<path d="M330,760 Q860,700 1390,760" stroke="#5d6188" stroke-width="14" fill="none"/>')
    return "".join(out)


def bed_only(t, face, phone=False, lying=False, phase=0.0) -> str:
    out = [bedroom(0.0)]
    if lying:
        dy = 2.5 * math.sin(t * 1.4)
        out.append(f'<ellipse cx="760" cy="{650 + dy}" rx="210" ry="70" fill="#e8e1ee"/>')
        out.append(f'<g transform="rotate(-80 760 {600 + dy})">' + head(760, 690 + dy, 0.95, NORA, face, t, blink_phase=phase) + '</g>')
        out.append(f'<path d="M500,{690 + dy} Q900,{640 + dy} 1400,700 L1400,950 L480,950 Z" fill="#4b4f72"/>')
    else:
        out.append(char(NORA, 860, 640, 1.0, face, t, phase=phase))
        if phone:
            out.append(held_phone(860, 760, 1.05, strong=True))
        out.append('<path d="M330,760 Q860,700 1390,760 L1390,950 L330,950 Z" fill="#4b4f72"/>')
    return "".join(out)


def digital(x, y, s, label, col="#ff8a5c") -> str:
    return (f'<rect x="{x - 150 * s}" y="{y - 65 * s}" width="{300 * s}" height="{130 * s}" rx="{22 * s}" fill="#0e1015"/>'
            f'<text x="{x}" y="{y + 30 * s}" text-anchor="middle" font-family="Anton" font-size="{90 * s}" fill="{col}">{label}</text>')


def lunch_room() -> str:
    return ('<rect width="1920" height="1080" fill="#e7d6c3"/><rect y="860" width="1920" height="220" fill="#b48a66"/>'
            '<rect x="1300" y="140" width="460" height="380" rx="8" fill="#a9c3d6" stroke="#8a6d58" stroke-width="14"/>'
            '<rect x="160" y="160" width="300" height="200" rx="8" fill="#c9736b"/><path d="M175,345 L255,260 L320,315 L445,215 L445,345 Z" fill="#f2d9b0"/>')


def table_front() -> str:
    return ('<rect x="380" y="810" width="1160" height="34" rx="12" fill="#8a6d58"/>'
            '<rect x="930" y="844" width="60" height="236" fill="#6b5240"/>' + mug(560, 810, 0.8, steam=False) + mug(1360, 810, 0.8, steam=False))


def street(t, scroll=0.0) -> str:
    out = ['<rect width="1920" height="1080" fill="#cfe0ea"/><circle cx="1650" cy="160" r="70" fill="#f6d28b"/>']
    cols = ["#d8b4a0", "#b9c9a8", "#e3cf9e", "#c4b3cf", "#a9c3d6"]
    for k in range(8):
        x = k * 330 - scroll % 330 - 100
        out.append(f'<rect x="{x}" y="{220 + (k * 37) % 90}" width="310" height="{640 - (k * 37) % 90}" fill="{cols[k % 5]}"/>'
                   f'<rect x="{x + 40}" y="{330 + (k * 37) % 90}" width="90" height="110" fill="#f6f1ea" opacity="0.7"/>'
                   f'<rect x="{x + 180}" y="{330 + (k * 37) % 90}" width="90" height="110" fill="#f6f1ea" opacity="0.7"/>')
    out.append('<rect y="860" width="1920" height="220" fill="#a39486"/><rect y="850" width="1920" height="16" fill="#8a7d70"/>')
    return "".join(out)


def shop_front(x, y, sign_k=0.0, t=0.0) -> str:
    out = [f'<rect x="{x}" y="{y}" width="760" height="560" fill="#e9dccb"/>',
           f'<path d="M{x - 30},{y + 40} L{x + 790},{y + 40} L{x + 760},{y - 40} L{x},{y - 40} Z" fill="#6b8f71"/>',
           f'<rect x="{x + 60}" y="{y + 110}" width="420" height="330" fill="#a9c3d6" stroke="#6b5240" stroke-width="12"/>',
           f'<rect x="{x + 540}" y="{y + 110}" width="170" height="450" fill="#8a6d58"/>']
    if sign_k > 0:
        out.append(scaled(f'<rect x="{x + 110}" y="{y + 180}" width="320" height="190" fill="#ffffff" stroke="{INK}" stroke-width="6"/>'
                          + text(x + 270, y + 250, "COMING SOON", 40, RED, weight=900) + text(x + 270, y + 320, "A CAFÉ", 64, INK, weight=900),
                          x + 270, y + 275, sign_k))
    return "".join(out)


def chalkboard(boxes_on=0, t=0.0, labels=("PICTURE IT", "THE OBSTACLE", "IF... THEN...")) -> str:
    out = ['<rect width="1920" height="1080" fill="#e4ddd2"/><rect y="900" width="1920" height="180" fill="#b9ad9d"/>',
           '<rect x="210" y="110" width="1500" height="640" rx="18" fill="#2f4a3e" stroke="#8a6d58" stroke-width="22"/>']
    for k in range(3):
        x = 330 + k * 450
        on = k < boxes_on
        out.append(f'<rect x="{x}" y="250" width="360" height="360" rx="24" fill="none" stroke="{"#f2e6d8" if on else "#7f998b"}" '
                   f'stroke-width="8" stroke-dasharray="{"0" if on else "22 16"}"/>')
        out.append(f'<text x="{x + 180}" y="215" text-anchor="middle" font-family="Anton" font-size="56" fill="{"#f2e6d8" if on else "#7f998b"}">{k + 1}</text>')
        out.append(text(x + 180, 680, labels[k], 40, "#f2e6d8" if on else "#7f998b", weight=900))
    return "".join(out)


def wall_in_bubble(cx, cy, k) -> str:
    """Bricks rising inside a dream bubble (k: 0..1 built)."""
    out = []
    rows = 5
    for r in range(rows):
        if r / rows >= k:
            break
        yy = cy + 90 - r * 44
        off = 0 if r % 2 else 40
        for c in range(4):
            out.append(f'<rect x="{cx - 170 + off + c * 84}" y="{yy}" width="78" height="38" rx="4" fill="#b5523b" stroke="#7a3022" stroke-width="3"/>')
    return "".join(out)


def tick_marks(x, y, n, per_row=20, size=14) -> str:
    out = []
    for i in range(n):
        r, c = divmod(i, per_row)
        out.append(f'<line x1="{x + c * size * 1.5}" y1="{y + r * size * 2.4}" x2="{x + c * size * 1.5}" y2="{y + r * size * 2.4 + size * 1.8}" '
                   f'stroke="#f2e6d8" stroke-width="4" stroke-linecap="round"/>')
    return "".join(out)


def fridge(x, y, notes, t) -> str:
    out = [f'<rect x="{x}" y="{y}" width="430" height="760" rx="30" fill="#eef2f4" stroke="#c9cfd4" stroke-width="8"/>',
           f'<line x1="{x}" y1="{y + 270}" x2="{x + 430}" y2="{y + 270}" stroke="#c9cfd4" stroke-width="8"/>',
           f'<rect x="{x + 370}" y="{y + 120}" width="16" height="110" rx="8" fill="#c9cfd4"/>',
           f'<rect x="{x + 370}" y="{y + 330}" width="16" height="170" rx="8" fill="#c9cfd4"/>']
    for k, (lines, kk) in enumerate(notes):
        if kk <= 0.01:
            continue
        nx, ny = x + 40 + (k % 2) * 180, y + 300 + (k // 2) * 200 + (k % 2) * 30
        out.append(scaled(sticky(nx, ny, lines, rot=(-5, 4, -2)[k % 3], w=170, h=160, size=28), nx + 85, ny + 80, kk))
    return "".join(out)


# ----------------------------------------------------------------------------------- scenes
def s_quit(t):
    a = 0.0
    k = pop(t, 0.6, 0.5)
    tear = ramp(t, at("quit") - 0.1, at("quit") + 0.8)
    inner = (f'<g transform="translate(1180,250)">'
             f'<g transform="translate({-60 - 90 * tear},0) rotate({-25 * tear})"><rect x="-80" y="-110" width="160" height="210" fill="#ffffff" stroke="{INK}" stroke-width="5"/>'
             + text(0, -50, "I QUIT", 34, RED, weight=900) + '</g>'
             f'<g transform="translate({60 + 90 * tear},0) rotate({25 * tear})"><rect x="-80" y="-110" width="160" height="210" fill="#ffffff" stroke="{INK}" stroke-width="5"/></g>'
             + "".join(f'<rect x="{-200 + i * 47}" y="{-150 + ((t * 120 + i * 53) % 260)}" width="14" height="24" fill="{["#e0552b", "#f2d16b", "#4f8a9a", "#8aa37b"][i % 4]}" '
                       f'transform="rotate({(t * 200 + i * 40) % 360} {-193 + i * 47} {-138 + ((t * 120 + i * 53) % 260)})" opacity="{tear}"/>' for i in range(9))
             + '</g>')
    nights = int(1 + 729 * ease((t - at("every") + 0.2) / 2.2)) if t > at("every") - 0.2 else (2 if t > at("before") else 1)
    body = [phone_glow_bed(t, "happy" if t > 1.0 else "calm", phase=0.4), dream(1180, 250, 640, 400, inner, k, trail=(960, 520))]
    body.append(scaled(pill(300, 160, f"NIGHT {nights}", 52), 300, 140, pop(t, 1.6, 0.3)))
    return doc(cam("".join(body), push(t, a, 6.5, 1.0, 1.05)))


def s_pop(t):
    p_at = at("Out here")
    k = 1.0 if t < p_at else max(0.0, 1 - (t - p_at) / 0.18)
    body = [phone_glow_bed(t, "happy" if t < p_at else "shocked", phase=0.4)]
    body.append(dream(1180, 250, 640, 400, mini_bakery(1180, 250, 0.62), k, trail=(960, 520) if k > 0.5 else None))
    if p_at <= t < p_at + 0.6:
        u = (t - p_at) / 0.6
        body.append("".join(f'<circle cx="{1180 + math.cos(i) * 380 * u}" cy="{250 + math.sin(i) * 260 * u}" r="{18 * (1 - u)}" fill="#f2e6d8"/>' for i in range(14)))
        body.append(scaled(anton(1180, 290, "POP!", 140, YELLOW), 1180, 250, pop(t, p_at, 0.2) * (1 - u)))
    return doc(cam("".join(body), push(t, at("Only in"), p_at + 1, 1.0, 1.04)))


def s_alarm(t):
    a = at("the alarm")
    shake = 8 * math.sin(t * 60) if t < at("and she's") + 0.3 else 0
    body = [bedroom(0.5 * ramp(t, a - 0.3, a + 0.3)), '<rect x="1380" y="150" width="340" height="360" rx="8" fill="#ffd98a" opacity="0.35"/>']
    body.append(f'<g transform="translate({shake},0)">' + digital(960, 520, 2.0, "7:00") + '</g>')
    body.append("".join(f'<path d="M{960 + d * 350},{430 + i * 40} l{d * 60},{-20 + i * 20}" stroke="{RED}" stroke-width="10" stroke-linecap="round" opacity="{0.5 + 0.5 * math.sin(t * 20)}"/>'
                        for d in (-1, 1) for i in range(3)))
    body.append(scaled(anton(960, 300, "BEEP BEEP", 110, YELLOW), 960, 260, pop(t, a, 0.25)))
    return doc("".join(body))


def s_desk14(t):
    a = at("she's back")
    body = [office(), desk(300, 840, 1320), laptop(1180, 840, 0.95),
            char(NORA, 760, 640, 1.0, "tired" if False else "sad", t, phase=0.8, look=0.6, clip=840, cid="d14"),
            mug(480, 840, 0.9, steam=True)]
    body.append(scaled(f'<rect x="230" y="600" width="170" height="90" rx="10" fill="#14161a"/>' + text(315, 662, "DESK 14", 34, "#ffffff", weight=900),
                       315, 645, pop(t, at("fourteen") - 0.2, 0.3)))
    return doc(cam("".join(body), push(t, a - 0.4, a + 3, 1.0, 1.05)))


def s_posters(t):
    a = at("She's doing")
    labels = [("DREAM BIG", "Dream big.", 300, 260, -4, "#e0552b"), ("PICTURE IT", "Picture it.", 960, 200, 3, "#4f8a9a"),
              ("BELIEVE IT", "Believe it.", 1620, 260, -2, "#8aa37b")]
    body = ['<rect width="1920" height="1080" fill="#efe4d4"/><rect y="880" width="1920" height="200" fill="#b9ad9d"/>']
    for lab, ph, x, y, rot, c in labels:
        k = pop(t, at(ph) - 0.1, 0.35)
        body.append(scaled(f'<g transform="rotate({rot} {x} {y})"><rect x="{x - 220}" y="{y - 120}" width="440" height="240" rx="14" fill="{c}"/>'
                           f'<text x="{x}" y="{y + 30}" text-anchor="middle" font-family="Anton" font-size="78" fill="#ffffff">{lab}</text></g>', x, y, k))
    nod = 6 * math.sin(t * 6) if t < at("So why") else 0
    body.append(f'<g transform="translate(0,{nod})">' + char(NORA, 960, 780, 1.15, "happy", t, phase=0.2) + '</g>')
    return doc(cam("".join(body), push(t, a, a + 6, 1.0, 1.04)))


def s_question(t):
    a = at("So why")
    drop = ease((t - a) / 0.5)
    body = ['<rect width="1920" height="1080" fill="#efe4d4"/><rect y="880" width="1920" height="200" fill="#b9ad9d"/>',
            char(NORA, 960, 780, 1.15, "worried" if t > a + 0.4 else "happy", t, phase=0.2, look=-0.4)]
    qy = -200 + 520 * drop
    sq = 1 + 0.15 * max(0, math.sin(min(1, (t - a - 0.5) / 0.3) * math.pi)) if t > a + 0.5 else 1
    body.append(f'<g transform="translate(960,{qy}) scale(1,{1 / sq})">' + anton(0, 0, "?", 300, YELLOW, INK, 18) + '</g>')
    return doc(cam("".join(body), push(t, a, a + 4, 1.0, 1.06)))


def s_feeling(t):
    a = at("Researchers think")
    glow = ramp(t, at("the good feeling") - 0.3, at("the good feeling") + 0.8)
    body = [bedroom(0), f'<circle cx="960" cy="560" r="{360 + 30 * math.sin(t * 2)}" fill="#ffb36b" opacity="{0.15 + 0.35 * glow}"/>',
            char(NORA, 960, 700, 1.2, "happy", t, phase=0.3)]
    body.append('<path d="M330,820 Q960,760 1590,820 L1590,1080 L330,1080 Z" fill="#4b4f72"/>')
    body.append(scaled(pill(960, 160, "THE GOOD FEELING", 56, "#14161a", "#ffcf8a"), 960, 140, pop(t, at("the good feeling"), 0.35)))
    return doc(cam("".join(body), push(t, a, a + 6, 1.0, 1.05)))


def s_ifnote(t):
    a = at("One short sentence")
    word = at("with \"If.\"") if words_between(WORDS, "with \"If.\"") else at("starts with") + 0.7
    k = pop(t, a + 0.2, 0.45)
    shown = "If..." if t > word else ""
    body = ['<rect width="1920" height="1080" fill="#2a2f3a"/>', f'<circle cx="960" cy="540" r="420" fill="#ffcf5c" opacity="{0.08 + 0.05 * math.sin(t * 3)}"/>']
    body.append(scaled(sticky(760, 340, [shown] if shown else [" "], rot=-4, w=400, h=380, size=110), 960, 530, k))
    if t > word:
        body.append(scaled(anton(960, 940, "IT STARTS WITH \"IF\"", 70, YELLOW), 960, 910, pop(t, word, 0.3)))
    return doc(cam("".join(body), push(t, a, a + 8, 1.0, 1.08)))


def s_viewers(t):
    a = at("Maybe you have")
    out = [bedroom(0)]
    icons = [("guitar", 380), ("plane", 960), ("shop", 1540)]
    people = [dict(shirt="#c9736b", skin="#9a6444", hair="#1f1611", hair_style="short"), NORA,
              dict(shirt="#8aa37b", skin="#f1c9a5", hair="#a0522d", hair_style="bun")]
    for k, ((ic, x), p) in enumerate(zip(icons, people)):
        kk = pop(t, a + 0.3 + k * 0.7, 0.4)
        inner = {"guitar": f'<ellipse cx="{x}" cy="230" rx="70" ry="90" fill="#c9925e"/><rect x="{x - 12}" y="60" width="24" height="140" fill="#6b4a32"/><circle cx="{x}" cy="230" r="22" fill="#3a2a20"/>',
                 "plane": f'<path d="M{x - 120},250 L{x + 120},230 L{x + 140},250 L{x + 120},270 Z M{x - 10},240 L{x - 60},170 L{x - 30},170 L{x + 40},240 Z M{x - 10},260 L{x - 60},330 L{x - 30},330 L{x + 40},260 Z" fill="#4f8a9a"/>',
                 "shop": mini_bakery(x, 240, 0.38, "MINE")}[ic]
        out.append(dream(x, 240, 420, 290, inner, kk, trail=(x, 520)))
        out.append(char(p, x, 760, 0.85, "happy", t, phase=k))
        out.append(f'<path d="M{x - 250},850 Q{x},800 {x + 250},850 L{x + 250},1080 L{x - 250},1080 Z" fill="#4b4f72"/>')
    out.append(scaled(pill(960, 1010, "YOU HAVEN'T TAKEN STEP ONE", 44), 960, 990, pop(t, at("You just haven't"), 0.3)))
    return doc(cam("".join(out), push(t, a, a + 8, 1.0, 1.04)))


def s_night(t):
    a = at("Here's Nora's night.")
    body = [phone_glow_bed(t, "happy", phase=0.4, look=0.3)]
    body.append(digital(1560, 760, 0.8, "11:00"))
    items = [("She names", "SOURDOUGH \"ROSIE\""), ("She picks", "NORA'S")]
    for k, (ph, lab) in enumerate(items):
        t0 = at(ph)
        if t > t0:
            u = min(1.0, (t - t0) / 3.0)
            y = 560 - 380 * ease(u)
            x = 640 + k * 560
            out = (f'<g opacity="{1 - max(0, u - 0.8) * 5}"><rect x="{x - 170}" y="{y - 60}" width="340" height="110" rx="16" fill="#ffffff" filter="url(#soft)"/>'
                   + text(x, y + 14, lab, 40 if k else 34, RED if k else INK, weight=900) + '</g>')
            body.append(out)
    return doc(cam("".join(body), push(t, a, a + 8, 1.0, 1.05)))


def s_best(t):
    a = at("She hears a stranger")
    ln = span("This is the best thing")
    talk = (ln[0], at("eaten.") + 0.4)
    k = pop(t, a, 0.4)
    inner = ('<rect x="880" y="60" width="600" height="380" rx="40" fill="#ffe6c9"/>'
             + char(STRANGER, 1180, 360, 0.75, "happy", t, talk=talk, phase=1.0, clip=430, cid="bs") + loaf(1080, 420, 0.8))
    body = [phone_glow_bed(t, "happy", phase=0.4), dream(1180, 250, 640, 400, inner, k, trail=(960, 520))]
    body.append(speech(1180, 520 if False else 560, "\"Best thing I've ever eaten!\"", pop(t, ln[0] + 0.2, 0.3), size=36))
    return doc(cam("".join(body), push(t, a, a + 5, 1.0, 1.05)))


def s_asleep(t):
    a = at("She falls asleep")
    fill = ramp(t, a + 0.3, a + 2.4)
    body = [bed_only(t, "happy", lying=True)]
    body.append('<rect x="560" y="300" width="560" height="70" rx="35" fill="#2a2f3a" stroke="#f2e6d8" stroke-width="6"/>'
                f'<rect x="570" y="310" width="{540 * fill}" height="50" rx="25" fill="#8aa37b"/>'
                + text(840, 352, f"{int(fill * 100)}%", 40, "#ffffff", weight=900))
    if fill >= 1:
        body.append(scaled(anton(840, 250, "DONE?", 90, YELLOW), 840, 220, pop(t, a + 2.4, 0.3)))
    body.append("".join(f'<text x="{1000 + i * 50 + 20 * math.sin(t * 2 + i)}" y="{560 - ((t * 40 + i * 50) % 150)}" font-family="Anton" font-size="{40 + i * 10}" fill="#f2e6d8" opacity="0.7">z</text>' for i in range(3)))
    return doc("".join(body))


def s_lunch(t):
    a = at("Monday lunch.")
    j = (at("Did you call"), at("corner?") + 0.4)
    n = (at("Not yet."), at("Soon.\"") + 0.4) if words_between(WORDS, "Soon.\"") else (at("Not yet."), at("Not yet.") + 1.4)
    lean = 30 * ramp(t, at("Jess leans") - 0.2, at("Jess leans") + 0.6)
    body = [lunch_room(), clip_below(char(NORA, 640, 640, 1.0, "worried" if t > j[1] else "calm", t, talk=n, phase=0.4, look=1)
                                     + f'<g transform="translate({-lean},0)">' + char(JESS, 1280, 640, 1.0, "calm", t, talk=j, phase=1.1, look=-1) + '</g>', 820, "lu"),
            table_front()]
    body.append(speech(1280, 330, "Did you call about the shop?", pop(t, j[0], 0.3) * (1 if t < n[0] else 0), size=40))
    body.append(speech(640, 330, "Not yet. Soon.", pop(t, n[0], 0.3), size=44))
    body.append(scaled(pill(300, 130, "MONDAY LUNCH", 44), 300, 110, pop(t, a, 0.3)))
    return doc(cam("".join(body), push(t, a, a + 9, 1.0, 1.04)))


def s_soon(t):
    a = at("Jess has been")
    body = ['<rect width="1920" height="1080" fill="#e7d6c3"/>']
    months = ["APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    for k, m in enumerate(months):
        x, y = 210 + (k % 5) * 375, 200 + (k // 5) * 420
        body.append(f'<rect x="{x - 150}" y="{y - 110}" width="300" height="320" rx="18" fill="#f6f1ea" stroke="#c9b8a4" stroke-width="6"/>'
                    f'<rect x="{x - 150}" y="{y - 110}" width="300" height="80" rx="18" fill="#c9736b"/>'
                    + text(x, y - 50, m, 46, "#ffffff", weight=900))
        kk = pop(t, a + 0.2 + k * 0.28, 0.22)
        body.append(scaled(f'<g transform="rotate({(-12, 8, -6, 10, -9)[k % 5]} {x} {y + 80})"><rect x="{x - 120}" y="{y + 30}" width="240" height="100" rx="12" fill="none" stroke="{RED}" stroke-width="10"/>'
                           f'<text x="{x}" y="{y + 110}" text-anchor="middle" font-family="Anton" font-size="78" fill="{RED}">SOON</text></g>', x, y + 80, kk * 1.0))
    return doc(cam("".join(body), push(t, a, a + 4, 1.0, 1.05)))


def s_firstlast(t):
    a = at("Nora isn't lazy.")
    day = (t - a) * 0.9
    dark = 0.5 + 0.5 * math.sin(day * 2 * math.pi - math.pi / 2)
    body = [office(), f'<rect width="1920" height="1080" fill="#0e1424" opacity="{0.55 * dark}"/>', desk(300, 840, 1320), laptop(1180, 840, 0.95),
            char(NORA, 760, 640, 1.0, "calm", t, phase=0.3, look=0.6, clip=840, cid="fl"),
            f'<rect x="1500" y="170" width="260" height="190" rx="8" fill="#f6f1ea" stroke="#9a8b7a" stroke-width="8"/>']
    import stories.why_we_stay_up_late as w
    hh = (8 + (t - a) * 6) % 24
    body.append(w.wall_clock(1630, 265, 80, hh, (t - a) * 360 % 60))
    body.append(scaled(pill(500, 160, "FIRST IN", 44), 500, 140, pop(t, at("the first one"), 0.3)))
    body.append(scaled(pill(500, 260, "LAST OUT", 44, RED), 500, 240, pop(t, at("the last one"), 0.3)))
    return doc("".join(body))


def s_dome(t):
    a = at("And here's the part")
    c = at("Out here, it could")
    crack = ramp(t, c, c + 0.6)
    body = ['<rect width="1920" height="1080" fill="#1e2433"/>']
    dome = (f'<path d="M1120,760 L1120,420 Q1400,120 1680,420 L1680,760 Z" fill="#bfe3ff" opacity="0.18" stroke="#dff1ff" stroke-width="6"/>'
            + mini_bakery(1400, 560, 0.5) + '<rect x="1080" y="760" width="640" height="40" rx="10" fill="#6b5240"/>'
            + f'<path d="M1180,420 Q1300,250 1450,240" stroke="#ffffff" stroke-width="10" fill="none" opacity="0.5"/>')
    body.append(f'<circle cx="1400" cy="520" r="{380 + 10 * math.sin(t * 2)}" fill="#ffcf5c" opacity="0.10"/>' + dome)
    body.append(scaled(pill(1400, 900, "IN HER HEAD, IT CAN'T FAIL", 40, "#14161a", "#ffcf8a"), 1400, 880, pop(t, at("in her head,") - 0.1, 0.3)))
    body.append(char(NORA, 560, 820, 1.25, "worried" if t > c - 0.5 else "calm", t, phase=0.6, look=1))
    if crack > 0:
        body.append(f'<g opacity="{crack}"><path d="M1260,440 l40,60 l-30,40 l50,70 M1540,420 l-30,70 l40,40" stroke="#ffffff" stroke-width="6" fill="none"/></g>')
        body.append(scaled(anton(1400, 150, "OUT HERE, IT COULD.", 72, "#ffffff"), 1400, 120, pop(t, c, 0.3)))
    return doc(cam("".join(body), push(t, a, a + 7, 1.0, 1.05)))


GRAD_COLS = ["#c9736b", "#4f8a9a", "#8aa37b", "#7a6fa8", "#d9a441"]


def grad_people(t, ground=900, s=0.62) -> list[str]:
    out = []
    for k in range(5):
        x = 260 + k * 350
        p = dict(shirt=GRAD_COLS[k], skin=["#f1c9a5", "#9a6444", "#e3b48c", "#c68a5e", "#f3cba8"][k],
                 hair=["#3b2618", "#1f1611", "#a0522d", "#1f1611", "#4a2c1d"][k], hair_style=["short", "curly", "long", "short", "bun"][k],
                 pants="#3a3f4f", shoes="#2a2420")
        out.append(walker(p, x, ground, s, "calm", t, walking=False, phase=k * 0.7))
        cy = ground - 760 * s - 150 * s
        out.append(f'<path d="M{x - 70 * s},{cy} l{70 * s},{-30 * s} l{70 * s},{30 * s} l{-70 * s},{26 * s} Z" fill="#1d222c"/>'
                   f'<line x1="{x + 60 * s}" y1="{cy}" x2="{x + 66 * s}" y2="{cy + 50 * s}" stroke="#d9a441" stroke-width="{5 * s}"/>')
    return out


def s_grads(t):
    a = at("Here's the strange part.")
    body = ['<rect width="1920" height="1080" fill="#dfe9f2"/><rect y="900" width="1920" height="180" fill="#b9c4cf"/>']
    body += grad_people(t)
    bright = [0.3, 1.0, 0.5, 0.85, 0.2]
    for k in range(5):
        x = 260 + k * 350
        kk = pop(t, at("young graduates") + k * 0.15, 0.35)
        if kk > 0:
            body.append(f'<circle cx="{x}" cy="220" r="{120 * kk}" fill="#ffcf5c" opacity="{0.25 * bright[k]}"/>')
            body.append(scaled(f'<circle cx="{x}" cy="220" r="95" fill="#f2e6d8" opacity="{0.35 + 0.65 * bright[k]}"/>'
                               + mini_bakery(x, 220, 0.18 + 0.12 * bright[k], "") * 0 + text(x, 238, "★" * max(1, round(bright[k] * 3)), 46, "#d98e5f", weight=900), x, 220, kk))
    cal = ramp(t, at("for two years") - 0.2, at("for two years") + 1.4)
    yrs = 2026 + int(2 * cal) if cal < 1 else 2028
    body.append(scaled(f'<rect x="1640" y="420" width="220" height="200" rx="16" fill="#ffffff" stroke="#c9b8a4" stroke-width="6"/>'
                       f'<rect x="1640" y="420" width="220" height="60" rx="16" fill="{RED}"/>' + text(1750, 465, "2 YEARS", 34, "#ffffff", weight=900)
                       + text(1750, 580, f"+{int(24 * cal)} mo", 52, INK, weight=900), 1750, 520, pop(t, at("for two years") - 0.2, 0.3)))
    return doc(cam("".join(body), push(t, a, a + 6, 1.0, 1.03)))


def s_fewer(t):
    a = at("The ones with")
    body = ['<rect width="1920" height="1080" fill="#dfe9f2"/>']
    body.append(char(dict(shirt="#4f8a9a", skin="#9a6444", hair="#1f1611", hair_style="curly"), 360, 760, 1.1, "happy", t, phase=0.4))
    body.append(f'<circle cx="360" cy="260" r="{170 + 8 * math.sin(t * 3)}" fill="#ffcf5c" opacity="0.35"/>'
                '<circle cx="360" cy="260" r="140" fill="#f2e6d8"/>' + text(360, 280, "★★★", 60, "#d98e5f", weight=900))
    rows = [("APPLICATIONS", "applications."), ("JOB OFFERS", "Got fewer offers."), ("MONEY", "Earned less money.")]
    for k, (lab, ph) in enumerate(rows):
        y = 250 + k * 250
        t0 = at(ph.split()[0] if k == 0 else ph)
        shrink = ramp(t, t0, t0 + 0.8)
        w = 900 * (1 - 0.55 * shrink)
        body.append(text(820, y - 30, lab, 46, INK, anchor="start", weight=900))
        body.append(f'<rect x="820" y="{y}" width="900" height="70" rx="35" fill="#c9d3dc"/><rect x="820" y="{y}" width="{w}" height="70" rx="35" fill="{RED if shrink > 0.05 else "#8aa37b"}"/>')
        if shrink > 0.3:
            body.append(scaled(anton(1780, y + 60, "↓", 90, RED, "#ffffff", 6), 1780, y + 30, pop(t, t0 + 0.2, 0.3)))
    return doc(cam("".join(body), push(t, a, a + 8, 1.0, 1.03)))


def s_crushes(t):
    a = at("Crushes,")
    body = ['<rect width="1920" height="1080" fill="#f3e3d3"/>']
    panels = [("Crushes,", "heart"), ("exams,", "exam"), ("surgery:", "bed")]
    for k, (ph, ic) in enumerate(panels):
        x = 330 + k * 630
        kk = pop(t, at(ph) - 0.15, 0.35)
        icon = {"heart": f'<path d="M{x},{560} C{x - 160},{460} {x - 120},{330} {x},{410} C{x + 120},{330} {x + 160},{460} {x},{560} Z" fill="#e8637f"/>',
                "exam": f'<rect x="{x - 110}" y="330" width="220" height="280" rx="10" fill="#ffffff" stroke="{INK}" stroke-width="6"/>'
                        + "".join(f'<rect x="{x - 80}" y="{380 + i * 50}" width="{160 - i * 20}" height="14" rx="7" fill="#a9b6c6"/>' for i in range(4)),
                "bed": f'<rect x="{x - 170}" y="470" width="340" height="80" rx="20" fill="#dfe9f2" stroke="#8a9aa8" stroke-width="6"/>'
                       f'<rect x="{x - 170}" y="380" width="30" height="200" fill="#8a9aa8"/><circle cx="{x - 90}" cy="450" r="40" fill="#f1c9a5"/>'}[ic]
        body.append(scaled(f'<rect x="{x - 280}" y="200" width="560" height="560" rx="30" fill="#ffffff" filter="url(#soft)"/>' + icon, x, 480, kk))
    rule = pop(t, at("the prettier") - 0.1, 0.35)
    body.append(scaled(pill(960, 960, "PRETTIER DREAM → LESS DONE", 52, "#14161a", "#ffcf8a"), 960, 940, rule))
    return doc("".join(body))


def s_steps(t):
    a = at("But believing")
    body = ['<rect width="1920" height="1080" fill="#e6efe2"/>']
    steps = ["PASSED THE TEST", "FIRST JOB", "MOVED CITIES"]
    for k, lab in enumerate(steps):
        x, y = 360 + k * 460, 900 - k * 170
        body.append(f'<rect x="{x - 200}" y="{y}" width="460" height="{1080 - y}" fill="#b9c9a8" stroke="#8aa37b" stroke-width="6"/>'
                    + text(x + 30, y + 70, lab, 34, INK, weight=900))
    climb = ramp(t, a + 0.3, at("not less.") + 0.2)
    k = min(2, int(climb * 3))
    gx, gy = 360 + 460 * climb * 2 + 30, 900 - 170 * min(2.0, climb * 2.2)
    body.append(walker(dict(shirt="#7a6fa8", skin="#c68a5e", hair="#1f1611", hair_style="short", pants="#3a3f4f", shoes="#2a2420"), gx, gy, 0.55, "happy", t, walking=climb < 1))
    body.append(scaled(pill(1500, 160, "MORE EFFORT", 56, "#2f5a3a"), 1500, 140, pop(t, at("more effort"), 0.3)))
    return doc("".join(body))


def s_saves(t):
    a = at("So hope isn't")
    sv = at("She saves it.")
    body = [phone_glow_bed(t, "happy", phase=0.4, look=0.2)]
    body.append(scaled(pill(960, 160, "HOPE ISN'T THE VILLAIN", 52), 960, 140, pop(t, a, 0.3) * (1 if t < at("Nora scrolls") else max(0, 1 - (t - at("Nora scrolls")) * 2))))
    n = 213 + (1 if t > sv + 0.2 else 0)
    body.append(scaled(f'<rect x="1260" y="300" width="380" height="140" rx="20" fill="#ffffff" filter="url(#soft)"/>'
                       + text(1450, 360, "SAVED ✓", 44, "#2f5a3a", weight=900) + text(1450, 415, f"{n} bakery videos", 30, MUTED, weight=800),
                       1450, 370, pop(t, sv, 0.3)))
    return doc(cam("".join(body), push(t, a, a + 6, 1.0, 1.04)))


def s_blanket(t):
    a = at("And here's the twist.")
    heavy = ramp(t, at("isn't the reward") - 0.2, at("isn't the reward") + 1.2)
    p = at("the problem.")
    body = [bedroom(0), f'<circle cx="960" cy="600" r="420" fill="#ffb36b" opacity="{0.35 * (1 - heavy)}"/>']
    sink = 50 * heavy
    body.append(f'<g transform="translate(0,{sink})">' + char(NORA, 960, 640, 1.0, "happy" if heavy < 0.5 else "tired" if False else "sad", t, phase=0.3) + '</g>')
    body.append(f'<path d="M300,{760 - 120 * heavy} Q960,{690 - 160 * heavy} 1620,{760 - 120 * heavy} L1620,1080 L300,1080 Z" fill="{"#c98a5e" if heavy < 0.5 else "#8a6d9a"}" opacity="0.98"/>')
    body.append(scaled(anton(960, 210, "THE PROBLEM?", 130, YELLOW), 960, 170, pop(t, p - 0.15, 0.3)))
    body.append(scaled(pill(960, 360, "THE TWIST", 50, RED), 960, 340, pop(t, a + 0.3, 0.3) * (1 if t < p - 0.2 else 0)))
    return doc(cam("".join(body), push(t, a, p + 1, 1.0, 1.08)))


def s_battery(t):
    a = at("In other experiments,")
    lvl = 1 - 0.7 * ramp(t, at("less energy.") - 0.6, at("less energy.") + 0.6)
    body = ['<rect width="1920" height="1080" fill="#e9e4f2"/>']
    body.append(char(dict(shirt="#d9a441", skin="#e3b48c", hair="#3b2618", hair_style="long"), 640, 820, 1.2, "happy" if lvl > 0.6 else "sad", t, phase=0.5))
    body.append(dream(640, 230, 520, 300, text(640, 250, "PERFECT FUTURE ★", 40, "#d98e5f", weight=900), pop(t, a + 0.4, 0.4), trail=(640, 600)))
    col = "#8aa37b" if lvl > 0.6 else ("#d9a441" if lvl > 0.4 else RED)
    body.append(f'<rect x="1220" y="330" width="460" height="230" rx="30" fill="none" stroke="{INK}" stroke-width="14"/><rect x="1680" y="400" width="30" height="90" rx="8" fill="{INK}"/>'
                f'<rect x="1240" y="350" width="{420 * lvl}" height="190" rx="18" fill="{col}"/>' + text(1450, 660, "ENERGY", 56, INK, weight=900))
    return doc("".join(body))


def s_gauge(t):
    a = at("In one,")
    dip = ramp(t, at("actually dropped.") - 0.5, at("actually dropped.") + 0.5)
    ang = math.radians(-30 - 90 * dip)
    body = ['<rect width="1920" height="1080" fill="#e9e4f2"/>',
            '<path d="M560,760 A400,400 0 0 1 1360,760" stroke="#c9d3dc" stroke-width="60" fill="none"/>',
            '<path d="M560,760 A400,400 0 0 1 760,413" stroke="#8aa37b" stroke-width="60" fill="none"/>',
            '<path d="M1160,413 A400,400 0 0 1 1360,760" stroke="#e0552b" stroke-width="60" fill="none"/>',
            f'<line x1="960" y1="760" x2="{960 + 330 * math.cos(ang + math.pi)}" y2="{760 + 330 * math.sin(ang + math.pi) * -1 if False else 760 - 330 * math.sin(-ang)}" stroke="{INK}" stroke-width="18" stroke-linecap="round"/>',
            '<circle cx="960" cy="760" r="34" fill="#14161a"/>', text(960, 900, "BLOOD PRESSURE", 60, INK, weight=900)]
    body.append(scaled(anton(960, 210, "DROPPED", 110, RED, "#ffffff", 10), 960, 180, pop(t, at("actually dropped."), 0.3)))
    return doc("".join(body))


def s_week(t):
    a = at("And those who")
    days = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
    body = ['<rect width="1920" height="1080" fill="#f3efe6"/>', '<rect x="160" y="180" width="1600" height="700" rx="30" fill="#ffffff" filter="url(#soft)"/>']
    done = [0, 2]
    for k, d in enumerate(days):
        x = 270 + k * 230
        body.append(text(x, 280, d, 44, MUTED, weight=900) + f'<rect x="{x - 80}" y="330" width="160" height="160" rx="20" fill="none" stroke="#c9b8a4" stroke-width="6"/>')
        if k in done and t > at("got less done") - 0.3 + done.index(k) * 0.4:
            body.append(scaled(f'<path d="M{x - 40},{410} l30,34 l56,-70" stroke="#2f5a3a" stroke-width="16" fill="none" stroke-linecap="round"/>', x, 410, pop(t, at("got less done") - 0.3 + done.index(k) * 0.4, 0.25)))
    body.append(dream(960, 700, 700, 260, text(960, 720, "THE PERFECT WEEK ★", 46, "#d98e5f", weight=900), pop(t, a + 0.2, 0.4)))
    return doc("".join(body))


def s_brain(t):
    a = at("Your brain")
    eat = ramp(t, at("a taste") - 0.2, at("a taste") + 0.8)
    lie = ramp(t, at("it relaxes") - 0.1, at("it relaxes") + 0.8)
    body = ['<rect width="1920" height="1080" fill="#f6dfe6"/><rect y="820" width="1920" height="260" fill="#e7bfcb"/>']
    bx, by = 860, 620 + 60 * lie
    rot = -80 * lie
    brain = (f'<g transform="rotate({rot} {bx} {by + 120})"><ellipse cx="{bx}" cy="{by}" rx="200" ry="150" fill="#f4a6b8" stroke="#c96a84" stroke-width="10"/>'
             f'<path d="M{bx - 120},{by - 30} q40,-60 80,0 q40,-60 80,0 q40,-60 80,0 M{bx - 140},{by + 40} q50,-40 100,0 q50,-40 100,0 q50,-40 100,0" stroke="#c96a84" stroke-width="8" fill="none"/>'
             + head(bx, by + 92 * 1.6 + 20, 1.6, dict(skin="#f4a6b8", hair="#c96a84", hair_style="none"), "happy" if eat > 0.5 else "calm", t)
             + '</g>')
    body.append(brain)
    cake_k = 1 - eat * 0.7
    body.append(f'<g transform="translate(1340,660) scale({cake_k})"><path d="M-150,60 L150,60 L0,-160 Z" fill="#ffb3c6" stroke="#c96a84" stroke-width="8"/>'
                + text(0, 30, "WIN", 56, "#b0304e", weight=900) + '</g>')
    if lie > 0.4:
        body.append(scaled(pill(960, 170, "WORK = DONE?", 56), 960, 150, pop(t, at("it relaxes") + 0.4, 0.3)))
    return doc("".join(body))


def s_zero(t):
    a = at("That's Nora at")
    body = [bed_only(t, "happy", lying=True), digital(1560, 760, 0.8, "11:00")]
    body.append(scaled(pill(560, 200, "TOTALLY RELAXED", 50, "#2f5a3a"), 560, 180, pop(t, at("Totally relaxed."), 0.3)))
    z = pop(t, at("Zero loaves."), 0.3)
    body.append(scaled(f'<rect x="1150" y="140" width="560" height="200" rx="24" fill="#14161a"/>' + loaf(1270, 290, 0.8)
                       + f'<text x="1530" y="300" text-anchor="middle" font-family="Anton" font-size="150" fill="{RED}">× 0</text>', 1430, 240, z))
    return doc("".join(body))


def s_walk(t):
    a = at("Then, one Saturday,")
    w = ramp(t, a - 0.3, a + 4.0)
    body = [street(t, scroll=w * 900), walker(NORA, 820, 930, 0.72, "calm", t, walking=w < 1, look=1)]
    body.append(scaled(pill(300, 130, "SATURDAY", 44), 300, 110, pop(t, a + 0.3, 0.3)))
    return doc("".join(body))


def s_sign(t):
    a = at("There's a sign")
    body = [street(t, 900), shop_front(700, 300, pop(t, at("Coming soon") - 0.2, 0.4), t)]
    body.append(walker(NORA, 470, 930, 0.72, "shocked" if t > at("Coming soon") + 0.3 else "calm", t, walking=False, look=1))
    body.append(scaled(pill(1080, 200, "SOMEONE ELSE'S", 54, RED), 1080, 180, pop(t, at("Someone else's."), 0.3)))
    return doc(cam("".join(body), push(t, a, a + 5, 1.0, 1.08), cx=1080, cy=500))


def phone_half(x0, p, expr, t, talk, phase, flip=False, night=True) -> str:
    out = [f'<rect x="{x0}" y="0" width="960" height="1080" fill="{"#262b3d" if night else "#e7d6c3"}"/>',
           f'<rect x="{x0 + (640 if not flip else 80)}" y="160" width="240" height="280" rx="8" fill="#1b2638" stroke="#3a3f55" stroke-width="12"/>',
           f'<circle cx="{x0 + 480}" cy="620" r="360" fill="#ffcf8a" opacity="0.10"/>',
           char(p, x0 + 480, 760, 1.2, expr, t, talk=talk, phase=phase, look=(1 if not flip else -1))]
    hx = x0 + 480 + (60 if not flip else -60) * 1.2
    out.append(f'<rect x="{hx - 22}" y="{760 - 160}" width="44" height="90" rx="10" fill="#14161a" transform="rotate({-15 if not flip else 15} {hx} {645})"/>')
    return "".join(out)


def s_call(t):
    a = at("That night,")
    n = (at("Two years!"), at("two years!\"") + 0.4) if words_between(WORDS, "two years!\"") else (at("Two years!"), at("A pause.") - 0.3)
    body = [phone_half(0, NORA, "angry" if n[0] <= t <= n[1] else "sad", t, n, 0.3),
            phone_half(960, JESS, "calm", t, None, 1.1, flip=True), '<rect x="955" y="0" width="10" height="1080" fill="#14161a"/>']
    body.append(speech(480, 200, "Two years!", pop(t, n[0], 0.3), size=60))
    return doc("".join(body))


def s_jessline(t):
    a = at("A pause.")
    j = (at("Thinking about it?"), at("planning it?\"") + 0.4) if words_between(WORDS, "planning it?\"") else (at("Thinking about it?"), at("Thinking about it?") + 2.4)
    body = [phone_half(0, NORA, "sad", t, None, 0.3), phone_half(960, JESS, "calm", t, j, 1.1, flip=True),
            '<rect x="955" y="0" width="10" height="1080" fill="#14161a"/>']
    if a <= t < j[0]:
        body.append(scaled(anton(480, 220, "...", 120, "#f2e6d8", INK, 8), 480, 200, pop(t, a, 0.3)))
    body.append(speech(1440, 200, "Thinking about it?", pop(t, j[0], 0.3), size=52))
    body.append(speech(1440, 330, "Or planning it?", pop(t, at("Or planning"), 0.3), size=52))
    return doc("".join(body))


def s_silent(t):
    a = at("Nora doesn't answer.")
    body = ['<rect width="1920" height="1080" fill="#262b3d"/><rect y="780" width="1920" height="300" fill="#1e2232"/>',
            '<rect x="420" y="640" width="1080" height="240" rx="60" fill="#4b4f72"/>',
            char(NORA, 960, 700, 1.05, "sad", t, phase=0.3, look=-0.4, bob=1.5),
            '<rect x="420" y="800" width="1080" height="120" rx="40" fill="#5d6188"/>']
    fl = 0.55 + 0.45 * (math.sin(t * 13) > 0.3)
    body.append(f'<g opacity="{fl * 0.8}">' + dream(1320, 250, 520, 320, mini_bakery(1320, 250, 0.48), 1.0, trail=(1080, 520)) + '</g>')
    return doc(cam("".join(body), push(t, a, a + 3, 1.0, 1.05)))


def s_board(t):
    a = at("So what actually works?")
    body = [chalkboard(0, t)]
    body.append(char(NORA, 1720, 1000, 0.8, "calm", t, phase=0.6, look=-1))
    k = pop(t, at("plus two more steps") - 0.1, 0.35)
    body.append(scaled(anton(960, 470, "DREAM + 2 STEPS", 110, "#f2e6d8", "#2f4a3e", 6), 960, 430, k * (1 if t < at("Researchers taught") else max(0, 1 - (t - at("Researchers taught")) * 3))))
    if t > at("Researchers taught"):
        body.append(scaled(pill(960, 880, "HIGH SCHOOL STUDENTS, BEFORE A BIG TEST", 40), 960, 860, pop(t, at("Researchers taught"), 0.3)))
    return doc("".join(body))


def s_step1(t):
    a = at("Step one:")
    body = [chalkboard(1, t)]
    k = pop(t, at("the best outcome") - 0.2, 0.45)
    body.append(dream(510, 430, 330, 260, mini_bakery(510, 430, 0.3), k))
    body.append(f'<circle cx="510" cy="430" r="{200 + 10 * math.sin(t * 3)}" fill="#ffcf5c" opacity="{0.15 * k}"/>')
    body.append(scaled(pill(510, 830, "ENJOY IT.", 46, "#2f5a3a"), 510, 810, pop(t, at("Enjoy it."), 0.3)))
    return doc(cam("".join(body), push(t, a, a + 4, 1.0, 1.06), cx=510, cy=430))


def s_wall(t):
    a = at("Step two:")
    built = ramp(t, at("picture the obstacle") - 0.1, at("The thing inside") + 0.8)
    body = [chalkboard(2, t), dream(510, 430, 330, 260, mini_bakery(510, 430, 0.3), 1.0)]
    body.append(dream(960, 430, 330, 260, mini_bakery(960, 430, 0.3), 1.0) + wall_in_bubble(960, 400, built))
    tags = [("Not the economy.", "THE ECONOMY", 1500, 300), ("Not bad luck.", "BAD LUCK", 1500, 450)]
    for ph, lab, x, y in tags:
        if t > at(ph):
            body.append(scaled(f'<g>{pill(x, y, lab, 36)}<line x1="{x - 150}" y1="{y - 10}" x2="{x + 150}" y2="{y - 10}" stroke="{RED}" stroke-width="10"/></g>', x, y, pop(t, at(ph), 0.25)))
    if t > at("The thing inside"):
        body.append(scaled(pill(960, 830, "THE THING INSIDE YOU", 44, RED), 960, 810, pop(t, at("The thing inside"), 0.3)))
    return doc(cam("".join(body), push(t, a, a + 6, 1.0, 1.05), cx=960, cy=430))


def s_madeit(t):
    a = at("The dream tells")
    body = ['<rect width="1920" height="1080" fill="#2f4a3e"/>']
    body.append(dream(620, 460, 600, 420, mini_bakery(620, 460, 0.5), 1.0))
    body.append(speech(620, 160, "\"We made it.\"", pop(t, at("\"We made it.\"") - 0.1 if words_between(WORDS, "\"We made it.\"") else a + 0.8, 0.3), size=56))
    wy = pop(t, at("The obstacle says,") - 0.1, 0.4)
    body.append(scaled('<rect x="1180" y="300" width="500" height="380" fill="#b5523b"/>'
                       + "".join(f'<line x1="1180" y1="{300 + r * 76}" x2="1680" y2="{300 + r * 76}" stroke="#7a3022" stroke-width="5"/>' for r in range(1, 5))
                       + "".join(f'<line x1="{1180 + c * 125 + (62 if r % 2 else 0)}" y1="{300 + r * 76}" x2="{1180 + c * 125 + (62 if r % 2 else 0)}" y2="{376 + r * 76}" stroke="#7a3022" stroke-width="5"/>' for r in range(5) for c in range(4)),
                       1430, 490, wy))
    body.append(speech(1430, 160, "\"Not yet.\"", pop(t, at("\"Not yet.\"") if words_between(WORDS, "\"Not yet.\"") else at("The obstacle says,") + 0.9, 0.3), size=56))
    if t > at("wakes you up."):
        body.append(scaled(anton(960, 960, "\"NOT YET\" WAKES YOU UP", 76, YELLOW), 960, 930, pop(t, at("wakes you up.") - 0.3, 0.3)))
    return doc("".join(body))


def s_nowall(t):
    a = at("Nora's dream has never")
    body = [bed_only(t, "happy", lying=True)]
    loop = ((t - a) % 2.6) / 2.6
    inner = mini_bakery(1180, 250, 0.55) + "".join(
        walker(dict(shirt=c, skin="#e3b48c", hair="#3b2618", hair_style="short", pants="#3a3f4f", shoes="#2a2420"),
               1000 + i * 70 + 140 * loop, 420, 0.16, "happy", t, walking=True) for i, c in enumerate(["#c9736b", "#4f8a9a", "#8aa37b", "#7a6fa8"]))
    body.append(dream(1180, 250, 640, 400, inner, 1.0, trail=(900, 560)))
    body.append(scaled(pill(560, 200, "NO \"NOT YET\"", 52, RED), 560, 180, pop(t, a + 0.6, 0.3)))
    return doc("".join(body))


def s_switch(t):
    a = at("Step three:")
    sw = ramp(t, at("then I'll do that") - 0.4 if words_between(WORDS, "then I'll do that") else a + 3, (at("then I'll do that") if words_between(WORDS, "then I'll do that") else a + 3.5) + 0.3)
    body = [chalkboard(3, t)]
    body.append('<rect x="210" y="760" width="1500" height="200" fill="#e4ddd2"/>')
    body.append('<path d="M240,860 L900,860" stroke="#6b5240" stroke-width="14"/>'
                '<path d="M900,860 L1680,860" stroke="#6b5240" stroke-width="14" opacity="0.5"/>'
                '<path d="M900,860 Q1150,860 1300,800 L1680,800" stroke="#6b5240" stroke-width="14"/>')
    body.append(f'<line x1="900" y1="860" x2="{900 + 120 * math.cos(math.radians(-14 * sw))}" y2="{860 + 120 * math.sin(math.radians(-14 * sw))}" stroke="{RED}" stroke-width="16" stroke-linecap="round"/>')
    body.append(pill(900, 760, "IF", 40, RED) + pill(1550, 740, "THEN", 40, "#2f5a3a"))
    tx = 260 + ((t - a) * 260) % 1500
    ty = 830 if tx < 900 else (830 - 60 * min(1.0, (tx - 900) / 400) * sw)
    body.append(f'<rect x="{tx - 70}" y="{ty - 40}" width="140" height="70" rx="14" fill="#4f8a9a"/><circle cx="{tx - 40}" cy="{ty + 34}" r="14" fill="#14161a"/><circle cx="{tx + 40}" cy="{ty + 34}" r="14" fill="#14161a"/>')
    return doc("".join(body))


def s_decide(t):
    a = at("The \"if\" is") if words_between(WORDS, "The \"if\" is") else at("is the exact moment") - 0.6
    body = ['<rect width="1920" height="1080" fill="#e7d6c3"/><rect y="760" width="1920" height="320" fill="#b48a66"/>']
    body.append(char(NORA, 760, 700, 1.1, "calm", t, phase=0.5, look=1))
    reach = ramp(t, at("usually slip") - 0.4, at("usually slip") + 0.3)
    body.append(f'<rect x="1150" y="680" width="80" height="140" rx="12" fill="#14161a"/>')
    body.append(f'<circle cx="{900 + 220 * reach}" cy="{720 + 40 * reach}" r="30" fill="{NORA["skin"]}"/>')
    body.append(scaled(pill(1190, 600, "IF", 44, RED), 1190, 580, pop(t, at("usually slip") - 0.4, 0.3)))
    body.append(scaled(pill(1190, 420, "THEN: ONE SMALL MOVE", 44, "#2f5a3a"), 1190, 400, pop(t, at("one small move"), 0.3)))
    d = at("nothing to argue")
    body.append(scaled(anton(960, 200, "ALREADY DECIDED ✓", 100, YELLOW), 960, 170, pop(t, d - 0.6, 0.3)))
    return doc("".join(body))


def s_sheets(t):
    a = at("And the students who did")
    grow = ramp(t, at("sixty percent") - 0.8, at("sixty percent") + 0.8)
    body = ['<rect width="1920" height="1080" fill="#f6efe2"/><rect y="880" width="1920" height="200" fill="#d9c7b2"/>',
            '<circle cx="1700" cy="160" r="80" fill="#f6d28b"/>']
    for k, (lab, h) in enumerate([("OTHER ESSAY", 300), ("ALL 3 STEPS", 300 + 190 * grow)]):
        x = 640 + k * 640
        for i in range(int(h / 14)):
            body.append(f'<rect x="{x - 170 + (i % 3) * 3}" y="{880 - (i + 1) * 14}" width="340" height="12" fill="{"#ffffff" if i % 2 else "#eef2f4"}" stroke="#c9cfd4" stroke-width="2"/>')
        body.append(text(x, 950, lab, 46, INK, weight=900))
    body.append(scaled(anton(1280, 260 - 190 * grow + 160, "+60%", 140, "#2f5a3a", "#ffffff", 10), 1280, 260, pop(t, at("sixty percent"), 0.3)))
    return doc("".join(body))


def s_tries(t):
    a = at("So Nora tries it.")
    body = [kitchen(night=True), desk(380, 820, 1160), char(NORA, 960, 620, 1.0, "calm", t, phase=0.5, look=0.4, clip=820, cid="tr")]
    body.append('<rect x="1060" y="760" width="320" height="60" rx="6" fill="#f6f1ea" transform="rotate(-4 1220 790)"/>')
    k = pop(t, at("Warm bread."), 0.35)
    body.append(dream(1420, 260, 560, 340, loaf(1340, 300, 1.0) + loaf(1500, 320, 0.8), k, trail=(1080, 470)))
    s = pop(t, at("Her name on the sign."), 0.35)
    body.append(scaled(pill(1420, 120, "NORA'S", 56, "#c0503a"), 1420, 100, s))
    body.append(scaled(pill(420, 160, "STEP 1 ✓", 46, "#2f5a3a"), 420, 140, pop(t, at("Step one is easy."), 0.3)))
    return doc(cam("".join(body), push(t, a, a + 5, 1.0, 1.04)))


def s_obstacle(t):
    a = at("Step two hurts.")
    body = ['<rect width="1920" height="1080" fill="#2a2a3a"/><rect y="780" width="1920" height="300" fill="#1e2232"/>']
    night = ramp(t, at("the night is gone") - 1.0, at("the night is gone") + 0.5)
    body.append(f'<rect x="1340" y="160" width="360" height="300" rx="8" fill="{"#5d7fa8" if night < 0.5 else "#0e1424"}" stroke="#3a3f55" stroke-width="14"/>')
    body.append('<rect x="420" y="640" width="1080" height="240" rx="60" fill="#4b4f72"/>')
    body.append(char(NORA, 960, 700, 1.05, "tired" if False else "sad", t, phase=0.3, look=0.2))
    body.append(held_phone(960, 820, 1.0, strong=True))
    body.append('<rect x="420" y="820" width="1080" height="100" rx="40" fill="#5d6188"/>')
    import stories.why_we_stay_up_late as w
    spin = ramp(t, at("grabs her phone") - 0.2, at("the night is gone") + 0.3)
    body.append(w.wall_clock(300, 300, 110, 19 + 4 * spin, (spin * 240) % 60, "#f2e6d8"))
    for ph, lab, x in (("Not money.", "MONEY", 560), ("Not time.", "TIME", 960)):
        if t > at(ph):
            body.append(scaled(f'<g>{pill(x, 200, lab, 40)}<line x1="{x - 90}" y1="{190}" x2="{x + 90}" y2="190" stroke="{RED}" stroke-width="10"/></g>', x, 190, pop(t, at(ph), 0.25)))
    return doc(cam("".join(body), push(t, a, a + 10, 1.0, 1.05)))


def s_fear(t):
    a = at("And under that,")
    body = ['<rect width="1920" height="1080" fill="#1e2232"/>']
    sh = ramp(t, a, a + 1.2)
    body.append(f'<g opacity="{0.7 * sh}"><ellipse cx="1180" cy="{560 - 40 * sh}" rx="{260 + 40 * sh}" ry="{380 + 50 * sh}" fill="#0a0c14"/></g>')
    body.append(char(NORA, 860, 820, 1.25, "worried", t, phase=0.3, look=1))
    body.append(scaled(f'<rect x="1080" y="180" width="640" height="150" rx="40" fill="#0a0c14" stroke="#5d6188" stroke-width="4"/>'
                       + text(1400, 275, "What if it doesn't work?", 44, "#c9cfe8", weight=800), 1400, 255, pop(t, at("If she really tries,"), 0.4)))
    return doc(cam("".join(body), push(t, a, a + 6, 1.0, 1.07)))


def s_note(t):
    a = at("Then she writes")
    txt = "If I get home tired and reach for my phone, then I'll bake one recipe."
    s0 = at("If I get home") if words_between(WORDS, "If I get home") else a + 2
    s1 = at("one recipe.\"") if words_between(WORDS, "one recipe.\"") else s0 + 4
    n = int(len(txt) * ramp(t, s0, s1))
    shown = txt[:n]
    lines, cur = [], ""
    for wd in shown.split(" "):
        if len(cur) + len(wd) > 20:
            lines.append(cur)
            cur = wd
        else:
            cur = (cur + " " + wd).strip()
    lines.append(cur)
    fr = at("On the fridge")
    move = ramp(t, fr, fr + 0.8)
    body = [kitchen(night=True)]
    body.append(fridge(1320, 220, [], t))
    x = 560 + (1380 - 560) * move
    y = 260 + (400 - 260) * move
    sc = 1 - 0.55 * move
    body.append(f'<g transform="translate({x},{y}) scale({sc})">' + sticky(0, 0, lines if shown else [" "], rot=-3, w=720, h=560, size=52) + '</g>')
    body.append(scaled(pill(560, 140, "THAT'S THE SENTENCE", 46, RED), 560, 120, pop(t, at("That's the sentence."), 0.3) * (1 - move)))
    return doc("".join(body))


def s_tuesday(t):
    a = at("Tuesday.")
    bag = ramp(t, at("Bag down.") - 0.2, at("Bag down.") + 0.3)
    reach = ramp(t, at("already reaching") - 0.3, at("for the phone.") + 0.2)
    body = [kitchen(night=True), fridge(1320, 220, [(["If..."], 1.0)], t), '<rect x="900" y="560" width="300" height="24" rx="6" fill="#8a6d58"/>']
    body.append(f'<rect x="1060" y="510" width="60" height="50" rx="8" fill="#14161a"/>')
    body.append(walker(NORA, 640, 1000, 0.8, "tired" if False else "sad", t, walking=False, look=1))
    body.append(f'<rect x="{560 - 80 * bag}" y="{640 + 260 * bag}" width="120" height="110" rx="14" fill="#7a5b44"/>')
    hx, hy = 720 + 330 * reach, 640 - 110 * reach
    body.append(f'<path d="M700,560 Q{(700 + hx) / 2},{min(560, hy) - 20} {hx},{hy}" stroke="{NORA["shirt"]}" stroke-width="40" stroke-linecap="round" fill="none"/>'
                f'<circle cx="{hx}" cy="{hy}" r="24" fill="{NORA["skin"]}"/>')
    body.append(digital(260, 180, 0.8, "7:00"))
    body.append(scaled(pill(260, 330, "TUESDAY", 40), 260, 310, pop(t, a, 0.3)))
    return doc(cam("".join(body), push(t, a, a + 6, 1.0, 1.05)))


def s_flour(t):
    a = at("Then she sees")
    glow = 0.5 + 0.5 * math.sin(t * 6)
    down = ramp(t, at("Phone down.") - 0.2, at("Phone down.") + 0.3)
    poof = ramp(t, at("Flour out.") - 0.1, at("Flour out.") + 1.2)
    body = [kitchen(night=True), f'<circle cx="1495" cy="600" r="{160 + 20 * glow}" fill="#ffe27a" opacity="{0.25 + 0.2 * glow}"/>',
            fridge(1320, 220, [(["If..."], 1.0)], t), '<rect x="900" y="560" width="300" height="24" rx="6" fill="#8a6d58"/>']
    body.append(walker(NORA, 640, 1000, 0.8, "happy" if t > at("It's already decided.") else "shocked", t, walking=False, look=1))
    body.append(scaled(anton(960, 200, "ALREADY DECIDED.", 100, YELLOW), 960, 170, pop(t, at("It's already decided."), 0.3)))
    body.append(f'<rect x="{1060 - 200 * down}" y="{510 + 40 * down}" width="60" height="50" rx="8" fill="#14161a" transform="rotate({90 * down} {1090 - 200 * down} {535 + 40 * down})"/>')
    if poof > 0:
        body.append(f'<rect x="920" y="470" width="110" height="90" rx="10" fill="#f6f1ea" stroke="#c9b8a4" stroke-width="4"/>' + text(975, 525, "FLOUR", 22, INK, weight=900))
        body.append("".join(f'<circle cx="{975 + math.cos(i * 0.9) * 200 * poof}" cy="{460 - abs(math.sin(i * 0.9)) * 180 * poof}" r="{40 + 30 * poof}" fill="#ffffff" opacity="{0.7 * (1 - poof)}"/>' for i in range(8)))
    return doc("".join(body))


def s_honest(t):
    a = at("One honest note:")
    rows = [("small studies,", "SMALL STUDIES"), ("often with students,", "OFTEN STUDENTS"), ("links, not cause.", "LINKS, NOT CAUSE")]
    body = ['<rect width="1920" height="1080" fill="#efe9df"/>', '<rect x="560" y="140" width="800" height="760" rx="20" fill="#ffffff" filter="url(#soft)"/>',
            text(960, 250, "HONEST NOTE", 60, INK, weight=900)]
    for k, (ph, lab) in enumerate(rows):
        y = 400 + k * 150
        if t > at(ph) - 0.2:
            body.append(scaled(text(960, y, "• " + lab, 52, MUTED, weight=900), 960, y - 20, pop(t, at(ph) - 0.2, 0.3)))
    if t > at("Nora is one story,"):
        body.append(scaled(pill(960, 990, "ONE STORY, NOT A PROMISE", 44), 960, 970, pop(t, at("Nora is one story,"), 0.3)))
    return doc("".join(body))


def tips(t, n_on, starts) -> str:
    notes = [(["KEEP", "THE DREAM"], pop(t, starts[0], 0.35)), (["NAME THE", "OBSTACLE"], pop(t, starts[1], 0.35) if n_on > 1 else 0),
             (["IF... THEN", "PLAN"], pop(t, starts[2], 0.35) if n_on > 2 else 0)]
    body = [kitchen(night=False), '<rect x="440" y="160" width="1040" height="760" rx="30" fill="#eef2f4" stroke="#c9cfd4" stroke-width="8"/>']
    for k, (lines, kk) in enumerate(notes):
        if kk > 0:
            x = 520 + k * 320
            body.append(scaled(sticky(x, 380, lines, rot=(-5, 3, -2)[k], w=280, h=260, size=40), x + 140, 510, kk))
    body.append(walker(NORA, 1660, 1040, 0.75, "happy", t, walking=False, look=-1))
    return "".join(body)


def s_tip1(t):
    return doc(tips(t, 1, [at("First, keep") , 0, 0]))


def s_tip2(t):
    return doc(tips(t, 2, [-9, at("Second, find"), 0]))


def s_tip3(t):
    return doc(tips(t, 3, [-9, -9, at("Third, write")]))


def market(t) -> str:
    out = ['<rect width="1920" height="1080" fill="#cfe0ea"/><rect y="760" width="1920" height="320" fill="#c9b8a4"/>',
           f'<circle cx="{1650}" cy="{180 - 10 * math.sin(t)}" r="80" fill="#f6d28b"/>',
           '<path d="M380,260 L1260,260 L1220,180 L420,180 Z" fill="#c0503a"/>',
           "".join(f'<path d="M{420 + i * 105},260 l52,50 l52,-50 Z" fill="{"#f6f1ea" if i % 2 else "#c0503a"}"/>' for i in range(8)),
           '<rect x="400" y="260" width="20" height="440" fill="#8a6d58"/><rect x="1220" y="260" width="20" height="440" fill="#8a6d58"/>']
    return "".join(out)


def s_market(t):
    a = at("Two months later.")
    body = [market(t), char(NORA, 820, 560, 0.95, "happy", t, phase=0.4, clip=700, cid="mk"),
            '<rect x="360" y="690" width="920" height="40" rx="10" fill="#8a6d58"/><rect x="380" y="730" width="880" height="160" fill="#a3876a"/>']
    n = int(12 * ramp(t, at("Twelve loaves.") - 0.3, at("Twelve loaves.") + 0.9))
    for k in range(n):
        body.append(loaf(470 + (k % 6) * 140, 690 - (k // 6) * 40, 0.5))
    body.append(scaled(pill(320, 140, "2 MONTHS LATER", 44), 320, 120, pop(t, a, 0.3)))
    return doc(cam("".join(body), push(t, a, a + 6, 1.0, 1.04)))


def s_bite(t):
    a = at("By noon,")
    ln = (at("Okay."), at("really good.\"") + 0.4) if words_between(WORDS, "really good.\"") else (at("Okay."), at("Okay.") + 2)
    body = [market(t), char(NORA, 640, 560, 0.95, "happy" if t > ln[1] - 0.6 else "worried", t, phase=0.4, look=1, clip=700, cid="bt"),
            char(STRANGER, 1500, 640, 1.0, "happy", t, talk=ln, phase=1.0, look=-1),
            '<rect x="260" y="690" width="820" height="40" rx="10" fill="#8a6d58"/><rect x="280" y="730" width="780" height="160" fill="#a3876a"/>']
    for k in range(5):
        body.append(loaf(360 + k * 140, 690, 0.5))
    bite = ramp(t, a + 0.6, a + 1.2)
    body.append(f'<g transform="translate({1400 + 40 * bite},{620 - 60 * bite})">' + loaf(0, 0, 0.6) + '</g>')
    body.append(speech(1500, 260, "\"Okay. This is really good.\"", pop(t, ln[0], 0.3), size=42))
    return doc(cam("".join(body), push(t, a, a + 6, 1.0, 1.05)))


def s_dreamif(t):
    a = at("Nora still dreams")
    body = [bed_only(t, "happy", lying=True)]
    inner = mini_bakery(1100, 250, 0.55)
    body.append(dream(1180, 250, 640, 400, inner, pop(t, a + 0.2, 0.5), trail=(900, 560)))
    nk = pop(t, at("ends with") + 0.3 if words_between(WORDS, "ends with") else a + 3, 0.4)
    body.append(scaled(sticky(1330, 160, ["If..."], rot=6, w=200, h=180, size=60), 1430, 250, nk))
    return doc(cam("".join(body), push(t, a, a + 5, 1.0, 1.06), cx=1180, cy=300))


def s_follow(t):
    a = at("If you've ever")
    body = [bedroom(0)]
    for k, x in enumerate((380, 960, 1540)):
        kk = pop(t, a + 0.2 + k * 0.4, 0.4)
        body.append(dream(x, 300, 420, 280, sticky(x - 80, 230, ["If..."], rot=(-5, 4, -2)[k], w=160, h=140, size=46), kk, trail=(x, 560)))
        p = [dict(shirt="#c9736b", skin="#9a6444", hair="#1f1611", hair_style="short"), NORA,
             dict(shirt="#8aa37b", skin="#f1c9a5", hair="#a0522d", hair_style="bun")][k]
        body.append(char(p, x, 800, 0.85, "happy", t, phase=k))
        body.append(f'<path d="M{x - 250},880 Q{x},830 {x + 250},880 L{x + 250},1080 L{x - 250},1080 Z" fill="#4b4f72"/>')
    return doc(cam("".join(body), push(t, a, a + 5, 1.0, 1.04)))


def s_endcard(t):
    a = at("And if your nights")
    body = ['<rect width="1920" height="1080" fill="#161a22"/>', f'<circle cx="1420" cy="540" r="{380 + 10 * math.sin(t * 2)}" fill="#ffcf8a" opacity="0.08"/>',
            '<rect x="200" y="300" width="880" height="495" rx="24" fill="#0e1015" stroke="#3a3f55" stroke-width="6"/>',
            text(640, 560, "▶", 120, "#3a3f55", weight=900)]
    body.append(char(LENA, 1440, 760, 1.05, "calm", t, phase=0.3, look=-1))
    body.append(held_phone(1440, 880, 0.9, strong=True))
    body.append(digital(1440, 200, 0.8, "1:14"))
    return doc("".join(body))


# (scene, function, phrase where it starts) in script order
SCENES = [
    ("quit", s_quit, None), ("pop", s_pop, "Only in her head."), ("alarm", s_alarm, "the alarm goes off"), ("desk14", s_desk14, "and she's back"),
    ("posters", s_posters, "She's doing"), ("question", s_question, "So why hasn't"), ("feeling", s_feeling, "Researchers think"),
    ("ifnote", s_ifnote, "One short sentence"), ("viewers", s_viewers, "Maybe you have"), ("night", s_night, "Here's Nora's night."),
    ("best", s_best, "She hears a stranger"), ("asleep", s_asleep, "She falls asleep"), ("lunch", s_lunch, "Monday lunch."),
    ("soon", s_soon, "Jess has been"), ("firstlast", s_firstlast, "Nora isn't lazy."), ("dome", s_dome, "And here's the part"),
    ("grads", s_grads, "Here's the strange part."), ("fewer", s_fewer, "The ones with"), ("crushes", s_crushes, "Crushes,"),
    ("steps", s_steps, "But believing"), ("saves", s_saves, "So hope isn't"), ("blanket", s_blanket, "And here's the twist."),
    ("battery", s_battery, "In other experiments,"), ("gauge", s_gauge, "In one,"), ("week", s_week, "And those who"),
    ("brain", s_brain, "Your brain"), ("zero", s_zero, "That's Nora at"), ("walk", s_walk, "Then, one Saturday,"),
    ("sign", s_sign, "There's a sign"), ("call", s_call, "That night,"), ("jessline", s_jessline, "A pause."),
    ("silent", s_silent, "Nora doesn't answer."), ("board", s_board, "So what actually works?"), ("step1", s_step1, "Step one: picture"),
    ("wall", s_wall, "Step two: picture"), ("madeit", s_madeit, "The dream tells"), ("nowall", s_nowall, "Nora's dream has never"),
    ("switch", s_switch, "Step three:"), ("decide", s_decide, "is the exact moment"), ("sheets", s_sheets, "And the students who did"),
    ("tries", s_tries, "So Nora tries it."), ("obstacle", s_obstacle, "Step two hurts."), ("fear", s_fear, "And under that,"),
    ("note", s_note, "Then she writes"), ("tuesday", s_tuesday, "Tuesday."), ("flour", s_flour, "Then she sees"),
    ("honest", s_honest, "One honest note:"), ("tip1", s_tip1, "So here's what to steal"), ("tip2", s_tip2, "Second, find"),
    ("tip3", s_tip3, "Third, write"), ("market", s_market, "Two months later."), ("bite", s_bite, "By noon,"),
    ("dreamif", s_dreamif, "Nora still dreams"), ("follow", s_follow, "If you've ever"), ("endcard", s_endcard, "And if your nights"),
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
    render_animation(FN[name], a, b, DST / f"{name}.png", w=W, h=H)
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
        render_svg(FN[n](tt), tmp / f"{n}.png", W, H)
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
