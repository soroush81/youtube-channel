"""Thumbnails for 'Nobody Noticed As Much As You Think' (1280x720), channel style (Anton, warm, heavy outline).

A (safe):  Maya under a stage spotlight at the meeting table, coworkers busy with laptops. "EVERYONE SAW?"
B (bold but true): close-up, hand over the coffee stain, spotlight beam. "MOST DIDN'T NOTICE."
   Verified: in Study 1 about three in four observers could not say what was on the shirt (S1).
Run:  python stories/spotlight_effect_thumbnail.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.illustration_kit import render_svg  # noqa: E402
from stories.people_who_never_ask_for_help_thumbnails import _doc  # noqa: E402
from stories.spotlight_effect import BOSS, DEV, MAYA, PRIYA, beam, stain  # noqa: E402
from stories.why_we_stay_up_late import up  # noqa: E402

STYLE = ('font-family="Anton" font-weight="400" font-size="{fs}" stroke="#14161a" stroke-width="18" '
         'stroke-linejoin="round" style="paint-order:stroke"')


def _laptop(x, y, s=1.0) -> str:
    return (f'<rect x="{x - 70 * s}" y="{y - 90 * s}" width="{140 * s}" height="{90 * s}" rx="6" fill="#2a2f3a"/>'
            f'<rect x="{x - 62 * s}" y="{y - 82 * s}" width="{124 * s}" height="{74 * s}" fill="#dfe9f2"/>'
            f'<rect x="{x - 86 * s}" y="{y}" width="{172 * s}" height="{10 * s}" rx="4" fill="#3a3f4f"/>')


def thumb_a(with_text=True) -> str:
    bg = '<rect width="1280" height="720" fill="url(#warm)"/>'
    art = [up(PRIYA, 90, 520, 0.5, "calm"), up(DEV, 520, 520, 0.5, "calm"), up(BOSS, 700, 520, 0.5, "calm"),
           '<rect y="560" width="1280" height="160" fill="#6b5240"/><rect y="550" width="1280" height="20" rx="8" fill="#8a6d58"/>',
           _laptop(90, 550, 0.8), _laptop(520, 550, 0.8), _laptop(700, 550, 0.8),
           '<rect width="1280" height="720" fill="#2a2420" opacity="0.15"/>',
           beam(300, 0, 720, 90, 420, 0.55, gid="tb"), up(MAYA, 300, 450, 0.95, "sad"), stain(300, 450, 0.95, 1.2),
           '<rect width="1280" height="720" fill="url(#vig)"/>']
    text = ""
    if with_text:
        text = (f'<text x="1240" y="250" text-anchor="end" {STYLE.format(fs=150)} fill="#ffffff">EVERYONE</text>'
                f'<text x="1240" y="440" text-anchor="end" {STYLE.format(fs=170)} fill="#E0552B">SAW?</text>')
    return _doc(bg, "".join(art), text)


def thumb_b(with_text=True) -> str:
    bg = '<rect width="1280" height="720" fill="url(#warm)"/><circle cx="380" cy="420" r="380" fill="url(#g)" opacity="0.5"/>'
    x, y, s = 380, 330, 1.55
    art = [beam(x, 0, 720, 140, 640, 0.4, gid="tb2"), up(MAYA, x, y, s, "sad"), stain(x, y, s, 1.0),
           f'<path d="M{x + 120 * s},{y + 300 * s} Q{x + 80 * s},{y + 230 * s} {x + 10 * s},{y + 160 * s}" stroke="{MAYA["shirt"]}" '
           f'stroke-width="{44 * s}" stroke-linecap="round" fill="none"/>'
           f'<ellipse cx="{x - 5 * s}" cy="{y + 150 * s}" rx="{34 * s}" ry="{26 * s}" fill="{MAYA["skin"]}"/>',
           '<rect width="1280" height="720" fill="url(#vig)"/>']
    text = ""
    if with_text:
        text = (f'<text x="1245" y="180" text-anchor="end" {STYLE.format(fs=140)} fill="#ffffff">MOST</text>'
                f'<text x="1245" y="350" text-anchor="end" {STYLE.format(fs=140)} fill="#ffffff">DIDN\'T</text>'
                f'<text x="1245" y="540" text-anchor="end" {STYLE.format(fs=160)} fill="#E0552B">NOTICE.</text>')
    return _doc(bg, "".join(art), text)


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "data" / "projects" / "spotlight-effect" / "thumbnails"
    out.mkdir(parents=True, exist_ok=True)
    for name, fn in (("A", thumb_a), ("B", thumb_b)):
        render_svg(fn(True), out / f"thumbnail_{name}.png", 1280, 720)
        render_svg(fn(False), out / f"thumbnail_{name}_bg.png", 1280, 720)
    print(out)
