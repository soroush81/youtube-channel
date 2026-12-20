"""Illustrations for 'Why You Can't Stop Imagining Fake Scenarios' (16:9). Original artwork for The Human Side.

Characters: Noah (new), his manager Lauren, his roommate; Maya cameo on the end card.
Run:  python stories/why_we_imagine_fake_scenarios.py [scene ...]  -> PNGs in the project's visuals/illustrations/
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.illustration_kit import EMBER, figure, render_svg, speech_bubble, svg_doc, thought_bubble  # noqa: E402
from stories.spotlight_effect import MAYA, OBS, meeting_room, stain, table  # noqa: E402
from stories.the_liking_gap import bed, blanket, lying  # noqa: E402
from stories.why_we_stay_up_late import (INK, LIGHT, MUTED, NIGHT, caption_bar, card, clip_below, clock, desk,  # noqa: E402
                                         kitchen, laptop, mug, office, text, up, wall_clock)

NOAH = dict(shirt="#d08a4a", skin="#e8b896", hair="#4a3020", hair_style="short", pants="#3b4a63", shoes="#2a2420")
LAUREN = dict(shirt="#8a5a7a", skin="#c68a5e", hair="#2a1a12", hair_style="bun", pants="#3a3f4f", shoes="#2a2420")
ROOMIE = OBS[2]
OTHER = OBS[0]
DARK = "#1d222c"
S1 = "Honeycutt, Vickery & Hatcher (2015)"
S2 = "Stawarczyk, Cassol & D'Argembeau (2013)"
S3 = "LaFreniere & Newman (2020)"


# ----------------------------------------------------------------------------------- helpers
def ghost(p, x, y, s, face, op=0.35) -> str:
    """Imagined person: translucent with a dashed outline glow."""
    return (f'<g opacity="{op}">{up(p, x, y, s, face)}</g>'
            f'<circle cx="{x}" cy="{y - 90 * s}" r="{120 * s}" fill="none" stroke="#ffffff" stroke-width="5" stroke-dasharray="14 12" opacity="0.6"/>')


def bathroom() -> str:
    b = ['<rect width="1920" height="1080" fill="#cfe0e6"/>']
    for r in range(9):
        for c in range(14):
            b.append(f'<rect x="{c * 140 + (70 if r % 2 else 0) - 70}" y="{r * 120}" width="132" height="112" rx="10" fill="#dcebef"/>')
    b.append('<rect x="0" y="80" width="1920" height="16" rx="8" fill="#9aa8ad"/>')
    b.append('<path d="M60,96 q40,420 0,984 L-20,1080 L-20,96 Z M1860,96 q-40,420 0,984 L1940,1080 L1940,96 Z" fill="#e0a96d" opacity="0.9"/>')
    b.append('<circle cx="700" cy="170" r="46" fill="#9aa8ad"/><rect x="690" y="96" width="20" height="40" fill="#9aa8ad"/>')
    for k in range(9):
        b.append(f'<line x1="{660 + k * 10}" y1="220" x2="{600 + k * 25}" y2="520" stroke="#ffffff" stroke-width="4" opacity="0.6"/>')
    return "".join(b)


def steam(op=0.45) -> str:
    return "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ffffff" opacity="{op}"/>'
                   for x, y, r in [(300, 300, 140), (1650, 250, 160), (1500, 820, 180), (380, 860, 150), (1000, 120, 120)])


def train_car() -> str:
    b = ['<rect width="1920" height="1080" fill="#e4ddd2"/>', '<rect x="0" y="120" width="1920" height="420" fill="#9fb3c8"/>']
    for k in range(3):
        b.append(f'<rect x="{120 + k * 620}" y="160" width="520" height="340" rx="40" fill="#c9d8e6" stroke="#8a8f99" stroke-width="14"/>')
    b.append('<path d="M120,420 l80,-60 l90,40 l120,-90 l140,70 l90,-30 l1500,0 l0,140 l-2020,0 Z" fill="#8aa37b" opacity="0.5"/>')
    b.append('<rect y="760" width="1920" height="320" fill="#5b6b8c"/><rect y="560" width="1920" height="40" fill="#c9bfb2"/>')
    return "".join(b)


def research_card(title, lines, src, accent=None) -> str:
    b = [f'<rect width="1920" height="1080" fill="{DARK}"/>', text(960, 200, title, 72, LIGHT, weight=900)]
    for k, l in enumerate(lines):
        b.append(text(960, 360 + k * 90, l, 52, accent if (accent and k == 0) else "#f2d9b0", weight=800))
    b.append(text(960, 1020, src, 30, "#8a8fb0", weight=700))
    return "".join(b)


def bubble_big(x, y, w, h, words, fill="#f6f1ea", size=46, tail=None) -> str:
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="40" fill="{fill}"/>']
    if tail:
        tx, ty = tail
        out.append(f'<path d="M{tx - 24},{y + h - 4} L{tx},{ty} L{tx + 28},{y + h - 4} Z" fill="{fill}"/>')
    for k, l in enumerate(words):
        out.append(text(x + w / 2, y + 80 + k * size * 1.3, l, size, INK, weight=800))
    return "".join(out)


def noah_desk(face="strain", extra="") -> str:
    return "".join([office(), desk(200, 840, 1520), laptop(1250, 840, 0.9),
                    clip_below(up(NOAH, 760, 640, 1.0, face), 840, "nd"), extra])


# ----------------------------------------------------------------------------------- hook
def shower_win() -> str:
    b = [bathroom(), steam(0.35), clip_below(up(NOAH, 760, 600, 1.15, "laugh"), 1080, "sw"),
         ghost(LAUREN, 1380, 620, 1.05, "sad"), speech_bubble(360, 180, "And THAT'S why I'm right.")]
    return svg_doc("".join(b))


def ghost_speechless() -> str:
    b = [bathroom(), steam(0.35), clip_below(up(NOAH, 760, 600, 1.15, "smile"), 1080, "gs"),
         ghost(LAUREN, 1380, 620, 1.05, "sad"), thought_bubble(1380, 220, "...", w=200),
         text(960, 1010, "Best argument of his life", 46, INK, weight=900)]
    return svg_doc("".join(b))


def never_happened() -> str:
    b = [bathroom(), steam(0.5), clip_below(up(NOAH, 760, 600, 1.15, "calm"), 1080, "nh"),
         ghost(LAUREN, 1380, 620, 1.05, "calm", op=0.1),
         '<rect x="1120" y="180" width="560" height="150" rx="30" fill="#14161a" opacity="0.85"/>',
         text(1400, 250, "Argument #4", 44, LIGHT, weight=900), text(1400, 305, "today", 34, "#f2d9b0", weight=800),
         caption_bar("It never happened")]
    return svg_doc("".join(b))


def why_bubbles() -> str:
    b = ['<rect width="1920" height="1080" fill="#e9dccb"/>', clip_below(up(NOAH, 960, 760, 1.0, "calm"), 1080, "wb"),
         thought_bubble(460, 300, "What if she says no?", w=420, tail_to=(820, 560)),
         thought_bubble(960, 200, "I should have said...", w=420, tail_to=(960, 520)),
         thought_bubble(1460, 300, "Then I'll tell her...", w=420, tail_to=(1100, 560)),
         '<rect x="560" y="900" width="800" height="120" rx="60" fill="#14161a" opacity="0.88"/>',
         text(960, 980, "Why do we do this?", 60, LIGHT, weight=900)]
    return svg_doc("".join(b))


def diary_peek() -> str:
    b = ['<rect width="1920" height="1080" fill="#d9cfc2"/>',
         '<rect x="460" y="160" width="500" height="760" rx="20" fill="#f6f1ea" stroke="#b8a998" stroke-width="6"/>',
         '<rect x="960" y="160" width="500" height="760" rx="20" fill="#f6f1ea" stroke="#b8a998" stroke-width="6"/>',
         '<rect x="940" y="160" width="40" height="760" fill="#cbbba8"/>',
         text(710, 260, "Mon", 40, MUTED, weight=900), text(1210, 260, "Tue", 40, MUTED, weight=900)]
    for k in range(9):
        b.append(f'<rect x="520" y="{310 + k * 64}" width="{380 - (k % 3) * 60}" height="16" rx="8" fill="#c9bfb2"/>')
        b.append(f'<rect x="1020" y="{310 + k * 64}" width="{380 - ((k + 1) % 3) * 60}" height="16" rx="8" fill="#c9bfb2"/>')
    b.append(thought_bubble(700, 760, "talked to my boss (in my head)", w=380))
    b.append(text(960, 1020, "Researchers read these diaries", 40, INK, weight=900))
    return svg_doc("".join(b))


def viewer_bed() -> str:
    b = [f'<rect width="1920" height="1080" fill="{NIGHT}"/>', '<circle cx="1600" cy="200" r="50" fill="#f4ead8" opacity="0.7"/>',
         bed(300, 760), lying(OTHER, 480, 700, 0.85, "strain"), blanket(560, 720, 820),
         thought_bubble(900, 300, "Here's exactly what I think of you.", w=520, tail_to=(560, 620))]
    return svg_doc("".join(b))


def viewer_car() -> str:
    b = ['<rect width="1920" height="1080" fill="#9fb3c8"/><rect y="700" width="1920" height="380" fill="#6b6f78"/>',
         '<path d="M0,820 L1920,820" stroke="#f2e6d8" stroke-width="14" stroke-dasharray="80 60"/>',
         '<path d="M260,560 Q300,330 620,300 L1300,300 Q1620,330 1660,560 L1660,980 L260,980 Z" fill="#3a3f4f"/>',
         '<path d="M360,560 Q400,380 640,360 L1280,360 Q1520,380 1560,560 Z" fill="#c9d8e6"/>',
         clip_below(up(OTHER, 960, 700, 0.9, "laugh"), 980, "vc"),
         '<circle cx="960" cy="900" r="150" fill="none" stroke="#2a2420" stroke-width="30"/>',
         speech_bubble(980, 180, "I should have said this three years ago!")]
    return svg_doc("".join(b))


def dramatic() -> str:
    b = ['<rect width="1920" height="1080" fill="#e9dccb"/>']
    for k, (x, lab, col) in enumerate([(560, "In my head", EMBER), (1360, "Real life", "#8aa37b")]):
        b.append(card(x - 320, 220, 640, 620))
        b.append(text(x, 320, lab, 56, INK, weight=900))
    b.append('<path d="M330,700 l90,-260 l70,180 l90,-300 l80,240 l70,-120 l90,260" stroke="#e0552b" stroke-width="16" fill="none" stroke-linejoin="round"/>')
    b.append('<path d="M1130,620 q115,-30 230,0 t230,0" stroke="#8aa37b" stroke-width="16" fill="none"/>')
    return svg_doc("".join(b))


# ----------------------------------------------------------------------------------- story: Monday
def invite() -> str:
    b = ['<rect width="1920" height="1080" fill="#2c3343"/>', '<rect x="460" y="140" width="1000" height="640" rx="30" fill="#14161a"/>',
         '<rect x="500" y="180" width="920" height="560" fill="#f6f1ea"/>', text(960, 270, "New meeting", 46, MUTED, weight=900),
         '<rect x="580" y="320" width="760" height="300" rx="20" fill="#ffffff" stroke="#d9cfc2" stroke-width="4"/>',
         text(960, 410, "Friday, 4:00 PM", 64, INK, weight=900), text(960, 490, "Noah / Lauren", 48, INK, weight=800),
         text(960, 570, "(no subject)", 40, EMBER, weight=900), '<rect x="360" y="780" width="1200" height="40" rx="16" fill="#3a3f4f"/>']
    return svg_doc("".join(b))


def two_jobs() -> str:
    piles = "".join(f'<rect x="{x}" y="{840 - k * 34}" width="230" height="30" rx="6" fill="{c}"/>'
                    for x, c in [(260, "#d9cfc2"), (1480, "#c9bfb2")] for k in range(9))
    b = [noah_desk("sad", piles), text(375, 480, "His job", 40, INK, weight=900), text(1595, 480, "Also his job", 40, INK, weight=900),
         thought_bubble(760, 220, "It's too much.", w=360, tail_to=(760, 430))]
    return svg_doc("".join(b))


def train_rehearse() -> str:
    b = [train_car(), clip_below(up(NOAH, 600, 640, 1.05, "calm"), 1080, "tr"),
         f'<rect x="520" y="770" width="160" height="40" rx="20" fill="#2a2420"/>',
         thought_bubble(1250, 300, '"Everyone\'s busy, Noah."', w=480, tail_to=(760, 470)),
         ghost(LAUREN, 1250, 640, 0.75, "sad", op=0.45)]
    return svg_doc("".join(b))


def train_furious() -> str:
    b = [train_car(), clip_below(up(NOAH, 600, 640, 1.05, "strain"), 1080, "tf"),
         '<circle cx="545" cy="580" r="22" fill="#e0552b" opacity="0.5"/><circle cx="655" cy="580" r="22" fill="#e0552b" opacity="0.5"/>']
    for k, (x, y, t) in enumerate([(1100, 200, "Oh, really?"), (1500, 300, "Well, YOU never..."), (1150, 420, "That's not fair!"), (1560, 520, "Fine. Then I quit.")]):
        b.append(thought_bubble(x, y, t, w=360))
    b.append(caption_bar("Furious at a conversation that hasn't happened"))
    return svg_doc("".join(b))


def bed_1am() -> str:
    b = [f'<rect width="1920" height="1080" fill="{NIGHT}"/>', bed(300, 760, blanket="#4b4f72"), lying(NOAH, 480, 700, 0.85, "calm"),
         blanket(560, 720, 820, "#4b4f72"), '<rect x="1480" y="700" width="250" height="250" rx="14" fill="#2a2520"/>', clock(1605, 640, "1:00", 0.9)]
    return svg_doc("".join(b))


def spring_meeting() -> str:
    b = [meeting_room("Q2 projects"), table(), up(LAUREN, 560, 680, 0.85, "smile"), up(NOAH, 1000, 680, 0.85, "strain"),
         up(OTHER, 1420, 680, 0.85, "smile"), speech_bubble(1060, 470, "Sure, no problem.", tail="down-left"),
         '<rect width="1920" height="1080" fill="#c9a27e" opacity="0.35"/>', text(960, 1030, "Last spring", 44, INK, weight=900)]
    return svg_doc("".join(b))


def replay_win() -> str:
    b = [meeting_room("Q2 projects"), table(), up(LAUREN, 560, 680, 0.85, "sad"), up(NOAH, 1000, 680, 0.85, "laugh"),
         up(OTHER, 1420, 680, 0.85, "calm"), bubble_big(1060, 440, 240, 120, ["No."], size=70, tail=(1100, 600)),
         '<rect width="1920" height="1080" fill="#c9a27e" opacity="0.35"/>', text(960, 1030, "Last spring (replay #9)", 44, INK, weight=900)]
    return svg_doc("".join(b))


def countdown() -> str:
    b = ['<rect width="1920" height="1080" fill="#e9dccb"/>']
    for k, d in enumerate(["Mon", "Tue", "Wed", "Thu", "Fri"]):
        x = 260 + k * 350
        b.append(card(x - 140, 300, 280, 360, fill="#f6f1ea" if d != "Fri" else "#fbe3d6", stroke="#d9cfc2" if d != "Fri" else EMBER))
        b.append(text(x, 400, d, 60, INK, weight=900))
        if d == "Fri":
            b.append(text(x, 520, "4:00", 54, EMBER, weight=900))
    b.append(text(960, 820, "4 days to go", 60, INK, weight=900))
    return svg_doc("".join(b))


# ----------------------------------------------------------------------------------- research 1 (S1)
def ii_title() -> str:
    b = [f'<rect width="1920" height="1080" fill="{DARK}"/>', text(960, 200, "Imagined interactions", 80, LIGHT, weight=900),
         text(960, 280, "conversations we play in our heads", 44, "#f2d9b0", weight=800),
         clip_below(up(NOAH, 620, 760, 0.9, "calm"), 1000, "it"), ghost(LAUREN, 1300, 760, 0.9, "calm", op=0.4),
         thought_bubble(960, 470, "before... or after", w=360), text(960, 1040, S1, 30, "#8a8fb0", weight=700)]
    return svg_doc("".join(b))


def diaries_study() -> str:
    b = [f'<rect width="1920" height="1080" fill="{DARK}"/>', text(960, 180, "College students kept a diary", 64, LIGHT, weight=900),
         text(960, 260, "of their imagined conversations", 50, "#f2d9b0", weight=800)]
    for k in range(6):
        x = 360 + k * 240
        b.append(f'<rect x="{x - 80}" y="420" width="160" height="220" rx="12" fill="{["#c9736b", "#8aa37b", "#5b6b8c", "#d9a441", "#8a5a7a", "#5f8f8b"][k]}"/>'
                 f'<rect x="{x - 60}" y="460" width="120" height="16" rx="8" fill="#f6f1ea" opacity="0.7"/>')
    b.append(text(960, 800, "79 days", 90, EMBER, weight=900))
    b.append(text(960, 1040, S1 + ", Study 1", 30, "#8a8fb0", weight=700))
    return svg_doc("".join(b))


def rehearsal_bar() -> str:
    b = [f'<rect width="1920" height="1080" fill="{DARK}"/>', text(960, 180, "Most common reason: rehearsal", 64, LIGHT, weight=900),
         text(960, 250, "getting ready for a conversation that's coming", 40, "#f2d9b0", weight=800),
         '<rect x="360" y="460" width="1200" height="120" rx="60" fill="#3a3f4f"/>',
         f'<rect x="360" y="460" width="{1200 * 0.47}" height="120" rx="60" fill="{EMBER}"/>',
         text(960, 720, "in nearly half of all entries (47%)", 52, LIGHT, weight=900), text(960, 1040, S1 + ", Study 1", 30, "#8a8fb0", weight=700)]
    return svg_doc("".join(b))


def before_after() -> str:
    b = [f'<rect width="1920" height="1080" fill="{DARK}"/>', text(960, 180, "Mostly BEFORE the real conversation", 64, LIGHT, weight=900),
         '<line x1="200" y1="560" x2="1720" y2="560" stroke="#5a4f55" stroke-width="10"/>',
         f'<circle cx="1160" cy="560" r="60" fill="{EMBER}"/>', text(1160, 690, "the real talk", 40, "#f2d9b0", weight=800)]
    for x in (300, 430, 560, 690, 820, 950):
        b.append(f'<circle cx="{x}" cy="460" r="38" fill="#f6f1ea"/><circle cx="{x - 20}" cy="510" r="10" fill="#f6f1ea"/>')
    for x in (1360, 1520):
        b.append(f'<circle cx="{x}" cy="460" r="38" fill="#f6f1ea" opacity="0.5"/>')
    b.append(text(620, 690, "before", 44, LIGHT, weight=900) + text(1440, 690, "after", 44, "#8a8fb0", weight=900))
    b.append(text(960, 1040, S1, 30, "#8a8fb0", weight=700))
    return svg_doc("".join(b))


# ----------------------------------------------------------------------------------- story: midweek
def versions() -> str:
    b = [kitchen(), clip_below(up(NOAH, 960, 700, 1.0, "calm"), 1080, "vs"), mug(1180, 900, 0.8),
         thought_bubble(420, 260, "The calm version", w=380), thought_bubble(960, 160, "The 'I quit' version", w=400),
         thought_bubble(1500, 260, "The 'sorry' version", w=380)]
    return svg_doc("".join(b))


def roommate() -> str:
    b = [kitchen(), clip_below(up(NOAH, 760, 700, 1.0, "strain"), 1080, "rm"),
         '<rect x="1280" y="260" width="360" height="820" fill="#6b5240"/>', figure(1460, 1060, 0.85, dict(ROOMIE, pants="#3b4a63", shoes="#2a2420"), face="look_left"),
         speech_bubble(1080, 160, "Who are you talking to?", tail="down-right"), thought_bubble(600, 250, "Nobody.", w=240)]
    return svg_doc("".join(b))


def email_draft() -> str:
    b = [f'<rect width="1920" height="1080" fill="{NIGHT}"/>', '<rect x="460" y="140" width="1000" height="640" rx="30" fill="#14161a"/>',
         '<rect x="500" y="180" width="920" height="560" fill="#f6f1ea"/>', text(560, 250, "To: Lauren", 38, MUTED, anchor="start", weight=800),
         text(560, 360, "Hi Lauren, could we move", 46, INK, anchor="start", weight=800), text(560, 430, "Friday to next week?", 46, INK, anchor="start", weight=800),
         f'<rect x="1180" y="640" width="200" height="70" rx="20" fill="{EMBER}"/>', text(1280, 688, "Send", 38, "#ffffff", weight=900),
         '<path d="M1300,700 l0,60 l16,-16 l14,30 l12,-6 l-14,-30 l24,0 Z" fill="#ffffff" stroke="#2a2420" stroke-width="4"/>',
         '<rect x="360" y="780" width="1200" height="40" rx="16" fill="#3a3f4f"/>', '<circle cx="960" cy="460" r="600" fill="url(#glow)" opacity="0.12"/>']
    return svg_doc("".join(b))


def email_deleted() -> str:
    b = [f'<rect width="1920" height="1080" fill="{NIGHT}"/>', '<rect x="460" y="140" width="1000" height="640" rx="30" fill="#14161a"/>',
         '<rect x="500" y="180" width="920" height="560" fill="#f6f1ea"/>', text(960, 440, "Draft discarded", 56, MUTED, weight=900),
         '<rect x="360" y="780" width="1200" height="40" rx="16" fill="#3a3f4f"/>', caption_bar("Another week of rehearsing? No.")]
    return svg_doc("".join(b))


# ----------------------------------------------------------------------------------- research 2 (S2)
def probe_study() -> str:
    b = [f'<rect width="1920" height="1080" fill="{DARK}"/>', text(960, 150, "A study in Belgium", 64, LIGHT, weight=900),
         '<rect x="560" y="240" width="800" height="480" rx="24" fill="#14161a"/>', text(960, 520, "7", 220, "#f6f1ea", weight=900),
         '<rect x="620" y="560" width="680" height="140" rx="20" fill="#f6f1ea"/>',
         text(960, 650, "Where was your mind just now?", 40, INK, weight=900),
         text(960, 860, "young adults, a dull task, 30 interruptions", 42, "#f2d9b0", weight=800), text(960, 1040, S2, 30, "#8a8fb0", weight=700)]
    return svg_doc("".join(b))


def mind_future() -> str:
    b = [f'<rect width="1920" height="1080" fill="{DARK}"/>', text(960, 180, "When minds wandered...", 64, LIGHT, weight=900),
         '<line x1="260" y1="560" x2="1660" y2="560" stroke="#5a4f55" stroke-width="10"/>',
         f'<path d="M1640,520 l60,40 l-60,40 Z" fill="{EMBER}"/>', '<circle cx="960" cy="560" r="40" fill="#f6f1ea"/>',
         text(960, 650, "now", 40, "#8a8fb0", weight=800), text(480, 470, "past", 54, "#8a8fb0", weight=900),
         text(1440, 470, "future", 80, EMBER, weight=900), text(960, 820, "Most common direction: forward", 52, LIGHT, weight=900),
         text(960, 1040, S2, 30, "#8a8fb0", weight=700)]
    return svg_doc("".join(b))


def inner_speech() -> str:
    b = [f'<rect width="1920" height="1080" fill="{DARK}"/>', '<circle cx="960" cy="500" r="300" fill="#2c3343"/>',
         '<path d="M760,800 Q960,880 1160,800 L1200,1080 L720,1080 Z" fill="#2c3343"/>']
    for k, w in enumerate(["what I'll say", "then she'll say", "and then I'll..."]):
        b.append(text(960, 430 + k * 80, w, 46, "#f2d9b0", weight=800))
    b.append(text(960, 150, "More inner speech. Things that matter.", 56, LIGHT, weight=900))
    b.append(text(960, 1040, S2, 30, "#8a8fb0", weight=700))
    return svg_doc("".join(b))


def planning() -> str:
    b = [research_card("What was it for?", [], S2), card(560, 300, 800, 520, fill="#f6f1ea")]
    for k, (t, on) in enumerate([("Planning", True), ("Something else", False), ("No reason", False)]):
        y = 400 + k * 140
        b.append(f'<rect x="640" y="{y - 50}" width="70" height="70" rx="14" fill="{EMBER if on else "#d9cfc2"}"/>')
        b.append(text(760, y, t, 52 if on else 44, INK if on else MUTED, anchor="start", weight=900 if on else 800))
    b.append(text(960, 920, "Most common answer", 46, "#f2d9b0", weight=800))
    return svg_doc("".join(b))


def mind_getting_ready() -> str:
    b = ['<rect width="1920" height="1080" fill="#e9dccb"/>', clip_below(up(NOAH, 960, 700, 1.1, "calm"), 1080, "gr"),
         '<rect x="560" y="140" width="800" height="130" rx="65" fill="#14161a" opacity="0.88"/>',
         text(960, 225, "A mind trying to get ready", 52, LIGHT, weight=900)]
    return svg_doc("".join(b))


# ----------------------------------------------------------------------------------- story + research 3 (S1)
def twenty_lines() -> str:
    b = ['<rect width="1920" height="1080" fill="#2c3343"/>', clip_below(up(NOAH, 520, 760, 0.9, "calm"), 1080, "tl"),
         ghost(LAUREN, 1400, 760, 0.9, "sad", op=0.45)]
    for k in range(8):
        b.append(f'<rect x="{220 + (k % 2) * 40}" y="{120 + k * 56}" width="{520 - (k % 3) * 60}" height="38" rx="19" fill="#f6f1ea"/>')
    b.append(f'<rect x="1220" y="300" width="360" height="38" rx="19" fill="#f6f1ea" opacity="0.6"/>'
             f'<rect x="1260" y="360" width="280" height="38" rx="19" fill="#f6f1ea" opacity="0.6"/>')
    b.append(f'<rect y="990" width="1920" height="90" fill="{DARK}"/>')
    b.append(text(520, 1050, "Noah: 20 lines", 46, LIGHT, weight=900) + text(1400, 1050, "Lauren: 2 (the worst ones)", 46, "#f2d9b0", weight=900))
    return svg_doc("".join(b))


def me_them() -> str:
    b = [f'<rect width="1920" height="1080" fill="{DARK}"/>', text(960, 160, "Most of the talking comes from us", 60, LIGHT, weight=900),
         '<ellipse cx="760" cy="560" rx="460" ry="300" fill="#f6f1ea"/>', text(760, 590, "me", 120, INK, weight=900),
         '<ellipse cx="1480" cy="520" rx="150" ry="100" fill="#f6f1ea" opacity="0.7"/>', text(1480, 540, "them", 50, MUTED, weight=900),
         text(960, 1040, S1 + " (theory)", 30, "#8a8fb0", weight=700)]
    return svg_doc("".join(b))


def conflict_link() -> str:
    b = [f'<rect width="1920" height="1080" fill="{DARK}"/>', text(960, 170, "Conflict-linkage", 72, LIGHT, weight=900),
         text(960, 250, "keeping an argument going between the real ones", 42, "#f2d9b0", weight=800)]
    for x, lab in [(420, "fight #1"), (1500, "fight #2")]:
        b.append(f'<rect x="{x - 180}" y="460" width="360" height="200" rx="30" fill="#c0503a"/>' + text(x, 580, lab, 50, "#ffffff", weight=900))
    for k in range(4):
        x = 720 + k * 160
        b.append(f'<ellipse cx="{x}" cy="560" rx="90" ry="44" fill="none" stroke="#f2d9b0" stroke-width="18"/>')
    b.append(text(960, 800, "in your head, in between", 44, "#f2d9b0", weight=800))
    b.append(text(960, 1040, S1, 30, "#8a8fb0", weight=700))
    return svg_doc("".join(b))


def replay_loop() -> str:
    b = [f'<rect width="1920" height="1080" fill="{NIGHT}"/>', bed(300, 760, blanket="#4b4f72"), lying(NOAH, 480, 700, 0.85, "strain"),
         blanket(560, 720, 820, "#4b4f72"),
         '<path d="M1200,260 a200,200 0 1 1 -20,-60" stroke="#e0552b" stroke-width="18" fill="none"/>',
         '<path d="M1160,180 l40,40 l-56,10 Z" fill="#e0552b"/>', text(1300, 330, "again", 46, LIGHT, weight=900),
         text(960, 1040, "Researchers suspect some people get caught replaying a fight", 36, LIGHT, weight=800)]
    return svg_doc("".join(b))


def rehearse_vs_replay() -> str:
    b = ['<rect width="1920" height="1080" fill="#e9dccb"/>', card(240, 240, 640, 560), card(1040, 240, 640, 560),
         text(560, 360, "Rehearsing", 64, INK, weight=900), text(560, 430, "prepares you", 44, MUTED, weight=800),
         f'<path d="M380,600 L700,600 m-60,-50 l60,50 l-60,50" stroke="#8aa37b" stroke-width="26" fill="none" stroke-linecap="round"/>',
         text(1360, 360, "Replaying", 64, INK, weight=900), text(1360, 430, "can keep the fight alive", 44, MUTED, weight=800),
         '<path d="M1460,640 a100,100 0 1 1 -40,-80" stroke="#c0503a" stroke-width="26" fill="none" stroke-linecap="round"/>']
    return svg_doc("".join(b))


# ----------------------------------------------------------------------------------- the meeting (twist)
def friday_door() -> str:
    b = [office(), '<rect x="1060" y="380" width="340" height="480" rx="8" fill="#8a6d58"/><rect x="1078" y="398" width="304" height="462" fill="#6b5240"/>',
         '<circle cx="1350" cy="640" r="14" fill="#e3c08a"/>', wall_clock(1230, 250, 80, 4, 0),
         figure(700, 1000, 0.95, NOAH, face="strain", arms="down"), text(1230, 368, "Friday, 4:00", 32, MUTED, weight=900)]
    return svg_doc("".join(b))


def lauren_first() -> str:
    b = ['<rect width="1920" height="1080" fill="#e9dccb"/>', up(NOAH, 560, 660, 1.1, "strain"), up(LAUREN, 1360, 660, 1.1, "calm"),
         bubble_big(1000, 120, 760, 230, ["How are you doing with", "the workload?"], size=50, tail=(1300, 420))]
    return svg_doc("".join(b))


def lines_fall() -> str:
    b = ['<rect width="1920" height="1080" fill="#e9dccb"/>', up(NOAH, 960, 700, 1.1, "sad")]
    for k, (x, y, r) in enumerate([(380, 220, -12), (1500, 180, 10), (560, 520, 18), (1380, 520, -16), (300, 820, 8), (1620, 820, -6)]):
        b.append(f'<g transform="rotate({r} {x} {y})"><rect x="{x - 170}" y="{y - 45}" width="340" height="90" rx="40" fill="#f6f1ea"/>'
                 f'<line x1="{x - 140}" y1="{y}" x2="{x + 140}" y2="{y}" stroke="#c0503a" stroke-width="10"/></g>')
    b.append(caption_bar("None of his twenty lines fit"))
    return svg_doc("".join(b))


def lauren_notes() -> str:
    b = ['<rect width="1920" height="1080" fill="#d9cfc2"/>', '<rect x="560" y="120" width="800" height="860" rx="20" fill="#f6f1ea" stroke="#b8a998" stroke-width="6"/>',
         text(960, 220, "Lauren's notes", 50, MUTED, weight=900)]
    for k, (t, cross) in enumerate([("Is Noah okay?", True), ("Ask about workload", True), ("Ask how he's doing", False), ("Move one project?", False)]):
        y = 340 + k * 130
        b.append(text(640, y, t, 50, INK, anchor="start", weight=800))
        if cross:
            b.append(f'<line x1="630" y1="{y - 16}" x2="{640 + len(t) * 26}" y2="{y - 16}" stroke="#c0503a" stroke-width="8"/>')
    b.append(text(960, 920, "(rewritten twice)", 40, MUTED, weight=800))
    return svg_doc("".join(b))


def truth() -> str:
    b = ['<rect width="1920" height="1080" fill="#e9dccb"/>', up(NOAH, 560, 660, 1.1, "calm"), up(LAUREN, 1360, 660, 1.1, "smile"),
         bubble_big(240, 130, 640, 140, ["It's too much."], size=60, tail=(520, 400))]
    return svg_doc("".join(b))


def easy_talk() -> str:
    b = [meeting_room("Workload"), table(), up(NOAH, 700, 680, 0.95, "laugh"), up(LAUREN, 1220, 680, 0.95, "laugh"),
         '<rect x="1500" y="760" width="200" height="60" rx="8" fill="#d9a441"/>', '<path d="M1720,790 l120,0 m-40,-30 l40,30 l-40,30" stroke="#8a6d58" stroke-width="12" fill="none"/>',
         caption_bar("The easiest hard conversation he's ever had")]
    return svg_doc("".join(b))


# ----------------------------------------------------------------------------------- research 4 (S3)
def worry_journal() -> str:
    b = [f'<rect width="1920" height="1080" fill="{DARK}"/>', text(960, 160, "A small study: students with an anxiety disorder", 52, LIGHT, weight=900),
         '<rect x="560" y="240" width="800" height="600" rx="20" fill="#f6f1ea"/>', text(960, 320, "My worries", 48, INK, weight=900)]
    for k in range(6):
        b.append(f'<rect x="640" y="{380 + k * 70}" width="{560 - (k % 3) * 80}" height="18" rx="9" fill="#c9bfb2"/>')
    b.append(text(960, 920, "10 days of worries, then: which came true?", 44, "#f2d9b0", weight=800))
    b.append(text(960, 1040, S3, 30, "#8a8fb0", weight=700))
    return svg_doc("".join(b))


def guess_worry() -> str:
    b = [f'<rect width="1920" height="1080" fill="{DARK}"/>', text(960, 420, "How many came true?", 80, LIGHT, weight=900),
         text(960, 580, "Half?   A quarter?", 80, EMBER, weight=900)]
    return svg_doc("".join(b))


def nine_in_ten() -> str:
    b = [f'<rect width="1920" height="1080" fill="{DARK}"/>', text(960, 170, "About 9 in 10 never came true", 66, LIGHT, weight=900)]
    for k in range(10):
        x = 330 + k * 140
        col = "#5a4f55" if k < 9 else EMBER
        b.append(f'<circle cx="{x}" cy="520" r="54" fill="{col}"/>')
        if k < 9:
            b.append(f'<path d="M{x - 30},{490} l60,60 M{x + 30},{490} l-60,60" stroke="{LIGHT}" stroke-width="10" stroke-linecap="round"/>')
    b.append(text(960, 720, "91.4% of worries did not come true", 46, "#f2d9b0", weight=800))
    b.append(text(960, 1040, S3 + " · small clinical sample", 30, "#8a8fb0", weight=700))
    return svg_doc("".join(b))


def better_than() -> str:
    b = [f'<rect width="1920" height="1080" fill="{DARK}"/>', text(960, 200, "Of the ones that came true...", 64, LIGHT, weight=900)]
    for k in range(3):
        x = 760 + k * 200
        b.append(f'<circle cx="{x}" cy="520" r="70" fill="{"#8aa37b" if k == 0 else "#5a4f55"}"/>')
    b.append('<path d="M730,520 l20,24 l40,-50" stroke="#ffffff" stroke-width="12" fill="none" stroke-linecap="round"/>')
    b.append(text(960, 740, "almost 1 in 3 turned out better than expected", 46, "#f2d9b0", weight=800))
    b.append(text(960, 1040, S3, 30, "#8a8fb0", weight=700))
    return svg_doc("".join(b))


def channel_cta() -> str:
    b = [bathroom(), steam(0.5), '<rect width="1920" height="1080" fill="#14161a" opacity="0.55"/>',
         text(960, 470, "Stories like this one,", 70, LIGHT, weight=900), text(960, 570, "every week", 70, "#f2d9b0", weight=900)]
    return svg_doc("".join(b))


def limits() -> str:
    b = ['<rect width="1920" height="1080" fill="#e9dccb"/>', text(960, 160, "Honest limits", 72, INK, weight=900)]
    for k, t in enumerate(["Small studies", "Mostly college students", "Based on what people wrote down", "Worry study: people with an anxiety disorder"]):
        y = 320 + k * 150
        b.append(card(380, y - 70, 1160, 110) + text(960, y + 5, t, 46, INK, weight=800))
    return svg_doc("".join(b))


def not_tested() -> str:
    b = [f'<rect width="1920" height="1080" fill="{DARK}"/>', text(960, 200, "Not tested in these studies:", 60, LIGHT, weight=900),
         card(260, 380, 560, 260, fill="#f6f1ea"), text(540, 530, "Rehearsing", 54, INK, weight=900),
         card(1100, 380, 560, 260, fill="#f6f1ea"), text(1380, 510, "A better real", 46, INK, weight=900), text(1380, 570, "conversation?", 46, INK, weight=900),
         '<path d="M850,510 L1060,510 m-50,-40 l50,40 l-50,40" stroke="#f2d9b0" stroke-width="16" fill="none"/>', text(955, 470, "?", 90, EMBER, weight=900)]
    return svg_doc("".join(b))


# ----------------------------------------------------------------------------------- reflection
def three_things() -> str:
    b = [train_car(), clip_below(up(NOAH, 600, 640, 1.05, "smile"), 1080, "tt"),
         '<rect x="1060" y="200" width="680" height="160" rx="80" fill="#14161a" opacity="0.88"/>', text(1400, 300, "Three small things", 56, LIGHT, weight=900)]
    return svg_doc("".join(b))


def tip_rehearse() -> str:
    b = ['<rect width="1920" height="1080" fill="#e9dccb"/>', text(960, 160, "1. Rehearsing or replaying?", 64, INK, weight=900),
         f'<path d="M400,560 L900,560 m-80,-70 l80,70 l-80,70" stroke="#8aa37b" stroke-width="34" fill="none" stroke-linecap="round"/>',
         text(650, 720, "coming up: can help", 44, INK, weight=800),
         '<path d="M1460,640 a140,140 0 1 1 -50,-110" stroke="#c0503a" stroke-width="34" fill="none" stroke-linecap="round"/>',
         text(1380, 860, "round 12: step out", 44, INK, weight=800)]
    return svg_doc("".join(b))


def tip_lines() -> str:
    b = ['<rect width="1920" height="1080" fill="#e9dccb"/>', text(960, 140, "2. Give them better lines", 64, INK, weight=900),
         up(NOAH, 560, 700, 1.0, "calm"), ghost(LAUREN, 1360, 700, 1.0, "smile", op=0.55),
         bubble_big(1020, 230, 680, 140, ["I've been worried too."], size=46, tail=(1300, 440))]
    return svg_doc("".join(b))


def tip_sticky() -> str:
    b = ['<rect width="1920" height="1080" fill="#d9cfc2"/>', text(960, 140, "3. Write down the one sentence", 64, INK, weight=900),
         '<g transform="rotate(-4 960 560)"><rect x="640" y="280" width="640" height="560" fill="#f2d16b"/>',
         text(960, 520, "It's too much", 60, INK, weight=900), text(960, 600, "for one person.", 60, INK, weight=900), '</g>']
    return svg_doc("".join(b))


def professional() -> str:
    b = ['<rect width="1920" height="1080" fill="#e9dccb"/>', '<rect y="820" width="1920" height="260" fill="#c9b8a4"/>',
         '<rect x="560" y="560" width="260" height="260" rx="40" fill="#8aa37b"/><rect x="1100" y="560" width="260" height="260" rx="40" fill="#8aa37b"/>',
         '<circle cx="960" cy="400" r="200" fill="url(#glow)" opacity="0.4"/>', caption_bar("You don't have to sort it out alone")]
    return svg_doc("".join(b))


# ----------------------------------------------------------------------------------- conclusion
def shower_saturday() -> str:
    b = [bathroom(), steam(0.35), clip_below(up(NOAH, 760, 600, 1.15, "strain"), 1080, "ss"),
         ghost(OTHER, 1380, 620, 1.0, "sad", op=0.35), thought_bubble(1380, 200, "About the heating...", w=380),
         text(960, 1010, "Saturday morning", 44, INK, weight=900)]
    return svg_doc("".join(b))


def let_go() -> str:
    b = [bathroom(), steam(0.5), clip_below(up(NOAH, 760, 600, 1.15, "laugh"), 1080, "lg"), ghost(OTHER, 1380, 620, 1.0, "calm", op=0.08),
         caption_bar("The real conversation is often kinder")]
    return svg_doc("".join(b))


def end_card() -> str:
    b = ['<rect width="1920" height="1080" fill="url(#wall_day)"/>', '<circle cx="960" cy="520" r="420" fill="url(#glow)" opacity="0.3"/>',
         up(MAYA, 960, 640, 1.1, "sad"), stain(960, 640, 1.1, 1.1),
         text(960, 140, "Nobody Noticed As Much As You Think", 56, LIGHT, weight=900)]
    return svg_doc("".join(b))


SCENES = {n: f for n, f in globals().items() if callable(f) and n in {
    "shower_win", "ghost_speechless", "never_happened", "why_bubbles", "diary_peek", "viewer_bed", "viewer_car", "dramatic",
    "invite", "two_jobs", "train_rehearse", "train_furious", "bed_1am", "spring_meeting", "replay_win", "countdown",
    "ii_title", "diaries_study", "rehearsal_bar", "before_after", "versions", "roommate", "email_draft", "email_deleted",
    "probe_study", "mind_future", "inner_speech", "planning", "mind_getting_ready", "twenty_lines", "me_them", "conflict_link",
    "replay_loop", "rehearse_vs_replay", "friday_door", "lauren_first", "lines_fall", "lauren_notes", "truth", "easy_talk",
    "worry_journal", "guess_worry", "nine_in_ten", "better_than", "channel_cta", "limits", "not_tested", "three_things",
    "tip_rehearse", "tip_lines", "tip_sticky", "professional", "shower_saturday", "let_go", "end_card"}}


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
    render_all(root / "data" / "projects" / "why-we-imagine-fake-scenarios" / "visuals" / "illustrations", sys.argv[1:] or None)
