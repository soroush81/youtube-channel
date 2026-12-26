"""Illustrations for 'Why Positive Thinking Doesn't Work (And What Does)' (16:9). Original artwork for The Human Side.

Characters: Nora (new, blue-teal shirt, dreams of a bakery), her friend Jess (new, rose shirt); Lena cameo on the end card.
Run:  python stories/positive_thinking.py [scene ...]  -> PNGs in the project's visuals/illustrations/
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.illustration_kit import EMBER, figure, render_svg, svg_doc, thought_bubble  # noqa: E402
from stories.adhd_just_focus import key_text, label, research_card, sticky  # noqa: E402
from stories.why_we_stay_up_late import (INK, LENA, LIGHT, MUTED, NIGHT, bedroom, caption_bar, card, check, clip_below,  # noqa: E402
                                         clock, desk, held_phone, kitchen, laptop, mug, office, text, up, wall_clock)

NORA = dict(shirt="#4f8a9a", skin="#e8b896", hair="#5a3a22", hair_style="long", pants="#3b4a63", shoes="#2a2420")
JESS = dict(shirt="#c9736b", skin="#9a6444", hair="#1f1611", hair_style="curly", pants="#3a3f4f", shoes="#2a2420")
STRANGER = dict(shirt="#8aa37b", skin="#f1c9a5", hair="#a0522d", hair_style="short", pants="#4a3f45", shoes="#2a2420")
DARK = "#1d222c"
CREAM = "#e9dccb"
BREAD = "#d9a441"
S1 = "Oettingen & Mayer (2002), J. Personality and Social Psychology"
S2 = "Kappes & Oettingen (2011), J. Experimental Social Psychology"
S3 = "Duckworth, Grant, Loew, Oettingen & Gollwitzer (2011), Educational Psychology"
NOTE = "The direction of the finding, not real data"


# ----------------------------------------------------------------------------------- helpers
def loaf(x, y, s=1.0) -> str:
    return (f'<path d="M{x - 70 * s},{y} q70,{-110 * s} {140 * s},0 z" fill="{BREAD}"/>'
            f'<path d="M{x - 30 * s},{y - 40 * s} l20,-20 M{x + 5 * s},{y - 48 * s} l20,-20 M{x + 35 * s},{y - 38 * s} l16,-16" '
            f'stroke="#b07f2a" stroke-width="{6 * s}" stroke-linecap="round"/>')


def mini_bakery(cx, cy, s=1.0, sign="NORA'S") -> str:
    """A small shop front, drawn around (cx, cy)."""
    w, h = 520 * s, 380 * s
    x, y = cx - w / 2, cy - h / 2
    b = [f'<rect x="{x}" y="{y + 60 * s}" width="{w}" height="{h - 60 * s}" rx="{10 * s}" fill="#f3d9b8"/>',
         f'<path d="M{x - 20 * s},{y + 70 * s} L{x + w + 20 * s},{y + 70 * s} L{x + w - 10 * s},{y} L{x + 10 * s},{y} Z" fill="#c0503a"/>',
         f'<rect x="{x + 40 * s}" y="{y + 100 * s}" width="{w - 80 * s}" height="{70 * s}" rx="{12 * s}" fill="#6b5240"/>',
         text(cx, y + 150 * s, sign, 46 * s, "#f6f1ea", weight=900),
         f'<rect x="{x + 40 * s}" y="{y + 200 * s}" width="{240 * s}" height="{150 * s}" rx="{8 * s}" fill="#a9c3d6"/>',
         f'<rect x="{x + 320 * s}" y="{y + 200 * s}" width="{160 * s}" height="{180 * s}" rx="{8 * s}" fill="#8a6d58"/>',
         loaf(x + 110 * s, y + 330 * s, 0.6 * s), loaf(x + 210 * s, y + 330 * s, 0.6 * s)]
    return "".join(b)


def dream_cloud(cx, cy, w, h, inner="", op=0.95) -> str:
    """A big soft dream bubble with something drawn inside."""
    b = [f'<g opacity="{op}">']
    for dx, dy, r in [(-w / 2 + h / 3, 0, h / 2.4), (w / 2 - h / 3, 0, h / 2.4), (-w / 5, -h / 3, h / 2.6), (w / 5, -h / 3, h / 2.6),
                      (0, h / 3, h / 2.6)]:
        b.append(f'<circle cx="{cx + dx}" cy="{cy + dy}" r="{r}" fill="#f2e6d8"/>')
    b.append(f'<rect x="{cx - w / 2 + 40}" y="{cy - h / 2 + 20}" width="{w - 80}" height="{h - 40}" rx="{h / 3}" fill="#f2e6d8"/>')
    b.append(inner + "</g>")
    return "".join(b)


def nora_bed(face="smile", phone=False, extra="", lit=0.0, t=None) -> str:
    """Nora sitting up in bed at night."""
    out = [bedroom(lit), '<rect x="560" y="470" width="600" height="190" rx="70" fill="#d9d3e6" opacity="0.35"/>',
           up(NORA, 860, 640, 1.0, face)]
    if phone:
        out.append(held_phone(860, 760, 1.05, strong=True))
    out.append('<path d="M330,760 Q860,700 1390,760 L1390,950 L330,950 Z" fill="#4b4f72"/>'
               '<path d="M330,760 Q860,700 1390,760" stroke="#5d6188" stroke-width="14" fill="none"/>')
    if t:
        out.append(clock(1555, 760, t, 0.8))
    out.append(extra)
    return "".join(out)


def bed_dream(face="smile", inner=None, extra="", t=None) -> str:
    inner = inner if inner is not None else mini_bakery(1180, 250, 0.62)
    return nora_bed(face, extra=dream_cloud(1180, 250, 640, 400, inner)
                    + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#f2e6d8" opacity="0.9"/>' for x, y, r in [(1000, 470, 22), (950, 520, 15)])
                    + extra, t=t)


def office_desk(face="calm", extra="") -> str:
    return "".join([office(), desk(300, 840, 1320), laptop(1180, 840, 0.95),
                    clip_below(up(NORA, 760, 640, 1.0, face), 840, "od"), mug(480, 840, 0.9, steam=False), extra])


def cafe(lf="calm", rf="smile", extra="") -> str:
    """Nora (left) and Jess (right) at a lunch table."""
    return "".join(['<rect width="1920" height="1080" fill="#e7d6c3"/><rect y="860" width="1920" height="220" fill="#b48a66"/>',
                    '<rect x="1300" y="140" width="460" height="380" rx="8" fill="#a9c3d6" stroke="#8a6d58" stroke-width="14"/>',
                    clip_below(up(NORA, 640, 640, 1.0, lf) + up(JESS, 1280, 640, 1.0, rf), 820, "cf"),
                    '<rect x="380" y="810" width="1160" height="34" rx="12" fill="#8a6d58"/>',
                    '<rect x="930" y="844" width="60" height="236" fill="#6b5240"/>',
                    mug(560, 810, 0.8, steam=False), mug(1360, 810, 0.8, steam=False), extra])


def kitchen_table(face="calm", extra="", night=True) -> str:
    return "".join([kitchen(night=night), desk(380, 820, 1160), clip_below(up(NORA, 960, 620, 1.0, face), 820, "kt"),
                    '<rect x="1060" y="760" width="320" height="60" rx="6" fill="#f6f1ea" transform="rotate(-4 1220 790)"/>', extra])


def path_steps(active=3, y=620) -> str:
    """Three stepping stones: picture it -> the obstacle -> if... then."""
    labels = ["Picture it", "The obstacle", "If... then..."]
    b = ['<path d="M200,760 C600,640 1300,880 1720,700" stroke="#c9b8a4" stroke-width="60" fill="none" stroke-linecap="round"/>']
    for k, (x, l) in enumerate(zip((420, 960, 1500), labels)):
        on = k < active
        b.append(f'<circle cx="{x}" cy="{y + (0, 90, 0)[k]}" r="120" fill="{EMBER if on else "#c9b8a4"}" opacity="{1 if on else 0.6}"/>')
        b.append(text(x, y + (0, 90, 0)[k] + 34, str(k + 1), 96, "#ffffff", weight=900))
        b.append(text(x, y + (0, 90, 0)[k] - 160, l, 52, INK if on else MUTED, weight=900))
    return "".join(b)


def plan_note(lines, size=48, x=560, y=240, w=800, h=600, rot=-2) -> str:
    return sticky(x, y, lines, rot=rot, w=w, h=h, size=size)


def door_scene(face="calm", phone=True, extra="") -> str:
    b = ['<rect width="1920" height="1080" fill="#d9c7b2"/><rect y="880" width="1920" height="200" fill="#8a6d58"/>',
         '<rect x="140" y="200" width="380" height="680" rx="10" fill="#6b5240"/><circle cx="470" cy="560" r="16" fill="#d9a441"/>',
         '<rect x="1340" y="240" width="360" height="640" rx="16" fill="#eef2f4" stroke="#c9cfd4" stroke-width="8"/>',
         '<line x1="1340" y1="480" x2="1700" y2="480" stroke="#c9cfd4" stroke-width="8"/>',
         sticky(1450, 320, ["If..."], rot=4, w=130, h=120, size=34),
         figure(900, 960, 0.85, NORA, face=face, arms="down"),
         '<rect x="1000" y="700" width="120" height="120" rx="14" fill="#7a5b44"/>']
    if phone:
        b.append(held_phone(800, 720, 0.7, strong=False))
    b.append(extra)
    return "".join(b)


def stall(face="smile", extra="") -> str:
    b = ['<rect width="1920" height="1080" fill="#cfe0ea"/><rect y="760" width="1920" height="320" fill="#c9b8a4"/>',
         '<circle cx="1650" cy="180" r="80" fill="#f6d28b"/>',
         '<path d="M380,260 L1260,260 L1220,180 L420,180 Z" fill="#c0503a"/>',
         '<rect x="400" y="260" width="20" height="440" fill="#8a6d58"/><rect x="1220" y="260" width="20" height="440" fill="#8a6d58"/>',
         clip_below(up(NORA, 820, 560, 0.95, face), 700, "st"),
         '<rect x="360" y="690" width="920" height="40" rx="10" fill="#8a6d58"/><rect x="380" y="730" width="880" height="160" fill="#a3876a"/>',
         sticky(1080, 560, ["NORA'S"], rot=0, w=170, h=90, size=34, col="#f6f1ea")]
    for k in range(6):
        b.append(loaf(480 + k * 90, 690, 0.55))
    b.append(extra)
    return "".join(b)


# ----------------------------------------------------------------------------------- hook / question / situation
def quits_night() -> str:
    inner = mini_bakery(1180, 250, 0.62)
    return svg_doc(bed_dream("smile", inner, t="11:02"))


def head_only() -> str:
    inner = text(1180, 230, "“I QUIT.”", 80, EMBER, weight=900) + text(1180, 310, "(in her head)", 44, MUTED, weight=900)
    return svg_doc(bed_dream("smile", inner, t="11:03"))


def dream_bakery() -> str:
    b = ['<rect width="1920" height="1080" fill="#f6e7d2"/><circle cx="960" cy="520" r="520" fill="url(#glow)" opacity="0.35"/>',
         mini_bakery(760, 470, 1.25), figure(1400, 940, 0.8, NORA, face="laugh", arms="wave"),
         caption_bar("Every night: her own little bakery")]
    return svg_doc("".join(b))


def same_desk() -> str:
    return svg_doc(office_desk("calm", extra=label(960, 150, "Every morning: the same desk", 52) + wall_clock(1640, 560, 70, 9, 0)))


def think_positive() -> str:
    b = [f'<rect width="1920" height="1080" fill="{CREAM}"/>',
         sticky(260, 260, ["Think", "positive!"], rot=-6, w=420, h=360, size=60),
         sticky(760, 330, ["Picture", "it!"], rot=3, w=400, h=340, size=60, col="#bfe0c9"),
         sticky(1250, 250, ["See it", "happen!"], rot=-3, w=420, h=360, size=60, col="#f4c6b8"),
         caption_bar("What everyone says")]
    return svg_doc("".join(b))


def why_not_working() -> str:
    return svg_doc(key_text("Why isn't positive thinking", "working for her?", size=92))


def if_word() -> str:
    b = [f'<rect width="1920" height="1080" fill="{DARK}"/>', '<circle cx="960" cy="520" r="460" fill="url(#glow)" opacity="0.22"/>',
         sticky(700, 250, ["If..."], rot=-3, w=520, h=480, size=150),
         text(960, 900, "Hold on to that word.", 54, LIGHT, weight=900)]
    return svg_doc("".join(b))


def viewer_dreams() -> str:
    b = [f'<rect width="1920" height="1080" fill="{NIGHT}"/>']
    for cx, t in [(400, "A new job"), (960, "A move"), (1520, "Something you'd build")]:
        b.append(thought_bubble(cx, 420, t, w=460))
    b.append(caption_bar("Maybe you have a dream like hers"))
    return svg_doc("".join(b))


def not_started() -> str:
    b = [f'<rect width="1920" height="1080" fill="{CREAM}"/>', card(560, 180, 800, 700),
         '<rect x="560" y="180" width="800" height="140" rx="26" fill="#c0503a"/>', text(960, 275, "TO DO", 70, "#ffffff", weight=900)]
    for k, t in enumerate(["Start the dream", "Start the dream", "Start the dream"]):
        b.append(f'<rect x="640" y="{400 + k * 140}" width="60" height="60" rx="10" fill="none" stroke="{MUTED}" stroke-width="8"/>')
        b.append(text(740, 450 + k * 140, t + ("  (someday)" if k == 2 else ""), 50, INK, anchor="start", weight=800))
    return svg_doc("".join(b))


# ----------------------------------------------------------------------------------- story 1
def svg_doc_body_scroll() -> str:
    inner = "".join(f'<rect x="{975 + k * 140}" y="170" width="120" height="150" rx="10" fill="#f3d9b8"/>' + loaf(1035 + k * 140, 290, 0.45)
                    for k in range(3))
    return nora_bed("smile", phone=True, extra=dream_cloud(1180, 250, 640, 400, inner), t="11:10")


def logo_sketch() -> str:
    b = [f'<rect width="1920" height="1080" fill="#2a2f3a"/>', card(360, 120, 1200, 840, fill="#fbf6ee"),
         '<line x1="960" y1="140" x2="960" y2="940" stroke="#d9cfc2" stroke-width="6"/>',
         '<circle cx="660" cy="480" r="200" fill="none" stroke="#6b5240" stroke-width="10"/>', text(660, 470, "NORA'S", 70, "#6b5240", weight=900),
         text(660, 540, "bakery", 44, MUTED, weight=800), loaf(1260, 420, 1.2), loaf(1260, 640, 0.9),
         text(1260, 800, "logo ideas", 40, MUTED, weight=800)]
    return svg_doc("".join(b))


def best_thing() -> str:
    inner = (up(STRANGER, 1060, 300, 0.35, "laugh") + text(1260, 230, "“The best thing", 34, INK, weight=900)
             + text(1260, 280, "I've ever eaten!”", 34, INK, weight=900))
    return svg_doc(bed_dream("smile", inner, t="11:24"))


def asleep_happy() -> str:
    b = [bedroom(), '<rect x="560" y="560" width="600" height="160" rx="70" fill="#d9d3e6" opacity="0.35"/>',
         up(NORA, 860, 600, 0.9, "calm"),
         '<path d="M330,700 Q860,640 1390,700 L1390,950 L330,950 Z" fill="#4b4f72"/>',
         text(1150, 420, "z", 70, LIGHT, weight=900), text(1220, 340, "z", 90, LIGHT, weight=900), clock(1555, 760, "11:40", 0.8),
         caption_bar("Like she did something today")]
    return svg_doc("".join(b))


def lunch_jess() -> str:
    from modules.illustration_kit import speech_bubble
    return svg_doc(cafe("calm", "smile", extra=speech_bubble(1100, 160, "The empty shop on the corner?", tail="down-left")))


def not_yet_soon() -> str:
    from modules.illustration_kit import speech_bubble
    return svg_doc(cafe("smile", "calm", extra=speech_bubble(420, 200, "Not yet. Soon.", tail="down-right")
                        + label(960, 110, "She's said “soon” for months", 46)))


def works_hard() -> str:
    extra = "".join(f'<rect x="{360 + k * 26}" y="{700 - k * 22}" width="300" height="40" rx="6" fill="{"#f6f1ea" if k % 2 else "#e3dbd0"}"/>'
                    for k in range(6))
    return svg_doc(office_desk("calm", extra=extra + label(960, 150, "She works hard all day", 52)))


def why_never() -> str:
    b = [office_desk("sad"), dream_cloud(1460, 260, 520, 320, mini_bakery(1460, 250, 0.48), op=0.45)]
    return svg_doc("".join(b) + caption_bar("So why is it the one thing she never touches?"))


# ----------------------------------------------------------------------------------- insight 1 (S1)
def study_jobs() -> str:
    return svg_doc(research_card("A study of job seekers", ["Young graduates in Germany", "How did they picture finding a job?",
                                                             "Checked again 2 years later"], S1))


def three_less() -> str:
    b = [f'<rect width="1920" height="1080" fill="{CREAM}"/>', text(960, 150, "The most positive daydreams, two years later:", 56, INK, weight=900)]
    for k, (t, ico) in enumerate([("Fewer applications", "✉"), ("Fewer job offers", "✓"), ("Less money", "$")]):
        x = 380 + k * 580
        b.append(card(x - 230, 300, 460, 460))
        b.append(text(x, 520, ico, 160, EMBER, weight=900))
        b.append(text(x, 690, t, 46, INK, weight=900))
        b.append(f'<path d="M{x},790 l0,90 m-40,-40 l40,40 l40,-40" stroke="{MUTED}" stroke-width="14" fill="none"/>')
    b.append(text(960, 1040, S1, 30, MUTED, weight=700))
    return svg_doc("".join(b))


def three_icons() -> str:
    b = [f'<rect width="1920" height="1080" fill="{DARK}"/>', text(960, 180, "The same pattern in", 64, LIGHT, weight=900)]
    heart = f'<path d="M400,560 c-60,-90 -180,-30 -120,60 l120,120 l120,-120 c60,-90 -60,-150 -120,-60 z" fill="{EMBER}"/>'
    exam = ('<rect x="820" y="400" width="280" height="360" rx="14" fill="#f6f1ea"/>'
            + "".join(f'<rect x="860" y="{460 + k * 60}" width="200" height="18" rx="9" fill="#c9bfb2"/>' for k in range(4))
            + text(1040, 450, "A", 60, EMBER, weight=900))
    bed = ('<rect x="1380" y="560" width="340" height="110" rx="20" fill="#dfe9f2"/><rect x="1370" y="660" width="360" height="30" fill="#a9b6c6"/>'
           '<rect x="1380" y="690" width="20" height="80" fill="#a9b6c6"/><rect x="1700" y="690" width="20" height="80" fill="#a9b6c6"/>'
           '<circle cx="1440" cy="540" r="44" fill="#e3b48c"/>')
    b += [heart, exam, bed]
    for x, t in [(400, "A crush"), (960, "An exam"), (1550, "Hip surgery recovery")]:
        b.append(text(x, 880, t, 48, "#f2d9b0", weight=900))
    b.append(text(960, 1040, S1, 30, "#8a8fb0", weight=700))
    return svg_doc("".join(b))


def brighter_less() -> str:
    b = [f'<rect width="1920" height="1080" fill="{CREAM}"/>', text(960, 160, "The brighter the fantasy...", 64, INK, weight=900),
         '<defs><linearGradient id="br" x1="0" x2="1"><stop offset="0" stop-color="#c9b8a4"/><stop offset="1" stop-color="#f6d28b"/></linearGradient></defs>',
         '<rect x="360" y="330" width="1200" height="90" rx="45" fill="url(#br)"/>',
         text(960, 580, "...the less got done.", 64, INK, weight=900),
         '<defs><linearGradient id="dn" x1="0" x2="1"><stop offset="0" stop-color="#8aa37b"/><stop offset="1" stop-color="#e3dbd0"/></linearGradient></defs>',
         '<rect x="360" y="700" width="1200" height="90" rx="45" fill="url(#dn)"/>', caption_bar(NOTE)]
    return svg_doc("".join(b))


def two_kinds() -> str:
    b = [f'<rect width="1920" height="1080" fill="{DARK}"/>',
         card(200, 220, 680, 560, fill="#2a3140", stroke="#8aa37b"), text(540, 330, "Believing", 60, "#8aa37b", weight=900),
         text(540, 450, "“I've done hard things", 46, LIGHT, weight=800), text(540, 520, "before. I can do this.”", 46, LIGHT, weight=800),
         text(540, 690, "→ more effort", 52, "#8aa37b", weight=900),
         card(1040, 220, 680, 560, fill="#2a3140", stroke=EMBER), text(1380, 330, "Fantasizing", 60, EMBER, weight=900),
         dream_cloud(1380, 500, 420, 200, text(1380, 515, "It's all perfect...", 40, INK, weight=900)),
         text(1380, 690, "→ less effort", 52, EMBER, weight=900), text(960, 1040, S1, 30, "#8a8fb0", weight=700)]
    return svg_doc("".join(b))


def not_hope() -> str:
    return svg_doc(key_text("The problem wasn't hope.", "It was dreaming that floats free of what it takes.", size=88))


def enjoy_now() -> str:
    b = [f'<rect width="1920" height="1080" fill="#f6e7d2"/>',
         dream_cloud(620, 520, 820, 560, mini_bakery(620, 520, 0.8) + up(NORA, 900, 560, 0.45, "laugh")),
         '<path d="M1120,860 L1220,860 L1220,780 L1320,780 L1320,700 L1420,700 L1420,620 L1520,620 L1520,540 L1620,540" '
         'stroke="#8a6d58" stroke-width="16" fill="none"/>', text(1400, 940, "the hard part", 46, MUTED, weight=900),
         caption_bar("Enjoying the future now, instead of doing the hard part")]
    return svg_doc("".join(b))


# ----------------------------------------------------------------------------------- shift (S2)
def twist() -> str:
    return svg_doc(key_text("The good feeling", "might be the problem.", size=110))


def study_energy() -> str:
    return svg_doc(research_card("Experiments with students", ["Imagine an ideal future...", "...and afterward:",
                                                                "they felt less energized"], S2, accent=None))


def pressure_down() -> str:
    b = [f'<rect width="1920" height="1080" fill="{CREAM}"/>', text(960, 160, "A sign of energy (blood pressure)", 60, INK, weight=900),
         '<path d="M560,760 A400,400 0 0 1 1360,760" stroke="#c9b8a4" stroke-width="60" fill="none"/>',
         '<path d="M560,760 A400,400 0 0 1 760,414" stroke="#8aa37b" stroke-width="60" fill="none"/>',
         '<line x1="960" y1="760" x2="700" y2="560" stroke="#2a2420" stroke-width="20" stroke-linecap="round"/>',
         '<circle cx="960" cy="760" r="34" fill="#2a2420"/>',
         '<path d="M1200,470 l-60,-60 m60,60 l-20,-80 m20,80 l-80,-20" stroke="#c0503a" stroke-width="12" fill="none"/>',
         text(960, 900, "went down", 64, EMBER, weight=900), text(960, 1040, S2, 30, MUTED, weight=700)]
    return svg_doc("".join(b))


def perfect_week() -> str:
    b = [f'<rect width="1920" height="1080" fill="{CREAM}"/>', text(960, 150, "Pictured a perfect week...", 60, INK, weight=900)]
    for k, d in enumerate(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]):
        x = 230 + k * 220
        b.append(card(x, 260, 190, 330))
        b.append(text(x + 95, 330, d, 44, MUTED, weight=900))
        b.append(f'<circle cx="{x + 95}" cy="{470}" r="50" fill="#f6d28b"/>')
    b.append(text(960, 760, "...and got less done that week.", 64, EMBER, weight=900))
    b.append(text(960, 1040, S2, 30, MUTED, weight=700))
    return svg_doc("".join(b))


def fake_trophy() -> str:
    b = [f'<rect width="1920" height="1080" fill="{DARK}"/>', '<circle cx="960" cy="480" r="380" fill="url(#glow)" opacity="0.3"/>',
         '<path d="M800,260 L1120,260 L1100,460 Q960,580 820,460 Z" fill="#d9a441" opacity="0.75" stroke="#f6d28b" stroke-width="8" stroke-dasharray="20 14"/>',
         '<rect x="930" y="560" width="60" height="120" fill="#d9a441" opacity="0.75"/><rect x="840" y="680" width="240" height="50" rx="10" fill="#d9a441" opacity="0.75"/>',
         text(960, 860, "A small taste of the win...", 60, LIGHT, weight=900),
         text(960, 940, "like the work is already done", 46, "#f2d9b0", weight=800)]
    return svg_doc("".join(b))


def eleven_pm() -> str:
    return svg_doc(bed_dream("calm", t="11:00", extra=label(560, 140, "Every night at eleven", 50)))


# ----------------------------------------------------------------------------------- story 2
def corner_shop() -> str:
    b = ['<rect width="1920" height="1080" fill="#cfe0ea"/><rect y="820" width="1920" height="260" fill="#9a8b7a"/>',
         '<rect x="360" y="180" width="1000" height="640" fill="#d9c7b2"/><rect x="420" y="320" width="640" height="400" fill="#a9c3d6"/>',
         '<rect x="1120" y="420" width="180" height="400" fill="#6b5240"/>',
         '<rect x="520" y="420" width="440" height="200" rx="12" fill="#f6f1ea" stroke="#c0503a" stroke-width="8"/>',
         text(740, 500, "NEW CAFÉ", 64, "#c0503a", weight=900), text(740, 575, "Opening soon", 44, INK, weight=900),
         figure(1600, 980, 0.78, NORA, face="sad", arms="down"), caption_bar("Someone else is opening a café there")]
    return svg_doc("".join(b))


def call_jess() -> str:
    from modules.illustration_kit import speech_bubble
    b = [f'<rect width="960" height="1080" fill="{NIGHT}"/>', '<rect x="960" width="960" height="1080" fill="#e7d6c3"/>',
         '<rect x="954" width="12" height="1080" fill="#14161a"/>',
         clip_below(up(NORA, 480, 560, 1.0, "strain"), 1080, "c1"), held_phone(600, 560, 0.9, glow=False),
         clip_below(up(JESS, 1440, 560, 1.0, "calm"), 1080, "c2"), held_phone(1320, 560, 0.9, glow=False),
         speech_bubble(60, 120, "Two years I've been thinking about this!", tail="down-left")]
    return svg_doc("".join(b))


def thinking_planning() -> str:
    return svg_doc(key_text("“Thinking about it,", "or planning it?”", size=100))


def stings() -> str:
    b = [bedroom(), figure(860, 960, 0.85, NORA, face="sad", arms="down"),
         '<rect x="320" y="820" width="1080" height="140" rx="30" fill="#252733"/>', caption_bar("Because she knows the answer")]
    return svg_doc("".join(b))


# ----------------------------------------------------------------------------------- insight 2 (S3)
def three_steps() -> str:
    b = [f'<rect width="1920" height="1080" fill="{CREAM}"/>', text(960, 170, "Dream, then one step further", 64, INK, weight=900),
         path_steps(3)]
    return svg_doc("".join(b))


def study_students() -> str:
    return svg_doc(research_card("A small study", ["66 high school students", "A 30-minute writing exercise", "before a big test"], S3))


def step_one() -> str:
    b = [f'<rect width="1920" height="1080" fill="{CREAM}"/>', text(960, 150, "1. Picture the best outcome", 64, INK, weight=900),
         dream_cloud(960, 560, 900, 560, mini_bakery(960, 560, 0.95))]
    return svg_doc("".join(b))


def step_two() -> str:
    b = [f'<rect width="1920" height="1080" fill="{CREAM}"/>', text(960, 150, "2. Picture the obstacle", 64, INK, weight=900),
         dream_cloud(1400, 450, 640, 420, mini_bakery(1400, 450, 0.65)),
         '<path d="M120,900 C500,820 900,880 1300,760" stroke="#c9b8a4" stroke-width="60" fill="none" stroke-linecap="round"/>',
         '<path d="M640,860 Q700,640 860,640 Q1000,640 1040,860 Z" fill="#7a6f66"/>', text(840, 790, "inside you", 40, "#f6f1ea", weight=900)]
    return svg_doc("".join(b))


def not_yet() -> str:
    b = [f'<rect width="1920" height="1080" fill="{DARK}"/>',
         thought_bubble(560, 420, "We're already there.", w=560), text(560, 680, "the dream", 46, "#f2d9b0", weight=900),
         thought_bubble(1360, 420, "Not yet. Something has to happen first.", w=560), text(1360, 680, "the obstacle", 46, "#f2d9b0", weight=900),
         text(960, 1040, S3, 30, "#8a8fb0", weight=700)]
    return svg_doc("".join(b))


def no_not_yet() -> str:
    inner = (mini_bakery(1100, 250, 0.5) + "".join(up(STRANGER if k % 2 else JESS, 1300 + k * 50, 300, 0.18, "smile") for k in range(3)))
    return svg_doc(bed_dream("smile", inner, t="11:30", extra=label(560, 140, "No “not yet” in it", 50)))


def plan_card() -> str:
    b = [f'<rect width="1920" height="1080" fill="#2a2f3a"/>', text(960, 150, "3. The plan, in two halves", 60, LIGHT, weight=900),
         plan_note(["If ________ ,", "then I will ________ ."], size=64, x=460, y=260, w=1000, h=560, rot=-1),
         text(960, 960, "Not “I'll try harder.”", 50, "#f2d9b0", weight=900)]
    return svg_doc("".join(b))


def if_then_halves() -> str:
    b = [f'<rect width="1920" height="1080" fill="{CREAM}"/>',
         card(160, 260, 760, 480, fill="#f2d16b", stroke="#d9b54a"), text(540, 420, "IF", 120, INK, weight=900),
         text(540, 560, "the exact moment", 50, INK, weight=900), text(540, 630, "the obstacle shows up", 50, INK, weight=900),
         card(1000, 260, 760, 480, fill="#bfe0c9", stroke="#8aa37b"), text(1380, 420, "THEN", 120, INK, weight=900),
         text(1380, 560, "one small thing", 50, INK, weight=900), text(1380, 630, "you'll do right then", 50, INK, weight=900)]
    return svg_doc("".join(b))


def decide_once() -> str:
    b = [f'<rect width="1920" height="1080" fill="{DARK}"/>', '<circle cx="960" cy="480" r="380" fill="url(#glow)" opacity="0.2"/>',
         text(960, 380, "Decide once, ahead of time.", 76, LIGHT, weight=900),
         text(960, 520, "So in the moment,", 56, "#f2d9b0", weight=800),
         text(960, 600, "you don't have to argue with yourself.", 56, "#f2d9b0", weight=800), check(960, 780, 1.3)]
    return svg_doc("".join(b))


def start_track() -> str:
    b = [f'<rect width="1920" height="1080" fill="{CREAM}"/>',
         '<path d="M160,760 L1760,760" stroke="#c9b8a4" stroke-width="50" stroke-linecap="round"/>',
         '<rect x="300" y="640" width="20" height="240" fill="#8a6d58"/><path d="M320,640 L460,680 L320,720 Z" fill="#8aa37b"/>',
         text(420, 560, "Getting started", 54, INK, weight=900),
         '<path d="M900,760 C1100,700 1300,820 1600,760" stroke="#8aa37b" stroke-width="16" fill="none" stroke-dasharray="30 20"/>',
         text(1300, 560, "Staying on track", 54, INK, weight=900), text(960, 1040, S3, 30, MUTED, weight=700)]
    return svg_doc("".join(b))


def practice_stack() -> str:
    b = [f'<rect width="1920" height="1080" fill="{CREAM}"/>', text(960, 140, "Practice questions over the summer", 60, INK, weight=900)]
    for k in range(5):
        b.append(f'<rect x="460" y="{840 - k * 50}" width="320" height="42" rx="6" fill="{"#f6f1ea" if k % 2 else "#e3dbd0"}" stroke="#c9bfb2" stroke-width="3"/>')
    for k in range(8):
        b.append(f'<rect x="1140" y="{840 - k * 50}" width="320" height="42" rx="6" fill="{"#f6f1ea" if k % 2 else "#e3dbd0"}" stroke="#c9bfb2" stroke-width="3"/>')
    b += [text(620, 960, "different essay", 44, MUTED, weight=900), text(1300, 960, "all three steps", 44, INK, weight=900),
          text(1300, 400, "60%+ more", 64, EMBER, weight=900), text(960, 1040, S3, 30, MUTED, weight=700)]
    return svg_doc("".join(b))


# ----------------------------------------------------------------------------------- story 3
def nora_tries() -> str:
    return svg_doc(kitchen_table("calm", extra=card(1180, 180, 560, 320) + text(1460, 270, "Best outcome:", 46, INK, weight=900)
                                 + text(1460, 350, "warm bread, my sign,", 38, MUTED, weight=800)
                                 + text(1460, 410, "a line out the door", 38, MUTED, weight=800)))


def obstacle_page() -> str:
    return svg_doc(kitchen_table("strain", extra=card(1180, 180, 560, 320) + text(1460, 270, "Obstacle:", 50, INK, weight=900)
                                 + text(1460, 370, "?", 90, EMBER, weight=900)))


def tired_phone() -> str:
    from modules.illustration_kit import couch
    b = ['<rect width="1920" height="1080" fill="url(#wall_night)"/><rect y="860" width="1920" height="220" fill="#3a3340"/>',
         couch(560, 900, 800), clip_below(up(NORA, 960, 640, 0.95, "sad"), 830, "tp"), held_phone(960, 760, 1.0, strong=True),
         wall_clock(1600, 300, 80, 10, 30), label(960, 140, "Tired. Phone. Evening gone.", 50)]
    return svg_doc("".join(b))


def quiet_fear() -> str:
    return svg_doc(kitchen_table("sad", extra=thought_bubble(1380, 260, "What if I try, and it doesn't work?", w=560, tail_to=(1080, 470))))


def write_note() -> str:
    return svg_doc(kitchen_table("calm", extra=sticky(1240, 640, ["If..."], rot=-4, w=180, h=160, size=48)))


def the_note() -> str:
    b = [f'<rect width="1920" height="1080" fill="#2a2f3a"/>', label(960, 120, "Here it is", 52),
         plan_note(["If I get home tired", "and reach for my phone,", "then I'll bake", "one recipe."], size=70, x=460, y=200, w=1000, h=760)]
    return svg_doc("".join(b))


def fridge() -> str:
    b = [kitchen(night=True), '<rect x="1300" y="160" width="440" height="720" rx="20" fill="#eef2f4" stroke="#c9cfd4" stroke-width="8"/>',
         '<line x1="1300" y1="440" x2="1740" y2="440" stroke="#c9cfd4" stroke-width="8"/>',
         sticky(1400, 240, ["If..."], rot=4, w=180, h=160, size=48), figure(900, 980, 0.85, NORA, face="smile", arms="down")]
    return svg_doc("".join(b))


def tuesday_door() -> str:
    return svg_doc(door_scene("strain", extra=label(960, 110, "Tuesday, 7 p.m.", 52)))


def sees_note() -> str:
    b = [door_scene("calm"), '<circle cx="1515" cy="380" r="150" fill="url(#glow)" opacity="0.5"/>',
         sticky(1450, 320, ["If..."], rot=4, w=130, h=120, size=34), caption_bar("It's already decided")]
    return svg_doc("".join(b))


def flour() -> str:
    b = [kitchen(night=True), desk(380, 820, 1160), clip_below(up(NORA, 900, 620, 1.0, "smile"), 820, "fl"),
         '<path d="M1100,820 L1120,660 L1280,660 L1300,820 Z" fill="#f6f1ea"/>', text(1200, 760, "FLOUR", 34, MUTED, weight=900),
         '<ellipse cx="660" cy="800" rx="160" ry="40" fill="#c9a27e"/>', held_phone(500, 800, 0.6, glow=False)]
    return svg_doc("".join(b))


# ----------------------------------------------------------------------------------- reflection
def limits() -> str:
    b = [f'<rect width="1920" height="1080" fill="{CREAM}"/>', text(960, 160, "A few honest limits", 70, INK, weight=900)]
    for k, t in enumerate(["Study 1: links, not cause", "Energy experiments: short, with students", "Planning study: small, one school, teenagers"]):
        b.append(card(360, 260 + k * 200, 1200, 150))
        b.append(text(960, 355 + k * 200, t, 50, INK, weight=900))
    return svg_doc("".join(b))


def one_example() -> str:
    b = [f'<rect width="1920" height="1080" fill="{CREAM}"/>', '<circle cx="960" cy="560" r="420" fill="url(#glow)" opacity="0.25"/>',
         clip_below(up(NORA, 960, 640, 1.1, "calm"), 1080, "oe"), caption_bar("One example, not a promise")]
    return svg_doc("".join(b))


def three_things() -> str:
    return svg_doc(fridge_body("smile") + label(960, 120, "Three things to take from Nora", 54))


def fridge_body(face) -> str:
    return "".join([kitchen(night=False), '<rect x="1300" y="160" width="440" height="720" rx="20" fill="#eef2f4" stroke="#c9cfd4" stroke-width="8"/>',
                    '<line x1="1300" y1="440" x2="1740" y2="440" stroke="#c9cfd4" stroke-width="8"/>',
                    sticky(1400, 240, ["If..."], rot=4, w=180, h=160, size=48), figure(900, 980, 0.85, NORA, face=face, arms="down")])


def tip_dream() -> str:
    b = [f'<rect width="1920" height="1080" fill="{CREAM}"/>', text(960, 150, "1. Keep the dream: a starting line", 62, INK, weight=900),
         dream_cloud(960, 480, 760, 420, mini_bakery(960, 480, 0.7)),
         '<rect x="460" y="820" width="1000" height="24" fill="#2a2420"/>',
         "".join(f'<rect x="{460 + k * 100}" y="820" width="50" height="24" fill="#f6f1ea"/>' for k in range(10)),
         text(960, 930, "not the finish", 50, MUTED, weight=900)]
    return svg_doc("".join(b))


def tip_obstacle() -> str:
    b = [f'<rect width="1920" height="1080" fill="{CREAM}"/>', text(960, 150, "2. Name the real obstacle, kindly", 62, INK, weight=900),
         '<circle cx="860" cy="560" r="240" fill="#dfe9f2" stroke="#2a2420" stroke-width="30"/>',
         '<line x1="1030" y1="730" x2="1250" y2="950" stroke="#2a2420" stroke-width="50" stroke-linecap="round"/>',
         held_phone(800, 600, 1.4, glow=False)]
    b.append(text(1400, 520, "tired evenings?", 46, MUTED, weight=900))
    b.append(text(1400, 600, "a quiet fear?", 46, MUTED, weight=900))
    return svg_doc("".join(b))


def tip_plan() -> str:
    b = [f'<rect width="1920" height="1080" fill="{CREAM}"/>', text(960, 150, "3. One “if, then” plan for that moment", 62, INK, weight=900),
         plan_note(["If ___ ,", "then I will ___ ."], size=72, x=560, y=260, w=800, h=520, rot=-2),
         text(960, 930, "Specific beats big and vague.", 50, MUTED, weight=900)]
    return svg_doc("".join(b))


# ----------------------------------------------------------------------------------- conclusion
def market() -> str:
    return svg_doc(stall("smile") + label(960, 110, "Two months later", 52))


def stranger_bite() -> str:
    from modules.illustration_kit import speech_bubble
    b = [stall("laugh"), figure(1560, 1000, 0.78, STRANGER, face="laugh", arms="carry"),
         loaf(1560, 640, 0.5), speech_bubble(1260, 200, "This is really good.", tail="down-right")]
    return svg_doc("".join(b))


def dream_if() -> str:
    inner = mini_bakery(1100, 250, 0.5) + sticky(1290, 170, ["If..."], rot=6, w=150, h=130, size=40)
    return svg_doc(bed_dream("smile", inner, t="11:15"))


def end_card() -> str:
    b = [f'<rect width="1920" height="1080" fill="#161a22"/>', '<circle cx="960" cy="560" r="420" fill="url(#glow)" opacity="0.3"/>',
         clip_below(up(LENA, 960, 640, 1.1, "calm"), 1080, "ec"), held_phone(960, 900, 1.3, strong=True),
         text(960, 140, "Why We Stay Up Late", 64, LIGHT, weight=900)]
    return svg_doc("".join(b))


def scroll_photos_scene() -> str:
    return svg_doc(svg_doc_body_scroll())


ORDER = ["quits_night", "head_only", "dream_bakery", "same_desk", "think_positive", "why_not_working", "if_word", "viewer_dreams",
         "not_started", "scroll_photos_scene", "logo_sketch", "best_thing", "asleep_happy", "lunch_jess", "not_yet_soon", "works_hard",
         "why_never", "study_jobs", "three_less", "three_icons", "brighter_less", "two_kinds", "not_hope", "enjoy_now", "twist",
         "study_energy", "pressure_down", "perfect_week", "fake_trophy", "eleven_pm", "corner_shop", "call_jess", "thinking_planning",
         "stings", "three_steps", "study_students", "step_one", "step_two", "not_yet", "no_not_yet", "plan_card", "if_then_halves",
         "decide_once", "start_track", "practice_stack", "nora_tries", "obstacle_page", "tired_phone", "quiet_fear", "write_note",
         "the_note", "fridge", "tuesday_door", "sees_note", "flour", "limits", "one_example", "three_things", "tip_dream",
         "tip_obstacle", "tip_plan", "market", "stranger_bite", "dream_if", "end_card"]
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
    render_all(root / "data" / "projects" / "positive-thinking" / "visuals" / "illustrations", sys.argv[1:] or None)
