"""Short "When He Replies 'k'" (owner, 2026-12-16: first Short of the new channel model; "خیلی جذاب و حرفه ای ...
متحرک باشه و کیفیت تصاویر بالا"). Pure story, fully animated: every scene is a frame(t) function on the narration
clock (modules/svg_anim.py), faces from thumb_kit.big_head2 with blinks, talking mouths, tears and sweat.

Run:  python stories/k_short.py [scene ...]   -> data/projects/short-k/visuals/illustrations/<scene>.png + .anim.mp4
"""
from __future__ import annotations

import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.illustration_kit import _esc, svg_doc  # noqa: E402
from modules.svg_anim import ease, pop, ramp, render_animation, scaled, words_between  # noqa: E402
from modules.thumb_kit import _mix, big_head2  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PRJ = ROOT / "data" / "projects" / "short-k"
DST = PRJ / "visuals" / "illustrations"
W, H = 1080, 1920
INK = "#1d1a24"

EMMA = dict(shirt="#e8637f", skin="#f3cba8", hair="#4a2c1d")
LEO = dict(shirt="#3f7cac", skin="#c68a5e", hair="#1f1611", short=True)
MSG_BLUE, MSG_GREY = "#5b7cfa", "#e9e9f0"

WORDS = json.loads((PRJ / "audio" / "manifest.json").read_text())["words"] if (PRJ / "audio" / "manifest.json").exists() else []


def at(phrase: str, default: float = 0.0) -> float:
    span = words_between(WORDS, phrase)
    return span[0] if span else default


def span(phrase: str) -> tuple[float, float]:
    return words_between(WORDS, phrase) or (0.0, 0.0)


# ----------------------------------------------------------------------------------- drawing helpers
def T(x, y, s, size=60, col=INK, anchor="middle", weight=900, font="Nunito", extra="") -> str:
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{font}" font-weight="{weight}" font-size="{size}" '
            f'fill="{col}" {extra}>{_esc(s)}</text>')


def grad(gid, c1, c2, vertical=True) -> str:
    x2, y2 = ("0", "1") if vertical else ("1", "0")
    return (f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{c1}"/>'
            f'<stop offset="1" stop-color="{c2}"/></linearGradient></defs>')


def radial(gid, c, op=0.8) -> str:
    return (f'<defs><radialGradient id="{gid}"><stop offset="0" stop-color="{c}" stop-opacity="{op}"/>'
            f'<stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient></defs>')


def bg(gid, c1, c2) -> str:
    return grad(gid, c1, c2) + f'<rect width="{W}" height="{H}" fill="url(#{gid})"/>'


def bokeh(t, cols, n=14, seed=1, op=0.18) -> str:
    out = []
    for i in range(n):
        x = (seed * 97 + i * 211) % W
        y0 = (seed * 53 + i * 331) % 1500 + 100
        y = y0 - (t * (12 + i % 5 * 6)) % 1600
        y = y if y > -100 else y + 1700
        r = 30 + (i * 37) % 70
        out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{cols[i % len(cols)]}" opacity="{op * (0.5 + 0.5 * math.sin(t + i))}"/>')
    return "".join(out)


def vignette() -> str:
    return ('<defs><radialGradient id="vig" cx="0.5" cy="0.45" r="0.75"><stop offset="0.55" stop-color="#000" stop-opacity="0"/>'
            '<stop offset="1" stop-color="#000" stop-opacity="0.55"/></radialGradient></defs>'
            f'<rect width="{W}" height="{H}" fill="url(#vig)"/>')


def heart(x, y, s, col="#ff4d6d") -> str:
    return (f'<path d="M{x},{y + 0.35 * s} C{x - 0.5 * s},{y - 0.05 * s} {x - 0.45 * s},{y - 0.55 * s} {x},{y - 0.25 * s} '
            f'C{x + 0.45 * s},{y - 0.55 * s} {x + 0.5 * s},{y - 0.05 * s} {x},{y + 0.35 * s} Z" fill="{col}"/>')


def cloud(cx, cy, text, k=1.0, size=58, w=None, dark=False) -> str:
    if k <= 0:
        return ""
    w = w or max(300, len(text) * size * 0.52 + 120)
    h = size * 2.3
    fill = "#2b2540" if dark else "#ffffff"
    tc = "#ffffff" if dark else INK
    puffs = "".join(f'<circle cx="{cx + dx}" cy="{cy + dy}" r="{r}" fill="{fill}"/>'
                    for dx, dy, r in [(-w / 2 + h / 2, 0, h / 2), (w / 2 - h / 2, 0, h / 2), (-w / 5, -h / 2.6, h / 1.9),
                                      (w / 6, -h / 2.4, h / 1.7), (0, h / 3, h / 2.1)])
    body = (f'<g filter="url(#soft)">{puffs}<rect x="{cx - w / 2 + h / 2}" y="{cy - h / 2}" width="{w - h}" height="{h}" fill="{fill}"/>'
            f'<circle cx="{cx - w / 4}" cy="{cy + h * 0.95}" r="{h * 0.16}" fill="{fill}"/>'
            f'<circle cx="{cx - w / 3.2}" cy="{cy + h * 1.3}" r="{h * 0.09}" fill="{fill}"/></g>'
            + T(cx, cy + size * 0.35, text, size, tc))
    return scaled(body, cx, cy, k)


DEFS = ('<defs><filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="10" stdDeviation="14" '
        'flood-color="#000" flood-opacity="0.28"/></filter>'
        '<filter id="blur8"><feGaussianBlur stdDeviation="8"/></filter><filter id="blur3"><feGaussianBlur stdDeviation="3"/></filter>'
        '<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="18"/></filter></defs>')


def doc(*parts) -> str:
    return svg_doc(DEFS + "".join(parts), W, H)


def cam(body: str, k: float = 1.0, dx: float = 0, dy: float = 0, cx=W / 2, cy=H / 2, rot=0.0) -> str:
    return (f'<g transform="translate({cx + dx},{cy + dy}) rotate({rot}) scale({k}) translate({-cx},{-cy})">{body}</g>')


# ----------------------------------------------------------------------------------- characters
def bust(cx, cy, r, p, face, t, *, talk=None, blink_phase=0.0, tears=0.0, sweat=False, rim=None, bob_amp=6, breath=1.0) -> str:
    """big_head2 bust with breathing, blinks, a talking mouth and tears."""
    dy = bob_amp * math.sin(t * 2.2 * breath + blink_phase)
    out = [big_head2(cx, cy, r, p, face, rim=rim, sweat=sweat, short_hair=p.get("short", False))]
    skin = p["skin"]
    eyes_open = face not in ("happy",)
    if eyes_open and (t + blink_phase) % 3.6 < 0.13:
        for ex in (cx - r * 0.34, cx + r * 0.34):
            ey = cy + r * 0.2
            out.append(f'<ellipse cx="{ex}" cy="{ey}" rx="{r * 0.2}" ry="{r * 0.23}" fill="{skin if ex < cx + r * 0.2 else _mix(skin, 0.08)}"/>'
                       f'<path d="M{ex - r * 0.16},{ey + r * 0.03} Q{ex},{ey + r * 0.1} {ex + r * 0.16},{ey + r * 0.03}" '
                       f'stroke="#2a2420" stroke-width="{r * 0.05}" fill="none" stroke-linecap="round"/>')
    if talk and talk[0] <= t <= talk[1]:
        o = 0.3 + 0.7 * abs(math.sin(t * 14)) * (0.75 + 0.25 * math.sin(t * 5.1))
        my = cy + r * 0.66
        out.append(f'<ellipse cx="{cx - r * 0.03}" cy="{my}" rx="{r * 0.25}" ry="{r * 0.15}" fill="{skin}"/>'
                   f'<ellipse cx="{cx}" cy="{my}" rx="{r * 0.13}" ry="{r * (0.03 + 0.1 * o)}" fill="#5a2430"/>'
                   f'<ellipse cx="{cx}" cy="{my + r * 0.06 * o}" rx="{r * 0.07}" ry="{r * 0.035 * o}" fill="#e0707a"/>')
    if tears > 0:
        for d in (-1, 1):
            ex, ey = cx + d * r * 0.36, cy + r * 0.38
            ln = r * 0.35 * tears
            out.append(f'<path d="M{ex},{ey} L{ex + d * 4},{ey + ln}" stroke="#8fd3ff" stroke-width="{r * 0.06}" stroke-linecap="round" opacity="0.85"/>'
                       f'<circle cx="{ex + d * 4}" cy="{ey + ln}" r="{r * 0.05}" fill="#bfe8ff"/>'
                       f'<circle cx="{ex - d * r * 0.05}" cy="{ey - r * 0.06}" r="{r * 0.03}" fill="#ffffff" opacity="0.9"/>')
    return f'<g transform="translate(0,{dy:.2f})">{"".join(out)}</g>'


# ----------------------------------------------------------------------------------- phone
def phone(cx, cy, w, h, screen: str, tilt=0.0, light=True) -> str:
    x, y = cx - w / 2, cy - h / 2
    sx, sy, sw, sh = x + 26, y + 26, w - 52, h - 52
    return (f'<g transform="rotate({tilt} {cx} {cy})">'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{w * 0.13}" fill="#101018" filter="url(#soft)"/>'
            f'<rect x="{x + 6}" y="{y + 6}" width="{w - 12}" height="{h - 12}" rx="{w * 0.12}" fill="none" stroke="#3a3a4a" stroke-width="4"/>'
            f'<defs><clipPath id="scr{int(cx)}{int(cy)}"><rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="{w * 0.1}"/></clipPath></defs>'
            f'<g clip-path="url(#scr{int(cx)}{int(cy)})"><rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="{"#f7f7fb" if light else "#0c0c14"}"/>'
            f'{screen}</g>'
            f'<rect x="{cx - w * 0.14}" y="{sy + 14}" width="{w * 0.28}" height="{30}" rx="15" fill="#101018"/></g>')


def chat_header(cx, top, w, name="Leo") -> str:
    return (f'<rect x="{cx - w / 2}" y="{top}" width="{w}" height="150" fill="#ffffff"/>'
            f'<line x1="{cx - w / 2}" y1="{top + 150}" x2="{cx + w / 2}" y2="{top + 150}" stroke="#e2e2ea" stroke-width="3"/>'
            f'<circle cx="{cx}" cy="{top + 70}" r="34" fill="{LEO["shirt"]}"/>' + T(cx, top + 84, "L", 38, "#fff")
            + T(cx, top + 135, name, 30, "#555", weight=800))


def bubble(x, y, w, h, col, right=True) -> str:
    tail = (f'<path d="M{x + w - 10},{y + h - 30} q 20,26 36,30 q -30,6 -52,-6 Z" fill="{col}"/>' if right else
            f'<path d="M{x + 10},{y + h - 30} q -20,26 -36,30 q 30,6 52,-6 Z" fill="{col}"/>')
    return tail + f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="36" fill="{col}"/>'


def long_message(x, y, w, k=1.0) -> str:
    """Emma's three-paragraph message (text lines drawn as soft bars) + a heart."""
    if k <= 0:
        return ""
    lines, out, yy = [4, 4, 3], [], y + 46
    for pi, n in enumerate(lines):
        for li in range(n):
            ln = w - 90 - (li * 53 % 140 if li < n - 1 else 230)
            out.append(f'<rect x="{x + 40}" y="{yy}" width="{ln}" height="20" rx="10" fill="#ffffff" opacity="0.88"/>')
            yy += 38
        yy += 30
    out.append(heart(x + 70, yy - 10, 54))
    h = yy + 40 - y
    body = bubble(x, y, w, h, MSG_BLUE) + "".join(out)
    return f'<g opacity="{min(1, k * 1.5)}" transform="translate(0,{(1 - ease(k)) * 80})">{body}</g>', h


# ----------------------------------------------------------------------------------- scenes
def s_chat(t):
    t0 = 0.0
    k_msg = ramp(t, t0 + 0.05, t0 + 0.55)
    msg, mh = long_message(250, 380, 600, k_msg) if k_msg > 0 else ("", 900)
    screen = [chat_header(540, 200, 760), msg]
    if t > 1.0:
        screen.append(T(840, 380 + mh + 40, "Delivered", 26, "#9a9aa8", anchor="end", weight=800))
    if 1.6 < t < at("k.", 3.5):
        for i in range(3):
            yy = 380 + mh + 120 - 10 * abs(math.sin(t * 6 + i * 0.8))
            screen.append(bubble(230, 380 + mh + 80, 170, 84, MSG_GREY, right=False) if i == 0 else "")
            screen.append(f'<circle cx="{272 + i * 42}" cy="{yy}" r="12" fill="#9a9aa8"/>')
    tk = at("k.", 3.5)
    if t >= tk:
        kk = pop(t, tk, 0.3)
        screen.append(scaled(bubble(230, 380 + mh + 80, 130, 100, MSG_GREY, right=False) + T(295, 380 + mh + 150, "k", 64, INK), 295, 380 + mh + 130, kk))
    shake = 7 * math.sin(t * 60) * max(0, 1 - (t - tk) / 0.35) if t >= tk else 0
    body = (bg("g1", "#1c1640", "#4a2f74") + bokeh(t, ["#8f7bff", "#ff8fb1", "#6fd3ff"], seed=2)
            + phone(540, 790, 800, 1260, "".join(screen)))
    return doc(cam(body, 1.0 + 0.05 * ramp(t, 0, 4.7), dx=shake), vignette())


def s_zoom(t):
    a = 4.7
    tags = [("no period.", at("period."), 250, 380, -8), ("no emoji.", at("emoji."), 830, 560, 7), ("lowercase k.", at("capital"), 260, 1130, -5)]
    zoom = 1 + 0.08 * ramp(t, a, a + 3.7)
    body = [bg("g2", "#120f26", "#2d1f52"), f'<circle cx="540" cy="760" r="520" fill="url(#rg2)"/>', radial("rg2", "#7b5cff", 0.35)]
    kk = pop(t, a - 0.1, 0.4)
    body.append(scaled(bubble(300, 520, 480, 470, MSG_GREY, right=False) + T(540, 900, "k", 380, INK), 540, 760, kk))
    for label, tt, x, y, rot in tags:
        k = pop(t, tt, 0.3)
        if k > 0:
            w = len(label) * 30 + 120
            sticker = (f'<g transform="rotate({rot} {x} {y})"><rect x="{x - w / 2}" y="{y - 50}" width="{w}" height="100" rx="24" fill="#ff3b5c" filter="url(#soft)"/>'
                       + T(x + 28, y + 18, label, 50, "#ffffff") +
                       f'<circle cx="{x - w / 2 + 50}" cy="{y}" r="26" fill="#ffffff"/>'
                       f'<path d="M{x - w / 2 + 38},{y - 12} l24,24 M{x - w / 2 + 62},{y - 12} l-24,24" stroke="#ff3b5c" stroke-width="8" stroke-linecap="round"/></g>')
            body.append(scaled(sticker, x, y, k))
    shake = sum(6 * math.sin(t * 70) * max(0, 1 - (t - tt) / 0.25) for _, tt, *_ in tags if t >= tt)
    return doc(cam("".join(body), zoom, dx=shake), vignette())


def window_city(t, y0, h, speed=260, night=False) -> str:
    sky = ("#2a3a6a", "#7d8fc9") if not night else ("#0e1430", "#2a2f5a")
    out = [grad("sky", *sky) + f'<rect x="0" y="{y0}" width="{W}" height="{h}" fill="url(#sky)"/>']
    for layer, (sp, col, base) in enumerate([(0.35, "#5d6fa8", 0.55), (1.0, "#3c4a7c", 0.8)]):
        off = (t * speed * sp) % 1400
        for i in range(12):
            bx = i * 140 - off
            bx = bx if bx > -160 else bx + 1680
            bh = h * (0.3 + ((i * 37 + layer * 11) % 50) / 100) * base
            out.append(f'<rect x="{bx}" y="{y0 + h - bh}" width="120" height="{bh}" fill="{col}"/>')
            for wy in range(int(y0 + h - bh + 20), int(y0 + h - 20), 46):
                out.append(f'<rect x="{bx + 20}" y="{wy}" width="22" height="18" fill="#ffd98a" opacity="{0.35 + 0.3 * ((i + wy) % 3 == 0)}"/>')
    return "".join(out)


def s_bus(t):
    a = at("On the bus")
    body = [bg("g3", "#2b2f4a", "#1a1c2c"), window_city(t, 260, 620),
            '<rect x="0" y="240" width="1080" height="40" fill="#c9ccd8"/><rect x="0" y="860" width="1080" height="40" fill="#c9ccd8"/>',
            '<rect x="520" y="240" width="30" height="660" fill="#c9ccd8"/>',
            '<rect x="0" y="900" width="1080" height="1020" fill="#3a3f5c"/>',
            '<rect x="150" y="1000" width="780" height="900" rx="80" fill="#c0455c"/><rect x="190" y="1040" width="700" height="860" rx="60" fill="#d65a70"/>']
    vib = 3 * math.sin(t * 31) + 2 * math.sin(t * 17)
    body.append(f'<g transform="translate(0,{vib:.1f})">' + bust(540, 1010, 230, EMMA, "worried", t, blink_phase=0.4) + '</g>')
    body.append(cloud(560, 470, "He's annoyed.", pop(t, at("annoyed."), 0.35), 84))
    return doc(cam("".join(body), 1.02 + 0.03 * ramp(t, a, a + 2)), vignette())


def s_work(t):
    a = at("At work")
    ang = (t * 40) % 360
    body = [bg("g4", "#3b4a63", "#1f2738"),
            '<rect x="80" y="160" width="300" height="200" rx="10" fill="#2a3448"/>' + T(230, 285, "Q3 REPORT", 34, "#8fa3c9"),
            f'<circle cx="840" cy="300" r="110" fill="#f6f1ea"/><circle cx="840" cy="300" r="96" fill="#fff" stroke="#2a2420" stroke-width="6"/>'
            f'<line x1="840" y1="300" x2="{840 + 70 * math.sin(math.radians(ang))}" y2="{300 - 70 * math.cos(math.radians(ang))}" stroke="#2a2420" stroke-width="6" stroke-linecap="round"/>'
            f'<line x1="840" y1="300" x2="840" y2="240" stroke="#2a2420" stroke-width="9" stroke-linecap="round"/>',
            '<circle cx="540" cy="900" r="520" fill="url(#mon)"/>' + radial("mon", "#7fb8ff", 0.35)]
    body.append(bust(540, 960, 230, EMMA, "sad", t, blink_phase=1.3, rim="#8fc6ff"))
    body.append('<rect x="0" y="1290" width="1080" height="630" fill="#5b4636"/><rect x="0" y="1270" width="1080" height="40" fill="#7a5e49"/>'
                '<rect x="160" y="1090" width="760" height="200" rx="18" fill="#141a26"/><rect x="180" y="1110" width="720" height="160" rx="10" fill="#7fb8ff" opacity="0.5"/>')
    body.append(cloud(540, 470, "He's bored.", pop(t, at("bored."), 0.35), 84))
    return doc(cam("".join(body), 1.02 + 0.03 * ramp(t, a, a + 2.3)), vignette())


def s_hoodie(t):
    a, drop = at("By lunch"), at("hoodie.") - 0.6
    u = ramp(t, drop, drop + 0.9)
    body = [bg("g5", "#f2d6c0", "#e0b89b"), '<rect x="0" y="1180" width="1080" height="740" fill="#b98f6a"/>',
            '<rect x="0" y="1160" width="1080" height="40" fill="#8a6d58"/>',
            '<ellipse cx="860" cy="1210" rx="120" ry="30" fill="#ffffff"/><path d="M790,1200 q70,-60 140,0 Z" fill="#e9c27a"/>']
    body.append(bust(400, 880, 200, EMMA, "sad", t, blink_phase=2.1))
    # cardboard box with label
    body.append('<path d="M560,1010 L940,1010 L960,1320 L540,1320 Z" fill="#c9925e"/><path d="M560,1010 L940,1010 L900,960 L600,960 Z" fill="#a8743f"/>'
                + T(750, 1200, "HIS STUFF", 52, "#5a3a1e", font="Anton", weight=400))
    hy = 640 + u * 380
    hoodie = (f'<g transform="translate(750,{hy}) rotate({-8 + 8 * u})"><rect x="-170" y="-90" width="340" height="180" rx="30" fill="{LEO["shirt"]}"/>'
              '<path d="M-60,-90 q60,60 120,0" stroke="#2f5f86" stroke-width="10" fill="none"/>'
              '<rect x="-60" y="20" width="120" height="50" rx="14" fill="#2f5f86"/></g>')
    clip = '<defs><clipPath id="boxc"><rect x="0" y="0" width="1080" height="1040"/></clipPath></defs>'
    body.append(clip + f'<g clip-path="url(#boxc)">{hoodie}</g>')
    return doc(cam("".join(body), 1.0 + 0.04 * ramp(t, a, a + 3.2)), vignette())


def typed(t, text, start, end) -> str:
    n = int(len(text) * ramp(t, start, end) + 0.001) if end > start else len(text)
    return text[:n]


def s_typing(t):
    s_is, e_is = at("\"Is"), at("okay?\"") + 0.35
    d1 = at("Deletes it.")
    s_ok = at("\"ok.\"") - 0.25
    d2 = at("Deletes that")
    txt = ""
    if t < d1:
        txt = typed(t, "Is everything okay?", s_is, e_is)
    elif t < d1 + 0.8:
        txt = "Is everything okay?"[:int(19 * (1 - ramp(t, d1, d1 + 0.8)))]
    elif t < d2:
        txt = typed(t, "ok.", s_ok, s_ok + 0.4) if t >= s_ok else ""
    else:
        txt = "ok."[:int(3 * (1 - ramp(t, d2, d2 + 0.4)))]
    cursor = (t * 2) % 1 < 0.6
    keys = []
    for r_, row in enumerate(["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]):
        for c_, ch in enumerate(row):
            kx = 190 + c_ * 70 + r_ * 35
            ky = 1010 + r_ * 92
            hot = txt and txt[-1].upper() == ch and (t * 7) % 1 < 0.5
            keys.append(f'<rect x="{kx}" y="{ky}" width="60" height="78" rx="12" fill="{"#c9ccd8" if hot else "#ffffff"}"/>' + T(kx + 30, ky + 52, ch, 32, "#333", weight=700))
    screen = [chat_header(540, 200, 760), f'<rect x="160" y="980" width="760" height="420" fill="#d7d9e2"/>', "".join(keys),
              '<rect x="180" y="840" width="720" height="100" rx="50" fill="#ffffff" stroke="#d0d0da" stroke-width="3"/>',
              T(220, 906, txt + ("|" if cursor else ""), 44, INK, anchor="start", weight=700),
              bubble(230, 540, 130, 100, MSG_GREY, right=False) + T(295, 610, "k", 64, INK)]
    body = (bg("g6", "#1c1640", "#3b2a63") + bokeh(t, ["#8f7bff", "#ff8fb1"], seed=5)
            + phone(540, 760, 800, 1200, "".join(screen))
            )
    return doc(cam(body, 1.04), vignette())


def s_facedown(t):
    a = at("She is not")
    drop = ramp(t, a + 0.3, a + 0.6)
    bounce = 18 * math.sin(min(1, max(0, (t - a - 0.6) / 0.3)) * math.pi) if t > a + 0.6 else 0
    body = [bg("g7", "#2a1f3d", "#1a1426"), '<circle cx="540" cy="820" r="560" fill="url(#rg7)"/>', radial("rg7", "#ff5c7a", 0.25)]
    body.append(bust(540, 870, 250, EMMA, "angry", t, blink_phase=0.7))
    # crossed arms
    body.append(f'<path d="M260,1200 Q540,1080 820,1200 L820,1320 Q540,1220 260,1320 Z" fill="{_mix(EMMA["shirt"], 0.12)}"/>'
                f'<circle cx="275" cy="1250" r="50" fill="{EMMA["skin"]}"/><circle cx="805" cy="1250" r="50" fill="{EMMA["skin"]}"/>')
    body.append('<rect x="0" y="1330" width="1080" height="600" fill="#5b4636"/><rect x="0" y="1310" width="1080" height="40" fill="#7a5e49"/>')
    py = 900 + 420 * drop - bounce
    body.append(f'<g transform="translate(780,{py}) rotate({-20 + 20 * drop})"><rect x="-150" y="-40" width="300" height="60" rx="20" fill="#101018"/><rect x="-140" y="-36" width="280" height="10" rx="5" fill="#3a3a4a"/></g>')
    return doc(cam("".join(body), 1.0 + 0.05 * ramp(t, a, a + 3)), vignette())


def balloons(x, y, t, n=4, s=1.0, rise=0.0) -> str:
    cols = ["#ff5c7a", "#ffd23f", "#5bc0eb", "#9bc53d", "#c77dff"]
    out = []
    for i in range(n):
        bx = x + (i - (n - 1) / 2) * 95 * s + 14 * math.sin(t * 1.6 + i)
        by = y - 330 * s - (i % 2) * 70 * s + 10 * math.sin(t * 2 + i * 1.3) - rise
        out.append(f'<path d="M{x},{y} Q{(x + bx) / 2 + 20 * math.sin(t + i)},{(y + by) / 2} {bx},{by + 70 * s}" stroke="#ffffff" stroke-width="3" fill="none" opacity="0.8"/>'
                   f'<ellipse cx="{bx}" cy="{by}" rx="{62 * s}" ry="{76 * s}" fill="{cols[i % 5]}"/>'
                   f'<ellipse cx="{bx - 20 * s}" cy="{by - 26 * s}" rx="{14 * s}" ry="{22 * s}" fill="#ffffff" opacity="0.45"/>'
                   f'<path d="M{bx - 10 * s},{by + 80 * s} l{10 * s},{-12 * s} l{10 * s},{12 * s} Z" fill="{cols[i % 5]}"/>')
    return "".join(out)


def cake_box(x, y, s=1.0) -> str:
    return (f'<rect x="{x - 130 * s}" y="{y - 100 * s}" width="{260 * s}" height="{200 * s}" rx="{10 * s}" fill="#fff6ea" stroke="#e6cfb2" stroke-width="{5 * s}"/>'
            f'<rect x="{x - 12 * s}" y="{y - 100 * s}" width="{24 * s}" height="{200 * s}" fill="#ff5c7a"/>'
            f'<path d="M{x},{y - 100 * s} q{-60 * s},{-60 * s} {-70 * s},0 q{40 * s},{20 * s} {70 * s},0 q{60 * s},{-60 * s} {70 * s},0 q{-40 * s},{20 * s} {-70 * s},0" fill="#ff5c7a"/>')


def bakery_bg(t) -> str:
    lamps = "".join(f'<line x1="{x}" y1="0" x2="{x}" y2="170" stroke="#6b4a32" stroke-width="5"/><path d="M{x - 70},230 Q{x},140 {x + 70},230 Z" fill="#ffcf5c"/>'
                    f'<circle cx="{x}" cy="250" r="150" fill="url(#lamp)" opacity="{0.7 + 0.05 * math.sin(t * 3 + x)}"/>' for x in (230, 850))
    case = ('<rect x="0" y="1180" width="1080" height="740" fill="#a86b4a"/><rect x="0" y="1150" width="1080" height="50" fill="#7a4a30"/>'
            '<rect x="40" y="980" width="1000" height="180" rx="14" fill="#dff3ff" opacity="0.55" stroke="#ffffff" stroke-width="4"/>'
            + "".join(f'<ellipse cx="{120 + i * 120}" cy="1110" rx="46" ry="26" fill="{c}"/>'
                      for i, c in enumerate(["#e9a65a", "#f6d38a", "#d9825b", "#f4b6c2", "#e9a65a", "#c98a4a", "#f6d38a", "#f4b6c2"])))
    board = ('<rect x="300" y="330" width="480" height="170" rx="16" fill="#2f2a26" stroke="#c9925e" stroke-width="10"/>'
             + T(540, 440, "FRESH CAKES", 64, "#f6efe2", font="Anton", weight=400))
    return radial("lamp", "#ffd98a", 0.6) + bg("g8", "#ffe3c4", "#f2b98f") + lamps + board + case


def s_bakery(t):
    a = at("What she")
    wipe = ramp(t, a - 0.2, a + 0.5)
    leo_in = ramp(t, at("Leo,"), at("Leo,") + 0.6)
    box_in = pop(t, at("A cake box"), 0.4)
    bal_in = ramp(t, at("Balloons in"), at("Balloons in") + 0.7)
    body = [bakery_bg(t)]
    for i, x in enumerate((150, 930)):   # queue
        body.append(f'<g opacity="0.55">{bust(x, 960, 120, dict(shirt="#8a7a6a", skin="#d9a77e", hair="#3a2a20"), "calm", t, blink_phase=i)}</g>')
    lx = 540 + (1 - ease(leo_in)) * 700
    leo = bust(lx, 900, 210, LEO, "hopeful", t, blink_phase=0.2)
    if bal_in > 0:
        body.append(f'<g opacity="{bal_in}">' + balloons(lx + 300, 1060, t, 4, 1.0, rise=-200 * (1 - bal_in)) + '</g>')
    body.append(leo)
    if box_in > 0:
        body.append(scaled(cake_box(lx - 250, 1130, 1.0), lx - 250, 1130, box_in))
    tag_k = pop(t, at("across town"), 0.35)
    body.append(scaled('<rect x="300" y="560" width="480" height="96" rx="48" fill="#1d1a24"/>' + T(540, 624, "ACROSS TOWN", 52, "#ffd23f", font="Anton", weight=400), 540, 608, tag_k))
    night = f'<g opacity="{1 - wipe}">' + bg("gw", "#1c1640", "#3b2a63") + '</g>'
    return doc(cam("".join(body), 1.0 + 0.04 * ramp(t, a, a + 7)), night, vignette())


def s_knuckle(t):
    a, tap = at("Phone pinned"), at("\"k\" with")
    body = [bakery_bg(t), f'<rect width="{W}" height="{H}" fill="#000" opacity="0.08"/>']
    body.append(balloons(930, 1150, t, 3, 1.1))
    body.append(bust(470, 880, 280, LEO, "worried", t, blink_phase=0.9, sweat=True, bob_amp=4))
    # phone pinned between cheek and shoulder
    sent = t >= tap + 0.1
    scr = (bubble(-60, -90, 120, 90, MSG_BLUE) + T(0, -30, "k", 56, "#ffffff")) if sent else T(0, -20, "|" if (t * 2) % 1 < .6 else "", 50, INK)
    body.append(f'<g transform="translate(760,980) rotate(-28)"><rect x="-110" y="-200" width="220" height="400" rx="34" fill="#101018"/>'
                f'<rect x="-94" y="-184" width="188" height="368" rx="26" fill="#f7f7fb"/><g transform="translate(0,40)">{scr}</g></g>')
    # knuckle (fist) moving in to tap
    u = ease(ramp(t, tap - 0.5, tap)) - ease(ramp(t, tap + 0.15, tap + 0.6))
    fx, fy = 1000 - 170 * u, 1250 - 170 * u
    body.append(f'<g transform="translate({fx},{fy})"><rect x="-90" y="-70" width="180" height="150" rx="60" fill="{LEO["skin"]}" filter="url(#soft)"/>'
                + "".join(f'<path d="M{-70 + i * 46},-60 q20,-18 40,0" stroke="{_mix(LEO["skin"], 0.3)}" stroke-width="7" fill="none"/>' for i in range(4))
                + f'<rect x="-40" y="70" width="140" height="200" fill="{LEO["shirt"]}"/></g>')
    if t >= tap:
        k = pop(t, tap, 0.25) * max(0, 1 - (t - tap) / 0.9)
        star = "".join(f'<line x1="760" y1="940" x2="{760 + 120 * math.cos(i * 0.785)}" y2="{940 + 120 * math.sin(i * 0.785)}" stroke="#ffd23f" stroke-width="14" stroke-linecap="round"/>' for i in range(8))
        body.append(f'<g opacity="{k}">{star}</g>' + scaled(T(760, 700, "TAP!", 110, "#ffd23f", font="Anton", weight=400, extra='stroke="#1d1a24" stroke-width="12" style="paint-order:stroke"'), 760, 660, k))
    return doc(cam("".join(body), 1.04 + 0.05 * ramp(t, a, a + 4.5)), vignette())


def s_door(t):
    a, bell, cake_t = at("Seven"), at("doorbell.") - 0.2, at("A cake that")
    openu = ramp(t, bell + 0.3, bell + 1.0)
    body = [bg("g9", "#3a2f4a", "#221b2e"), '<rect x="0" y="1300" width="1080" height="620" fill="#4a3a30"/>']
    hall = (f'<rect x="250" y="300" width="580" height="1000" fill="#ffd98a"/><circle cx="540" cy="700" r="400" fill="url(#hl)" opacity="{openu}"/>'
            + radial("hl", "#fff3c4", 0.9))
    body.append(hall)
    if openu > 0:
        body.append(f'<g opacity="{openu}">' + balloons(540, 1250, t, 5, 1.15, rise=300 * ramp(t, bell + 0.6, bell + 2.0)) + '</g>')
    dw = 580 * (1 - 0.82 * openu)
    body.append(f'<path d="M250,300 L{250 + dw},{300 + 40 * openu} L{250 + dw},{1300 - 40 * openu} L250,1300 Z" fill="#7a4a30" stroke="#5a3520" stroke-width="8"/>'
                f'<circle cx="{250 + dw - 50 * (1 - openu) - 10}" cy="820" r="18" fill="#ffd23f"/>')
    body.append('<rect x="230" y="280" width="620" height="30" fill="#5a3520"/><rect x="230" y="280" width="30" height="1030" fill="#5a3520"/><rect x="820" y="280" width="30" height="1030" fill="#5a3520"/>')
    clock_k = pop(t, a, 0.35) * (1 - ramp(t, bell + 0.4, bell + 0.8))
    body.append(scaled('<rect x="330" y="120" width="420" height="140" rx="26" fill="#101018"/>' + T(540, 222, "7:00 PM", 92, "#ff8a5c", font="Anton", weight=400), 540, 190, clock_k))
    if t >= bell and t < bell + 0.8:
        body.append(scaled(T(540, 230, "DING DONG", 110, "#ffd23f", font="Anton", weight=400, extra='stroke="#1d1a24" stroke-width="12" style="paint-order:stroke"'), 540, 190, pop(t, bell, 0.25)))
    ck = ramp(t, cake_t - 0.1, cake_t + 0.6)
    if ck > 0:
        cy = 1500 - 300 * ease(ck)
        flick = "".join(f'<ellipse cx="{x}" cy="{cy - 150 + 4 * math.sin(t * 20 + x)}" rx="10" ry="{20 + 4 * math.sin(t * 15 + x)}" fill="#ffd23f"/>'
                        f'<rect x="{x - 6}" y="{cy - 140}" width="12" height="50" fill="#ffffff"/>' for x in (440, 540, 640))
        body.append(f'<ellipse cx="540" cy="{cy + 90}" rx="270" ry="40" fill="#e9e9f0"/><rect x="300" y="{cy - 90}" width="480" height="180" rx="30" fill="#ffb3c6"/>'
                    f'<rect x="300" y="{cy - 90}" width="480" height="50" rx="25" fill="#fff6ea"/>' + flick
                    + T(540, cy + 30, typed(t, "Happy birthday, Emma", at("\"Happy"), at("Emma.\"") + 0.4), 40, "#b0304e"))
    return doc(cam("".join(body), 1.0 + 0.06 * ramp(t, a, a + 4.8)), vignette())


def s_sorry(t):
    talk = (at("\"Sorry"), at("full.\"") + 0.5)
    body = [bg("g10", "#ffd98a", "#f2a35e"), bokeh(t, ["#ffffff", "#ffe8b0"], seed=9, op=0.25)]
    body.append(balloons(860, 1200, t, 3, 1.1))
    body.append(bust(480, 900, 260, LEO, "happy" if t > at("full.\"") else "hopeful", t, talk=talk, sweat=True, breath=2.6, bob_amp=10))
    body.append(scaled(cake_box(480, 1330, 1.15), 480, 1330, 1))
    b = pop(t, at("My hands"), 0.3)
    body.append(scaled('<rect x="520" y="300" width="500" height="150" rx="40" fill="#ffffff" filter="url(#soft)"/><path d="M600,440 l-40,70 l90,-70 Z" fill="#ffffff"/>'
                       + T(770, 395, "My hands were full!", 46, INK), 770, 375, b))
    return doc(cam("".join(body), 1.03), vignette())


def s_laugh(t):
    a, cry = at("She laughs."), at("almost cries.")
    bounce = 10 * abs(math.sin(t * 9)) if t < cry else 0
    body = [bg("g11", "#ffcf9e", "#f08a7a"), bokeh(t, ["#ffffff", "#ffe8b0", "#ffb3c6"], seed=4, op=0.3)]
    face = "happy" if t < cry + 0.2 else "hopeful"
    body.append(f'<g transform="translate(0,{-bounce})">' + bust(540, 900, 300, EMMA, face, t, tears=ramp(t, cry - 0.2, cry + 0.6), blink_phase=0.3) + '</g>')
    return doc(cam("".join(body), 1.0 + 0.07 * ramp(t, a, a + 2.8)), vignette())


def s_ending(t):
    a = at("She'd spent")
    body = [bg("g12", "#3a2a4a", "#1e1628"), '<circle cx="540" cy="900" r="620" fill="url(#lampE)"/>', radial("lampE", "#ffb36b", 0.45)]
    body.append('<rect x="80" y="1000" width="920" height="420" rx="90" fill="#6b4f7a"/><rect x="60" y="900" width="140" height="520" rx="60" fill="#5a4168"/>'
                '<rect x="880" y="900" width="140" height="520" rx="60" fill="#5a4168"/>')
    body.append(balloons(860, 900, t, 3, 0.9))
    body.append(bust(350, 860, 170, EMMA, "happy", t, blink_phase=0.5))
    body.append(bust(730, 860, 175, LEO, "calm", t, blink_phase=1.7))
    body.append('<rect x="0" y="1420" width="1080" height="500" fill="#3a2c24"/>')
    body.append(phone(300, 1350, 170, 300, bubble(240, 1300, 70, 70, MSG_GREY, right=False) + T(275, 1350, "k", 40, INK)))
    flick = "".join(f'<ellipse cx="{x}" cy="{1215 + 3 * math.sin(t * 20 + x)}" rx="8" ry="{16 + 3 * math.sin(t * 15 + x)}" fill="#ffd23f"/>'
                    f'<rect x="{x - 5}" y="1225" width="10" height="40" fill="#fff"/>' for x in (700, 760))
    body.append('<rect x="610" y="1260" width="240" height="110" rx="22" fill="#ffb3c6"/><rect x="610" y="1260" width="240" height="34" rx="17" fill="#fff6ea"/>' + flick)
    return doc(cam("".join(body), 1.08 - 0.08 * ramp(t, a, a + 3.5)), vignette())


SCENES = {  # name: (frame function, first phrase, next scene's first phrase or None)
    "chat": (s_chat, None, "No period."), "zoom_k": (s_zoom, "No period.", "On the bus"),
    "bus": (s_bus, "On the bus", "At work"), "work": (s_work, "At work", "By lunch"), "hoodie": (s_hoodie, "By lunch", "She types"),
    "typing": (s_typing, "She types", "She is not"), "facedown": (s_facedown, "She is not", "What she"),
    "bakery": (s_bakery, "What she", "Phone pinned"), "knuckle": (s_knuckle, "Phone pinned", "Seven"),
    "door": (s_door, "Seven", "Leo, out of"), "sorry": (s_sorry, "Leo, out of", "She laughs."),
    "laugh": (s_laugh, "She laughs.", "She'd spent"), "ending": (s_ending, "She'd spent", None),
}


def window(name: str) -> tuple[float, float]:
    _, first, nxt = SCENES[name]
    a = at(first) if first else 0.0
    b = at(nxt) if nxt else WORDS[-1]["end"] + 0.3
    return max(0.0, a - 0.7), b + 1.0


def _render(name: str) -> str:
    fn = SCENES[name][0]
    a, b = window(name)
    render_animation(fn, a, b, DST / f"{name}.png")
    return name


def build(names=None, workers=3) -> None:
    DST.mkdir(parents=True, exist_ok=True)
    names = names or list(SCENES)
    with ProcessPoolExecutor(workers) as ex:
        for n in ex.map(_render, names):
            print("rendered", n, flush=True)


def stills(names=None, out=None) -> Path:
    """Contact sheet of one mid frame per scene (fast check before the full render)."""
    from modules.illustration_kit import render_svg
    from PIL import Image
    names = names or list(SCENES)
    tmp = DST / "_stills"
    tmp.mkdir(parents=True, exist_ok=True)
    ims = []
    for n in names:
        a, b = window(n)
        tt = a + 0.7 + (b - a - 1.7) * 0.75
        render_svg(SCENES[n][0](tt), tmp / f"{n}.png", W, H)
        ims.append(Image.open(tmp / f"{n}.png").convert("RGB").resize((270, 480)))
    sheet = Image.new("RGB", (7 * 280, ((len(ims) + 6) // 7) * 490), "white")
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % 7) * 280, (i // 7) * 490))
    out = out or tmp / "sheet.png"
    sheet.save(out)
    return out


if __name__ == "__main__":
    if sys.argv[1:2] == ["stills"]:
        print(stills(sys.argv[2:] or None))
    else:
        build(sys.argv[1:] or None)
