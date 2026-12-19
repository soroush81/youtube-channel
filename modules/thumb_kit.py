"""Thumbnail character kit (owner, 2026-12-07): bigger, more expressive characters for thumbnails.

Learned from the owner's reference (video 9): a big head that fills the frame, hair like a hood with a centre parting,
clear expressions (bored eyelids, closed happy eyes, open smile), simple poses (chin on hand, hand raised with an
object), and props with a little detail (striped awning, scored bread, sparkle lines). Flat shapes, no outlines.
All coordinates are in the 1280x720 thumbnail space.
"""
from __future__ import annotations

CHEEK = "#f2a7a0"
DARK = "#2a2420"


def _eye(ex, ey, r, kind) -> str:
    w = r * 0.13
    sw = r * 0.045
    if kind == "happy":      # closed, smiling arcs  ^ ^
        return f'<path d="M{ex - w},{ey + w * 0.3} Q{ex},{ey - w * 0.9} {ex + w},{ey + w * 0.3}" stroke="{DARK}" stroke-width="{sw}" fill="none" stroke-linecap="round"/>'
    if kind == "bored":      # heavy upper lid + half pupil
        return (f'<path d="M{ex - w * 1.05},{ey} L{ex + w * 1.05},{ey - w * 0.05}" stroke="{DARK}" stroke-width="{sw}" stroke-linecap="round"/>'
                f'<path d="M{ex - w * 0.55},{ey + sw * 0.4} A{w * 0.55},{w * 0.55} 0 0 0 {ex + w * 0.55},{ey + sw * 0.4} Z" fill="{DARK}"/>')
    if kind == "closed":     # tired, closed  u u
        return f'<path d="M{ex - w},{ey - w * 0.2} Q{ex},{ey + w * 0.7} {ex + w},{ey - w * 0.2}" stroke="{DARK}" stroke-width="{sw}" fill="none" stroke-linecap="round"/>'
    if kind == "wide":       # worried / surprised
        return f'<circle cx="{ex}" cy="{ey}" r="{w * 0.55}" fill="{DARK}"/><circle cx="{ex + w * 0.18}" cy="{ey - w * 0.2}" r="{w * 0.16}" fill="#ffffff"/>'
    return f'<circle cx="{ex}" cy="{ey}" r="{w * 0.45}" fill="{DARK}"/>'


def _mouth(cx, my, r, kind) -> str:
    sw = r * 0.04
    if kind == "open":       # big happy open smile
        return (f'<path d="M{cx - r * 0.2},{my} Q{cx},{my + r * 0.34} {cx + r * 0.2},{my} Z" fill="{DARK}"/>'
                f'<path d="M{cx - r * 0.1},{my + r * 0.13} Q{cx},{my + r * 0.21} {cx + r * 0.1},{my + r * 0.13}" stroke="#e07a6a" stroke-width="{sw * 1.6}" fill="none" stroke-linecap="round"/>')
    if kind == "flat":
        return f'<path d="M{cx - r * 0.1},{my + r * 0.06} L{cx + r * 0.1},{my + r * 0.04}" stroke="{DARK}" stroke-width="{sw}" stroke-linecap="round"/>'
    if kind == "sad":
        return f'<path d="M{cx - r * 0.12},{my + r * 0.1} Q{cx},{my - r * 0.02} {cx + r * 0.12},{my + r * 0.1}" stroke="{DARK}" stroke-width="{sw}" fill="none" stroke-linecap="round"/>'
    return f'<path d="M{cx - r * 0.14},{my} Q{cx},{my + r * 0.16} {cx + r * 0.14},{my}" stroke="{DARK}" stroke-width="{sw}" fill="none" stroke-linecap="round"/>'


FACES = {  # name: (eyes, mouth)
    "happy": ("happy", "open"), "bored": ("bored", "flat"), "tired": ("closed", "flat"), "sad": ("closed", "sad"),
    "worried": ("wide", "sad"), "calm": ("dot", "smile"), "smile": ("happy", "smile"),
}


def big_head(cx, cy, r, p: dict, face="calm", cheeks=True) -> str:
    """Head + neck + sweater. (cx, cy) = head centre, r = head radius (face is ~1.7 r tall). Body runs off the bottom."""
    skin, hair, shirt = p["skin"], p["hair"], p["shirt"]
    eyes, mouth = FACES[face]
    b = [  # hair behind (long, framing like a hood)
        f'<path d="M{cx - r * 1.08},{cy + r * 1.25} L{cx - r * 1.08},{cy - r * 0.05} A{r * 1.08},{r * 1.12} 0 0 1 {cx + r * 1.08},{cy - r * 0.05} '
        f'L{cx + r * 1.08},{cy + r * 1.25} Q{cx},{cy + r * 1.45} {cx - r * 1.08},{cy + r * 1.25} Z" fill="{hair}"/>',
        # sweater + neck
        f'<ellipse cx="{cx}" cy="{cy + r * 2.45}" rx="{r * 1.75}" ry="{r * 1.2}" fill="{shirt}"/>',
        f'<rect x="{cx - r * 0.22}" y="{cy + r * 0.8}" width="{r * 0.44}" height="{r * 0.6}" fill="{skin}"/>',
        f'<path d="M{cx - r * 0.34},{cy + r * 1.3} Q{cx},{cy + r * 1.62} {cx + r * 0.34},{cy + r * 1.3}" fill="{skin}"/>',
        # face
        f'<ellipse cx="{cx}" cy="{cy + r * 0.12}" rx="{r * 0.84}" ry="{r * 0.92}" fill="{skin}"/>',
        # fringe with a centre parting
        f'<path d="M{cx - r * 1.0},{cy + r * 0.35} L{cx - r * 0.84},{cy + r * 0.35} Q{cx - r * 0.8},{cy - r * 0.62} {cx},{cy - r * 0.42} '
        f'Q{cx + r * 0.8},{cy - r * 0.62} {cx + r * 0.84},{cy + r * 0.35} L{cx + r * 1.0},{cy + r * 0.35} '
        f'A{r * 1.0},{r * 1.25} 0 0 0 {cx - r * 1.0},{cy + r * 0.35} Z" fill="{hair}"/>',
    ]
    ey = cy + r * 0.2
    b += [_eye(cx - r * 0.34, ey, r, eyes), _eye(cx + r * 0.34, ey, r, eyes)]
    if cheeks:
        b += [f'<circle cx="{cx + d * r * 0.52}" cy="{cy + r * 0.48}" r="{r * 0.13}" fill="{CHEEK}" opacity="0.7"/>' for d in (-1, 1)]
    b.append(_mouth(cx, cy + r * 0.58, r, mouth))
    return "".join(b)


def chin_hand(cx, cy, r, p: dict, side=-1) -> str:
    """Bored pose: forearm up from the bottom, hand resting under the chin on one side."""
    hx, hy = cx + side * r * 0.5, cy + r * 0.92
    return (f'<path d="M{hx - side * r * 0.1},{cy + r * 3} L{hx},{hy + r * 0.15}" stroke="{p["shirt"]}" stroke-width="{r * 0.5}" stroke-linecap="round"/>'
            f'<ellipse cx="{hx}" cy="{hy}" rx="{r * 0.28}" ry="{r * 0.22}" fill="{p["skin"]}" transform="rotate({side * 25} {hx} {hy})"/>')


def raised_hand(x, y, r, p: dict, from_x=None) -> str:
    """Arm raised from the bottom edge to a hand at (x, y)."""
    fx = from_x if from_x is not None else x + r * 0.2
    return (f'<path d="M{fx},{y + r * 3} Q{x + r * 0.4},{y + r * 1.2} {x},{y + r * 0.25}" stroke="{p["shirt"]}" stroke-width="{r * 0.5}" '
            f'fill="none" stroke-linecap="round"/><circle cx="{x}" cy="{y}" r="{r * 0.24}" fill="{p["skin"]}"/>')


def bread(x, y, s=1.0, sparkle=True) -> str:
    """A golden loaf centred at (x, y), slightly tilted, with score marks and optional sparkle lines."""
    b = [f'<g transform="rotate(-12 {x} {y})"><ellipse cx="{x}" cy="{y}" rx="{120 * s}" ry="{58 * s}" fill="#e0a340"/>'
         f'<ellipse cx="{x - 10 * s}" cy="{y - 14 * s}" rx="{96 * s}" ry="{34 * s}" fill="#ecb85a"/>']
    for k in (-1, 0, 1):
        b.append(f'<path d="M{x + k * 50 * s - 14 * s},{y + 22 * s} L{x + k * 50 * s + 14 * s},{y - 26 * s}" stroke="#b37a26" stroke-width="{9 * s}" stroke-linecap="round"/>')
    b.append("</g>")
    if sparkle:
        for dx, dy, a in [(70, -110, -20), (120, -80, 30), (20, -125, -60)]:
            b.append(f'<rect x="{x + dx * s}" y="{y + dy * s}" width="{12 * s}" height="{46 * s}" rx="{6 * s}" fill="#f6d34a" '
                     f'transform="rotate({a} {x + dx * s + 6 * s} {y + dy * s + 23 * s})"/>')
    return "".join(b)


def shop(cx, cy, s=1.0, sign="NORA'S") -> str:
    """Small shop front with a red/cream striped, scalloped awning. (cx, cy) = centre of the shop."""
    w, h = 300 * s, 240 * s
    x, y = cx - w / 2, cy - h / 2
    b = [f'<rect x="{x + 10 * s}" y="{y + 50 * s}" width="{w - 20 * s}" height="{h - 50 * s}" rx="{8 * s}" fill="#f3e3cf"/>']
    n = 6
    sw = (w + 20 * s) / n
    for k in range(n):
        col = "#d9503a" if k % 2 == 0 else "#f6e7d6"
        sx = x - 10 * s + k * sw
        b.append(f'<path d="M{sx + sw * 0.15},{y - 10 * s} L{sx + sw * 0.85},{y - 10 * s} L{sx + sw},{y + 55 * s} '
                 f'A{sw / 2},{sw / 2.4} 0 0 1 {sx},{y + 55 * s} Z" fill="{col}"/>')
    b += [f'<rect x="{x + 40 * s}" y="{y + 80 * s}" width="{w - 80 * s}" height="{40 * s}" rx="{6 * s}" fill="#5a3a2a"/>',
          f'<text x="{cx}" y="{y + 110 * s}" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="{28 * s}" fill="#f6f1ea">{sign}</text>',
          f'<rect x="{x + 30 * s}" y="{y + 140 * s}" width="{140 * s}" height="{70 * s}" rx="{4 * s}" fill="#a9d3e6"/>',
          f'<rect x="{x + 195 * s}" y="{y + 135 * s}" width="{70 * s}" height="{105 * s}" rx="{4 * s}" fill="#6b5244"/>']
    return "".join(b)


def market_table(cx, cy, s=1.0) -> str:
    """A small market table with a striped awning and loaves (the story's real ending, not a shop)."""
    w = 420 * s
    x = cx - w / 2
    b = [f'<rect x="{x + 10 * s}" y="{cy - 160 * s}" width="{12 * s}" height="{300 * s}" fill="#8a6d58"/>',
         f'<rect x="{x + w - 22 * s}" y="{cy - 160 * s}" width="{12 * s}" height="{300 * s}" fill="#8a6d58"/>']
    n = 7
    sw = (w + 20 * s) / n
    for k in range(n):
        col = "#d9503a" if k % 2 == 0 else "#f6e7d6"
        sx = x - 10 * s + k * sw
        b.append(f'<path d="M{sx + sw * 0.15},{cy - 230 * s} L{sx + sw * 0.85},{cy - 230 * s} L{sx + sw},{cy - 160 * s} '
                 f'A{sw / 2},{sw / 2.4} 0 0 1 {sx},{cy - 160 * s} Z" fill="{col}"/>')
    b += [f'<rect x="{x}" y="{cy + 10 * s}" width="{w}" height="{24 * s}" rx="{6 * s}" fill="#8a6d58"/>',
          f'<rect x="{x + 10 * s}" y="{cy + 34 * s}" width="{w - 20 * s}" height="{110 * s}" fill="#f6e7d6"/>']
    for k in range(4):
        b.append(bread(x + 70 * s + k * 95 * s, cy - 5 * s, 0.42 * s, sparkle=False))
    return "".join(b)


def thought_cloud(cx, cy, w, h, inner="", tail=None) -> str:
    """Puffy cream thought cloud with optional tail dots toward (tx, ty)."""
    b = []
    for dx, dy, rr in [(-0.3, -0.18, 0.36), (0.05, -0.32, 0.4), (0.33, -0.1, 0.34), (0.28, 0.25, 0.32), (-0.1, 0.3, 0.36), (-0.36, 0.15, 0.32)]:
        b.append(f'<circle cx="{cx + dx * w}" cy="{cy + dy * h}" r="{rr * min(w, h) * 1.05}" fill="#f6ecdf"/>')
    b.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{w * 0.42}" ry="{h * 0.38}" fill="#f6ecdf"/>')
    if tail:
        tx, ty = tail
        for k, rr in enumerate((16, 11)):
            f = 0.55 + k * 0.3
            b.append(f'<circle cx="{cx + (tx - cx) * f}" cy="{cy + h * 0.45 + (ty - cy - h * 0.45) * f}" r="{rr}" fill="#f6ecdf"/>')
    b.append(inner)
    return "".join(b)


# ---------------------------------------------------------------------------------------------------------------
# v2 faces (owner, 2026-12-15: "ابزارو ارتقا بده"; brief: expressive characters, cinematic light).
# Eyebrows (the strongest emotion signal), big eyes with highlights, soft shading from a key light on the left,
# a hair highlight and an optional coloured rim light on the right. big_head() above stays as it was, so older
# thumbnails render the same.

def _mix(c: str, k: float, to: str = "#000000") -> str:
    a = [int(c.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    b = [int(to.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    return "#" + "".join(f"{round(x + (y - x) * k):02x}" for x, y in zip(a, b))


FACES2 = {  # name: (eyes, brows, mouth)
    "worried": ("big", "worried", "grimace"), "sad": ("down", "sad", "sad"), "happy": ("happy", "up", "open"),
    "shocked": ("small_pupil", "high", "o"), "tired": ("half", "flat", "flat"), "calm": ("big", "flat", "smile"),
    "angry": ("big", "angry", "grimace"), "hopeful": ("big", "up", "smile"),
}


def _eye2(ex, ey, r, kind, side) -> str:
    rx, ry = r * 0.16, r * 0.19
    if kind == "happy":
        return (f'<path d="M{ex - rx},{ey + ry * 0.2} Q{ex},{ey - ry * 1.1} {ex + rx},{ey + ry * 0.2}" stroke="{DARK}" '
                f'stroke-width="{r * 0.055}" fill="none" stroke-linecap="round"/>')
    look_y = ry * 0.25 if kind == "down" else 0
    pr = r * (0.06 if kind == "small_pupil" else 0.105)
    out = [f'<ellipse cx="{ex}" cy="{ey}" rx="{rx}" ry="{ry}" fill="#ffffff" stroke="{DARK}" stroke-width="{r * 0.025}"/>',
           f'<circle cx="{ex + side * r * 0.015}" cy="{ey + look_y}" r="{pr}" fill="#3a2a22"/>',
           f'<circle cx="{ex + side * r * 0.015}" cy="{ey + look_y}" r="{pr * 0.55}" fill="{DARK}"/>',
           f'<circle cx="{ex - pr * 0.35}" cy="{ey + look_y - pr * 0.4}" r="{pr * 0.32}" fill="#ffffff"/>',
           f'<circle cx="{ex + pr * 0.4}" cy="{ey + look_y + pr * 0.35}" r="{pr * 0.14}" fill="#ffffff"/>']
    if kind == "half":   # heavy upper lid
        out.append(f'<path d="M{ex - rx * 1.05},{ey} A{rx * 1.05},{ry * 1.05} 0 0 1 {ex + rx * 1.05},{ey} Z" fill="{DARK}" opacity="0.85"/>')
    return "".join(out)


def _brow(ex, by, r, kind, side, color) -> str:
    """side = -1 for the viewer's left eye, +1 for the right; 'inner' is the end nearer the nose."""
    w = r * 0.15
    inner, outer = ex - side * w, ex + side * w
    dy = {"worried": (-0.12, 0.03), "sad": (-0.1, 0.06), "up": (-0.06, -0.03), "high": (-0.13, -0.1),
          "flat": (0, 0), "angry": (0.08, -0.06)}[kind]
    yi, yo = by + dy[0] * r, by + dy[1] * r
    return (f'<path d="M{inner},{yi} Q{(inner + outer) / 2},{min(yi, yo) - r * 0.05} {outer},{yo}" stroke="{color}" '
            f'stroke-width="{r * 0.075}" fill="none" stroke-linecap="round"/>')


def _mouth2(cx, my, r, kind) -> str:
    if kind == "grimace":   # tense, slightly open, wavy
        return (f'<path d="M{cx - r * 0.17},{my + r * 0.07} Q{cx - r * 0.08},{my - r * 0.02} {cx},{my + r * 0.05} '
                f'Q{cx + r * 0.08},{my + r * 0.12} {cx + r * 0.17},{my + r * 0.03}" stroke="{DARK}" stroke-width="{r * 0.045}" '
                f'fill="none" stroke-linecap="round"/>')
    if kind == "o":
        return f'<ellipse cx="{cx}" cy="{my + r * 0.08}" rx="{r * 0.08}" ry="{r * 0.11}" fill="{DARK}"/>'
    return _mouth(cx, my, r, kind)


def big_head2(cx, cy, r, p: dict, face="calm", rim: str | None = None, sweat=False, short_hair: bool = False) -> str:
    """Like big_head(), with brows, big eyes, shading, hair highlight and an optional rim light colour."""
    skin, hair, shirt = p["skin"], p["hair"], p["shirt"]
    eyes, brows, mouth = FACES2[face]
    uid = f"h{int(cx)}_{int(cy)}_{int(r)}"
    fx, fy, frx, fry = cx, cy + r * 0.12, r * 0.84, r * 0.92
    b = [f'<defs><clipPath id="{uid}f"><ellipse cx="{fx}" cy="{fy}" rx="{frx}" ry="{fry}"/></clipPath>'
         f'<clipPath id="{uid}s"><ellipse cx="{cx}" cy="{cy + r * 2.45}" rx="{r * 1.75}" ry="{r * 1.2}"/></clipPath></defs>',
         # hair behind (short hair: only the top of the head)
         (f'<path d="M{cx - r * 0.98},{cy + r * 0.25} L{cx - r * 1.0},{cy - r * 0.05} A{r * 1.0},{r * 1.08} 0 0 1 {cx + r * 1.0},{cy - r * 0.05} '
          f'L{cx + r * 0.98},{cy + r * 0.25} Z" fill="{hair}"/>' if short_hair else
          f'<path d="M{cx - r * 1.08},{cy + r * 1.25} L{cx - r * 1.08},{cy - r * 0.05} A{r * 1.08},{r * 1.12} 0 0 1 {cx + r * 1.08},{cy - r * 0.05} '
          f'L{cx + r * 1.08},{cy + r * 1.25} Q{cx},{cy + r * 1.45} {cx - r * 1.08},{cy + r * 1.25} Z" fill="{hair}"/>'),
         # shirt with shading on the right
         f'<ellipse cx="{cx}" cy="{cy + r * 2.45}" rx="{r * 1.75}" ry="{r * 1.2}" fill="{shirt}"/>',
         f'<g clip-path="url(#{uid}s)"><ellipse cx="{cx + r * 1.2}" cy="{cy + r * 2.6}" rx="{r * 1.1}" ry="{r * 1.3}" '
         f'fill="{_mix(shirt, 0.22)}" opacity="0.5"/></g>',
         f'<rect x="{cx - r * 0.22}" y="{cy + r * 0.8}" width="{r * 0.44}" height="{r * 0.6}" fill="{skin}"/>',
         f'<path d="M{cx - r * 0.34},{cy + r * 1.3} Q{cx},{cy + r * 1.62} {cx + r * 0.34},{cy + r * 1.3}" fill="{skin}"/>',
         f'<ellipse cx="{cx}" cy="{cy + r * 0.98}" rx="{r * 0.26}" ry="{r * 0.12}" fill="{_mix(skin, 0.3)}" opacity="0.7"/>',
         # face: shaded base, lit part offset to the key light (left)
         f'<ellipse cx="{fx}" cy="{fy}" rx="{frx}" ry="{fry}" fill="{_mix(skin, 0.18)}"/>',
         f'<g clip-path="url(#{uid}f)"><ellipse cx="{fx - r * 0.1}" cy="{fy - r * 0.04}" rx="{frx * 0.97}" ry="{fry}" fill="{skin}"/></g>',
         # fringe with a centre parting
         (f'<path d="M{cx - r * 0.9},{cy + r * 0.05} Q{cx - r * 0.7},{cy - r * 0.5} {cx - r * 0.1},{cy - r * 0.48} '
          f'Q{cx + r * 0.5},{cy - r * 0.62} {cx + r * 0.88},{cy - r * 0.05} A{r * 0.95},{r * 1.05} 0 0 0 {cx - r * 0.9},{cy + r * 0.05} Z" fill="{hair}"/>'
          if short_hair else
          f'<path d="M{cx - r * 1.0},{cy + r * 0.35} L{cx - r * 0.84},{cy + r * 0.35} Q{cx - r * 0.8},{cy - r * 0.62} {cx},{cy - r * 0.42} '
          f'Q{cx + r * 0.8},{cy - r * 0.62} {cx + r * 0.84},{cy + r * 0.35} L{cx + r * 1.0},{cy + r * 0.35} '
          f'A{r * 1.0},{r * 1.25} 0 0 0 {cx - r * 1.0},{cy + r * 0.35} Z" fill="{hair}"/>'),
         # hair highlight (key light, upper left)
         f'<path d="M{cx - r * 0.78},{cy - r * 0.35} Q{cx - r * 0.55},{cy - r * 0.85} {cx - r * 0.12},{cy - r * 0.9}" '
         f'stroke="{_mix(hair, 0.45, "#ffffff")}" stroke-width="{r * 0.07}" fill="none" stroke-linecap="round" opacity="0.4"/>']
    if rim:
        b.append(f'<path d="M{cx + r * 0.55},{cy - r * 0.98} A{r * 1.08},{r * 1.12} 0 0 1 {cx + r * 1.08},{cy - r * 0.05} '
                 f'L{cx + r * 1.08},{cy + r * 1.15}" stroke="{rim}" stroke-width="{r * 0.06}" fill="none" '
                 f'stroke-linecap="round" opacity="0.9"/>')
    ey = cy + r * 0.2
    brow_c = _mix(hair, 0.25)
    for side, ex in ((-1, cx - r * 0.34), (1, cx + r * 0.34)):
        b.append(_eye2(ex, ey, r, eyes, side))
        b.append(_brow(ex, ey - r * 0.3, r, brows, side, brow_c))
    b += [f'<circle cx="{cx + d * r * 0.55}" cy="{cy + r * 0.52}" r="{r * 0.12}" fill="{CHEEK}" opacity="0.65"/>' for d in (-1, 1)]
    b.append(f'<path d="M{cx + r * 0.02},{cy + r * 0.32} q{r * 0.05},{r * 0.1} {-r * 0.03},{r * 0.13}" stroke="{_mix(skin, 0.35)}" '
             f'stroke-width="{r * 0.03}" fill="none" stroke-linecap="round"/>')   # small nose
    b.append(_mouth2(cx, cy + r * 0.6, r, mouth))
    if sweat:
        sx, sy = cx + r * 0.88, cy - r * 0.1
        b.append(f'<path d="M{sx},{sy - r * 0.3} Q{sx + r * 0.2},{sy + r * 0.04} {sx},{sy + r * 0.14} '
                 f'Q{sx - r * 0.2},{sy + r * 0.04} {sx},{sy - r * 0.3} Z" fill="#8fd3ff" stroke="{DARK}" stroke-width="{r * 0.03}"/>')
    return "".join(b)
