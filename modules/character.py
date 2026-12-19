"""Character rig v2: one reusable, consistent 2D character for every scene (owner, 2026-12-19 animation upgrade).

Same channel identity as before (flat vector, no outlines, dot-and-white eyes, soft colours, normal size in a full
environment) but drawn from ONE parametric model instead of per-video copies:
- proportions: slightly egg-shaped head, ears, neck with chin shadow, shoulders with a soft taper, real two-segment arms
  (elbows) with mitten hands, legs with knees and a walk cycle;
- expressions are parameter sets (brows, eye opening, smile, mouth opening) that BLEND smoothly between keyframes;
- natural blinking (irregular, seeded per character, eased close/open, sometimes a double blink);
- lip-sync from the narration word timings (one mouth pulse per syllable, closed between words);
- breathing moves the chest and shoulders (not the whole picture), head tilt and turn (look) with easing;
- soft shading via clip paths (no extra detail).

Geometry is compatible with the old helpers: (x, y) is the middle of the shoulder line, s the scale, the head centre is
(x, y - 92 s) and a standing figure's feet are at y + 760 s.
"""
from __future__ import annotations

import hashlib
import math
import random
import re

DARK = "#2a2233"
MOUTH = "#5a2430"
TONGUE = "#e0707a"

EXPR = {   # brow_in/out: px up (inner/outer end), eye: opening, smile: -1..1, open: mouth opening 0..1
    "calm":     dict(brow_in=0, brow_out=0, eye=1.0, smile=0.35, open=0.0),
    "happy":    dict(brow_in=2, brow_out=3, eye=0.45, smile=1.0, open=0.35),
    "laugh":    dict(brow_in=3, brow_out=4, eye=0.2, smile=1.0, open=0.8),
    "hopeful":  dict(brow_in=4, brow_out=2, eye=1.05, smile=0.6, open=0.0),
    "worried":  dict(brow_in=6, brow_out=-2, eye=1.0, smile=-0.35, open=0.0),
    "sad":      dict(brow_in=7, brow_out=-4, eye=0.75, smile=-0.6, open=0.0),
    "shocked":  dict(brow_in=8, brow_out=8, eye=1.3, smile=0.0, open=0.9),
    "angry":    dict(brow_in=-6, brow_out=3, eye=0.85, smile=-0.4, open=0.0),
    "tired":    dict(brow_in=1, brow_out=-2, eye=0.5, smile=-0.1, open=0.0),
    "thinking": dict(brow_in=4, brow_out=-1, eye=0.9, smile=0.1, open=0.0),
}
EXPR["smile"] = EXPR["calm"]
EXPR["look_right"] = EXPR["calm"]
EXPR["look_left"] = EXPR["calm"]


def ease(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def ease_io(u: float) -> float:
    """Ease-in-out (cubic): slower starts and stops than smoothstep."""
    u = max(0.0, min(1.0, u))
    return 4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2


def _lerp(a, b, k):
    return a + (b - a) * k


def keyed(t: float, keys, blend: float = 0.3):
    """Value of a keyframed parameter: keys = [(time, value), ...] sorted; each change eases over `blend` s.
    Values may be numbers or expression names / dicts (blended parameter-wise)."""
    if not isinstance(keys, (list, tuple)) or not keys or not isinstance(keys[0], (list, tuple)):
        return keys
    cur = keys[0][1]
    for k_t, val in keys[1:]:
        if t < k_t:
            break
        cur = _mix(cur, val, ease_io((t - k_t) / blend)) if t < k_t + blend else val
    return cur


def _params(e) -> dict:
    return dict(EXPR.get(e, EXPR["calm"])) if isinstance(e, str) else dict(e)


def _mix(a, b, k):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return _lerp(a, b, k)
    pa, pb = _params(a), _params(b)
    return {n: _lerp(pa[n], pb[n], k) for n in pa}


def _rng(seed: str) -> random.Random:
    return random.Random(int(hashlib.md5(seed.encode()).hexdigest()[:8], 16))


_BLINK_CACHE: dict[str, list[float]] = {}


def blink_amount(t: float, seed: str) -> float:
    """0 = open, 1 = closed. Irregular natural blinks (2.2-5.5 s apart, 15% double blinks), eased over ~0.16 s."""
    times = _BLINK_CACHE.get(seed)
    if times is None:
        r = _rng(seed)
        times, x = [], r.uniform(0.3, 2.5) - 5
        while x < 4000:
            times.append(x)
            if r.random() < 0.15:
                times.append(x + 0.32)
            x += r.uniform(2.2, 5.5)
        _BLINK_CACHE[seed] = times
    c = 0.0
    for b in times:
        d = t - b
        if 0 <= d < 0.2:
            u = d / 0.08 if d < 0.08 else 1 - (d - 0.08) / 0.12   # fast close, slower open
            c = max(c, ease(u))
    return c


def _syllables(word: str) -> int:
    return max(1, len(re.findall(r"[aeiouy]+", word.lower().rstrip("e")) or [1]))


def mouth_open(t: float, talk, words=None, seed: str = "") -> float:
    """Lip-sync opening 0..1 while talking. talk = (start, end). With narration word timings, one pulse per syllable
    and closed between words; without, a varied ~4.5 Hz syllable rhythm."""
    if not talk or not (talk[0] <= t <= talk[1]):
        return 0.0
    if words:
        for w in words:
            if w["start"] <= t <= w["end"] and talk[0] - 0.05 <= w["start"] <= talk[1]:
                n = _syllables(w["text"])
                u = (t - w["start"]) / max(0.05, w["end"] - w["start"]) * n
                k = int(u)
                amp = 0.55 + 0.45 * _rng(f"{seed}{w['start']:.2f}{k}").random()
                return amp * math.sin(math.pi * (u - k)) ** 0.8
        return 0.0
    ph = (t - talk[0]) * 4.5 * 2 * math.pi
    v = 0.5 + 0.5 * math.sin(ph) * (0.75 + 0.25 * math.sin(ph * 0.37 + 1.3))
    return max(0.0, min(1.0, v)) ** 1.2


def _shade(hexcol: str, k: float) -> str:
    """Darken (k < 0) or lighten (k > 0) a #rrggbb colour."""
    c = [int(hexcol[i:i + 2], 16) for i in (1, 3, 5)]
    c = [round(v + (255 - v) * k) if k > 0 else round(v * (1 + k)) for v in c]
    return "#" + "".join(f"{max(0, min(255, v)):02x}" for v in c)


# ----------------------------------------------------------------------------------------------------- face
def face(hx, hy, s, p, prm, *, look=0.0, blink=0.0, open_extra=0.0) -> str:
    skin, hair = p["skin"], p["hair"]
    fx = look * 7 * s                                    # features shift a little when the head turns
    out = [f'<ellipse cx="{hx + fx - 36 * s}" cy="{hy + 22 * s}" rx="{11 * s}" ry="{7 * s}" fill="#e8907e" opacity="0.38"/>',
           f'<ellipse cx="{hx + fx + 36 * s}" cy="{hy + 22 * s}" rx="{11 * s}" ry="{7 * s}" fill="#e8907e" opacity="0.38"/>']
    ey = hy + 4 * s
    eye = prm["eye"] * (1 - blink)
    for d in (-1, 1):
        ex = hx + fx + d * 22 * s
        if eye < 0.3:                                    # closed / smiling eyes: a soft arc
            up = prm["smile"] > 0.5 and blink < 0.5
            out.append(f'<path d="M{ex - 9 * s},{ey + 1 * s} Q{ex},{ey + (-8 if up else 6) * s} {ex + 9 * s},{ey + 1 * s}" '
                       f'stroke="{DARK}" stroke-width="{3.8 * s}" fill="none" stroke-linecap="round"/>')
        else:
            ry = 10.8 * s * min(eye, 1.35)
            pr = (5.8 if prm["eye"] < 1.2 else 4.2) * s
            cid = f"e{abs(hash((round(ex, 1), round(ey, 1)))) % 10 ** 8}"
            out.append(f'<clipPath id="{cid}"><ellipse cx="{ex}" cy="{ey}" rx="{9.6 * s}" ry="{ry}"/></clipPath>'
                       f'<ellipse cx="{ex}" cy="{ey}" rx="{9.6 * s}" ry="{ry}" fill="#ffffff"/>'
                       f'<g clip-path="url(#{cid})"><circle cx="{ex + look * 3.2 * s}" cy="{ey + 1.2 * s}" r="{pr}" fill="{DARK}"/>'
                       f'<circle cx="{ex + look * 3.2 * s - 1.8 * s}" cy="{ey - 1.6 * s}" r="{1.9 * s}" fill="#ffffff"/></g>'
                       f'<path d="M{ex - 10 * s},{ey - ry * 0.35} Q{ex},{ey - ry - 1.5 * s} {ex + 10 * s},{ey - ry * 0.35}" '
                       f'stroke="{DARK}" stroke-width="{2.6 * s}" fill="none" stroke-linecap="round"/>')
        # brows: inner end at the nose side
        by = hy - 14 * s - (prm["eye"] - 1) * 6 * s
        ix, ox = ex - d * 9 * s, ex + d * 10 * s
        iy, oy = by - prm["brow_in"] * s, by - prm["brow_out"] * s
        out.append(f'<path d="M{ix},{iy} Q{(ix + ox) / 2},{min(iy, oy) - 3 * s} {ox},{oy}" stroke="{_shade(hair, -0.1)}" '
                   f'stroke-width="{4.4 * s}" fill="none" stroke-linecap="round"/>')
    # nose
    nx = hx + fx * 1.3
    out.append(f'<path d="M{nx - 3 * s},{hy + 16 * s} Q{nx + 1 * s},{hy + 21 * s} {nx + 4 * s},{hy + 16 * s}" stroke="{_shade(skin, -0.25)}" '
               f'stroke-width="{2.6 * s}" fill="none" stroke-linecap="round"/>')
    # mouth
    mx, my = hx + fx * 1.2, hy + 31 * s
    op = max(0.0, min(1.0, prm["open"] + open_extra))
    sm = prm["smile"]
    w = (13 + 3 * sm) * s if op < 0.6 else (10 + 3 * sm) * s
    if op < 0.07:
        out.append(f'<path d="M{mx - w},{my - sm * 2 * s} Q{mx},{my + sm * 10 * s} {mx + w},{my - sm * 2 * s}" stroke="{DARK}" '
                   f'stroke-width="{3.8 * s}" fill="none" stroke-linecap="round"/>')
    else:
        top = my - sm * 2 * s - 1 * s
        bot = my + (4 + 15 * op) * s + max(0, sm) * 4 * s
        out.append(f'<path d="M{mx - w},{top} Q{mx},{top + sm * 6 * s} {mx + w},{top} Q{mx + w * 0.6},{bot} {mx},{bot} '
                   f'Q{mx - w * 0.6},{bot} {mx - w},{top} Z" fill="{MOUTH}"/>')
        if op > 0.35:
            out.append(f'<ellipse cx="{mx}" cy="{bot - 3.5 * s}" rx="{w * 0.45}" ry="{3 * s * op}" fill="{TONGUE}"/>')
    return "".join(out)


# ----------------------------------------------------------------------------------------------------- head & hair
def hair_back(hx, hy, s, p) -> str:
    st, hair = p.get("hair_style", "short"), p["hair"]
    if st == "bun":
        return (f'<circle cx="{hx + 6 * s}" cy="{hy - 72 * s}" r="{29 * s}" fill="{hair}"/>'
                f'<path d="M{hx - 10 * s},{hy - 88 * s} Q{hx + 6 * s},{hy - 98 * s} {hx + 22 * s},{hy - 86 * s}" '
                f'stroke="{_shade(hair, 0.18)}" stroke-width="{4 * s}" fill="none" stroke-linecap="round"/>')
    if st == "long":
        return (f'<path d="M{hx - 66 * s},{hy - 10 * s} Q{hx - 78 * s},{hy + 70 * s} {hx - 70 * s},{hy + 120 * s} '
                f'L{hx + 70 * s},{hy + 120 * s} Q{hx + 78 * s},{hy + 70 * s} {hx + 66 * s},{hy - 10 * s} Z" fill="{hair}"/>')
    return ""


def hair_front(hx, hy, s, p) -> str:
    st, hair = p.get("hair_style", "short"), p["hair"]
    hl = _shade(hair, 0.2)
    if st == "curly":
        return "".join(f'<circle cx="{hx + 62 * s * math.cos(a)}" cy="{hy - 4 * s + 64 * s * math.sin(a)}" r="{21 * s}" fill="{hair}"/>'
                       for a in [math.pi * (1.0 + k / 8) for k in range(9)]) + \
            f'<ellipse cx="{hx}" cy="{hy - 52 * s}" rx="{48 * s}" ry="{22 * s}" fill="{hair}"/>'
    if st == "short":
        cap = (f'M{hx - 65 * s},{hy + 2 * s} C{hx - 70 * s},{hy - 58 * s} {hx - 32 * s},{hy - 74 * s} {hx},{hy - 73 * s} '
               f'C{hx + 36 * s},{hy - 74 * s} {hx + 70 * s},{hy - 56 * s} {hx + 65 * s},{hy + 2 * s} '
               f'C{hx + 58 * s},{hy - 22 * s} {hx + 44 * s},{hy - 34 * s} {hx + 18 * s},{hy - 38 * s} '
               f'C{hx - 10 * s},{hy - 32 * s} {hx - 46 * s},{hy - 34 * s} {hx - 65 * s},{hy + 2 * s} Z')
    else:   # bun / long: side-swept fringe with a parting
        cap = (f'M{hx - 66 * s},{hy + 8 * s} C{hx - 72 * s},{hy - 60 * s} {hx - 30 * s},{hy - 76 * s} {hx + 2 * s},{hy - 75 * s} '
               f'C{hx + 40 * s},{hy - 76 * s} {hx + 72 * s},{hy - 54 * s} {hx + 66 * s},{hy + 8 * s} '
               f'C{hx + 58 * s},{hy - 24 * s} {hx + 34 * s},{hy - 40 * s} {hx + 4 * s},{hy - 42 * s} '
               f'C{hx - 22 * s},{hy - 36 * s} {hx - 50 * s},{hy - 26 * s} {hx - 66 * s},{hy + 8 * s} Z')
    return (f'<path d="{cap}" fill="{hair}"/>'
            f'<path d="M{hx - 40 * s},{hy - 56 * s} Q{hx - 8 * s},{hy - 70 * s} {hx + 26 * s},{hy - 62 * s}" stroke="{hl}" '
            f'stroke-width="{4.5 * s}" fill="none" stroke-linecap="round" opacity="0.7"/>')


def head(x, y, s, p, prm, *, look=0.0, tilt=0.0, blink=0.0, open_extra=0.0) -> str:
    hx, hy = x + look * 3 * s, y - 92 * s
    skin = p["skin"]
    sh = _shade(skin, -0.12)
    g = [f'<g transform="rotate({tilt:.2f} {x} {y - 30 * s})">', hair_back(hx, hy, s, p)]
    g.append(f'<ellipse cx="{hx - 62 * s + look * -2 * s}" cy="{hy + 6 * s}" rx="{10 * s}" ry="{14 * s}" fill="{sh}"/>'
             f'<ellipse cx="{hx + 62 * s + look * -2 * s}" cy="{hy + 6 * s}" rx="{10 * s}" ry="{14 * s}" fill="{sh}"/>')
    g.append(f'<path d="M{hx},{hy - 66 * s} C{hx + 40 * s},{hy - 66 * s} {hx + 64 * s},{hy - 38 * s} {hx + 63 * s},{hy + 2 * s} '
             f'C{hx + 62 * s},{hy + 44 * s} {hx + 34 * s},{hy + 64 * s} {hx},{hy + 64 * s} '
             f'C{hx - 34 * s},{hy + 64 * s} {hx - 62 * s},{hy + 44 * s} {hx - 63 * s},{hy + 2 * s} '
             f'C{hx - 64 * s},{hy - 38 * s} {hx - 40 * s},{hy - 66 * s} {hx},{hy - 66 * s} Z" fill="{skin}"/>')
    g.append(face(hx, hy, s, p, prm, look=look, blink=blink, open_extra=open_extra))
    g.append(hair_front(hx, hy, s, p))
    g.append("</g>")
    return "".join(g)


# ----------------------------------------------------------------------------------------------------- body
def _limb(pts, col, w) -> str:
    d = "M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in pts)
    return f'<path d="{d}" stroke="{col}" stroke-width="{w:.1f}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'


def _hand(x, y, s, skin, ang=0.0) -> str:
    return (f'<g transform="rotate({ang:.1f} {x:.1f} {y:.1f})"><ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{17 * s}" ry="{19 * s}" fill="{skin}"/>'
            f'<ellipse cx="{x - 13 * s:.1f}" cy="{y - 6 * s:.1f}" rx="{6 * s}" ry="{10 * s}" fill="{skin}" transform="rotate(-25 {x - 13 * s:.1f} {y - 6 * s:.1f})"/></g>')


def _arm(sx, sy, ex, ey, hx, hy, s, sleeve, skin) -> str:
    return _limb([(sx, sy), (ex, ey), (hx, hy)], sleeve, 40 * s) + _hand(hx, hy + 6 * s, s, skin)


def torso(x, y, s, p, breath=0.0, uid="t") -> str:
    shirt = p["shirt"]
    sy = y - breath * 2.5 * s                             # shoulders rise a little when breathing in
    path = (f'M{x - 106 * s},{sy + 40 * s} C{x - 108 * s},{sy + 6 * s} {x - 82 * s},{sy - 8 * s} {x - 40 * s},{sy - 8 * s} '
            f'L{x + 40 * s},{sy - 8 * s} C{x + 82 * s},{sy - 8 * s} {x + 108 * s},{sy + 6 * s} {x + 106 * s},{sy + 40 * s} '
            f'L{x + 98 * s},{y + 320 * s} Q{x},{y + 334 * s} {x - 98 * s},{y + 320 * s} Z')
    cid = f"tc{uid}"
    return (f'<clipPath id="{cid}"><path d="{path}"/></clipPath><path d="{path}" fill="{shirt}"/>'
            f'<g clip-path="url(#{cid})"><rect x="{x - 120 * s}" y="{sy - 20 * s}" width="{46 * s}" height="{380 * s}" fill="#000" opacity="0.09"/>'
            f'<ellipse cx="{x}" cy="{sy - 2 * s}" rx="{44 * s}" ry="{22 * s}" fill="#000" opacity="0.10"/></g>'
            f'<rect x="{x - 17 * s}" y="{sy - 46 * s}" width="{34 * s}" height="{46 * s}" rx="{8 * s}" fill="{p["skin"]}"/>'
            f'<rect x="{x - 17 * s}" y="{sy - 46 * s}" width="{34 * s}" height="{16 * s}" fill="#000" opacity="0.10"/>'
            f'<path d="M{x - 30 * s},{sy - 8 * s} Q{x},{sy + 26 * s} {x + 30 * s},{sy - 8 * s} Z" fill="{p["skin"]}"/>'
            f'<path d="M{x - 32 * s},{sy - 8 * s} Q{x},{sy + 30 * s} {x + 32 * s},{sy - 8 * s}" stroke="{_shade(shirt, -0.18)}" '
            f'stroke-width="{6 * s}" fill="none" stroke-linecap="round"/>')


def arms_for(pose: str, x, y, s, t=0.0, swing=0.0):
    """Shoulder, elbow and hand points for a pose. Returns [(shoulder, elbow, hand), ...] left then right."""
    L, R = [], []
    if pose == "table":                     # forearms resting on a table at y + 170 s
        for d, acc in ((-1, L), (1, R)):
            acc += [(x + d * 92 * s, y + 34 * s), (x + d * 124 * s, y + 132 * s), (x + d * 58 * s, y + 140 * s)]
    elif pose == "chin":                    # right hand under the chin, left on the table
        L += [(x - 92 * s, y + 34 * s), (x - 124 * s, y + 132 * s), (x - 58 * s, y + 140 * s)]
        R += [(x + 92 * s, y + 34 * s), (x + 118 * s, y + 150 * s), (x + 26 * s, y - 34 * s)]
    elif pose == "wave":
        L += [(x - 92 * s, y + 34 * s), (x - 118 * s, y + 170 * s), (x - 112 * s, y + 296 * s)]
        a = math.sin(t * 7) * 12
        R += [(x + 92 * s, y + 34 * s), (x + 160 * s, y - 20 * s), (x + 170 * s + a * s, y - 140 * s)]
    else:                                   # "down": arms hang, optional walk swing (-1..1)
        for d, acc in ((-1, L), (1, R)):
            sw = swing * d * 36 * s
            acc += [(x + d * 96 * s, y + 34 * s), (x + d * 112 * s - sw * 0.5, y + 170 * s), (x + d * 108 * s - sw, y + 296 * s)]
    return [tuple(L), tuple(R)]


def legs(x, y, s, p, phase=None) -> str:
    """Two-segment legs from the hips (y + 300 s) to the feet (y + 760 s); phase = walk cycle angle or None (standing)."""
    pants, shoes = p.get("pants", "#3b4a63"), p.get("shoes", "#2a2420")
    out = []
    for d in (-1, 1):
        hipx, hipy = x + d * 44 * s, y + 300 * s
        if phase is None:
            knee, foot = (hipx + d * 4 * s, y + 530 * s), (hipx + d * 8 * s, y + 742 * s)
        else:
            a = math.sin(phase + (0 if d < 0 else math.pi))           # -1..1, forward when > 0
            thigh = math.radians(24 * a)
            bend = math.radians(max(0.0, 34 * math.sin(phase + (0 if d < 0 else math.pi) + 1.2)))
            knee = (hipx + math.sin(thigh) * 230 * s, hipy + math.cos(thigh) * 230 * s)
            foot = (knee[0] + math.sin(thigh - bend) * 222 * s, knee[1] + math.cos(thigh - bend) * 222 * s)
        col = pants if d > 0 else _shade(pants, -0.12)
        out.append(_limb([(hipx, hipy), knee, foot], col, 64 * s))
        out.append(f'<ellipse cx="{foot[0] + 14 * s:.1f}" cy="{foot[1] + 14 * s:.1f}" rx="{46 * s}" ry="{20 * s}" fill="{shoes}"/>')
    return "".join(out)


# ----------------------------------------------------------------------------------------------------- public API
def character(p, x, y, s, t, *, expr="calm", talk=None, words=None, look=0.0, tilt=0.0, pose="down",
              full=False, walk=False, cadence=1.7, breathe=True, seed=None, shadow=True) -> str:
    """One character at time t. expr / look / tilt may be keyframe lists [(time, value), ...] (blended smoothly).
    full=True draws legs (feet at y + 760 s); walk=True animates a walk cycle (x stays as given: move x yourself)."""
    seed = seed or f'{p.get("shirt")}{p.get("hair")}'
    prm = _params(keyed(t, expr))
    lk, tl = keyed(t, look), keyed(t, tilt)
    br = math.sin(t * 2 * math.pi / 3.8 + len(seed)) if breathe else 0.0
    ph = t * cadence * 2 * math.pi if walk else None
    bobv = -abs(math.cos(ph)) * 7 * s if walk else 0.0
    sway = (math.sin(ph) * 1.5) if walk else math.sin(t * 0.9 + len(seed)) * 0.8
    out = [f'<g transform="translate(0,{bobv:.2f})">']
    if shadow and full:
        out.append(f'<ellipse cx="{x}" cy="{y + 770 * s - bobv}" rx="{150 * s}" ry="{22 * s}" fill="#000" opacity="0.13"/>')
    if full:
        out.append(legs(x, y, s, p, ph))
    out.append(torso(x, y, s, p, br, uid=f"{abs(hash(seed)) % 10 ** 6}{int(x)}"))
    sleeve, skin = _shade(p["shirt"], -0.06), p["skin"]
    swing = math.sin(ph) if walk else 0.0
    arm_pts = arms_for(pose, x, y - br * 2.5 * s, s, t, swing)
    behind = arm_pts if pose not in ("chin",) else [arm_pts[0]]
    for sh, el, ha in behind:
        out.append(_arm(*sh, *el, *ha, s, sleeve, skin))
    blink = blink_amount(t, seed)
    out.append(head(x, y - br * 1.5 * s, s, p, prm, look=lk, tilt=tl + sway, blink=blink,
                    open_extra=mouth_open(t, talk, words, seed) * 0.8))
    if pose == "chin":
        sh, el, ha = arm_pts[1]
        out.append(_arm(*sh, *el, *ha, s, sleeve, skin))
    out.append("</g>")
    return "".join(out)
