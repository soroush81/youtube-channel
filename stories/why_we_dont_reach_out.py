"""Illustrations for 'Why We Don't Reach Out to Old Friends' (16:9). Original artwork for The Human Side.

Run:  python stories/why_we_dont_reach_out.py [scene ...]  -> PNGs in the project's visuals/illustrations/
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.illustration_kit import (EMBER, Person, _esc, _person, couch, figure, phone_closeup,  # noqa: E402
                                      render_svg, room, speech_bubble, svg_doc, thought_bubble)

CLAIRE = dict(shirt="#c9736b", skin="#f1c9a5", hair="#a0522d", hair_style="long", pants="#3a3f4f", shoes="#2a2420")
MAYA = dict(shirt="#5f8f8b", skin="#8d5a3b", hair="#1c1410", hair_style="curly", pants="#4a3f45", shoes="#2a2420")
STUDENT_A = dict(shirt="#d9a441", skin="#c68a5e", hair="#1f1611", hair_style="short", pants="#3a3f4f", shoes="#2a2420")
STUDENT_B = dict(shirt="#8aa37b", skin="#e9b48f", hair="#6b4a2b", hair_style="bun", pants="#4a3f45", shoes="#2a2420")
INK = "#2a2420"
LIGHT = "#f2e6d8"
MUTED = "#8a6d58"


def up(p: dict, x: float, y: float, s: float, face: str, ghost: bool = False) -> str:
    """Upper-body character (shoulder line at y)."""
    return _person(Person(x, y, s, p["shirt"], p["skin"], p["hair"], p["hair_style"], face, ghost=ghost))


def text(x, y, t, size=40, col=INK, anchor="middle", weight=800) -> str:
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Nunito" font-weight="{weight}" '
            f'font-size="{size}" fill="{col}">{_esc(t)}</text>')


def held_phone(x, y, s=1.0, glow=True) -> str:
    """A phone held in front of the chest (for upper-body characters)."""
    g = f'<circle cx="{x}" cy="{y - 20 * s}" r="{110 * s}" fill="url(#glow)" opacity="0.5"/>' if glow else ""
    return (g + f'<rect x="{x - 38 * s}" y="{y - 70 * s}" width="{76 * s}" height="{130 * s}" rx="{12 * s}" fill="#14161a"/>'
            f'<rect x="{x - 30 * s}" y="{y - 60 * s}" width="{60 * s}" height="{108 * s}" rx="{8 * s}" fill="#f6f1ea"/>')


def notes(x, y, n=3, col=EMBER) -> str:
    """Floating music notes."""
    out = []
    for k in range(n):
        nx, ny = x + k * 90, y - (k % 2) * 60
        out.append(f'<ellipse cx="{nx}" cy="{ny}" rx="22" ry="16" fill="{col}" transform="rotate(-20 {nx} {ny})"/>'
                   f'<rect x="{nx + 16}" y="{ny - 80}" width="7" height="80" fill="{col}"/>'
                   f'<path d="M{nx + 23},{ny - 80} q30,10 26,40" stroke="{col}" stroke-width="7" fill="none"/>')
    return "".join(out)


def heart(x, y, s=1.0, col=EMBER) -> str:
    return (f'<path transform="translate({x} {y}) scale({s})" d="M0,-10 c-30,-45 -90,-15 -60,30 l60,60 l60,-60 '
            f'c30,-45 -30,-75 -60,-30 z" fill="{col}"/>')


def desk(x, y, w) -> str:
    return (f'<rect x="{x}" y="{y}" width="{w}" height="30" rx="8" fill="#8a6d58"/>'
            f'<rect x="{x + 30}" y="{y + 30}" width="24" height="{1080 - y}" fill="#6b5240"/>'
            f'<rect x="{x + w - 54}" y="{y + 30}" width="24" height="{1080 - y}" fill="#6b5240"/>')


def card(x, y, w, h, fill="#f6f1ea") -> str:
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="26" fill="{fill}" stroke="#d9cfc2" stroke-width="4"/>'


def gift_icons(x, y, s=1.0) -> str:
    """Cookie bag, coffee bag, mini plant (generic, unbranded)."""
    return (f'<g transform="translate({x} {y}) scale({s})">'
            # cookie bag
            '<path d="M-330,-90 L-230,-90 L-215,90 L-345,90 Z" fill="#e8d3b0"/><path d="M-330,-90 l15,-20 l70,0 l15,20 z" fill="#d1b78f"/>'
            '<circle cx="-280" cy="10" r="34" fill="#c08a52"/><circle cx="-292" cy="0" r="6" fill="#5a3a22"/><circle cx="-268" cy="18" r="6" fill="#5a3a22"/>'
            # coffee bag
            '<path d="M-60,-100 L60,-100 L70,90 L-70,90 Z" fill="#6b5240"/><rect x="-40" y="-30" width="80" height="60" rx="10" fill="#f2e6d8"/>'
            '<ellipse cx="0" cy="0" rx="16" ry="22" fill="#6b5240"/><path d="M0,-20 q-8,20 0,40" stroke="#f2e6d8" stroke-width="4" fill="none"/>'
            # plant
            '<path d="M230,30 L330,30 L315,100 L245,100 Z" fill="#c0503a"/>'
            '<path d="M280,30 q-60,-60 -40,-110 q40,40 40,110 M280,30 q60,-70 50,-120 q-50,40 -50,120 M280,30 q0,-80 10,-130 q20,60 -10,130" fill="#8aa37b"/>'
            '</g>')


def kitchen_photo(x, y, w, h) -> str:
    """A small 'old photo' of Claire and Maya laughing in a tiny kitchen."""
    s = h / 420
    return (f'<rect x="{x - 14}" y="{y - 14}" width="{w + 28}" height="{h + 28}" fill="#ffffff"/>'
            f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="0 0 {420 * w / h} 420" preserveAspectRatio="xMidYMid slice">'
            f'<rect width="100%" height="420" fill="#f3d9b8"/><rect y="250" width="100%" height="170" fill="#c9a27e"/>'
            f'<rect x="20" y="40" width="120" height="90" fill="#a9c3d6"/>'
            + up(CLAIRE, 150, 330, 0.5, "laugh") + up(MAYA, 290, 330, 0.5, "laugh") + '</svg>')


# ----------------------------------------------------------------------------------- scenes
def grocery() -> str:
    """Cereal aisle, a song comes on, Claire laughs out loud."""
    b = ['<rect width="1920" height="1080" fill="#efe6da"/>']
    cols = ["#d9a441", "#c9736b", "#8aa37b", "#5b6b8c", "#e0a37a", "#a9c3d6"]
    for side, x0 in ((0, 0), (1, 1380)):
        b.append(f'<rect x="{x0}" y="120" width="540" height="760" fill="#c9b9a6"/>')
        for r in range(4):
            y = 160 + r * 180
            b.append(f'<rect x="{x0}" y="{y + 140}" width="540" height="20" fill="#8a6d58"/>')
            for c in range(6):
                b.append(f'<rect x="{x0 + 20 + c * 86}" y="{y + 20}" width="70" height="120" rx="6" fill="{cols[(r + c + side) % 6]}"/>')
    b.append('<rect y="880" width="1920" height="200" fill="#d9cfc2"/>')
    b.append(f'<rect x="760" y="60" width="400" height="40" rx="12" fill="{MUTED}"/>' + text(960, 90, "AISLE 7", 30, LIGHT, weight=900))
    b.append(figure(960, 960, 0.85, CLAIRE, face="laugh", arms="down"))
    b.append(notes(620, 300) + notes(1150, 260))
    return svg_doc("".join(b))


def draft() -> str:
    return svg_doc(phone_closeup("Maya", [("in", "Happy birthday!! Miss you")],
                                 typing="Hey! This song just came on", skin=CLAIRE["skin"], sleeve=CLAIRE["shirt"]))


def deleting() -> str:
    return svg_doc(phone_closeup("Maya", [("in", "Happy birthday!! Miss you")], typing="Hey! This",
                                 skin=CLAIRE["skin"], sleeve=CLAIRE["shirt"]))


def drift() -> str:
    """The chat thinning out over three years."""
    b = ['<rect width="1920" height="1080" fill="#efe6da"/>']
    b.append(text(960, 140, "How a friendship goes quiet", 64, INK, weight=900))
    steps = [("Year 1", "every day", 7), ("Year 2", "once a week", 4), ("Year 3", "birthdays", 1), ("Now", "", 0)]
    for k, (yr, lab, n) in enumerate(steps):
        x = 300 + k * 440
        b.append(card(x - 170, 230, 340, 600))
        b.append(text(x, 300, yr, 44, INK, weight=900))
        for i in range(n):
            side = -1 if i % 2 else 1
            b.append(f'<rect x="{x - 110 + (40 if side > 0 else 0)}" y="{340 + i * 62}" width="180" height="44" rx="22" '
                     f'fill="{EMBER if side > 0 else "#e3dbd0"}"/>')
        if n == 0:
            b.append(text(x, 560, "…", 90, "#a39686", weight=900))
        b.append(text(x, 790, lab, 36, "#5a4f55"))
    return svg_doc("".join(b))


def maya_would_love() -> str:
    """Claire on the couch, a funny video: 'Maya would love this.'"""
    b = [room(night=True, window_x=1500, lamp=True)]
    b.append(couch(560, 700, 800))
    b.append(up(CLAIRE, 960, 700, 0.95, "smile") + held_phone(960, 820, 1.0))
    b.append(thought_bubble(1380, 260, "Maya would love this.", w=520, tail_to=(1060, 520)))
    return svg_doc("".join(b))


def doubts() -> str:
    """The questions that show up every time she opens the chat."""
    b = ['<rect width="1920" height="1080" fill="#1d222c"/><circle cx="960" cy="640" r="420" fill="url(#glow)" opacity="0.18"/>']
    b.append(up(CLAIRE, 960, 820, 1.0, "sad") + held_phone(960, 930, 1.0))
    for (x, y, t) in [(420, 200, "Will it be weird?"), (1500, 200, "Why text now?"), (330, 520, "She's probably busy."),
                      (1590, 520, "She has new friends."), (960, 120, "Maybe I'm just her past.")]:
        b.append(thought_bubble(x, y, t, w=520))
    return svg_doc("".join(b))


def your_people() -> str:
    """An old roommate, a coworker from your first job, a cousin."""
    b = ['<rect width="1920" height="1080" fill="#efe6da"/><rect y="900" width="1920" height="180" fill="#cfc6b8"/>']
    people = [(dict(shirt="#5b6b8c", skin="#d9a07a", hair="#3a2a20", hair_style="short"), "an old roommate"),
              (dict(shirt="#d9a441", skin="#8d5a3b", hair="#1c1410", hair_style="bun"), "a first-job coworker"),
              (dict(shirt="#8aa37b", skin="#f1c9a5", hair="#6b4a2b", hair_style="curly"), "a cousin")]
    for k, (p, lab) in enumerate(people):
        x = 420 + k * 540
        b.append(f'<circle cx="{x}" cy="520" r="250" fill="#f6f1ea" opacity="0.7"/>')
        b.append(up(p, x, 700, 0.85, "smile"))
        b.append(text(x, 220, lab, 42, INK, weight=900))
    return svg_doc("".join(b))


def question() -> str:
    b = ['<rect width="1920" height="1080" fill="#1d222c"/>', '<circle cx="960" cy="560" r="300" fill="url(#glow)" opacity="0.25"/>']
    b.append(f'<rect x="760" y="240" width="400" height="640" rx="56" fill="#14161a"/><rect x="782" y="262" width="356" height="596" rx="42" fill="#f6f1ea"/>')
    b.append(f'<rect x="812" y="720" width="296" height="90" rx="45" fill="#ffffff" stroke="#d9cfc2" stroke-width="3"/>'
             f'<rect x="840" y="742" width="5" height="46" fill="{EMBER}"/>')
    b.append(text(960, 150, "Why is a two-line message so hard to send?", 56, LIGHT, weight=900))
    b.append(text(960, 980, "…and how does it land on the other side?", 44, "#d9cfc2", weight=800))
    return svg_doc("".join(b))


def maya_lunch() -> str:
    """Across the country: Maya on her lunch break, scrolling old photos."""
    b = [room(night=False, window_x=300, lamp=False)]
    b.append(f'<rect x="1200" y="300" width="420" height="300" rx="14" fill="#2a2f3a"/><rect x="1220" y="320" width="380" height="250" fill="#a9c3d6"/>')
    b.append(up(MAYA, 900, 720, 1.0, "smile") + held_phone(900, 830, 1.0))
    b.append(desk(400, 820, 1200))
    b.append('<rect x="560" y="770" width="200" height="50" rx="10" fill="#f2e6d8"/><path d="M580,770 q80,-50 160,0" fill="#8aa37b"/>')
    b.append(f'<rect x="1500" y="140" width="220" height="80" rx="14" fill="{MUTED}"/>' + text(1610, 194, "12:40", 44, LIGHT, weight=900))
    return svg_doc("".join(b))


def old_photo() -> str:
    """The photo: the two of them, laughing in that tiny kitchen."""
    b = ['<rect width="1920" height="1080" fill="url(#wall_day)"/>']
    b.append('<rect x="560" y="60" width="800" height="960" rx="80" fill="#14161a"/><rect x="580" y="80" width="760" height="920" rx="64" fill="#f6f1ea"/>')
    b.append(kitchen_photo(640, 200, 640, 520))
    b.append(text(960, 820, "3 years ago", 40, "#8a6d58", weight=800))
    for hx in (550, 1370):
        b.append(f'<ellipse cx="{hx}" cy="1060" rx="110" ry="150" fill="{MAYA["skin"]}"/>')
    return svg_doc("".join(b))


def maya_hesitates() -> str:
    b = [room(night=False, window_x=300, lamp=False)]
    b.append(up(MAYA, 900, 720, 1.0, "sad") + held_phone(900, 830, 1.0))
    b.append(desk(400, 820, 1200))
    b.append(thought_bubble(1380, 300, "She probably doesn't even think about me anymore.", w=600, tail_to=(1000, 540)))
    return svg_doc("".join(b))


def two_sides() -> str:
    """Split screen: same memory, same hesitation."""
    clips = ('<defs><clipPath id="L"><rect width="960" height="1080"/></clipPath>'
             '<clipPath id="R"><rect x="960" width="960" height="1080"/></clipPath></defs>')
    L = ('<g clip-path="url(#L)">' + room(night=True, window_x=560, lamp=True)
         + up(CLAIRE, 480, 740, 0.95, "sad") + held_phone(480, 850, 0.95) + '</g>')
    R = ('<g clip-path="url(#R)"><g transform="translate(960 0)">' + room(night=False, window_x=500, lamp=False) + '</g>'
         + up(MAYA, 1440, 740, 0.95, "sad") + held_phone(1440, 850, 0.95) + '</g>')
    b = [clips, L, R, f'<rect x="954" width="12" height="1080" fill="{LIGHT}"/>']
    b.append(thought_bubble(480, 220, "It would mean more to me than to her.", w=560))
    b.append(thought_bubble(1440, 220, "It would mean more to me than to her.", w=560))
    return svg_doc("".join(b))


def paper() -> str:
    """The research: title card."""
    b = ['<rect width="1920" height="1080" fill="#e9e4dc"/><rect y="860" width="1920" height="220" fill="#cfc6b8"/>']
    b.append(card(460, 140, 1000, 720))
    b.append(text(960, 290, "The Surprise of Reaching Out", 62, INK, weight=900))
    b.append(text(960, 360, "Appreciated More Than We Think", 44, "#5a4f55", weight=800))
    b.append(f'<rect x="660" y="410" width="600" height="6" rx="3" fill="{EMBER}"/>')
    b.append(text(960, 490, "Liu, Rim, Min & Min (2023)", 42, INK))
    b.append(text(960, 550, "Journal of Personality and Social Psychology", 34, MUTED))
    for k, (big, small) in enumerate([("13", "preregistered studies"), ("~6,000", "people")]):
        x = 760 + k * 400
        b.append(text(x, 690, big, 80, EMBER, weight=900) + text(x, 750, small, 32, "#5a4f55"))
    return svg_doc("".join(b))


def small_sign() -> str:
    """What counts as reaching out: just a small sign."""
    b = ['<rect width="1920" height="1080" fill="#efe6da"/>']
    b.append(text(960, 140, "Reaching out = a small sign: “I’m thinking of you.”", 54, INK, weight=900))
    b.append(card(200, 230, 700, 620))
    b.append(f'<rect x="300" y="360" width="500" height="110" rx="55" fill="{EMBER}"/>' + text(550, 430, "Hi, I hope you're well.", 40, "#ffffff"))
    b.append(text(550, 700, "a short message", 46, INK, weight=900))
    b.append(card(1020, 230, 700, 620))
    b.append(f'<rect x="1230" y="350" width="280" height="200" rx="14" fill="#e0a37a"/><rect x="1355" y="350" width="30" height="200" fill="{EMBER}"/>'
             f'<rect x="1230" y="430" width="280" height="30" fill="{EMBER}"/>')
    b.append(text(1370, 700, "or a small gift", 46, INK, weight=900))
    b.append(text(960, 960, "No apology. No compliment. No favor needed.", 40, "#5a4f55"))
    return svg_doc("".join(b))


def note_study() -> str:
    """Field study: a student writes a note to a fellow student; researchers deliver it."""
    b = ['<rect width="1920" height="1080" fill="#e9e4dc"/>']
    b.append(up(STUDENT_A, 420, 720, 0.95, "calm"))
    b.append(desk(140, 820, 580) + '<rect x="330" y="760" width="200" height="60" rx="6" fill="#ffffff" transform="rotate(-6 430 790)"/>')
    b.append('<path d="M760,520 Q960,380 1160,520" stroke="#a39686" stroke-width="8" stroke-dasharray="20 18" fill="none"/>'
             '<path d="M1150,490 l30,40 l-48,6 z" fill="#a39686"/>')
    b.append('<rect x="880" y="380" width="160" height="110" rx="10" fill="#f6f1ea" stroke="#8a6d58" stroke-width="5"/>'
             '<path d="M880,380 l80,60 l80,-60" stroke="#8a6d58" stroke-width="5" fill="none"/>')
    b.append(up(STUDENT_B, 1500, 720, 0.95, "smile"))
    b.append(text(420, 330, "writes: “Just checking in!”", 38, INK) + text(1500, 330, "a friend from class", 38, INK))
    b.append(text(960, 160, "One study: real notes to real classmates", 52, INK, weight=900))
    return svg_doc("".join(b))


def gap() -> str:
    """Predicted vs. actual appreciation (schematic)."""
    b = ['<rect width="1920" height="1080" fill="#1d222c"/>']
    b.append(text(960, 140, "How much will they appreciate it?", 60, LIGHT, weight=900))
    b.append(f'<rect x="300" y="820" width="1320" height="8" fill="#5a4f55"/>')
    b.append(f'<rect x="560" y="440" width="260" height="380" rx="16" fill="#8a7e74"/>' + text(690, 890, "sender's guess", 40, LIGHT))
    b.append(f'<rect x="1100" y="300" width="260" height="520" rx="16" fill="{EMBER}"/>' + text(1230, 890, "how it felt", 40, LIGHT))
    b.append(f'<path d="M830,440 L1090,440 M830,300 L1090,300" stroke="#d9cfc2" stroke-width="4" stroke-dasharray="12 10"/>')
    b.append(text(960, 1000, "The direction of the pattern, not real data", 30, "#a39686", weight=700))
    return svg_doc("".join(b))


def gifts() -> str:
    b = ['<rect width="1920" height="1080" fill="#efe6da"/><rect y="760" width="1920" height="320" fill="#cfc6b8"/>']
    b.append(text(960, 170, "Brief messages and small gifts", 60, INK, weight=900))
    b.append(gift_icons(960, 620, 1.6))
    return svg_doc("".join(b))


def above_middle() -> str:
    """Almost everyone rated appreciation above the middle of the scale (schematic)."""
    b = ['<rect width="1920" height="1080" fill="#e9e4dc"/>']
    b.append(text(960, 150, "We know it's nice. We don't know how nice.", 58, INK, weight=900))
    b.append(f'<rect x="300" y="560" width="1320" height="18" rx="9" fill="#cfc6b8"/><rect x="960" y="560" width="660" height="18" rx="9" fill="#e0a37a"/>')
    b.append(f'<rect x="954" y="520" width="12" height="100" fill="{INK}"/>' + text(960, 680, "middle", 34, "#5a4f55"))
    b.append(text(300, 680, "not at all", 34, "#5a4f55", anchor="start") + text(1620, 680, "a great extent", 34, "#5a4f55", anchor="end"))
    b.append(up(CLAIRE, 1230, 480, 0.45, "smile") + text(1230, 290, "guess", 34, INK))
    b.append(up(MAYA, 1450, 480, 0.45, "laugh") + text(1450, 290, "actual", 34, INK))
    b.append(text(960, 900, "The direction of the pattern, not real data", 30, "#a39686", weight=700))
    return svg_doc("".join(b))


def sender_vs_receiver() -> str:
    """Sender worries about the words; receiver feels the surprise."""
    clips = ('<defs><clipPath id="L"><rect width="960" height="1080"/></clipPath>'
             '<clipPath id="R"><rect x="960" width="960" height="1080"/></clipPath></defs>')
    L = '<g clip-path="url(#L)"><rect width="960" height="1080" fill="#2a2f3a"/>' + up(CLAIRE, 480, 760, 0.95, "sad") + held_phone(480, 870, 0.95) + '</g>'
    R = ('<g clip-path="url(#R)"><rect x="960" width="960" height="1080" fill="url(#wall_day)"/>'
         '<circle cx="1440" cy="600" r="380" fill="url(#glow)" opacity="0.55"/>' + up(MAYA, 1440, 760, 0.95, "laugh") + held_phone(1440, 870, 0.95) + '</g>')
    b = [clips, L, R, f'<rect x="954" width="12" height="1080" fill="{LIGHT}"/>']
    b.append(thought_bubble(250, 200, "Too short?", w=360) + thought_bubble(700, 320, "Awkward?", w=340) + thought_bubble(300, 460, "Weird timing?", w=380))
    b.append(thought_bubble(1440, 230, "Someone thought of me!", w=560))
    b.append(f'<rect x="0" y="990" width="1920" height="90" fill="{INK}" opacity="0.85"/>' + text(480, 1050, "sending: the words", 38, LIGHT) + text(1440, 1050, "receiving: the surprise", 38, LIGHT))
    return svg_doc("".join(b))


def expected() -> str:
    """When the check-in is expected (a program), the gap disappears."""
    b = ['<rect width="1920" height="1080" fill="#e9e4dc"/>']
    b.append(text(960, 140, "When the check-in was expected…", 60, INK, weight=900))
    b.append(card(260, 230, 600, 640))
    b.append(f'<rect x="260" y="230" width="600" height="110" rx="26" fill="{EMBER}"/>' + text(560, 305, "CHECK-IN PROGRAM", 40, "#ffffff", weight=900))
    for r in range(4):
        for c in range(5):
            x, y = 300 + c * 110, 380 + r * 110
            b.append(f'<rect x="{x}" y="{y}" width="90" height="90" rx="12" fill="#efe6da"/>')
    b.append(f'<path d="M420,620 l25,30 l50,-60" stroke="{EMBER}" stroke-width="12" fill="none" stroke-linecap="round"/>')
    b.append(f'<rect x="1060" y="440" width="220" height="380" rx="16" fill="#8a7e74"/><rect x="1380" y="450" width="220" height="370" rx="16" fill="#e0a37a"/>')
    b.append(f'<rect x="1000" y="820" width="660" height="8" fill="#5a4f55"/>')
    b.append(text(1170, 890, "guess", 38, INK) + text(1490, 890, "actual", 38, INK))
    b.append(text(1330, 360, "about the same", 46, INK, weight=900))
    b.append(text(960, 1010, "The direction of the pattern, not real data", 30, "#a39686", weight=700))
    return svg_doc("".join(b))


def weak_ties() -> str:
    """Bigger gap when people aren't close anymore."""
    b = ['<rect width="1920" height="1080" fill="#efe6da"/><rect y="900" width="1920" height="180" fill="#cfc6b8"/>']
    b.append(text(960, 130, "Not close anymore → bigger surprise", 58, INK, weight=900))
    b.append(figure(300, 930, 0.6, CLAIRE, face="calm", arms="down") + figure(1620, 930, 0.6, MAYA, face="calm", arms="down"))
    b.append(f'<path d="M420,560 L1500,560" stroke="#a39686" stroke-width="6" stroke-dasharray="4 22" stroke-linecap="round"/>')
    b.append('<rect x="890" y="470" width="140" height="100" rx="10" fill="#f6f1ea" stroke="#8a6d58" stroke-width="5"/>'
             '<path d="M890,470 l70,50 l70,-50" stroke="#8a6d58" stroke-width="5" fill="none"/>')
    for k, r in enumerate((90, 150, 210)):
        b.append(f'<circle cx="1620" cy="560" r="{r + 60}" fill="none" stroke="{EMBER}" stroke-width="6" opacity="{0.6 - k * 0.18}"/>')
    return svg_doc("".join(b))


def limits() -> str:
    b = ['<rect width="1920" height="1080" fill="#1d222c"/>']
    b.append(text(960, 140, "What this research can't tell us", 58, LIGHT, weight=900))
    items = [("United States", "+ one UK study"), ("Often imagined", "not real messages"), ("Averages", "not every person"),
             ("Good past only", "not after a fight")]
    for k, (a, c) in enumerate(items):
        x = 300 + k * 440
        b.append(f'<rect x="{x - 180}" y="300" width="360" height="400" rx="26" fill="#2a2f3a" stroke="#5a4f55" stroke-width="4"/>')
        b.append(text(x, 470, a, 40, LIGHT, weight=900) + text(x, 530, c, 32, "#d9cfc2"))
    b.append(text(960, 860, "Closeness over time: not measured", 38, "#d9cfc2"))
    return svg_doc("".join(b))


def knowing_doing() -> str:
    """Knowing isn't the same as doing: make the doing smaller."""
    b = ['<rect width="1920" height="1080" fill="#e9e4dc"/>']
    b.append(f'<circle cx="560" cy="460" r="170" fill="#f6e3a8"/><rect x="500" y="620" width="120" height="90" rx="14" fill="#a39686"/>'
             f'<path d="M520,470 q40,-60 80,0 q40,-60 80,0" stroke="{MUTED}" stroke-width="10" fill="none" transform="translate(-40 0)"/>')
    b.append(text(560, 820, "knowing", 54, INK, weight=900))
    b.append(text(960, 500, "≠", 140, "#a39686", weight=900))
    b.append(f'<rect x="1220" y="300" width="300" height="420" rx="40" fill="#14161a"/><rect x="1236" y="316" width="268" height="388" rx="30" fill="#f6f1ea"/>'
             f'<circle cx="1440" cy="620" r="44" fill="{EMBER}"/><path d="M1420,620 l40,0 m-16,-16 l16,16 l-16,16" stroke="#fff" stroke-width="8" fill="none"/>'
             f'<ellipse cx="1500" cy="700" rx="60" ry="80" fill="{CLAIRE["skin"]}"/>')
    b.append(text(1370, 820, "doing", 54, INK, weight=900))
    return svg_doc("".join(b))


def waiting() -> str:
    """Both waiting for the right moment."""
    clips = ('<defs><clipPath id="L"><rect width="960" height="1080"/></clipPath>'
             '<clipPath id="R"><rect x="960" width="960" height="1080"/></clipPath></defs>')
    L = '<g clip-path="url(#L)">' + room(night=True, window_x=560, lamp=True) + up(CLAIRE, 480, 760, 0.95, "calm") + '</g>'
    R = ('<g clip-path="url(#R)"><g transform="translate(960 0)">' + room(night=True, window_x=500, lamp=True) + '</g>'
         + up(MAYA, 1440, 760, 0.95, "calm") + '</g>')
    b = [clips, L, R, f'<rect x="954" width="12" height="1080" fill="{LIGHT}"/>']
    for cx in (480, 1440):
        b.append(f'<circle cx="{cx}" cy="250" r="90" fill="#f6f1ea" stroke="{INK}" stroke-width="8"/>'
                 f'<path d="M{cx},250 L{cx},190 M{cx},250 L{cx + 40},270" stroke="{INK}" stroke-width="8" stroke-linecap="round"/>')
    b.append(f'<rect x="0" y="990" width="1920" height="90" fill="{INK}" opacity="0.85"/>'); b.append(text(960, 1050, "waiting for the right moment", 40, LIGHT, weight=900))
    return svg_doc("".join(b))


def still_matter() -> str:
    """A message after a long silence reads as: you still matter to me."""
    b = ['<rect width="1920" height="1080" fill="url(#wall_day)"/><circle cx="960" cy="500" r="440" fill="url(#glow)" opacity="0.35"/>']
    b.append(f'<rect x="700" y="160" width="520" height="780" rx="60" fill="#14161a"/><rect x="718" y="178" width="484" height="744" rx="46" fill="#f6f1ea"/>')
    b.append(f'<rect x="760" y="420" width="400" height="120" rx="40" fill="#e3dbd0"/>' + text(960, 495, "Thought of you today :)", 34, INK))
    b.append(heart(960, 660, 1.2))
    return svg_doc("".join(b))


def tiny() -> str:
    return svg_doc(phone_closeup("Maya", [("out", "This song came on and I thought of you")], skin=CLAIRE["skin"], sleeve=CLAIRE["shirt"]))


def use_moment() -> str:
    """Something reminds you of someone: write while you're still smiling."""
    b = [room(night=False, window_x=1450, lamp=False)]
    b.append(f'<rect x="300" y="360" width="300" height="360" rx="10" fill="#8a6d58"/><rect x="320" y="380" width="260" height="320" fill="#f6f1ea"/>')
    b.append(kitchen_photo(345, 410, 210, 180))
    b.append(up(CLAIRE, 1000, 760, 1.0, "laugh") + held_phone(1000, 870, 1.0))
    b.append(speech_bubble(1120, 300, "Write it now."))
    return svg_doc("".join(b))


def no_rush() -> str:
    """No instant reply doesn't mean they didn't care."""
    b = ['<rect width="1920" height="1080" fill="#e9e4dc"/>']
    b.append(f'<rect x="300" y="200" width="460" height="700" rx="56" fill="#14161a"/><rect x="316" y="216" width="428" height="668" rx="44" fill="#f6f1ea"/>'
             f'<rect x="420" y="420" width="300" height="90" rx="36" fill="{EMBER}"/>' + text(570, 478, "Miss you!", 36, "#fff")
             + text(700, 545, "Delivered", 24, "#a39686", anchor="end"))
    b.append(f'<circle cx="960" cy="550" r="110" fill="#f6f1ea" stroke="{INK}" stroke-width="8"/>'
             f'<path d="M960,550 L960,480 M960,550 L1010,575" stroke="{INK}" stroke-width="8" stroke-linecap="round"/>')
    b.append(f'<rect x="1160" y="200" width="460" height="700" rx="56" fill="#14161a"/><rect x="1176" y="216" width="428" height="668" rx="44" fill="#f6f1ea"/>'
             f'<rect x="1220" y="420" width="340" height="90" rx="36" fill="#e3dbd0"/>' + text(1390, 478, "Sorry, crazy week!!", 32, INK)
             + f'<rect x="1220" y="530" width="300" height="90" rx="36" fill="#e3dbd0"/>' + text(1370, 588, "This made my day", 32, INK))
    b.append(text(960, 1000, "A slow reply isn't a no.", 48, INK, weight=900))
    return svg_doc("".join(b))


def parking() -> str:
    """In the parking lot: Claire takes her phone out again."""
    b = ['<rect width="1920" height="1080" fill="#a9c3d6"/><rect y="640" width="1920" height="440" fill="#8a8f99"/>']
    for x in (120, 520, 1300, 1700):
        b.append(f'<rect x="{x}" y="700" width="12" height="120" fill="#f2e6d8"/>')
    b.append('<rect x="200" y="380" width="1520" height="260" fill="#e9e4dc"/><rect x="200" y="360" width="1520" height="40" fill="#c0503a"/>')
    b.append('<path d="M140,1080 L140,560 Q170,380 400,350 L1520,350 Q1750,380 1780,560 L1780,1080 Z" fill="#c9736b" opacity="0.0"/>')
    b.append('<path d="M0,1080 L0,820 Q200,700 960,700 Q1720,700 1920,820 L1920,1080 Z" fill="#3b4a63"/>')   # dashboard
    b.append(up(CLAIRE, 960, 820, 1.0, "calm") + held_phone(960, 930, 1.0))
    b.append('<path d="M0,0 L1920,0 L1920,120 Q960,60 0,120 Z" fill="#2a2f3a"/>')
    b.append('<rect x="0" y="0" width="90" height="1080" fill="#2a2f3a"/><rect x="1830" y="0" width="90" height="1080" fill="#2a2f3a"/>')
    return svg_doc("".join(b))


def sent() -> str:
    return svg_doc(phone_closeup("Maya", [("in", "Happy birthday!! Miss you"),
                                          ("out", "Our song just came on in the grocery store. I laughed out loud next to the oatmeal. I miss you.")],
                                 skin=CLAIRE["skin"], sleeve=CLAIRE["shirt"]))


def reply() -> str:
    return svg_doc(phone_closeup("Maya", [("out", "...I laughed out loud next to the oatmeal. I miss you."),
                                          ("in", "Claire! Oh my gosh. I was literally looking at our old photos this week. I miss you too. Call me this weekend?")],
                                 skin=CLAIRE["skin"], sleeve=CLAIRE["shirt"]))


def ending() -> str:
    """Ending: to them, it feels like being remembered."""
    b = ['<rect width="1920" height="1080" fill="url(#wall_day)"/>', '<circle cx="960" cy="420" r="560" fill="url(#glow)" opacity="0.25"/>']
    b.append(figure(760, 960, 0.8, CLAIRE, face="laugh", arms="down") + figure(1160, 960, 0.8, MAYA, face="laugh", arms="down"))
    b.append(heart(960, 300))
    b.append('<rect y="960" width="1920" height="120" fill="#4a372b"/>')
    return svg_doc("".join(b))


SCENES = {"grocery": grocery, "draft": draft, "deleting": deleting, "drift": drift, "maya_would_love": maya_would_love,
          "doubts": doubts, "your_people": your_people, "question": question, "maya_lunch": maya_lunch, "old_photo": old_photo,
          "maya_hesitates": maya_hesitates, "two_sides": two_sides, "paper": paper, "small_sign": small_sign,
          "note_study": note_study, "gap": gap, "gifts": gifts, "above_middle": above_middle,
          "sender_vs_receiver": sender_vs_receiver, "expected": expected, "weak_ties": weak_ties, "limits": limits,
          "knowing_doing": knowing_doing, "waiting": waiting, "still_matter": still_matter, "tiny": tiny,
          "use_moment": use_moment, "no_rush": no_rush, "parking": parking, "sent": sent, "reply": reply, "ending": ending}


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
    render_all(root / "data" / "projects" / "why-we-dont-reach-out" / "visuals" / "illustrations", sys.argv[1:] or None)
