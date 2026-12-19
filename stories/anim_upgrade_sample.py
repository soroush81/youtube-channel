"""Before/after test of the animation upgrade on a real scene: the lunch scene of 'time-speeds-up'.

python stories/anim_upgrade_sample.py stills   -> before/after frames + side-by-side sheet
python stories/anim_upgrade_sample.py clip     -> 'after' clip of the lunch scene (+ a short walk test)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import stories.time_speeds_up_anim as T  # noqa: E402
from modules.character import character, ease_io  # noqa: E402
from modules.illustration_kit import render_svg  # noqa: E402
from modules.svg_anim import pop, ramp, render_animation  # noqa: E402
from stories.positive_thinking import JESS  # noqa: E402
from stories.positive_thinking_anim import speech  # noqa: E402
from stories.why_we_stay_up_late import LENA  # noqa: E402

OUT = ROOT / "exports" / "previews" / "anim_upgrade"
W, H = 1920, 1080


def lunch_room2(t: float) -> str:
    """Same room as before, more polished: gradient wall, framed window with daylight, plant, wood floor, contact shadows."""
    return ('<defs><linearGradient id="wall2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#efe1d1"/>'
            '<stop offset="1" stop-color="#e0ccb6"/></linearGradient>'
            '<linearGradient id="sky2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9fc4de"/><stop offset="1" stop-color="#cfe2ee"/></linearGradient>'
            '<linearGradient id="floor2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b98f6a"/><stop offset="1" stop-color="#a27a57"/></linearGradient>'
            '<linearGradient id="beam2" x1="1" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff6e0" stop-opacity="0.35"/>'
            '<stop offset="1" stop-color="#fff6e0" stop-opacity="0"/></linearGradient></defs>'
            '<rect width="1920" height="1080" fill="url(#wall2)"/>'
            '<rect y="700" width="1920" height="160" fill="#d9c3ab"/><rect y="696" width="1920" height="10" fill="#cdb69d"/>'
            '<rect y="860" width="1920" height="220" fill="url(#floor2)"/>'
            + "".join(f'<line x1="{x}" y1="860" x2="{x - 120}" y2="1080" stroke="#9a7351" stroke-width="3" opacity="0.5"/>' for x in range(160, 2100, 260))
            # window with frame, sill, clouds drifting, light beam
            + '<rect x="1290" y="130" width="480" height="400" rx="10" fill="#8a6d58"/>'
            '<rect x="1306" y="146" width="448" height="368" rx="4" fill="url(#sky2)"/>'
            f'<g opacity="0.9"><ellipse cx="{1380 + (t * 6) % 420}" cy="240" rx="60" ry="20" fill="#ffffff"/>'
            f'<ellipse cx="{1600 + (t * 4) % 300 - 150}" cy="320" rx="46" ry="16" fill="#ffffff"/></g>'
            '<rect x="1524" y="146" width="12" height="368" fill="#8a6d58"/><rect x="1306" y="324" width="448" height="12" fill="#8a6d58"/>'
            '<rect x="1270" y="520" width="520" height="22" rx="6" fill="#7a5f4c"/>'
            '<path d="M1306,514 L1754,514 L1500,1080 L900,1080 Z" fill="url(#beam2)"/>'
            # framed picture + plant
            '<rect x="150" y="150" width="320" height="220" rx="8" fill="#7a5f4c"/><rect x="166" y="166" width="288" height="188" rx="3" fill="#c9736b"/>'
            '<path d="M166,354 L250,270 L318,322 L454,212 L454,354 Z" fill="#f2d9b0"/><circle cx="400" cy="220" r="20" fill="#f6e3b8"/>'
            '<path d="M1790,702 L1840,702 L1832,768 L1798,768 Z" fill="#c9736b"/><rect x="1786" y="696" width="58" height="12" rx="4" fill="#b5625a"/>'
            + "".join(f'<ellipse cx="1815" cy="650" rx="11" ry="44" fill="{c}" transform="rotate({a + 2 * math.sin(t * 1.3 + a / 20):.2f} 1815 696)"/>'
                      for a, c in ((-58, "#5f8466"), (-30, "#6b8f71"), (0, "#77a07c"), (28, "#6b8f71"), (56, "#5f8466"))))


def table2(t: float) -> str:
    mug = lambda x: (f'<ellipse cx="{x}" cy="812" rx="46" ry="8" fill="#000" opacity="0.12"/>'  # noqa: E731
                     f'<path d="M{x - 34},752 L{x + 34},752 L{x + 30},810 Q{x},816 {x - 30},810 Z" fill="#f6f1ea"/>'
                     f'<path d="M{x + 32},764 q24,2 22,20 q-2,16 -24,16" stroke="#f6f1ea" stroke-width="9" fill="none"/>'
                     f'<ellipse cx="{x}" cy="753" rx="34" ry="7" fill="#7a4a32"/>'
                     + "".join(f'<path d="M{x - 10 + 12 * k},{735 - 4 * k} q{8 * math.sin(t * 2 + k)},-18 0,-36" stroke="#ffffff" stroke-width="5" '
                               f'fill="none" stroke-linecap="round" opacity="{0.35 + 0.15 * math.sin(t * 1.7 + k)}"/>' for k in range(2)))
    return ('<ellipse cx="960" cy="1040" rx="620" ry="30" fill="#000" opacity="0.14"/>'
            '<rect x="925" y="840" width="70" height="210" fill="#6b5240"/><rect x="925" y="840" width="70" height="40" fill="#000" opacity="0.15"/>'
            '<rect x="370" y="806" width="1180" height="40" rx="14" fill="#8a6d58"/>'
            '<rect x="370" y="806" width="1180" height="10" rx="5" fill="#a5856c"/>' + mug(560) + mug(1360))


def s_lunch_after(t: float) -> str:
    j = T.talk("So what did you do this year", "So what did you do this year")
    ln = T.talk("Work", "Work")
    lean = 34 * ease_io((t - (j[0] - 0.4)) / 0.7)
    lena = character(LENA, 640, 640, 1.0, t, expr=[(0, "calm"), (j[0] + 0.3, "thinking"), (j[1], "worried")],
                     talk=ln, words=T.WORDS, look=[(0, 0.4), (j[0] - 0.2, 1.0)], tilt=[(0, 0), (j[1], -4)], pose="table",
                     seed="lena")
    jess = character(JESS, 1280, 640, 1.0, t, expr=[(0, "happy"), (ln[0], "hopeful")], talk=j, words=T.WORDS,
                     look=[(0, -1.0)], tilt=[(0, 3)], pose="table", seed="jess")
    people = T.clip_below(lena + f'<g transform="translate({-lean:.1f},0)">{jess}</g>', 826, "lu2")
    body = [lunch_room2(t), people, table2(t)]
    body.append(speech(1280, 330, "So what did you do this year?", pop(t, j[0], 0.3) * (1 if t < ln[0] + 1.5 else 0), size=40))
    body.append(speech(640, 330, "Work?", pop(t, ln[0], 0.3), size=56))
    a = T.at("At lunch, her friend Jess")
    k = 1.0 + 0.04 * ease_io((t - a) / 8)
    return T.doc(f'<g transform="translate(960,540) scale({k:.4f}) translate(-960,-540)">{"".join(body)}</g>')


def s_walk(t: float) -> str:
    """Walk test: Lena walks across the street (legs with knees, arm swing, head bob, shadow)."""
    x = 300 + t * 210
    return T.doc(T.street(t, scroll=0) + character(LENA, x, 380, 0.62, t, expr="calm", full=True, walk=True, look=0.6,
                                                    seed="lena"))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    j = T.talk("So what did you do this year", "So what did you do this year")
    ln = T.talk("Work", "Work")
    if sys.argv[1:] == ["stills"]:
        from PIL import Image
        times = [j[0] + 0.6, ln[0] + 0.15, ln[1] + 0.8]
        rows = []
        for i, tt in enumerate(times):
            b = render_svg(T.s_lunch(tt), OUT / f"before_{i}.png", W, H)
            a = render_svg(s_lunch_after(tt), OUT / f"after_{i}.png", W, H)
            rows.append((b, a))
        sheet = Image.new("RGB", (1920, 3 * 540 + 2 * 10), "white")
        for i, (b, a) in enumerate(rows):
            sheet.paste(Image.open(b).resize((955, 537)), (0, i * 550))
            sheet.paste(Image.open(a).resize((955, 537)), (965, i * 550))
        sheet.save(OUT / "before_after_lunch_v1.png")
        print(OUT / "before_after_lunch_v1.png")
    elif sys.argv[1:] == ["clip"]:
        a = T.at("At lunch, her friend Jess")
        print(render_animation(s_lunch_after, a - 0.5, ln[1] + 2.5, OUT / "lunch_after.png", w=W, h=H))
        print(render_animation(s_walk, 0, 4, OUT / "walk_after.png", w=W, h=H))
