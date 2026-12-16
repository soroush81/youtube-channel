"""Short "k", v2 look (owner, 2026-12-16: "شخصیتا بیش از حد بزرگن ... محیطم نشون داده بشه ... چشما معمولی ... در حد
شورت ۶ و ۷" and "چشا بسته اس یه کم بازتر"): the S5/S6 illustration-kit characters at normal size inside full
environments, with small open eyes (white + pupil + highlight), brows, blinks and a talking mouth. Animated with
modules/svg_anim.py on the narration clock.

Run:  python stories/k_short_v2.py sample      -> 2-scene sample clip for the owner
      python stories/k_short_v2.py [scene ...]  -> animations next to illustrations/<scene>.png
"""
from __future__ import annotations

import math
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.illustration_kit import figure  # noqa: E402
from modules.svg_anim import ease, pop, ramp, render_animation, scaled  # noqa: E402
from stories.k_short import (DST, H, INK, MSG_BLUE, MSG_GREY, PRJ, W, T, at, bg, bubble, cam, cloud, doc,  # noqa: E402
                             long_message, radial, vignette, window_city)
from stories.why_we_stay_up_late import up  # noqa: E402

EMMA = dict(shirt="#e8637f", skin="#f3cba8", hair="#4a2c1d", hair_style="long", pants="#3a3f5c", shoes="#2a2420")
LEO = dict(shirt="#3f7cac", skin="#c68a5e", hair="#1f1611", hair_style="short", pants="#2f3444", shoes="#2a2420")
DARK = "#2a2420"


# ----------------------------------------------------------------------------------- open-eyed head
def head(x, y, s, p, expr="calm", t=0.0, *, talk=None, blink_phase=0.0, look=0.0, tears=0.0) -> str:
    """Redraws the head of an illustration_kit person (shoulder line y, scale s) with open eyes and brows."""
    hx, hy, r = x, y - 92 * s, 64 * s
    skin, hair = p["skin"], p["hair"]
    out = [f'<circle cx="{hx}" cy="{hy}" r="{r}" fill="{skin}"/>']
    st = p.get("hair_style", "short")
    if st in ("short", "long", "bun"):
        out.append(f'<path d="M{hx - r},{hy + 4 * s} Q{hx - r - 4 * s},{hy - r - 12 * s} {hx + 6 * s},{hy - r - 4 * s} '
                   f'Q{hx + r + 8 * s},{hy - r + 6 * s} {hx + r},{hy + 2 * s} Q{hx + r - 18 * s},{hy - 34 * s} {hx - 8 * s},{hy - 40 * s} '
                   f'Q{hx - r + 16 * s},{hy - 34 * s} {hx - r},{hy + 4 * s} Z" fill="{hair}"/>')
    out += [f'<circle cx="{hx + d * 36 * s}" cy="{hy + 22 * s}" r="{10 * s}" fill="#e8907e" opacity="0.35"/>' for d in (-1, 1)]
    ey = hy + 4 * s
    closed = (t + blink_phase) % 3.6 < 0.13
    happy = expr in ("happy", "laugh")
    for d in (-1, 1):
        ex = hx + d * 22 * s
        if closed or happy:
            out.append(f'<path d="M{ex - 9 * s},{ey + (2 if happy else 0) * s} Q{ex},{ey + (-8 if happy else 5) * s} {ex + 9 * s},{ey + (2 if happy else 0) * s}" '
                       f'stroke="{DARK}" stroke-width="{4 * s}" fill="none" stroke-linecap="round"/>')
        else:
            pr = 5.6 * s if expr != "shocked" else 3.6 * s
            out.append(f'<ellipse cx="{ex}" cy="{ey}" rx="{9.5 * s}" ry="{10.5 * s}" fill="#ffffff" stroke="{DARK}" stroke-width="{1.6 * s}"/>'
                       f'<circle cx="{ex + look * 3 * s}" cy="{ey + 1 * s}" r="{pr}" fill="{DARK}"/>'
                       f'<circle cx="{ex + look * 3 * s - 2 * s}" cy="{ey - 2 * s}" r="{1.8 * s}" fill="#ffffff"/>')
        # brows
        tilt = {"worried": -5, "sad": -4, "angry": 6, "shocked": -2}.get(expr, 0) * s
        by = hy - 13 * s - (4 * s if expr == "shocked" else 0)
        inner_y = by - (5 * s if expr in ("worried", "sad") else 0) + (6 * s if expr == "angry" else 0)
        outer_y = by
        ix, ox = ex - d * 9 * s, ex + d * 9 * s
        out.append(f'<path d="M{ix},{inner_y} L{ox},{outer_y}" stroke="{hair}" stroke-width="{4.2 * s}" stroke-linecap="round"/>')
    my = hy + 30 * s
    if talk and talk[0] <= t <= talk[1]:
        o = 0.3 + 0.7 * abs(math.sin(t * 14)) * (0.75 + 0.25 * math.sin(t * 5.1))
        out.append(f'<ellipse cx="{hx}" cy="{my}" rx="{10 * s}" ry="{(2.5 + 8 * o) * s}" fill="#5a2430"/>')
    elif expr in ("happy", "laugh"):
        out.append(f'<path d="M{hx - 17 * s},{my - 4 * s} Q{hx},{my + 18 * s} {hx + 17 * s},{my - 4 * s} Z" fill="#5a2430"/>'
                   f'<path d="M{hx - 12 * s},{my + 2 * s} Q{hx},{my + 11 * s} {hx + 12 * s},{my + 2 * s}" fill="#e0707a"/>')
    elif expr in ("sad", "worried"):
        out.append(f'<path d="M{hx - 12 * s},{my + 6 * s} Q{hx},{my - 4 * s} {hx + 12 * s},{my + 6 * s}" stroke="{DARK}" stroke-width="{4 * s}" fill="none" stroke-linecap="round"/>')
    elif expr == "angry":
        out.append(f'<path d="M{hx - 12 * s},{my + 2 * s} L{hx + 12 * s},{my + 2 * s}" stroke="{DARK}" stroke-width="{4.5 * s}" stroke-linecap="round"/>')
    elif expr == "shocked":
        out.append(f'<ellipse cx="{hx}" cy="{my + 2 * s}" rx="{7 * s}" ry="{9 * s}" fill="#5a2430"/>')
    else:
        out.append(f'<path d="M{hx - 13 * s},{my} Q{hx},{my + 10 * s} {hx + 13 * s},{my}" stroke="{DARK}" stroke-width="{4 * s}" fill="none" stroke-linecap="round"/>')
    if tears > 0:
        for d in (-1, 1):
            ex = hx + d * 24 * s
            out.append(f'<path d="M{ex},{ey + 10 * s} L{ex + d * 2 * s},{ey + (10 + 26 * tears) * s}" stroke="#8fd3ff" stroke-width="{4 * s}" stroke-linecap="round"/>')
    return "".join(out)


def char_up(x, y, s, p, expr, t, bob=4.0, phase=0.0, **kw) -> str:
    """Upper body (illustration_kit.up geometry) with the open-eyed head, gentle breathing."""
    dy = bob * math.sin(t * 2.1 + phase)
    return f'<g transform="translate(0,{dy:.2f})">' + up(p, x, y, s, "calm") + head(x, y, s, p, expr, t, blink_phase=phase, **kw) + '</g>'


def char_full(x, ground, s, p, expr, t, arms="down", bob=3.0, phase=0.0, **kw) -> str:
    dy = bob * math.sin(t * 2.1 + phase)
    y = ground - 760 * s
    return (f'<g transform="translate(0,{dy:.2f})">' + figure(x, ground, s, p, "calm", arms=arms)
            + head(x, y, s, p, expr, t, blink_phase=phase, **kw) + '</g>')


def phone_in_hands(x, y, s, p, glow=True) -> str:
    g = f'<circle cx="{x}" cy="{y - 40 * s}" r="{170 * s}" fill="url(#pglow)" opacity="0.7"/>' + radial("pglow", "#bfe3ff", 0.7) if glow else ""
    return (g + f'<rect x="{x - 34 * s}" y="{y - 60 * s}" width="{68 * s}" height="{118 * s}" rx="{11 * s}" fill="#14161a"/>'
            f'<rect x="{x - 27 * s}" y="{y - 52 * s}" width="{54 * s}" height="{100 * s}" rx="{7 * s}" fill="#dfe9f2"/>'
            f'<circle cx="{x - 44 * s}" cy="{y + 20 * s}" r="{22 * s}" fill="{p["skin"]}"/><circle cx="{x + 44 * s}" cy="{y + 20 * s}" r="{22 * s}" fill="{p["skin"]}"/>')


# ----------------------------------------------------------------------------------- environments
def bedroom_night(t) -> str:
    return (bg("bn", "#1b1d33", "#2a2540")
            + '<rect x="620" y="250" width="330" height="400" rx="10" fill="#22304f" stroke="#3a3550" stroke-width="16"/>'
            + '<line x1="785" y1="250" x2="785" y2="650" stroke="#3a3550" stroke-width="10"/>'
            + f'<circle cx="880" cy="340" r="34" fill="#f4ead8" opacity="{0.8 + 0.05 * math.sin(t * 2)}"/><circle cx="895" cy="328" r="30" fill="#22304f"/>'
            + "".join(f'<circle cx="{660 + (i * 53) % 260}" cy="{290 + (i * 97) % 320}" r="3" fill="#fff" opacity="{0.4 + 0.4 * math.sin(t * 3 + i)}"/>' for i in range(9))
            + '<rect x="70" y="330" width="220" height="300" rx="10" fill="#3a3550"/><rect x="95" y="360" width="170" height="110" fill="#5b4f7a"/>'
            + '<rect x="40" y="1060" width="1000" height="300" rx="40" fill="#3d3a63"/>'
            + '<rect x="60" y="900" width="420" height="200" rx="60" fill="#d9d3e6" opacity="0.35"/>'
            + '<rect x="0" y="1360" width="1080" height="560" fill="#241f33"/>'
            + '<rect x="820" y="1000" width="200" height="300" rx="12" fill="#3a2f28"/><rect x="870" y="940" width="18" height="70" fill="#5a4a3a"/>'
            + '<path d="M830,940 L930,940 L905,880 L855,880 Z" fill="#ffd98a" opacity="0.9"/><circle cx="880" cy="930" r="120" fill="url(#lampg)" opacity="0.5"/>'
            + radial("lampg", "#ffd98a", 0.6))


def bus_interior(t) -> str:
    out = [bg("bi", "#3a3f5c", "#262a3e"), window_city(t, 300, 520),
           '<rect x="0" y="280" width="1080" height="30" fill="#c9ccd8"/><rect x="0" y="810" width="1080" height="30" fill="#c9ccd8"/>',
           '<rect x="355" y="280" width="24" height="560" fill="#c9ccd8"/><rect x="715" y="280" width="24" height="560" fill="#c9ccd8"/>',
           '<rect x="0" y="840" width="1080" height="1080" fill="#4a4f6c"/>',
           '<rect x="950" y="0" width="22" height="1400" fill="#d8b04a"/>',
           '<rect x="0" y="1330" width="1080" height="590" fill="#2f3248"/>']
    for x in (120, 520):   # seats
        out.append(f'<rect x="{x}" y="960" width="330" height="380" rx="40" fill="#b8455a"/><rect x="{x + 20}" y="990" width="290" height="330" rx="30" fill="#d0566c"/>')
    return "".join(out)


# ----------------------------------------------------------------------------------- scenes
def s_chat2(t):
    tk = at("k.", 3.5)
    body = [bedroom_night(t)]
    body.append(char_up(540, 1060, 1.25, EMMA, "calm" if t < tk else "shocked", t, phase=0.3, look=0.0))
    body.append(phone_in_hands(540, 1230, 1.2, EMMA))
    body.append('<path d="M0,1330 Q540,1260 1080,1330 L1080,1920 L0,1920 Z" fill="#4b4f7a"/>'
                '<path d="M0,1330 Q540,1260 1080,1330" stroke="#5d6190" stroke-width="16" fill="none"/>')
    # floating chat card
    card_k = ramp(t, 0.0, 0.4)
    msg, mh = long_message(170, 330, 520, ramp(t, 0.1, 0.6)) if t > 0.1 else ("", 560)
    card = [f'<rect x="120" y="230" width="820" height="{mh + 330}" rx="40" fill="#ffffff" opacity="0.96" filter="url(#soft)"/>',
            T(530, 300, "Leo", 40, "#555", weight=900), '<line x1="160" y1="320" x2="900" y2="320" stroke="#e5e5ee" stroke-width="3"/>',
            f'<g transform="translate(220,0)">{msg}</g>']
    if t > 1.0:
        card.append(T(900, 330 + mh + 40, "Delivered", 26, "#9a9aa8", anchor="end", weight=800))
    if 1.6 < t < tk:
        card.append(bubble(170, 330 + mh + 70, 150, 76, MSG_GREY, right=False))
        card += [f'<circle cx="{208 + i * 36}" cy="{330 + mh + 108 - 9 * abs(math.sin(t * 6 + i * 0.8))}" r="10" fill="#9a9aa8"/>' for i in range(3)]
    if t >= tk:
        card.append(scaled(bubble(170, 330 + mh + 70, 120, 92, MSG_GREY, right=False) + T(230, 330 + mh + 135, "k", 58, INK),
                           230, 330 + mh + 116, pop(t, tk, 0.3)))
    body.append(f'<g opacity="{card_k}" transform="translate(540,120) scale(0.72) translate(-530,{-200 + (1 - ease(card_k)) * 40})">' + "".join(card) + '</g>')
    shake = 6 * math.sin(t * 60) * max(0, 1 - (t - tk) / 0.35) if t >= tk else 0
    return doc(cam("".join(body), 1.0 + 0.04 * ramp(t, 0, 4.7), dx=shake), vignette())


def s_bus2(t):
    a = at("On the bus")
    body = [bus_interior(t)]
    vib = 2.5 * math.sin(t * 31) + 1.5 * math.sin(t * 17)
    body.append(f'<g transform="translate(0,{vib:.1f})">')
    body.append(char_up(270, 1050, 1.15, EMMA, "worried", t, phase=0.5, look=-0.6))
    body.append(char_up(770, 1080, 1.0, dict(shirt="#6b8f71", skin="#d9a77e", hair="#2a2420", hair_style="short"), "calm", t, phase=2.0, look=0.4))
    body.append(phone_in_hands(270, 1280, 1.05, EMMA, glow=True))
    body.append('</g>')
    body.append('<rect x="60" y="1360" width="420" height="560" rx="50" fill="#b8455a"/><rect x="560" y="1360" width="420" height="560" rx="50" fill="#b8455a"/>'
                '<rect x="60" y="1360" width="420" height="40" rx="20" fill="#d0566c"/><rect x="560" y="1360" width="420" height="40" rx="20" fill="#d0566c"/>')
    body.append(cloud(470, 560, "He's annoyed.", pop(t, at("annoyed."), 0.35), 72))
    return doc(cam("".join(body), 1.0 + 0.03 * ramp(t, a, a + 2)), vignette())


def arms_to(x, y, s, p, tx, ty, spread=50) -> str:
    """Both arms of an up()/figure() character reaching to a point (holding something)."""
    sl, sk, sw = p["shirt"], p["skin"], 44 * s
    out = []
    for d in (-1, 1):
        hx, hy = tx + d * spread * s, ty
        out.append(f'<path d="M{x + d * 100 * s},{y + 60 * s} Q{x + d * 150 * s},{(y + hy) / 2 + 40 * s} {hx},{hy}" stroke="{sl}" '
                   f'stroke-width="{sw}" stroke-linecap="round" fill="none"/><circle cx="{hx}" cy="{hy}" r="{24 * s}" fill="{sk}"/>')
    return "".join(out)


def sweat(x, y, s, t) -> str:
    return "".join(f'<path d="M{x + dx * s},{y + (dy + 30 * ((t * 1.3 + k * 0.4) % 1)) * s} q{8 * s},{14 * s} 0,{20 * s} q{-8 * s},{-6 * s} 0,{-20 * s} Z" '
                   f'fill="#8fd3ff" opacity="{1 - (t * 1.3 + k * 0.4) % 1}"/>' for k, (dx, dy) in enumerate([(-80, -130), (78, -120)]))


def wall_clock(x, y, r, ang_h, ang_m) -> str:
    return (f'<circle cx="{x}" cy="{y}" r="{r + 10}" fill="#5a4636"/><circle cx="{x}" cy="{y}" r="{r}" fill="#fffaf0"/>'
            f'<line x1="{x}" y1="{y}" x2="{x + r * 0.5 * math.sin(ang_h)}" y2="{y - r * 0.5 * math.cos(ang_h)}" stroke="{DARK}" stroke-width="{r * 0.1}" stroke-linecap="round"/>'
            f'<line x1="{x}" y1="{y}" x2="{x + r * 0.8 * math.sin(ang_m)}" y2="{y - r * 0.8 * math.cos(ang_m)}" stroke="{DARK}" stroke-width="{r * 0.06}" stroke-linecap="round"/>')


def office(t) -> str:
    return (bg("of", "#e7e1d6", "#d6cdbf") + '<rect x="0" y="1000" width="1080" height="920" fill="#b9ab98"/>'
            + '<rect x="600" y="230" width="380" height="330" rx="8" fill="#a9c9e0" stroke="#8a7a68" stroke-width="12"/>'
            + '<line x1="790" y1="230" x2="790" y2="560" stroke="#8a7a68" stroke-width="8"/>'
            + '<rect x="80" y="260" width="330" height="20" fill="#8a6d58"/>'
            + "".join(f'<rect x="{100 + i * 46}" y="{180 + (i % 3) * 8}" width="36" height="{80 - (i % 3) * 8}" fill="{c}"/>'
                      for i, c in enumerate(["#c9736b", "#5b6b8c", "#d9a441", "#8aa37b", "#7a6fa8", "#c9736b"]))
            + wall_clock(500, 350, 62, t * 0.05, t * 0.9)
            + '<rect x="560" y="760" width="420" height="24" rx="8" fill="#8a6d58"/><rect x="640" y="640" width="200" height="120" rx="10" fill="#2a3448"/>')


def s_work2(t):
    a = at("At work")
    body = [office(t)]
    body.append(f'<g opacity="0.85">{char_up(740, 700, 0.55, dict(shirt="#7a6fa8", skin="#c68a5e", hair="#1f1611", hair_style="curly"), "calm", t, phase=1.0)}</g>')
    body.append('<rect x="560" y="760" width="420" height="24" rx="8" fill="#8a6d58"/>')
    body.append(char_up(330, 1020, 1.15, EMMA, "sad", t, phase=1.3, look=1.0))
    body.append('<rect x="520" y="900" width="420" height="270" rx="16" fill="#1d2433"/><rect x="540" y="920" width="380" height="220" rx="8" fill="#7fb8ff" opacity="0.55"/>'
                '<rect x="700" y="1170" width="60" height="100" fill="#1d2433"/>'
                '<rect x="40" y="1260" width="1000" height="40" rx="12" fill="#8a6d58"/><rect x="60" y="1300" width="960" height="620" fill="#6b5240"/>')
    body.append(cloud(380, 560, "He's bored.", pop(t, at("bored."), 0.35), 72))
    return doc(cam("".join(body), 1.0 + 0.03 * ramp(t, a, a + 2.3)), vignette())


def cafe(t) -> str:
    return (bg("cf", "#f3dcc4", "#e8c6a6") + '<rect x="0" y="1020" width="1080" height="900" fill="#c49a74"/>'
            + '<rect x="90" y="250" width="900" height="420" rx="10" fill="#cfe6f2" stroke="#8a6d58" stroke-width="14"/>'
            + '<line x1="540" y1="250" x2="540" y2="670" stroke="#8a6d58" stroke-width="10"/>'
            + "".join(f'<rect x="{110 + i * 140 - (t * 40) % 140}" y="{520}" width="90" height="140" fill="#b9c9d6"/>' for i in range(8))
            + '<path d="M90,250 L990,250 L960,190 L120,190 Z" fill="#c9736b"/>'
            + "".join(f'<path d="M{120 + i * 105},190 l52,60 l52,-60 Z" fill="{"#f6f1ea" if i % 2 else "#c9736b"}"/>' for i in range(8))
            + '<rect x="820" y="760" width="40" height="120" fill="#6b8f71"/><circle cx="840" cy="740" r="70" fill="#8aa37b"/>')


def s_hoodie2(t):
    a, drop = at("By lunch"), at("hoodie.") - 0.6
    u = ramp(t, drop, drop + 0.9)
    body = [cafe(t), char_up(300, 1030, 1.15, EMMA, "sad", t, phase=2.1, look=1.0)]
    body.append('<rect x="20" y="1250" width="1040" height="40" rx="12" fill="#8a6d58"/><rect x="40" y="1290" width="1000" height="630" fill="#6b5240"/>'
                '<ellipse cx="230" cy="1250" rx="120" ry="24" fill="#ffffff"/><path d="M160,1240 q70,-50 140,0 Z" fill="#e9c27a"/>')
    hy = 620 + u * 470
    hoodie = (f'<g transform="translate(770,{hy}) rotate({-10 + 10 * u})"><rect x="-150" y="-80" width="300" height="160" rx="28" fill="{LEO["shirt"]}"/>'
              '<path d="M-55,-80 q55,55 110,0" stroke="#2f5f86" stroke-width="10" fill="none"/><rect x="-55" y="15" width="110" height="45" rx="12" fill="#2f5f86"/></g>')
    body.append('<defs><clipPath id="bx"><rect width="1080" height="1110"/></clipPath></defs>' + f'<g clip-path="url(#bx)">{hoodie}</g>')
    body.append('<path d="M590,1100 L950,1100 L965,1260 L575,1260 Z" fill="#c9925e"/><path d="M590,1100 L950,1100 L915,1060 L625,1060 Z" fill="#a8743f"/>'
                + T(770, 1205, "HIS STUFF", 56, "#5a3a1e", font="Anton", weight=400))
    return doc(cam("".join(body), 1.0 + 0.04 * ramp(t, a, a + 3.2)), vignette())


def kitchen(t) -> str:
    return (bg("kt", "#3b3550", "#2a2540") + '<rect x="0" y="1050" width="1080" height="870" fill="#4a3f5a"/>'
            + '<rect x="60" y="200" width="420" height="260" rx="10" fill="#5a5070"/><rect x="80" y="220" width="180" height="220" rx="6" fill="#6a6085"/><rect x="280" y="220" width="180" height="220" rx="6" fill="#6a6085"/>'
            + '<rect x="620" y="230" width="340" height="360" rx="10" fill="#1b2638" stroke="#5a5070" stroke-width="14"/>'
            + f'<circle cx="890" cy="320" r="28" fill="#f4ead8" opacity="0.8"/>'
            + '<line x1="540" y1="0" x2="540" y2="230" stroke="#2a2420" stroke-width="5"/><path d="M470,300 Q540,210 610,300 Z" fill="#ffcf5c"/>'
            + '<circle cx="540" cy="330" r="260" fill="url(#kl)" opacity="0.55"/>' + radial("kl", "#ffcf5c", 0.6))


def s_facedown2(t):
    a = at("She is not")
    drop = ramp(t, a + 0.25, a + 0.55)
    bounce = 14 * math.sin(min(1, max(0, (t - a - 0.55) / 0.25)) * math.pi) if t > a + 0.55 else 0
    body = [kitchen(t), char_up(450, 1000, 1.2, EMMA, "angry", t, phase=0.7, look=0.0)]
    s = 1.2
    body.append(f'<path d="M{450 - 120 * s},{1000 + 170 * s} Q450,{1000 + 120 * s} {450 + 120 * s},{1000 + 170 * s} L{450 + 120 * s},{1000 + 230 * s} '
                f'Q450,{1000 + 180 * s} {450 - 120 * s},{1000 + 230 * s} Z" fill="#c9566c"/>'
                f'<circle cx="{450 - 118 * s}" cy="{1000 + 200 * s}" r="{26 * s}" fill="{EMMA["skin"]}"/><circle cx="{450 + 118 * s}" cy="{1000 + 200 * s}" r="{26 * s}" fill="{EMMA["skin"]}"/>')
    body.append('<rect x="20" y="1280" width="1040" height="40" rx="12" fill="#8a6d58"/><rect x="40" y="1320" width="1000" height="600" fill="#6b5240"/>'
                '<rect x="820" y="1180" width="70" height="100" rx="10" fill="#f6f1ea"/>')
    py = 900 + 370 * drop - bounce
    body.append(f'<g transform="translate(700,{py}) rotate({-25 + 25 * drop})"><rect x="-80" y="-14" width="160" height="28" rx="10" fill="#101018"/></g>')
    return doc(cam("".join(body), 1.0 + 0.04 * ramp(t, a, a + 3)), vignette())


def bakery2(t) -> str:
    lamps = "".join(f'<line x1="{x}" y1="0" x2="{x}" y2="150" stroke="#6b4a32" stroke-width="5"/><path d="M{x - 60},205 Q{x},125 {x + 60},205 Z" fill="#ffcf5c"/>'
                    f'<circle cx="{x}" cy="225" r="130" fill="url(#lamp2)" opacity="0.6"/>' for x in (200, 880))
    return (radial("lamp2", "#ffd98a", 0.6) + bg("bk", "#ffe6c9", "#f4c79c") + lamps
            + '<rect x="330" y="230" width="420" height="150" rx="14" fill="#2f2a26" stroke="#c9925e" stroke-width="10"/>'
            + T(540, 328, "FRESH CAKES", 58, "#f6efe2", font="Anton", weight=400)
            + '<rect x="0" y="1150" width="1080" height="770" fill="#c49a74"/>'
            + '<rect x="0" y="760" width="560" height="40" rx="8" fill="#7a4a30"/><rect x="0" y="800" width="540" height="360" fill="#a86b4a"/>'
            + '<rect x="20" y="610" width="500" height="150" rx="10" fill="#dff3ff" opacity="0.6" stroke="#fff" stroke-width="4"/>'
            + "".join(f'<ellipse cx="{70 + i * 95}" cy="{720}" rx="36" ry="22" fill="{c}"/>' for i, c in enumerate(["#e9a65a", "#f4b6c2", "#d9825b", "#f6d38a", "#c98a4a"])))


def s_bakery2(t):
    a = at("What she")
    wipe = ramp(t, a - 0.2, a + 0.5)
    walk = ramp(t, at("Leo,") - 0.3, at("Leo,") + 1.2)
    lx = 1250 - 430 * ease(walk)
    step = 8 * abs(math.sin(t * 9)) if 0 < walk < 1 else 0
    body = [bakery2(t)]
    body.append(char_full(150, 1550, 0.75, dict(shirt="#8a7a6a", skin="#d9a77e", hair="#3a2a20", hair_style="bun", pants="#4a3f45"), "calm", t, phase=1.0))
    body.append(char_full(420, 1560, 0.75, dict(shirt="#6b8f71", skin="#8d5a3b", hair="#1c1410", hair_style="curly", pants="#3a3f4f"), "calm", t, phase=2.4, look=1))
    s = 0.8
    ground = 1570 - step
    y = ground - 760 * s
    bal = ramp(t, at("Balloons in") - 0.2, at("Balloons in") + 0.6)
    from stories.k_short import balloons, cake_box
    if bal > 0:
        body.append(f'<g opacity="{bal}">' + balloons(lx + 150 * s, y + 300 * s, t, 4, 0.8, rise=-150 * (1 - bal)) + '</g>')
    body.append(char_full(lx, ground, s, LEO, "hopeful" if True else "calm", t, arms="down", phase=0.2, look=-1))
    box = pop(t, at("A cake box"), 0.35)
    if box > 0:
        body.append(scaled(cake_box(lx - 30, y + 180 * s, 0.75), lx - 30, y + 180 * s, box) + f'<circle cx="{lx - 130 * s}" cy="{y + 230 * s}" r="{24 * s}" fill="{LEO["skin"]}"/>')
    tag = pop(t, at("across town"), 0.35)
    body.append(scaled('<rect x="330" y="440" width="420" height="90" rx="45" fill="#1d1a24"/>' + T(540, 502, "ACROSS TOWN", 50, "#ffd23f", font="Anton", weight=400), 540, 485, tag))
    night = f'<g opacity="{1 - wipe}">' + bg("gw2", "#1c1640", "#3b2a63") + '</g>'
    return doc(cam("".join(body), 1.0 + 0.03 * ramp(t, a, a + 7)), night, vignette())


def head_kw(expr):  # face names the original 'hopeful' maps to
    return {"hopeful": "calm"}.get(expr, expr)


def s_knuckle2(t):
    a, tap = at("Phone pinned"), at("\"k\" with")
    from stories.k_short import balloons, cake_box
    s, x, y = 1.35, 480, 1060
    body = [bakery2(t), balloons(880, 1180, t, 3, 1.0)]
    tilt = 10
    body.append(f'<g transform="rotate({tilt} {x} {y})">' + char_up(x, y, s, LEO, "worried", t, phase=0.9, bob=2) + sweat(x, y - 92 * s, s, t)
                + f'<g transform="translate({x + 78 * s},{y - 40 * s}) rotate(-60)"><rect x="-40" y="-75" width="80" height="150" rx="14" fill="#101018"/>'
                f'<rect x="-33" y="-67" width="66" height="134" rx="9" fill="#dfe9f2"/></g></g>')
    body.append(scaled(cake_box(x - 60, y + 230, 0.9), x - 60, y + 230, 1) + f'<circle cx="{x - 180}" cy="{y + 280}" r="30" fill="{LEO["skin"]}"/>')
    u = ease(ramp(t, tap - 0.5, tap)) - ease(ramp(t, tap + 0.15, tap + 0.6))
    fx, fy = 860 - 200 * u, 1250 - 330 * u
    body.append(f'<path d="M{x + 120 * s},{y + 70 * s} Q{(x + fx) / 2 + 80},{fy + 120} {fx},{fy}" stroke="{LEO["shirt"]}" stroke-width="{44 * s}" stroke-linecap="round" fill="none"/>'
                f'<circle cx="{fx}" cy="{fy}" r="{30 * s}" fill="{LEO["skin"]}"/>'
                f'<path d="M{fx - 20 * s},{fy - 18 * s} q{10 * s},{-8 * s} {20 * s},0 q{10 * s},{-8 * s} {20 * s},0" stroke="{_mix(LEO["skin"])}" stroke-width="5" fill="none"/>')
    if t >= tap:
        k = pop(t, tap, 0.25) * max(0, 1 - (t - tap) / 0.9)
        px, py = x + 120, y - 220
        star = "".join(f'<line x1="{px + 40 * math.cos(i * 0.785)}" y1="{py + 40 * math.sin(i * 0.785)}" x2="{px + 120 * math.cos(i * 0.785)}" y2="{py + 120 * math.sin(i * 0.785)}" stroke="#ffd23f" stroke-width="12" stroke-linecap="round"/>' for i in range(8))
        body.append(f'<g opacity="{k}">{star}</g>' + scaled(T(px + 160, py - 90, "TAP!", 100, "#ffd23f", font="Anton", weight=400, extra='stroke="#1d1a24" stroke-width="12" style="paint-order:stroke"'), px + 160, py - 120, k))
    if t >= tap + 0.1:
        body.append(scaled(bubble(640, 520, 130, 100, MSG_BLUE) + T(705, 590, "k", 60, "#ffffff"), 705, 570, pop(t, tap + 0.1, 0.3)))
    return doc(cam("".join(body), 1.0 + 0.04 * ramp(t, a, a + 4.5)), vignette())


def _mix(c, k=0.3):
    from modules.thumb_kit import _mix as m
    return m(c, k)


def living(t, door_open=0.0) -> str:
    lights = "".join(f'<circle cx="{40 + i * 80}" cy="{200 + 30 * math.sin(i * 0.9)}" r="10" fill="#ffd98a" opacity="{0.6 + 0.35 * math.sin(t * 3 + i)}"/>' for i in range(14))
    return (bg("lv", "#f2d2b6", "#e3b490") + '<rect x="0" y="1180" width="1080" height="740" fill="#9b7a62"/>'
            + '<path d="M0,190 Q540,250 1080,190" stroke="#5a4636" stroke-width="3" fill="none"/>' + lights
            + '<rect x="90" y="380" width="220" height="160" rx="8" fill="#c9736b" stroke="#8a6d58" stroke-width="10"/>'
            + '<path d="M100,530 L170,450 L230,500 L300,430 L300,530 Z" fill="#f2d9b0"/>')


def door_frame(x, top, w, h, openu) -> str:
    dw = w * (1 - 0.85 * openu)
    return (f'<rect x="{x}" y="{top}" width="{w}" height="{h}" fill="#3a2f4a"/>'
            f'<rect x="{x}" y="{top}" width="{w}" height="{h}" fill="#ffe8b0" opacity="{openu}"/>'
            f'<path d="M{x + w},{top} L{x + w - dw},{top + 30 * openu} L{x + w - dw},{top + h - 30 * openu} L{x + w},{top + h} Z" fill="#8a5a3a" stroke="#5a3520" stroke-width="8"/>'
            f'<circle cx="{x + w - dw + 40}" cy="{top + h * 0.52}" r="14" fill="#ffd23f"/>'
            f'<rect x="{x - 24}" y="{top - 24}" width="{w + 48}" height="24" fill="#5a3520"/><rect x="{x - 24}" y="{top}" width="24" height="{h}" fill="#5a3520"/>'
            f'<rect x="{x + w}" y="{top}" width="24" height="{h}" fill="#5a3520"/>')


def cake(x, y, s, t, text="") -> str:
    flick = "".join(f'<ellipse cx="{x + dx * s}" cy="{y - 105 * s + 3 * math.sin(t * 20 + dx)}" rx="{8 * s}" ry="{(16 + 3 * math.sin(t * 15 + dx)) * s}" fill="#ffd23f"/>'
                    f'<rect x="{x + (dx - 5) * s}" y="{y - 95 * s}" width="{10 * s}" height="{40 * s}" fill="#fff"/>' for dx in (-60, 0, 60))
    return (f'<ellipse cx="{x}" cy="{y + 70 * s}" rx="{190 * s}" ry="{28 * s}" fill="#e9e9f0"/>'
            f'<rect x="{x - 160 * s}" y="{y - 55 * s}" width="{320 * s}" height="{125 * s}" rx="{22 * s}" fill="#ffb3c6"/>'
            f'<rect x="{x - 160 * s}" y="{y - 55 * s}" width="{320 * s}" height="{36 * s}" rx="{18 * s}" fill="#fff6ea"/>' + flick
            + (T(x, y + 30 * s, text, 30 * s, "#b0304e") if text else ""))


def typed2(t, text, a, b):
    n = int(len(text) * ramp(t, a, b) + 0.001)
    return text[:n]


def s_door2(t):
    a, bell, ct = at("Seven"), at("doorbell.") - 0.2, at("A cake that")
    openu = ramp(t, bell + 0.4, bell + 1.0)
    from stories.k_short import balloons
    body = [living(t), door_frame(560, 470, 360, 800, openu)]
    if openu > 0:
        body.append(f'<g opacity="{openu}">' + balloons(800, 900, t, 5, 0.9, rise=120 * ramp(t, bell + 0.6, bell + 2)) + '</g>')
        leo_s = 0.85
        body.append(f'<g opacity="{min(1, openu * 1.5)}">' + char_full(740, 1280, leo_s, LEO, "happy", t, phase=0.4)
                    + arms_to(740, 1280 - 760 * leo_s, leo_s, LEO, 740, 1280 - 760 * leo_s + 230 * leo_s, 60) + '</g>')
    walk = ramp(t, a, bell + 0.6)
    ex = 160 + 200 * ease(walk)
    body.append(char_full(ex, 1300, 0.85, EMMA, "shocked" if t > bell + 0.8 else "calm", t, phase=1.1, look=1))
    clock = wall_clock(150, 330, 55, math.pi * 7 / 6 + 0.01 * t, 0.0)
    body.append(clock)
    if a <= t < bell + 0.4:
        body.append(scaled('<rect x="-30" y="440" width="360" height="110" rx="24" fill="#101018"/>' + T(150, 520, "7:00 PM", 72, "#ff8a5c", font="Anton", weight=400), 150, 495, pop(t, a, 0.35)))
    if bell <= t < bell + 1.0:
        body.append(scaled(T(740, 400, "DING DONG", 100, "#ffd23f", font="Anton", weight=400, extra='stroke="#1d1a24" stroke-width="12" style="paint-order:stroke"'), 740, 370, pop(t, bell, 0.25)))
    ck = ramp(t, ct - 0.2, ct + 0.4)
    if ck > 0:
        body.append(f'<g opacity="{ck}">' + cake(740, 1280 - 760 * 0.85 + 200 * 0.85 + 40, 0.9, t, typed2(t, "Happy birthday, Emma", at("\"Happy"), at("Emma.\"") + 0.4)) + '</g>')
    return doc(cam("".join(body), 1.0 + 0.05 * ramp(t, a, a + 4.8)), vignette())


def s_sorry2(t):
    talk = (at("\"Sorry"), at("full.\"") + 0.4)
    from stories.k_short import balloons
    body = [living(t), door_frame(560, 470, 360, 800, 1.0), balloons(860, 1000, t, 4, 0.9)]
    body.append(char_up(300, 1030, 1.15, EMMA, "shocked" if t < at("full.\"") + 0.3 else "happy", t, phase=0.6, look=1))
    pant = 1.0 + 1.5 * (t < at("full.\""))
    ls = 1.15
    body.append(f'<g transform="translate(0,{6 * math.sin(t * 7) * (pant > 1)})">' + up(LEO, 760, 1040, ls, "calm") + head(760, 1040, ls, LEO, "calm", t, talk=talk, blink_phase=0.4, look=-1)
                + sweat(760, 1040 - 92 * ls, ls, t) + arms_to(760, 1040, ls, LEO, 760, 1040 + 230 * ls, 70) + '</g>')
    body.append(cake(760, 1040 + 230 * ls - 40, 0.75, t))
    b = pop(t, at("My hands"), 0.3)
    body.append(scaled('<rect x="470" y="560" width="520" height="130" rx="40" fill="#ffffff" filter="url(#soft)"/><path d="M760,680 l-10,60 l60,-60 Z" fill="#ffffff"/>'
                       + T(730, 645, "My hands were full!", 44, INK), 730, 625, b))
    return doc(cam("".join(body), 1.02), vignette())


def s_laugh2(t):
    a, cry = at("She laughs."), at("almost cries.")
    from stories.k_short import balloons
    bounce = 8 * abs(math.sin(t * 9)) if t < cry else 0
    body = [living(t), balloons(900, 1050, t, 3, 0.9)]
    body.append(f'<g opacity="0.95">' + char_up(820, 1080, 1.0, LEO, "happy", t, phase=1.5) + '</g>')
    body.append(f'<g transform="translate(0,{-bounce})">' + char_up(400, 1020, 1.35, EMMA, "laugh" if t < cry + 0.1 else "calm", t, phase=0.3,
                                                                     tears=ramp(t, cry - 0.2, cry + 0.6)) + '</g>')
    body.append('<rect x="0" y="1380" width="1080" height="540" fill="#9b7a62"/>')
    return doc(cam("".join(body), 1.0 + 0.06 * ramp(t, a, a + 2.7)), vignette())


def s_ending2(t):
    a = at("She'd spent")
    from stories.k_short import balloons
    body = [bg("en", "#3a2a4a", "#24192e"), '<circle cx="540" cy="900" r="620" fill="url(#lampE2)"/>', radial("lampE2", "#ffb36b", 0.45),
            '<rect x="720" y="380" width="260" height="300" rx="8" fill="#1b2638" stroke="#5a4168" stroke-width="12"/><circle cx="900" cy="450" r="26" fill="#f4ead8" opacity="0.8"/>']
    body.append('<rect x="80" y="980" width="920" height="360" rx="80" fill="#6b4f7a"/><rect x="60" y="900" width="130" height="470" rx="56" fill="#5a4168"/>'
                '<rect x="890" y="900" width="130" height="470" rx="56" fill="#5a4168"/>')
    body.append(balloons(940, 980, t, 3, 0.8))
    body.append(char_up(380, 1010, 1.0, EMMA, "happy", t, phase=0.5, look=1))
    body.append(char_up(690, 1010, 1.0, LEO, "calm", t, phase=1.7, look=-1))
    body.append('<rect x="80" y="1250" width="920" height="120" rx="40" fill="#7d5f8c"/>')
    body.append('<rect x="160" y="1400" width="760" height="40" rx="14" fill="#5a4636"/><rect x="200" y="1440" width="30" height="300" fill="#4a3a2e"/><rect x="850" y="1440" width="30" height="300" fill="#4a3a2e"/>')
    body.append(cake(640, 1360, 0.6, t))
    body.append('<g transform="translate(330,1390) rotate(-8)"><rect x="-50" y="-16" width="100" height="22" rx="8" fill="#101018"/></g>')
    return doc(cam("".join(body), 1.06 - 0.06 * ramp(t, a, a + 3.5)), vignette())


SCENES = {  # name: (frame fn, first phrase or None, next phrase or None)
    "chat2": (s_chat2, None, "No period."), "bus2": (s_bus2, "On the bus", "At work"), "work2": (s_work2, "At work", "By lunch"),
    "hoodie2": (s_hoodie2, "By lunch", "She types"), "facedown2": (s_facedown2, "She is not", "What she"),
    "bakery2": (s_bakery2, "What she", "Phone pinned"), "knuckle2": (s_knuckle2, "Phone pinned", "Seven"),
    "door2": (s_door2, "Seven", "Leo, out of"), "sorry2": (s_sorry2, "Leo, out of", "She laughs."),
    "laugh2": (s_laugh2, "She laughs.", "She'd spent"), "ending2": (s_ending2, "She'd spent", None),
}


def _window(name):
    from stories.k_short import WORDS
    _, first, nxt = SCENES[name]
    a = at(first) if first else 0.0
    b = at(nxt) if nxt else WORDS[-1]["end"] + 0.3
    return max(0.0, a - 0.7), b + 1.0


def stills(names=None):
    from modules.illustration_kit import render_svg
    from PIL import Image
    names = names or list(SCENES)
    tmp = DST / "_stills2"
    tmp.mkdir(parents=True, exist_ok=True)
    ims = []
    for n in names:
        a, b = _window(n)
        tt = a + 0.7 + (b - a - 1.7) * 0.8
        render_svg(SCENES[n][0](tt), tmp / f"{n}.png", W, H)
        ims.append(Image.open(tmp / f"{n}.png").convert("RGB").resize((270, 480)))
    sheet = Image.new("RGB", (6 * 280, ((len(ims) + 5) // 6) * 490), "white")
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % 6) * 280, (i // 6) * 490))
    sheet.save(tmp / "sheet.png")
    return tmp / "sheet.png"


def _render(name):
    a, b = _window(name)
    render_animation(SCENES[name][0], a, b, DST / f"{name}.png")
    return name


def sample(out: Path) -> Path:
    """chat2 (0 – 'No period.') + bus2 ('On the bus' – 'At work') with their narration, for the owner to judge the look."""
    with ProcessPoolExecutor(2) as ex:
        list(ex.map(_render, ["chat2", "bus2"]))
    wav = PRJ / "audio" / "narration.wav"
    parts = []
    for name, a, b in [("chat2", 0.0, at("No period.")), ("bus2", at("On the bus"), at("At work"))]:
        a0 = _window(name)[0]
        part = out.with_name(f"_{name}.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a - a0:.3f}", "-t", f"{b - a:.3f}", "-i", str(DST / f"{name}.anim.mp4"),
                        "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", str(wav), "-map", "0:v", "-map", "1:a",
                        "-vf", "scale=720:1280", "-c:v", "libx264", "-crf", "20", "-c:a", "aac", "-b:a", "128k", str(part)], check=True)
        parts.append(part)
    lst = out.with_name("_list.txt")
    lst.write_text("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", "-movflags", "+faststart", str(out)], check=True)
    for p in parts + [lst]:
        p.unlink()
    return out


if __name__ == "__main__":
    if sys.argv[1:2] == ["stills"]:
        print(stills(sys.argv[2:] or None))
    elif sys.argv[1:2] == ["sample"]:
        print(sample(Path(sys.argv[2]) if len(sys.argv) > 2 else PRJ.parent.parent.parent / "exports" / "previews" / "short-k_sample_v2style.mp4"))
    else:
        with ProcessPoolExecutor(3) as ex:
            for n in ex.map(_render, sys.argv[1:] or list(SCENES)):
                print("rendered", n)
