"""Illustrations for 'Why We Say "I'm Fine" When We're Not' (16:9). Original artwork for The Human Side.

Run:  python stories/why_we_say_im_fine.py [scene ...]  -> PNGs in the project's visuals/illustrations/
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.illustration_kit import (EMBER, Person, _esc, _person, box, figure, hands, phone_closeup,  # noqa: E402
                                      render_svg, room, speech_bubble, svg_doc, thought_bubble)

LEAH = dict(shirt="#5f8f8b", skin="#e9b48f", hair="#2b1d16", hair_style="long", pants="#3a3f4f", shoes="#2a2420")
DANI = dict(shirt="#d9a441", skin="#8d5a3b", hair="#1c1410", hair_style="curly", pants="#4a3f45", shoes="#2a2420")
COUSIN = dict(shirt="#8aa37b", skin="#c68a5e", hair="#1f1611", hair_style="short")
FRIEND2 = dict(shirt="#c9736b", skin="#f1c9a5", hair="#6b4a2b", hair_style="bun")
WAITER = dict(shirt="#f2e6d8", skin="#d9a07a", hair="#3a2a20", hair_style="short", pants="#2a2420", shoes="#2a2420")
INK = "#2a2420"
LIGHT = "#f2e6d8"


def up(p: dict, x: float, y: float, s: float, face: str, ghost: bool = False) -> str:
    """Upper-body character (shoulder line at y)."""
    return _person(Person(x, y, s, p["shirt"], p["skin"], p["hair"], p["hair_style"], face, ghost=ghost))


def text(x, y, t, size=40, col=INK, anchor="middle", weight=800) -> str:
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Nunito" font-weight="{weight}" '
            f'font-size="{size}" fill="{col}">{_esc(t)}</text>')


def table(x, y, w, color="#8a6d58") -> str:
    return (f'<rect x="{x}" y="{y}" width="{w}" height="34" rx="10" fill="{color}"/>'
            f'<rect x="{x}" y="{y + 34}" width="{w}" height="{1080 - y}" fill="#2a2420" opacity="0.35"/>')


def candle(x, y) -> str:
    return (f'<circle cx="{x}" cy="{y - 60}" r="70" fill="url(#glow)" opacity="0.7"/>'
            f'<rect x="{x - 12}" y="{y - 50}" width="24" height="50" rx="4" fill="#f2e6d8"/>'
            f'<path d="M{x},{y - 78} q12,14 0,26 q-12,-12 0,-26" fill="#ffb36b"/>')


def phone_in_hand(x, y, s, person) -> str:
    """A phone held up to the ear (right side of the head)."""
    hx, hy = x + 70 * s, y - 92 * s
    return (f'<rect x="{hx - 4 * s}" y="{hy - 50 * s}" width="{34 * s}" height="{78 * s}" rx="{8 * s}" fill="#14161a"/>'
            f'<path d="M{x + 100 * s},{y + 60 * s} Q{x + 170 * s},{y + 20 * s} {hx + 22 * s},{hy + 30 * s}" stroke="{person["shirt"]}" '
            f'stroke-width="{44 * s}" stroke-linecap="round" fill="none"/>'
            f'<circle cx="{hx + 18 * s}" cy="{hy + 20 * s}" r="{24 * s}" fill="{person["skin"]}"/>')


# ----------------------------------------------------------------------------------- scenes
def dinner() -> str:
    """Birthday dinner: everyone laughing; Leah's smile is a strain. 'Good! Busy, but good.'"""
    b = [room(night=True, window_x=1500, lamp=False)]
    for i in range(1, 16):
        x = i * 120
        b.append(f'<circle cx="{x}" cy="{110 + (i % 2) * 24}" r="26" fill="url(#glow)" opacity="0.6"/>'
                 f'<circle cx="{x}" cy="{110 + (i % 2) * 24}" r="7" fill="#ffd9a8"/>')
    b.append(up(COUSIN, 420, 640, 0.9, "laugh") + up(DANI, 1500, 640, 0.9, "laugh"))
    b.append(up(LEAH, 960, 620, 1.0, "strain"))
    b.append(table(160, 840, 1600))
    b.append('<rect x="830" y="720" width="260" height="120" rx="12" fill="#f2e6d8"/><rect x="830" y="720" width="260" height="34" rx="12" fill="#c0503a"/>')
    b.append(candle(900, 720) + candle(1020, 720))
    b.append(speech_bubble(1010, 250, "Good! Busy, but good."))
    b.append('<g opacity="0.85">' + figure(1780, 1000, 0.5, WAITER, face="smile", arms="carry") + '</g>')
    return svg_doc("".join(b))


def car() -> str:
    """Night, parked car seen through the side window: Leah alone, crying."""
    b = ['<rect width="1920" height="1080" fill="#141821"/>']
    for x, h in [(80, 260), (260, 380), (480, 200), (1460, 330), (1680, 240)]:
        b.append(f'<rect x="{x}" y="{560 - h}" width="150" height="{h}" fill="#1d2433"/>'
                 f'<rect x="{x + 30}" y="{600 - h}" width="16" height="20" fill="#f5c77e" opacity="0.5"/>')
    b.append('<circle cx="1620" cy="190" r="110" fill="url(#glow)" opacity="0.35"/><rect x="1612" y="190" width="16" height="420" fill="#2a2f3a"/>')
    b.append('<path d="M160,1080 L160,560 Q190,380 420,350 L1500,350 Q1720,380 1760,560 L1760,1080 Z" fill="#3b4a63"/>')   # car body
    b.append('<path d="M330,860 L360,500 Q380,440 460,430 L1440,430 Q1520,440 1540,500 L1580,860 Z" fill="#273042"/>')     # window frame
    b.append('<path d="M370,850 L395,505 Q410,465 470,460 L1430,460 Q1495,465 1510,505 L1545,850 Z" fill="#1c2230"/>')      # interior
    b.append(up(LEAH, 820, 700, 0.95, "sad"))
    b.append(f'<path d="M778,628 q-6,22 0,34 q6,-12 0,-34" fill="#a9c3d6"/><path d="M862,628 q-6,22 0,34 q6,-12 0,-34" fill="#a9c3d6"/>')
    b.append('<circle cx="1180" cy="690" r="150" fill="none" stroke="#14161a" stroke-width="30"/><rect x="1170" y="690" width="20" height="160" fill="#14161a"/>')  # wheel
    b.append(hands(1180, 650, 0.95, LEAH["skin"], spread=150))
    b.append('<path d="M330,860 L1580,860" stroke="#2f3a50" stroke-width="40"/>')
    for k in range(40):  # rain on the glass
        x, y = 420 + (k * 137) % 1080, 480 + (k * 89) % 340
        b.append(f'<path d="M{x},{y} l-4,26" stroke="#a9c3d6" stroke-width="3" opacity="0.35"/>')
    return svg_doc("".join(b))


def job_box() -> str:
    """Two weeks earlier: Leah walking out of the office with a box of her desk things."""
    b = [room(night=False, window_x=1480, lamp=False)]
    b.append('<rect x="200" y="200" width="420" height="660" fill="#e8dccb"/><rect x="236" y="240" width="348" height="620" fill="#cfc6b8"/>'
             '<rect x="270" y="520" width="30" height="80" rx="8" fill="#8a6d58"/>')                                  # office door
    b.append(text(410, 180, "EXIT", 40, "#8aa37b", weight=900))
    gx, s = 960, 0.8
    b.append(figure(gx, 940, s, LEAH, face="sad", arms="carry"))
    by = 940 - 760 * s + 360 * s
    b.append(box(gx - 120, by, 240, 170, label=False))
    b.append('<rect x="880" y="580" width="40" height="70" rx="6" fill="#f2e6d8"/><rect x="980" y="560" width="70" height="90" rx="6" fill="#5b6b8c"/>'
             '<ellipse cx="1020" cy="540" rx="40" ry="30" fill="#8aa37b"/>')                                          # mug, frame, plant
    b.append(hands(gx, 940 - 760 * s + 230 * s, s, LEAH["skin"], spread=165))
    b.append('<rect x="1340" y="640" width="320" height="200" rx="10" fill="#f6f1ea"/>' + text(1500, 700, "2 weeks ago", 42, INK, weight=900))
    b.append(text(1500, 770, "Position eliminated", 32, "#8a6d58", weight=800))
    return svg_doc("".join(b))


def mask() -> str:
    """The reflex: a bright smiling 'I'm fine' face held up in front of the real one."""
    b = ['<rect width="1920" height="1080" fill="#2c3343"/>', '<circle cx="960" cy="520" r="520" fill="url(#glow)" opacity="0.16"/>']
    b.append(up(LEAH, 960, 760, 1.25, "sad"))
    mx, my = 1010, 600
    b.append(f'<rect x="{mx - 6}" y="{my}" width="14" height="260" rx="6" fill="#8a6d58"/>')
    b.append(f'<circle cx="{mx + 120}" cy="{my - 50}" r="120" fill="#ffd9a8" stroke="#e8b85e" stroke-width="10"/>')
    b.append(f'<circle cx="{mx + 80}" cy="{my - 75}" r="12" fill="{INK}"/><circle cx="{mx + 160}" cy="{my - 75}" r="12" fill="{INK}"/>'
             f'<path d="M{mx + 60},{my - 20} Q{mx + 120},{my + 40} {mx + 180},{my - 20}" stroke="{INK}" stroke-width="10" stroke-linecap="round" fill="none"/>')
    b.append(f'<path d="M{mx + 6},{my + 230} Q{mx + 70},{my + 160} {mx + 115},{my + 80}" stroke="{LEAH["shirt"]}" stroke-width="56" stroke-linecap="round" fill="none"/>'
             f'<circle cx="{mx + 4}" cy="{my + 150}" r="30" fill="{LEAH["skin"]}"/>')
    b.append(speech_bubble(1230, 260, "I'm fine!", tail="down-left"))
    return svg_doc("".join(b))


def midnight() -> str:
    """12:04 a.m.: laptop full of applications, bank app on the phone."""
    b = [room(night=True, window_x=1500, lamp=True), '<rect width="1920" height="1080" fill="#0b0d12" opacity="0.2"/>']
    b.append(up(LEAH, 640, 560, 0.95, "calm"))
    b.append(table(300, 820, 1100, "#6b5240"))
    b.append('<path d="M760,820 L840,560 L1240,560 L1180,820 Z" fill="#2a2f3a"/><path d="M778,812 L850,572 L1226,572 L1166,812 Z" fill="#a9c3d6" opacity="0.9"/>')
    b.append(text(1030, 625, "Applications (14)", 30, INK, weight=900))
    for k in range(4):
        b.append(f'<rect x="{880 + k * 6}" y="{650 + k * 38}" width="260" height="22" rx="6" fill="#f6f1ea"/>')
    b.append(hands(700, 800, 0.95, LEAH["skin"], spread=110))
    b.append('<rect x="1120" y="740" width="140" height="80" rx="12" fill="#14161a"/><rect x="1128" y="748" width="124" height="64" rx="8" fill="#3b4a63"/>')
    b.append(text(1190, 790, "$ – – –", 26, "#ff9a6a", weight=900))
    b.append('<rect x="1560" y="620" width="170" height="110" rx="10" fill="#2a2f3a"/>' + text(1645, 692, "12:04", 52, "#ff9a6a", weight=900))
    return svg_doc("".join(b))


def calculation() -> str:
    """The quick calculation before answering."""
    b = ['<rect width="1920" height="1080" fill="#2c3343"/>']
    b.append(up(LEAH, 960, 860, 1.05, "calm"))
    b.append(thought_bubble(430, 260, "Will they think I'm failing?", w=520, tail_to=(860, 640)))
    b.append(thought_bubble(1490, 260, "Will they feel sorry for me?", w=520, tail_to=(1060, 640)))
    b.append(thought_bubble(960, 120, "Will it change how they see me?", w=600, tail_to=(960, 580)))
    return svg_doc("".join(b))


def many_fines() -> str:
    """Different lives, the same answer."""
    b = [room(night=False, window_x=1520, lamp=False)]
    people = [(260, FRIEND2, "sad"), (720, COUSIN, "calm"), (1200, DANI, "calm"), (1660, dict(LEAH), "strain")]
    labels = ["a breakup", "a health scare", "a fight at home", "a long low stretch"]
    for (x, p, f), lab in zip(people, labels):
        b.append(up(p, x, 760, 0.8, f))
        b.append(f'<rect x="{x - 150}" y="900" width="300" height="70" rx="14" fill="#2a2f3a" opacity="0.8"/>' + text(x, 948, lab, 30, LIGHT))
        b.append(speech_bubble(x - 100, 360, "I'm fine."))
    return svg_doc("".join(b))


def question() -> str:
    b = ['<rect width="1920" height="1080" fill="#1d222c"/>']
    b.append(text(960, 470, "“I'm fine.”", 150, LIGHT, weight=900))
    b.append(text(960, 600, "Why does the truth feel so risky?", 56, "#a39686", weight=800))
    return svg_doc("".join(b))


def call_split(left_face: str, right_face: str, left_bubble: tuple | None, right_bubble: tuple | None, night=True) -> str:
    L = ('<g clip-path="url(#L)">' + room(night=night, window_x=560, lamp=True)
         + up(DANI, 480, 720, 1.0, left_face) + phone_in_hand(480, 720, 1.0, DANI) + '</g>')
    R = ('<g clip-path="url(#R)"><g transform="translate(960 0)">' + room(night=night, window_x=500, lamp=False) + '</g>'
         + up(LEAH, 1440, 720, 1.0, right_face) + phone_in_hand(1440, 720, 1.0, LEAH) + '</g>')
    clips = '<defs><clipPath id="L"><rect width="960" height="1080"/></clipPath><clipPath id="R"><rect x="960" width="960" height="1080"/></clipPath></defs>'
    out = [clips, L, R, f'<rect x="954" width="12" height="1080" fill="{LIGHT}"/>']
    for bub in (left_bubble, right_bubble):
        if bub:
            kind, x, y, t = bub
            out.append(speech_bubble(x, y, t) if kind == "say" else thought_bubble(x, y, t, w=560, tail_to=(1440, 520)))
    return svg_doc("".join(out))


def dani_call() -> str:
    return call_split("sad", "calm", ("say", 70, 180, "I've been having panic attacks at work."), None)


def leah_admires() -> str:
    b = call_split("sad", "smile", None, ("think", 1440, 220, "That must have been so hard to say."))
    heart = f'<path d="M1700,470 c-20,-30 -60,-10 -40,20 l40,40 l40,-40 c20,-30 -20,-50 -40,-20 z" fill="{EMBER}"/>'
    return b.replace("</svg>", heart + "</svg>")


def leah_doubt() -> str:
    return call_split("calm", "sad", None, ("think", 1440, 220, "She'd think I was a failure."))


def two_verdicts() -> str:
    """Same honesty, two verdicts."""
    b = ['<rect width="1920" height="1080" fill="#2c3343"/>']
    b.append(up(DANI, 520, 760, 1.05, "calm") + up(LEAH, 1400, 760, 1.05, "sad"))
    for x, word, col in [(520, "BRAVE", "#8aa37b"), (1400, "FAILURE", "#c0503a")]:
        b.append(f'<rect x="{x - 210}" y="150" width="420" height="120" rx="20" fill="{col}"/>' + text(x, 232, word, 72, "#ffffff", weight=900))
    b.append(text(520, 330, "Dani, as Leah sees her", 38, LIGHT) + text(1400, 330, "Leah, as Leah sees herself", 38, LIGHT))
    b.append(f'<rect x="954" y="120" width="12" height="880" fill="{LIGHT}" opacity="0.5"/>')
    return svg_doc("".join(b))


def research() -> str:
    """A study about showing vulnerability: four everyday moments on cards."""
    b = ['<rect width="1920" height="1080" fill="#e9e4dc"/><rect y="860" width="1920" height="220" fill="#cfc6b8"/>']
    b.append(text(960, 150, "Showing vulnerability", 70, INK, weight=900))
    b.append(text(960, 215, "Bruk, Scholl & Bless (2018) · University of Mannheim", 34, "#8a6d58", weight=800))
    cards = [("Confessing", "romantic feelings"), ("Asking", "for help"), ("Owning", "a mistake"), ("Showing", "your body")]
    icons = [
        f'<path d="M0,-10 c-30,-45 -90,-15 -60,30 l60,60 l60,-60 c30,-45 -30,-75 -60,-30 z" fill="{EMBER}"/>',
        '<circle cx="-30" cy="0" r="28" fill="#e9b48f"/><circle cx="30" cy="0" r="28" fill="#8d5a3b"/><rect x="-30" y="-8" width="60" height="16" fill="#d9a441"/>',
        f'<rect x="-70" y="-40" width="140" height="80" rx="18" fill="#f2e6d8" stroke="{INK}" stroke-width="5"/>'
        + text(0, 14, "Sorry", 36, INK, weight=900),
        '<rect x="-50" y="-70" width="100" height="140" rx="14" fill="#a9c3d6" stroke="#8a6d58" stroke-width="8"/><circle cx="0" cy="-20" r="20" fill="#e9b48f"/>'
        '<rect x="-24" y="4" width="48" height="50" rx="12" fill="#5f8f8b"/>']
    for k, ((a, c), ic) in enumerate(zip(cards, icons)):
        x = 300 + k * 440
        b.append(f'<rect x="{x - 180}" y="320" width="360" height="440" rx="26" fill="#f6f1ea" stroke="#d9cfc2" stroke-width="4"/>')
        b.append(f'<g transform="translate({x} 480)">{ic}</g>')
        b.append(text(x, 640, a, 40, INK, weight=900) + text(x, 690, c, 34, "#5a4f55", weight=800))
    return svg_doc("".join(b))


def scale() -> str:
    """The pattern: others' vulnerability rated closer to courage, our own closer to weakness (schematic)."""
    b = ['<rect width="1920" height="1080" fill="#1d222c"/>']
    b.append(text(960, 150, "Showing vulnerability is…", 64, LIGHT, weight=900))
    b.append(f'<rect x="300" y="520" width="1320" height="16" rx="8" fill="#5a4f55"/>')
    b.append(text(300, 620, "weakness", 48, "#c0503a", weight=900) + text(1620, 620, "courage", 48, "#8aa37b", weight=900))
    b.append(up(LEAH, 720, 430, 0.55, "sad") + text(720, 690, "when I do it", 38, LIGHT))
    b.append(up(DANI, 1260, 430, 0.55, "smile") + text(1260, 690, "when someone else does it", 38, LIGHT))
    b.append(f'<path d="M720,470 l0,40 M1260,470 l0,40" stroke="{LIGHT}" stroke-width="8"/>')
    b.append(text(960, 860, "The direction of the pattern, not real data", 30, "#a39686", weight=700))
    return svg_doc("".join(b))


def beautiful_mess() -> str:
    """Up close, a tangle; from a little distance, the same lines form a heart."""
    b = ['<rect width="1920" height="1080" fill="#2c3343"/>']
    import math
    pts = []
    for k in range(240):
        t = k / 240 * 2 * math.pi
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        j = 1.0 + 0.18 * math.sin(k * 1.7) * math.cos(k * 0.9)
        pts.append((1380 + x * 18 * j, 520 + y * 18 * j))
    d = "M" + " L".join(f"{x:.0f},{y:.0f}" for x, y in pts) + " Z"
    b.append(f'<path d="{d}" stroke="{EMBER}" stroke-width="10" fill="none" stroke-linejoin="round" opacity="0.95"/>')
    # the tangle seen up close
    tangle = []
    for k in range(60):
        x = 420 + 160 * math.sin(k * 2.3) * math.cos(k * 0.7)
        y = 520 + 160 * math.cos(k * 1.9) * math.sin(k * 0.5 + 1)
        tangle.append(f"{x:.0f},{y:.0f}")
    b.append(f'<path d="M{" L".join(tangle)}" stroke="{EMBER}" stroke-width="10" fill="none" stroke-linejoin="round"/>')
    b.append(text(420, 860, "from the inside", 44, LIGHT, weight=900) + text(1380, 860, "from the outside", 44, LIGHT, weight=900))
    b.append(text(960, 150, "The beautiful mess effect", 66, LIGHT, weight=900))
    return svg_doc("".join(b))


def up_close() -> str:
    """Up close: the details we fear (pause, shaky voice, the listener's face)."""
    b = ['<rect width="1920" height="1080" fill="#1d222c"/>']
    b.append(up(LEAH, 600, 980, 1.9, "sad"))
    b.append('<circle cx="1360" cy="430" r="280" fill="#f2e6d8" opacity="0.08" stroke="#f2e6d8" stroke-width="16"/>'
             '<rect x="1540" y="640" width="60" height="220" rx="28" fill="#8a6d58" transform="rotate(-40 1570 750)"/>')
    b.append(text(1360, 370, "… um …", 64, LIGHT, weight=900))
    b.append(f'<path d="M1200,470 q40,-30 80,0 t80,0 t80,0 t80,0" stroke="{EMBER}" stroke-width="10" fill="none"/>')
    b.append(text(1360, 560, "shaky voice", 36, "#a39686", weight=800))
    return svg_doc("".join(b))


def from_afar() -> str:
    """From further away: someone being honest, someone listening."""
    b = [room(night=False, window_x=1500, lamp=True)]
    b.append('<g transform="translate(560 330) scale(0.5)">' + up(DANI, 400, 620, 1.0, "calm") + up(LEAH, 900, 620, 1.0, "smile")
             + '<rect x="160" y="820" width="1000" height="160" rx="40" fill="#5b6b8c"/></g>')
    b.append(f'<path d="M960,330 c-20,-30 -60,-10 -40,20 l40,40 l40,-40 c20,-30 -20,-50 -40,-20 z" fill="{EMBER}"/>')
    b.append(text(960, 980, "the bigger picture", 44, LIGHT, weight=900))
    return svg_doc("".join(b))


def kindness() -> str:
    """Self-compassion: talking to yourself like a friend."""
    b = [room(night=True, window_x=1480, lamp=True)]
    b.append(up(LEAH, 860, 760, 1.05, "calm"))
    b.append(f'<path d="M760,840 Q820,800 880,780" stroke="{LEAH["shirt"]}" stroke-width="46" stroke-linecap="round" fill="none"/>'
             f'<circle cx="880" cy="780" r="26" fill="{LEAH["skin"]}"/>')
    b.append(thought_bubble(1320, 300, "This is hard. Anyone would struggle.", w=600, tail_to=(960, 560)))
    return svg_doc("".join(b))


def limits() -> str:
    b = ['<rect width="1920" height="1080" fill="#e9e4dc"/>']
    b.append('<rect x="560" y="140" width="800" height="800" rx="20" fill="#f6f1ea" stroke="#d9cfc2" stroke-width="4"/>')
    b.append(text(960, 250, "The limits", 64, INK, weight=900))
    for k, t in enumerate(["Often imagined situations", "University students in Germany", "Real risk is never zero"]):
        y = 400 + k * 160
        b.append(f'<circle cx="680" cy="{y - 14}" r="22" fill="{EMBER}"/>' + text(730, y, t, 44, INK, anchor="start", weight=800))
    return svg_doc("".join(b))


def both_fine() -> str:
    """The birthday table again: both of them carrying something."""
    b = [room(night=True, window_x=1500, lamp=False), '<rect width="1920" height="1080" fill="#0b0d12" opacity="0.25"/>']
    b.append(up(LEAH, 640, 640, 1.0, "strain") + up(DANI, 1280, 640, 1.0, "strain"))
    b.append(table(260, 840, 1400))
    b.append(candle(960, 840))
    b.append(speech_bubble(470, 260, "I'm fine.") + speech_bubble(1110, 260, "I'm fine.", tail="down-right"))
    return svg_doc("".join(b))


def friend_mirror() -> str:
    """Flip the perspective: what would I think if my best friend told me this?"""
    b = ['<rect width="1920" height="1080" fill="#2c3343"/>']
    b.append(up(LEAH, 520, 820, 1.05, "calm"))
    b.append('<rect x="1060" y="200" width="620" height="700" rx="300" fill="#a9c3d6" opacity="0.25" stroke="#f2e6d8" stroke-width="12"/>')
    b.append(up(DANI, 1370, 760, 0.95, "smile"))
    b.append(thought_bubble(560, 220, "If my best friend told me this…", w=560, tail_to=(520, 560)))
    return svg_doc("".join(b))


def small_door() -> str:
    """A true-ish answer is a small door."""
    b = [room(night=False, window_x=1500, lamp=False)]
    b.append('<rect x="760" y="200" width="420" height="660" fill="#f3d9b8"/><path d="M760,200 L900,240 L900,900 L760,860 Z" fill="#8a6d58"/>'
             '<rect x="740" y="180" width="460" height="30" fill="#e8dccb"/>')
    b.append(figure(420, 900, 0.75, LEAH, face="smile", arms="down"))
    b.append(speech_bubble(140, 220, "Honestly, it's been a hard couple of weeks."))
    return svg_doc("".join(b))


def professional() -> str:
    """Talking to a professional."""
    b = [room(night=False, window_x=200, lamp=True)]
    b.append('<rect x="1080" y="560" width="120" height="300" fill="#5a4537"/><rect x="1250" y="440" width="260" height="380" rx="10" fill="#6b5240"/>')
    b.append(up(dict(shirt="#4f6d8f", skin="#d9a07a", hair="#9a9089", hair_style="short"), 1380, 680, 0.85, "smile"))
    b.append(up(LEAH, 700, 680, 0.85, "calm"))
    b.append('<rect x="520" y="760" width="380" height="100" rx="30" fill="#5b6b8c"/><rect x="1240" y="760" width="300" height="100" rx="30" fill="#8aa37b"/>')
    b.append('<ellipse cx="1000" cy="800" rx="60" ry="60" fill="#8aa37b"/><rect x="980" y="820" width="40" height="40" fill="#8a6d58"/>')
    return svg_doc("".join(b))


def sunday_call() -> str:
    return call_split("calm", "calm", ("say", 1010, 180, "Actually, I haven't been fine."), None, night=False)


def thank_you() -> str:
    return call_split("smile", "smile", ("say", 90, 180, "Thank you for telling me."), None, night=False)


def two_hours() -> str:
    """Two hours later: tea, still talking."""
    b = [room(night=True, window_x=1480, lamp=True)]
    b.append('<rect x="480" y="600" width="960" height="190" rx="56" fill="#46546f"/>')
    b.append(up(LEAH, 760, 690, 0.95, "laugh") + up(DANI, 1160, 680, 0.95, "smile"))
    b.append('<rect x="520" y="820" width="880" height="100" rx="30" fill="#5b6b8c"/><rect x="440" y="760" width="110" height="200" rx="44" fill="#5b6b8c"/>'
             '<rect x="1370" y="760" width="110" height="200" rx="44" fill="#5b6b8c"/><rect x="480" y="900" width="960" height="60" rx="18" fill="#46546f"/>')
    for cx in (860, 1060):
        b.append(f'<rect x="{cx - 30}" y="790" width="60" height="70" rx="10" fill="#f2e6d8"/>'
                 f'<path d="M{cx - 8},780 q10,-20 0,-40 M{cx + 10},780 q10,-20 0,-40" stroke="#d9cfc2" stroke-width="5" fill="none"/>')
    b.append('<rect x="1600" y="620" width="170" height="110" rx="10" fill="#2a2f3a"/>' + text(1685, 692, "9:41", 52, "#ff9a6a", weight=900))
    return svg_doc("".join(b))


def trust() -> str:
    """Ending: what feels like falling apart may look like trust."""
    b = ['<rect width="1920" height="1080" fill="url(#wall_day)"/>', '<circle cx="960" cy="420" r="560" fill="url(#glow)" opacity="0.25"/>']
    b.append(figure(760, 960, 0.8, LEAH, face="smile", arms="down") + figure(1160, 960, 0.8, DANI, face="laugh", arms="down"))
    b.append(f'<path d="M960,300 c-20,-30 -60,-10 -40,20 l40,40 l40,-40 c20,-30 -20,-50 -40,-20 z" fill="{EMBER}"/>')
    b.append('<rect y="960" width="1920" height="120" fill="#4a372b"/>')
    return svg_doc("".join(b))


SCENES = {"dinner": dinner, "car": car, "job_box": job_box, "mask": mask, "midnight": midnight, "calculation": calculation,
          "many_fines": many_fines, "question": question, "dani_call": dani_call, "leah_admires": leah_admires,
          "leah_doubt": leah_doubt, "two_verdicts": two_verdicts, "research": research, "scale": scale,
          "beautiful_mess": beautiful_mess, "up_close": up_close, "from_afar": from_afar, "kindness": kindness,
          "limits": limits, "both_fine": both_fine, "friend_mirror": friend_mirror, "small_door": small_door,
          "professional": professional, "sunday_call": sunday_call, "thank_you": thank_you, "two_hours": two_hours,
          "trust": trust}


def render_all(out_dir: Path, only=None, size=(2208, 1242)):
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, fn in SCENES.items():
        if only and name not in only:
            continue
        svg = fn()
        (out_dir / f"{name}.svg").write_text(svg, encoding="utf-8")
        render_svg(svg, out_dir / f"{name}.png", *size)


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    render_all(root / "data" / "projects" / "why-we-say-im-fine" / "visuals" / "illustrations", sys.argv[1:] or None)
