"""Short from video 8 (ADHD) in the new format (owner, 2026-12-19: pitch, merge and voices approved; Ellie = Sarah,
Ben = Will). Pure story, no research block, ends on the story-tied follow line, no follow card.

Look: WARM CINEMATIC MODERN (modules/style.py palette + brand()), rig v4 characters (modules/character.py) at normal
size inside full rooms, animated on the narration clock with modules/svg_anim.py. Drawn text stays out of the bottom
caption band (word captions are burned in by produce()).

Run:  python stories/adhd_short_audio.py              -> audio + script (no TTS: takes already recorded)
      python stories/adhd_short.py stills [scene ...]  -> contact sheet of mid frames
      python stories/adhd_short.py sample              -> first ~16 s as one mp4 for the owner
      python stories/adhd_short.py [scene ...]         -> <scene>.anim.mp4 next to visuals/illustrations/<scene>.png
      python stories/adhd_short.py directives          -> script_v003 = script_v003_text + image directives (v002 = first closing line)
"""
from __future__ import annotations

import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.character import character as rig  # noqa: E402
from modules.illustration_kit import _esc, svg_doc  # noqa: E402
from modules.style import P, brand, defs, pendant, plant, shelf, window  # noqa: E402
from modules.svg_anim import ease, pop, ramp, render_animation, scaled, words_between  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PRJ = ROOT / "data" / "projects" / "short-adhd-just-focus"
DST = PRJ / "visuals" / "illustrations"
W, H = 1080, 1920
INK = P["ink"]
FLOOR = 1340          # floor line of the rooms
CAP_TOP = 1600        # nothing written below this (caption band)

# New recurring characters: ONE clothing colour each, from the palette family, not used by the main cast.
ELLIE = dict(shirt="#e6b75a", skin="#f0c4a0", hair="#7a4a2a", hair_style="long", pants="#3b4a63", shoes="#2a2420")
BEN = dict(shirt="#4f86a8", skin="#b9825c", hair="#2a1a12", hair_style="curly", pants="#3a3f4f", shoes="#2a2420")

WORDS = json.loads((PRJ / "audio" / "manifest.json").read_text())["words"]
SEGS = json.loads((PRJ / "audio" / "manifest.json").read_text())["segments"]
END = json.loads((PRJ / "audio" / "manifest.json").read_text())["duration"]


def seg(i: int) -> tuple[float, float]:
    return SEGS[i]["start"], SEGS[i]["end"]


def at(phrase: str, default: float = 0.0) -> float:
    sp = words_between(WORDS, phrase)
    return sp[0] if sp else default


# ------------------------------------------------------------------------------------------------ drawing helpers
def doc(body: str, mood: str | None = None) -> str:
    vig = ('<defs><radialGradient id="vig" cx="0.5" cy="0.45" r="0.8"><stop offset="0.62" stop-color="#000" stop-opacity="0"/>'
           '<stop offset="1" stop-color="#000" stop-opacity="0.35"/></radialGradient>'
           '<radialGradient id="lamp" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#fff4dc" stop-opacity="0.75"/>'
           '<stop offset="1" stop-color="#fff4dc" stop-opacity="0"/></radialGradient>'
           '<filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="8" stdDeviation="12" '
           'flood-color="#000" flood-opacity="0.22"/></filter></defs>')
    return brand(svg_doc(vig + body + f'<rect width="{W}" height="{H}" fill="url(#vig)"/>', W, H), mood)


def cam(body: str, k: float = 1.0, cx: float = W / 2, cy: float = H / 2, dx: float = 0.0, dy: float = 0.0) -> str:
    return f'<g transform="translate({cx + dx},{cy + dy}) scale({k}) translate({-cx},{-cy})">{body}</g>'


def txt(x, y, s, size=56, col=INK, weight=900, anchor="middle", font="Nunito") -> str:
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{font}" font-weight="{weight}" font-size="{size}" '
            f'fill="{col}">{_esc(s)}</text>')


def anton(x, y, s, size=110, col="#ffffff", stroke=INK, sw=14) -> str:
    return (f'<text x="{x}" y="{y}" text-anchor="middle" font-family="Anton" font-size="{size}" fill="{col}" '
            f'stroke="{stroke}" stroke-width="{sw}" style="paint-order:stroke">{_esc(s)}</text>')


def pill(x, y, s, size=52, bgc=INK, col="#ffffff") -> str:
    w = len(s) * size * 0.6 + 80
    return (f'<rect x="{x - w / 2}" y="{y - size - 8}" width="{w}" height="{size + 38}" rx="{(size + 38) / 2}" fill="{bgc}" '
            f'filter="url(#soft)"/>' + txt(x, y + 4, s, size, col))


def room(night: float = 0.0, warm: float = 0.0) -> str:
    """Vertical living room / home office: wall, wainscot, floor, window (sky darkens with night), shelf, plant."""
    out = [defs(), f'<rect width="{W}" height="{H}" fill="{P["wall"]}"/>',
           f'<rect y="{FLOOR - 190}" width="{W}" height="190" fill="{P["wainscot"]}"/>',
           f'<rect y="{FLOOR - 196}" width="{W}" height="12" fill="{P["trim"]}"/>',
           f'<rect y="{FLOOR}" width="{W}" height="{H - FLOOR}" fill="{P["floor"]}"/>']
    out += [f'<line x1="{x}" y1="{FLOOR}" x2="{x - 140}" y2="{H}" stroke="{P["floor_line"]}" stroke-width="3" opacity="0.45"/>'
            for x in range(120, 1300, 230)]
    out.append(window(600, 300, 380, 430, 0.0, beam=night < 0.5))
    if night > 0:
        out.append(f'<rect x="600" y="300" width="380" height="430" fill="#243a43" opacity="{0.85 * night:.2f}"/>')
    out.append(shelf(90, 420, 330))
    out.append(plant(980, FLOOR - 10, 0.0, 1.1))
    if night > 0:
        out.append(f'<rect width="{W}" height="{H}" fill="#243a43" opacity="{0.38 * night:.2f}"/>')
    if warm > 0:
        out.append(f'<rect width="{W}" height="{H}" fill="#ffc27a" opacity="{0.12 * warm:.2f}"/>')
    return "".join(out)


def clock(x, y, r, hours: float) -> str:
    """Wall clock; hours = 9.23 means 9:14."""
    mh = (hours % 12) / 12 * 360
    mm = (hours % 1) * 360
    return (f'<circle cx="{x}" cy="{y}" r="{r + 10}" fill="{P["wood"]}"/><circle cx="{x}" cy="{y}" r="{r}" fill="#fffaf3"/>'
            + "".join(f'<line x1="{x + math.sin(a) * r * 0.82}" y1="{y - math.cos(a) * r * 0.82}" x2="{x + math.sin(a) * r * 0.94}" '
                      f'y2="{y - math.cos(a) * r * 0.94}" stroke="{INK}" stroke-width="5"/>' for a in [k * math.pi / 6 for k in range(12)])
            + f'<line x1="{x}" y1="{y}" x2="{x + math.sin(math.radians(mh)) * r * 0.5}" y2="{y - math.cos(math.radians(mh)) * r * 0.5}" '
              f'stroke="{INK}" stroke-width="9" stroke-linecap="round"/>'
            + f'<line x1="{x}" y1="{y}" x2="{x + math.sin(math.radians(mm)) * r * 0.78}" y2="{y - math.cos(math.radians(mm)) * r * 0.78}" '
              f'stroke="{P["accent"]}" stroke-width="6" stroke-linecap="round"/><circle cx="{x}" cy="{y}" r="7" fill="{INK}"/>')


def desk(x, y, w) -> str:
    return (f'<rect x="{x}" y="{y}" width="{w}" height="34" rx="10" fill="{P["wood_top"]}"/>'
            f'<rect x="{x}" y="{y + 30}" width="{w}" height="14" fill="{P["wood"]}"/>'
            f'<rect x="{x + 30}" y="{y + 44}" width="26" height="{FLOOR + 40 - y}" fill="{P["wood_dark"]}"/>'
            f'<rect x="{x + w - 56}" y="{y + 44}" width="26" height="{FLOOR + 40 - y}" fill="{P["wood_dark"]}"/>')


def laptop_back(x, y, s=1.0, glow=0.6) -> str:
    """Laptop seen from behind (screen faces the character)."""
    return (f'<ellipse cx="{x}" cy="{y - 120 * s}" rx="{230 * s}" ry="{150 * s}" fill="url(#lamp)" opacity="{glow:.2f}"/>'
            f'<path d="M{x - 170 * s},{y} L{x - 150 * s},{y - 230 * s} L{x + 150 * s},{y - 230 * s} L{x + 170 * s},{y} Z" fill="#3a3f4f"/>'
            f'<circle cx="{x}" cy="{y - 120 * s}" r="{16 * s}" fill="#5b6273"/>'
            f'<rect x="{x - 200 * s}" y="{y - 4}" width="{400 * s}" height="{18 * s}" rx="8" fill="#2a2f3a"/>')


def screen(x, y, w, h, t, lines: list[str], cursor_line: int | None = 0, tabs: int = 1, k: float = 1.0) -> str:
    """A big email window (pop-out card): a tab bar and the email text."""
    if k <= 0.01:
        return ""
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="22" fill="#2a2f3a" filter="url(#soft)"/>',
           f'<rect x="{x + 16}" y="{y + 70}" width="{w - 32}" height="{h - 86}" rx="10" fill="#fffaf3"/>']
    tw = min(150, (w - 40) / max(1, tabs))
    for i in range(tabs):
        out.append(f'<rect x="{x + 20 + i * tw}" y="{y + 20}" width="{tw - 8}" height="42" rx="10" '
                   f'fill="{"#fffaf3" if i == 0 else "#5b6273"}"/>')
    out.append(txt(x + 50, y + 140, "To: Mark", 34, "#8a7f76", 800, "start"))
    out.append(f'<line x1="{x + 40}" y1="{y + 165}" x2="{x + w - 40}" y2="{y + 165}" stroke="#e6dccf" stroke-width="3"/>')
    for i, line in enumerate(lines):
        out.append(txt(x + 50, y + 240 + i * 66, line, 50, INK, 800, "start"))
    if cursor_line is not None and (t * 1.6) % 1 < 0.55:
        cx = x + 50 + len(lines[cursor_line]) * 27 + 6 if lines else x + 50
        out.append(f'<rect x="{cx}" y="{y + 196 + cursor_line * 66}" width="6" height="56" fill="{P["accent"]}"/>')
    return scaled("".join(out), x + w / 2, y + h / 2, k)


def bubble(x, y, s, k, size=48, tail=(0, 1), w=None, bgc="#ffffff", col=INK) -> str:
    if k <= 0.01:
        return ""
    lines = s.split("\n")
    w = w or max(len(l) for l in lines) * size * 0.56 + 90
    h = len(lines) * size * 1.25 + 56
    tx, ty = x + tail[0] * w * 0.25, y + h / 2
    out = (f'<rect x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}" rx="34" fill="{bgc}" filter="url(#soft)"/>'
           f'<path d="M{tx - 26},{ty - 4} L{tx + tail[0] * 50},{ty + 60 * tail[1]} L{tx + 26},{ty - 4} Z" fill="{bgc}"/>'
           + "".join(txt(x, y - h / 2 + 28 + (i + 0.82) * size * 1.25 - size * 0.18, l, size, col) for i, l in enumerate(lines)))
    return scaled(out, x, y, k)


def mug(x, y, s=1.0, steam=0.0, t=0.0) -> str:
    st = ""
    if steam > 0:
        st = "".join(f'<path d="M{x + d * 18 * s},{y - 90 * s} q-16,-24 0,-48 q16,-24 0,-48" stroke="#ffffff" stroke-width="{6 * s}" '
                     f'fill="none" opacity="{steam * (0.45 + 0.25 * math.sin(t * 3 + d)):.2f}" '
                     f'transform="translate(0,{-((t * 30 + d * 20) % 30):.1f})"/>' for d in (-1, 1))
    return (st + f'<rect x="{x - 42 * s}" y="{y - 82 * s}" width="{84 * s}" height="{84 * s}" rx="{14 * s}" fill="{P["accent"]}"/>'
            f'<path d="M{x + 42 * s},{y - 62 * s} q38,0 38,28 q0,28 -38,28" stroke="{P["accent"]}" stroke-width="{11 * s}" fill="none"/>')


def couch(y=1180) -> str:
    return (f'<rect x="40" y="{y - 260}" width="1000" height="230" rx="60" fill="#8271b5"/>'
            f'<rect x="40" y="{y - 60}" width="1000" height="200" rx="40" fill="#6f5fa3"/>'
            f'<rect x="10" y="{y - 140}" width="120" height="280" rx="50" fill="#7466ab"/>'
            f'<rect x="950" y="{y - 140}" width="120" height="280" rx="50" fill="#7466ab"/>')


def table(y: float) -> str:
    """Kitchen table seen from the front (the people behind it are clipped at y)."""
    return (f'<rect x="20" y="{y}" width="1040" height="36" rx="12" fill="{P["wood_top"]}"/>'
            f'<rect x="20" y="{y + 32}" width="1040" height="16" fill="{P["wood"]}"/>'
            f'<rect x="70" y="{y + 48}" width="30" height="{FLOOR + 60 - y}" fill="{P["wood_dark"]}"/>'
            f'<rect x="980" y="{y + 48}" width="30" height="{FLOOR + 60 - y}" fill="{P["wood_dark"]}"/>')


def floor_lamp(x, on=1.0) -> str:
    return (f'<circle cx="{x}" cy="760" r="320" fill="url(#lamp)" opacity="{0.8 * on:.2f}"/>'
            f'<rect x="{x - 6}" y="760" width="12" height="{FLOOR - 760}" fill="{P["wood_dark"]}"/>'
            f'<path d="M{x - 90},770 L{x - 60},660 L{x + 60},660 L{x + 90},770 Z" fill="#f2b84b"/>'
            f'<ellipse cx="{x}" cy="{FLOOR}" rx="70" ry="14" fill="{P["wood_dark"]}"/>')


def ellie(x, y, s, t, expr, **kw) -> str:
    return rig(ELLIE, x, y, s, t, expr=expr, words=WORDS, seed="ellie", light=1, **kw)


def ben(x, y, s, t, expr, **kw) -> str:
    return rig(BEN, x, y, s, t, expr=expr, words=WORDS, seed="ben", light=1, **kw)


def clip_below(svg: str, y: float, cid: str) -> str:
    return (f'<defs><clipPath id="{cid}"><rect width="{W}" height="{y}"/></clipPath></defs>'
            f'<g clip-path="url(#{cid})">{svg}</g>')


# ------------------------------------------------------------------------------------------------ scenes
def s_hook(t):
    """It's a five-minute email ... 9:14 ... 4:40 ... still says "Hi Mark."  (hook visual from frame 1)"""
    a, b = seg(0)
    t914, t440 = at("nine fourteen"), at("four forty")
    hours = 9 + 14 / 60 + (16 + 40 / 60 - 9 - 14 / 60) * ramp(t, t914 + 0.6, t440)
    body = [room(warm=0.3), clock(860, 220, 85, hours)]
    body.append(clip_below(ellie(540, 900, 1.0, t, [(0, "tired"), (t440, "worried")], look=0.0, pose="chin", rest="table"), 1180, "eh"))
    body += [desk(70, 1180, 940), laptop_back(540, 1180, 0.8), mug(860, 1180, 0.95, steam=1 - ramp(t, t914, t440), t=t)]
    over = [screen(130, 420, 820, 300, t, ['Hi Mark,'], 0, 1, 1.0)]
    stamp = "9:14 AM" if t < t440 else "4:40 PM"
    over.append(scaled(pill(560, 250, stamp, 54, P["accent"] if t >= t440 else INK), 560, 220, pop(t, t914 - 0.1, 0.3)))
    over.append(scaled(anton(540, 1560, "STILL.", 130, "#ffffff"), 540, 1500, pop(t, at("still says"), 0.3)))
    return doc(cam("".join(body), 1.0 + 0.06 * ramp(t, a, b), cy=900) + "".join(over))


def s_hours(t):
    """She looks up at eleven. The next time she looks up, it's two."""
    a, b = seg(1)
    t11, t2 = at("eleven"), at("two.")
    hours = 11 if t < t2 else 14
    body = [room(warm=0.2), clock(540, 330, 150, hours + (3 * ramp(t, t11 + 0.6, t2) if t < t2 else 0))]
    look_up = [(a, 0.0), (t11 - 0.2, 0.0), (t2 + 0.5, 0.0)]
    body.append(clip_below(ellie(540, 1000, 1.05, t, [(a, "tired"), (t2, "shocked")], look=look_up, gaze_y=[(a, 0.0), (t11, -0.9), (t11 + 1.2, 0.0), (t2, -0.9)],
                                 pose="table"), 1300, "hh"))
    body += [desk(70, 1300, 940), laptop_back(540, 1300, 0.8)]
    over = [scaled(pill(540, 640, "11:00" if t < t2 else "2:00", 64, INK if t < t2 else P["accent"]), 540, 610,
                   pop(t, t11, 0.3) if t < t2 else pop(t, t2, 0.3))]
    return doc(cam("".join(body), 1.0 + 0.05 * ramp(t, a, b), cy=700))


def s_home(t):
    """At six, Ben comes home. He sees the laptop, the same email."""
    a, b = seg(2)
    door_k = ramp(t, a, a + 0.6)
    wk = ramp(t, a + 0.4, at("He sees") + 0.2)
    bx = 150 + 260 * wk
    body = [room(night=0.35, warm=0.4), floor_lamp(980, 1.0),
            f'<rect x="40" y="560" width="250" height="{FLOOR - 560}" rx="8" fill="#5c4231"/>',
            f'<rect x="40" y="560" width="{250 * (1 - 0.8 * door_k)}" height="{FLOOR - 560}" rx="8" fill="{P["wood"]}"/>',
            ben(bx, FLOOR - 760 * 0.92, 0.92, t, [(a, "tired"), (at("the same email"), "worried")], full=True, walk=0 < wk < 1,
                look=0.8, pose="down"),
            clip_below(ellie(820, 900, 0.85, t, "sad", look=-0.6, pose="table"), 1080, "hm"),
            desk(600, 1080, 470), laptop_back(820, 1080, 0.9)]
    over = [scaled(pill(540, 300, "6:00 PM", 56), 540, 270, pop(t, a + 0.1, 0.3))]
    return doc(cam("".join(body), 1.03, cx=540, cy=1000) + "".join(over))


def s_ben(t):
    """Ben: "You were home all day. It's one email. If you really cared, you'd just do it." """
    a, b = seg(3)
    body = [room(night=0.4, warm=0.4), floor_lamp(980, 1.0),
            ben(330, FLOOR - 760 * 1.0, 1.0, t, "angry", full=True, talk=(a, b), look=0.6, pose=[(a, "down"), (a + 0.3, "open"), (b - 0.4, "down")],
                gesture=0.8),
            clip_below(ellie(820, 960, 0.9, t, [(a, "sad"), (at("really cared"), "worried")], look=-0.8, pose="table"), 1130, "hb"),
            desk(620, 1130, 460), laptop_back(820, 1130, 0.85)]
    over = [bubble(380, 330, "It's ONE email.", ease(ramp(t, at("one email") - 0.1, at("one email") + 0.2)), 60, (0.3, 1))]
    return doc(cam("".join(body), 1.0 + 0.06 * ramp(t, a, b), cx=420, cy=900) + "".join(over), "relationships")


def s_know(t):
    """Ellie says, "I know." She's heard versions of this her whole life. Messy. Careless. Lazy."""
    a = seg(4)[0]
    b = seg(6)[1]
    words = [("MESSY.", at("Messy."), 250, 420, -8), ("CARELESS.", at("Careless."), 800, 560, 6), ("LAZY.", at("Lazy."), 540, 300, -3)]
    bg = f'<rect width="{W}" height="{H}" fill="#3c4a5a"/>'
    body = [f'<circle cx="540" cy="1000" r="560" fill="url(#lamp)" opacity="0.35"/>',
            ellie(540, 1000, 1.25, t, [(a, "sad"), (at("Messy."), "worried"), (at("Lazy.") + 0.3, "sad")], talk=seg(5), look=0.0,
                  gaze_y=[(a, 0.0), (seg(6)[0], 0.6)], pose="down")]
    over = []
    for w, ta, x, y, rot in words:
        k = pop(t, ta, 0.3)
        over.append(scaled(f'<g transform="rotate({rot} {x} {y})">{anton(x, y, w, 120, "#ffffff" if w != "LAZY." else P["accent"])}</g>',
                           x, y - 40, k))
    shrink = 1.0 - 0.08 * ramp(t, at("Messy."), at("Lazy.") + 0.5)
    return doc(bg + cam("".join(body), shrink, cy=1100) + "".join(over), "loneliness")


def s_explains(t):
    """Later that night, Ellie does something she's never done. She doesn't apologize. She explains."""
    a, b = seg(7)
    body = [room(night=1.0), floor_lamp(980, 1.0), pendant(540, 0, 380, True),
            clip_below(ben(730, 930, 0.95, t, [(a, "tired"), (at("She explains"), "thinking")], look=-0.7, pose="table"), 1200, "xb"),
            clip_below(ellie(350, 930, 0.95, t, [(a, "sad"), (at("She doesn't"), "thinking"), (at("She explains"), "hopeful")],
                             look=[(a, 0.0), (at("She doesn't"), 0.7)], pose=[(a, "table"), (at("She explains"), "explain_r")]), 1200, "xe"),
            table(1200), mug(540, 1200, 0.8)]
    over = [scaled(pill(540, 330, "LATER THAT NIGHT", 50), 540, 300, pop(t, a, 0.3))]
    return doc(cam("".join(body), 1.0 + 0.05 * ramp(t, a, b), cy=950) + "".join(over), "reflection")


def s_shows(t):
    """She shows Ben her day. Eleven open tabs. Four crossed-out first lines. A cup of coffee gone cold."""
    a, b = seg(8)
    t_tabs, t_lines, t_cup = at("Eleven open tabs"), at("Four crossed-out"), at("A cup of")
    tabs = 1 + int(11 * ramp(t, t_tabs, t_tabs + 1.0))
    lines = ["Hi Mark,", "I hope this finds", "Just checking in", "Quick question"]
    n_lines = int(4 * ramp(t, t_lines - 0.1, t_lines + 1.2) + 0.999)
    body = [room(night=1.0), floor_lamp(980, 1.0), pendant(540, 0, 300, True),
            clip_below(ben(760, 1060, 0.9, t, "thinking", look=-0.5, pose="table"), 1320, "wb"),
            clip_below(ellie(330, 1060, 0.9, t, "worried", look=0.5, pose="open"), 1320, "we"),
            table(1320)]
    card = [f'<rect x="90" y="250" width="900" height="560" rx="24" fill="#2a2f3a" filter="url(#soft)"/>',
            f'<rect x="108" y="330" width="864" height="462" rx="12" fill="#fffaf3"/>']
    tw = 860 / 12
    for i in range(tabs):
        sk = pop(t, t_tabs + i * 0.09, 0.2) if i else 1.0
        card.append(scaled(f'<rect x="{112 + i * tw}" y="268" width="{tw - 6}" height="48" rx="10" fill="{"#fffaf3" if i == 0 else "#5b6273"}"/>',
                           112 + i * tw + tw / 2, 292, sk))
    for i in range(n_lines):
        y = 420 + i * 92
        card.append(txt(150, y, lines[i], 52, INK, 800, "start"))
        st = ramp(t, t_lines + i * 0.3, t_lines + i * 0.3 + 0.25)
        if st > 0:
            card.append(f'<line x1="140" y1="{y - 16}" x2="{140 + (len(lines[i]) * 28 + 20) * st}" y2="{y - 16}" stroke="{P["accent"]}" '
                        f'stroke-width="8" stroke-linecap="round"/>')
    over = [scaled("".join(card), 540, 530, pop(t, a + 0.2, 0.35)),
            scaled(mug(540, 1320, 1.1, steam=0.0) + pill(540, 1430, "COLD", 44, "#4f86a8"), 540, 1280, pop(t, t_cup, 0.3))]
    return doc(cam("".join(body), 1.0, cy=1100) + "".join(over), "reflection")


def s_starting(t):
    """Ellie: "I wasn't avoiding it. I was trying to start it all day. Starting is the hard part." """
    a, b = seg(9)
    t_hard = at("Starting is")
    body = [room(night=1.0), floor_lamp(980, 1.0), pendant(540, 0, 380, True),
            clip_below(ellie(350, 930, 1.0, t, [(a, "worried"), (t_hard, "sad")], talk=(a, b), look=0.8, pose="explain_r", gesture=0.7), 1210, "se"),
            clip_below(ben(740, 930, 1.0, t, [(a, "thinking"), (t_hard + 0.4, "sad")], look=-0.8, pose="table"), 1210, "sb"),
            table(1210), mug(560, 1210, 0.8)]
    over = [scaled(pill(540, 330, "STARTING IS THE HARD PART", 46, P["accent"]), 540, 300, pop(t, t_hard + 0.3, 0.35))]
    return doc(cam("".join(body), 1.0 + 0.08 * ramp(t, a, b), cx=420, cy=900) + "".join(over), "relationships")


def s_morning(t):
    """The next morning, he doesn't say "just focus." He sits down next to her with two coffees and says,
    Ben: "Read me the first line." """
    a = seg(10)[0]
    b = seg(11)[1]
    t_sit, t_read = at("He sits down"), seg(11)[0]
    wk = ramp(t, t_sit - 0.6, t_sit + 0.9)
    bx = 1180 - 380 * wk
    body = [room(warm=1.0), clock(250, 300, 80, 8.5),
            clip_below(ellie(420, 940, 0.95, t, [(a, "tired"), (t_read, "hopeful")], look=[(a, 0.0), (t_sit, 0.7)], pose="table"), 1200, "mo"),
            clip_below(ben(bx, 940, 0.95, t, [(a, "calm"), (t_read, "happy")], talk=seg(11), look=-0.7, pose="table",
                           walk=0 < wk < 1), 1200, "mb"),
            desk(70, 1200, 940), laptop_back(420, 1200, 0.75), mug(bx + 70, 1200, 0.85, steam=1.0, t=t) if wk >= 1 else "",
            mug(600, 1200, 0.85, steam=1.0, t=t) if wk >= 1 else ""]
    over = [scaled(pill(540, 520, "NEXT MORNING", 50), 540, 490, pop(t, a, 0.3)),
            bubble(700, 640, "Read me the\nfirst line.", ease(ramp(t, t_read - 0.1, t_read + 0.2)), 58, (0.4, 1))]
    return doc(cam("".join(body), 1.0 + 0.05 * ramp(t, a, b), cy=950) + "".join(over), "happiness")


def s_send(t):
    """It takes five minutes. She hits send before her coffee even gets cold.  + follow line (no card)."""
    a = seg(12)[0]
    t_send = at("hits send")
    body = [room(warm=1.0), clock(250, 300, 80, 8.5 + 5 / 60 * ramp(t, a, t_send)),
            clip_below(ellie(420, 940, 0.95, t, [(a, "thinking"), (t_send, "happy")], look=0.2, pose="table"), 1200, "so"),
            clip_below(ben(800, 940, 0.95, t, [(a, "calm"), (t_send, "happy")], look=-0.6, pose="table"), 1200, "sb"),
            desk(70, 1200, 940), laptop_back(420, 1200, 0.75), mug(900, 1200, 0.85, steam=1.0, t=t), mug(600, 1200, 0.85, steam=1.0, t=t)]
    sent = pop(t, t_send + 0.2, 0.35)
    card = (f'<rect x="240" y="380" width="600" height="300" rx="28" fill="#ffffff" filter="url(#soft)"/>'
            f'<circle cx="540" cy="490" r="70" fill="#8ba987"/>'
            f'<path d="M505,490 L530,518 L580,462" stroke="#ffffff" stroke-width="16" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            + txt(540, 630, "Sent", 64, INK))
    over = [scaled(pill(540, 300, "5 MINUTES", 54, P["accent"]), 540, 270, pop(t, a + 0.3, 0.3)), scaled(card, 540, 530, sent)]
    return doc(cam("".join(body), 1.0 + 0.04 * ramp(t, a, END), cy=950) + "".join(over), "happiness")


# name -> (frame fn, first segment, last segment); a scene runs from its first segment to the next scene
SCENES = {"hook": (s_hook, 0), "hours": (s_hours, 1), "home": (s_home, 2), "ben": (s_ben, 3), "know": (s_know, 4),
          "explains": (s_explains, 7), "shows": (s_shows, 8), "starting": (s_starting, 9), "morning": (s_morning, 10),
          "send": (s_send, 12)}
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
    cols = 8
    sheet = Image.new("RGB", (cols * 280, ((len(ims) + cols - 1) // cols) * 490), "white")
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % cols) * 280, (i // cols) * 490))
    out = tmp / "sheet.png"
    sheet.save(out)
    return out


def directives() -> Path:
    """script_v003 = script_v003_text text unchanged + one image directive per scene (at its first paragraph)."""
    from modules.common import atomic_write_text
    src = (PRJ / "scripts" / "script_v003_text.md").read_text()
    head, body = src.split("---\n", 2)[1], src.split("---\n", 2)[2]
    paras = [p for p in body.split("\n\n")]
    first = {SCENES[n][1]: n for n in ORDER}
    out, idx = [], 0
    for p in paras:
        lines = p.split("\n")
        textual = [l for l in lines if l.strip() and not l.startswith("## ")]
        if textual and idx in first:
            k = next(i for i, l in enumerate(lines) if l.strip() and not l.startswith("## "))
            lines.insert(k, f"<!-- image: illustrations/{first[idx]}.png -->")
        if textual:
            idx += 1
        out.append("\n".join(lines))
    dst = PRJ / "scripts" / "script_v003.md"
    atomic_write_text(dst, "---\n" + head + "---\n" + "\n\n".join(out))
    return dst


if __name__ == "__main__":
    cmd = sys.argv[1:2]
    if cmd == ["stills"]:
        print(stills(sys.argv[2:] or None))
    elif cmd == ["directives"]:
        print(directives())
    elif cmd == ["sample"]:
        build(["hook", "hours", "home"])
    else:
        build(sys.argv[1:] or None)
