"""Thumbnail concepts A/B/C for 'The Psychology of People Who Never Ask for Help' (1280x720)."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.illustration_kit import EMBER, Person, _person, render_svg  # noqa: E402
from stories.people_who_never_ask_for_help import NORA  # noqa: E402

W, H = 1280, 720


def _doc(bg: str, art: str, text: str = "") -> str:
    defs = ('<defs><radialGradient id="g"><stop offset="0" stop-color="#ffcf8f" stop-opacity="0.85"/>'
            '<stop offset="1" stop-color="#ffcf8f" stop-opacity="0"/></radialGradient>'
            '<linearGradient id="warm" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f7cf84"/>'
            '<stop offset="1" stop-color="#e99a5c"/></linearGradient>'
            '<radialGradient id="vig" cx="0.5" cy="0.5" r="0.75"><stop offset="0.6" stop-color="#000" stop-opacity="0"/>'
            '<stop offset="1" stop-color="#000" stop-opacity="0.35"/></radialGradient></defs>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{defs}{bg}{art}{text}</svg>'


def _box(x, y, w, h, rot=0, outline=False):
    stroke = ' stroke="#2a2420" stroke-width="5"' if outline else ""
    cx, cy = x + w / 2, y + h / 2
    return (f'<g transform="rotate({rot} {cx} {cy})"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#c9925e"{stroke}/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h * 0.2}" rx="8" fill="#a8743f" opacity="0.55"/>'
            f'<rect x="{x + w / 2 - 16}" y="{y}" width="32" height="{h * 0.5}" fill="#e8d3b0"/>'
            f'<rect x="{x + w * 0.62}" y="{y + h * 0.55}" width="{w * 0.25}" height="{h * 0.16}" rx="4" fill="#f2e6d8" opacity="0.85"/></g>')


def _tower_art(outline: bool) -> str:
    """Nora, close up, holding a box from which a tower of boxes rises and leans away (to the right), past her face."""
    s, x, y = 1.5, 800, 610
    out = [f'<circle cx="{x}" cy="{y - 200}" r="320" fill="url(#g)" opacity="0.45"/>']
    # the leaning tower behind her head: drawn first so her face stays in front
    tower = [(x + 40, y - 120, 280, 150, 4), (x + 90, y - 255, 270, 145, 9), (x + 150, y - 385, 260, 140, 14),
             (x + 225, y - 505, 250, 135, 19), (x + 310, y - 615, 240, 130, 24), (x + 400, y - 720, 230, 125, 30)]
    for bx, by, bw, bh, r in tower:
        out.append(_box(bx, by, bw, bh, r, outline))
    out.append(_person(Person(x, y, s, NORA["shirt"], NORA["skin"], NORA["hair"], NORA["hair_style"], "strain")))
    out.append(_box(x - 175, y + 35, 350, 200, 0, outline))          # the box in her arms
    for hx in (x - 180, x + 180):
        out.append(f'<circle cx="{hx}" cy="{y + 105}" r="34" fill="{NORA["skin"]}"/>')
    out.append(f'<path d="M{x - 130},{y - 270} q14,26 0,38 q-14,-12 0,-38" fill="#9cc3e0"/>'
               f'<path d="M{x - 165},{y - 205} q10,18 0,26 q-10,-8 0,-26" fill="#9cc3e0"/>')
    return "".join(out)


def _title(lines, x, y, size, colors, anchor="start", stroke=0, shadow=True):
    out, yy = [], y
    for words in lines:
        spans = "".join(f'<tspan fill="{c}">{w}</tspan>' for w, c in words)
        out.append(f'<text x="{x}" y="{yy}" text-anchor="{anchor}" font-family="Nunito" font-weight="900" font-size="{size}" '
                   f'stroke="#14161a" stroke-width="{stroke}" stroke-linejoin="round" style="paint-order:stroke">{spans}</text>')
        yy += size * 1.02
    shadow = "".join(o.replace("<tspan fill=", "<tspan fill-opacity='0.55' fill=").replace(f'x="{x}"', f'x="{x + 6}"', 1)
                     .replace('y="', 'y="8+', 0) for o in out)
    if not shadow:
        return "".join(out)
    return f'<g opacity="0.55" transform="translate(5 8)">{"".join(o.replace("<tspan fill=", "<tspan data-x fill=") for o in out).replace("#F2E6D8", "#000").replace(EMBER, "#000").replace("#14161A", "#000")}</g>{"".join(out)}'


def concept_a(with_text=True) -> str:
    bg = '<rect width="1280" height="720" fill="#1d222c"/><rect y="560" width="1280" height="160" fill="#2a2f3a"/>'
    text = _title([[("I've", EMBER)], [("Got It.", "#F2E6D8")]], 60, 270, 168, None) if with_text else ""
    return _doc(bg + '<rect width="1280" height="720" fill="url(#vig)"/>', _tower_art(False), text)


def concept_b(with_text=True) -> str:
    bg = ('<rect width="1280" height="720" fill="#2c3343"/><circle cx="980" cy="330" r="380" fill="url(#g)" opacity="0.35"/>'
          '<rect y="600" width="1280" height="120" fill="#3a3f4f"/>')
    s, x, y = 1.0, 990, 470
    art = [_box(x + 40, y - 210, 220, 125, 12), _box(x + 60, y - 330, 200, 115, 22),   # wobbling stack beside her head
           _person(Person(x, y, s, NORA["shirt"], NORA["skin"], NORA["hair"], NORA["hair_style"], "strain")),
           _box(x - 155, y + 40, 310, 175),
           f'<circle cx="{x - 155}" cy="{y + 115}" r="23" fill="{NORA["skin"]}"/><circle cx="{x + 155}" cy="{y + 115}" r="23" fill="{NORA["skin"]}"/>',
           f'<path d="M{x - 120},{y - 160} q12,22 0,32 q-12,-10 0,-32" fill="#9cc3e0"/>']
    # big phone, tilted, in the foreground with the ignored notification
    art.append('<g transform="rotate(-9 330 470)">'
               '<rect x="90" y="150" width="470" height="760" rx="60" fill="#14161a"/><rect x="108" y="168" width="434" height="724" rx="48" fill="#3b4a63"/>'
               '<text x="325" y="300" text-anchor="middle" font-family="Nunito" font-weight="800" font-size="74" fill="#f2e6d8">9:41</text>'
               '<rect x="128" y="360" width="394" height="170" rx="30" fill="#f6f1ea"/>'
               '<circle cx="182" cy="412" r="30" fill="#8aa37b"/>'
               '<text x="228" y="424" font-family="Nunito" font-weight="900" font-size="38" fill="#2a2420">Theo</text>'
               '<text x="152" y="496" font-family="Nunito" font-weight="800" font-size="42" fill="#2a2420">Need any help?</text></g>')
    text = _title([[("Just ", "#F2E6D8"), ("Ask.", EMBER)]], 1240, 120, 132, None, anchor="end") if with_text else ""
    return _doc(bg, "".join(art), text)


def concept_c(with_text=True) -> str:
    bg = '<rect width="1280" height="720" fill="url(#warm)"/><rect y="560" width="1280" height="160" fill="#d98e5f" opacity="0.55"/>'
    art = _tower_art(True)
    text = _title([[("I've", "#ffffff")], [("Got It.", "#14161A")]], 60, 270, 168, None, stroke=14, shadow=False) if with_text else ""
    return _doc(bg + '<rect width="1280" height="720" fill="url(#vig)" opacity="0.6"/>', art, text)


def concept_d(with_text=True) -> str:
    """Before / after: left = alone and grey under the tower; right = carrying it together, in color."""
    from stories.people_who_never_ask_for_help import THEO
    defs = ('<defs><filter id="grey"><feColorMatrix type="saturate" values="0.08"/></filter>'
            '<clipPath id="left"><rect width="640" height="720"/></clipPath><clipPath id="right"><rect x="640" width="640" height="720"/></clipPath></defs>')
    left_bg = '<rect width="640" height="720" fill="#3a3f4a"/><rect y="600" width="640" height="120" fill="#2e323b"/>'
    right_bg = '<rect x="640" width="640" height="720" fill="url(#warm)"/><rect x="640" y="600" width="640" height="120" fill="#d98e5f" opacity="0.5"/>'
    alone = f'<g clip-path="url(#left)"><g filter="url(#grey)" transform="translate(-235 120) scale(0.78)">{_tower_art(False)}</g></g>'
    s2, y = 1.05, 560
    together = ('<g clip-path="url(#right)">'
                '<circle cx="960" cy="400" r="260" fill="url(#g)" opacity="0.5"/>'
                + _person(Person(840, y, s2, NORA["shirt"], NORA["skin"], NORA["hair"], NORA["hair_style"], "laugh"))
                + _person(Person(1090, y, s2, THEO["shirt"], THEO["skin"], THEO["hair"], THEO["hair_style"], "laugh"))
                + _box(855, y + 70, 220, 170, 0)
                + f'<circle cx="862" cy="{y + 150}" r="28" fill="{NORA["skin"]}"/><circle cx="1068" cy="{y + 150}" r="28" fill="{THEO["skin"]}"/>'
                + '</g>')
    divider = '<rect x="634" width="12" height="720" fill="#f2e6d8"/>'
    text = ""
    if with_text:
        text = ('<text x="640" y="150" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="150" '
                'stroke="#14161a" stroke-width="16" stroke-linejoin="round" style="paint-order:stroke">'
                f'<tspan fill="#ffffff">JUST </tspan><tspan fill="#E0552B">ASK.</tspan></text>')
    return _doc(defs + left_bg + right_bg, alone + together + divider, text)


def concept_d_anton(with_text=True) -> str:
    """Concept D (published), title redone in the channel's Anton style (like videos 3-5)."""
    svg = concept_d(False)
    if not with_text:
        return svg
    text = ('<text x="640" y="178" text-anchor="middle" font-family="Anton" font-weight="400" font-size="150" '
            'stroke="#14161a" stroke-width="16" stroke-linejoin="round" style="paint-order:stroke">'
            '<tspan fill="#ffffff">JUST </tspan><tspan fill="#E0552B">ASK.</tspan></text>')
    return svg.replace("</svg>", text + "</svg>")


CONCEPTS = {"D_before_after": concept_d, "A_tower": concept_a, "B_ignored_message": concept_b, "C_tower_warm": concept_c, "D_anton": concept_d_anton}

if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "output/thumbnail_concepts")
    out.mkdir(parents=True, exist_ok=True)
    for name, fn in CONCEPTS.items():
        render_svg(fn(True), out / f"{name}.png", W, H)
        render_svg(fn(False), out / f"{name}_bg.png", W, H)
    print(out)
