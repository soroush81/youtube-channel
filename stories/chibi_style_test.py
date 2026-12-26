"""Style test (owner, 2026-12-19, sent a Short screenshot: "میتونی تصویر اینجوری بسازی"): big-head 'chibi' look with
OUR characters (Ellie, Ben), not the reference's characters. One still; not approved, not used in any video yet."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from modules.illustration_kit import render_svg  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "exports" / "previews"
OUTLINE = "#342B27"


def chibi(x, y, skin, hair, shirt, pants, hair_style, eyes="dot", mouth="smile", prop=""):
    """x = centre, y = feet. Head ~ 40% of total height."""
    hy = y - 1040          # head centre
    hw = 230               # head half-width
    legs = (f'<rect x="{x-95}" y="{y-330}" width="80" height="300" rx="20" fill="{pants}"/>'
            f'<rect x="{x+15}" y="{y-330}" width="80" height="300" rx="20" fill="{pants}"/>'
            f'<ellipse cx="{x-60}" cy="{y-25}" rx="62" ry="28" fill="#2a2420"/><ellipse cx="{x+60}" cy="{y-25}" rx="62" ry="28" fill="#2a2420"/>')
    body = (f'<path d="M{x-140},{y-330} Q{x-160},{y-700} {x-105},{y-760} L{x+105},{y-760} Q{x+160},{y-700} {x+140},{y-330} Z" fill="{shirt}"/>'
            f'<path d="M{x-140},{y-330} L{x+140},{y-330} L{x+141},{y-370} L{x-141},{y-370} Z" fill="#000" opacity="0.10"/>')
    arms = (f'<path d="M{x-125},{y-730} Q{x-200},{y-560} {x-175},{y-430}" stroke="{shirt}" stroke-width="76" fill="none" stroke-linecap="round"/>'
            f'<circle cx="{x-175}" cy="{y-410}" r="46" fill="{skin}"/>'
            f'<path d="M{x+125},{y-730} Q{x+200},{y-560} {x+175},{y-430}" stroke="{shirt}" stroke-width="76" fill="none" stroke-linecap="round"/>'
            f'<circle cx="{x+175}" cy="{y-410}" r="46" fill="{skin}"/>')
    neck = f'<rect x="{x-45}" y="{hy+170}" width="90" height="120" fill="{skin}"/><rect x="{x-45}" y="{hy+170}" width="90" height="40" fill="#000" opacity="0.12"/>'
    if hair_style == "long":
        back = f'<path d="M{x-hw-30},{hy-40} Q{x-hw-45},{hy+250} {x-hw+10},{hy+300} Q{x},{hy+330} {x+hw-10},{hy+300} Q{x+hw+45},{hy+250} {x+hw+30},{hy-40} Z" fill="{hair}"/>'
        front = (f'<path d="M{x-hw-25},{hy+60} Q{x-hw-30},{hy-250} {x},{hy-262} Q{x+hw+30},{hy-250} {x+hw+25},{hy+60} '
                 f'Q{x+hw-30},{hy-90} {x+10},{hy-130} Q{x-hw+30},{hy-90} {x-hw-25},{hy+60} Z" fill="{hair}"/>'
                 f'<path d="M{x-120},{hy-205} Q{x-40},{hy-238} {x+40},{hy-232}" stroke="#fff" stroke-width="14" opacity="0.18" fill="none" stroke-linecap="round"/>')
    else:
        back = ""
        front = "".join(f'<circle cx="{x+dx}" cy="{hy+dy}" r="{r}" fill="{hair}"/>' for dx, dy, r in
                        [(-200, -60, 70), (-160, -160, 80), (-60, -220, 85), (60, -225, 85), (165, -165, 80), (205, -60, 70), (0, -150, 90)])
        front += "".join(f'<circle cx="{x+dx}" cy="{hy+dy}" r="16" fill="#fff" opacity="0.10"/>' for dx, dy in [(-120, -200), (40, -250), (150, -190)])
    ears = f'<ellipse cx="{x-hw+5}" cy="{hy+20}" rx="34" ry="44" fill="{skin}"/><ellipse cx="{x+hw-5}" cy="{hy+20}" rx="34" ry="44" fill="{skin}"/>'
    head = f'<ellipse cx="{x}" cy="{hy}" rx="{hw-15}" ry="215" fill="{skin}"/>'
    shade = f'<ellipse cx="{x}" cy="{hy+150}" rx="{hw-60}" ry="55" fill="#000" opacity="0.0"/>'
    if eyes == "wide":
        e = "".join(f'<circle cx="{x+dx}" cy="{hy+10}" r="44" fill="#fff" stroke="{OUTLINE}" stroke-width="6"/><circle cx="{x+dx}" cy="{hy+12}" r="20" fill="{OUTLINE}"/>' for dx in (-85, 85))
        brows = "".join(f'<path d="M{x+dx-35},{hy-65} Q{x+dx},{hy-85} {x+dx+35},{hy-65}" stroke="{OUTLINE}" stroke-width="9" fill="none" stroke-linecap="round"/>' for dx in (-85, 85))
    else:
        e = "".join(f'<circle cx="{x+dx}" cy="{hy+10}" r="20" fill="{OUTLINE}"/><circle cx="{x+dx+7}" cy="{hy+3}" r="6" fill="#fff"/>' for dx in (-85, 85))
        brows = "".join(f'<path d="M{x+dx-28},{hy-45} Q{x+dx},{hy-58} {x+dx+28},{hy-45}" stroke="{OUTLINE}" stroke-width="8" fill="none" stroke-linecap="round" opacity="0.8"/>' for dx in (-85, 85))
    cheeks = "".join(f'<ellipse cx="{x+dx}" cy="{hy+70}" rx="30" ry="16" fill="#e07a6a" opacity="0.25"/>' for dx in (-130, 130))
    m = (f'<path d="M{x-40},{hy+90} Q{x},{hy+125} {x+40},{hy+90}" stroke="{OUTLINE}" stroke-width="9" fill="none" stroke-linecap="round"/>' if mouth == "smile"
         else f'<path d="M{x-30},{hy+105} Q{x},{hy+92} {x+30},{hy+105}" stroke="{OUTLINE}" stroke-width="9" fill="none" stroke-linecap="round"/>')
    shadow = f'<ellipse cx="{x}" cy="{y}" rx="250" ry="38" fill="#000" opacity="0.25"/>'
    return shadow + legs + body + arms + prop + neck + back + ears + head + shade + front + brows + e + cheeks + m


def mug(x, y):
    return (f'<rect x="{x-48}" y="{y-110}" width="96" height="110" rx="14" fill="#C96F65"/>'
            f'<path d="M{x+48},{y-85} q42,0 42,32 q0,32 -42,32" stroke="#C96F65" stroke-width="14" fill="none"/>'
            f'<path d="M{x-12},{y-130} q-14,-24 0,-48 M{x+16},{y-130} q-14,-24 0,-48" stroke="#fff" stroke-width="7" fill="none" opacity="0.5" stroke-linecap="round"/>')


def frame():
    W, H = 1080, 1920
    bg = (f'<defs><radialGradient id="v" cx="50%" cy="45%" r="75%"><stop offset="0" stop-color="#5a4a7a"/>'
          f'<stop offset="1" stop-color="#1f1a2e"/></radialGradient>'
          f'<pattern id="d" width="48" height="48" patternUnits="userSpaceOnUse"><circle cx="24" cy="24" r="3" fill="#fff" opacity="0.06"/></pattern></defs>'
          f'<rect width="{W}" height="{H}" fill="url(#v)"/><rect width="{W}" height="{H}" fill="url(#d)"/>'
          f'<ellipse cx="540" cy="1600" rx="520" ry="70" fill="#000" opacity="0.18"/>')
    # countdown ring: 5 MIN (story beat, not a copied timer)
    ring = (f'<circle cx="540" cy="300" r="150" fill="#243A43"/>'
            f'<circle cx="540" cy="300" r="128" fill="none" stroke="#3b4f58" stroke-width="22"/>'
            f'<circle cx="540" cy="300" r="128" fill="none" stroke="#E6B75A" stroke-width="22" stroke-linecap="round" '
            f'stroke-dasharray="{2*3.1416*128*0.72:.0f} 999" transform="rotate(-90 540 300)"/>'
            f'<text x="540" y="332" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="92" fill="#F5EBDD">5:00</text>')
    def place(svg, cx, k=0.74):
        return f'<g transform="translate({cx},1600) scale({k}) translate(0,-1640)">{svg}</g>'
    ellie = chibi(0, 1640, "#f0c4a0", "#7a4a2a", "#E6B75A", "#3b4a63", "long", eyes="dot", mouth="flat",
                  prop=mug(175, 1225))
    ellie = place(ellie, 290)
    ben = chibi(0, 1640, "#b9825c", "#2a1a12", "#4F86A8", "#3a3f4f", "curly", eyes="wide", mouth="smile")
    ben = place(ben, 790)
    cap = (f'<text x="540" y="1430" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="86" fill="#fff" '
           f'stroke="#1f1a2e" stroke-width="14" paint-order="stroke">Read me the <tspan fill="#E6B75A">first line.</tspan></text>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{bg}{ring}{ellie}{ben}{cap}</svg>'


if __name__ == "__main__":
    print(render_svg(frame(), OUT / "chibi_style_test_v1.png", 1080, 1920))
