"""Thumbnails for 'Why Positive Thinking Doesn't Work (And What Does)' (1280x720), HTML/CSS template (modules/thumbnail_html.py).

A (safe): Nora in bed at night, smiling at a dream bubble of her own little bakery. "2 YEARS." (true: the hook)
B (bold but true): Nora with her dream bubble and a sticky note "IF..." on it. "STOP DREAMING?" (a question the video
   answers honestly: no, dream one step further)
Run:  python stories/positive_thinking_thumbnail.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.thumbnail_html import page, render  # noqa: E402
from stories.adhd_just_focus import sticky  # noqa: E402
from stories.positive_thinking import NORA, dream_cloud, mini_bakery  # noqa: E402
from stories.why_we_stay_up_late import clip_below, up  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "data" / "projects" / "positive-thinking" / "thumbnails"


def bed(x=300) -> str:
    return ('<rect x="40" y="560" width="620" height="200" rx="40" fill="#3b3f5c"/>'
            + clip_below(up(NORA, x, 470, 1.2, "smile"), 600, "tn")
            + '<path d="M20,590 Q330,540 680,590 L680,720 L20,720 Z" fill="#4b4f72"/>'
            '<path d="M20,590 Q330,540 680,590" stroke="#5d6188" stroke-width="12" fill="none"/>')


def art_a() -> str:
    return bed() + dream_cloud(560, 170, 560, 300, mini_bakery(560, 170, 0.5)) + \
        '<circle cx="420" cy="345" r="18" fill="#f2e6d8"/><circle cx="385" cy="385" r="12" fill="#f2e6d8"/>'


def art_b() -> str:
    return bed() + dream_cloud(560, 170, 560, 300, mini_bakery(520, 170, 0.5) + sticky(640, 90, ["IF..."], rot=8, w=150, h=130, size=44)) + \
        '<circle cx="420" cy="345" r="18" fill="#f2e6d8"/><circle cx="385" cy="385" r="12" fill="#f2e6d8"/>'


def html_a() -> str:
    return page(art_a(), [("2", 230, False), ("YEARS.", 200, True)], glow_at=(300, 420), text_top=130)


def html_b() -> str:
    return page(art_b(), [("STOP", 190, False), ("DREAMING?", 140, True)], glow_at=(300, 420), text_top=150)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in [("A", html_a), ("B", html_b)]:
        render(fn(), OUT / f"thumbnail_{name}.png")
    print("ok")
