"""Illustrations for 'Why "Just Focus" Doesn't Work (ADHD)' (16:9). Original artwork for The Human Side.

Characters: Ellie (new, green shirt, has an ADHD diagnosis), her boyfriend Ben (new, blue shirt); Lena cameo on the end card.
Run:  python stories/adhd_just_focus.py [scene ...]  -> PNGs in the project's visuals/illustrations/
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.illustration_kit import EMBER, couch, phone_closeup, render_svg, room, speech_bubble, svg_doc, thought_bubble  # noqa: E402
from stories.why_we_stay_up_late import (INK, LENA, LIGHT, MUTED, caption_bar, card, check, clip_below, desk,  # noqa: E402
                                         held_phone, kitchen, laptop, mug, text, up, wall_clock)

ELLIE = dict(shirt="#5f9a7a", skin="#f0c4a0", hair="#7a4a2a", hair_style="long", pants="#3b4a63", shoes="#2a2420")
BEN = dict(shirt="#4f6f9f", skin="#b9825c", hair="#2a1a12", hair_style="curly", pants="#3a3f4f", shoes="#2a2420")
DARK = "#1d222c"
CREAM = "#e9dccb"
S1 = "Beaton, Sirois & Milne (2022), PLOS ONE"
S2 = "Mette (2023), Int. J. Environ. Res. Public Health"
S3 = "Niermann & Scheres (2014), Int. J. Methods Psychiatr. Res."


# ----------------------------------------------------------------------------------- helpers
def home_desk(face="calm", night=False, extra="", coffee=True, hot=True) -> str:
    """Ellie at her desk at home, laptop on the right, mug on the left."""
    out = [room(night=night, window_x=1480, lamp=False), desk(200, 840, 1520), laptop(1250, 840, 0.9),
           clip_below(up(ELLIE, 760, 640, 1.0, face), 840, "hd")]
    if coffee:
        out.append(mug(430, 840, 0.9, steam=hot))
    out.append(extra)
    return "".join(out)


def screen(lines, title="New message", to="To: Mark", fs=56, bg=CREAM, extra="") -> str:
    """A big laptop screen with an email draft."""
    b = [f'<rect width="1920" height="1080" fill="{bg}"/>',
         '<rect x="260" y="80" width="1400" height="860" rx="30" fill="#2a2f3a"/>',
         '<rect x="290" y="110" width="1340" height="800" rx="12" fill="#f6f1ea"/>',
         '<rect x="290" y="110" width="1340" height="80" rx="12" fill="#e3dbd0"/>',
         text(340, 165, title, 36, INK, anchor="start", weight=900),
         text(340, 260, to, 40, MUTED, anchor="start", weight=800),
         '<line x1="330" y1="290" x2="1590" y2="290" stroke="#d9cfc2" stroke-width="4"/>']
    for k, l in enumerate(lines):
        b.append(text(340, 390 + k * (fs + 30), l, fs, INK, anchor="start", weight=800))
    b.append('<rect x="160" y="940" width="1600" height="40" rx="14" fill="#3a3f4f"/>')
    b.append(extra)
    return "".join(b)


def label(x, y, t, size=46) -> str:
    """Readable label on any wall: light text on a dark pill."""
    w = len(t) * size * 0.56 + 70
    return (f'<rect x="{x - w / 2}" y="{y - size - 8}" width="{w}" height="{size + 36}" rx="{(size + 36) / 2}" fill="#14161a" opacity="0.85"/>'
            + text(x, y, t, size, LIGHT, weight=900))


def key_text(t, sub=None, bg=DARK, col=LIGHT, size=96) -> str:
    b = [f'<rect width="1920" height="1080" fill="{bg}"/>', '<circle cx="960" cy="520" r="460" fill="url(#glow)" opacity="0.18"/>',
         text(960, 560 if not sub else 500, t, size, col, weight=900)]
    if sub:
        b.append(text(960, 620, sub, 48, "#f2d9b0", weight=800))
    return "".join(b)


def research_card(title, lines, src, accent=None) -> str:
    b = [f'<rect width="1920" height="1080" fill="{DARK}"/>', text(960, 210, title, 70, LIGHT, weight=900)]
    for k, l in enumerate(lines):
        b.append(text(960, 380 + k * 95, l, 52, accent if (accent and k == 0) else "#f2d9b0", weight=800))
    b.append(text(960, 1020, src, 30, "#8a8fb0", weight=700))
    return "".join(b)


def quote_card(lines, who, src) -> str:
    b = [f'<rect width="1920" height="1080" fill="{CREAM}"/>', card(220, 200, 1480, 620, fill="#f6f1ea"),
         text(330, 330, "“", 200, EMBER, anchor="start", weight=900)]
    for k, l in enumerate(lines):
        b.append(text(960, 420 + k * 80, l, 52, INK, weight=800))
    b.append(text(960, 760, who, 36, MUTED, weight=800))
    b.append(text(960, 1000, src, 30, MUTED, weight=700))
    return "".join(b)


def sticky(x, y, lines, rot=-4, w=420, h=380, size=56, col="#f2d16b") -> str:
    out = [f'<g transform="rotate({rot} {x + w / 2} {y + h / 2})"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{col}"/>']
    for k, l in enumerate(lines):
        out.append(text(x + w / 2, y + h / 2 - (len(lines) - 1) * size * 0.6 + k * size * 1.2 + size * 0.3, l, size, INK, weight=900))
    out.append("</g>")
    return "".join(out)


def faded_words(words, xs_ys, size=60) -> str:
    return "".join(f'<g opacity="0.75">{thought_bubble(x, y, w, w=340)}</g>' for w, (x, y) in zip(words, xs_ys))


def couch_pair(lf, rf, night=True, extra="") -> str:
    """Ellie (left) and Ben (right) on the couch."""
    return "".join([room(night=night, window_x=1480), couch(460, 900, 1000),
                    clip_below(up(ELLIE, 780, 660, 0.95, lf) + up(BEN, 1140, 660, 0.95, rf), 830, "cp"),
                    '<rect x="500" y="800" width="920" height="60" rx="26" fill="#46546f"/>', extra])


def tabs_strip(n, y=120, x0=300, w=1320) -> str:
    tw = w / n
    return "".join(f'<rect x="{x0 + k * tw}" y="{y}" width="{tw - 6}" height="60" rx="10" fill="{"#f6f1ea" if k == n - 1 else "#c9bfb2"}"/>'
                   for k in range(n))


# ----------------------------------------------------------------------------------- hook / question
def hi_mark() -> str:
    return svg_doc(screen(["Hi Mark,"], extra=wall_clock(1740, 200, 110, 4, 40) + text(1740, 380, "4:40", 48, INK, weight=900)))


def trying_all_day() -> str:
    return svg_doc(home_desk("sad", coffee=True, hot=False) + caption_bar("She's been trying all day"))


def lazy_shadow() -> str:
    b = [home_desk("sad", night=True, hot=False), '<rect width="1920" height="1080" fill="#14161a" opacity="0.35"/>',
         f'<g opacity="0.45">{up(BEN, 1600, 620, 1.0, "calm")}</g>', speech_bubble(1330, 260, "...lazy.", tail="down-right")]
    return svg_doc("".join(b))


def just_focus_q() -> str:
    return svg_doc(key_text("Why can't she just focus?", size=88))


def ellie_intro() -> str:
    b = [f'<rect width="1920" height="1080" fill="{CREAM}"/>', '<circle cx="760" cy="560" r="420" fill="url(#glow)" opacity="0.3"/>',
         clip_below(up(ELLIE, 760, 620, 1.2, "smile"), 1080, "ei"), card(1180, 360, 560, 300),
         text(1460, 470, "Ellie", 72, INK, weight=900), text(1460, 550, "ADHD diagnosis", 44, MUTED, weight=800),
         text(1460, 610, "two years ago", 44, MUTED, weight=800)]
    return svg_doc("".join(b))


def one_word() -> str:
    b = [f'<rect width="1920" height="1080" fill="{DARK}"/>']
    for k, (x, y) in enumerate([(300, 260), (760, 180), (1220, 240), (1640, 320), (420, 600), (900, 520), (1400, 620), (640, 860), (1180, 860)]):
        b.append(f'<g opacity="0.85">{speech_bubble(x - 80, y - 40, "  ?  " if k % 3 else " ... ")}</g>')
    b.append('<rect x="560" y="430" width="800" height="150" rx="75" fill="#14161a" opacity="0.9"/>' + text(960, 528, "One word kept showing up", 54, LIGHT, weight=900))
    return svg_doc("".join(b))


def one_sentence() -> str:
    b = [f'<rect width="1920" height="1080" fill="{CREAM}"/>', sticky(720, 300, ["?"], rot=-3, size=200),
         text(960, 860, "One sentence got that email sent", 56, INK, weight=900)]
    return svg_doc("".join(b))


def viewer_moments() -> str:
    b = [f'<rect width="1920" height="1080" fill="#d9cfc2"/>', '<rect y="700" width="1920" height="380" fill="#b48a66"/>',
         card(220, 300, 460, 520, fill="#f6f1ea"), text(450, 400, "To do", 50, INK, weight=900),
         '<rect x="290" y="470" width="44" height="44" rx="8" fill="none" stroke="#2a2420" stroke-width="6"/>', text(360, 506, "one small task", 38, INK, anchor="start"),
         '<rect x="820" y="600" width="300" height="160" rx="24" fill="#14161a"/>', mug(1520, 720, 1.4, steam=False),
         text(960, 1000, "The task is small. The day slides past it.", 46, INK, weight=900)]
    return svg_doc("".join(b))


# ----------------------------------------------------------------------------------- morning
def morning_open() -> str:
    return svg_doc(home_desk("smile", extra=wall_clock(1000, 260, 90, 9, 14) + label(1000, 420, "9:14")))


def email_hi() -> str:
    return svg_doc(screen(["Hi Mark,", "Confirming Thursday. File attached."], fs=52,
                          extra='<rect x="340" y="490" width="900" height="60" fill="#f6f1ea" opacity="0.85"/>'
                                '<rect x="545" y="335" width="6" height="70" fill="' + EMBER + '"/>'))


def phone_lights() -> str:
    b = [home_desk("look_left"), held_phone(560, 820, 1.2, strong=True)]
    return svg_doc("".join(b))


def tabs() -> str:
    b = [f'<rect width="1920" height="1080" fill="{CREAM}"/>', '<rect x="260" y="80" width="1400" height="860" rx="30" fill="#2a2f3a"/>',
         '<rect x="290" y="110" width="1340" height="800" rx="12" fill="#f6f1ea"/>', tabs_strip(12, y=120, x0=300, w=1320)]
    for k in range(6):
        b.append(f'<rect x="360" y="{260 + k * 90}" width="{1100 - k * 120}" height="40" rx="20" fill="#d9cfc2"/>')
    b.append(text(960, 1020, "One link. Then eleven more tabs.", 46, INK, weight=900))
    return svg_doc("".join(b))


def cold_coffee() -> str:
    b = [f'<rect width="1920" height="1080" fill="#d9cfc2"/>', '<rect y="720" width="1920" height="360" fill="#8a6d58"/>',
         mug(960, 760, 3.0, steam=False), text(960, 260, "The coffee is cold", 70, INK, weight=900)]
    return svg_doc("".join(b))


def crossed_lines() -> str:
    b = [f'<rect width="1920" height="1080" fill="{CREAM}"/>', card(460, 140, 1000, 800, fill="#fbf7f0")]
    for k, l in enumerate(["Hi Mark, just wanted to", "Hi Mark, quick note about", "Hi Mark! Hope you're", "Hi Mark, sorry for the"]):
        y = 300 + k * 150
        b.append(text(540, y, l, 50, INK, anchor="start", weight=800))
        b.append(f'<line x1="530" y1="{y - 16}" x2="{560 + len(l) * 25}" y2="{y - 16}" stroke="{EMBER}" stroke-width="8"/>')
    return svg_doc("".join(b))


def slip() -> str:
    b = [home_desk("strain"), thought_bubble(980, 200, "Email... email... wait, what was that?", w=560, tail_to=(800, 420))]
    return svg_doc("".join(b))


def ben_text() -> str:
    return svg_doc(phone_closeup("Ben", [("in", "Did you send the Mark email?"), ("out", "Almost!")], skin=ELLIE["skin"], sleeve=ELLIE["shirt"]))


def guilty() -> str:
    b = [f'<rect width="1920" height="1080" fill="{CREAM}"/>', '<circle cx="960" cy="560" r="420" fill="url(#glow)" opacity="0.25"/>',
         clip_below(up(ELLIE, 960, 620, 1.3, "sad"), 1080, "gu"), held_phone(960, 960, 1.4), caption_bar("It's not true. She hates that it's not true.")]
    return svg_doc("".join(b))


def clock_jump() -> str:
    b = [f'<rect width="1920" height="1080" fill="{CREAM}"/>', wall_clock(560, 500, 230, 11, 0), wall_clock(1360, 500, 230, 2, 0),
         '<path d="M840,500 L1080,500 m-60,-50 l60,50 l-60,50" stroke="#8a6d58" stroke-width="18" fill="none" stroke-linecap="round"/>',
         text(560, 830, "11:00", 64, INK, weight=900), text(1360, 830, "2:00", 64, EMBER, weight=900),
         text(960, 980, "Where did three hours go?", 52, INK, weight=900)]
    return svg_doc("".join(b))


def logo_night() -> str:
    b = [room(night=True, window_x=1480, lamp=True), desk(200, 840, 1520), clip_below(up(ELLIE, 760, 640, 1.0, "laugh"), 840, "ln"),
         card(1060, 560, 420, 280, fill="#f6f1ea"), f'<circle cx="1270" cy="700" r="90" fill="{EMBER}"/>',
         '<path d="M1210,700 l40,40 l80,-90" stroke="#ffffff" stroke-width="20" fill="none"/>',
         sticky(1560, 420, ["v12"], rot=6, w=200, h=180, size=60), text(960, 140, "Last week, 2 a.m.", 60, LIGHT, weight=900)]
    return svg_doc("".join(b))


def not_cant() -> str:
    return svg_doc(key_text("It's not that she can't work.", "It's that she can't make herself start.", size=72))


# ----------------------------------------------------------------------------------- research: time & putting off
def time_card() -> str:
    b = [research_card("Time and ADHD: a review", ["10 years of research", "only 9 studies"], S2, accent=LIGHT)]
    for k in range(9):
        b.append(f'<rect x="{560 + k * 90}" y="660" width="70" height="100" rx="8" fill="#f2d9b0" opacity="0.85"/>')
    return svg_doc("".join(b))


def most_found() -> str:
    b = [f'<rect width="1920" height="1080" fill="{DARK}"/>', text(960, 200, "What the studies found", 64, LIGHT, weight=900),
         card(260, 360, 640, 300, fill="#f6f1ea"), text(580, 470, "Most:", 56, EMBER, weight=900),
         text(580, 545, "problems judging and", 40, INK, weight=800), text(580, 595, "managing time", 40, INK, weight=800),
         card(1020, 360, 640, 300, fill="#e3dbd0"), text(1340, 470, "A few:", 56, MUTED, weight=900),
         text(1340, 560, "no clear difference", 40, INK, weight=800),
         text(960, 800, "The research is still thin", 48, "#f2d9b0", weight=800), text(960, 1020, S2, 30, "#8a8fb0", weight=700)]
    return svg_doc("".join(b))


def late_icons() -> str:
    b = [f'<rect width="1920" height="1080" fill="{CREAM}"/>', wall_clock(560, 480, 200, 9, 25),
         card(1080, 300, 460, 380, fill="#f6f1ea"), '<rect x="1080" y="300" width="460" height="90" rx="26" fill="#c9736b"/>',
         text(1310, 560, "10:00", 80, INK, weight=900), text(960, 900, "Often reported: trouble managing time, like running late", 44, INK, weight=900),
         text(960, 1030, S2, 30, MUTED, weight=700)]
    return svg_doc("".join(b))


def study54() -> str:
    b = [research_card("A small study", ["54 university students", "the Netherlands"], S3, accent=LIGHT)]
    for k in range(18):
        b.append(f'<circle cx="{620 + (k % 9) * 85}" cy="{700 + (k // 9) * 90}" r="28" fill="#f2d9b0" opacity="0.8"/>')
    return svg_doc("".join(b))


def attention_delay() -> str:
    b = [f'<rect width="1920" height="1080" fill="{DARK}"/>', card(260, 380, 560, 260, fill="#f6f1ea"),
         text(540, 500, "More attention", 48, INK, weight=900), text(540, 560, "problems", 48, INK, weight=900),
         card(1100, 380, 560, 260, fill="#f6f1ea"), text(1380, 500, "More putting", 48, INK, weight=900), text(1380, 560, "things off", 48, INK, weight=900),
         '<path d="M850,510 L1060,510 m-50,-40 l50,40 l-50,40" stroke="#f2d9b0" stroke-width="16" fill="none"/>',
         text(960, 780, "(what students said about their daily life)", 40, "#a39686", weight=800), text(960, 1020, S3, 30, "#8a8fb0", weight=700)]
    return svg_doc("".join(b))


def early_finding() -> str:
    return svg_doc(key_text("An early finding", "small sample, mostly women, no diagnosis needed to take part", size=90))


# ----------------------------------------------------------------------------------- afternoon / evening
def todo_list() -> str:
    b = [f'<rect width="1920" height="1080" fill="#d9cfc2"/>', card(560, 120, 800, 860, fill="#fbf7f0"),
         text(960, 240, "To do", 64, INK, weight=900), text(660, 380, "Email Mark", 64, INK, anchor="start", weight=900)]
    for k in range(3):
        b.append(f'<path d="M650,{410 + k * 22} q160,{8 - k * 4} 340,0" stroke="{EMBER}" stroke-width="7" fill="none"/>')
    for k, l in enumerate(["laundry", "call mom", "plants"]):
        b.append(text(660, 560 + k * 110, l, 48, MUTED, anchor="start", weight=700))
    b.append(text(1300, 960, "3:00", 44, MUTED, weight=900))
    return svg_doc("".join(b))


def pens() -> str:
    b = [f'<rect width="1920" height="1080" fill="#d9cfc2"/>', '<rect y="760" width="1920" height="320" fill="#8a6d58"/>']
    for k, c in enumerate(["#c0503a", "#e0a96d", "#8aa37b", "#5b7aa8", "#8a5a7a", "#2a2420"]):
        b.append(f'<rect x="{560 + k * 140}" y="420" width="44" height="340" rx="18" fill="{c}" transform="rotate({(k - 2.5) * 6} {582 + k * 140} 760)"/>')
    b.append(text(960, 240, "Twenty minutes picking the right pen", 60, INK, weight=900))
    return svg_doc("".join(b))


def still_hi() -> str:
    return svg_doc(home_desk("sad", hot=False, extra=wall_clock(1000, 260, 90, 4, 40) + label(1000, 420, "4:40")
                             + caption_bar('Still: "Hi Mark,"')))


def exhausting() -> str:
    return svg_doc(key_text("Exhausting", "to fail at something this small", size=110))


def ben_home() -> str:
    b = [room(night=True, window_x=200, lamp=False), '<rect x="1380" y="240" width="320" height="620" rx="10" fill="#6b5240"/>',
         '<rect x="1400" y="260" width="280" height="600" fill="#3a2f28"/>', clip_below(up(BEN, 1540, 520, 0.95, "calm"), 860, "bh"),
         '<rect x="1630" y="640" width="120" height="150" rx="14" fill="#c9a27e"/>', text(700, 200, "6:00 p.m.", 56, LIGHT, weight=900)]
    return svg_doc("".join(b))


def ben_says() -> str:
    b = [kitchen(night=True), clip_below(up(BEN, 1320, 560, 1.05, "sad"), 1080, "bs"),
         '<rect x="300" y="160" width="860" height="250" rx="40" fill="#f6f1ea"/>',
         '<path d="M1080,400 L1200,470 L1120,400 Z" fill="#f6f1ea"/>',
         text(730, 250, "You were home all day.", 46, INK, weight=900), text(730, 310, "It's one email.", 46, INK, weight=900),
         text(730, 370, "If you really cared...", 46, EMBER, weight=900)]
    return svg_doc("".join(b))


def old_words() -> str:
    b = [f'<rect width="1920" height="1080" fill="#2b2f3a"/>', '<circle cx="960" cy="640" r="380" fill="url(#glow)" opacity="0.2"/>',
         clip_below(up(ELLIE, 960, 700, 0.8, "sad"), 1080, "ow"),
         faded_words(["Messy.", "Careless.", "Lazy."], [(420, 300), (960, 200), (1500, 300)])]
    return svg_doc("".join(b))


# ----------------------------------------------------------------------------------- research: criticism
def heres_word() -> str:
    return svg_doc(key_text("“Lazy.”", "Here's that word.", size=150, col=EMBER))


def sheffield() -> str:
    b = [research_card("University of Sheffield study", ["162 adults with ADHD", "or strong ADHD traits"], S1, accent=LIGHT),
         card(560, 640, 800, 160, fill="#f6f1ea"), text(960, 720, "What criticism do you get", 40, INK, weight=900),
         text(960, 770, "from the people closest to you?", 40, INK, weight=900)]
    return svg_doc("".join(b))


def criticized() -> str:
    b = [f'<rect width="1920" height="1080" fill="{CREAM}"/>', text(960, 150, "Criticized most: things about attention", 58, INK, weight=900)]
    items = [("Disorganized", 380), ("Running late", 800), ("Forgetting", 1180), ("Losing focus", 1560)]
    for t, x in items:
        b.append(card(x - 170, 300, 340, 400, fill="#f6f1ea") + text(x, 760, t, 40, INK, weight=900))
    b.append(sticky(260, 360, ["!"], rot=-8, w=180, h=160, size=80) + sticky(300, 470, ["?"], rot=10, w=160, h=150, size=70))
    b.append(wall_clock(800, 500, 120, 9, 50))
    b.append('<rect x="1100" y="440" width="160" height="80" rx="20" fill="#c9a27e"/><circle cx="1130" cy="480" r="24" fill="#8a6d58"/>'
             + text(1180, 600, "keys?", 40, MUTED, weight=900))
    b.append(thought_bubble(1560, 500, "...", w=220))
    b.append(text(960, 1030, S1, 30, MUTED, weight=700))
    return svg_doc("".join(b))


def words_used() -> str:
    b = [f'<rect width="1920" height="1080" fill="{DARK}"/>', text(960, 200, "Words people used for them", 60, LIGHT, weight=900)]
    for k, (w, x) in enumerate([("messy", 480), ("careless", 960), ("lazy", 1440)]):
        b.append(card(x - 200, 420, 400, 180, fill="#f6f1ea") + text(x, 535, f"“{w}”", 64, EMBER if w == "lazy" else INK, weight=900))
    b.append(text(960, 1020, S1, 30, "#8a8fb0", weight=700))
    return svg_doc("".join(b))


def quote_mother() -> str:
    return svg_doc(quote_card(["“...implying that it is an easy task", "and if I really cared about", "getting it done I would.”"],
                              "A participant, about their mother", S1))


def mask() -> str:
    b = [room(night=True, window_x=1480), desk(200, 840, 1520), laptop(1100, 840, 0.9), clip_below(up(BEN | dict(shirt="#8a6d58", hair_style="short"), 700, 640, 1.0, "sad"), 840, "mk"),
         '<circle cx="700" cy="548" r="78" fill="#f6f1ea"/>', '<circle cx="676" cy="540" r="7" fill="#2a2420"/><circle cx="724" cy="540" r="7" fill="#2a2420"/>',
         '<path d="M668,574 Q700,600 732,574" stroke="#2a2420" stroke-width="6" fill="none" stroke-linecap="round"/>',
         caption_bar("Some hid it. Some worked twice as hard.")]
    return svg_doc("".join(b))


def ellie_or_ben() -> str:
    b = [f'<rect width="960" height="1080" fill="#d8e4dc"/>', '<rect x="960" width="960" height="1080" fill="#d8dfe9"/>',
         clip_below(up(ELLIE, 480, 620, 1.1, "calm"), 1080, "eb1"), clip_below(up(BEN, 1440, 620, 1.1, "calm"), 1080, "eb2"),
         '<rect x="955" width="10" height="1080" fill="#f6f1ea"/>', text(480, 180, "Ellie?", 64, INK, weight=900), text(1440, 180, "Ben?", 64, INK, weight=900)]
    return svg_doc("".join(b))


# ----------------------------------------------------------------------------------- shift
def explains() -> str:
    b = [couch_pair("calm", "calm"), laptop(960, 800, 0.6), caption_bar("She doesn't apologize. She explains.")]
    return svg_doc("".join(b))


def shows_day() -> str:
    b = [f'<rect width="1920" height="1080" fill="{CREAM}"/>', '<rect x="260" y="80" width="1400" height="860" rx="30" fill="#2a2f3a"/>',
         '<rect x="290" y="110" width="1340" height="800" rx="12" fill="#f6f1ea"/>', tabs_strip(12, y=120)]
    for k in range(4):
        y = 300 + k * 90
        b.append(text(340, y, "Hi Mark, ...", 44, INK, anchor="start", weight=800) + f'<line x1="330" y1="{y - 14}" x2="640" y2="{y - 14}" stroke="{EMBER}" stroke-width="7"/>')
    b.append(mug(1360, 760, 1.6, steam=False))
    b.append(text(960, 1030, "Eleven tabs. Four first lines. Cold coffee.", 44, INK, weight=900))
    return svg_doc("".join(b))


def starting_hard() -> str:
    b = [couch_pair("sad", "calm"), speech_bubble(380, 220, "Starting is the hard part.")]
    return svg_doc("".join(b))


def why_didnt() -> str:
    b = [couch_pair("calm", "sad"), speech_bubble(1050, 220, "Why didn't you tell me?", tail="down-left")]
    return svg_doc("".join(b))


def excuse() -> str:
    b = [couch_pair("sad", "calm"), '<rect x="240" y="160" width="900" height="200" rx="40" fill="#f2e6d8"/>',
         '<path d="M720,354 L760,420 L790,354 Z" fill="#f2e6d8"/>', text(690, 245, "Every time I try,", 46, INK, weight=900),
         text(690, 310, "it sounds like an excuse.", 46, INK, weight=900)]
    return svg_doc("".join(b))


def ben_realizes() -> str:
    b = [f'<rect width="1920" height="1080" fill="#2b2f3a"/>', '<circle cx="960" cy="520" r="460" fill="url(#glow)" opacity="0.45"/>',
         clip_below(up(BEN, 960, 620, 1.3, "calm"), 1080, "br"), thought_bubble(1450, 260, "She cared so much it hurt.", w=500, tail_to=(1120, 420))]
    return svg_doc("".join(b))


def two_coffees() -> str:
    b = [room(night=False, window_x=1480, lamp=False), desk(200, 840, 1520), laptop(1250, 840, 0.9),
         clip_below(up(ELLIE, 700, 640, 1.0, "calm") + up(BEN, 980, 660, 1.0, "smile"), 840, "tc"),
         mug(430, 840, 0.9), mug(1560, 840, 0.9), label(960, 150, "The next morning", 52)]
    return svg_doc("".join(b))


def first_line() -> str:
    b = [two_coffees().replace(label(960, 150, "The next morning", 52), ""),
         ]
    svg = b[0].replace("</svg>", speech_bubble(1000, 230, "Read me the first line.", tail="down-left")
                       + '<rect x="560" y="900" width="800" height="120" rx="60" fill="#14161a" opacity="0.9"/>'
                       + text(960, 980, "That's the sentence.", 60, LIGHT, weight=900) + "</svg>")
    return svg


def sent() -> str:
    return svg_doc(screen(["Hi Mark,", "Confirming Thursday. File attached.", "Ellie"], title="Sent", fs=50,
                          extra=f'<circle cx="1440" cy="700" r="110" fill="{EMBER}"/>' + check(1440, 710, 2.4, "#ffffff") + mug(1700, 1000, 1.0)))


# ----------------------------------------------------------------------------------- research: understanding + limits
def understanding() -> str:
    b = [f'<rect width="1920" height="1080" fill="{CREAM}"/>', text(960, 170, "Understanding seemed to change things", 58, INK, weight=900),
         card(360, 360, 520, 240, fill="#f6f1ea"), card(1040, 360, 520, 240, fill="#f6f1ea"),
         text(620, 495, "I struggle", 52, INK, weight=900), text(1300, 495, "I get it", 52, INK, weight=900),
         text(960, 1030, S1, 30, MUTED, weight=700)]
    return svg_doc("".join(b))


def quote_vanished() -> str:
    return svg_doc(quote_card(["“The criticism has vanished entirely", "now that we both understand", "why I struggle.”"],
                              "A participant, about their partner", S1))


def support() -> str:
    b = [f'<rect width="1920" height="1080" fill="{DARK}"/>', card(260, 380, 560, 220, fill="#f6f1ea"), text(540, 505, "Understanding", 52, INK, weight=900),
         card(1100, 380, 560, 220, fill="#f6f1ea"), text(1380, 480, "More support,", 48, INK, weight=900), text(1380, 545, "less blame", 48, INK, weight=900),
         '<path d="M850,490 L1060,490 m-50,-40 l50,40 l-50,40" stroke="#f2d9b0" stroke-width="16" fill="none"/>',
         text(960, 760, "the researchers' conclusion", 40, "#a39686", weight=800), text(960, 1020, S1, 30, "#8a8fb0", weight=700)]
    return svg_doc("".join(b))


def limits() -> str:
    b = [f'<rect width="1920" height="1080" fill="{CREAM}"/>', text(960, 150, "Honest limits", 72, INK, weight=900)]
    for k, t in enumerate(["Written answers online, from volunteers", "How criticism felt, not how often", "Student study: small, no diagnosis", "Time research: few studies, mixed results"]):
        y = 310 + k * 160
        b.append(card(330, y - 75, 1260, 120) + text(960, y + 5, t, 44, INK, weight=800))
    return svg_doc("".join(b))


def one_example() -> str:
    b = [f'<rect width="1920" height="1080" fill="{CREAM}"/>', '<circle cx="960" cy="560" r="420" fill="url(#glow)" opacity="0.25"/>',
         clip_below(up(ELLIE, 960, 640, 1.1, "calm"), 1080, "oe"), caption_bar("One example, not everyone's story")]
    return svg_doc("".join(b))


# ----------------------------------------------------------------------------------- reflection
def three_things() -> str:
    b = [couch_pair("smile", "smile", night=False), '<rect x="620" y="150" width="680" height="150" rx="75" fill="#14161a" opacity="0.88"/>',
         text(960, 248, "Three small things", 56, LIGHT, weight=900)]
    return svg_doc("".join(b))


def tip_question() -> str:
    b = [f'<rect width="1920" height="1080" fill="{CREAM}"/>', text(960, 150, "1. Swap the line for a question", 62, INK, weight=900),
         card(260, 380, 580, 200, fill="#e3dbd0"), text(550, 495, "“Just focus.”", 54, MUTED, weight=900),
         f'<line x1="300" y1="480" x2="800" y2="480" stroke="{EMBER}" stroke-width="10"/>',
         '<path d="M880,480 L1040,480 m-50,-40 l50,40 l-50,40" stroke="#8a6d58" stroke-width="16" fill="none"/>',
         card(1080, 340, 600, 280, fill="#f6f1ea"), text(1380, 455, "“What would help", 50, INK, weight=900), text(1380, 525, "you start?”", 50, INK, weight=900)]
    return svg_doc("".join(b))


def tip_tiny() -> str:
    b = [f'<rect width="1920" height="1080" fill="{CREAM}"/>', text(960, 150, "2. Make the opening step tiny", 62, INK, weight=900),
         '<rect x="300" y="300" width="500" height="560" rx="20" fill="#c9bfb2"/>', text(550, 600, "Write the email", 44, INK, weight=900),
         '<path d="M860,580 L1040,580 m-50,-40 l50,40 l-50,40" stroke="#8a6d58" stroke-width="16" fill="none"/>',
         '<rect x="1140" y="720" width="460" height="140" rx="20" fill="#8aa37b"/>', text(1370, 805, "Write one line", 44, "#ffffff", weight=900)]
    return svg_doc("".join(b))


def tip_beside() -> str:
    return svg_doc("".join([room(night=False, window_x=1480, lamp=False), desk(200, 840, 1520), laptop(1250, 840, 0.9),
                            clip_below(up(ELLIE, 700, 640, 1.0, "smile") + up(BEN, 980, 660, 1.0, "smile"), 840, "tb"),
                            mug(430, 840, 0.9), mug(1560, 840, 0.9), label(960, 150, "Sitting beside someone can help", 52)]))


def tip_separate() -> str:
    b = [f'<rect width="1920" height="1080" fill="{CREAM}"/>', text(960, 150, "3. Separate the behavior from the person", 58, INK, weight=900),
         card(260, 400, 560, 220, fill="#f6f1ea"), text(540, 525, "“She forgot.”", 52, INK, weight=900),
         text(960, 530, "≠", 120, EMBER, weight=900),
         card(1100, 400, 560, 220, fill="#e3dbd0"), text(1380, 525, "“She doesn't care.”", 48, MUTED, weight=900),
         text(960, 860, "That goes for how you talk to yourself, too.", 46, INK, weight=900)]
    return svg_doc("".join(b))


def professional() -> str:
    b = [f'<rect width="1920" height="1080" fill="{CREAM}"/>', '<rect y="820" width="1920" height="260" fill="#c9b8a4"/>',
         '<rect x="560" y="560" width="260" height="260" rx="40" fill="#8aa37b"/><rect x="1100" y="560" width="260" height="260" rx="40" fill="#8aa37b"/>',
         '<circle cx="960" cy="400" r="200" fill="url(#glow)" opacity="0.4"/>', text(960, 260, "Not a diagnosis.", 64, INK, weight=900),
         caption_bar("A professional can help you understand what's going on")]
    return svg_doc("".join(b))


# ----------------------------------------------------------------------------------- conclusion
def friday() -> str:
    return svg_doc(home_desk("calm", extra=label(1000, 200, "Friday", 56)))


def sticky_note() -> str:
    b = [f'<rect width="1920" height="1080" fill="#2a2f3a"/>', '<rect x="160" y="100" width="1600" height="880" rx="20" fill="#dfe9f2"/>',
         sticky(1120, 420, ["First", "line?"], rot=5, w=460, h=420, size=80),
         text(380, 260, "Hi Mark,", 56, INK, anchor="start", weight=800)]
    return svg_doc("".join(b))


def smile_types() -> str:
    return svg_doc(home_desk("smile", extra=sticky(1340, 520, ["First", "line?"], rot=5, w=150, h=140, size=30)))


def end_card() -> str:
    b = [f'<rect width="1920" height="1080" fill="#161a22"/>', '<circle cx="960" cy="560" r="420" fill="url(#glow)" opacity="0.3"/>',
         clip_below(up(LENA, 960, 640, 1.1, "calm"), 1080, "ec"), held_phone(960, 900, 1.3, strong=True),
         text(960, 140, "Why We Stay Up Late", 64, LIGHT, weight=900)]
    return svg_doc("".join(b))


ORDER = ["hi_mark", "trying_all_day", "lazy_shadow", "just_focus_q", "ellie_intro", "one_word", "one_sentence", "viewer_moments",
         "morning_open", "email_hi", "phone_lights", "tabs", "cold_coffee", "crossed_lines", "slip", "ben_text", "guilty", "clock_jump",
         "logo_night", "not_cant", "time_card", "most_found", "late_icons", "study54", "attention_delay", "early_finding", "todo_list",
         "pens", "still_hi", "exhausting", "ben_home", "ben_says", "old_words", "heres_word", "sheffield", "criticized", "words_used",
         "quote_mother", "mask", "ellie_or_ben", "explains", "shows_day", "starting_hard", "why_didnt", "excuse", "ben_realizes",
         "two_coffees", "first_line", "sent", "understanding", "quote_vanished", "support", "limits", "one_example", "three_things",
         "tip_question", "tip_tiny", "tip_beside", "tip_separate", "professional", "friday", "sticky_note", "smile_types", "end_card"]
SCENES = {n: globals()[n] for n in ORDER}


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
    render_all(root / "data" / "projects" / "adhd-just-focus" / "visuals" / "illustrations", sys.argv[1:] or None)
