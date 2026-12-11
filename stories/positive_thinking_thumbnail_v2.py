"""Thumbnails v2 for video 9 (owner, 2026-12-07: v1 '2 YEARS.' / 'STOP DREAMING?' showed nothing and gave no reason to click).

New rule: the image alone must show the conflict (dream vs. reality), and the text adds what the image can't.
C (safe): two panels, the same Nora: DREAM (laughing at her bakery) vs REAL LIFE (sad at the same desk). "FEELS GOOD. GOES NOWHERE."
D (bold but true): Nora close-up, worried, next to her bright dream bubble with an "IF..." note on it. "YOU'RE DREAMING WRONG."
   (true: the video shows dreaming alone vs dreaming + obstacle + if-then plan, S1-S3)
Run:  python stories/positive_thinking_thumbnail_v2.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.thumbnail_html import page, render  # noqa: E402
from stories.adhd_just_focus import sticky  # noqa: E402
from stories.positive_thinking import NORA, dream_cloud, loaf, mini_bakery  # noqa: E402
from stories.why_we_stay_up_late import clip_below, text, up  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "data" / "projects" / "positive-thinking" / "thumbnails"


def panel(x, w, fill, cid, inner, label, lab_fill) -> str:
    return (f'<defs><clipPath id="{cid}"><rect x="{x}" y="60" width="{w}" height="600" rx="28"/></clipPath></defs>'
            f'<rect x="{x}" y="60" width="{w}" height="600" rx="28" fill="{fill}" stroke="#14161a" stroke-width="10"/>'
            f'<g clip-path="url(#{cid})">{inner}</g>'
            f'<rect x="{x + 30}" y="80" width="{w - 60}" height="70" rx="35" fill="{lab_fill}"/>'
            + text(x + w / 2, 130, label, 44, "#ffffff", weight=900))


def art_c() -> str:
    dream = (f'<rect x="40" y="60" width="350" height="600" fill="#ffe1a8"/>'
             + mini_bakery(215, 260, 0.55) + up(NORA, 215, 470, 1.05, "laugh") + loaf(330, 640, 0.6))
    real = ('<rect x="410" y="60" width="350" height="600" fill="#8f97a3"/>'
            '<rect x="430" y="180" width="140" height="110" rx="6" fill="#b9c2cc"/>'
            + up(NORA, 585, 470, 1.05, "sad") + '<rect x="410" y="600" width="350" height="60" fill="#6b5240"/>' + '<rect x="630" y="520" width="120" height="80" rx="8" fill="#2a2f3a"/><rect x="640" y="530" width="100" height="60" fill="#dfe9f2"/>')
    return (panel(40, 350, "#ffe1a8", "pd", dream, "DREAM", "#c0503a")
            + panel(410, 350, "#8f97a3", "pr", real, "REAL LIFE", "#3a3f4f"))


def art_d() -> str:
    return (dream_cloud(560, 190, 520, 300, mini_bakery(530, 190, 0.5) + sticky(650, 110, ["IF..."], rot=8, w=150, h=130, size=44))
            + '<circle cx="400" cy="380" r="20" fill="#f2e6d8"/><circle cx="360" cy="420" r="13" fill="#f2e6d8"/>'
            + clip_below(up(NORA, 230, 470, 1.6, "strain"), 720, "dz"))


def html_c() -> str:
    return page(art_c(), [("FEELS", 150, False), ("GOOD.", 150, False), ("GOES", 150, True), ("NOWHERE.", 118, True)],
                glow_at=(400, 360), text_top=70, text_right=40)


def html_d() -> str:
    return page(art_d(), [("YOU'RE", 150, False), ("DREAMING", 118, False), ("WRONG.", 170, True)],
                glow_at=(260, 440), text_top=90, text_right=40)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in [("C", html_c), ("D", html_d)]:
        render(fn(), OUT / f"thumbnail_{name}.png")
    print("ok")
