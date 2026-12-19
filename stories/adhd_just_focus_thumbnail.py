"""Thumbnails for 'Why "Just Focus" Doesn't Work (ADHD)' (1280x720), HTML/CSS template (modules/thumbnail_html.py).

A (safe): Ellie at her laptop, the email only says "Hi Mark,", clock at 4:40. "ALL DAY." (true: the hook)
B (bold but true): Ellie small, faded words around her (messy, careless, lazy). "NOT LAZY." (true: the words come from
   the Sheffield study; the story shows she was trying all day)
Run:  python stories/adhd_just_focus_thumbnail.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.illustration_kit import thought_bubble  # noqa: E402
from modules.thumbnail_html import page, render  # noqa: E402
from stories.adhd_just_focus import ELLIE, sticky  # noqa: E402
from stories.why_we_stay_up_late import INK, clip_below, mug, text, up, wall_clock  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "data" / "projects" / "adhd-just-focus" / "thumbnails"


def art_a() -> str:
    screen = ('<rect x="330" y="300" width="400" height="270" rx="16" fill="#2a2f3a"/>'
              '<rect x="346" y="316" width="368" height="238" rx="6" fill="#f6f1ea"/>'
              + text(366, 380, "Hi Mark,", 40, INK, anchor="start", weight=900)
              + '<rect x="530" y="348" width="5" height="44" fill="#E0552B"/>'
              '<rect x="290" y="570" width="480" height="18" rx="8" fill="#3a3f4f"/>')
    return "".join([clip_below(up(ELLIE, 250, 430, 1.25, "sad"), 600, "ta"), '<rect x="0" y="588" width="820" height="140" fill="#6b4a35"/>',
                    screen, mug(110, 600, 0.9, steam=False), wall_clock(640, 140, 85, 4, 40)])


def art_b() -> str:
    words = "".join(f'<g opacity="0.85" transform="translate({x} {y}) scale(1.35) translate({-x} {-y})">{thought_bubble(x, y, w, w=250)}</g>'
                    for w, (x, y) in zip(["messy", "careless", "lazy"], [(160, 140), (500, 110), (590, 330)]))
    return "".join([clip_below(up(ELLIE, 300, 470, 1.15, "sad"), 720, "tb"), words])


def html_a() -> str:
    return page(art_a(), [("ALL", 210, False), ("DAY.", 230, True)], glow_at=(330, 400), text_top=120)


def html_b() -> str:
    return page(art_b(), [("NOT", 210, False), ("LAZY.", 230, True)], glow_at=(300, 420), text_top=120)


if __name__ == "__main__":
    for name, fn in [("A", html_a), ("B", html_b)]:
        (OUT / f"thumbnail_{name}.html").parent.mkdir(parents=True, exist_ok=True)
        render(fn(), OUT / f"thumbnail_{name}.png")
    print("ok")
