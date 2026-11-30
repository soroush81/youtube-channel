"""Short (9:16) cut from 'Revenge Bedtime Procrastination: Why We Stay Up Late'. Reuses the approved narration (no new TTS).

Run:  python stories/stay_up_late_short.py   -> creates/updates data/projects/short-stay-up-late
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.common import atomic_write_text  # noqa: E402
from modules.illustration_kit import render_svg, svg_doc, thought_bubble  # noqa: E402
from modules.short_excerpt import build_excerpt_audio, new_short_project, vertical_from  # noqa: E402
from stories import why_we_stay_up_late as story  # noqa: E402
from stories.why_we_stay_up_late import EMBER, LENA, LIGHT, clip_below, mug, text, up  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "projects" / "why-we-stay-up-late"
VID = "short-stay-up-late"
DST = ROOT / "data" / "projects" / VID
TITLE = "Why She's Still Awake at 1:14 A.M."

# (source paragraph, first word, end word (exclusive) or None, section)
CLIPS = [(0, 0, None, "HOOK"), (1, 0, None, "HOOK"), (2, 0, None, "HOOK"),
         (12, 0, 9, "INSIGHT"), (12, 31, None, "INSIGHT"), (16, 28, None, "INSIGHT"), (17, 0, None, "INSIGHT"),
         (26, 0, None, "SHIFT"), (35, 17, None, "CONCLUSION")]

SCRIPT = """---
title: "{title}"
format: short
video_id: short-stay-up-late
source: "Excerpt of the approved script of 'Revenge Bedtime Procrastination: Why We Stay Up Late' (script_v002). Narration reused, no new audio."
---

## HOOK
<!-- image: illustrations/bed_phone.png -->
{p0}

<!-- image: illustrations/swipe.png -->
{p1}

<!-- image: illustrations/one_more.png -->
{p2}

## INSIGHT
<!-- image: illustrations/name_vertical.png -->
{p3} [S1]

<!-- image: illustrations/definition_vertical.png -->
{p4} [S1]

<!-- image: illustrations/quotes_vertical.png -->
{p5} [S4]

<!-- image: illustrations/protest.png -->
{p6}

## SHIFT
<!-- image: illustrations/need_real.png -->
{p7}

## CONCLUSION
<!-- image: illustrations/ending_vertical.png -->
{p8}
"""

BG = "#1d222c"


def name_vertical() -> str:
    b = [f'<rect width="1080" height="1920" fill="{BG}"/>',
         text(540, 330, "Online, it's called", 50, "#a39686"),
         text(540, 490, "REVENGE", 140, "#ff8a5c", weight=900),
         text(540, 630, "bedtime", 100, LIGHT, weight=900),
         text(540, 750, "procrastination", 100, LIGHT, weight=900),
         f'<path d="M540,810 l0,110 m-40,-40 l40,40 l40,-40" stroke="#8a7e74" stroke-width="10" fill="none" stroke-linecap="round"/>',
         text(540, 1020, "Researchers: bedtime procrastination", 46, "#d9cfc2")]
    return svg_doc("".join(b), 1080, 1920)


def definition_vertical() -> str:
    b = ['<rect width="1080" height="1920" fill="#e9e4dc"/>',
         '<rect x="90" y="200" width="900" height="860" rx="40" fill="#f6f1ea" stroke="#d9cfc2" stroke-width="5"/>',
         text(540, 330, "Bedtime procrastination", 64, "#2a2420", weight=900),
         f'<rect x="290" y="370" width="500" height="6" rx="3" fill="{EMBER}"/>']
    for k, l in enumerate(["going to bed later", "than you intended,", "when nothing outside you", "is stopping you"]):
        b.append(text(540, 490 + k * 76, l, 54, "#2a2420"))
    b.append(text(540, 860, "Kroese, De Ridder, Evers", 38, "#2a2420") + text(540, 915, "& Adriaanse (2014)", 38, "#2a2420"))
    b.append(text(540, 985, "Frontiers in Psychology", 34, "#8a6d58"))
    return svg_doc("".join(b), 1080, 1920)


def quotes_vertical() -> str:
    b = [f'<rect width="1080" height="1920" fill="{BG}"/>',
         text(540, 200, "17 interviews", 64, LIGHT, weight=900),
         text(540, 265, "Nauts et al. (2019)", 36, "#a39686", weight=700)]
    b.append('<rect x="160" y="340" width="760" height="190" rx="95" fill="#f2e6d8"/>'
             '<circle cx="300" cy="570" r="20" fill="#f2e6d8"/><circle cx="270" cy="610" r="12" fill="#f2e6d8"/>'
             + text(540, 462, "“I deserved it.”", 76, "#2a2420", weight=900))
    b.append('<rect x="110" y="650" width="860" height="400" rx="40" fill="#2a2f3a" stroke="#5a4f55" stroke-width="4"/>')
    for k, l in enumerate(["“a way of revolting", "against all the", "obligations that", "you have.”"]):
        b.append(text(540, 760 + k * 76, l, 56, "#ff8a5c" if k == 0 else LIGHT, weight=900))
    b.append(clip_below(up(LENA, 540, 1650, 0.9, "calm"), 1920, "qv") + mug(540, 1800, 0.8))
    return svg_doc("".join(b), 1080, 1920)


def ending_vertical() -> str:
    b = ['<rect width="1080" height="1920" fill="url(#wall_day)"/>', '<circle cx="540" cy="820" r="520" fill="url(#glow)" opacity="0.3"/>',
         text(540, 560, "What was I", 90, LIGHT, weight=900), text(540, 670, "missing today?", 90, LIGHT, weight=900),
         text(540, 820, "How can I give it to myself", 50, "#f2d9b0"), text(540, 885, "a little earlier tomorrow?", 50, "#f2d9b0"),
         mug(540, 1700, 2.0)]
    return svg_doc("".join(b), 1080, 1920)


def build_illustrations() -> None:
    d = DST / "visuals" / "illustrations"
    d.mkdir(parents=True, exist_ok=True)
    tweaks = {  # recomposed for the narrow 9:16 window
        "one_more": lambda s: s.replace(thought_bubble(1130, 220, "Just one more.", w=440, tail_to=(900, 470)),
                                        thought_bubble(860, 220, "Just one more.", w=440, tail_to=(860, 460)))
                             .replace(up(LENA, 860, 640, 1.0, "calm"), clip_below(up(LENA, 860, 640, 1.0, "calm"), 900, "om")),
        "bed_phone": lambda s: s.replace(up(LENA, 860, 640, 1.0, "sad"), clip_below(up(LENA, 860, 640, 1.0, "sad"), 900, "bp")),
        "protest": lambda s: s.replace(story.caption_bar("a quiet protest against a day that belonged to everyone else"), ""),
    }
    for name, cx in [("bed_phone", 0.45), ("swipe", 0.5), ("one_more", 0.45), ("protest", 0.72), ("need_real", 0.5)]:
        svg = story.SCENES[name]()
        new = tweaks.get(name, lambda x: x)(svg)
        assert name not in tweaks or new != svg, name
        vertical_from(new, d / f"{name}.png", cx)
    for name, fn in [("name_vertical", name_vertical), ("definition_vertical", definition_vertical),
                     ("quotes_vertical", quotes_vertical), ("ending_vertical", ending_vertical)]:
        svg = fn()
        (d / f"{name}.svg").write_text(svg, encoding="utf-8")
        render_svg(svg, d / f"{name}.png", 1080, 1920)


if __name__ == "__main__":
    new_short_project(SRC, DST, VID, TITLE + " (Short)")
    texts = build_excerpt_audio(SRC, DST, CLIPS, TITLE)
    atomic_write_text(DST / "scripts" / "script_v001.md", SCRIPT.format(title=TITLE, **{f"p{i}": t for i, t in enumerate(texts)}))
    build_illustrations()
    print("Built", DST)
