"""Illustrations for 'The Psychology of People Who Never Ask for Help' (16:9).

Original artwork for The Human Side, drawn with modules/illustration_kit.py.
Run:  python stories/people_who_never_ask_for_help.py   -> PNGs in the project's visuals/illustrations/
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.illustration_kit import (EMBER, Person, _person, box, couch, figure, hands, phone_closeup,  # noqa: E402
                                      render_svg, room, speech_bubble, svg_doc, thought_bubble)

NORA = dict(shirt=EMBER, skin="#e9b48f", hair="#4a2c1c", hair_style="bun", pants="#3b4a63", shoes="#2a2420")
THEO = dict(shirt="#8aa37b", skin="#c68a5e", hair="#1f1611", hair_style="short", pants="#5a4a40", shoes="#2a2420")
FRIEND = dict(shirt="#d9a441", skin="#f1c9a5", hair="#6b4a2b", hair_style="long", pants="#3a3f4f", shoes="#2a2420")
COWORKER = dict(shirt="#5f8f8b", skin="#8d5a3b", hair="#1c1410", hair_style="curly", pants="#2f3444", shoes="#2a2420")
MOM = dict(shirt="#c9736b", skin="#e0ac86", hair="#9a9089", hair_style="short", pants="#4a3f45", shoes="#2a2420")
STRANGER = dict(shirt="#5f8f8b", skin="#c68a5e", hair="#2b1d16", hair_style="curly", pants="#3b4a63", shoes="#2a2420")
VISITOR = dict(shirt="#d9a441", skin="#f0c4a0", hair="#3b2418", hair_style="long", pants="#5a4a40", shoes="#2a2420")


def stairs() -> str:
    b = ['<rect width="1920" height="1080" fill="url(#wall_day)"/>']
    steps = 9
    for i in range(steps):  # staircase rising to the right
        x, y = 300 + i * 150, 1000 - i * 90
        b.append(f'<rect x="{x}" y="{y}" width="{1920 - x}" height="{1080 - y}" fill="{"#6b5240" if i % 2 else "#73594a"}"/>')
        b.append(f'<rect x="{x}" y="{y}" width="{1920 - x}" height="10" fill="#8a6d58"/>')
    b.append('<path d="M330,700 L1700,-110" stroke="#3a2f28" stroke-width="14"/>')  # railing
    for i in range(0, steps, 2):
        b.append(f'<line x1="{360 + i * 150}" y1="{1000 - i * 90}" x2="{360 + i * 150}" y2="{690 - i * 90 + 15}" stroke="#3a2f28" stroke-width="8"/>')
    b.append('<rect y="1000" width="1920" height="80" fill="#4a372b"/>')
    b += [box(60, 1000, 220, 170), box(90, 830, 180, 140), box(250, 1000, 160, 120)]  # boxes waiting at the bottom
    gx, gy, s = 900, 1000 - 4 * 90, 0.62  # Nora on the 5th step, whole figure in frame
    b.append(figure(gx, gy, s, NORA, face="calm", arms="carry"))
    b.append(box(gx - 110, gy - 760 * s + 360 * s, 220, 170))
    b.append(hands(gx, gy - 760 * s + 230 * s, s, NORA["skin"], spread=165))
    b.append(f'<path d="M{gx + 70},{gy - 590} q10,18 0,26 q-10,-8 0,-26" fill="#a9c3d6"/>')  # a drop of sweat
    return svg_doc("".join(b))


def phone_offer() -> str:
    return svg_doc(phone_closeup("Theo", [("in", "Let me know if you need anything!")]))


def helper() -> str:
    b = [room(night=False, window_x=1450)]
    b.append(figure(960, 900, 0.85, NORA, face="smile", arms="carry"))
    b.append(f'<circle cx="960" cy="{900 - 760 * 0.85 + 170 * 0.85}" r="46" fill="none" stroke="#c9b49c" stroke-width="26"/>')  # tape roll
    b.append(hands(960, 900 - 760 * 0.85 + 170 * 0.85, 0.85, NORA["skin"], spread=70))
    b.append(figure(420, 900, 0.75, FRIEND, face="smile", arms="carry") + box(420 - 115, 900 - 760 * 0.75 + 320 * 0.75, 230, 180)
             + hands(420, 900 - 760 * 0.75 + 0.75 * 190, 0.75, FRIEND["skin"], spread=150))
    b.append(figure(1500, 900, 0.75, COWORKER, face="calm", arms="down"))
    b.append(figure(1230, 900, 0.7, MOM, face="smile", arms="down"))
    b.append(speech_bubble(230, 200, "Can you help me move?"))
    b.append(speech_bubble(1440, 90, "Can you stay late?", tail="down-left"))
    b.append(speech_bubble(1020, 230, "Call me back?", tail="down-right"))
    return svg_doc("".join(b))


def thoughts() -> str:
    b = [room(night=True, window_x=1480)]
    b.append(figure(960, 1000, 0.68, NORA, face="calm", arms="down"))
    hy = 1000 - 760 * 0.68 - 120
    b.append(thought_bubble(420, 330, "Everyone's busy.", w=440, tail_to=(880, hy)))
    b.append(thought_bubble(960, 160, "I don't want to be a burden.", w=560, tail_to=(960, hy - 30)))
    b.append(thought_bubble(1500, 330, "It's faster if I just do it myself.", w=540, tail_to=(1040, hy)))
    return svg_doc("".join(b))


def night_boxes() -> str:
    b = [room(night=True, window_x=1420, lamp=False)]
    b.append('<circle cx="960" cy="420" r="520" fill="url(#glow)" opacity="0.25"/>')
    for x, y, w, h in [(120, 860, 260, 200), (140, 660, 220, 170), (1560, 860, 260, 210), (1300, 860, 220, 160),
                       (1580, 650, 200, 160), (520, 860, 200, 150)]:
        b.append(box(x, y, w, h))
    b.append(figure(960, 900, 0.85, NORA, face="sad", pose="sit_floor", arms="low"))
    b.append(hands(960, 900 - 430 * 0.85 + 0.85 * 330, 0.85, NORA["skin"], spread=110))
    # open pizza box on the floor
    b.append('<rect x="1120" y="860" width="230" height="40" fill="#c9925e"/><path d="M1120,860 L1350,860 L1330,700 L1140,700 Z" fill="#d8a46e"/>'
             '<path d="M1150,880 L1235,870 L1190,895 Z" fill="#e8b85e"/><circle cx="1180" cy="882" r="6" fill="#c0503a"/>')
    return svg_doc("".join(b))


def typing() -> str:
    return svg_doc(phone_closeup("Theo", [("in", "Let me know if you need anything!")], typing="Hey, could you",
                                 deleted="No worries if not, but", night=True))


def couch_stuck() -> str:
    """Couch tipped up and jammed diagonally in the front doorway; Nora sits on its low arm, laughing."""
    b = [room(night=False, window_x=1500, lamp=False)]
    b.append('<rect x="780" y="150" width="380" height="720" fill="#2a2f3a"/>')               # open doorway
    # couch: low-left end on the floor, high-right end jammed into the doorway (rotation about its center)
    b.append(couch(360, 803, w=820, angle=-32))
    b.append('<rect x="740" y="120" width="44" height="750" fill="#e8dccb"/>'                 # frame drawn over it
             '<rect x="1156" y="120" width="44" height="750" fill="#e8dccb"/>'
             '<rect x="740" y="110" width="460" height="44" fill="#e8dccb"/>')
    s = 0.62
    b.append(figure(478, 560, s, NORA, face="laugh", pose="sit", arms="low"))               # sitting on the low arm
    b.append(hands(478, 560 + 330 * s, s, NORA["skin"], spread=110))
    b.append('<rect x="400" y="760" width="64" height="140" rx="30" fill="#3b4a63"/><rect x="492" y="760" width="64" height="140" rx="30" fill="#3b4a63"/>'
             '<ellipse cx="440" cy="900" rx="44" ry="18" fill="#2a2420"/><ellipse cx="532" cy="900" rx="44" ry="18" fill="#2a2420"/>')
    return svg_doc("".join(b))


def reply() -> str:
    return svg_doc(phone_closeup("Theo", [("in", "Let me know if you need anything!"),
                                          ("out", "Any chance you could help me move one couch? Totally fine if not."),
                                          ("in", "On my way. Bringing coffee.")]))


def carrying() -> str:
    b = [room(night=False, window_x=820, lamp=True)]
    s = 0.8
    hand_y = 900 - 760 * s + 330 * s
    b.append(figure(430, 900, s, NORA, face="laugh", arms="low"))
    b.append(figure(1490, 900, s, THEO, face="laugh", arms="low"))
    b.append(couch(530, hand_y + 70, w=860))
    b.append(hands(430, hand_y, s, NORA["skin"], spread=125) + hands(1490, hand_y, s, THEO["skin"], spread=125))
    b.append('<rect x="1180" y="770" width="70" height="90" rx="10" fill="#f2e6d8"/><rect x="1180" y="770" width="70" height="20" fill="#8a6d58"/>')  # coffee cups
    return svg_doc("".join(b))


def garden() -> str:
    b = ['<rect width="1920" height="1080" fill="url(#sky)"/>',
         '<rect y="760" width="1920" height="320" fill="#9fb58a"/><path d="M0,1080 C600,860 1300,860 1920,1080 Z" fill="#e8dcc4"/>']
    for x, r, c in [(180, 170, "#7f9a6f"), (420, 120, "#8aa37b"), (1560, 190, "#7f9a6f"), (1800, 140, "#8aa37b")]:
        b.append(f'<rect x="{x - 18}" y="560" width="36" height="220" fill="#6b5240"/><circle cx="{x}" cy="{560 - r * 0.4}" r="{r}" fill="{c}"/>')
    for x in range(560, 1400, 90):
        b.append(f'<circle cx="{x}" cy="{770 + (x % 3) * 6}" r="16" fill="#e9a37e"/><circle cx="{x + 30}" cy="{780}" r="12" fill="#f2d27a"/>')
    s = 0.82
    b.append(figure(1230, 1000, s, VISITOR, face="smile", arms="down"))
    b.append(figure(640, 1000, s, STRANGER, face="laugh", arms="carry"))
    cy = 1000 - 760 * s + 170 * s
    b.append(f'<rect x="{640 - 70}" y="{cy - 60}" width="140" height="110" rx="16" fill="#f2e6d8"/>'
             f'<circle cx="640" cy="{cy}" r="34" fill="#2a2420"/><circle cx="640" cy="{cy}" r="18" fill="#5b6b8c"/>'
             f'<rect x="{640 + 30}" y="{cy - 50}" width="24" height="14" fill="#d9a441"/>')
    b.append(hands(640, cy + 10, s, STRANGER["skin"], spread=90))
    b.append(f'<path d="M760,{cy - 120} l20,-40 M790,{cy - 95} l40,-20 M770,{cy - 70} l45,0" stroke="#f2a65a" stroke-width="8" stroke-linecap="round"/>')
    return svg_doc("".join(b))


def chart() -> str:
    """Data from Zhao & Epley (2022), Experiment 3 (botanical garden): inconvenience 3.21 vs 0.51 (0–10);
    74% of requesters vs 2% of helpers attributed helping (partly) to pressure to comply."""
    t = lambda x, y, s, size=40, w=800, anchor="middle", col="#f2e6d8": (  # noqa: E731
        f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Nunito" font-weight="{w}" font-size="{size}" fill="{col}">{s}</text>')
    b = ['<rect width="1920" height="1080" fill="#1d222c"/>',
         t(960, 120, "When people asked a stranger to take their photo", 52, 900),
         t(960, 180, "Zhao &amp; Epley (2022), botanical-garden experiment", 30, 700, col="#a39686")]
    base = 880
    panels = [(520, "How inconvenienced will they feel?", "(0–10 scale)", [("What askers guessed", 3.21, "about 3"), ("What helpers said", 0.51, "less than 1")], 10),
              (1400, "Helped because of pressure?", "(at least partly)", [("What askers believed", 74, "74%"), ("What helpers said", 2, "2%")], 100)]
    for cx, title, sub, bars, vmax in panels:
        b += [t(cx, 300, title, 40, 800), t(cx, 348, sub, 28, 700, col="#a39686")]
        for k, (label, v, txt) in enumerate(bars):
            bx = cx - 190 + k * 220
            h = 440 * v / vmax
            col = "#7d8799" if k == 0 else EMBER
            b.append(f'<rect x="{bx}" y="{base - h}" width="160" height="{max(h, 4)}" rx="10" fill="{col}"/>')
            b.append(t(bx + 80, base - h - 22, txt, 44, 900))
            for i, line in enumerate(label.split(" ", 2)[:1] + [" ".join(label.split(" ")[1:])]):
                b.append(t(bx + 80, base + 50 + i * 38, line, 30, 700, col="#d9cfc2"))
        b.append(f'<rect x="{cx - 230}" y="{base}" width="460" height="4" fill="#5a4f55"/>')
    return svg_doc("".join(b))


def small_ask() -> str:
    return svg_doc(phone_closeup("Theo", [("out", "Could you help me carry one couch on Saturday? Totally fine if not."),
                                          ("in", "Of course! What time?")]))


def together() -> str:
    b = [room(night=True, window_x=1420)]
    for x, y, w, h in [(90, 960, 240, 190), (1600, 960, 240, 200), (1650, 760, 180, 150)]:
        b.append(box(x, y, w, h))
    b.append('<rect x="520" y="600" width="880" height="190" rx="56" fill="#46546f"/>')       # couch back
    s = 0.95
    b.append(_person(Person(800, 690, s, NORA["shirt"], NORA["skin"], NORA["hair"], NORA["hair_style"], "laugh")))
    b.append(_person(Person(1120, 680, s, THEO["shirt"], THEO["skin"], THEO["hair"], THEO["hair_style"], "laugh")))
    b.append('<rect x="560" y="820" width="800" height="100" rx="30" fill="#5b6b8c"/>'           # seat
             '<rect x="480" y="760" width="110" height="200" rx="44" fill="#5b6b8c"/>'           # arms
             '<rect x="1330" y="760" width="110" height="200" rx="44" fill="#5b6b8c"/>'
             '<rect x="520" y="900" width="880" height="60" rx="18" fill="#46546f"/>')
    b.append(hands(1120, 850, s, THEO["skin"], spread=60))
    b.append('<path d="M1065,840 L1175,840 L1120,780 Z" fill="#e8b85e"/><circle cx="1110" cy="825" r="7" fill="#c0503a"/>')  # pizza slice
    b.append('<rect x="860" y="990" width="200" height="34" fill="#c9925e"/><rect x="840" y="1024" width="240" height="20" fill="#a8743f"/>')
    return svg_doc("".join(b))


def fine() -> str:
    """'From the outside, Nora looks fine.' She smiles; behind her, a leaning tower of boxes she carries alone."""
    b = [room(night=True, window_x=1440, lamp=False), '<circle cx="960" cy="520" r="600" fill="url(#glow)" opacity="0.18"/>']
    for k in range(7):  # leaning stack behind her
        b.append(box(760 + k * 14, 980 - k * 128, 260 - k * 6, 128, label=k % 2 == 0))
    b.append(figure(960, 1000, 0.72, NORA, face="smile", arms="down"))
    b.append(figure(380, 1000, 0.66, FRIEND, face="smile", arms="wave"))
    b.append(figure(1540, 1000, 0.66, COWORKER, face="smile", arms="down"))
    return svg_doc("".join(b))


def door() -> str:
    """Theo at the open front door with two coffees; Nora lets him in."""
    b = [room(night=False, window_x=140, lamp=False)]
    b.append('<rect x="980" y="150" width="480" height="720" fill="#f3d9b8"/>'                 # bright hallway
             '<rect x="940" y="120" width="44" height="750" fill="#e8dccb"/><rect x="1456" y="120" width="44" height="750" fill="#e8dccb"/>'
             '<rect x="940" y="110" width="560" height="44" fill="#e8dccb"/>'
             '<path d="M984,154 L1100,200 L1100,900 L984,870 Z" fill="#8a6d58"/>')                # door swung open
    s = 0.74
    b.append(figure(1240, 880, s, THEO, face="laugh", arms="carry"))
    cy = 880 - 760 * s + 170 * s
    for cx in (1150, 1330):
        b.append(f'<rect x="{cx - 34}" y="{cy - 50}" width="68" height="90" rx="10" fill="#f2e6d8"/><rect x="{cx - 34}" y="{cy - 50}" width="68" height="20" fill="#8a6d58"/>')
    b.append(hands(1240, cy + 10, s, THEO["skin"], spread=122))
    b.append(figure(640, 900, 0.76, NORA, face="smile", arms="down"))
    return svg_doc("".join(b))


SCENES = {"fine": fine, "door": door, "stairs": stairs, "phone_offer": phone_offer, "helper": helper, "thoughts": thoughts, "night_boxes": night_boxes,
          "typing": typing, "couch_stuck": couch_stuck, "reply": reply, "carrying": carrying, "garden": garden,
          "chart": chart, "small_ask": small_ask, "together": together}


def render_all(out_dir: Path, only: list[str] | None = None, size: tuple[int, int] = (2208, 1242)) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for name, fn in SCENES.items():
        if only and name not in only:
            continue
        svg = fn()
        (out_dir / f"{name}.svg").write_text(svg, encoding="utf-8")
        paths.append(render_svg(svg, out_dir / f"{name}.png", *size))
    return paths


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    print(render_all(root / "data/projects/people-who-never-ask-for-help/visuals/illustrations", sys.argv[1:] or None))
