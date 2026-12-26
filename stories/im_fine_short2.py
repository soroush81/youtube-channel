"""Second Short (9:16) cut from 'Why We Say "I'm Fine" When We're Not': the phone call / double standard.
Reuses the approved narration (no new TTS). The first Short (stories/im_fine_short.py) used the dinner hook.

Run:  python stories/im_fine_short2.py   -> creates/updates data/projects/short-im-fine-2
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.common import atomic_write_text  # noqa: E402
from modules.illustration_kit import EMBER, render_svg, svg_doc, thought_bubble  # noqa: E402
from modules.short_excerpt import build_excerpt_audio, new_short_project, vertical_from  # noqa: E402
from stories.im_fine_short import verdicts_vertical  # noqa: E402
from stories.spotlight_short import bubble  # noqa: E402
from stories.why_we_say_im_fine import DANI, LEAH, LIGHT, call_split, text, up  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "projects" / "why-we-say-im-fine"
VID = "short-im-fine-2"
DST = ROOT / "data" / "projects" / VID
TITLE = "She Called Her Friend Brave. Then Judged Herself."

# (source paragraph, first word, end word (exclusive) or None, section)
CLIPS = [(6, 18, None, "HOOK"), (7, 0, 16, "STORY"), (7, 26, None, "STORY"), (8, 0, None, "STORY"), (9, 0, None, "STORY"),
         (12, 7, 41, "INSIGHT"), (22, 4, None, "CONCLUSION")]

SCRIPT = """---
title: "{title}"
format: short
video_id: short-im-fine-2
source: "Excerpt of the approved script of 'Why We Say \\"I'm Fine\\" When We're Not' (script_v003). Narration reused, no new audio."
---

## HOOK
<!-- image: illustrations/dani_call_v.png -->
{p0}

## STORY
<!-- image: illustrations/leah_admires_v.png -->
{p1}

{p2}

<!-- image: illustrations/leah_doubt_v.png -->
{p3}

<!-- image: illustrations/two_verdicts_v.png -->
{p4}

## INSIGHT
<!-- image: illustrations/verdicts_vertical.png -->
{p5} [S1]

## CONCLUSION
<!-- image: illustrations/friend_mirror_v.png -->
{p6}
"""

BG = "#2c3343"


def dani_call_v() -> str:
    b = call_split("sad", "calm", None, None)
    return b.replace("</svg>", bubble(480, 110, ["I've been having", "panic attacks at work."], size=34, tail_x=420) + "</svg>")


def leah_admires_v() -> str:
    b = call_split("sad", "smile", None, None).replace(
        "</svg>", thought_bubble(1440, 220, "That must have been so hard to say.", w=440, tail_to=(1440, 520)) + "</svg>")
    heart = f'<path d="M1660,470 c-20,-30 -60,-10 -40,20 l40,40 l40,-40 c20,-30 -20,-50 -40,-20 z" fill="{EMBER}"/>'
    return b.replace("</svg>", heart + "</svg>")


def leah_doubt_v() -> str:
    return call_split("calm", "sad", None, None).replace(
        "</svg>", thought_bubble(1440, 220, "She'd think I was a failure.", w=440, tail_to=(1440, 520)) + "</svg>")


def two_verdicts_v() -> str:
    """Same honesty, two verdicts, stacked for the narrow frame."""
    b = [f'<rect width="1080" height="1920" fill="{BG}"/>']
    for p, face, word, col, label, y in [(DANI, "calm", "BRAVE", "#8aa37b", "Dani, as Leah sees her", 160),
                                         (LEAH, "sad", "FAILURE", "#c0503a", "Leah, as Leah sees herself", 1010)]:
        b.append(f'<rect x="80" y="{y}" width="920" height="760" rx="36" fill="#232937"/>')
        b.append(f'<g clip-path="url(#v{y})">' + up(p, 540, y + 600, 1.25, face) + '</g>'
                 f'<defs><clipPath id="v{y}"><rect x="80" y="{y}" width="920" height="760" rx="36"/></clipPath></defs>')
        b.append(f'<rect x="300" y="{y + 50}" width="480" height="130" rx="24" fill="{col}"/>' + text(540, y + 140, word, 84, "#ffffff", weight=900))
        b.append(text(540, y + 250, label, 46, LIGHT))
    return svg_doc("".join(b), 1080, 1920)


def friend_mirror_v() -> str:
    """Flip the perspective: what would I think if my best friend told me this?"""
    b = [f'<rect width="1080" height="1920" fill="{BG}"/>',
         '<rect x="300" y="200" width="480" height="680" rx="240" fill="#a9c3d6" opacity="0.25" stroke="#f2e6d8" stroke-width="14"/>',
         '<g clip-path="url(#mir)">' + up(DANI, 540, 760, 1.0, "smile") + '</g>'
         '<defs><clipPath id="mir"><rect x="300" y="200" width="480" height="680" rx="240"/></clipPath></defs>',
         '<g clip-path="url(#low)">' + up(LEAH, 540, 1600, 1.7, "calm") + '</g>'
         '<defs><clipPath id="low"><rect width="1080" height="1920"/></clipPath></defs>',
         '<g transform="translate(540 1030) scale(1.5) translate(-540 -1030)">'
         + thought_bubble(540, 1030, "If my best friend told me this…", w=480, tail_to=(470, 1130)) + '</g>']
    return svg_doc("".join(b), 1080, 1920)


def build_illustrations() -> None:
    d = DST / "visuals" / "illustrations"
    d.mkdir(parents=True, exist_ok=True)
    vertical_from(dani_call_v(), d / "dani_call_v.png", 0.25)
    vertical_from(leah_admires_v(), d / "leah_admires_v.png", 0.75)
    vertical_from(leah_doubt_v(), d / "leah_doubt_v.png", 0.75)
    for name, fn in [("two_verdicts_v", two_verdicts_v), ("verdicts_vertical", verdicts_vertical), ("friend_mirror_v", friend_mirror_v)]:
        svg = fn()
        (d / f"{name}.svg").write_text(svg, encoding="utf-8")
        render_svg(svg, d / f"{name}.png", 1080, 1920)


if __name__ == "__main__":
    wav = SRC / "audio" / "narration.wav"
    if not wav.exists():  # only the mp3 is kept in git; decode it once (same mastered audio)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(SRC / "audio" / "narration.mp3"), "-ac", "1",
                        "-ar", "44100", str(wav)], check=True)
    new_short_project(SRC, DST, VID, TITLE + " (Short)")
    texts = build_excerpt_audio(SRC, DST, CLIPS, TITLE)
    atomic_write_text(DST / "scripts" / "script_v001.md", SCRIPT.format(title=TITLE, **{f"p{i}": t for i, t in enumerate(texts)}))
    build_illustrations()
    print("Built", DST)
