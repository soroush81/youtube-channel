"""Video 6 thumbnail M (owner, 2026-12-15: "برای این ویدیو ۶ بساز یه دونه"), drawn with the upgraded face kit
(modules/thumb_kit.big_head2: brows, big eyes, shading, rim light). Same idea as J: Maya in a spotlight, the coffee
stain ringed, the people around her looking at their phones. "EVERYONE SAW?"
Run:  python stories/spotlight_effect_thumbnail_v3.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.illustration_kit import render_svg  # noqa: E402
from modules.thumb_kit import big_head2  # noqa: E402
from stories.spotlight_effect import MAYA  # noqa: E402
from stories.spotlight_effect_thumbnail_v2 import CX, CY, GRADS, OUT, R, onlooker, stain  # noqa: E402
from stories.why_we_stay_up_late_thumbnail_v3 import CYAN, INK, YELLOW, arrow, doc, ring, text  # noqa: E402


def thumb() -> str:
    bg = GRADS + '<rect width="1280" height="720" fill="url(#stage)"/>'
    beam = ('<path d="M560,-20 L720,-20 L1000,720 L280,720 Z" fill="url(#beam)" opacity="0.55"/>'
            '<ellipse cx="640" cy="690" rx="380" ry="70" fill="#fff3b0" opacity="0.5" filter="url(#glow)"/>'
            '<path d="M600,-20 L680,-20 L860,720 L420,720 Z" fill="#fffbe6" opacity="0.35"/>')
    crowd = onlooker(140, 560, 1.0) + onlooker(300, 610, 0.9) + onlooker(1000, 610, 0.9) + onlooker(1150, 560, 1.0)
    maya = ('<g filter="url(#stk)">' + big_head2(CX, CY, R, MAYA, "worried", rim=CYAN, sweat=True)
            + stain(CX + 70, CY + 245) + "</g>")
    marks = ring(CX + 75, CY + 248, 95, 62) + arrow(1000, 420, 820, 590)
    title = text(640, 130, "EVERYONE", 130, "#ffffff", anchor="middle") + \
        f'<text x="1020" y="300" text-anchor="middle" font-family="Anton" font-size="150" fill="{YELLOW}" stroke="{INK}" ' \
        f'stroke-width="18" stroke-linejoin="round" style="paint-order:stroke" transform="rotate(6 1020 300)">SAW?</text>'
    return doc(bg + beam + crowd + maya + marks + title)


if __name__ == "__main__":
    from PIL import Image
    p = OUT / "thumbnail_M_spotlight_v2face.png"
    render_svg(thumb(), p, 1280, 720)
    Image.open(p).convert("RGB").save(p.with_suffix(".jpg"), quality=92)
    print(p.with_suffix(".jpg"))
