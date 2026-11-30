"""Illustrations for 'Why We Stay Up Late When We're Exhausted' (16:9). Original artwork for The Human Side.

Run:  python stories/why_we_stay_up_late.py [scene ...]  -> PNGs in the project's visuals/illustrations/
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.illustration_kit import (EMBER, Person, _esc, _person, couch, figure,  # noqa: E402
                                      render_svg, room, speech_bubble, svg_doc, thought_bubble)

LENA = dict(shirt="#7a6fa8", skin="#e3b48c", hair="#3b2618", hair_style="bun", pants="#3a3f4f", shoes="#2a2420")
SON = dict(shirt="#d9a441", skin="#e3b48c", hair="#3b2618", hair_style="short", pants="#5b6b8c", shoes="#2a2420")
BOSS = dict(shirt="#5b6b8c", skin="#c68a5e", hair="#1f1611", hair_style="short", pants="#2f3444", shoes="#2a2420")
VIEWER = dict(shirt="#5f8f8b", skin="#8d5a3b", hair="#1c1410", hair_style="curly", pants="#4a3f45", shoes="#2a2420")
RES_A = dict(shirt="#8aa37b", skin="#f1c9a5", hair="#a0522d", hair_style="long")
RES_B = dict(shirt="#c9736b", skin="#c68a5e", hair="#1f1611", hair_style="short")
INK = "#2a2420"
LIGHT = "#f2e6d8"
MUTED = "#8a6d58"
NIGHT = "#161a22"
NOTE = "The direction of the pattern, not real data"


# ----------------------------------------------------------------------------------- helpers
def up(p: dict, x: float, y: float, s: float, face: str) -> str:
    return _person(Person(x, y, s, p["shirt"], p["skin"], p["hair"], p["hair_style"], face))


def text(x, y, t, size=40, col=INK, anchor="middle", weight=800) -> str:
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Nunito" font-weight="{weight}" '
            f'font-size="{size}" fill="{col}">{_esc(t)}</text>')


def card(x, y, w, h, fill="#f6f1ea", stroke="#d9cfc2") -> str:
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="26" fill="{fill}" stroke="{stroke}" stroke-width="4"/>'


def clock(x, y, t, s=1.0, dark=True) -> str:
    """Digital bedside clock centered at (x, y)."""
    w, h = 300 * s, 130 * s
    return (f'<rect x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}" rx="{22 * s}" fill="{"#0e1015" if dark else "#3a2f28"}"/>'
            f'<rect x="{x - w / 2 + 12 * s}" y="{y - h / 2 + 12 * s}" width="{w - 24 * s}" height="{h - 24 * s}" rx="{14 * s}" fill="#1b1f27"/>'
            f'<text x="{x}" y="{y + 26 * s}" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="{78 * s}" fill="#ff8a5c">{_esc(t)}</text>')


def wall_clock(x, y, r, h, m, col=INK) -> str:
    import math
    ah = math.radians((h % 12 + m / 60) * 30 - 90)
    am = math.radians(m * 6 - 90)
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="#f6f1ea" stroke="{col}" stroke-width="{r * 0.09}"/>'
            f'<line x1="{x}" y1="{y}" x2="{x + r * 0.5 * math.cos(ah)}" y2="{y + r * 0.5 * math.sin(ah)}" stroke="{col}" stroke-width="{r * 0.09}" stroke-linecap="round"/>'
            f'<line x1="{x}" y1="{y}" x2="{x + r * 0.75 * math.cos(am)}" y2="{y + r * 0.75 * math.sin(am)}" stroke="{col}" stroke-width="{r * 0.06}" stroke-linecap="round"/>')


def clip_below(svg: str, y: float, cid: str) -> str:
    """Hide everything below y (e.g. a body behind a couch seat or desk)."""
    return (f'<defs><clipPath id="{cid}"><rect width="1920" height="{y}"/></clipPath></defs>'
            f'<g clip-path="url(#{cid})">{svg}</g>')


def clip_circle(svg: str, cx: float, cy: float, r: float, cid: str) -> str:
    return (f'<defs><clipPath id="{cid}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath></defs>'
            f'<g clip-path="url(#{cid})">{svg}</g>')


def held_phone(x, y, s=1.0, glow=True, strong=False) -> str:
    g = (f'<circle cx="{x}" cy="{y - 60 * s}" r="{(260 if strong else 110) * s}" fill="url(#glow)" opacity="{0.75 if strong else 0.5}"/>'
         if glow else "")
    return (g + f'<rect x="{x - 38 * s}" y="{y - 70 * s}" width="{76 * s}" height="{130 * s}" rx="{12 * s}" fill="#14161a"/>'
            f'<rect x="{x - 30 * s}" y="{y - 60 * s}" width="{60 * s}" height="{108 * s}" rx="{8 * s}" fill="#dfe9f2"/>')


def bedroom(lit: float = 0.0) -> str:
    """Dark bedroom with window, nightstand and bed (bed top at y=700)."""
    out = [f'<rect width="1920" height="1080" fill="{NIGHT}"/>',
           '<rect x="1380" y="150" width="340" height="360" rx="8" fill="#1b2638" stroke="#2c2a33" stroke-width="16"/>'
           '<line x1="1550" y1="150" x2="1550" y2="510" stroke="#2c2a33" stroke-width="12"/>'
           '<circle cx="1640" cy="240" r="30" fill="#f4ead8" opacity="0.8"/><circle cx="1654" cy="230" r="27" fill="#1b2638"/>',
           # headboard + bed
           '<rect x="360" y="420" width="1000" height="300" rx="40" fill="#2d2f3b"/>',
           '<rect x="320" y="690" width="1080" height="260" rx="30" fill="#252733"/>',
           # nightstand
           '<rect x="1430" y="700" width="250" height="250" rx="14" fill="#2a2520"/>']
    if lit:
        out.append(f'<rect width="1920" height="1080" fill="#ffcf8f" opacity="{lit}"/>')
    return "".join(out)


def in_bed(face="sad", phone=True, x=860) -> str:
    """Lena sitting up in bed against the pillow, blanket over her lap."""
    out = ['<rect x="560" y="470" width="600" height="190" rx="70" fill="#d9d3e6" opacity="0.35"/>',  # pillow
           up(LENA, x, 640, 1.0, face)]
    if phone:
        out.append(held_phone(x, 760, 1.05, strong=True))
    out.append('<path d="M330,760 Q860,700 1390,760 L1390,950 L330,950 Z" fill="#4b4f72"/>'
               '<path d="M330,760 Q860,700 1390,760" stroke="#5d6188" stroke-width="14" fill="none"/>')
    return "".join(out)


def kitchen(night=False) -> str:
    wall = "url(#wall_night)" if night else "#e9dccb"
    return (f'<rect width="1920" height="1080" fill="{wall}"/>'
            '<rect y="640" width="1920" height="440" fill="#b48a66"/><rect y="620" width="1920" height="40" fill="#d9cfc2"/>'
            '<rect x="1240" y="150" width="420" height="360" rx="8" fill="#a9c3d6" stroke="#8a6d58" stroke-width="16"/>'
            '<line x1="1450" y1="150" x2="1450" y2="510" stroke="#8a6d58" stroke-width="12"/>'
            '<rect x="140" y="160" width="520" height="170" rx="10" fill="#c9a27e"/><line x1="400" y1="160" x2="400" y2="330" stroke="#a8835f" stroke-width="6"/>')


def office() -> str:
    return ('<rect width="1920" height="1080" fill="#e4ddd2"/><rect y="860" width="1920" height="220" fill="#b9ad9d"/>'
            '<rect x="120" y="150" width="520" height="380" rx="8" fill="#a9c3d6" stroke="#9a8b7a" stroke-width="14"/>'
            '<rect x="1500" y="170" width="260" height="190" rx="8" fill="#f6f1ea" stroke="#9a8b7a" stroke-width="8"/>'
            '<path d="M1530,330 l50,-60 l40,30 l60,-90 l50,40" stroke="#c9736b" stroke-width="8" fill="none"/>')


def desk(x, y, w) -> str:
    return (f'<rect x="{x}" y="{y}" width="{w}" height="30" rx="8" fill="#8a6d58"/>'
            f'<rect x="{x + 30}" y="{y + 30}" width="24" height="{1080 - y}" fill="#6b5240"/>'
            f'<rect x="{x + w - 54}" y="{y + 30}" width="24" height="{1080 - y}" fill="#6b5240"/>')


def laptop(x, y, s=1.0) -> str:
    return (f'<rect x="{x - 170 * s}" y="{y - 220 * s}" width="{340 * s}" height="220" rx="12" fill="#2a2f3a"/>'
            f'<rect x="{x - 150 * s}" y="{y - 200 * s}" width="{300 * s}" height="180" fill="#dfe9f2"/>'
            + "".join(f'<rect x="{x - 130 * s}" y="{y - 180 * s + k * 36}" width="{(260 - k * 40) * s}" height="16" rx="8" fill="#a9b6c6"/>' for k in range(4))
            + f'<rect x="{x - 210 * s}" y="{y}" width="{420 * s}" height="20" rx="8" fill="#3a3f4f"/>')


def mug(x, y, s=1.0, steam=True) -> str:
    st = (f'<path d="M{x - 15 * s},{y - 90 * s} q-15,-25 0,-50 q15,-25 0,-50 M{x + 20 * s},{y - 90 * s} q-15,-25 0,-50 q15,-25 0,-50" '
          f'stroke="#f2e6d8" stroke-width="{6 * s}" fill="none" opacity="0.7"/>') if steam else ""
    return (st + f'<rect x="{x - 45 * s}" y="{y - 80 * s}" width="{90 * s}" height="{90 * s}" rx="{14 * s}" fill="{EMBER}"/>'
            f'<path d="M{x + 45 * s},{y - 60 * s} q40,0 40,30 q0,30 -40,30" stroke="{EMBER}" stroke-width="{12 * s}" fill="none"/>')


def tv_glow(x, y, w=560, h=330) -> str:
    """A generic screen (no logos)."""
    return (f'<circle cx="{x + w / 2}" cy="{y + h / 2}" r="{w * 0.75}" fill="#9fc0ff" opacity="0.08"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#101318"/>'
            f'<rect x="{x + 16}" y="{y + 16}" width="{w - 32}" height="{h - 32}" rx="8" fill="#5b7aa8"/>'
            f'<circle cx="{x + w * 0.35}" cy="{y + h * 0.45}" r="{h * 0.18}" fill="#f6d28b" opacity="0.8"/>'
            f'<path d="M{x + 16},{y + h - 16} L{x + w * 0.4},{y + h * 0.55} L{x + w * 0.65},{y + h * 0.8} L{x + w * 0.8},{y + h * 0.65} L{x + w - 16},{y + h - 16} Z" fill="#3e5a82"/>')


def living_room(night=True, lamp=True) -> str:
    return room(night=night, window_x=1480, lamp=lamp)


def on_couch(face="calm", phone=False, x=960) -> str:
    out = [couch(560, 860, 800), clip_below(up(LENA, x, 640, 0.95, face), 790, 'cc')]
    if phone:
        out.append(held_phone(x, 760, 1.0))
    out.append(f'<rect x="600" y="760" width="720" height="60" rx="26" fill="#46546f"/>')  # seat edge over the lap
    return "".join(out)


def owl(x, y, s=1.0) -> str:
    return (f'<g transform="translate({x} {y}) scale({s})">'
            '<ellipse cx="0" cy="40" rx="90" ry="120" fill="#8a6d58"/><ellipse cx="0" cy="70" rx="58" ry="80" fill="#c9a27e"/>'
            '<path d="M-80,-50 L-60,-120 L-30,-70 Z M80,-50 L60,-120 L30,-70 Z" fill="#8a6d58"/>'
            '<circle cx="-36" cy="-30" r="34" fill="#f6f1ea"/><circle cx="36" cy="-30" r="34" fill="#f6f1ea"/>'
            '<circle cx="-36" cy="-30" r="15" fill="#14161a"/><circle cx="36" cy="-30" r="15" fill="#14161a"/>'
            '<path d="M-12,0 L12,0 L0,24 Z" fill="#e0a37a"/></g>')


def check(x, y, s=1.0, col=EMBER) -> str:
    return f'<path d="M{x - 30 * s},{y} l{22 * s},{26 * s} l{44 * s},{-52 * s}" stroke="{col}" stroke-width="{12 * s}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'


def caption_bar(t) -> str:
    return f'<rect x="0" y="990" width="1920" height="90" fill="{INK}" opacity="0.85"/>' + text(960, 1050, t, 40, LIGHT, weight=900)


# ----------------------------------------------------------------------------------- hook / situation
def bed_phone() -> str:
    b = [bedroom(), in_bed("sad"), clock(1555, 760, "1:14", 0.8)]
    return svg_doc("".join(b))


def swipe() -> str:
    """Close-up: a generic short-video feed, thumb swiping up."""
    b = [f'<rect width="1920" height="1080" fill="{NIGHT}"/><circle cx="960" cy="520" r="520" fill="url(#glow)" opacity="0.28"/>',
         '<rect x="664" y="24" width="592" height="1040" rx="80" fill="#14161a"/><rect x="684" y="44" width="552" height="1000" rx="64" fill="#3e5a82"/>',
         '<circle cx="960" cy="430" r="150" fill="#f6d28b" opacity="0.85"/><path d="M684,700 L860,520 L1010,660 L1100,580 L1236,700 L1236,1044 L684,1044 Z" fill="#2f4668"/>',
         '<rect x="724" y="880" width="300" height="22" rx="11" fill="#f6f1ea" opacity="0.8"/><rect x="724" y="920" width="200" height="22" rx="11" fill="#f6f1ea" opacity="0.6"/>',
         '<path d="M960,300 l0,-150 m-50,50 l50,-50 l50,50" stroke="#ffffff" stroke-width="14" fill="none" stroke-linecap="round" opacity="0.85"/>',
         f'<ellipse cx="1240" cy="1010" rx="120" ry="160" fill="{LENA["skin"]}"/><ellipse cx="1110" cy="900" rx="44" ry="80" fill="{LENA["skin"]}" transform="rotate(-25 1110 900)"/>']
    return svg_doc("".join(b))


def one_more() -> str:
    b = [bedroom(), in_bed("calm"), clock(1555, 760, "1:15", 0.8),
         thought_bubble(1130, 220, "Just one more.", w=440, tail_to=(900, 470))]
    return svg_doc("".join(b))


def ten_oclock() -> str:
    b = [living_room(), on_couch("smile"), wall_clock(960, 200, 80, 10, 0, "#f2e6d8"),
         thought_bubble(1450, 620, "Tonight: bed at eleven.", w=520, tail_to=(1060, 520))]
    return svg_doc("".join(b))


def nothing_stopping() -> str:
    b = ['<rect width="1920" height="1080" fill="#efe6da"/>', text(960, 150, "Nothing was stopping her.", 64, INK, weight=900)]
    items = [("no baby crying", "crib"), ("no deadline", "doc"), ("no one waiting", "door")]
    for k, (lab, icon) in enumerate(items):
        x = 400 + k * 560
        b.append(card(x - 220, 240, 440, 560))
        if icon == "crib":
            b.append(f'<rect x="{x - 120}" y="400" width="240" height="140" rx="16" fill="none" stroke="{MUTED}" stroke-width="12"/>'
                     + "".join(f'<line x1="{x - 80 + i * 40}" y1="400" x2="{x - 80 + i * 40}" y2="540" stroke="{MUTED}" stroke-width="8"/>' for i in range(5))
                     + text(x + 110, 380, "z z", 46, "#a39686", weight=900))
        elif icon == "doc":
            b.append(f'<rect x="{x - 90}" y="340" width="180" height="230" rx="14" fill="#ffffff" stroke="{MUTED}" stroke-width="8"/>'
                     + "".join(f'<rect x="{x - 60}" y="{380 + i * 40}" width="120" height="14" rx="7" fill="#cfc6b8"/>' for i in range(4)))
        else:
            b.append(f'<rect x="{x - 90}" y="320" width="180" height="270" rx="10" fill="#c9a27e" stroke="{MUTED}" stroke-width="8"/>'
                     f'<circle cx="{x + 55}" cy="460" r="12" fill="{MUTED}"/>')
        b.append(text(x, 700, lab, 42, INK, weight=900))
    return svg_doc("".join(b))


def clocks() -> str:
    b = [f'<rect width="1920" height="1080" fill="{NIGHT}"/>']
    for k, (h, lab) in enumerate([(11, "11:00"), (0, "12:00"), (1, "1:00")]):
        x = 420 + k * 540
        b.append(f'<g opacity="{1 - k * 0.12}">' + wall_clock(x, 480, 170, h, 0, "#2a2420") + '</g>')
        b.append(text(x, 760, lab, 64, LIGHT if k < 2 else "#ff8a5c", weight=900))
    b.append(f'<path d="M640,480 l90,0 m-26,-26 l26,26 l-26,26 M1180,480 l90,0 m-26,-26 l26,26 l-26,26" stroke="#8a7e74" stroke-width="10" fill="none" stroke-linecap="round"/>')
    return svg_doc("".join(b))


def you_know() -> str:
    """A viewer stand-in on the couch, a small voice: go to sleep."""
    b = [living_room(), couch(560, 860, 800), clip_below(up(VIEWER, 960, 640, 0.95, "sad"), 790, "cv"), held_phone(960, 760, 1.0),
         '<rect x="600" y="760" width="720" height="60" rx="26" fill="#46546f"/>',
         thought_bubble(1450, 300, "Go to sleep. You'll regret this.", w=560, tail_to=(1050, 520))]
    return svg_doc("".join(b))


def question() -> str:
    b = [f'<rect width="1920" height="1080" fill="{NIGHT}"/>', '<circle cx="960" cy="640" r="360" fill="url(#glow)" opacity="0.22"/>',
         '<rect x="560" y="560" width="800" height="300" rx="40" fill="#2d2f3b"/><rect x="520" y="760" width="880" height="190" rx="30" fill="#252733"/>',
         '<rect x="640" y="640" width="300" height="110" rx="50" fill="#d9d3e6" opacity="0.4"/>',
         text(960, 220, "Why do we push sleep away?", 72, LIGHT, weight=900),
         text(960, 310, "…even when it's right there", 46, "#d9cfc2")]
    return svg_doc("".join(b))


# ----------------------------------------------------------------------------------- story: the day
def morning() -> str:
    b = [kitchen(), figure(700, 1000, 0.85, LENA, face="strain", arms="carry"),
         f'<path d="M560,520 q-30,40 0,70 l90,0 q20,-30 0,-70 z" fill="#c0503a"/>',  # the found shoe in her hands
         figure(1180, 1000, 0.55, SON, face="smile", arms="down"),
         clock(1500, 300, "6:30", 0.8, dark=False)]
    b.append(thought_bubble(380, 240, "Where's the other shoe?!", w=460))
    return svg_doc("".join(b))


def train() -> str:
    b = ['<rect width="1920" height="1080" fill="#cfd8e3"/><rect y="760" width="1920" height="320" fill="#9a9a9a"/>',
         '<rect y="740" width="1920" height="30" fill="#e8c547"/>',
         '<rect x="700" y="260" width="1300" height="480" rx="60" fill="#5b6b8c"/>']
    for k in range(4):
        b.append(f'<rect x="{780 + k * 290}" y="340" width="220" height="180" rx="18" fill="#a9c3d6"/>')
    b.append('<rect x="1080" y="400" width="200" height="340" rx="10" fill="#3a4766"/>')
    b.append(figure(560, 1000, 0.8, LENA, face="strain", arms="down"))
    b.append('<path d="M330,640 l-120,0 M350,720 l-160,0 M330,800 l-110,0" stroke="#8a8f99" stroke-width="12" stroke-linecap="round"/>')
    b.append(caption_bar("seconds to spare"))
    return svg_doc("".join(b))


def manager() -> str:
    b = [office(), desk(200, 840, 1520), laptop(1250, 840, 0.9)]
    b.append(clip_below(up(BOSS, 560, 600, 0.95, "smile") + up(LENA, 1250, 640, 0.95, "strain"), 840, "cb"))
    b.append('<rect x="250" y="800" width="660" height="60" fill="#8a6d58"/>')
    b.append(speech_bubble(330, 220, "Small change of plan!") + speech_bubble(1120, 260, "Sure, no problem.", tail="down-right"))
    return svg_doc("".join(b))


def lunch_emails() -> str:
    b = [office(), desk(500, 840, 1000), clip_below(up(LENA, 960, 560, 0.95, "sad"), 840, "cl"), laptop(960, 840, 0.75),
         '<rect x="500" y="840" width="1000" height="30" rx="8" fill="#8a6d58"/>',
         '<path d="M140,520 q120,-80 240,-40 q120,40 240,-20" stroke="#8aa37b" stroke-width="14" fill="none"/>',
         '<circle cx="520" cy="230" r="50" fill="#fff4dc"/>',
         thought_bubble(1460, 300, "A walk would be nice…", w=480, tail_to=(1040, 520)),
         clock(1650, 620, "12:30", 0.6, dark=False)]
    return svg_doc("".join(b))


def bakery() -> str:
    b = ['<rect width="1920" height="1080" fill="#d9c7b2"/><rect y="860" width="1920" height="220" fill="#9a8b7a"/>',
         '<rect x="200" y="160" width="1000" height="640" rx="12" fill="#6b5240"/>',
         '<rect x="240" y="200" width="920" height="560" rx="8" fill="#f3d9b8"/>',
         '<path d="M200,160 L1200,160 L1150,90 L250,90 Z" fill="#c0503a"/>']
    for r in range(2):
        b.append(f'<rect x="270" y="{440 + r * 190}" width="860" height="16" fill="#c9a27e"/>')
        for c in range(5):
            x = 340 + c * 170
            y = 420 + r * 190
            b.append(f'<path d="M{x - 55},{y} q55,-80 110,0 z" fill="#d9a441"/>' if (r + c) % 2 else
                     f'<circle cx="{x}" cy="{y - 30}" r="36" fill="#e0a37a"/><circle cx="{x}" cy="{y - 30}" r="12" fill="#f3d9b8"/>')
    b.append(figure(1500, 960, 0.8, LENA, face="calm", arms="down"))
    b.append(thought_bubble(1520, 200, "Maybe not.", w=360))
    return svg_doc("".join(b))


def evening_list() -> str:
    b = ['<rect width="1920" height="1080" fill="#efe6da"/>', card(560, 120, 800, 860)]
    b.append(text(960, 220, "After work", 56, INK, weight=900))
    for k, t in enumerate(["dinner", "homework", "the dishes", "call Mom", "the laundry"]):
        y = 330 + k * 120
        b.append(f'<rect x="680" y="{y - 40}" width="60" height="60" rx="10" fill="#ffffff" stroke="{MUTED}" stroke-width="6"/>'
                 + check(710, y - 6, 0.8) + text(790, y + 6, t, 46, INK, anchor="start"))
    return svg_doc("".join(b))


def couch_quiet() -> str:
    b = [living_room(), on_couch("calm"), wall_clock(960, 200, 80, 9, 40, "#f2e6d8"),
         thought_bubble(1450, 560, "Nobody needs anything from me.", w=520, tail_to=(1060, 520))]
    return svg_doc("".join(b))


# ----------------------------------------------------------------------------------- insight 1
def name_card() -> str:
    b = ['<rect width="1920" height="1080" fill="#1d222c"/>']
    b.append(text(960, 180, "Online:", 44, "#a39686"))
    b.append(text(960, 290, "“revenge bedtime procrastination”", 70, "#ff8a5c", weight=900))
    b.append(f'<path d="M960,370 l0,160 m-40,-40 l40,40 l40,-40" stroke="#8a7e74" stroke-width="10" fill="none" stroke-linecap="round"/>')
    b.append(text(960, 640, "Researchers:", 44, "#a39686"))
    b.append(text(960, 750, "bedtime procrastination", 76, LIGHT, weight=900))
    return svg_doc("".join(b))


def definition() -> str:
    b = ['<rect width="1920" height="1080" fill="#e9e4dc"/><rect y="880" width="1920" height="200" fill="#cfc6b8"/>', card(360, 140, 1200, 720)]
    b.append(text(960, 280, "Bedtime procrastination", 64, INK, weight=900))
    b.append(f'<rect x="660" y="320" width="600" height="6" rx="3" fill="{EMBER}"/>')
    b.append(text(960, 430, "going to bed later than you intended,", 46, INK))
    b.append(text(960, 500, "when nothing outside you is stopping you", 46, INK))
    b.append(text(960, 650, "Kroese, De Ridder, Evers & Adriaanse (2014)", 38, INK))
    b.append(text(960, 710, "Frontiers in Psychology", 34, MUTED))
    return svg_doc("".join(b))


def survey() -> str:
    b = ['<rect width="1920" height="1080" fill="#efe6da"/>']
    b.append(text(960, 140, "A survey of 177 adults", 62, INK, weight=900))
    b.append(text(960, 210, "More bedtime procrastination went with…", 42, "#5a4f55"))
    for k, (t, icon) in enumerate([("fewer hours of sleep", "bed"), ("feeling short of sleep", "zz"), ("tiredness during the day", "yawn")]):
        x = 400 + k * 560
        b.append(card(x - 230, 280, 460, 460))
        if icon == "bed":
            b.append(f'<rect x="{x - 130}" y="440" width="260" height="90" rx="20" fill="#4b4f72"/><rect x="{x - 130}" y="400" width="80" height="60" rx="20" fill="#d9d3e6"/>'
                     + text(x + 40, 400, "↓", 80, EMBER, weight=900))
        elif icon == "zz":
            b.append(text(x, 520, "z z z", 100, "#a39686", weight=900))
        else:
            b.append(clip_below(up(LENA, x, 540, 0.6, "sad"), 630, "cs"))
        b.append(text(x, 690, t, 36, INK, weight=900))
    b.append(text(960, 860, "A link, not cause and effect", 52, EMBER, weight=900))
    b.append(text(960, 930, "staying up ⇄ being tired", 40, "#5a4f55"))
    return svg_doc("".join(b))


def stopping() -> str:
    """Energy drains over the day; the stopping decision comes last."""
    b = ['<rect width="1920" height="1080" fill="#1d222c"/>']
    b.append(text(960, 140, "The hard part isn't sleep. It's stopping.", 60, LIGHT, weight=900))
    labs = ["7 a.m.", "noon", "6 p.m.", "11 p.m."]
    for k, lab in enumerate(labs):
        x = 360 + k * 400
        lvl = [1.0, 0.7, 0.42, 0.15][k]
        b.append(f'<rect x="{x - 80}" y="320" width="160" height="440" rx="24" fill="none" stroke="#d9cfc2" stroke-width="10"/>'
                 f'<rect x="{x - 30}" y="296" width="60" height="26" rx="6" fill="#d9cfc2"/>'
                 f'<rect x="{x - 62}" y="{338 + 404 * (1 - lvl)}" width="124" height="{404 * lvl}" rx="14" fill="{EMBER if k < 3 else "#c0503a"}"/>')
        b.append(text(x, 840, lab, 42, LIGHT, weight=900))
    b.append(text(1560, 930, "← the bedtime decision", 38, "#ff8a5c", weight=900))
    return svg_doc("".join(b))


# ----------------------------------------------------------------------------------- insight 2
def interviews() -> str:
    b = ['<rect width="1920" height="1080" fill="#e9e4dc"/><rect y="860" width="1920" height="220" fill="#cfc6b8"/>']
    b.append(clip_below(up(RES_B, 560, 620, 0.95, "smile") + up(VIEWER, 1360, 620, 0.95, "calm"), 820, "ci"))
    b.append(desk(300, 820, 1320))
    b.append('<rect x="880" y="770" width="160" height="50" rx="8" fill="#3a3f4f"/><circle cx="960" cy="795" r="12" fill="#c0503a"/>')
    b.append('<rect x="440" y="760" width="180" height="60" rx="6" fill="#ffffff" transform="rotate(-6 530 790)"/>')
    b.append(text(960, 140, "17 interviews · the Netherlands", 56, INK, weight=900))
    b.append(text(960, 210, "Nauts, Kamphorst, Stut, De Ridder & Anderson (2019)", 34, MUTED))
    return svg_doc("".join(b))


def three_patterns() -> str:
    b = ['<rect width="1920" height="1080" fill="#efe6da"/>']
    icons = ["crown", "clock", "eye"]
    for k, (lab, sub) in enumerate([("a choice", "deliberate"), ("lost time", "mindless"), ("“can't sleep anyway”", "strategic")]):
        x = 400 + k * 560
        b.append(card(x - 230, 200, 460, 640))
        if icons[k] == "crown":
            b.append(mug(x, 470, 1.4))
        elif icons[k] == "clock":
            b.append(wall_clock(x, 420, 110, 1, 40))
        else:
            b.append(f'<ellipse cx="{x}" cy="420" rx="120" ry="70" fill="#ffffff" stroke="{INK}" stroke-width="10"/><circle cx="{x}" cy="420" r="40" fill="{INK}"/>')
        b.append(text(x, 660, lab, 44, INK, weight=900) + text(x, 730, sub, 34, MUTED))
    return svg_doc("".join(b))


def deserved() -> str:
    b = [living_room(), on_couch("smile"), mug(1180, 800, 0.9, steam=True),
         thought_bubble(1400, 280, "I deserved it.", w=420, tail_to=(1040, 520))]
    return svg_doc("".join(b))


def protest() -> str:
    """The day's obligations on one side, her small evening on the other."""
    b = ['<rect width="1920" height="1080" fill="#3a3f4f"/>']
    b.append('<rect x="0" y="0" width="1100" height="1080" fill="#5a4f55"/>')
    items = ["manager", "emails", "train", "dishes", "homework", "laundry", "call Mom"]
    for k, t in enumerate(items):
        x = 180 + (k % 3) * 330
        y = 200 + (k // 3) * 240
        b.append(f'<rect x="{x - 140}" y="{y - 60}" width="280" height="110" rx="22" fill="#8a7e74"/>' + text(x, y + 14, t, 38, LIGHT, weight=900))
    b.append(f'<circle cx="1500" cy="560" r="360" fill="url(#glow)" opacity="0.4"/>')
    b.append(up(LENA, 1500, 700, 0.9, "calm") + mug(1500, 860, 0.8))
    b.append(caption_bar("a quiet protest against a day that belonged to everyone else"))
    return svg_doc("".join(b))


def mindless() -> str:
    b = [room(night=True, window_x=1500, lamp=False), tv_glow(1100, 380, 520, 310)]
    b.append(couch(260, 900, 760) + clip_below(up(LENA, 640, 680, 0.95, "look_right"), 830, "cm")
             + '<rect x="300" y="800" width="680" height="60" rx="26" fill="#46546f"/>')
    b.append(wall_clock(640, 220, 90, 0, 0, "#f2e6d8"))
    b.append(f'<path d="M520,220 a120,120 0 1 1 30,90" stroke="{EMBER}" stroke-width="10" fill="none" stroke-dasharray="18 14"/>')
    b.append(speech_bubble(1120, 210, "Just a quick peek…"))
    return svg_doc("".join(b))


def cant_sleep() -> str:
    b = [bedroom(), in_bed("calm", phone=False), clock(1555, 760, "10:50", 0.8),
         '<rect x="1010" y="560" width="160" height="200" rx="10" fill="#c9736b"/><rect x="1020" y="570" width="140" height="180" fill="#f2e6d8"/>',
         thought_bubble(1150, 230, "I'll just lie awake anyway.", w=520, tail_to=(900, 470))]
    return svg_doc("".join(b))


def mix() -> str:
    b = ['<rect width="1920" height="1080" fill="#1d222c"/>']
    b.append(thought_bubble(520, 420, "I deserve this.", w=480))
    b.append(f'<path d="M820,440 C960,300 1060,600 1160,460" stroke="#8a7e74" stroke-width="10" fill="none" stroke-dasharray="20 14"/>'
             f'<path d="M1150,430 l30,40 l-48,6 z" fill="#8a7e74"/>')
    b.append(thought_bubble(1440, 480, "Wait, how is it one a.m.?", w=520))
    b.append(text(520, 640, "10:00 p.m.", 42, "#d9cfc2") + text(1440, 700, "1:00 a.m.", 42, "#ff8a5c", weight=900))
    return svg_doc("".join(b))


# ----------------------------------------------------------------------------------- insight 3
def held_back() -> str:
    b = ['<rect width="1920" height="1080" fill="#efe6da"/>', text(960, 140, "All the small moments she held back", 58, INK, weight=900)]
    scenes = [("didn't argue", BOSS), ("skipped the walk", None), ("passed the bakery", None)]
    for k, (lab, who) in enumerate(scenes):
        x = 400 + k * 560
        b.append(f'<circle cx="{x}" cy="520" r="230" fill="#f6f1ea" stroke="#d9cfc2" stroke-width="6"/>')
        if k == 0:
            b.append(clip_circle(up(LENA, x, 560, 0.75, "strain"), x, 520, 226, "ch"))
        elif k == 1:
            b.append(f'<path d="M{x - 170},{600} q120,-90 240,-40 q60,20 100,-20" stroke="#8aa37b" stroke-width="16" fill="none"/>'
                     f'<circle cx="{x + 60}" cy="420" r="50" fill="#fff4dc" stroke="#e0a37a" stroke-width="6"/>')
        else:
            b.append(f'<path d="M{x - 80},{560} q80,-120 160,0 z" fill="#d9a441"/>')
        b.append(text(x, 830, lab, 40, INK, weight=900))
    return svg_doc("".join(b))


def resist_study() -> str:
    b = ['<rect width="1920" height="1080" fill="#e9e4dc"/>']
    b.append(text(960, 130, "218 adults looked back on one day", 58, INK, weight=900))
    b.append(text(960, 195, "Kamphorst, Nauts, De Ridder & Anderson (2018)", 34, MUTED))
    slots = ["morning", "midday", "afternoon", "evening"]
    for k, lab in enumerate(slots):
        x = 330 + k * 300
        b.append(card(x - 130, 290, 260, 330))
        n = [2, 3, 4, 5][k]
        for i in range(n):
            b.append(f'<rect x="{x - 90 + i * 34}" y="380" width="14" height="110" rx="6" fill="{INK}"/>')
        b.append(text(x, 580, lab, 34, INK, weight=900))
    b.append(text(800, 690, "desires resisted", 40, "#5a4f55"))
    b.append(f'<path d="M1430,450 l120,0 m-30,-30 l30,30 l-30,30" stroke="{EMBER}" stroke-width="12" fill="none" stroke-linecap="round"/>')
    b.append(f'<circle cx="1700" cy="450" r="150" fill="#1d222c"/><circle cx="1740" cy="410" r="44" fill="#f4ead8"/><circle cx="1756" cy="400" r="40" fill="#1d222c"/>'
             + text(1700, 680, "more bedtime delay", 40, INK, weight=900))
    b.append(text(960, 830, "A small to moderate link", 48, EMBER, weight=900))
    b.append(text(960, 900, "Maybe tired people just remember a harder day.", 38, "#5a4f55"))
    return svg_doc("".join(b))


def owls() -> str:
    b = ['<rect width="1920" height="1080" fill="#1d222c"/>']
    b.append(owl(330, 520, 1.3))
    b.append(text(330, 790, "night owls", 46, LIGHT, weight=900))
    b.append(text(1150, 140, "108 employees · five work days", 54, LIGHT, weight=900))
    b.append(text(1150, 200, "Kühnel, Syrek & Dreher (2018)", 34, "#a39686"))
    for k, (d, h) in enumerate([("Mon", 420), ("Tue", 340), ("Wed", 260), ("Thu", 210), ("Fri", 190)]):
        x = 760 + k * 190
        b.append(f'<rect x="{x - 60}" y="{780 - h}" width="120" height="{h}" rx="14" fill="{EMBER}" opacity="{1 - k * 0.12}"/>'
                 + text(x, 840, d, 38, LIGHT, weight=900))
    b.append(f'<rect x="660" y="780" width="960" height="6" fill="#5a4f55"/>')
    b.append(text(1150, 920, "bedtime delay for night owls: highest early in the week", 34, "#d9cfc2"))
    b.append(text(1150, 980, NOTE, 28, "#a39686", weight=700))
    return svg_doc("".join(b))


def debate() -> str:
    b = ['<rect width="1920" height="1080" fill="#e9e4dc"/><rect y="880" width="1920" height="200" fill="#cfc6b8"/>']
    b.append(up(RES_A, 520, 720, 1.0, "smile") + up(RES_B, 1400, 720, 1.0, "calm"))
    b.append(speech_bubble(300, 280, "A body-clock mismatch?") + speech_bubble(1160, 280, "Self-control matters too.", tail="down-right"))
    b.append(text(960, 160, "Scientists are still working this out", 56, INK, weight=900))
    b.append(text(960, 560, "?", 160, "#a39686", weight=900))
    return svg_doc("".join(b))


def limits() -> str:
    b = ['<rect width="1920" height="1080" fill="#1d222c"/>', text(960, 140, "What this research can't tell us", 58, LIGHT, weight=900)]
    items = [("Mostly surveys", "links, not causes"), ("17 interviews", "one country"), ("Ideas to help", "not tested treatments")]
    for k, (a, c) in enumerate(items):
        x = 400 + k * 560
        b.append(f'<rect x="{x - 230}" y="300" width="460" height="400" rx="26" fill="#2a2f3a" stroke="#5a4f55" stroke-width="4"/>')
        b.append(text(x, 480, a, 44, LIGHT, weight=900) + text(x, 550, c, 34, "#d9cfc2"))
    return svg_doc("".join(b))


# ----------------------------------------------------------------------------------- shift / reflection
def need_real() -> str:
    b = [room(night=True, window_x=1480, lamp=True), '<circle cx="960" cy="560" r="420" fill="url(#glow)" opacity="0.35"/>',
         on_couch("calm"), mug(1180, 800, 0.9)]
    return svg_doc("".join(b))


def tip_earlier() -> str:
    b = ['<rect width="1920" height="1080" fill="#efe6da"/>', text(960, 140, "1. Take your free time earlier", 60, INK, weight=900)]
    hours = ["6 p.m.", "7", "8", "9", "10", "11", "12", "1 a.m."]
    for k, h in enumerate(hours):
        x = 260 + k * 200
        b.append(f'<rect x="{x - 4}" y="470" width="8" height="40" fill="#a39686"/>' + text(x, 570, h, 34, "#5a4f55"))
    b.append(f'<rect x="200" y="486" width="1520" height="10" rx="5" fill="#cfc6b8"/>')
    b.append(f'<rect x="1500" y="360" width="400" height="90" rx="30" fill="#8a7e74" opacity="0.5" stroke-dasharray="14 10" stroke="#5a4f55" stroke-width="4"/>'
             + text(1700, 420, "me time?", 38, "#5a4f55", weight=900))
    b.append(f'<path d="M1500,405 C1250,260 1000,260 820,350" stroke="{EMBER}" stroke-width="10" fill="none" stroke-dasharray="20 14"/>'
             f'<path d="M820,350 l40,-36 l8,46 z" fill="{EMBER}"/>')
    b.append(f'<rect x="660" y="360" width="400" height="90" rx="30" fill="{EMBER}"/>' + text(860, 420, "20 minutes", 40, "#ffffff", weight=900))
    b.append(mug(860, 820, 1.3))
    return svg_doc("".join(b))


def tip_reminder() -> str:
    b = [kitchen(night=True), '<circle cx="960" cy="600" r="380" fill="url(#glow)" opacity="0.25"/>', text(960, 120, "2. Let something outside you remind you", 56, LIGHT, weight=900)]
    b.append('<rect x="560" y="250" width="420" height="620" rx="50" fill="#14161a"/><rect x="576" y="266" width="388" height="588" rx="38" fill="#f6f1ea"/>'
             + text(770, 420, "10:45", 96, INK, weight=900) + f'<rect x="616" y="490" width="308" height="110" rx="26" fill="{EMBER}"/>'
             + text(770, 560, "Time for bed", 40, "#ffffff", weight=900))
    b.append(card(1080, 300, 640, 360) + text(1400, 420, "When it's 10:45,", 42, INK, weight=900)
             + text(1400, 490, "my phone goes on", 42, INK) + text(1400, 560, "the kitchen counter.", 42, INK))
    return svg_doc("".join(b))


def tip_kind() -> str:
    b = [kitchen(), '<circle cx="960" cy="560" r="420" fill="url(#glow)" opacity="0.25"/>',
         figure(960, 1000, 0.85, LENA, face="smile", arms="carry"), mug(960, 640, 0.9),
         text(960, 120, "3. Be kind to yourself in the morning", 56, INK, weight=900)]
    b.append(card(1300, 680, 520, 230) + text(1560, 765, "Awake for a long time", 34, INK, weight=900)
             + text(1560, 815, "most nights?", 34, INK, weight=900) + text(1560, 870, "Talk to a doctor.", 34, EMBER, weight=900))
    return svg_doc("".join(b))


# ----------------------------------------------------------------------------------- conclusion
def balcony() -> str:
    b = ['<rect width="1920" height="1080" fill="#f0b98a"/><rect y="0" width="1920" height="520" fill="#e8a37a"/>',
         '<circle cx="1500" cy="560" r="120" fill="#f8d9a8"/>',
         '<rect y="560" width="1920" height="520" fill="#5a4f55"/>']
    for k, h in enumerate([220, 300, 180, 260, 340, 200]):
        b.append(f'<rect x="{k * 330}" y="{560 - h}" width="250" height="{h}" fill="#6b5a66"/>')
    b.append(up(LENA, 900, 700, 1.0, "smile") + mug(900, 860, 0.9))
    b.append('<rect y="820" width="1920" height="26" fill="#3a2f28"/>'
             + "".join(f'<rect x="{x}" y="820" width="16" height="260" fill="#3a2f28"/>' for x in range(40, 1920, 120)))
    b.append(clock(1640, 180, "8:30", 0.7, dark=False))
    return svg_doc("".join(b))


def note_1045() -> str:
    b = [f'<rect width="1920" height="1080" fill="url(#wall_night)"/><circle cx="960" cy="540" r="480" fill="url(#glow)" opacity="0.3"/>',
         '<rect x="644" y="40" width="632" height="1000" rx="80" fill="#14161a"/><rect x="664" y="60" width="592" height="960" rx="64" fill="#3b4a63"/>',
         text(960, 260, "10:45", 130, "#f6f1ea", weight=900),
         '<rect x="710" y="400" width="500" height="250" rx="34" fill="#f6f1ea"/>',
         text(960, 470, "Note to self", 30, MUTED, weight=900),
         text(960, 535, "You already had your", 36, INK, weight=800), text(960, 585, "time today. Go to sleep.", 36, INK, weight=800)]
    return svg_doc("".join(b))


def counter() -> str:
    b = [kitchen(night=True), '<rect x="0" y="600" width="1920" height="60" fill="#d9cfc2"/>',
         '<rect x="380" y="560" width="110" height="46" rx="10" fill="#14161a"/>',
         figure(1100, 1040, 0.85, LENA, face="smile", arms="down"),
         '<path d="M560,560 l70,-30 M570,600 l80,0" stroke="#a39686" stroke-width="8" stroke-linecap="round"/>']
    return svg_doc("".join(b))


def lights_off() -> str:
    b = [bedroom(), '<rect x="560" y="470" width="600" height="190" rx="70" fill="#d9d3e6" opacity="0.35"/>',
         # sleeping: head on pillow, closed eyes
         f'<circle cx="820" cy="600" r="64" fill="{LENA["skin"]}"/><circle cx="790" cy="540" r="30" fill="{LENA["hair"]}"/>'
         f'<path d="M760,596 Q820,520 884,590 Q850,560 800,566 Z" fill="{LENA["hair"]}"/>'
         f'<path d="M790,612 q12,10 24,0 M836,612 q12,10 24,0" stroke="{INK}" stroke-width="5" fill="none" stroke-linecap="round"/>',
         '<path d="M330,700 Q860,640 1390,700 L1390,950 L330,950 Z" fill="#4b4f72"/>',
         clock(1555, 760, "11:10", 0.8),
         text(1000, 300, "z z", 64, "#8a8fb0", weight=900),
         caption_bar("Not perfect. But better.")]
    return svg_doc("".join(b))


def ending() -> str:
    b = ['<rect width="1920" height="1080" fill="url(#wall_day)"/>', '<circle cx="960" cy="480" r="520" fill="url(#glow)" opacity="0.3"/>',
         text(960, 320, "What was I missing today?", 72, LIGHT, weight=900),
         text(960, 430, "How can I give it to myself a little earlier?", 48, "#f2d9b0", weight=800),
         mug(960, 760, 1.6)]
    return svg_doc("".join(b))


SCENES = {"bed_phone": bed_phone, "swipe": swipe, "one_more": one_more, "ten_oclock": ten_oclock,
          "nothing_stopping": nothing_stopping, "clocks": clocks, "you_know": you_know, "question": question,
          "morning": morning, "train": train, "manager": manager, "lunch_emails": lunch_emails, "bakery": bakery,
          "evening_list": evening_list, "couch_quiet": couch_quiet, "name_card": name_card, "definition": definition,
          "survey": survey, "stopping": stopping, "interviews": interviews, "three_patterns": three_patterns,
          "deserved": deserved, "protest": protest, "mindless": mindless, "cant_sleep": cant_sleep, "mix": mix,
          "held_back": held_back, "resist_study": resist_study, "owls": owls, "debate": debate, "limits": limits,
          "need_real": need_real, "tip_earlier": tip_earlier, "tip_reminder": tip_reminder, "tip_kind": tip_kind,
          "balcony": balcony, "note_1045": note_1045, "counter": counter, "lights_off": lights_off, "ending": ending}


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
    render_all(root / "data" / "projects" / "why-we-stay-up-late" / "visuals" / "illustrations", sys.argv[1:] or None)
