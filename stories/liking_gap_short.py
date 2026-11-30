"""Short (9:16) cut from 'They Probably Liked You More Than You Think'. Reuses the approved narration (no new TTS).

Run:  python stories/liking_gap_short.py   -> creates/updates data/projects/short-liking-gap
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.common import atomic_write_text  # noqa: E402
from modules.illustration_kit import render_svg, speech_bubble, svg_doc, thought_bubble  # noqa: E402
from modules.short_excerpt import build_excerpt_audio, new_short_project  # noqa: E402
from stories.why_we_stay_up_late import clip_below  # noqa: E402
from stories.the_liking_gap import JESS, ROOMIE, SAM, blanket, bed, lying, text, up  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "projects" / "the-liking-gap"
VID = "short-liking-gap"
DST = ROOT / "data" / "projects" / VID
TITLE = "He Was Sure She Didn't Like Him"

# (source paragraph, first word, end word (exclusive) or None, section)
CLIPS = [(0, 0, None, "HOOK"), (1, 0, None, "HOOK"), (6, 15, None, "INSIGHT"), (7, 0, 26, "INSIGHT"),
         (18, 0, None, "SHIFT"), (25, 0, None, "CONCLUSION")]

SCRIPT = """---
title: "{title}"
format: short
video_id: short-liking-gap
source: "Excerpt of the approved script of 'They Probably Liked You More Than You Think' (script_v004). Narration reused, no new audio."
---

## HOOK
<!-- image: illustrations/sam_bed_v.png -->
{p0}

<!-- image: illustrations/jess_v.png -->
{p1} [S1]

## INSIGHT
<!-- image: illustrations/lab_v.png -->
{p2} [S1]

<!-- image: illustrations/gap_v.png -->
{p3} [S1]

## SHIFT
<!-- image: illustrations/split_v.png -->
{p4}

## CONCLUSION
<!-- image: illustrations/coffee_v.png -->
{p5}
"""

NIGHT = "#161a22"
LIGHT = "#f2e6d8"
W, H = 1080, 1920
# Burned-in captions sit around y 1100-1450: keep text out of that band.


def night_window(x, y) -> str:
    return (f'<rect x="{x}" y="{y}" width="300" height="320" rx="8" fill="#1b2638" stroke="#2c2a33" stroke-width="14"/>'
            f'<line x1="{x + 150}" y1="{y}" x2="{x + 150}" y2="{y + 320}" stroke="#2c2a33" stroke-width="10"/>'
            f'<circle cx="{x + 220}" cy="{y + 80}" r="28" fill="#f4ead8" opacity="0.85"/><circle cx="{x + 234}" cy="{y + 70}" r="25" fill="#1b2638"/>')


def sam_in_bed(y=1560, s=0.85) -> str:
    return bed(150, y, w=860) + lying(SAM, 330, y - 60, s, "sad") + blanket(410, y - 40, 600)


def sam_bed_v() -> str:
    b = [f'<rect width="{W}" height="{H}" fill="{NIGHT}"/>', night_window(700, 620),
         '<rect x="765" y="980" width="170" height="110" rx="12" fill="#2a2f3a"/>', text(850, 1055, "1:07", 56, "#ff9a6a", weight=900),
         sam_in_bed()]
    b.append(thought_bubble(400, 260, "I talked too much.", w=520))
    b.append(thought_bubble(560, 520, "That joke was weird.", w=540))
    b.append(thought_bubble(330, 800, "She was just being polite.", w=560))
    return svg_doc("".join(b), W, H)


def couch_v(y=1000) -> str:
    """Jess and her roommate on a couch (centered for 9:16)."""
    x0 = 140
    return (f'<rect x="{x0 - 40}" y="{y - 400}" width="880" height="190" rx="56" fill="#46546f"/>'
            + up(JESS, x0 + 240, y - 310, 0.95, "laugh") + up(ROOMIE, x0 + 560, y - 320, 0.95, "smile")
            + f'<rect x="{x0}" y="{y - 180}" width="800" height="100" rx="30" fill="#5b6b8c"/>'
              f'<rect x="{x0 - 80}" y="{y - 240}" width="110" height="200" rx="44" fill="#5b6b8c"/>'
              f'<rect x="{x0 + 770}" y="{y - 240}" width="110" height="200" rx="44" fill="#5b6b8c"/>'
              f'<rect x="{x0 - 40}" y="{y - 100}" width="880" height="140" rx="18" fill="#46546f"/>')


def jess_v() -> str:
    b = ['<rect width="1080" height="1920" fill="url(#wall_night)"/>', '<rect y="1040" width="1080" height="880" fill="url(#floor)"/>',
         '<circle cx="540" cy="760" r="460" fill="url(#glow)" opacity="0.25"/>', couch_v(1040)]
    b.append('<rect x="120" y="200" width="840" height="170" rx="60" fill="#f2e6d8"/>'
             '<path d="M300,366 L270,430 L360,366 Z" fill="#f2e6d8"/>'
             + text(540, 270, "I met someone really", 56, "#2a2420", weight=900)
             + text(540, 336, "nice tonight!", 56, "#2a2420", weight=900))
    return svg_doc("".join(b), W, H)


def lab_v() -> str:
    b = ['<rect width="1080" height="1920" fill="#e9e4dc"/><rect y="1040" width="1080" height="880" fill="#cfc6b8"/>',
         text(540, 210, "Pairs of strangers", 66, "#2a2420", weight=900),
         text(540, 290, "talked for about five minutes", 44, "#5a4f55"),
         text(540, 360, "Boothby, Cooney, Sandstrom & Clark (2018)", 32, "#8a6d58", weight=700)]
    b.append(clip_below(up(dict(shirt="#d9a441", skin="#f0c4a0", hair="#3b2418", hair_style="long"), 330, 840, 0.95, "look_right")
                        + up(dict(shirt="#5f8f8b", skin="#c68a5e", hair="#2b1d16", hair_style="curly"), 750, 840, 0.95, "look_left"), 1030, "lb"))
    b.append('<rect x="120" y="1020" width="840" height="34" rx="12" fill="#a8743f"/>')
    for k, q in enumerate(["How much do you like them?", "How much do they like you?"]):
        y = 1560 + k * 130
        b.append(f'<rect x="120" y="{y - 70}" width="840" height="100" rx="40" fill="#f6f1ea" stroke="#d9cfc2" stroke-width="4"/>'
                 + text(540, y, q, 44, "#2a2420", weight=900))
    return svg_doc("".join(b), W, H)


def gap_v() -> str:
    b = ['<rect width="1080" height="1920" fill="#1d222c"/>',
         text(540, 230, "The liking gap", 84, LIGHT, weight=900),
         text(540, 310, "How much did they like me?", 46, "#d9cfc2")]
    b.append(f'<rect x="200" y="620" width="260" height="400" rx="18" fill="#8a7e74"/>'
             f'<rect x="620" y="420" width="260" height="600" rx="18" fill="#D98E5F"/>'
             f'<rect x="140" y="1020" width="800" height="8" fill="#5a4f55"/>')
    b.append(text(330, 590, "my guess", 48, LIGHT, weight=900) + text(750, 390, "the truth", 48, "#ff8a5c", weight=900))
    b.append(text(540, 1520, "The direction of the pattern, not real data", 30, "#a39686", weight=700))
    return svg_doc("".join(b), W, H)


def split_v() -> str:
    """Top: Jess, happy, thinking of him. Bottom: Sam in bed, sure she didn't care."""
    defs = ('<defs><clipPath id="top"><rect width="1080" height="955"/></clipPath>'
            '<clipPath id="bot"><rect y="965" width="1080" height="955"/></clipPath></defs>')
    top = ('<g clip-path="url(#top)"><rect width="1080" height="960" fill="#5a4f55"/>'
           '<circle cx="540" cy="620" r="420" fill="url(#glow)" opacity="0.35"/>'
           + up(JESS, 540, 760, 1.0, "laugh") + '</g>')
    bot = (f'<g clip-path="url(#bot)"><rect y="960" width="1080" height="960" fill="{NIGHT}"/>'
           + night_window(700, 1030) + sam_in_bed(1820, 0.8) + '</g>')
    b = [defs, top, bot, f'<rect y="955" width="1080" height="10" fill="{LIGHT}"/>',
         speech_bubble(330, 220, "He was so nice!"),
         thought_bubble(380, 1530, "She didn't like me.", w=520)]
    return svg_doc("".join(b), W, H)


def coffee_v() -> str:
    b = ['<rect width="1080" height="1920" fill="url(#wall_day)"/>', '<rect y="1100" width="1080" height="820" fill="url(#floor)"/>',
         '<rect x="370" y="220" width="340" height="360" rx="8" fill="#a9c3d6" stroke="#5a4a40" stroke-width="14"/>'
         '<line x1="540" y1="220" x2="540" y2="580" stroke="#5a4a40" stroke-width="10"/>',
         '<circle cx="540" cy="820" r="460" fill="url(#glow)" opacity="0.3"/>',
         clip_below(up(SAM, 320, 900, 0.95, "laugh") + up(JESS, 760, 900, 0.95, "laugh"), 1050, "cf"),
         '<rect x="120" y="1040" width="840" height="34" rx="12" fill="#8a6d58"/><rect x="520" y="1074" width="40" height="400" fill="#5a4537"/>']
    for cx in (440, 640):
        b.append(f'<rect x="{cx - 34}" y="960" width="68" height="80" rx="10" fill="#f2e6d8"/><path d="M{cx + 34},980 q30,10 0,40" stroke="#f2e6d8" stroke-width="10" fill="none"/>'
                 f'<path d="M{cx - 10},940 q10,-20 0,-40 M{cx + 10},940 q10,-20 0,-40" stroke="#d9cfc2" stroke-width="5" fill="none"/>')
    return svg_doc("".join(b), W, H)


def build_illustrations() -> None:
    d = DST / "visuals" / "illustrations"
    d.mkdir(parents=True, exist_ok=True)
    for name, fn in [("sam_bed_v", sam_bed_v), ("jess_v", jess_v), ("lab_v", lab_v), ("gap_v", gap_v),
                     ("split_v", split_v), ("coffee_v", coffee_v)]:
        svg = fn()
        (d / f"{name}.svg").write_text(svg, encoding="utf-8")
        render_svg(svg, d / f"{name}.png", W, H)


if __name__ == "__main__":
    new_short_project(SRC, DST, VID, TITLE + " (Short)")
    texts = build_excerpt_audio(SRC, DST, CLIPS, TITLE)
    atomic_write_text(DST / "scripts" / "script_v001.md", SCRIPT.format(title=TITLE, **{f"p{i}": t for i, t in enumerate(texts)}))
    build_illustrations()
    print("Built", DST)
