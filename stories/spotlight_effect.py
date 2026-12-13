"""Illustrations for 'Nobody Noticed As Much As You Think' (16:9). Original artwork for The Human Side.

Characters: Maya (recurring, from 'Alone at a Full Table'), Dev, Priya, the manager; Sam & Jess cameo (end).
No real people are drawn: the 'singer' on the study T-shirt is a generic cartoon (channel rule).
Run:  python stories/spotlight_effect.py [scene ...]  -> PNGs in the project's visuals/illustrations/
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.illustration_kit import (EMBER, _esc, phone_closeup, render_svg, speech_bubble,  # noqa: E402
                                      svg_doc, thought_bubble)
from stories.why_we_stay_up_late import (INK, LIGHT, MUTED, caption_bar, card, desk, laptop, mug,  # noqa: E402
                                         office, text, up, wall_clock)
from stories.the_liking_gap import JESS, SAM, split_night  # noqa: E402

MAYA = dict(shirt="#a9c3d6", skin="#f0c4a0", hair="#3b2418", hair_style="long", pants="#3b4a63", shoes="#2a2420")
DEV = dict(shirt="#5f8f8b", skin="#8d5a3b", hair="#1c1410", hair_style="short", pants="#2f3444", shoes="#2a2420")
PRIYA = dict(shirt="#d9a441", skin="#c68a5e", hair="#1f1611", hair_style="bun", pants="#4a3f45", shoes="#2a2420")
BOSS = dict(shirt="#7a6fa8", skin="#e3b48c", hair="#6b4a2b", hair_style="curly", pants="#3a3f4f", shoes="#2a2420")
STUDENT = dict(shirt="#f2e6d8", skin="#e0ac86", hair="#3a2a20", hair_style="short", pants="#3b4a63", shoes="#2a2420")
OBS = [dict(shirt=c, skin=k, hair=h, hair_style=st) for c, k, h, st in
       [("#8aa37b", "#f1c9a5", "#6b4a2b", "long"), ("#c9736b", "#8d5a3b", "#1c1410", "curly"),
        ("#5b6b8c", "#e3b48c", "#3b2418", "short"), ("#d9a441", "#c68a5e", "#1f1611", "bun")]]
STAIN = "#7a4a2a"
SRC = "Gilovich, Medvec & Savitsky (2000)"


# ----------------------------------------------------------------------------------- helpers
def stain(x, y, s=1.0, r=1.0) -> str:
    """Coffee stain on a shirt whose shoulder line is at (x, y)."""
    cx, cy = x - 10 * s, y + 150 * s
    return (f'<path d="M{cx - 40 * s * r},{cy} q{10 * s},{-40 * s * r} {45 * s * r},{-34 * s * r} q{40 * s * r},{4 * s} {38 * s * r},{40 * s * r} '
            f'q{-4 * s},{36 * s * r} {-40 * s * r},{34 * s * r} q{-40 * s * r},{2 * s} {-43 * s * r},{-40 * s * r} z" fill="{STAIN}" opacity="0.85"/>'
            f'<circle cx="{cx + 40 * s * r}" cy="{cy + 55 * s * r}" r="{9 * s * r}" fill="{STAIN}" opacity="0.85"/>')


def beam(cx, top, bottom, w_top=120, w_bottom=520, op=0.45, gid="beam") -> str:
    return (f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff2cf" stop-opacity="{op + 0.25}"/>'
            f'<stop offset="1" stop-color="#ffe2b8" stop-opacity="{op}"/></linearGradient></defs>'
            f'<path d="M{cx - w_top / 2},{top} L{cx + w_top / 2},{top} L{cx + w_bottom / 2},{bottom} L{cx - w_bottom / 2},{bottom} Z" fill="url(#{gid})"/>'
            f'<ellipse cx="{cx}" cy="{bottom}" rx="{w_bottom / 2}" ry="{w_bottom / 9}" fill="#fff2cf" opacity="{op}"/>')


def dim(op=0.55) -> str:
    return f'<rect width="1920" height="1080" fill="#0e1015" opacity="{op}"/>'


def meeting_room(slide="New schedule", slide_sub=None) -> str:
    b = [office(), '<rect x="700" y="120" width="560" height="330" rx="10" fill="#f6f1ea" stroke="#9a8b7a" stroke-width="8"/>',
         text(980, 230, slide, 44, INK, weight=900)]
    if slide_sub:
        b.append(text(980, 300, slide_sub, 34, MUTED, weight=800))
    else:
        b += [f'<rect x="780" y="{270 + k * 42}" width="{400 - k * 70}" height="18" rx="9" fill="#c9bfb2"/>' for k in range(3)]
    return "".join(b)


def table(y=820) -> str:
    return (f'<rect x="80" y="{y}" width="1760" height="40" rx="14" fill="#8a6d58"/>'
            f'<rect x="80" y="{y + 40}" width="1760" height="{1080 - y - 40}" fill="#6b5240"/>')


def desk_front(x, y, w) -> str:
    """Desk seen from the front, with a panel that hides the sitter's lower body."""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="30" rx="8" fill="#8a6d58"/>'
            f'<rect x="{x + 20}" y="{y + 30}" width="{w - 40}" height="{1080 - y - 30}" fill="#7a5e49"/>')


def seated(p, x, face, s=0.75, y=700) -> str:
    return up(p, x, y, s, face)


def bars(title, a_label, a_val, b_label, b_val, note=SRC, a_txt=None, b_txt=None) -> str:
    """Two bars to scale (values are percentages from the paper)."""
    b = ['<rect width="1920" height="1080" fill="#1d222c"/>', text(960, 140, title, 52, LIGHT, weight=900)]
    base, scale = 860, 10.5
    for x, lab, v, col, t in [(660, a_label, a_val, "#a39686", a_txt), (1260, b_label, b_val, EMBER, b_txt)]:
        h = v * scale
        b.append(f'<rect x="{x - 130}" y="{base - h}" width="260" height="{h}" rx="16" fill="{col}"/>')
        b.append(text(x, base - h - 30, t or f"{v}%", 64, LIGHT, weight=900))
        b.append(text(x, base + 70, lab, 40, "#f2d9b0", weight=800))
    b.append(f'<rect x="360" y="{base}" width="1200" height="6" fill="#5a4f55"/>')
    b.append(text(960, 1040, note, 28, "#8a8fb0", weight=700))
    return "".join(b)


def generic_tee(x, y, s=1.0, icon="singer", col="#f2e6d8") -> str:
    """A T-shirt with a big cartoon print (no real person)."""
    b = [f'<path d="M{x - 150 * s},{y} L{x - 60 * s},{y - 40 * s} Q{x},{y - 10 * s} {x + 60 * s},{y - 40 * s} L{x + 150 * s},{y} '
         f'L{x + 220 * s},{y + 90 * s} L{x + 150 * s},{y + 140 * s} L{x + 140 * s},{y + 360 * s} L{x - 140 * s},{y + 360 * s} '
         f'L{x - 150 * s},{y + 140 * s} L{x - 220 * s},{y + 90 * s} Z" fill="{col}" stroke="{INK}" stroke-width="{6 * s}"/>']
    cy = y + 170 * s
    if icon == "singer":  # cartoon face with big hair and a microphone
        b.append(f'<circle cx="{x}" cy="{cy - 10 * s}" r="{88 * s}" fill="#c9736b"/><circle cx="{x}" cy="{cy + 10 * s}" r="{58 * s}" fill="#f1c9a5"/>'
                 f'<circle cx="{x - 20 * s}" cy="{cy}" r="{7 * s}" fill="{INK}"/><circle cx="{x + 20 * s}" cy="{cy}" r="{7 * s}" fill="{INK}"/>'
                 f'<ellipse cx="{x}" cy="{cy + 36 * s}" rx="{14 * s}" ry="{10 * s}" fill="{INK}"/>'
                 f'<rect x="{x + 50 * s}" y="{cy + 20 * s}" width="{16 * s}" height="{70 * s}" fill="{INK}"/><circle cx="{x + 58 * s}" cy="{cy + 16 * s}" r="{18 * s}" fill="#5a4f55"/>')
    else:  # star = 'someone they were proud to wear'
        b.append(f'<path d="M{x},{cy - 90 * s} l{26 * s},{58 * s} l{62 * s},{6 * s} l{-47 * s},{42 * s} l{14 * s},{62 * s} '
                 f'l{-55 * s},{-32 * s} l{-55 * s},{32 * s} l{14 * s},{-62 * s} l{-47 * s},{-42 * s} l{62 * s},{-6 * s} z" fill="{EMBER}"/>')
    return "".join(b)


def observers_row(y=700, s=0.62, faces=("calm", "calm", "calm", "calm"), xs=(560, 860, 1160, 1460), ghost_idx=()) -> str:
    out = []
    for i, (p, x, f) in enumerate(zip(OBS, xs, faces)):
        out.append(up(p, x, y, s, f) if i not in ghost_idx else
                   f'<g opacity="0.35">{up(p, x, y, s, f)}</g>')
    return "".join(out)


# ----------------------------------------------------------------------------------- hook
def spill() -> str:
    b = [office(), '<circle cx="960" cy="520" r="420" fill="url(#glow)" opacity="0.25"/>',
         up(MAYA, 960, 620, 1.25, "sad"), stain(960, 620, 1.25, 1.1),
         '<g transform="rotate(-35 1180 520)">' + mug(1180, 560, 1.1, steam=False) + '</g>',
         f'<path d="M1120,520 q-40,40 -120,120" stroke="{STAIN}" stroke-width="18" fill="none" stroke-linecap="round" opacity="0.85"/>',
         text(960, 120, "30 seconds before her presentation", 48, INK, weight=900)]
    return svg_doc("".join(b))


def walk_in() -> str:
    b = [office(), '<rect x="1060" y="380" width="340" height="480" rx="8" fill="#8a6d58"/><rect x="1078" y="398" width="304" height="462" fill="#6b5240"/>'
         '<circle cx="1350" cy="640" r="14" fill="#e3c08a"/>', text(1230, 360, "MEETING ROOM 2", 32, MUTED, weight=900)]
    from modules.illustration_kit import figure
    b.append(figure(700, 1000, 0.95, MAYA, face="sad", arms="down") + stain(700, 1000 - 760 * 0.95, 0.95))
    return svg_doc("".join(b))


def spotlight_on() -> str:
    b = [meeting_room(), table(), seated(OBS[0], 300, "calm"), seated(OBS[2], 1620, "calm"), dim(0.6),
         beam(960, 0, 980, 160, 720, 0.5), up(MAYA, 960, 560, 1.15, "sad"), stain(960, 560, 1.15, 1.2)]
    return svg_doc("".join(b))


def did_notice() -> str:
    b = [meeting_room(), table(), seated(OBS[0], 340, "look_left"), seated(OBS[1], 760, "calm"), seated(OBS[3], 1180, "look_right"),
         seated(OBS[2], 1600, "calm"), laptop(760, 820, 0.7), laptop(1600, 820, 0.7),
         '<rect x="560" y="40" width="800" height="120" rx="60" fill="#14161a" opacity="0.85"/>', text(960, 120, "Did anyone notice?", 60, LIGHT, weight=900)]
    return svg_doc("".join(b))


def moments() -> str:
    b = ['<rect width="1920" height="1080" fill="#e9dccb"/>']
    for k, (x, title) in enumerate([(330, "Voice cracks"), (960, "Waved at the wrong person"), (1590, "Typo to the whole group")]):
        b.append(card(x - 290, 170, 580, 740, fill="#f6f1ea"))
        b.append(text(x, 860, title, 36, INK, weight=900))
    b.append(up(dict(shirt="#5f8f8b", skin="#8d5a3b", hair="#1c1410", hair_style="curly"), 330, 560, 0.8, "sad"))
    b.append('<path d="M420,330 l30,-40 l20,50 l30,-60 l20,50 l30,-30" stroke="#c9736b" stroke-width="10" fill="none" stroke-linecap="round"/>')
    from modules.illustration_kit import figure
    b.append(figure(960, 780, 0.55, PRIYA, face="smile", arms="wave"))
    b.append(text(1110, 320, "?", 90, EMBER, weight=900))
    b.append('<rect x="1410" y="230" width="360" height="560" rx="40" fill="#14161a"/><rect x="1426" y="246" width="328" height="528" rx="30" fill="#f6f1ea"/>'
             f'<rect x="1450" y="300" width="270" height="90" rx="26" fill="{EMBER}"/>' + text(1585, 358, "See you tmorow!", 30, "#ffffff", weight=800)
             + '<path d="M1520,368 q20,14 40,0" stroke="#ffffff" stroke-width="4" fill="none"/>'
             + text(1590, 470, "12 people saw this", 26, MUTED, weight=800))
    return svg_doc("".join(b))


def spotlight_you() -> str:
    b = ['<rect width="1920" height="1080" fill="#14161a"/>', beam(960, 0, 960, 150, 760, 0.45),
         '<g opacity="0.9">' + up(dict(shirt="#5f8f8b", skin="#8d5a3b", hair="#1c1410", hair_style="curly"), 960, 620, 1.0, "sad") + '</g>',
         caption_bar("Like a spotlight just switched on")]
    return svg_doc("".join(b))


# ----------------------------------------------------------------------------------- story
def presenting() -> str:
    from modules.illustration_kit import figure
    b = [meeting_room("New schedule"), figure(1450, 1040, 0.85, MAYA, face="calm", arms="down"), stain(1450, 1040 - 760 * 0.85, 0.85),
         seated(OBS[0], 300, "calm", 0.62, 800), seated(OBS[1], 640, "calm", 0.62, 800),
         '<rect x="80" y="900" width="900" height="40" rx="14" fill="#8a6d58"/><rect x="80" y="940" width="900" height="140" fill="#6b5240"/>']
    return svg_doc("".join(b))


def slide_four() -> str:
    b = [meeting_room("Thursday", "slide 4 / 12"), up(MAYA, 1420, 640, 1.0, "strain"), stain(1420, 640, 1.0),
         '<path d="M1240,420 l26,-30 l18,40 l26,-50 l18,40" stroke="#c9736b" stroke-width="9" fill="none" stroke-linecap="round"/>',
         speech_bubble(1040, 430, "Thurs-day...", tail="down-right")]
    return svg_doc("".join(b))


def _look(focus) -> str:
    b = [meeting_room(), table(), seated(PRIYA, 420, "calm"), seated(DEV, 960, "calm"), seated(BOSS, 1500, "smile"),
         laptop(960, 820, 0.7), '<rect x="330" y="790" width="180" height="24" rx="6" fill="#f6f1ea"/>']
    xs = {"priya": 420, "dev": 960, "boss": 1500}
    for k, x in xs.items():
        if k != focus:
            b.append(f'<rect x="{x - 260}" y="0" width="520" height="1080" fill="#0e1015" opacity="0.4"/>')
    q = {"priya": "Writing what?", "dev": "Texting about me?", "boss": "A sorry-for-you smile?"}[focus]
    b.append(thought_bubble(xs[focus], 190, q, w=480))
    return svg_doc("".join(b))


def scan_priya() -> str:
    return _look("priya")


def scan_dev() -> str:
    return _look("dev")


def scan_boss() -> str:
    return _look("boss")


def meeting_ends() -> str:
    from modules.illustration_kit import figure
    b = [meeting_room(), figure(300, 1040, 0.7, PRIYA, "smile"), figure(560, 1040, 0.7, BOSS, "smile"),
         speech_bubble(380, 330, "Thanks!"), table(900), up(MAYA, 1400, 760, 0.85, "sad"), stain(1400, 760, 0.85)]
    return svg_doc("".join(b))


def desk_lunch() -> str:
    b = [office(), wall_clock(1630, 260, 90, 3, 0), up(MAYA, 760, 620, 1.0, "sad"), stain(760, 620, 1.0),
         desk_front(400, 800, 1100), laptop(1150, 800, 0.9),
         '<rect x="560" y="760" width="160" height="40" rx="10" fill="#f2e6d8"/><path d="M570,760 q70,-40 140,0" fill="#8aa37b"/>',
         thought_bubble(760, 200, "Slide four...", w=420, tail_to=(760, 470))]
    return svg_doc("".join(b))


def text_jess() -> str:
    return svg_doc(phone_closeup("Jess", [("out", "I think I embarrassed myself in front of the whole team.")],
                                 skin=MAYA["skin"], sleeve=MAYA["shirt"], night=True))


def cant_see() -> str:
    b = ['<rect width="1920" height="1080" fill="#14161a"/>', beam(560, 0, 980, 120, 600, 0.45),
         up(MAYA, 560, 620, 0.95, "sad"), stain(560, 620, 0.95),
         '<g opacity="0.5">' + up(DEV, 1400, 620, 0.85, "calm") + laptop(1400, 900, 0.8) + '</g>',
         text(1400, 300, "?", 140, EMBER, weight=900)]
    return svg_doc("".join(b))


# ----------------------------------------------------------------------------------- research 1
def researchers() -> str:
    b = ['<rect width="1920" height="1080" fill="#1d222c"/>', text(960, 200, "2000", 80, EMBER, weight=900),
         text(960, 380, "Thomas Gilovich", 62, LIGHT, weight=900), text(960, 470, "Victoria Husted Medvec", 62, LIGHT, weight=900),
         text(960, 560, "Kenneth Savitsky", 62, LIGHT, weight=900),
         text(960, 720, "“The spotlight effect in social judgment”", 40, "#f2d9b0", weight=800),
         text(960, 790, "Journal of Personality and Social Psychology", 34, "#8a8fb0", weight=700)]
    return svg_doc("".join(b))


def tshirt() -> str:
    b = ['<rect width="1920" height="1080" fill="#e9dccb"/>', '<circle cx="960" cy="560" r="420" fill="url(#glow)" opacity="0.3"/>',
         generic_tee(960, 300, 1.4), text(960, 140, "A shirt most students would be embarrassed to wear", 46, INK, weight=900),
         text(960, 1010, "Illustration: not the real shirt", 26, MUTED, weight=700)]
    return svg_doc("".join(b))


def doorway() -> str:
    from modules.illustration_kit import figure
    b = ['<rect width="1920" height="1080" fill="#e4ddd2"/><rect y="860" width="1920" height="220" fill="#b9ad9d"/>',
         '<rect x="120" y="200" width="300" height="660" fill="#6b5240"/>', table(800),
         observers_row(y=640, s=0.6, xs=(820, 1100, 1380, 1660)),
         figure(300, 1000, 0.8, STUDENT, face="sad", arms="down"), generic_tee(300, 1000 - 760 * 0.8 + 10, 0.55)]
    return svg_doc("".join(b))


def the_question() -> str:
    b = ['<rect width="1920" height="1080" fill="#1d222c"/>', generic_tee(420, 330, 0.9),
         text(1180, 420, "How many people in that room", 54, LIGHT, weight=900),
         text(1180, 500, "could say who was", 54, LIGHT, weight=900), text(1180, 580, "on your shirt?", 54, EMBER, weight=900)]
    return svg_doc("".join(b))


def guess() -> str:
    b = [meeting_room(), table(), seated(PRIYA, 420, "calm"), seated(DEV, 960, "calm"), seated(BOSS, 1500, "calm"),
         '<rect x="460" y="20" width="1000" height="160" rx="40" fill="#14161a" opacity="0.88"/>',
         text(960, 85, "Your guess for Maya's room?", 46, LIGHT, weight=900), text(960, 150, "Half?   Everyone?", 46, EMBER, weight=900)]
    return svg_doc("".join(b))


def result1() -> str:
    return svg_doc(bars("Study 1: the embarrassing T-shirt", "They guessed", 46, "Actually noticed", 23))


# ----------------------------------------------------------------------------------- next morning
def coffee_machine() -> str:
    from modules.illustration_kit import figure
    b = ['<rect width="1920" height="1080" fill="#e9dccb"/><rect y="640" width="1920" height="440" fill="#b48a66"/>'
         '<rect y="620" width="1920" height="40" fill="#d9cfc2"/>',
         '<rect x="300" y="380" width="220" height="240" rx="20" fill="#3a3f4f"/><rect x="340" y="420" width="140" height="80" rx="10" fill="#5a4f55"/>',
         '<rect x="1250" y="150" width="420" height="300" rx="8" fill="#a9c3d6" stroke="#8a6d58" stroke-width="16"/>',
         figure(820, 1040, 0.85, dict(MAYA, shirt="#c9736b"), face="calm", arms="carry"), mug(820, 470, 0.7),
         figure(1450, 1040, 0.85, DEV, face="smile", arms="down")]
    return svg_doc("".join(b))


def sorry() -> str:
    b = ['<rect width="1920" height="1080" fill="#e9dccb"/>', up(dict(MAYA, shirt="#c9736b"), 640, 640, 1.1, "strain"),
         up(DEV, 1340, 640, 1.1, "calm"), speech_bubble(300, 260, "Sorry about yesterday. The coffee stain.")]
    return svg_doc("".join(b))


def what_stain() -> str:
    b = ['<rect width="1920" height="1080" fill="#e9dccb"/>', up(dict(MAYA, shirt="#c9736b"), 640, 640, 1.1, "calm"),
         up(DEV, 1340, 640, 1.1, "look_left"), speech_bubble(1260, 260, "What stain?", tail="down-left"),
         text(1520, 300, "?", 90, EMBER, weight=900)]
    return svg_doc("".join(b))


def dev_haircut() -> str:
    b = [meeting_room(), table(), up(DEV, 960, 640, 1.15, "strain"),
         f'<path d="M1060,520 Q1120,460 1080,400" stroke="{DEV["shirt"]}" stroke-width="50" stroke-linecap="round" fill="none"/>'
         f'<circle cx="1070" cy="390" r="28" fill="{DEV["skin"]}"/>',
         thought_bubble(1450, 200, "Everyone's staring at my hair.", w=520, tail_to=(1100, 420))]
    return svg_doc("".join(b))


def dev_slides() -> str:
    b = ['<rect width="1920" height="1080" fill="#2c3343"/>', '<rect x="560" y="180" width="800" height="520" rx="24" fill="#14161a"/>',
         '<rect x="590" y="210" width="740" height="460" fill="#dfe9f2"/>', '<rect x="460" y="700" width="1000" height="40" rx="16" fill="#3a3f4f"/>',
         text(960, 330, "Dev: Q3 numbers", 56, INK, weight=900), text(960, 410, "slide 1 / 9", 34, MUTED, weight=800),
         '<rect x="680" y="460" width="560" height="22" rx="11" fill="#a9b6c6"/><rect x="680" y="510" width="420" height="22" rx="11" fill="#a9b6c6"/>',
         text(960, 860, "He was next.", 56, LIGHT, weight=900)]
    return svg_doc("".join(b))


def maya_didnt() -> str:
    b = ['<rect width="1920" height="1080" fill="#e9dccb"/>', up(dict(MAYA, shirt="#c9736b"), 640, 640, 1.1, "look_right"),
         up(DEV, 1340, 640, 1.1, "laugh"), thought_bubble(520, 200, "What haircut?", w=420, tail_to=(620, 450))]
    return svg_doc("".join(b))


# ----------------------------------------------------------------------------------- research 2
def proud_shirt() -> str:
    b = ['<rect width="1920" height="1080" fill="#e9dccb"/>', '<circle cx="960" cy="560" r="420" fill="url(#glow)" opacity="0.3"/>',
         generic_tee(960, 300, 1.4, icon="star", col="#a9c3d6"), text(960, 140, "Study 2: a shirt they were proud to wear", 50, INK, weight=900)]
    return svg_doc("".join(b))


def result2() -> str:
    return svg_doc(bars("Study 2: the shirt they liked", "They guessed", 48, "Actually noticed", 8))


def group_talk() -> str:
    b = [meeting_room("Group discussion", "20 minutes"), table(780),
         seated(OBS[0], 380, "laugh", 0.7, 660), seated(OBS[1], 760, "calm", 0.7, 660),
         seated(OBS[2], 1160, "smile", 0.7, 660), seated(OBS[3], 1540, "calm", 0.7, 660),
         speech_bubble(520, 400, "I think we should..."), wall_clock(1700, 200, 70, 2, 20)]
    return svg_doc("".join(b))


def measures() -> str:
    b = ['<rect width="1920" height="1080" fill="#1d222c"/>', text(960, 140, "Afterward, each person guessed how the group saw them", 44, LIGHT, weight=900)]
    for k, lab in enumerate(["Speech errors", "Something that might offend", "Moved the talk forward"]):
        y = 330 + k * 180
        b.append(card(360, y - 80, 1200, 130, fill="#2c3343", stroke="#3b4a63") + text(420, y + 5, lab, 46, LIGHT, anchor="start", weight=800))
        b.append(text(1500, y + 5, "↑", 70, EMBER, weight=900))
    b.append(text(960, 920, "On every measure: “I stood out more” than they really did", 40, "#f2d9b0", weight=800))
    b.append(text(960, 1040, SRC + ", Study 3", 28, "#8a8fb0", weight=700))
    return svg_doc("".join(b))


def replay_loop() -> str:
    b = [office(), up(MAYA, 560, 600, 0.9, "sad"), stain(560, 600, 0.9), up(PRIYA, 1360, 600, 0.9, "smile"),
         desk_front(120, 840, 1680), laptop(760, 840, 0.6), laptop(1560, 840, 0.6),
         thought_bubble(560, 220, "Slide four. Slide four.", w=460, tail_to=(560, 470)),
         wall_clock(960, 220, 70, 3, 0)]
    return svg_doc("".join(b))


def anchor() -> str:
    b = ['<rect width="1920" height="1080" fill="#1d222c"/>', '<circle cx="560" cy="560" r="340" fill="url(#glow)" opacity="0.45"/>',
         f'<circle cx="560" cy="560" r="230" fill="{EMBER}"/>', text(560, 545, "How it felt", 50, "#ffffff", weight=900),
         text(560, 610, "to me", 50, "#ffffff", weight=900), '<circle cx="1460" cy="560" r="110" fill="#5b6b8c"/>',
         text(1460, 545, "How it looked", 32, "#ffffff", weight=900), text(1460, 590, "to them", 32, "#ffffff", weight=900),
         text(960, 180, "We start from our own experience", 54, LIGHT, weight=900)]
    return svg_doc("".join(b))


def adjust() -> str:
    b = ['<rect width="1920" height="1080" fill="#1d222c"/>', f'<circle cx="560" cy="560" r="230" fill="{EMBER}" opacity="0.6"/>',
         '<circle cx="1460" cy="560" r="110" fill="#5b6b8c"/>',
         f'<path d="M800,560 L1120,560" stroke="{LIGHT}" stroke-width="16" stroke-linecap="round"/><path d="M1120,530 l50,30 l-50,30 z" fill="{LIGHT}"/>',
         '<path d="M1200,560 L1330,560" stroke="#8a8fb0" stroke-width="10" stroke-dasharray="18 16"/>',
         text(960, 180, "We adjust. Just not enough.", 60, LIGHT, weight=900), text(960, 1040, SRC + ": the researchers' explanation", 28, "#8a8fb0", weight=700)]
    return svg_doc("".join(b))


def wait_15() -> str:
    from modules.illustration_kit import figure
    b = ['<rect width="1920" height="1080" fill="#e4ddd2"/><rect y="860" width="1920" height="220" fill="#b9ad9d"/>',
         wall_clock(1500, 300, 110, 0, 15), text(1500, 480, "15 minutes alone", 40, INK, weight=900),
         figure(760, 1000, 0.85, STUDENT, face="calm", arms="down"), generic_tee(760, 1000 - 760 * 0.85 + 10, 0.58),
         text(960, 120, "Study 5: some students waited before walking in", 46, INK, weight=900)]
    return svg_doc("".join(b))


def result5() -> str:
    return svg_doc(bars("Study 5: same shirt, different start", "Walked in right away", 51, "Waited 15 minutes", 37,
                        a_txt="51%", b_txt="37%"))


def inner_spotlight() -> str:
    b = ['<rect width="1920" height="1080" fill="#14161a"/>', '<circle cx="960" cy="470" r="260" fill="url(#glow)" opacity="0.6"/>',
         up(MAYA, 960, 640, 1.1, "calm"), '<circle cx="960" cy="540" r="40" fill="#fff2cf" opacity="0.5"/>',
         caption_bar("The spotlight is on the inside")]
    return svg_doc("".join(b))


# ----------------------------------------------------------------------------------- shift
def many_spotlights() -> str:
    b = [meeting_room(), table(), dim(0.62)]
    for i, (p, x, f) in enumerate([(PRIYA, 340, "sad"), (MAYA, 760, "sad"), (DEV, 1180, "strain"), (BOSS, 1600, "sad")]):
        b.append(beam(x, 0, 820, 80, 380, 0.35, gid=f"b{i}") + seated(p, x, f))
    b.append(stain(760, 700, 0.75))
    return svg_doc("".join(b))


def everyone_sure() -> str:
    b = [meeting_room(), table(), dim(0.62)]
    for i, (p, x, q) in enumerate([(DEV, 520, "My hair..."), (PRIYA, 1400, "My notes...")]):
        b.append(beam(x, 0, 820, 80, 420, 0.35, gid=f"c{i}") + seated(p, x, "strain"))
        b.append(thought_bubble(x, 200, q, w=380))
    return svg_doc("".join(b))


def limits() -> str:
    b = ['<rect width="1920" height="1080" fill="#e9dccb"/>', text(960, 150, "Honest limits", 64, INK, weight=900)]
    for k, lab in enumerate(["Small studies", "American college students", "In a lab", "Shirts seen for a moment"]):
        y = 300 + k * 150
        b.append(card(460, y - 70, 1000, 110) + text(520, y + 5, lab, 46, INK, anchor="start", weight=800))
    b.append(text(960, 1040, SRC, 28, MUTED, weight=700))
    return svg_doc("".join(b))


def quarter_noticed() -> str:
    b = ['<rect width="1920" height="1080" fill="#e4ddd2"/>', table(820),
         observers_row(y=700, s=0.7, faces=("calm", "look_left", "calm", "calm"), xs=(420, 780, 1140, 1500), ghost_idx=(0, 2, 3)),
         thought_bubble(780, 230, "Wait, that shirt...", w=420, tail_to=(780, 520)),
         text(960, 1010, "About 1 in 4 noticed (Study 1)", 40, INK, weight=900)]
    return svg_doc("".join(b))


def finding() -> str:
    b = ['<rect width="1920" height="1080" fill="#1d222c"/>', text(960, 360, "Not: “nobody ever notices”", 58, "#8a8fb0", weight=800),
         f'<line x1="640" y1="345" x2="1280" y2="345" stroke="#8a8fb0" stroke-width="6"/>',
         text(960, 540, "We think far more people notice", 62, LIGHT, weight=900), text(960, 630, "than actually do.", 62, EMBER, weight=900)]
    return svg_doc("".join(b))


def open_mic() -> str:
    b = [office(), '<rect x="1100" y="200" width="420" height="560" rx="12" fill="#f6f1ea" stroke="#9a8b7a" stroke-width="8"/>',
         text(1310, 320, "OPEN MIC", 60, EMBER, weight=900), text(1310, 400, "Friday 8 p.m.", 38, INK, weight=800),
         '<rect x="1296" y="460" width="28" height="180" fill="#3a3f4f"/><circle cx="1310" cy="450" r="40" fill="#5a4f55"/>',
         up(dict(MAYA, shirt="#c9736b"), 620, 640, 1.0, "look_right"), thought_bubble(520, 220, "What if I look silly?", w=460, tail_to=(600, 460))]
    return svg_doc("".join(b))


def dim_stage() -> str:
    b = ['<rect width="1920" height="1080" fill="#14161a"/>', beam(960, 0, 900, 100, 480, 0.18),
         '<rect x="946" y="560" width="28" height="340" fill="#3a3f4f"/><circle cx="960" cy="550" r="46" fill="#5a4f55"/>',
         caption_bar("Dimmer than it feels")]
    return svg_doc("".join(b))


def channel_cta() -> str:
    b = ['<rect width="1920" height="1080" fill="#e9dccb"/>', text(960, 150, "Stories like this one", 60, INK, weight=900)]
    for k, (lab, col) in enumerate([("Asking for help", "#8aa37b"), ("The liking gap", "#c9736b"), ("\"I'm fine\"", "#5b6b8c"),
                                    ("Old friends", "#d9a441"), ("Staying up late", "#7a6fa8")]):
        x = 220 + k * 370
        b.append(f'<rect x="{x - 150}" y="330" width="300" height="420" rx="24" fill="{col}"/>'
                 f'<circle cx="{x}" cy="480" r="70" fill="#f6f1ea" opacity="0.6"/>' + text(x, 680, lab, 32, "#ffffff", weight=900))
    return svg_doc("".join(b))


# ----------------------------------------------------------------------------------- reflection
def three_things() -> str:
    from modules.illustration_kit import figure
    b = [office(), figure(960, 1040, 0.9, dict(MAYA, shirt="#c9736b"), face="smile", arms="down"),
         text(960, 140, "Three small things", 64, INK, weight=900)]
    return svg_doc("".join(b))


def tip_watching() -> str:
    b = [meeting_room(), table(), seated(PRIYA, 420, "calm"), seated(DEV, 960, "calm"), seated(BOSS, 1500, "calm"),
         laptop(420, 820, 0.6), laptop(960, 820, 0.6), laptop(1500, 820, 0.6),
         '<rect x="360" y="30" width="1200" height="110" rx="55" fill="#14161a" opacity="0.88"/>',
         text(960, 105, "1. Ask who's actually watching", 52, LIGHT, weight=900)]
    return svg_doc("".join(b))


def tip_tomorrow() -> str:
    b = ['<rect width="1920" height="1080" fill="#e9dccb"/>', text(960, 140, "2. The tomorrow test", 64, INK, weight=900)]
    for k, (lab, q) in enumerate([("Tomorrow", "Will anyone mention it?"), ("Next week", "Will anyone remember?")]):
        x = 620 + k * 680
        b.append(card(x - 260, 280, 520, 560) + f'<rect x="{x - 260}" y="280" width="520" height="110" rx="26" fill="{EMBER}"/>'
                 + text(x, 352, lab, 48, "#ffffff", weight=900) + text(x, 580, q, 34, INK, weight=800) + text(x, 720, "Probably not.", 40, MUTED, weight=900))
    return svg_doc("".join(b))


def tip_kind() -> str:
    b = ['<rect width="1920" height="1080" fill="#e9dccb"/>', '<circle cx="960" cy="600" r="420" fill="url(#glow)" opacity="0.3"/>',
         up(dict(MAYA, shirt="#c9736b"), 640, 680, 1.05, "smile"), up(DEV, 1300, 680, 1.05, "laugh"),
         text(960, 140, "3. Treat yourself the way you treated Dev", 54, INK, weight=900)]
    return svg_doc("".join(b))


def professional() -> str:
    b = ['<rect width="1920" height="1080" fill="#2c3343"/>', card(460, 320, 1000, 420, fill="#f6f1ea"),
         text(960, 440, "Feel watched everywhere,", 46, INK, weight=900), text(960, 510, "and it holds you back?", 46, INK, weight=900),
         text(960, 640, "Talk to a professional.", 50, EMBER, weight=900)]
    return svg_doc("".join(b))


# ----------------------------------------------------------------------------------- conclusion
def sleeve() -> str:
    b = [office(), up(dict(MAYA, shirt="#8aa37b"), 960, 620, 1.2, "look_right"),
         f'<path d="M1080,700 Q1200,760 1260,700" stroke="#8aa37b" stroke-width="54" stroke-linecap="round" fill="none"/>'
         f'<circle cx="1230" cy="720" r="12" fill="{STAIN}" opacity="0.85"/>', text(960, 120, "A week later", 56, INK, weight=900)]
    return svg_doc("".join(b))


def shrug() -> str:
    from modules.illustration_kit import figure
    b = [office(), '<rect x="1060" y="380" width="340" height="480" rx="8" fill="#8a6d58"/><rect x="1078" y="398" width="304" height="462" fill="#6b5240"/>',
         figure(700, 1000, 0.95, dict(MAYA, shirt="#8aa37b"), face="smile", arms="wave")]
    return svg_doc("".join(b))


def nobody_noticed() -> str:
    b = [meeting_room("New schedule", "update"), '<circle cx="960" cy="560" r="520" fill="url(#glow)" opacity="0.25"/>',
         up(dict(MAYA, shirt="#8aa37b"), 1420, 640, 1.0, "smile"), table(860),
         seated(PRIYA, 300, "smile", 0.62, 760), seated(DEV, 640, "smile", 0.62, 760), seated(BOSS, 980, "smile", 0.62, 760)]
    return svg_doc("".join(b))


def end_card() -> str:
    return split_night()


SCENES = {"spill": spill, "walk_in": walk_in, "spotlight_on": spotlight_on, "did_notice": did_notice, "moments": moments,
          "spotlight_you": spotlight_you, "presenting": presenting, "slide_four": slide_four, "scan_priya": scan_priya,
          "scan_dev": scan_dev, "scan_boss": scan_boss, "meeting_ends": meeting_ends, "desk_lunch": desk_lunch,
          "text_jess": text_jess, "cant_see": cant_see, "researchers": researchers, "tshirt": tshirt, "doorway": doorway,
          "the_question": the_question, "guess": guess, "result1": result1, "coffee_machine": coffee_machine, "sorry": sorry,
          "what_stain": what_stain, "dev_haircut": dev_haircut, "dev_slides": dev_slides, "maya_didnt": maya_didnt,
          "proud_shirt": proud_shirt, "result2": result2, "group_talk": group_talk, "measures": measures,
          "replay_loop": replay_loop, "anchor": anchor, "adjust": adjust, "wait_15": wait_15, "result5": result5,
          "inner_spotlight": inner_spotlight, "many_spotlights": many_spotlights, "everyone_sure": everyone_sure,
          "limits": limits, "quarter_noticed": quarter_noticed, "finding": finding, "open_mic": open_mic,
          "dim_stage": dim_stage, "channel_cta": channel_cta, "three_things": three_things, "tip_watching": tip_watching,
          "tip_tomorrow": tip_tomorrow, "tip_kind": tip_kind, "professional": professional, "sleeve": sleeve,
          "shrug": shrug, "nobody_noticed": nobody_noticed, "end_card": end_card}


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
    render_all(root / "data" / "projects" / "spotlight-effect" / "visuals" / "illustrations", sys.argv[1:] or None)
