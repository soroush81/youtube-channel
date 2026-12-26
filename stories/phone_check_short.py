"""Standalone story Short "Why You Keep Checking Your Phone for No Reason" (owner, 2026-12-20: script + cost "خوبه",
narration "اوکیه، برو سراغ انیمیشن"). Pure story, no research block; Nora (soft blue) and Jess (coral) keep the cast
look and voices. Insight paraphrased from Oulasvirta et al. 2012 (research/source_notes.md).

Look: WARM CINEMATIC MODERN (modules/style.py palette + brand()), rig v4 characters (modules/character.py) at normal size
in full rooms, animated on the narration clock (modules/svg_anim.py), same helpers as stories/adhd_short.py. Drawn text
stays above the caption band (word captions are burned in by produce()).

Run:  python stories/phone_check_short.py stills [scene ...]   -> contact sheet of mid frames
      python stories/phone_check_short.py [scene ...]          -> <scene>.anim.mp4 next to visuals/illustrations/<scene>.png
      python stories/phone_check_short.py directives           -> script_v002 = script_v001 text + image directives
"""
from __future__ import annotations

import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.character import character as rig  # noqa: E402
from modules.style import CAST, P, defs, pendant, plant, shelf, window  # noqa: E402
from modules.svg_anim import ease, pop, ramp, render_animation, scaled, words_between  # noqa: E402
from stories.adhd_short import (FLOOR, anton, bubble, cam, clip_below, couch, doc, floor_lamp, mug, pill, room,  # noqa: E402
                                txt)

ROOT = Path(__file__).resolve().parent.parent
PRJ = ROOT / "data" / "projects" / "short-phone-check"
DST = PRJ / "visuals" / "illustrations"
W, H = 1080, 1920
INK = P["ink"]
NORA, JESS, STRANGER = CAST["nora"], CAST["jess"], CAST["stranger"]

_M = json.loads((PRJ / "audio" / "manifest.json").read_text())
WORDS, SEGS, END = _M["words"], _M["segments"], _M["duration"]


def seg(i: int) -> tuple[float, float]:
    return SEGS[i]["start"], SEGS[i]["end"]


def at(phrase: str, default: float = 0.0) -> float:
    sp = words_between(WORDS, phrase)
    return sp[0] if sp else default


def nora(x, y, s, t, expr, **kw) -> str:
    return rig(NORA, x, y, s, t, expr=expr, words=WORDS, seed="nora", light=1, **kw)


def jess(x, y, s, t, expr, **kw) -> str:
    return rig(JESS, x, y, s, t, expr=expr, words=WORDS, seed="jess", light=1, **kw)


# ------------------------------------------------------------------------------------------------ props
def phone(x, y, s=1.0, glow=0.0, back=True) -> str:
    """Phone held in front of the chest (hands of pose 'phone' meet at about (x, y + 126 s)); back side to the viewer,
    the screen light falls on the face."""
    g = (f'<circle cx="{x}" cy="{y - 40 * s}" r="{190 * s}" fill="url(#lamp)" opacity="{0.55 * glow:.2f}"/>' if glow > 0 else "")
    body = (f'<rect x="{x - 36 * s}" y="{y + 52 * s}" width="{72 * s}" height="{124 * s}" rx="{13 * s}" fill="#22262e"/>'
            f'<circle cx="{x - 14 * s}" cy="{y + 70 * s}" r="{6 * s}" fill="#3a3f4b"/>')
    return g + body if back else g


def phone_card(x, y, t, k, kind="empty", scroll=0.0, clock="8:42", size=0.72) -> str:
    """Big pop-out phone screen: 'empty' lock screen (no notifications), or 'feed' (scrolling cards)."""
    if k <= 0.01:
        return ""
    w, h = 400, 700
    out = [f'<rect x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}" rx="56" fill="#1d2027" filter="url(#soft)"/>',
           f'<rect x="{x - w / 2 + 18}" y="{y - h / 2 + 18}" width="{w - 36}" height="{h - 36}" rx="42" fill="#2f4a5a"/>']
    if kind == "empty":
        out += [txt(x, y - 140, clock, 110, "#f5ebdd", 800),
                txt(x, y - 70, "Tuesday", 36, "#c9d6de", 700),
                f'<rect x="{x - 150}" y="{y + 40}" width="300" height="74" rx="37" fill="#ffffff" opacity="0.14"/>',
                txt(x, y + 90, "No notifications", 32, "#e6eef2", 700)]
    else:
        out.append(f'<clipPath id="fc"><rect x="{x - w / 2 + 18}" y="{y - h / 2 + 18}" width="{w - 36}" height="{h - 36}" rx="42"/></clipPath>')
        cards = []
        for i in range(9):
            cy = y - h / 2 + 60 + i * 150 - scroll % 150 - 150 * int(scroll // 150) % 1
            col = ("#e9d7bf", "#c96f65", "#8ba987", "#e6b75a")[i % 4]
            cards.append(f'<rect x="{x - 160}" y="{cy}" width="320" height="128" rx="20" fill="#f5ebdd" opacity="0.9"/>'
                         f'<rect x="{x - 140}" y="{cy + 20}" width="88" height="88" rx="14" fill="{col}"/>'
                         f'<rect x="{x - 36}" y="{cy + 30}" width="160" height="16" rx="8" fill="#b7a999"/>'
                         f'<rect x="{x - 36}" y="{cy + 62}" width="110" height="16" rx="8" fill="#d6c8b8"/>')
        out.append(f'<g clip-path="url(#fc)">{"".join(cards)}</g>')
    return scaled("".join(out), x, y, k * size)


def counter(y=1150) -> str:
    return (f'<rect x="0" y="{y}" width="{W}" height="40" fill="{P["wood_top"]}"/>'
            f'<rect x="0" y="{y + 40}" width="{W}" height="{FLOOR + 80 - y}" fill="#d9c7ae"/>'
            + "".join(f'<rect x="{x}" y="{y + 80}" width="230" height="{FLOOR - y - 40}" rx="10" fill="#e6d6c0" stroke="#cdb99f" '
                      f'stroke-width="4"/><rect x="{x + 95}" y="{y + 110}" width="40" height="10" rx="5" fill="{P["wood_dark"]}"/>'
                      for x in (40, 300, 560, 820)))


def kitchen(morning: float = 0.0, night: float = 0.0) -> str:
    out = [defs(), f'<rect width="{W}" height="{H}" fill="{P["wall"]}"/>',
           f'<rect y="{FLOOR}" width="{W}" height="{H - FLOOR}" fill="{P["floor"]}"/>']
    out += [f'<line x1="{x}" y1="{FLOOR}" x2="{x - 140}" y2="{H}" stroke="{P["floor_line"]}" stroke-width="3" opacity="0.45"/>'
            for x in range(120, 1300, 230)]
    out += [f'<rect x="{40 + i * 250}" y="240" width="230" height="230" rx="10" fill="#e6d6c0" stroke="#cdb99f" stroke-width="4"/>'
            f'<rect x="{40 + i * 250 + 95}" y="440" width="40" height="10" rx="5" fill="{P["wood_dark"]}"/>' for i in range(4)]
    out.append(f'<rect x="0" y="600" width="{W}" height="550" fill="#efe2cf"/>')
    out.append(window(390, 640, 300, 300, 0.0, beam=morning > 0.3))
    out.append(plant(980, 1150, 0.0, 0.8))
    if night > 0:
        out.append(f'<rect width="{W}" height="{H}" fill="#243a43" opacity="{0.38 * night:.2f}"/>')
    out.append(f'<rect width="{W}" height="{H}" fill="#ffc27a" opacity="{0.03 + 0.09 * morning:.2f}"/>')
    return "".join(out)


def microwave(x, y, t, secs: float, plate_spin: float = 0.0, done: float = 0.0) -> str:
    """Microwave standing on the counter at (x, y = counter top). secs = time left on the display."""
    w, h = 420, 250
    m, s_ = int(max(0, secs) // 60), int(max(0, secs) % 60)
    disp = f"{m}:{s_:02d}"
    glow = 1.0 if secs > 0 else 0.0
    ang = plate_spin
    plate = (f'<ellipse cx="{x - 60}" cy="{y - 60}" rx="90" ry="22" fill="#f5ebdd" opacity="0.85"/>'
             f'<g transform="translate({x - 60},{y - 92}) scale({math.cos(ang):.3f},1)"><rect x="-38" y="-26" width="76" height="40" rx="14" '
             f'fill="{P["accent"]}"/></g>')
    return (f'<rect x="{x - w / 2}" y="{y - h}" width="{w}" height="{h}" rx="22" fill="#dcd3c8" stroke="{INK}" stroke-width="6"/>'
            f'<rect x="{x - w / 2 + 24}" y="{y - h + 26}" width="{w - 150}" height="{h - 52}" rx="12" fill="#3a3530"/>'
            f'<rect x="{x - w / 2 + 24}" y="{y - h + 26}" width="{w - 150}" height="{h - 52}" rx="12" fill="#ffd58a" opacity="{0.35 * glow:.2f}"/>'
            + plate +
            f'<rect x="{x + w / 2 - 110}" y="{y - h + 30}" width="86" height="46" rx="8" fill="#1d2027"/>'
            + txt(x + w / 2 - 67, y - h + 66, disp, 34, "#7fe0a2" if done < 0.5 else "#ffd58a", 800)
            + "".join(f'<circle cx="{x + w / 2 - 88 + c * 42}" cy="{y - h + 110 + r * 40}" r="12" fill="#b9ada0"/>'
                      for r in range(3) for c in range(2)))


def elevator(floor_k: float, doors: float) -> str:
    """Elevator cabin seen from inside; doors 0 = open, 1 = closed (the hall shows through the gap)."""
    out = [f'<rect width="{W}" height="{H}" fill="#cfc4b6"/>',
           f'<rect x="60" y="120" width="960" height="{FLOOR - 120}" fill="#b9ad9f"/>',
           f'<rect y="{FLOOR}" width="{W}" height="{H - FLOOR}" fill="#8f8377"/>',
           f'<rect x="60" y="860" width="960" height="18" fill="#a39684"/>']
    gap = 360 * (1 - doors)
    out.append(f'<rect x="{540 - gap}" y="260" width="{2 * gap}" height="{FLOOR - 260}" fill="{P["wall"]}"/>')
    out.append(f'<rect x="{540 - gap}" y="{FLOOR - 160}" width="{2 * gap}" height="160" fill="{P["floor"]}"/>' if gap > 2 else "")
    out.append(f'<rect x="180" y="260" width="{360 - gap}" height="{FLOOR - 260}" fill="#9fa6ad" stroke="#7d848b" stroke-width="5"/>')
    out.append(f'<rect x="{540 + gap}" y="260" width="{360 - gap}" height="{FLOOR - 260}" fill="#9fa6ad" stroke="#7d848b" stroke-width="5"/>')
    n = 1 if floor_k < 0.5 else 2
    out += [f'<rect x="440" y="150" width="200" height="86" rx="14" fill="#1d2027"/>',
            txt(540, 214, f"▲ {n}", 56, "#ffb25a", 800)]
    return "".join(out)


def cafe() -> str:
    out = [room(warm=0.4), f'<rect x="0" y="380" width="{W}" height="160" fill="{P["wood_dark"]}"/>',
           f'<rect x="0" y="1010" width="{W}" height="{FLOOR - 1010}" fill="{P["wood"]}"/>',
           f'<rect x="0" y="990" width="{W}" height="30" fill="{P["wood_top"]}"/>',
           pendant(300, 0, 300, True), pendant(780, 0, 300, True)]
    return "".join(out)


def tv(x, y, paused: float) -> str:
    out = (f'<rect x="{x - 260}" y="{y - 160}" width="520" height="320" rx="16" fill="#1d2027"/>'
           f'<rect x="{x - 240}" y="{y - 140}" width="480" height="280" rx="8" fill="#3c5566"/>'
           f'<circle cx="{x + 120}" cy="{y - 60}" r="50" fill="#e6b75a" opacity="0.8"/>'
           f'<path d="M{x - 240},{y + 140} L{x - 90},{y + 10} L{x + 30},{y + 90} L{x + 140},{y - 10} L{x + 240},{y + 140} Z" fill="#2c4250"/>')
    if paused > 0.01:
        out += scaled(f'<rect x="{x - 50}" y="{y - 60}" width="34" height="120" rx="8" fill="#ffffff"/>'
                      f'<rect x="{x + 16}" y="{y - 60}" width="34" height="120" rx="8" fill="#ffffff"/>', x, y, paused)
    return out


def bowl(x, y, s=1.0) -> str:
    return (f'<path d="M{x - 90 * s},{y - 50 * s} Q{x},{y + 60 * s} {x + 90 * s},{y - 50 * s} Z" fill="{P["accent"]}"/>'
            + "".join(f'<circle cx="{x + dx * s}" cy="{y - 58 * s + dy * s}" r="{20 * s}" fill="#fff7e6"/>'
                      for dx, dy in ((-50, 4), (-20, -10), (10, 2), (40, -8), (64, 6), (-5, -24), (25, -26))))


def icon(kind: str, x, y, k) -> str:
    """Little scene icon for the thought bubble (each with an empty phone beside it)."""
    if k <= 0.01:
        return ""
    if kind == "microwave":
        g = (f'<rect x="{x - 70}" y="{y - 44}" width="140" height="88" rx="12" fill="#dcd3c8" stroke="{INK}" stroke-width="4"/>'
             f'<rect x="{x - 58}" y="{y - 32}" width="80" height="64" rx="6" fill="#3a3530"/>')
    elif kind == "elevator":
        g = (f'<rect x="{x - 56}" y="{y - 60}" width="112" height="120" rx="8" fill="#9fa6ad" stroke="{INK}" stroke-width="4"/>'
             f'<line x1="{x}" y1="{y - 60}" x2="{x}" y2="{y + 60}" stroke="{INK}" stroke-width="4"/>')
    else:
        g = (f'<path d="M{x - 40},{y - 40} L{x + 40},{y - 40} L{x + 30},{y + 50} L{x - 30},{y + 50} Z" fill="#f5ebdd" stroke="{INK}" stroke-width="4"/>'
             f'<rect x="{x - 44}" y="{y - 56}" width="88" height="20" rx="8" fill="{P["accent"]}"/>')
    ph = (f'<rect x="{x + 80}" y="{y - 56}" width="66" height="112" rx="12" fill="#1d2027"/>'
          f'<rect x="{x + 86}" y="{y - 50}" width="54" height="100" rx="8" fill="#2f4a5a"/>')
    return scaled(g + ph, x + 30, y, k)


# ------------------------------------------------------------------------------------------------ scenes
def s_hook(t):
    """Nora checked her phone. Nothing. Ten seconds later, she checked it again."""
    a, b = seg(0)
    t_nothing, t_again = at("Nothing."), at("Ten seconds")
    up = [(0, "phone"), (t_nothing + 0.5, "down"), (t_again + 0.6, "phone")]
    lifted = 1.0 if t < t_nothing + 0.5 or t > t_again + 0.8 else 0.0
    body = [kitchen(), counter(1150),
            nora(420, 880, 1.15, t, [(0, "calm"), (t_nothing, "worried"), (t_again + 0.6, "calm")], pose=up,
                 gaze_y=[(0, 0.8), (t_nothing + 0.5, 0.0), (t_again + 0.6, 0.8)], look=0.0)]
    if lifted:
        body.append(phone(420, 880, 1.15, glow=1.0))
    over = [phone_card(800, 520, t, pop(t, a + 0.2, 0.3) * (1 - ramp(t, t_nothing + 0.6, t_nothing + 0.9))
                       + pop(t, t_again + 1.0, 0.3), "empty", clock="8:42" if t < t_again else "8:42"),
            scaled(anton(540, 1480, "NOTHING.", 130), 540, 1440, pop(t, t_nothing, 0.3) * (1 - ramp(t, t_again - 0.2, t_again))),
            scaled(pill(540, 1480, "+10 SECONDS", 56, P["accent"]), 540, 1450, pop(t, t_again, 0.3) * (1 - ramp(t, t_again + 1.6, t_again + 1.9)))]
    return doc(cam("".join(body), 1.0 + 0.05 * ramp(t, a, b), cy=900) + "".join(over))


def s_microwave(t):
    """The microwave says ninety seconds. Her thumb is already on the screen."""
    a, b = seg(1)
    t_thumb = at("Her thumb")
    secs = 90 - max(0.0, t - a)
    body = [kitchen(), counter(1150), microwave(300, 1150, t, secs, plate_spin=(t - a) * 2.2),
            nora(770, 880, 1.0, t, "calm", pose=[(a, "down"), (t_thumb - 0.4, "phone")],
                 look=[(a, -0.7), (t_thumb - 0.3, 0.0)], gaze_y=[(a, 0.0), (t_thumb - 0.3, 0.8)])]
    if t > t_thumb - 0.1:
        body.append(phone(770, 880, 1.0, glow=ramp(t, t_thumb - 0.1, t_thumb + 0.3)))
    over = [scaled(pill(300, 700, "1:30", 60, INK), 300, 670, pop(t, a + 0.1, 0.3) * (1 - ramp(t, t_thumb, t_thumb + 0.3)))]
    return doc(cam("".join(body), 1.0 + 0.04 * ramp(t, a, b), cy=950) + "".join(over))


def s_elevator(t):
    """The elevator. Two floors. Phone out. Nothing new."""
    a, b = seg(2)
    t_out, t_new = at("Phone out"), at("Nothing new")
    doors = ramp(t, a, a + 0.9) * (1 - ramp(t, b - 0.6, b + 0.2))
    body = [elevator(ramp(t, a + 1.0, t_new), doors),
            rig(NORA, 400, FLOOR - 760 * 0.95, 0.95, t, expr="calm", words=WORDS, seed="nora", light=1, full=True,
                pose=[(a, "down"), (t_out - 0.2, "phone")], gaze_y=[(a, -0.6), (t_out - 0.2, 0.8)])]
    if t > t_out:
        body.append(phone(400, FLOOR - 760 * 0.95, 0.95, glow=1.0))
    over = [phone_card(800, 600, t, pop(t, t_new - 0.2, 0.3), "empty", clock="12:16"),
            scaled(pill(540, 1460, "NOTHING NEW", 56, INK), 540, 1430, pop(t, t_new, 0.3))]
    return doc(cam("".join(body), 1.0 + 0.03 * ramp(t, a, b), cy=900) + "".join(over))


def s_line(t):
    """The coffee line. Scroll. Lock. Scroll."""
    a, b = seg(3)
    t_s1, t_lock, t_s2 = at("Scroll."), at("Lock."), words_between(WORDS, "Lock. Scroll.")[1] - 0.4 if words_between(WORDS, "Lock. Scroll.") else b - 1
    scroll = 160 * ramp(t, t_s1, t_lock) + 160 * ramp(t, t_s2, b + 0.5)
    locked = t_lock <= t < t_s2
    body = [cafe(),
            rig(STRANGER, 170, FLOOR - 760 * 0.95, 0.95, t, expr="calm", words=WORDS, seed="str", light=1, full=True,
                pose="down", look=-0.9),
            rig(NORA, 470, FLOOR - 760 * 0.95, 0.95, t, expr=[(a, "calm"), (t_lock, "tired"), (t_s2, "calm")], words=WORDS, seed="nora",
                light=1, full=True, pose="phone", gaze_y=0.8)]
    body.append(phone(470, FLOOR - 760 * 0.95, 0.95, glow=0.0 if locked else 1.0))
    card = phone_card(830, 640, t, pop(t, a + 0.3, 0.3), "empty" if locked else "feed", scroll=scroll, clock="1:05")
    return doc(cam("".join(body), 1.0 + 0.04 * ramp(t, a, b), cy=950) + card)


def s_sofa(t):
    """That night, Jess pauses the movie to make popcorn. Nora's hand finds the phone on its own."""
    a, b = seg(4)
    t_pause, t_hand = at("pauses"), at("Nora's hand")
    wk = ramp(t, t_pause + 0.4, t_hand)
    jx = 700 + 520 * wk
    body = [room(night=1.0), floor_lamp(120, 1.0), tv(540, 460, pop(t, t_pause, 0.3)), couch(1250)]
    if wk < 0.02:
        body.append(clip_below(jess(720, 880, 0.9, t, "happy", pose="down", look=-0.3), 1120, "js"))
    elif jx < 1250:
        body.append(rig(JESS, jx, FLOOR - 760 * 0.95, 0.95, t, expr="happy", words=WORDS, seed="jess", light=1, full=True,
                        walk=True, pose="down", look=0.9))
    hand = ramp(t, t_hand, t_hand + 0.9)
    body.append(clip_below(nora(380, 880, 0.9, t, [(a, "calm"), (t_hand + 0.9, "tired")], look=[(a, 0.4), (t_hand, 0.0)],
                                pose=[(a, "down"), (t_hand + 0.2, "phone")], gaze_y=[(a, 0.0), (t_hand + 0.3, 0.8)]), 1120, "ns"))
    if hand < 1:
        body.append(f'<rect x="{560 - 40}" y="{1040}" width="110" height="50" rx="10" fill="#22262e" '
                    f'transform="rotate(-8 575 1065)" opacity="{1 - ease(hand):.2f}"/>')
    if hand > 0.6:
        body.append(phone(380, 880, 0.9, glow=ramp(t, t_hand + 0.6, t_hand + 1.0)))
    over = [scaled(pill(540, 240, "THAT NIGHT", 50), 540, 210, pop(t, a, 0.3))]
    return doc(cam("".join(body), 1.0 + 0.04 * ramp(t, a, b), cy=900) + "".join(over), "reflection")


def s_ask(t):
    """Jess: "Are you waiting for something?"  Nora almost says yes. Then she thinks back. The microwave. The elevator. The line."""
    a = seg(5)[0]
    b = seg(6)[1]
    t_back = at("thinks back")
    t_m, t_e, t_l = at("The microwave."), at("The elevator."), at("The line.")
    body = [room(night=1.0), floor_lamp(120, 1.0), tv(540, 460, 1.0), couch(1250),
            clip_below(nora(380, 880, 0.9, t, [(a, "calm"), (seg(6)[0], "shocked"), (t_back, "thinking")],
                            look=[(a, 0.8), (t_back, 0.2)], pose="phone", gaze_y=[(a, 0.0), (t_back, -0.5)]), 1120, "na"),
            phone(380, 880, 0.9, glow=0.7),
            rig(JESS, 830, FLOOR - 760 * 0.95, 0.95, t, expr=[(a, "thinking"), (seg(6)[0], "calm")], words=WORDS, seed="jess",
                light=1, full=True, talk=seg(5), pose="down", look=-0.8, gesture=0.4),
            bowl(830, FLOOR - 760 * 0.95 + 300, 0.8)]
    over = [bubble(700, 330, "Waiting for\nsomething?", ease(ramp(t, a, a + 0.25)) * (1 - ramp(t, seg(6)[0] + 0.6, seg(6)[0] + 0.9)), 56, (0.4, 1))]
    th = ramp(t, t_back - 0.2, t_back + 0.2)
    if th > 0:
        cloud = (f'<ellipse cx="470" cy="360" rx="450" ry="230" fill="#ffffff" filter="url(#soft)"/>'
                 f'<circle cx="400" cy="610" r="34" fill="#ffffff"/><circle cx="390" cy="680" r="20" fill="#ffffff"/>')
        over.append(scaled(cloud, 400, 450, th))
        over += [scaled(icon("microwave", 200, 360, pop(t, t_m, 0.3)), 230, 360, 1.25),
                 scaled(icon("elevator", 440, 360, pop(t, t_e, 0.3)), 470, 360, 1.25),
                 scaled(icon("line", 680, 360, pop(t, t_l, 0.3)), 710, 360, 1.25)]
    return doc(cam("".join(body), 1.0 + 0.04 * ramp(t, a, b), cx=500, cy=900) + "".join(over), "reflection")


def s_empty(t):
    """Nothing was coming. Every time, it was just a moment with nothing in it."""
    a, b = seg(7)
    t_every = at("Every time")
    bg = f'<rect width="{W}" height="{H}" fill="#2f3b4a"/>'
    body = [f'<circle cx="540" cy="1050" r="560" fill="url(#lamp)" opacity="0.3"/>',
            nora(540, 1000, 1.2, t, [(a, "thinking"), (t_every, "sad")], pose="phone", gaze_y=[(a, 0.8), (t_every + 0.5, 0.0)]),
            phone(540, 1000, 1.2, glow=0.8)]
    over = []
    fade = 1 - ramp(t, b - 0.6, b + 0.3)
    for i, ts in enumerate((a, a + 0.35, a + 0.7)):
        k = pop(t, ts, 0.3) * fade
        x = 220 + i * 320
        over.append(scaled(f'<rect x="{x - 110}" y="{260}" width="220" height="380" rx="34" fill="#1d2027"/>'
                           f'<rect x="{x - 96}" y="{274}" width="192" height="352" rx="24" fill="#2f4a5a"/>'
                           + txt(x, 470, "Nothing", 34, "#c9d6de", 700), x, 450, k))
    return doc(bg + cam("".join(body), 1.0 - 0.05 * ramp(t, a, b), cy=1100) + "".join(over), "loneliness")


def s_insight(t):
    """Jess: "You're not looking for something. You're running from a minute of nothing." """
    a, b = seg(8)
    t_run = at("You're running")
    sit = ramp(t, a - 0.6, a + 0.2)
    body = [room(night=1.0), floor_lamp(120, 1.0), tv(540, 460, 1.0), couch(1250),
            clip_below(nora(330, 880, 0.9, t, [(a, "thinking"), (t_run + 0.4, "sad"), (b - 0.3, "calm")], look=0.7,
                            pose=[(a, "phone"), (t_run + 0.6, "down")], gaze_y=0.0), 1120, "ni"),
            clip_below(jess(720 + 200 * (1 - sit), 880, 0.9, t, [(a, "calm"), (t_run, "happy")], talk=(a, b), look=-0.7,
                            pose="explain_l", gesture=0.6), 1120, "ji"),
            bowl(540, 1110, 0.8)]
    if t < t_run + 0.6:
        body.append(phone(330, 880, 0.9, glow=0.6 * (1 - ramp(t, t_run, t_run + 0.6))))
    over = [scaled(pill(540, 330, "A MINUTE OF NOTHING", 50, P["accent"]), 540, 300, pop(t, t_run + 0.6, 0.35))]
    return doc(cam("".join(body), 1.0 + 0.07 * ramp(t, a, b), cx=520, cy=900) + "".join(over), "relationships")


def s_morning(t):
    """The next morning, the microwave says ninety seconds. Nora just watches the plate go around. It's weirdly fine."""
    a, b = seg(9)
    t90 = next(w["start"] for w in WORDS if w["start"] >= a and w["text"].lower().startswith("ninety"))
    secs = 90 - max(0.0, t - t90) * 1.0
    body = [kitchen(morning=1.0), counter(1150), microwave(330, 1150, t, secs, plate_spin=(t - a) * 1.6),
            nora(800, 880, 1.0, t, [(a, "calm"), (at("weirdly fine"), "happy")], pose="down", look=-0.8,
                 gaze_y=[(a, 0.0), (at("watches"), 0.3)], lean=-3),
            mug(980, 1150, 0.8, steam=1.0, t=t)]
    over = [scaled(pill(540, 260, "NEXT MORNING", 50), 540, 230, pop(t, a, 0.3)),
            scaled(pill(330, 760, "1:30", 60, INK), 330, 730, pop(t, t90, 0.3) * (1 - ramp(t, t90 + 1.5, t90 + 1.8)))]
    return doc(cam("".join(body), 1.0 + 0.05 * ramp(t, a, b), cx=560, cy=950) + "".join(over), "happiness")


def s_end(t):
    """Tomorrow she'll probably check again. But today, she noticed.  + follow line (no card)."""
    a = seg(10)[0]
    t_today = at("But today")
    wk = ramp(t, t_today + 0.8, END - 1.5)
    nx = 760 + 520 * wk
    body = [kitchen(morning=1.0), counter(1150), microwave(330, 1150, t, 0.0, done=1.0)]
    body.append(f'<rect x="560" y="1128" width="120" height="22" rx="8" fill="#22262e"/>')     # phone, dark, on the counter
    if wk < 0.02:
        body.append(nora(nx, 880, 1.0, t, [(a, "calm"), (t_today, "happy")], pose="down", look=-0.6))
    else:
        body.append(rig(NORA, nx, FLOOR - 760 * 1.0, 1.0, t, expr="happy", words=WORDS, seed="nora", light=1, full=True,
                        walk=wk < 1, pose="down", look=0.9))
    ding = pop(t, a, 0.3) * (1 - ramp(t, a + 1.4, a + 1.7))
    over = [scaled(anton(330, 780, "DING!", 110, "#ffffff"), 330, 740, ding),
            scaled(pill(540, 300, "SHE NOTICED.", 56, P["accent"]), 540, 270, pop(t, t_today + 0.4, 0.35))]
    return doc(cam("".join(body), 1.0 + 0.03 * ramp(t, a, END), cy=950) + "".join(over), "happiness")


# name -> (frame fn, first segment); a scene runs from its first segment to the next scene
SCENES = {"hook": (s_hook, 0), "microwave": (s_microwave, 1), "elevator": (s_elevator, 2), "line": (s_line, 3),
          "sofa": (s_sofa, 4), "ask": (s_ask, 5), "empty": (s_empty, 7), "insight": (s_insight, 8),
          "morning": (s_morning, 9), "end": (s_end, 10)}
ORDER = list(SCENES)


def window_of(name: str) -> tuple[float, float]:
    i = ORDER.index(name)
    a = 0.0 if i == 0 else SEGS[SCENES[name][1]]["start"] - 0.3
    b = END if i == len(ORDER) - 1 else SEGS[SCENES[ORDER[i + 1]][1]]["start"] - 0.3
    return max(0.0, a - 0.5), b + 0.8


def _render(name: str) -> str:
    a, b = window_of(name)
    render_animation(SCENES[name][0], a, b, DST / f"{name}.png")
    return name


def build(names=None, workers=3) -> None:
    DST.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(workers) as ex:
        for n in ex.map(_render, names or ORDER):
            print("rendered", n, flush=True)


def stills(names=None) -> Path:
    from PIL import Image

    from modules.illustration_kit import render_svg
    names = names or ORDER
    tmp = PRJ / "visuals" / "_stills"
    tmp.mkdir(parents=True, exist_ok=True)
    ims = []
    for n in names:
        a, b = window_of(n)
        for f in (0.35, 0.8):
            tt = a + 0.5 + (b - a - 1.3) * f
            render_svg(SCENES[n][0](tt), tmp / f"{n}_{f}.png", W, H)
            ims.append(Image.open(tmp / f"{n}_{f}.png").convert("RGB").resize((270, 480)))
    cols = 10
    sheet = Image.new("RGB", (cols * 280, ((len(ims) + cols - 1) // cols) * 490), "white")
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % cols) * 280, (i // cols) * 490))
    out = tmp / "sheet.png"
    sheet.save(out)
    return out


def directives() -> Path:
    """script_v002 = script_v001 text unchanged + one image directive per scene (at its first paragraph)."""
    from modules.common import atomic_write_text
    src = (PRJ / "scripts" / "script_v001.md").read_text()
    _, head, body = src.split("---\n", 2)
    paras = body.split("\n\n")
    first = {SCENES[n][1]: n for n in ORDER}
    out, idx = [], 0
    for p in paras:
        lines = p.split("\n")
        textual = [l for l in lines if l.strip() and not l.startswith(("## ", "<!--"))]
        if textual and idx in first:
            k = next(i for i, l in enumerate(lines) if l.strip() and not l.startswith("## "))
            lines.insert(k, f"<!-- image: illustrations/{first[idx]}.png -->")
        if textual:
            idx += 1
        out.append("\n".join(lines))
    dst = PRJ / "scripts" / "script_v002.md"
    atomic_write_text(dst, "---\n" + head + "---\n" + "\n\n".join(out))
    return dst


if __name__ == "__main__":
    cmd = sys.argv[1:2]
    if cmd == ["stills"]:
        print(stills(sys.argv[2:] or None))
    elif cmd == ["directives"]:
        print(directives())
    else:
        build(sys.argv[1:] or None)
