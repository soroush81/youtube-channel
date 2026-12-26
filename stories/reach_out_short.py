"""Short S4 (9:16) cut from 'Why We Don't Reach Out to Old Friends': both friends waiting for the other to write.
Reuses the approved narration (no new TTS). Idea from the vidIQ competitor analysis (2026-12-01): a two-perspective
micro-story Short broke out. Opens on the strongest moment (she types the message), not on scene-setting.

Run:  python stories/reach_out_short.py   -> creates/updates data/projects/short-reach-out
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.common import atomic_write_text  # noqa: E402
from modules.short_excerpt import build_excerpt_audio, new_short_project, vertical_from  # noqa: E402
from stories import why_we_dont_reach_out as V4  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "projects" / "why-we-dont-reach-out"
VID = "short-reach-out"
DST = ROOT / "data" / "projects" / VID
TITLE = "She Almost Texted Her. Her Friend Almost Did Too."

# (source paragraph, first word, end word (exclusive) or None, section)
CLIPS = [(1, 0, 18, "HOOK"), (2, 0, None, "HOOK"), (7, 0, None, "STORY"), (9, 0, None, "STORY"),
         (12, 0, 13, "INSIGHT"), (13, 0, 10, "INSIGHT"), (27, 17, None, "CONCLUSION"), (29, 0, 24, "CONCLUSION")]

SCRIPT = """---
title: "{title}"
format: short
video_id: short-reach-out
source: "Excerpt of the approved script of 'Why We Don't Reach Out to Old Friends' (script_v002). Narration reused, no new audio."
---

## HOOK
<!-- image: illustrations/draft_v.png -->
{p0}

<!-- image: illustrations/deleting_v.png -->
{p1}

## STORY
<!-- image: illustrations/maya_lunch_v.png -->
<!-- image: illustrations/old_photo_v.png | from: There's one -->
<!-- image: illustrations/maya_hesitates_v.png | from: She thinks -->
{p2}

<!-- image: illustrations/two_sides_claire_v.png -->
<!-- image: illustrations/two_sides_maya_v.png | from: Same hesitation -->
{p3}

## INSIGHT
<!-- image: illustrations/note_study_v.png -->
{p4} [S1]

<!-- image: illustrations/gap_v.png -->
{p5} [S1]

## CONCLUSION
<!-- image: illustrations/sent_v.png -->
{p6}

<!-- image: illustrations/reply_v.png -->
{p7}
"""

SCENES = [("draft_v", V4.draft, 0.5), ("deleting_v", V4.deleting, 0.5), ("maya_lunch_v", V4.maya_lunch, 0.5),
          ("old_photo_v", V4.old_photo, 0.5), ("maya_hesitates_v", V4.maya_hesitates, 0.62),
          ("two_sides_claire_v", V4.two_sides, 0.25), ("two_sides_maya_v", V4.two_sides, 0.75),
          ("note_study_v", V4.note_study, 0.5), ("gap_v", V4.gap, 0.5), ("sent_v", V4.sent, 0.5), ("reply_v", V4.reply, 0.5)]


def note_study_vertical() -> str:
    """The note study as a native 9:16 card (the 16:9 title would be cut off)."""
    from modules.illustration_kit import render_svg, svg_doc  # noqa: F401
    b = ['<rect width="1080" height="1920" fill="#e9dccb"/>',
         V4.text(540, 330, "One study:", 84, V4.INK, weight=900),
         V4.text(540, 450, "real notes to", 64, V4.INK, weight=900), V4.text(540, 540, "real classmates", 64, V4.INK, weight=900),
         '<rect x="360" y="720" width="360" height="240" rx="18" fill="#f6f1ea" stroke="#8a6d58" stroke-width="12"/>',
         '<path d="M360,730 L540,860 L720,730" stroke="#8a6d58" stroke-width="12" fill="none"/>',
         V4.text(540, 1080, "Liu, Rim, Min & Min (2023)", 40, "#8a6d58", weight=700)]
    return svg_doc("".join(b), 1080, 1920)


def build_illustrations() -> None:
    d = DST / "visuals" / "illustrations"
    d.mkdir(parents=True, exist_ok=True)
    for name, fn, cx in SCENES:
        if name == "note_study_v":
            from modules.illustration_kit import render_svg
            render_svg(note_study_vertical(), d / f"{name}.png", 1080, 1920)
            continue
        vertical_from(fn(), d / f"{name}.png", cx)


if __name__ == "__main__":
    wav = SRC / "audio" / "narration.wav"
    if not wav.exists():  # only the mp3 is kept in git; decode it once (same mastered audio)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(SRC / "audio" / "narration.mp3"), "-ac", "1",
                        "-ar", "44100", str(wav)], check=True)
    new_short_project(SRC, DST, VID, TITLE + " (Short)")
    texts = build_excerpt_audio(SRC, DST, CLIPS, TITLE)
    texts[-1] = texts[-1] + '"'  # the reply is cut before "Call me this weekend?": close the quote
    atomic_write_text(DST / "scripts" / "script_v001.md", SCRIPT.format(title=TITLE, **{f"p{i}": t for i, t in enumerate(texts)}))
    build_illustrations()
    print("Built", DST)
