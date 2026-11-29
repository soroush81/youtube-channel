"""Short (9:16) cut from 'Why We Say "I'm Fine" When We're Not'. Reuses the approved narration (no new TTS).

Run:  python stories/im_fine_short.py   -> creates/updates data/projects/short-im-fine
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.common import atomic_write_text  # noqa: E402
from modules.illustration_kit import render_svg, svg_doc  # noqa: E402
from modules.short_excerpt import build_excerpt_audio, new_short_project, vertical_from  # noqa: E402
from stories import why_we_say_im_fine as story  # noqa: E402
from stories.why_we_say_im_fine import DANI, LEAH, LIGHT, text, up  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "projects" / "why-we-say-im-fine"
VID = "short-im-fine"
DST = ROOT / "data" / "projects" / VID
TITLE = "She Said \"I'm Fine\" Three Times"

# (source paragraph, first word, end word (exclusive) or None, section)
CLIPS = [(0, 0, None, "HOOK"), (1, 0, None, "HOOK"), (12, 0, 41, "INSIGHT"), (20, 0, None, "CONCLUSION"),
         (28, 24, None, "CONCLUSION")]

SCRIPT = """---
title: {title}
format: short
video_id: short-im-fine
source: Excerpt of the approved script of 'Why We Say "I'm Fine" When We're Not' (script_v003). Narration reused, no new audio.
---

## HOOK
<!-- image: illustrations/dinner.png -->
<!-- image: illustrations/car.png | from: Then she walks -->

{p0}

<!-- image: illustrations/job_box.png -->
{p1}

## INSIGHT
<!-- image: illustrations/verdicts_vertical.png -->

{p2} [S1]

## CONCLUSION
<!-- image: illustrations/from_afar.png -->

{p3}

<!-- image: illustrations/trust.png -->
{p4}
"""


def verdicts_vertical() -> str:
    """Bruk, Scholl & Bless (2018): own vulnerability judged as weakness, others' as courage (schematic)."""
    b = ['<rect width="1080" height="1920" fill="#1d222c"/>',
         text(540, 200, "Showing vulnerability", 66, LIGHT, weight=900),
         text(540, 270, "Bruk, Scholl & Bless (2018)", 34, "#a39686", weight=700)]
    rows = [(DANI, "smile", "When someone else does it", "COURAGE", "#8aa37b", 420),
            (LEAH, "sad", "When I do it", "WEAKNESS", "#c0503a", 800)]
    for p, face, label, verdict, col, y in rows:
        b.append(f'<rect x="80" y="{y}" width="920" height="320" rx="30" fill="#2c3343"/>')
        b.append(f'<g clip-path="url(#c{y})">' + up(p, 250, y + 300, 1.0, face) + '</g>'
                 f'<defs><clipPath id="c{y}"><rect x="80" y="{y}" width="920" height="320" rx="30"/></clipPath></defs>')
        b.append(text(690, y + 120, label, 40, LIGHT, weight=800))
        b.append(f'<rect x="470" y="{y + 160}" width="440" height="100" rx="20" fill="{col}"/>'
                 + text(690, y + 232, verdict, 64, "#ffffff", weight=900))
    return svg_doc("".join(b), 1080, 1920)


def build_illustrations() -> None:
    d = DST / "visuals" / "illustrations"
    d.mkdir(parents=True, exist_ok=True)
    from modules.illustration_kit import speech_bubble
    from stories.why_we_say_im_fine import figure
    tweaks = {  # recomposed for the narrow 9:16 window
        "dinner": lambda s: s.replace(speech_bubble(1010, 250, "Good! Busy, but good."), speech_bubble(740, 250, "Good! Busy, but good.")),
        "from_afar": lambda s: s.replace(text(960, 980, "the bigger picture", 44, LIGHT, weight=900), ""),
        "trust": lambda s: s.replace(figure(760, 960, 0.8, LEAH, face="smile", arms="down"), figure(840, 960, 0.8, LEAH, face="smile", arms="down"))
                            .replace(figure(1160, 960, 0.8, DANI, face="laugh", arms="down"), figure(1080, 960, 0.8, DANI, face="laugh", arms="down")),
    }
    for name, cx in [("dinner", 0.5), ("car", 0.45), ("job_box", 0.5), ("from_afar", 0.5), ("trust", 0.5)]:
        svg = story.SCENES[name]()
        new = tweaks.get(name, lambda x: x)(svg)
        assert name not in tweaks or new != svg, name
        vertical_from(new, d / f"{name}.png", cx)
    svg = verdicts_vertical()
    (d / "verdicts_vertical.svg").write_text(svg, encoding="utf-8")
    render_svg(svg, d / "verdicts_vertical.png", 1080, 1920)


if __name__ == "__main__":
    new_short_project(SRC, DST, VID, TITLE + " (Short)")
    texts = build_excerpt_audio(SRC, DST, CLIPS, TITLE)
    atomic_write_text(DST / "scripts" / "script_v001.md", SCRIPT.format(title=TITLE, **{f"p{i}": t for i, t in enumerate(texts)}))
    build_illustrations()
    print("Built", DST)
