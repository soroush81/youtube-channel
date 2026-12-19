"""Thumbnail for 'Why Time Speeds Up as You Get Older' in the owner's sample style (2026-12-19).

Style reference (owner's sample 'WHY YOU OVERTHINK'): dark navy room at night, one flat-vector character
(simple face, clear emotion) sitting on a bed on the left, a thought cloud above her holding the ONE metaphor,
warm lamp glow, a shelf silhouette top right, big white rounded heavy text + black text on a yellow brush stroke.
Drawn in code (no AI, no third-party art).  python stories/time_speeds_up_thumbnail.py [variant]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from modules.thumbnail_html import FONTS, render  # noqa: E402

OUT = ROOT / "data/projects/time-speeds-up/thumbnails"

INK = "#151833"
NAVY = "#262b55"
SKIN = "#efbf98"
SKIN_D = "#d9a07a"
HAIR = "#3b2618"
SHIRT = "#a48fe0"       # Lena's purple, lighter so she stands out on navy
SHIRT_D = "#8a74cc"
PANTS = "#1d2146"
YELLOW = "#f7b928"


def brush(x, y, w, h, seed=3):
    """Rough yellow brush stroke (jagged left/right edges, slightly wavy top/bottom)."""
    rnd = random.Random(seed)
    pts = []
    n = 26
    for i in range(n + 1):
        pts.append((x + w * i / n, y + rnd.uniform(-6, 6)))
    for i in range(10):
        pts.append((x + w + rnd.uniform(-4, 18), y + h * (i + 1) / 11))
    for i in range(n, -1, -1):
        pts.append((x + w * i / n, y + h + rnd.uniform(-6, 6)))
    for i in range(10, 0, -1):
        pts.append((x + rnd.uniform(-18, 4), y + h * i / 11))
    d = "M" + " L".join(f"{px:.0f},{py:.0f}" for px, py in pts) + "Z"
    specks = "".join(f'<circle cx="{x + w + rnd.uniform(5, 30):.0f}" cy="{y + rnd.uniform(0, h):.0f}" r="{rnd.uniform(2, 5):.1f}" fill="{YELLOW}"/>'
                     for _ in range(5))
    return f'<path d="{d}" fill="{YELLOW}"/>{specks}'


def room():
    s = [f'<rect width="1280" height="720" fill="url(#bg)"/>']
    # shelf with books and a plant (silhouette, top right)
    s.append('<rect x="760" y="150" width="360" height="16" rx="3" fill="#3a2f45"/>')
    for i, (w, h, c) in enumerate([(30, 110, "#2f3f7a"), (26, 120, "#23284d"), (32, 105, "#36407a"), (28, 96, "#3a3a5c")]):
        s.append(f'<rect x="{790 + i * 36}" y="{150 - h}" width="{w}" height="{h}" rx="3" fill="{c}"/>')
    s.append('<path d="M1035 150 L1045 105 L1085 105 L1095 150Z" fill="#33395f"/>')
    for a, l in [(-60, 55), (-20, 60), (25, 58), (60, 50)]:
        r = math.radians(a - 90)
        x2, y2 = 1065 + l * math.cos(r), 105 + l * math.sin(r)
        s.append(f'<ellipse cx="{(1065 + x2) / 2:.0f}" cy="{(105 + y2) / 2:.0f}" rx="12" ry="30" '
                 f'transform="rotate({a} {(1065 + x2) / 2:.0f} {(105 + y2) / 2:.0f})" fill="#1c2140"/>')
    # lamp glow + lamp on a nightstand (left)
    s.append('<circle cx="95" cy="420" r="260" fill="url(#lampglow)"/>')
    s.append('<rect x="0" y="520" width="190" height="200" fill="#2b2440"/>')
    s.append('<rect x="0" y="512" width="200" height="16" rx="4" fill="#3a3050"/>')
    s.append('<rect x="88" y="440" width="12" height="72" fill="#2a2030"/><rect x="62" y="500" width="64" height="14" rx="6" fill="#1a1520"/>')
    s.append('<path d="M45 445 L72 360 L118 360 L145 445Z" fill="#ffe29a"/>')
    # bed
    s.append('<path d="M150 560 Q150 520 200 515 L1280 515 L1280 720 L150 720Z" fill="#3f4787"/>')
    s.append('<path d="M150 600 L1280 600 L1280 720 L150 720Z" fill="#353c75"/>')
    s.append('<ellipse cx="260" cy="540" rx="140" ry="40" fill="#4d56a0"/>')
    return "".join(s)


def calendar(x, y, w, rot, label="", alpha=1.0):
    h = w * 1.05
    return (f'<g transform="rotate({rot} {x + w / 2} {y + h / 2})" opacity="{alpha}">'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{w * .08}" fill="#f4efe6" stroke="{INK}" stroke-width="5"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h * .26}" rx="{w * .08}" fill="#e2553f" stroke="{INK}" stroke-width="5"/>'
            f'<text x="{x + w / 2}" y="{y + h * .74}" text-anchor="middle" font-family="Baloo" font-size="{w * .4}" fill="{INK}">{label}</text>'
            f'</g>')


def thought(variant):
    """Thought cloud holding calendar pages flying off fast + a racing clock."""
    s = []
    bumps = [(150, 200, 90), (250, 140, 105), (380, 120, 115), (510, 140, 105), (600, 205, 85), (520, 265, 95),
             (380, 285, 105), (240, 270, 95), (160, 250, 75)]
    for cx, cy, r in bumps:
        s.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#6f6aa8"/>')
    for cx, cy, r in bumps:
        s.append(f'<circle cx="{cx}" cy="{cy - 6}" r="{r - 10}" fill="#8781c0"/>')
    s.append('<circle cx="300" cy="345" r="24" fill="#8781c0"/><circle cx="318" cy="388" r="14" fill="#8781c0"/>')
    # clock (left part of the cloud) with motion arcs
    cx, cy = 225, 205
    s.append(f'<circle cx="{cx}" cy="{cy}" r="72" fill="#f4efe6" stroke="{INK}" stroke-width="7"/>')
    for i in range(12):
        a = math.radians(i * 30)
        s.append(f'<line x1="{cx + 58 * math.cos(a):.0f}" y1="{cy + 58 * math.sin(a):.0f}" x2="{cx + 66 * math.cos(a):.0f}" '
                 f'y2="{cy + 66 * math.sin(a):.0f}" stroke="{INK}" stroke-width="4"/>')
    s.append(f'<line x1="{cx}" y1="{cy}" x2="{cx + 34}" y2="{cy - 30}" stroke="{INK}" stroke-width="8" stroke-linecap="round"/>')
    s.append(f'<line x1="{cx}" y1="{cy}" x2="{cx - 6}" y2="{cy + 50}" stroke="#e2553f" stroke-width="6" stroke-linecap="round"/>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="8" fill="{INK}"/>')
    for r, a0, a1 in [(88, -150, -60), (96, 40, 130)]:
        p0 = (cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0)))
        p1 = (cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1)))
        s.append(f'<path d="M{p0[0]:.0f},{p0[1]:.0f} A{r},{r} 0 0 1 {p1[0]:.0f},{p1[1]:.0f}" fill="none" stroke="#e8e4ff" '
                 f'stroke-width="7" stroke-linecap="round" marker-end="url(#arrow)"/>')
    # calendar pages flying off to the right
    pages = [(330, 150, 120, -4, "JAN", 1.0), (420, 120, 100, 14, "MAR", .95), (500, 150, 84, 30, "JUN", .85),
             (560, 200, 68, 48, "SEP", .7), (600, 260, 54, 70, "DEC", .55)]
    if variant == "b":
        pages = [(340, 140, 130, -4, "2026", 1.0)] + pages[1:]
    for x, y, w, rot, lab, al in pages[::-1]:
        s.append(calendar(x, y, w, rot, lab, al))
    # speed lines behind the pages
    for y0 in (175, 215, 255):
        s.append(f'<line x1="300" y1="{y0}" x2="330" y2="{y0}" stroke="#e8e4ff" stroke-width="5" stroke-linecap="round" opacity=".8"/>')
    return "".join(s)


def lena():
    s = []
    # back/torso
    s.append(f'<path d="M265 560 Q250 430 285 375 Q320 335 375 335 Q430 338 455 385 Q480 440 470 560Z" fill="{SHIRT}" stroke="{INK}" stroke-width="5"/>')
    s.append(f'<path d="M285 380 Q270 450 282 560 L300 560 Q292 460 305 395Z" fill="{SHIRT_D}"/>')
    # legs: thigh up to knee, shin down to the foot (knees raised like the sample)
    s.append(f'<path d="M300 545 Q360 470 455 440 Q520 425 545 470 Q560 520 520 535 Q450 545 400 600 Q350 640 300 620Z" fill="{PANTS}" stroke="#3a4080" stroke-width="4"/>')
    s.append(f'<path d="M470 460 Q540 450 548 500 L575 640 Q560 668 520 660 L490 545Z" fill="{PANTS}" stroke="#3a4080" stroke-width="4"/>')
    s.append('<path d="M505 640 Q500 680 560 684 Q610 686 612 664 Q600 640 572 634Z" fill="#eceaf2" stroke="#3a4080" stroke-width="4"/>')
    # neck + head
    s.append(f'<rect x="352" y="305" width="40" height="45" rx="10" fill="{SKIN_D}"/>')
    s.append(f'<path d="M300 210 Q300 130 372 126 Q446 130 446 214 Q446 300 372 306 Q300 300 300 210Z" fill="{SKIN}" stroke="{INK}" stroke-width="5"/>')
    # hair: cap + bun + side strand
    s.append(f'<path d="M292 222 Q280 118 372 108 Q468 112 456 226 Q440 170 400 158 Q352 176 306 196Z" fill="{HAIR}"/>')
    s.append(f'<circle cx="372" cy="92" r="34" fill="{HAIR}"/>')
    s.append('<path d="M330 112 Q350 100 372 104" stroke="#6a4a34" stroke-width="5" fill="none" stroke-linecap="round"/>')
    s.append(f'<path d="M300 205 Q290 255 306 285 Q312 250 312 210Z" fill="{HAIR}"/>')
    s.append(f'<ellipse cx="306" cy="232" rx="13" ry="20" fill="{SKIN_D}"/>')
    # face: looking up at the cloud, worried
    for ex in (356, 412):
        s.append(f'<ellipse cx="{ex}" cy="214" rx="12" ry="17" fill="{INK}"/><circle cx="{ex + 4}" cy="207" r="5" fill="#fff"/>')
    s.append(f'<path d="M336 186 Q352 176 370 184" stroke="{INK}" stroke-width="6" fill="none" stroke-linecap="round"/>')
    s.append(f'<path d="M398 184 Q416 176 432 186" stroke="{INK}" stroke-width="6" fill="none" stroke-linecap="round"/>')
    s.append(f'<path d="M370 268 Q386 256 402 268" stroke="{INK}" stroke-width="6" fill="none" stroke-linecap="round"/>')
    s.append('<ellipse cx="342" cy="250" rx="14" ry="8" fill="#f09a86" opacity=".55"/><ellipse cx="430" cy="250" rx="14" ry="8" fill="#f09a86" opacity=".55"/>')
    # arm: elbow on the knee, hand on the cheek
    s.append(f'<path d="M430 380 Q470 420 488 455 Q470 470 450 462 Q430 430 408 400Z" fill="{SHIRT}" stroke="{INK}" stroke-width="5"/>')
    s.append(f'<path d="M495 450 Q488 360 458 300 Q436 286 412 304 Q430 380 446 465Z" fill="{SHIRT}" stroke="{INK}" stroke-width="5"/>')
    s.append(f'<path d="M418 312 Q410 270 432 262 Q452 262 456 290 Q458 318 440 326 Q424 328 418 312Z" fill="{SKIN}" stroke="{INK}" stroke-width="5"/>')
    return "".join(s)


def limb(points, color, width):
    d = "M" + " L".join(f"{x},{y}" for x, y in points)
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>'


def lena2():
    """Big, soft, outline-free Lena (owner's sample style): knees up on the bed, hand on her cheek, worried."""
    PANTS_B = "#171a3a"
    s = ['<ellipse cx="410" cy="700" rx="240" ry="26" fill="#000" opacity=".22"/>']
    # legs (knees raised): back leg darker, front leg
    s.append(limb([(330, 625), (478, 478), (520, 688)], PANTS_B, 92))
    s.append(limb([(350, 640), (510, 498), (565, 686)], PANTS, 92))
    s.append('<path d="M478 455 Q510 448 540 466" stroke="#3a4080" stroke-width="6" fill="none" stroke-linecap="round" opacity=".6"/>')
    # torso with soft shading
    s.append(f'<path d="M222 655 Q200 520 228 462 Q258 414 335 405 Q410 410 444 458 Q466 520 458 655Z" fill="{SHIRT}"/>')
    s.append(f'<path d="M230 468 Q210 545 224 655 L268 655 Q252 560 270 470 Q252 455 230 468Z" fill="{SHIRT_D}"/>')
    s.append(f'<rect x="318" y="382" width="36" height="34" rx="10" fill="{SKIN_D}"/>')
    # socks
    s.append('<ellipse cx="520" cy="702" rx="44" ry="22" fill="#d9d6e6"/><ellipse cx="572" cy="700" rx="46" ry="24" fill="#f1eff7"/>')
    # left arm hugging the shins
    s.append(limb([(272, 500), (310, 585), (522, 596)], SHIRT_D, 54))
    s.append(f'<ellipse cx="542" cy="592" rx="28" ry="24" fill="{SKIN_D}"/>')
    # right arm: elbow on the knee, hand on the cheek
    s.append(limb([(425, 455), (500, 470)], SHIRT, 58))
    s.append(limb([(500, 470), (412, 392)], SHIRT, 52))
    # head, tilted into the hand
    h = ['<g transform="rotate(-7 335 320)">']
    h.append(f'<ellipse cx="335" cy="300" rx="97" ry="100" fill="{HAIR}"/>')
    h.append(f'<path d="M238 290 Q226 370 250 420 Q268 385 262 300Z" fill="{HAIR}"/>')
    h.append(f'<path d="M432 290 Q446 370 420 420 Q404 385 410 300Z" fill="{HAIR}"/>')
    h.append(f'<circle cx="335" cy="200" r="42" fill="{HAIR}"/><path d="M300 222 Q335 236 370 222" stroke="#c9736b" stroke-width="9" fill="none" stroke-linecap="round"/>')
    h.append('<path d="M305 182 Q330 168 356 176" stroke="#6a4a34" stroke-width="6" fill="none" stroke-linecap="round"/>')
    h.append(f'<ellipse cx="335" cy="328" rx="82" ry="86" fill="{SKIN}"/>')
    h.append(f'<ellipse cx="254" cy="334" rx="12" ry="18" fill="{SKIN_D}"/>')
    h.append(f'<path d="M246 300 Q250 216 335 212 Q420 216 424 300 Q398 254 338 250 Q288 254 246 300Z" fill="{HAIR}"/>')
    h.append('<path d="M290 236 Q330 222 372 230" stroke="#6a4a34" stroke-width="6" fill="none" stroke-linecap="round" opacity=".8"/>')
    for ex in (306, 366):
        h.append(f'<ellipse cx="{ex}" cy="330" rx="12" ry="17" fill="#2a2233"/><circle cx="{ex + 4}" cy="323" r="5" fill="#fff"/>')
    h.append('<path d="M284 304 Q300 296 320 292" stroke="#3b2618" stroke-width="6" fill="none" stroke-linecap="round"/>')
    h.append('<path d="M352 292 Q372 296 388 304" stroke="#3b2618" stroke-width="6" fill="none" stroke-linecap="round"/>')
    h.append('<path d="M322 378 Q336 367 350 378" stroke="#2a2233" stroke-width="6" fill="none" stroke-linecap="round"/>')
    h.append('<ellipse cx="284" cy="362" rx="15" ry="8" fill="#f09a86" opacity=".55"/><ellipse cx="390" cy="362" rx="15" ry="8" fill="#f09a86" opacity=".55"/>')
    h.append('</g>')
    s += h
    # hand on the cheek (in front of the face)
    s.append(f'<path d="M386 400 Q376 360 392 344 Q412 334 428 350 Q440 372 430 398 Q414 414 386 400Z" fill="{SKIN}"/>')
    s.append(f'<path d="M398 352 Q404 372 400 392 M414 350 Q420 372 416 396" stroke="{SKIN_D}" stroke-width="4" fill="none" stroke-linecap="round"/>')
    return "".join(s)


def html(variant):
    fonts = "".join(f"@font-face{{font-family:'{n}';src:url('{(FONTS / f).as_uri()}')}}"
                    for n, f in [("Baloo", "Baloo2-800.ttf"), ("Anton", "Anton-400.ttf")])
    defs = (f'<defs><radialGradient id="bg" cx="65%" cy="40%" r="85%"><stop offset="0" stop-color="#2f3566"/>'
            f'<stop offset="1" stop-color="#1a1d3d"/></radialGradient>'
            '<radialGradient id="lampglow"><stop offset="0" stop-color="#ffcf73" stop-opacity=".55"/>'
            '<stop offset="1" stop-color="#ffcf73" stop-opacity="0"/></radialGradient>'
            '<marker id="arrow" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="4" markerHeight="4" orient="auto-start-reverse">'
            '<path d="M0,0 L10,5 L0,10Z" fill="#e8e4ff"/></marker></defs>')
    l1, l2 = ("WHY TIME", "SPEEDS UP") if variant != "b" else ("WHERE DID", "2026 GO?")
    art = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720" width="1280" height="720">{defs}{room()}<g transform="translate(14,-18) scale(0.66)">{thought(variant)}</g>{lena2()}' \
          f'{brush(700, 396, 545, 160)}' \
          f'<line x1="1180" y1="150" x2="1200" y2="105" stroke="{YELLOW}" stroke-width="9" stroke-linecap="round"/>' \
          f'<line x1="1210" y1="185" x2="1250" y2="160" stroke="{YELLOW}" stroke-width="9" stroke-linecap="round"/></svg>'
    return f"""<html><head><style>{fonts}
html,body{{margin:0;width:1280px;height:720px;overflow:hidden;background:#1a1d3d}}
.t{{position:absolute;right:52px;font-family:'Baloo';text-transform:uppercase;letter-spacing:1px;line-height:1}}
.w{{top:205px;font-size:122px;color:#fff;-webkit-text-stroke:14px {INK};paint-order:stroke fill;
   filter:drop-shadow(0 8px 0 rgba(0,0,0,.35))}}
.k{{top:392px;font-family:'Anton';font-size:132px;letter-spacing:2px;color:#14120f}}
</style></head><body>{art}<div class="t w" style="top:236px">{l1}</div><div class="t k" style="top:404px">{l2}</div></body></html>"""


if __name__ == "__main__":
    for v in (sys.argv[1:] or ["a", "b"]):
        out = OUT / f"thumb_sample_style_{v}_v2.png"
        render(html(v), out)
        print(out)
