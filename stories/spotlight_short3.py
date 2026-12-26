"""Short S6b (owner, 2026-12-16: "یه شورت متفاوت برا ویدیوی شیش در بیار"): a second Short from video 6
'Nobody Noticed As Much As You Think', different moments from S6 (which used the stain, "What stain?", the haircut,
the T-shirt result and the inner spotlight). This one: the everyday moments (voice crack, the wrong wave, the typo),
Maya scanning the table, the proud-shirt study (fewer than one in ten noticed), and the ending where she shrugs.
Opens on the strongest line (no scene-setting). Reuses the approved narration (no new TTS). Original full-screen look.

Run:  python stories/spotlight_short3.py   -> creates data/projects/short-spotlight-3
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.common import atomic_write_text  # noqa: E402
from modules.illustration_kit import render_svg  # noqa: E402
from modules.short_excerpt import build_excerpt_audio, new_short_project, vertical_from  # noqa: E402
from stories import spotlight_effect as story  # noqa: E402
from stories.spotlight_short import BG, EMBER, LIGHT, researchers_vertical, svg_doc, text  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "projects" / "spotlight-effect"
VID = "short-spotlight-3"
DST = ROOT / "data" / "projects" / VID
TITLE = "Why You Feel Like Everyone Is Watching You"

# (source narration segment, first word, end word (exclusive) or None, section)
CLIPS = [(3, 5, None, "HOOK"), (4, 0, None, "HOOK"),
         (7, 0, None, "STORY"),
         (11, 0, 17, "INSIGHT"), (20, 11, None, "INSIGHT"),
         (35, 0, None, "CONCLUSION"), (36, 0, None, "CONCLUSION"), (37, 0, None, "CONCLUSION")]

SCRIPT = """---
title: "{title}"
format: short
video_id: short-spotlight-3
source: "Excerpt of the approved script of 'Nobody Noticed As Much As You Think' (script_v003). Narration reused, no new audio."
---

## HOOK
<!-- image: illustrations/moments.png -->
{p0}

<!-- image: illustrations/spotlight_you.png -->
{p1}

## STORY
<!-- image: illustrations/scan_priya.png -->
<!-- image: illustrations/scan_dev.png | from: Dev, three seats away -->
<!-- image: illustrations/scan_boss.png | from: Her manager smiles -->
{p2}

## INSIGHT
<!-- image: illustrations/researchers_vertical.png -->
{p3} [S1]

<!-- image: illustrations/proud_shirt_vertical.png -->
<!-- image: illustrations/result2_vertical.png | from: They guessed that almost half -->
{p4} [S1]

## CONCLUSION
<!-- image: illustrations/sleeve.png -->
{p5}

<!-- image: illustrations/shrug.png -->
{p6}

<!-- image: illustrations/nobody_noticed.png -->
{p7}
"""

CROPS = [("moments", 0.5), ("spotlight_you", 0.5), ("scan_priya", 0.22), ("scan_dev", 0.5), ("scan_boss", 0.78),
         ("sleeve", 0.5), ("shrug", 0.36), ("nobody_noticed", 0.5)]
# the 16:9 caption bar doesn't fit the 9:16 window (burned-in captions say the line anyway)
TWEAKS = {"spotlight_you": lambda s: s.replace(story.caption_bar("Like a spotlight just switched on"), "")}


def proud_shirt_vertical() -> str:
    b = ['<rect width="1080" height="1920" fill="#e9dccb"/>', '<circle cx="540" cy="1050" r="460" fill="url(#glow)" opacity="0.3"/>',
         story.generic_tee(540, 760, 1.5, icon="star", col="#a9c3d6"),
         text(540, 420, "Study 2:", 70, story.INK, weight=900), text(540, 510, "a shirt they were", 64, story.INK, weight=900),
         text(540, 590, "proud to wear", 64, story.INK, weight=900)]
    return svg_doc("".join(b), 1080, 1920)


def result2_vertical() -> str:
    """Study 2: estimate 48%, actual 8% (bars to scale, as in the long video)."""
    b = [f'<rect width="1080" height="1920" fill="{BG}"/>', text(540, 330, "The shirt they liked", 60, LIGHT, weight=900),
         text(540, 400, "Gilovich, Medvec & Savitsky (2000)", 34, "#a39686", weight=700)]
    base, scale = 1450, 16
    for x, lab1, lab2, v, col in [(320, "They", "guessed", 48, "#a39686"), (760, "Actually", "noticed", 8, EMBER)]:
        h = v * scale
        b.append(f'<rect x="{x - 150}" y="{base - h}" width="300" height="{h}" rx="20" fill="{col}"/>')
        b.append(text(x, base - h - 40, f"{v}%", 90, LIGHT, weight=900))
        b.append(text(x, base + 90, lab1, 50, "#f2d9b0", weight=800) + text(x, base + 155, lab2, 50, "#f2d9b0", weight=800))
    b.append(f'<rect x="100" y="{base}" width="880" height="8" fill="#5a4f55"/>')
    return svg_doc("".join(b), 1080, 1920)


def build_illustrations() -> None:
    d = DST / "visuals" / "illustrations"
    d.mkdir(parents=True, exist_ok=True)
    for name, cx in CROPS:
        svg = story.SCENES[name]()
        new = TWEAKS.get(name, lambda x: x)(svg)
        assert name not in TWEAKS or new != svg, name
        vertical_from(new, d / f"{name}.png", cx)
    for name, fn in [("researchers_vertical", researchers_vertical), ("proud_shirt_vertical", proud_shirt_vertical),
                     ("result2_vertical", result2_vertical)]:
        svg = fn()
        (d / f"{name}.svg").write_text(svg, encoding="utf-8")
        render_svg(svg, d / f"{name}.png", 1080, 1920)


if __name__ == "__main__":
    new_short_project(SRC, DST, VID, TITLE + " (Short)")
    texts = build_excerpt_audio(SRC, DST, CLIPS, TITLE)
    texts[4] = texts[4][:1].upper() + texts[4][1:]          # the clip starts mid-sentence at "students"
    atomic_write_text(DST / "scripts" / "script_v001.md", SCRIPT.format(title=TITLE, **{f"p{i}": t for i, t in enumerate(texts)}))
    build_illustrations()
    print("Built", DST)
