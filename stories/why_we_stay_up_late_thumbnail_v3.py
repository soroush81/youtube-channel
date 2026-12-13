"""Thumbnail style test (owner, 2026-12-13: "میخوام فرمت تامبنیل رو کامل عوض کنم ... رنگای هیجان انگیز و فرمت جذابتر"):
three new looks on video 5 (public since 12 Dec), so the owner can pick a new channel style and A/B test it.
  E  pop_night    : saturated cobalt night, Lena as a white-outlined "sticker", glowing phone, red circle on 1:14,
                    yellow title "1 AM AGAIN?"
  F  yellow_punch : flat bright yellow, Lena huge and tired on the right, text block left: red box "TIRED" + "BUT AWAKE"
  G  hot_split    : diagonal split, cold cyan night (Lena on phone) vs hot red-orange, yellow "STILL UP?"
Also writes a feed preview (each next to the old D at phone-feed size, on YouTube's dark and light backgrounds).
Run:  python stories/why_we_stay_up_late_thumbnail_v3.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.illustration_kit import _esc, render_svg  # noqa: E402
from modules.thumb_kit import big_head, raised_hand  # noqa: E402
from stories.why_we_stay_up_late import LENA  # noqa: E402
from stories.why_we_stay_up_late_thumbnail_v2 import moon, phone, tea  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "data" / "projects" / "why-we-stay-up-late" / "thumbnails"
W, H, INK = 1280, 720, "#111111"
YELLOW, RED, CYAN = "#FFD60A", "#FF2E3F", "#3DE0FF"

DEFS = (
    "<defs>"
    # white sticker outline around the character
    '<filter id="stk" x="-20%" y="-20%" width="140%" height="140%">'
    '<feMorphology in="SourceAlpha" operator="dilate" radius="10" result="d"/><feFlood flood-color="#ffffff"/>'
    '<feComposite in2="d" operator="in" result="o"/>'
    '<feMorphology in="SourceAlpha" operator="dilate" radius="16" result="d2"/><feFlood flood-color="#000000" flood-opacity="0.35"/>'
    '<feComposite in2="d2" operator="in" result="sh"/><feOffset in="sh" dx="8" dy="10" result="sh2"/>'
    '<feMerge><feMergeNode in="sh2"/><feMergeNode in="o"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    '<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="40"/></filter>'
    '<radialGradient id="cobalt" cx="0.65" cy="0.55" r="0.8"><stop offset="0" stop-color="#3b5bff"/>'
    '<stop offset="1" stop-color="#0b1260"/></radialGradient>'
    '<linearGradient id="hot" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ff7a1a"/>'
    '<stop offset="1" stop-color="#ff2e3f"/></linearGradient>'
    '<linearGradient id="cold" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0a2a6b"/>'
    '<stop offset="1" stop-color="#0d6c9e"/></linearGradient>'
    "</defs>"
)


def doc(body: str) -> str:
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{DEFS}{body}</svg>'


def text(x, y, s, size, fill, anchor="start", stroke=INK, sw=18, rot=0) -> str:
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Anton" font-size="{size}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" style="paint-order:stroke" '
            f'transform="rotate({rot} {x} {y})">{_esc(s)}</text>')


def ring(cx, cy, rx, ry, color=RED, w=14) -> str:
    return (f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="{color}" stroke-width="{w}" '
            f'transform="rotate(-8 {cx} {cy})"/>')


def arrow(x1, y1, x2, y2, color=RED, w=18) -> str:
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    hx1, hy1 = x2 - 50 * math.cos(a - 0.5), y2 - 50 * math.sin(a - 0.5)
    hx2, hy2 = x2 - 50 * math.cos(a + 0.5), y2 - 50 * math.sin(a + 0.5)
    return (f'<path d="M{x1},{y1} Q{(x1 + x2) / 2 + 40},{(y1 + y2) / 2 - 60} {x2},{y2}" fill="none" stroke="{color}" '
            f'stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="M{hx1},{hy1} L{x2},{y2} L{hx2},{hy2}" fill="none" stroke="{color}" stroke-width="{w}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


def stars(pts) -> str:
    return "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ffffff" opacity="0.8"/>' for x, y, r in pts)


def pop_night() -> str:
    bg = ('<rect width="1280" height="720" fill="url(#cobalt)"/>'
          + stars([(80, 330, 4), (180, 600, 3), (560, 80, 3), (1220, 60, 4), (1180, 380, 3), (620, 660, 3)])
          + moon(1160, 140, 55))
    glow = f'<ellipse cx="900" cy="430" rx="260" ry="300" fill="{CYAN}" opacity="0.55" filter="url(#glow)"/>'
    lena = '<g filter="url(#stk)">' + big_head(470, 450, 175, LENA, "worried") + "</g>"
    ph = ('<g filter="url(#stk)">' + phone(770, 210, 290, 500, rot=8)
          + raised_hand(900, 660, 145, LENA, from_x=760) + "</g>")
    marks = ring(925, 300, 120, 62) + arrow(1150, 520, 1050, 345)
    title = text(40, 150, "1 AM", 150, YELLOW, rot=-4) + text(40, 270, "AGAIN?", 120, "#ffffff", rot=-4)
    return doc(bg + glow + lena + ph + marks + title)


def yellow_punch() -> str:
    bg = f'<rect width="1280" height="720" fill="{YELLOW}"/>'
    burst = "".join(f'<path d="M900,420 L{900 + 900 * c},{420 + 900 * s} L{900 + 900 * c2},{420 + 900 * s2} Z" fill="#ffc300"/>'
                    for c, s, c2, s2 in _rays(14))
    lena = '<g filter="url(#stk)">' + big_head(900, 400, 230, LENA, "tired") + "</g>"
    ph = '<g filter="url(#stk)">' + phone(560, 420, 170, 290, rot=-14) + "</g>"
    box = (f'<rect x="40" y="70" width="470" height="200" rx="10" fill="{RED}" transform="rotate(-3 275 170)"/>'
           + text(275, 235, "TIRED", 170, "#ffffff", anchor="middle", sw=0, rot=-3))
    sub = text(50, 400, "BUT", 120, INK, stroke=YELLOW, sw=0) + text(50, 530, "AWAKE", 130, INK, stroke=YELLOW, sw=0)
    return doc(bg + burst + lena + ph + box + sub)


def _rays(n):
    import math
    out = []
    for i in range(n):
        a1 = 2 * math.pi * i / n
        a2 = a1 + math.pi / n
        out.append((math.cos(a1), math.sin(a1), math.cos(a2), math.sin(a2)))
    return out


def hot_split() -> str:
    bg = ('<rect width="1280" height="720" fill="url(#hot)"/>'
          '<path d="M0,0 L760,0 L520,720 L0,720 Z" fill="url(#cold)"/>'
          '<path d="M760,0 L790,0 L550,720 L520,720 Z" fill="#ffffff"/>'
          + stars([(60, 260, 4), (300, 90, 3), (420, 640, 3), (120, 520, 3)]))
    glow = f'<ellipse cx="420" cy="470" rx="200" ry="230" fill="{CYAN}" opacity="0.55" filter="url(#glow)"/>'
    left = ('<g filter="url(#stk)">' + big_head(270, 470, 150, LENA, "bored") + "</g>"
            + '<g filter="url(#stk)">' + phone(420, 380, 180, 320, rot=10, clock="1:14") + "</g>")
    right = ('<g filter="url(#stk)">' + big_head(1000, 470, 150, LENA, "happy") + "</g>"
             + '<g filter="url(#stk)">' + tea(1190, 600, 0.9) + "</g>")
    title = text(640, 150, "STILL UP?", 150, YELLOW, anchor="middle", sw=22)
    return doc(bg + glow + left + right + title)


def feed_preview(files: list[Path], out: Path) -> None:
    """Each thumbnail at phone-feed size (~360 px wide), on YouTube's dark and light backgrounds."""
    from PIL import Image, ImageDraw, ImageFont
    tw, th, pad = 400, 225, 30
    font = ImageFont.load_default()
    sheet = Image.new("RGB", (pad + len(files) * (tw + pad), 2 * (th + pad) + pad + 30), "#0f0f0f")
    ImageDraw.Draw(sheet).rectangle([0, th + pad + 30 + pad // 2, sheet.width, sheet.height], fill="#ffffff")
    d = ImageDraw.Draw(sheet)
    for i, f in enumerate(files):
        im = Image.open(f).convert("RGB").resize((tw, th), Image.LANCZOS)
        x = pad + i * (tw + pad)
        d.text((x, 8), f.stem.replace("thumbnail_", ""), fill="#ffffff", font=font)
        sheet.paste(im, (x, 30))
        sheet.paste(im, (x, 30 + th + pad + pad // 2 + 10))
    sheet.save(out)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    made = []
    for name, fn in (("E_pop_night", pop_night), ("F_yellow_punch", yellow_punch), ("G_hot_split", hot_split)):
        p = OUT / f"thumbnail_{name}.png"
        render_svg(fn(), p, W, H)
        made.append(p)
        from PIL import Image
        Image.open(p).convert("RGB").save(p.with_suffix(".jpg"), quality=92)
    feed_preview([OUT / "thumbnail_D_before_after.png", *made], OUT / "style_test_feed_preview.png")
    print("ok")
