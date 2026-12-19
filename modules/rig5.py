"""Character rig v5 (prototype, owner 2026-12-19 master prompt: docs/style/ANIMATION_MASTER_PROMPT.md).

Premium minimal 2D characters reconstructed from the approved reference (free FLUX concept
exports/previews/prototype/concepts/, then redrawn here by hand as Bezier parts; no AI image is used in frames).

* Continuous body/head turn: turn = 0 front, +-0.5 three-quarter, +-1 side (+ = facing screen-right). The face outline
  morphs between a front and a profile contour; features sit on a virtual sphere, so eyes, nose, mouth, ears, hair
  parting and bun move correctly as the head turns.
* Real hands (relaxed / open / point / fist / chin) built from outlined finger strokes, rotated with the forearm.
* Clothing with ribbed collar, cuffs and hem, folds, side shading, a soft light gradient; consistent outline weight.
* Motion engine shared with modules/character.py: blinks, saccades, staggered expressions, viseme lip-sync, IK.

All drawing happens in local units (feet centre = origin, about 930 units tall at s = 1) inside one
translate/scale group, so proportions can never drift between frames.
"""
from __future__ import annotations

import math

from modules.character import (_shade, blink_amount, ease_io, expr_at, expr_change_blink, keyed, mouth_shape, noise,
                               saccade, solve_elbow)
from modules.color_palette import C

OUT = "#342b27"

LENA = dict(name="lena", skin="#efc6a4", skin_sh="#dca587", hair="#3a2620", hair_hl="#5a3d31", hair_style="bun",
            top=C.deep_lavender, pants="#2c3550", shoes=C.warm_brown, iris="#4a3026", blush="#e98c7c")
JESS = dict(name="jess", skin="#9c6446", skin_sh="#84513a", hair="#1d1411", hair_hl="#3a2a22", hair_style="curly",
            top=C.warm_coral, pants="#3a3f4f", shoes="#4a3a33", iris="#2a1a14", blush="#c8705f")


def f(v: float) -> str:
    return f"{v:.2f}".rstrip("0").rstrip(".")


def _ol(col: str, k: float = -0.42) -> str:
    """Outline colour: a darker version of the fill (consistent line weight, softer than black)."""
    return _shade(col, k)


LW = 2.6                    # outline width (local units)


# ------------------------------------------------------------------------------------------------- head geometry
FRONT = [(0, -78), [(34, -78), (62, -58), (62, -18)], [(62, 14), (54, 40), (38, 58)], [(28, 69), (14, 76), (0, 77)],
         [(-14, 76), (-28, 69), (-38, 58)], [(-54, 40), (-62, 14), (-62, -18)], [(-62, -58), (-34, -78), (0, -78)]]
SIDE = [(0, -80), [(30, -80), (54, -62), (56, -24)], [(60, -8), (74, 10), (58, 20)], [(62, 32), (58, 50), (44, 64)],
        [(36, 74), (16, 76), (2, 72)], [(-26, 64), (-66, 40), (-64, -14)], [(-62, -60), (-32, -80), (0, -80)]]


def face_outline(turn: float) -> str:
    a = min(1.0, abs(turn) * 1.15)
    a = a * a * (3 - 2 * a)
    sg = 1 if turn >= 0 else -1

    def P(fp, sp):                                  # morph toward the right-facing profile, then mirror if needed
        return ((fp[0] * (1 - a) + sp[0] * a) * sg, fp[1] * (1 - a) + sp[1] * a)
    st = P(FRONT[0], SIDE[0])
    d = f"M{f(st[0])},{f(st[1])}"
    for fs, ss in zip(FRONT[1:], SIDE[1:]):
        pts = [P(p, q) for p, q in zip(fs, ss)]
        d += " C" + " ".join(f"{f(x)},{f(y)}" for x, y in pts)
    return d + " Z"


def _proj(theta: float, yaw: float, r: float):
    """x on the head sphere and how much the feature faces us (cos)."""
    return r * math.sin(theta + yaw), math.cos(theta + yaw)


# ------------------------------------------------------------------------------------------------- face parts
def eye(ex, ey, sx, open_, d, look, gy, D, smile_closed=False) -> str:
    """One eye; sx = horizontal foreshortening (0..1), d = -1 / +1 side (outer corner direction)."""
    w, h = 13.5 * sx, 10.0 * open_
    if open_ < 0.16:                                     # closed: lid arc (smiling eyes arc upward)
        up = -6 if smile_closed else 4
        return (f'<path d="M{f(ex - w)},{f(ey)} Q{f(ex)},{f(ey + up)} {f(ex + w)},{f(ey)}" stroke="{OUT}" stroke-width="3.2" '
                f'fill="none" stroke-linecap="round"/>')
    cid = f"ey{abs(hash((round(ex, 1), round(ey, 1), d))) % 10 ** 9}"
    al = (f"M{f(ex - w)},{f(ey + 1)} C{f(ex - w * 0.6)},{f(ey - h)} {f(ex + w * 0.6)},{f(ey - h * 1.05)} {f(ex + w)},{f(ey - 1)} "
          f"C{f(ex + w * 0.6)},{f(ey + h * 0.75)} {f(ex - w * 0.6)},{f(ey + h * 0.8)} {f(ex - w)},{f(ey + 1)} Z")
    ix, iy = ex + look * 5.5 * sx, ey + 1 + gy * 3.2
    lid = (f"M{f(ex - w - 1)},{f(ey + 1.5)} C{f(ex - w * 0.6)},{f(ey - h - 0.5)} {f(ex + w * 0.6)},{f(ey - h * 1.1)} "
           f"{f(ex + w + 1)},{f(ey - 1)}")
    lash = (f"M{f(ex + d * (w + 0.5))},{f(ey - 1 - (0 if d > 0 else -2.5))} l{f(d * 4.5 * max(sx, 0.4))},{f(-3.5)}")
    return (f'<clipPath id="{cid}"><path d="{al}"/></clipPath><path d="{al}" fill="#fffdf8"/>'
            f'<g clip-path="url(#{cid})"><circle cx="{f(ix)}" cy="{f(iy)}" r="7.8" fill="{D["iris"]}"/>'
            f'<circle cx="{f(ix)}" cy="{f(iy + 1.5)}" r="5.6" fill="{_shade(D["iris"], 0.18)}" opacity="0.55"/>'
            f'<circle cx="{f(ix)}" cy="{f(iy)}" r="3.7" fill="#17100d"/>'
            f'<circle cx="{f(ix - 2.6)}" cy="{f(iy - 2.8)}" r="2.3" fill="#ffffff"/>'
            f'<circle cx="{f(ix + 2.4)}" cy="{f(iy + 2.2)}" r="1.0" fill="#ffffff" opacity="0.8"/>'
            f'<path d="M{f(ex - w)},{f(ey - h)} L{f(ex + w)},{f(ey - h)} L{f(ex + w)},{f(ey - h * 0.35)} '
            f'Q{f(ex)},{f(ey - h * 0.7)} {f(ex - w)},{f(ey - h * 0.35)} Z" fill="{D["skin_sh"]}" opacity="0.25"/></g>'
            f'<path d="{lid}" stroke="{OUT}" stroke-width="3.4" fill="none" stroke-linecap="round"/>'
            f'<path d="{lash}" stroke="{OUT}" stroke-width="2.6" stroke-linecap="round"/>'
            f'<path d="M{f(ex - w * 0.7)},{f(ey + h * 0.85)} Q{f(ex)},{f(ey + h * 1.05)} {f(ex + w * 0.7)},{f(ey + h * 0.8)}" '
            f'stroke="{_shade(D["skin_sh"], -0.15)}" stroke-width="1.4" fill="none" opacity="0.55"/>')


def brow(ex, ey, sx, d, lift_in, lift_out, col) -> str:
    ix, ox = ex - d * 11 * sx, ex + d * 14 * sx
    iy, oy = ey - 21 - lift_in, ey - 21 - lift_out
    mx, my = (ix + ox) / 2, min(iy, oy) - 4
    return (f'<path d="M{f(ix)},{f(iy + 1.6)} Q{f(mx)},{f(my - 1)} {f(ox)},{f(oy + 0.6)} Q{f(mx)},{f(my + 2.6)} {f(ix)},{f(iy - 1.8)} Z" '
            f'fill="{col}" stroke="{col}" stroke-width="1.6" stroke-linejoin="round"/>')


def mouth(mx, my, wf, smile, open_, width, D) -> str:
    hw = 13.5 * width * wf * (1 + 0.18 * max(0.0, smile))
    cy = my - smile * 4.5
    if open_ < 0.07:
        dip = my + smile * 7
        return (f'<path d="M{f(mx - hw)},{f(cy)} Q{f(mx)},{f(dip + 1)} {f(mx + hw)},{f(cy)}" stroke="{_shade(D["skin"], -0.62)}" '
                f'stroke-width="3.1" fill="none" stroke-linecap="round"/>'
                + (f'<path d="M{f(mx - hw - 1)},{f(cy - 2)} q-2,2 0,4 M{f(mx + hw + 1)},{f(cy - 2)} q2,2 0,4" stroke="{D["skin_sh"]}" '
                   f'stroke-width="1.5" fill="none" opacity="0.8"/>' if smile > 0.5 else ""))
    top = my - 2 - smile * 2.5
    bot = my + 3 + 19 * open_ + max(0.0, smile) * 3
    cid = f"mo{abs(hash((round(mx, 1), round(my, 1)))) % 10 ** 9}"
    shape = (f"M{f(mx - hw)},{f(cy)} Q{f(mx - hw * 0.5)},{f(top - 1)} {f(mx)},{f(top + 1)} Q{f(mx + hw * 0.5)},{f(top - 1)} "
             f"{f(mx + hw)},{f(cy)} Q{f(mx + hw * 0.6)},{f(bot)} {f(mx)},{f(bot)} Q{f(mx - hw * 0.6)},{f(bot)} {f(mx - hw)},{f(cy)} Z")
    teeth = (f'<rect x="{f(mx - hw)}" y="{f(top - 2)}" width="{f(2 * hw)}" height="{f(3.5 + 3 * open_)}" fill="#fffaf2"/>'
             if open_ > 0.22 else "")
    tongue = (f'<ellipse cx="{f(mx)}" cy="{f(bot - 2)}" rx="{f(hw * 0.55)}" ry="{f(2 + 4 * open_)}" fill="#d9776f"/>'
              if open_ > 0.35 else "")
    return (f'<clipPath id="{cid}"><path d="{shape}"/></clipPath><path d="{shape}" fill="#5a2424"/>'
            f'<g clip-path="url(#{cid})">{teeth}{tongue}</g>'
            f'<path d="{shape}" fill="none" stroke="{_shade(D["skin"], -0.6)}" stroke-width="2.2" stroke-linejoin="round"/>')


# ------------------------------------------------------------------------------------------------- hair
def _catmull(pts) -> str:
    d = f"M{f(pts[0][0])},{f(pts[0][1])}"
    for i in range(len(pts) - 1):
        p0, p1, p2 = pts[max(0, i - 1)], pts[i], pts[i + 1]
        p3 = pts[min(len(pts) - 1, i + 2)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{f(c1[0])},{f(c1[1])} {f(c2[0])},{f(c2[1])} {f(p2[0])},{f(p2[1])}"
    return d


def hair_back(yaw, D) -> str:
    sy = math.sin(yaw)
    col, ol = D["hair"], _ol(D["hair"], -0.3)
    if D["hair_style"] == "curly":
        out = []
        for k in range(14):
            a = math.pi * (0.92 + k / 12.0)
            cx, cy = -sy * 22 + 74 * math.cos(a), -16 + 70 * math.sin(a)
            out.append(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="26" fill="{col}" stroke="{ol}" stroke-width="{LW}"/>')
        for k in range(5):                                # lower side curls
            for d in (-1, 1):
                out.append(f'<circle cx="{f(-sy * 22 + d * (70 - k * 2))}" cy="{f(-6 + k * 12)}" r="21" fill="{col}"/>')
        return "".join(out)
    bx, by = -sy * 52, -96 + abs(sy) * 16                 # messy bun, slides to the back as she turns
    bun = (f'<g transform="translate({f(bx)},{f(by)})">'
           f'<path d="M-30,8 C-40,-14 -22,-38 -2,-36 C14,-46 38,-30 32,-8 C44,4 30,26 8,22 C-6,32 -30,26 -30,8 Z" '
           f'fill="{col}" stroke="{ol}" stroke-width="{LW}"/>'
           f'<path d="M-18,-8 C-10,-24 10,-26 20,-12 M-14,10 C-2,0 14,2 22,10 M-2,-30 C6,-22 6,-12 0,-4" stroke="{D["hair_hl"]}" '
           f'stroke-width="3" fill="none" stroke-linecap="round"/>'
           f'<path d="M28,-14 C36,-18 40,-24 38,-30" stroke="{col}" stroke-width="3" fill="none" stroke-linecap="round"/></g>'
           f'<ellipse cx="{f(bx * 0.82)}" cy="{f(by + 30)}" rx="16" ry="6" fill="{_shade(C.deep_lavender, -0.1)}"/>')
    mass = (f'<path d="M{f(-66 - sy * 8)},{f(-10)} C{f(-70 - sy * 8)},{f(-70)} {f(-30 - sy * 6)},{f(-92)} {f(-sy * 8)},{f(-92)} '
            f'C{f(30 - sy * 6)},{f(-92)} {f(70 - sy * 8)},{f(-70)} {f(66 - sy * 8)},{f(-10)} '
            f'C{f(60 - sy * 8)},{f(20)} {f(-60 - sy * 8)},{f(20)} {f(-66 - sy * 8)},{f(-10)} Z" fill="{col}" '
            f'stroke="{ol}" stroke-width="{LW}"/>')
    return bun + mass


def _back_cover(yaw, col, hl, ol) -> str:
    """Back of the skull: as the head turns, hair covers the side away from the face (nothing at front / small turns)."""
    sy = math.sin(yaw)
    a = max(0.0, min(1.0, (abs(sy) - 0.3) / 0.6))
    a = a * a * (3 - 2 * a)
    if a <= 0.12:
        return ""
    sg = 1 if sy >= 0 else -1
    base = [(-14, -94), (-44, -96), (-70, -64), (-68, -16), (-66, 14), (-58, 36), (-42, 48),
            (-34, 22), (-26, -8), (-14, -30)]
    bk = [(sg * (-68 + (x + 68) * a), y) for x, y in base]
    return (f'<path d="M{f(bk[0][0])},{f(bk[0][1])} C{f(bk[1][0])},{f(bk[1][1])} {f(bk[2][0])},{f(bk[2][1])} {f(bk[3][0])},{f(bk[3][1])} '
            f'C{f(bk[4][0])},{f(bk[4][1])} {f(bk[5][0])},{f(bk[5][1])} {f(bk[6][0])},{f(bk[6][1])} '
            f'C{f(bk[7][0])},{f(bk[7][1])} {f(bk[8][0])},{f(bk[8][1])} {f(bk[9][0])},{f(bk[9][1])} Z" fill="{col}" stroke="{ol}" '
            f'stroke-width="{LW}" stroke-linejoin="round"/>'
            f'<path d="M{f(sg * (-68 + 20 * a))},{f(-60)} Q{f(sg * (-68 + 34 * a))},{f(-20)} {f(sg * (-68 + 30 * a))},{f(20)}" stroke="{hl}" '
            f'stroke-width="3" fill="none" stroke-linecap="round" opacity="0.7"/>')


def hair_front(yaw, D) -> str:
    """Hair cap + hairline that follows the head turn, a soft side parting and face-framing loose strands."""
    col, hl, ol = D["hair"], D["hair_hl"], _ol(D["hair"], -0.3)
    if D["hair_style"] == "curly":
        out = [f'<path d="M-64,-14 C-70,-74 -30,-96 0,-94 C34,-96 70,-74 64,-14 C50,-48 24,-58 0,-56 C-26,-58 -52,-46 -64,-14 Z" '
               f'transform="translate({f(-math.sin(yaw) * 4)},0)" fill="{col}" stroke="{ol}" stroke-width="{LW}"/>']
        for k in range(9):                               # curls along the hairline, projected on the head
            th = -1.25 + k * 0.31
            x, cz = _proj(th, yaw, 60)
            if cz > -0.25:
                y = -54 - 12 * math.cos(th * 1.1)
                out.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(13 + 3 * (k % 2))}" fill="{col}" stroke="{ol}" stroke-width="2"/>'
                           f'<path d="M{f(x - 6)},{f(y - 2)} q6,-6 11,0" stroke="{hl}" stroke-width="2.2" fill="none" stroke-linecap="round"/>')
        return _back_cover(yaw, col, hl, ol) + "".join(out)
    pts = []
    for k in range(13):
        th = -1.45 + k * (2.9 / 12)
        x, cz = _proj(th, yaw, 63)
        if cz < -0.3:
            continue
        y = -36 - 12 * math.cos(th) + 10 * math.exp(-((th - 0.35) / 0.35) ** 2) + (14 if abs(th) > 1.2 else 0)
        pts.append((x, y))
    if len(pts) < 3:
        return ""
    sy = math.sin(yaw)
    cap = _catmull(pts) + (f" C{f(pts[-1][0] + 8)},{f(-70)} {f(30 - sy * 20)},{f(-98)} {f(-sy * 20)},{f(-98)} "
                           f"C{f(-30 - sy * 20)},{f(-98)} {f(pts[0][0] - 8)},{f(-70)} {f(pts[0][0])},{f(pts[0][1])} Z")
    px, pz = _proj(-0.28, yaw, 62)
    part = (f'<path d="M{f(px)},{f(-58)} Q{f(px - 4 - sy * 6)},{f(-80)} {f(px - 10 - sy * 12)},{f(-94)}" stroke="{_shade(col, -0.25)}" '
            f'stroke-width="2.4" fill="none" stroke-linecap="round"/>' if pz > 0.2 else "")
    sheen = (f'<path d="M{f(-34 - sy * 20)},{f(-80)} Q{f(-sy * 20)},{f(-92)} {f(30 - sy * 20)},{f(-82)}" stroke="{hl}" '
             f'stroke-width="5" fill="none" stroke-linecap="round" opacity="0.75"/>')
    strands = []
    for th, ln in ((-1.18, 1.0), (1.18, 0.9)):
        x, cz = _proj(th, yaw, 60)
        if cz > -0.1:
            sw = 1 if th > 0 else -1
            strands.append(f'<path d="M{f(x)},{f(-30)} C{f(x + sw * 6)},{f(-8)} {f(x - sw * 4)},{f(12 * ln)} {f(x + sw * 4)},{f(34 * ln)}" '
                           f'stroke="{col}" stroke-width="4.2" fill="none" stroke-linecap="round"/>')
    back = _back_cover(yaw, col, hl, ol)
    return back + f'<path d="{cap}" fill="{col}" stroke="{ol}" stroke-width="{LW}"/>' + part + sheen + "".join(strands)


# ------------------------------------------------------------------------------------------------- head
def head(D, turn, prm, *, blink=0.0, look=0.0, gaze_y=0.0, mouth_o=0.0, mouth_w=1.0, tilt=0.0, neck=True) -> str:
    yaw = max(-1.0, min(1.0, turn)) * math.pi / 2 * 0.98
    cy = math.cos(yaw)
    skin, sh = D["skin"], D["skin_sh"]
    g = [f'<g transform="rotate({f(tilt)} 0 60)">', hair_back(yaw, D)]
    ears_back, ears_front = [], []
    for th in (-1.72, 1.72):
        x, cz = _proj(th, yaw, 60)
        e = (f'<ellipse cx="{f(x)}" cy="{f(4)}" rx="{f(9 + 3 * abs(math.sin(th + yaw)) * 0.3)}" ry="15" fill="{skin}" stroke="{_ol(skin)}" '
             f'stroke-width="{LW}"/><path d="M{f(x - 2)},{f(-4)} q4,6 0,12" stroke="{sh}" stroke-width="2.4" fill="none"/>')
        if cz > 0.35:
            ears_front.append(e)
        elif cz > -0.6:
            ears_back.append(e)
    g += ears_back
    # neck
    nx = -math.sin(yaw) * 4
    if neck:
        g.append(f'<path d="M{f(nx - 17)},{f(50)} L{f(nx - 16)},{f(110)} L{f(nx + 16)},{f(110)} L{f(nx + 17)},{f(50)} Z" fill="{skin}" '
             f'stroke="{_ol(skin)}" stroke-width="{LW}"/>'
                 f'<path d="M{f(nx - 17)},{f(66)} Q{f(nx)},{f(84)} {f(nx + 17)},{f(66)} L{f(nx + 17)},{f(56)} L{f(nx - 17)},{f(56)} Z" fill="{sh}" opacity="0.7"/>')
    out = face_outline(turn)
    g.append(f'<path d="{out}" fill="{skin}" stroke="{_ol(skin)}" stroke-width="{LW}"/>')
    # soft form shading on the side away from the light
    g.append(f'<clipPath id="fc{abs(hash((round(turn, 3), D["name"]))) % 10 ** 8}"><path d="{out}"/></clipPath>'
             f'<g clip-path="url(#fc{abs(hash((round(turn, 3), D["name"]))) % 10 ** 8})">'
             f'<ellipse cx="{f(-70 + math.sin(yaw) * 20)}" cy="10" rx="34" ry="90" fill="{sh}" opacity="0.45"/>'
             f'<ellipse cx="{f(math.sin(yaw) * 10)}" cy="80" rx="60" ry="16" fill="{sh}" opacity="0.35"/></g>')
    g += ears_front
    # cheeks
    for th in (-0.78, 0.78):
        x, cz = _proj(th, yaw, 50)
        if cz > 0.05:
            g.append(f'<ellipse cx="{f(x)}" cy="26" rx="{f(12 * cz + 2)}" ry="7" fill="{D["blush"]}" opacity="0.42"/>')
    eo = prm["eye"] * (1 - blink)
    for th, d in ((-0.48, -1), (0.48, 1)):
        x, cz = _proj(th, yaw, 54)
        if cz > 0.12:
            sx = max(0.3, cz)
            g.append(eye(x, -2, sx, eo, d, look, gaze_y, D, smile_closed=prm["smile"] > 0.6 and blink < 0.5))
            g.append(brow(x, -2, sx, d, prm["brow_in"], prm["brow_out"], _shade(D["hair"], -0.05)))
    # nose (front / three-quarter; in profile the outline carries the nose)
    a = abs(math.sin(yaw))
    if a < 0.8:
        x, _ = _proj(0.0, yaw, 58)
        g.append(f'<path d="M{f(x - 3 + a * 4)},{f(12)} Q{f(x + 2 + a * 6)},{f(20)} {f(x + 6 + a * 3)},{f(14)}" stroke="{_shade(skin, -0.3)}" '
                 f'stroke-width="2.6" fill="none" stroke-linecap="round" opacity="{f(1 - a)}"/>'
                 f'<circle cx="{f(x - 2)}" cy="9" r="2.2" fill="#ffffff" opacity="0.35"/>')
    mx, _ = _proj(0.0, yaw, 50)
    if turn > 0.6:
        mx = min(mx, 50)
    elif turn < -0.6:
        mx = max(mx, -50)
    g.append(mouth(mx, 40, 0.42 + 0.58 * cy, prm["smile"], max(0.0, min(1.0, prm["open"] + mouth_o)), mouth_w, D))
    g.append(hair_front(yaw, D))
    g.append("</g>")
    return "".join(g)


# ------------------------------------------------------------------------------------------------- hands
HAND = {   # finger (base angle deg from the hand axis, curl deg) for index, middle, ring, little; thumb angle, curl
    "relaxed": dict(f=[(-8, 28), (-2, 32), (4, 36), (10, 40)], th=(-38, 20)),
    "open":    dict(f=[(-14, 4), (-4, 2), (6, 4), (16, 8)], th=(-52, 4)),
    "point":   dict(f=[(-4, 0), (2, 120), (6, 125), (10, 128)], th=(-20, 70)),
    "fist":    dict(f=[(-6, 120), (-1, 125), (4, 128), (9, 130)], th=(-24, 60)),
    "chin":    dict(f=[(-6, 70), (-1, 80), (4, 88), (9, 92)], th=(-40, 30)),
}


def hand(x, y, ang, shape, side, D, scale=1.0) -> str:
    """Hand at the wrist (x, y), pointing along ang (deg, 0 = down); side = +1 thumb toward +x in hand space."""
    skin, ol = D["skin"], _ol(D["skin"])
    sp = HAND.get(shape, HAND["relaxed"])
    parts_ol, parts = [], []
    palm = "M-13,0 C-15,10 -15,22 -12,30 L12,30 C15,22 15,10 13,0 Z"
    for k, (a0, curl) in enumerate(sp["f"]):
        bx = (-10.5 + k * 7) * side
        a0r = math.radians(a0 * side)
        l1, l2 = ((15, 12), (16, 13), (15, 12), (11, 9))[k]
        c = math.radians(min(curl, 170))
        k1, k2 = max(0.18, math.cos(c * 0.5)), max(0.0, math.cos(c))
        p1 = (bx + math.sin(a0r) * l1 * k1, 28 + math.cos(a0r) * l1 * k1)
        a2 = a0r - side * c * 0.12
        p2 = (p1[0] + math.sin(a2) * l2 * k2, p1[1] + math.cos(a2) * l2 * k2)
        pts = f"M{f(bx)},{f(24)} L{f(p1[0])},{f(p1[1])}" + (f" L{f(p2[0])},{f(p2[1])}" if k2 > 0.05 else "")
        w = (8.8, 9.0, 8.6, 7.4)[k]
        parts_ol.append(f'<path d="{pts}" stroke="{ol}" stroke-width="{f(w + LW * 2)}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
        parts.append(f'<path d="{pts}" stroke="{skin}" stroke-width="{f(w)}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    ta, tc = sp["th"]
    tar = math.radians(ta * side)
    t0 = (11 * side, 8)
    t1 = (t0[0] - math.sin(tar) * 13, t0[1] + math.cos(tar) * 13)
    tcr = math.radians(tc)
    t2 = (t1[0] - math.sin(tar - side * tcr * 0.6) * 10 * max(0.3, math.cos(tcr * 0.7)),
          t1[1] + math.cos(tar - side * tcr * 0.6) * 10 * max(0.3, math.cos(tcr * 0.7)))
    tp = f"M{f(t0[0])},{f(t0[1])} L{f(t1[0])},{f(t1[1])} L{f(t2[0])},{f(t2[1])}"
    thumb_ol = f'<path d="{tp}" stroke="{ol}" stroke-width="{f(9.4 + LW * 2)}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    thumb = f'<path d="{tp}" stroke="{skin}" stroke-width="9.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    body = (f'<g transform="translate({f(x)},{f(y)}) rotate({f(ang)}) scale({f(scale)})">' + "".join(parts_ol) + thumb_ol
            + f'<path d="{palm}" fill="{skin}" stroke="{ol}" stroke-width="{LW}"/>' + "".join(parts) + thumb
            + f'<path d="M-9,22 Q0,26 9,22" stroke="{D["skin_sh"]}" stroke-width="1.6" fill="none" opacity="0.7"/></g>')
    return body


# ------------------------------------------------------------------------------------------------- body
SH_Y = -672                 # shoulder joint height
UP, FO = 150, 136           # bone lengths


def _poly(a, b, w0, w1):
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    nx, ny = -math.sin(ang), math.cos(ang)
    p = [(a[0] + nx * w0 / 2, a[1] + ny * w0 / 2), (b[0] + nx * w1 / 2, b[1] + ny * w1 / 2),
         (b[0] - nx * w1 / 2, b[1] - ny * w1 / 2), (a[0] - nx * w0 / 2, a[1] - ny * w0 / 2)]
    return "M" + " L".join(f"{f(x)},{f(y)}" for x, y in p) + " Z"


def limb(pts, widths, col, ol=None) -> str:
    """A tapered multi-segment limb (pts[i] has width widths[i]): one outline layer, then one fill layer, so joints
    are seamless and the outline weight is constant."""
    ol = ol or _ol(col)
    out = []
    for colr, extra in ((ol, 2 * LW), (col, 0.0)):
        for (a, b), (w0, w1) in zip(zip(pts, pts[1:]), zip(widths, widths[1:])):
            out.append(f'<path d="{_poly(a, b, w0 + extra, w1 + extra)}" fill="{colr}"/>')
        for (x, y), w in zip(pts, widths):
            out.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f((w + extra) / 2)}" fill="{colr}"/>')
    return "".join(out)


def arm(D, sh, el, ha, shape, side, wrist=0.0) -> str:
    top = D["top"]
    (ex, ey), (hx, hy) = solve_elbow(sh[0], sh[1], ha[0], ha[1], el[0], el[1], 1.0, (UP, FO))
    cuff = (hx - (hx - ex) * 0.16, hy - (hy - ey) * 0.16)
    ang = math.degrees(math.atan2(hy - ey, hx - ex)) - 90 + wrist
    out = [hand(hx, hy, ang, shape, side, D)]
    cuff2 = (hx - (hx - ex) * 0.05, hy - (hy - ey) * 0.05)
    out.append(limb([sh, (ex, ey), cuff], [52, 42, 36], top))
    out.append(limb([cuff, cuff2], [37, 35], _shade(top, -0.1)))
    for k in (0.25, 0.5, 0.75):                          # rib lines on the cuff
        px, py = cuff[0] + (cuff2[0] - cuff[0]) * k, cuff[1] + (cuff2[1] - cuff[1]) * k
        out.append(f'<circle cx="{f(px)}" cy="{f(py)}" r="1.2" fill="{_shade(top, -0.3)}" opacity="0.6"/>')
    out.append(f'<path d="M{f(ex - 9)},{f(ey - 2)} q9,7 18,1" stroke="{_shade(top, -0.25)}" stroke-width="2.4" fill="none" '
               f'stroke-linecap="round" opacity="0.8"/>')
    out.append(hand(hx, hy, ang, shape, side, D) if shape in ("point", "open", "chin") else "")
    return "".join(out)


def torso(D, turn, breath, uid) -> str:
    yaw = turn * math.pi / 2 * 0.85
    cy, sy = math.cos(yaw), math.sin(yaw)
    k = 0.5 + 0.5 * cy
    top = D["top"]
    sb = -breath * 3

    def X(v, y=0.0):
        return v * k + sy * (8 if -640 < y < -520 and v * sy > 0 else 0)
    d = (f"M{f(X(-60))},{f(-700 + sb)} C{f(X(-84))},{f(-698 + sb)} {f(X(-98))},{f(-684 + sb)} {f(X(-98))},{f(-650)} "
         f"C{f(X(-98))},{f(-590)} {f(X(-84))},{f(-540)} {f(X(-80))},{f(-500)} C{f(X(-80))},{f(-470)} {f(X(-86))},{f(-450)} {f(X(-86))},{f(-428)} "
         f"Q{f(0)},{f(-418)} {f(X(86))},{f(-428)} C{f(X(86))},{f(-450)} {f(X(80))},{f(-470)} {f(X(80))},{f(-500)} "
         f"C{f(X(84))},{f(-540)} {f(X(98))},{f(-590)} {f(X(98))},{f(-650)} C{f(X(98))},{f(-684 + sb)} {f(X(84))},{f(-698 + sb)} {f(X(60))},{f(-700 + sb)} Z")
    cid = f"to{uid}"
    sh = _shade(top, -0.14)
    out = [f'<defs><linearGradient id="tg{uid}" x1="0" y1="0" x2="1" y2="0.2"><stop offset="0" stop-color="{_shade(top, -0.06)}"/>'
           f'<stop offset="0.55" stop-color="{top}"/><stop offset="1" stop-color="{_shade(top, 0.08)}"/></linearGradient></defs>'
           f'<clipPath id="{cid}"><path d="{d}"/></clipPath><path d="{d}" fill="url(#tg{uid})" stroke="{_ol(top)}" stroke-width="{LW}"/>'
           f'<g clip-path="url(#{cid})">'
           f'<rect x="-140" y="-462" width="280" height="40" fill="{_shade(top, -0.08)}"/>'
           + "".join(f'<line x1="{f(xx)}" y1="-460" x2="{f(xx)}" y2="-426" stroke="{_shade(top, -0.24)}" stroke-width="1.8" opacity="0.6"/>'
                     for xx in range(-130, 131, 10))
           + f'<path d="M{f(X(-70))},-540 q24,18 50,6 M{f(X(16))},-500 q22,14 46,2 M{f(X(-40))},-610 q16,10 34,4" stroke="{sh}" '
             f'stroke-width="2.8" fill="none" stroke-linecap="round" opacity="0.75"/>'
             f'<ellipse cx="{f(-110 * k)}" cy="-560" rx="40" ry="170" fill="{sh}" opacity="0.4"/></g>']
    out.append(collar(D, turn, sb))
    return "".join(out)


def collar(D, turn, sb=0.0) -> str:
    """Turtleneck: a ribbed roll collar around the neck (drawn after the torso, under the chin)."""
    top = D["top"]
    sy = math.sin(turn * math.pi / 2 * 0.85)
    cx, w = -sy * 4, 40
    d = (f"M{f(cx - w)},{f(-696 + sb)} C{f(cx - w - 2)},{f(-722)} {f(cx - w + 4)},{f(-748)} {f(cx - w + 10)},{f(-752)} "
         f"Q{f(cx)},{f(-760)} {f(cx + w - 10)},{f(-752)} C{f(cx + w - 4)},{f(-748)} {f(cx + w + 2)},{f(-722)} {f(cx + w)},{f(-696 + sb)} "
         f"Q{f(cx)},{f(-684 + sb)} {f(cx - w)},{f(-696 + sb)} Z")
    ribs = "".join(f'<path d="M{f(cx + xx)},{f(-752 + abs(xx) * 0.08)} Q{f(cx + xx * 1.08)},{f(-724)} {f(cx + xx * 1.02)},{f(-694 + sb)}" '
                   f'stroke="{_shade(top, -0.2)}" stroke-width="1.7" fill="none" opacity="0.55"/>' for xx in range(-30, 31, 8))
    fold = (f'<path d="M{f(cx - w + 6)},{f(-736)} Q{f(cx)},{f(-728)} {f(cx + w - 6)},{f(-736)}" stroke="{_shade(top, -0.22)}" '
            f'stroke-width="2.4" fill="none" opacity="0.7"/>')
    return f'<path d="{d}" fill="{_shade(top, -0.03)}" stroke="{_ol(top)}" stroke-width="{LW}"/>' + ribs + fold


def legs(D, turn, phase=None) -> str:
    yaw = turn * math.pi / 2 * 0.85
    cy, sy = math.cos(yaw), math.sin(yaw)
    pants, shoes = D["pants"], D["shoes"]
    kk = 0.5 + 0.5 * cy
    out = [f'<path d="M{f(-84 * kk)},-440 L{f(84 * kk)},-440 L{f(78 * kk)},-360 '
           f'Q0,-340 {f(-78 * kk)},-360 Z" fill="{pants}" stroke="{_ol(pants, -0.35)}" stroke-width="{LW}"/>']
    order = (1, -1) if turn > 0 else (-1, 1)               # far leg first
    for d in order:
        hx = d * 40 * cy
        if phase is None:
            fwd = d * -sy * 10
            knee, ank = (hx + fwd * 0.5, -222), (hx + fwd, -34)
        else:
            a = math.sin(phase + (0 if d < 0 else math.pi))
            th = math.radians(22 * a)
            bend = math.radians(max(0.0, 30 * math.sin(phase + (0 if d < 0 else math.pi) + 1.2)))
            dirx = 1 if turn >= 0 else -1
            knee = (hx + dirx * math.sin(th) * 200, -420 + math.cos(th) * 200)
            ank = (knee[0] + dirx * math.sin(th - bend) * 188, knee[1] + math.cos(th - bend) * 188)
        col = pants if d * (1 if turn >= 0 else -1) <= 0 else _shade(pants, -0.12)
        out.append(limb([(hx, -420), knee, ank], [68, 56, 50], col))
        out.append(f'<path d="M{f(knee[0] - 12)},{f(knee[1] - 6)} q12,8 24,0" stroke="{_shade(pants, 0.18)}" stroke-width="2" fill="none" opacity="0.6"/>'
                   f'<line x1="{f(ank[0] - 24)}" y1="{f(ank[1] - 8)}" x2="{f(ank[0] + 24)}" y2="{f(ank[1] - 8)}" stroke="{_shade(pants, 0.2)}" '
                   f'stroke-width="1.6" opacity="0.5"/>')
        # loafers: front oval -> profile toe as the body turns
        L = 52 + 22 * abs(sy)
        tdir = 1 if turn >= 0 else -1
        fx = ank[0] + tdir * abs(sy) * 18
        out.append(f'<path d="M{f(fx - L * (0.5 if abs(sy) < 0.3 else 0.35 if tdir > 0 else 0.65))},{f(ank[1] + 26)} '
                   f'C{f(fx - L * 0.6)},{f(ank[1] + 2)} {f(fx + L * 0.6)},{f(ank[1] - 2)} {f(fx + L * (0.5 if abs(sy) < 0.3 else 0.65 if tdir > 0 else 0.35))},{f(ank[1] + 26)} Z" '
                   f'fill="{shoes}" stroke="{_ol(shoes)}" stroke-width="{LW}"/>'
                   f'<path d="M{f(fx - L * 0.45)},{f(ank[1] + 25)} L{f(fx + L * 0.45)},{f(ank[1] + 25)}" stroke="{_shade(shoes, -0.35)}" '
                   f'stroke-width="5" stroke-linecap="round"/>'
                   f'<ellipse cx="{f(fx)}" cy="{f(ank[1] + 8)}" rx="{f(L * 0.25)}" ry="3" fill="#ffffff" opacity="0.18"/>')
    return "".join(out)


# ------------------------------------------------------------------------------------------------- poses
# hand target and elbow hint relative to the shoulder joint, for the arm on screen side d (-1 left, +1 right),
# plus the hand shape. Coordinates in local units (front view; x is foreshortened with the turn).
POSES = {
    "down":    lambda d: ((d * 14, 140), (d * 16, 278), "relaxed"),
    "explain": lambda d: ((d * 40, 128), (d * 92, 30), "open"),
    "open":    lambda d: ((d * 30, 132), (d * 112, 96), "open"),
    "chin":    lambda d: ((d * 18, 124), (-d * 84, -46), "chin"),
    "table":   lambda d: ((d * 6, 136), (-d * 44, 168), "relaxed"),
    "hold":    lambda d: ((d * 30, 124), (-d * 70, 128), "fist"),
    "point":   lambda d: ((d * 50, 100), (d * 160, 10), "point"),
    "wave":    lambda d: ((d * 80, -6), (d * 100, -150), "open"),
    "heart":   lambda d: ((d * 30, 120), (-d * 60, 70), "open"),
}


def _pose_for(name: str, d: int):
    """Pose names: 'down', 'explain' (both) or '<pose>_l' / '<pose>_r' (one arm; the other uses 'down')."""
    if name.endswith(("_l", "_r")):
        g, sd = name[:-2], (-1 if name.endswith("_l") else 1)
        return POSES[g](d) if d == sd else POSES["down"](d)
    return POSES.get(name, POSES["down"])(d)


def arm_targets(t, pose, d):
    if not isinstance(pose, (list, tuple)):
        return _pose_for(pose, d)
    cur = _pose_for(pose[0][1], d)
    for k_t, name in pose[1:]:
        if t < k_t:
            break
        nxt = _pose_for(name, d)
        u = ease_io((t - k_t) / 0.55)
        if u < 1:
            lift = math.sin(math.pi * u) * 16
            cur = ((cur[0][0] + (nxt[0][0] - cur[0][0]) * u, cur[0][1] + (nxt[0][1] - cur[0][1]) * u - lift * 0.5),
                   (cur[1][0] + (nxt[1][0] - cur[1][0]) * u, cur[1][1] + (nxt[1][1] - cur[1][1]) * u - lift),
                   nxt[2] if u > 0.5 else cur[2])
        else:
            cur = nxt
    return cur


# ------------------------------------------------------------------------------------------------- public API
def figure(D, x, y, s, t, *, turn=0.0, head_turn=0.0, expr="calm", talk=None, words=None, look=0.0, gaze_y=0.0,
           pose="down", tilt=0.0, sit=False, walk=False, cadence=1.6, seed=None, gesture=0.7, shadow=True) -> str:
    """Character at time t. (x, y) = feet centre on the ground (sit=True: hips on the seat at y, legs hidden by the
    furniture). turn / head_turn / expr / look / pose / tilt accept keyframe lists [(time, value), ...]."""
    seed = seed or D["name"]
    tb = keyed(t, turn, 0.6)
    th = tb + keyed(t, head_turn, 0.45)
    lk_eye, lk_head = keyed(t, look, 0.2), keyed(t, look, 0.55)
    th = max(-1.0, min(1.0, th + lk_head * 0.12))
    prm = expr_at(t, expr)
    br = math.sin(t * 2 * math.pi / 3.8 + len(seed))
    mo, mw = mouth_shape(t, talk, words, seed)
    env = sum(mouth_shape(t - 0.08 - k * 0.06, talk, words, seed)[0] for k in range(6)) / 6 if talk else 0.0
    blink = max(blink_amount(t, seed), expr_change_blink(t, expr))
    sx_, sy_ = saccade(t, seed)
    ph = t * cadence * 2 * math.pi if walk else None
    bob = -abs(math.cos(ph)) * 8 if walk else 0.0
    lean = noise(t, seed + "lean", 0.11) * 0.8 if not walk else 0.0
    nod = env * 3.0 + noise(t, seed + "nod", 0.13) * 1.4
    htilt = keyed(t, tilt, 0.5) + noise(t, seed + "tilt", 0.18) * 1.5
    y0 = -430 if sit else 0.0                              # sitting: hips at the anchor
    g = [f'<g transform="translate({f(x)},{f(y)}) scale({f(s)}) translate(0,{f(-y0 if sit else 0)})">']
    if shadow and not sit:
        g.append(f'<ellipse cx="0" cy="6" rx="130" ry="18" fill="{C.dark_outline}" opacity="0.16"/>')
    g.append(f'<g transform="translate(0,{f(bob)})">')
    if not sit:
        g.append(legs(D, tb, ph))
    g.append(f'<g transform="rotate({f(lean)} 0 -430)">')
    yaw_b = tb * math.pi / 2 * 0.85
    kx = 0.5 + 0.5 * math.cos(yaw_b)
    arms = []
    for i, d in enumerate((-1, 1)):
        el, ha, shape = arm_targets(t, pose, d)
        shx = d * 88 * math.cos(yaw_b)
        sh = (shx, SH_Y - br * 2.5 - env * 3)
        el = (shx + el[0] * kx, sh[1] + el[1])
        ha = (shx + ha[0] * kx, sh[1] + ha[1])
        fid = noise(t, f"{seed}h{i}", 0.21)
        raised = ha[1] < sh[1] + 60
        if raised and talk and gesture:
            ha = (ha[0] + d * env * 10, ha[1] - env * 22 * gesture)
        else:
            ha = (ha[0] + fid * 2.5, ha[1] + noise(t, f"{seed}hy{i}", 0.17) * 2)
        wr = (d * env * 20 if raised else 0) + fid * 4
        z = d * math.sin(yaw_b)                            # > 0: this arm is on the far side
        if z > 0.15:                                       # far arm tucks behind the near one as the body turns
            dx = -d * 26 * abs(math.sin(yaw_b))
            sh, el, ha = (sh[0] + dx, sh[1]), (el[0] + dx, el[1]), (ha[0] + dx * 1.3, ha[1] - 4)
        arms.append((z, shape, d, sh, el, ha, wr))
    far = [a for a in arms if a[0] > 0.15]
    near = [a for a in arms if a[0] <= 0.15]
    for z, shape, d, sh, el, ha, wr in far:
        g.append(arm(D, sh, el, ha, shape, -d, wr))
    nx = -math.sin(yaw_b) * 4
    g.append(f'<path d="M{f(nx - 17)},-770 L{f(nx - 17)},-690 L{f(nx + 17)},-690 L{f(nx + 17)},-770 Z" fill="{D["skin"]}"/>')
    g.append(torso(D, tb, br, f"{seed}{int(x)}"))
    late = []
    for a in near:
        if a[1] in ("chin",) or (a[1] == "fist" and a[5][1] < SH_Y + 140):
            late.append(a)
        else:
            g.append(arm(D, a[3], a[4], a[5], a[1], -a[2], a[6]))
    g.append(f'<g transform="translate({f(-math.sin(yaw_b) * 4)},{f(SH_Y - 108 - br * 1.5 + nod)})">'
             + head(D, th, prm, blink=blink, look=lk_eye + sx_ + th * 0.0, gaze_y=keyed(t, gaze_y, 0.3) + sy_,
                    mouth_o=mo * 0.85, mouth_w=mw, tilt=htilt, neck=False) + '</g>')
    for z, shape, d, sh, el, ha, wr in late:
        g.append(arm(D, sh, el, ha, shape, -d, wr))
    g.append("</g></g></g>")
    return "".join(g)
