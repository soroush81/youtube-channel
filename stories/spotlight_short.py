"""Short (9:16) cut from 'Nobody Noticed As Much As You Think'. Reuses the approved narration (no new TTS).

Run:  python stories/spotlight_short.py   -> creates/updates data/projects/short-spotlight
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.common import atomic_write_text  # noqa: E402
from modules.illustration_kit import EMBER, _esc, render_svg, svg_doc, thought_bubble  # noqa: E402
from modules.short_excerpt import build_excerpt_audio, new_short_project, vertical_from  # noqa: E402
from stories import spotlight_effect as story  # noqa: E402
from stories.spotlight_effect import DEV, MAYA, generic_tee  # noqa: E402
from stories.why_we_stay_up_late import INK, LIGHT, MUTED, caption_bar, clip_below, text, up  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "projects" / "spotlight-effect"
VID = "short-spotlight"
DST = ROOT / "data" / "projects" / VID
TITLE = "She Was Sure Everyone Saw the Stain"

# (source paragraph, first word, end word (exclusive) or None, section)
CLIPS = [(0, 0, None, "HOOK"), (1, 0, None, "HOOK"),
         (16, 0, None, "STORY"), (17, 0, None, "STORY"), (18, 0, 29, "STORY"), (19, 0, None, "STORY"),
         (11, 0, 33, "INSIGHT"), (14, 0, None, "INSIGHT"),
         (25, 0, None, "CONCLUSION")]

SCRIPT = """---
title: "{title}"
format: short
video_id: short-spotlight
source: "Excerpt of the approved script of 'Nobody Noticed As Much As You Think' (script_v003). Narration reused, no new audio."
---

## HOOK
<!-- image: illustrations/spill.png -->
{p0}

<!-- image: illustrations/walk_in.png -->
<!-- image: illustrations/spotlight_on.png | from: And for the next -->
{p1}

## STORY
<!-- image: illustrations/sorry_vertical.png -->
{p2}

<!-- image: illustrations/what_stain_vertical.png -->
{p3}

<!-- image: illustrations/dev_haircut.png -->
{p4}

<!-- image: illustrations/maya_didnt_vertical.png -->
{p5}

## INSIGHT
<!-- image: illustrations/researchers_vertical.png -->
<!-- image: illustrations/tshirt_vertical.png | from: They asked college -->
{p6} [S1]

<!-- image: illustrations/result_vertical.png -->
{p7} [S1]

## CONCLUSION
<!-- image: illustrations/inner_vertical.png -->
{p8}
"""

BG = "#1d222c"
CREAM = "#e9dccb"
MAYA_RED = dict(MAYA, shirt="#c9736b")


def bubble(cx, y, lines, size=50, tail_x=None) -> str:
    """Big speech bubble for the narrow frame (several lines, tail pointing down)."""
    w = max(len(l) for l in lines) * size * 0.56 + 80
    h = 50 + len(lines) * size * 1.25
    x = cx - w / 2
    tx = tail_x if tail_x is not None else cx
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="40" fill="#f6f1ea"/>',
           f'<path d="M{tx - 22},{y + h - 4} L{tx},{y + h + 60} L{tx + 26},{y + h - 4} Z" fill="#f6f1ea"/>']
    for k, l in enumerate(lines):
        out.append(f'<text x="{cx}" y="{y + 40 + size + k * size * 1.25 - size * 0.2}" text-anchor="middle" font-family="Nunito" '
                   f'font-weight="800" font-size="{size}" fill="#2a2420">{_esc(l)}</text>')
    return "".join(out)


def pair(maya_face, dev_face, cid) -> str:
    return clip_below(up(MAYA_RED, 290, 1250, 1.6, maya_face) + up(DEV, 790, 1250, 1.6, dev_face), 1920, cid)


def sorry_vertical() -> str:
    b = [f'<rect width="1080" height="1920" fill="{CREAM}"/>', pair("strain", "calm", "sv"),
         bubble(480, 560, ["Sorry about yesterday.", "The coffee stain."], tail_x=300)]
    return svg_doc("".join(b), 1080, 1920)


def what_stain_vertical() -> str:
    b = [f'<rect width="1080" height="1920" fill="{CREAM}"/>', pair("calm", "look_left", "wv"),
         bubble(660, 660, ["What stain?"], size=64, tail_x=780), text(930, 650, "?", 140, EMBER, weight=900)]
    return svg_doc("".join(b), 1080, 1920)


def maya_didnt_vertical() -> str:
    b = [f'<rect width="1080" height="1920" fill="{CREAM}"/>', pair("look_right", "laugh", "mv"),
         '<g transform="translate(380,600) scale(1.7) translate(-380,-600)">' + thought_bubble(380, 600, "What haircut?", w=360, tail_to=(320, 720)) + '</g>']
    return svg_doc("".join(b), 1080, 1920)


def researchers_vertical() -> str:
    b = [f'<rect width="1080" height="1920" fill="{BG}"/>', text(540, 520, "2000", 120, EMBER, weight=900),
         text(540, 760, "Thomas Gilovich", 76, LIGHT, weight=900), text(540, 880, "Victoria Husted Medvec", 68, LIGHT, weight=900),
         text(540, 1000, "Kenneth Savitsky", 76, LIGHT, weight=900),
         text(540, 1180, "“The spotlight effect", 48, "#f2d9b0", weight=800),
         text(540, 1245, "in social judgment”", 48, "#f2d9b0", weight=800),
         text(540, 1340, "Journal of Personality", 38, "#8a8fb0", weight=700),
         text(540, 1390, "and Social Psychology", 38, "#8a8fb0", weight=700)]
    return svg_doc("".join(b), 1080, 1920)


def tshirt_vertical() -> str:
    b = [f'<rect width="1080" height="1920" fill="{CREAM}"/>', '<circle cx="540" cy="1000" r="460" fill="url(#glow)" opacity="0.3"/>',
         text(540, 420, "A shirt most students", 62, INK, weight=900), text(540, 500, "would be embarrassed", 62, INK, weight=900),
         text(540, 580, "to wear", 62, INK, weight=900),
         generic_tee(540, 760, 1.5), text(540, 1560, "Illustration: not the real shirt", 32, MUTED, weight=700)]
    return svg_doc("".join(b), 1080, 1920)


def result_vertical() -> str:
    """Study 1, footnote 3: estimate 46%, actual 23% (bars to scale)."""
    b = [f'<rect width="1080" height="1920" fill="{BG}"/>', text(540, 330, "The embarrassing T-shirt", 60, LIGHT, weight=900),
         text(540, 400, "Gilovich, Medvec & Savitsky (2000)", 34, "#a39686", weight=700)]
    base, scale = 1450, 16
    for x, lab1, lab2, v, col in [(320, "They", "guessed", 46, "#a39686"), (760, "Actually", "noticed", 23, EMBER)]:
        h = v * scale
        b.append(f'<rect x="{x - 150}" y="{base - h}" width="300" height="{h}" rx="20" fill="{col}"/>')
        b.append(text(x, base - h - 40, f"{v}%", 90, LIGHT, weight=900))
        b.append(text(x, base + 90, lab1, 50, "#f2d9b0", weight=800) + text(x, base + 155, lab2, 50, "#f2d9b0", weight=800))
    b.append(f'<rect x="100" y="{base}" width="880" height="8" fill="#5a4f55"/>')
    return svg_doc("".join(b), 1080, 1920)


def inner_vertical() -> str:
    b = [f'<rect width="1080" height="1920" fill="#14161a"/>', '<circle cx="540" cy="1000" r="460" fill="url(#glow)" opacity="0.6"/>',
         clip_below(up(MAYA, 540, 1150, 2.0, "calm"), 1920, "iv"), '<circle cx="540" cy="1110" r="60" fill="#fff2cf" opacity="0.5"/>',
         text(540, 420, "The spotlight", 90, LIGHT, weight=900), text(540, 530, "is on the inside.", 90, "#f2d9b0", weight=900)]
    return svg_doc("".join(b), 1080, 1920)


def build_illustrations() -> None:
    d = DST / "visuals" / "illustrations"
    d.mkdir(parents=True, exist_ok=True)
    tweaks = {  # recomposed for the narrow 9:16 window
        "spill": lambda s: s.replace(text(960, 120, "30 seconds before her presentation", 48, INK, weight=900), ""),
        "dev_haircut": lambda s: s.replace(thought_bubble(1450, 200, "Everyone's staring at my hair.", w=520, tail_to=(1100, 420)),
                                           thought_bubble(960, 170, "Everyone's staring at my hair.", w=520, tail_to=(1000, 330))),
    }
    for name, cx in [("spill", 0.5), ("walk_in", 0.40), ("spotlight_on", 0.5), ("dev_haircut", 0.5)]:
        svg = story.SCENES[name]()
        new = tweaks.get(name, lambda x: x)(svg)
        assert name not in tweaks or new != svg, name
        vertical_from(new, d / f"{name}.png", cx)
    for name, fn in [("sorry_vertical", sorry_vertical), ("what_stain_vertical", what_stain_vertical),
                     ("maya_didnt_vertical", maya_didnt_vertical), ("researchers_vertical", researchers_vertical),
                     ("tshirt_vertical", tshirt_vertical), ("result_vertical", result_vertical), ("inner_vertical", inner_vertical)]:
        svg = fn()
        (d / f"{name}.svg").write_text(svg, encoding="utf-8")
        render_svg(svg, d / f"{name}.png", 1080, 1920)


if __name__ == "__main__":
    new_short_project(SRC, DST, VID, TITLE + " (Short)")
    texts = build_excerpt_audio(SRC, DST, CLIPS, TITLE)
    atomic_write_text(DST / "scripts" / "script_v001.md", SCRIPT.format(title=TITLE, **{f"p{i}": t for i, t in enumerate(texts)}))
    build_illustrations()
    print("Built", DST)
