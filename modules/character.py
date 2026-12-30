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


HEAD_K = 1.12          # head size relative to the body (rig v3, 2026-12-19: friendlier proportions)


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


def ease_back(u: float, k: float = 1.25) -> float:
    """Ease-out with a small overshoot (brows, head settles): reaches ~1.04 then settles at 1."""
    u = max(0.0, min(1.0, u))
    return 1 + (k + 1) * (u - 1) ** 3 + k * (u - 1) ** 2


def keyed_num(t: float, keys, blend: float, delay: float = 0.0, fn=ease_io) -> float:
    """keyed() for numbers with a per-channel delay and easing function."""
    cur = keys[0][1]
    for k_t, val in keys[1:]:
        k_t += delay
        if t < k_t:
            break
        cur = cur + (val - cur) * fn((t - k_t) / blend) if t < k_t + blend else val
    return cur


# expression channels change at different moments, like a real face: brows lead (with a tiny overshoot), eyes
# follow, the mouth settles last.
_EXPR_TIMING = {"brow_in": (0.0, 0.26, ease_back), "brow_out": (0.0, 0.26, ease_back), "eye": (0.04, 0.32, ease_io),
                "smile": (0.09, 0.42, ease_io), "open": (0.09, 0.36, ease_io)}


def expr_at(t: float, expr) -> dict:
    if not isinstance(expr, (list, tuple)) or not expr or not isinstance(expr[0], (list, tuple)):
        return _params(expr)
    out = {}
    for n, (dl, bl, fn) in _EXPR_TIMING.items():
        out[n] = keyed_num(t, [(k, _params(v)[n]) for k, v in expr], bl, dl, fn)
    return out


def expr_change_blink(t: float, expr) -> float:
    """A soft half-blink right as a big expression change starts (people blink when their feeling shifts)."""
    if not isinstance(expr, (list, tuple)) or not expr or not isinstance(expr[0], (list, tuple)):
        return 0.0
    c = 0.0
    for (k0, a), (k1, b) in zip(expr, expr[1:]):
        pa, pb = _params(a), _params(b)
        big = sum(abs(pa[n] - pb[n]) for n in ("brow_in", "smile", "eye")) > 1.2
        d = t - k1
        if big and 0 <= d < 0.22:
            c = max(c, 0.7 * math.sin(math.pi * d / 0.22))
    return c


def noise(t: float, seed: str, freq: float = 0.25) -> float:
    """Smooth, non-repeating-looking idle motion in -1..1 (three seeded sines)."""
    r = _rng(seed)
    return sum(math.sin(t * freq * m * 2 * math.pi + r.uniform(0, 6.3)) * a for m, a in ((1.0, 0.55), (1.73, 0.3), (2.91, 0.15)))


_SACC: dict[str, list] = {}


def saccade(t: float, seed: str) -> tuple[float, float]:
    """Tiny eye jumps (look units) every 0.7-2.6 s; each jump takes ~50 ms, then the eyes hold."""
    ev = _SACC.get(seed)
    if ev is None:
        r = _rng("sacc" + seed)
        ev, x, cur = [], -5.0, (0.0, 0.0)
        while x < 4000:
            nxt = (r.uniform(-0.28, 0.28), r.uniform(-0.18, 0.12)) if r.random() < 0.75 else (0.0, 0.0)
            ev.append((x, cur, nxt))
            cur, x = nxt, x + r.uniform(0.7, 2.6)
        _SACC[seed] = ev
    lo, hi = 0, len(ev) - 1
    while lo < hi:                                         # last event at or before t
        mid = (lo + hi + 1) // 2
        lo, hi = (mid, hi) if ev[mid][0] <= t else (lo, mid - 1)
    x0, a, b = ev[lo]
    u = ease((t - x0) / 0.05)
    return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u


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


_VIS = {"a": (1.0, 1.0), "e": (0.6, 1.22), "i": (0.5, 1.28), "y": (0.5, 1.2), "o": (0.78, 0.72), "u": (0.6, 0.66)}


def _shape_raw(t, talk, words, seed):
    if not talk or not (talk[0] - 0.05 <= t <= talk[1] + 0.05):
        return 0.0, 1.0
    if not words:
        return _mouth_open_raw(t, talk, words, seed), 1.0
    for i, w in enumerate(words):
        if w["start"] <= t <= w["end"] and talk[0] - 0.05 <= w["start"] <= talk[1]:
            vow = re.findall(r"[aeiouy]+", w["text"].lower().rstrip("e")) or ["a"]
            n = len(vow)
            u = (t - w["start"]) / max(0.05, w["end"] - w["start"]) * n
            k = min(int(u), n - 1)
            op, wd = _VIS.get(vow[k][0], (0.8, 1.0))
            amp = 0.6 + 0.4 * _rng(f"{seed}{w['start']:.2f}{k}").random()
            ph = u - int(u)
            closing = re.match(r"[mbp]", w["text"].lower()) and k == 0 and ph < 0.2   # lips meet on m/b/p
            v = 0.0 if closing else amp * op * math.sin(math.pi * min(1.0, ph * 1.15)) ** 0.7
            return v, wd
        if w["start"] > t:                                  # in a short gap between words: lips stay slightly apart
            if i and t - words[i - 1]["end"] < 0.12 and w["start"] - t < 0.12:
                return 0.12, 1.0
            break
    return 0.0, 1.0


def mouth_shape(t: float, talk, words=None, seed: str = "") -> tuple[float, float]:
    """(opening 0..1, width factor) for lip-sync: vowel shapes (wide e/i, round o/u, open a), the mouth moves ~40 ms
    before the sound (as real mouths do) and neighbouring shapes blend (coarticulation)."""
    ta = t + 0.04
    samples = [_shape_raw(ta + d, talk, words, seed) for d in (-0.03, 0.0, 0.03)]
    o = samples[0][0] * 0.25 + samples[1][0] * 0.5 + samples[2][0] * 0.25
    w = samples[0][1] * 0.25 + samples[1][1] * 0.5 + samples[2][1] * 0.25
    return o, w


def mouth_open(t: float, talk, words=None, seed: str = "") -> float:
    return mouth_shape(t, talk, words, seed)[0]


def _mouth_open_raw(t: float, talk, words=None, seed: str = "") -> float:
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
def face(hx, hy, s, p, prm, *, look=0.0, blink=0.0, open_extra=0.0, gaze_y=0.0, eye_look=None, mouth_w=1.0) -> str:
    skin, hair = p["skin"], p["hair"]
    el = look if eye_look is None else eye_look
    fx = look * 7 * s                                    # features shift a little when the head turns
    out = [f'<ellipse cx="{hx + fx - 36 * s}" cy="{hy + 22 * s}" rx="{11 * s}" ry="{7 * s}" fill="#e8907e" opacity="0.38"/>',
           f'<ellipse cx="{hx + fx + 36 * s}" cy="{hy + 22 * s}" rx="{11 * s}" ry="{7 * s}" fill="#e8907e" opacity="0.38"/>']
    grown = p.get("grown")                               # calmer adult face (Short "It's nothing important", 2026-12-30)
    if grown:
        out = [f'<ellipse cx="{hx + fx + d * 37 * s}" cy="{hy + 25 * s}" rx="{13 * s}" ry="{8 * s}" fill="#c98972" opacity="0.26"/>' for d in (-1, 1)]
    ey = hy + 4 * s
    eye = prm["eye"] * (1 - blink)
    for d in (-1, 1):
        ex = hx + fx + d * 22 * s
        if eye < 0.3:                                    # closed / smiling eyes: a soft arc
            up = prm["smile"] > 0.5 and blink < 0.5
            out.append(f'<path d="M{ex - 9 * s},{ey + 1 * s} Q{ex},{ey + (-8 if up else 6) * s} {ex + 9 * s},{ey + 1 * s}" '
                       f'stroke="{DARK}" stroke-width="{3.8 * s}" fill="none" stroke-linecap="round"/>')
        elif grown:                                      # smaller almond eye, soft white, brown iris under the lid, a faint fold above
            ry, rx = 7.4 * s * min(eye, 1.12), 10.2 * s
            lid = 1.36 - 0.75 * max(0.0, min(1.0, gaze_y - 0.95))          # looking well down: the upper lid follows the eye
            cid = f"e{abs(hash((round(ex, 1), round(ey, 1)))) % 10 ** 8}"
            lens = f'M{ex - rx},{ey + 0.6 * s} C{ex - rx * 0.62},{ey - ry * lid} {ex + rx * 0.62},{ey - ry * lid} {ex + rx},{ey + 0.6 * s} '
            ix_, iy_ = ex + el * 3.0 * s, ey - 0.6 * s + gaze_y * 2.6 * s
            out.append(f'<clipPath id="{cid}"><path d="{lens}Q{ex},{ey + ry * 1.7} {ex - rx},{ey + 0.6 * s} Z"/></clipPath><g clip-path="url(#{cid})">'
                       f'<rect x="{ex - rx}" y="{ey - 14 * s}" width="{2 * rx}" height="{28 * s}" fill="#f6eee3"/><circle cx="{ix_}" cy="{iy_}" r="{5.6 * s}" fill="#5b4334"/>'
                       f'<circle cx="{ix_}" cy="{iy_}" r="{3.3 * s}" fill="{DARK}"/><circle cx="{ix_ - 1.7 * s}" cy="{iy_ - 2 * s}" r="{1.4 * s}" fill="#fffaf0"/>'
                       f'<rect x="{ex - rx}" y="{ey - 14 * s}" width="{2 * rx}" height="{14 * s - ry * 0.5}" fill="{DARK}" opacity="0.14"/></g>'
                       f'<path d="{lens}" stroke="#33282a" stroke-width="{2.7 * s}" fill="none" stroke-linecap="round"/>'
                       f'<path d="M{ex - 7.5 * s},{ey - ry * 0.8 - 3.4 * s} Q{ex},{ey - ry * 1.15 - 5.4 * s} {ex + 7.5 * s},{ey - ry * 0.8 - 3.4 * s}" stroke="{_shade(skin, -0.24)}" stroke-width="{1.7 * s}" fill="none" stroke-linecap="round" opacity="0.7"/>')
        else:
            ry = 10.8 * s * min(eye, 1.35)
            pr = (5.8 if prm["eye"] < 1.2 else 4.2) * s
            cid = f"e{abs(hash((round(ex, 1), round(ey, 1)))) % 10 ** 8}"
            out.append(f'<clipPath id="{cid}"><ellipse cx="{ex}" cy="{ey}" rx="{9.6 * s}" ry="{ry}"/></clipPath>'
                       f'<ellipse cx="{ex}" cy="{ey}" rx="{9.6 * s}" ry="{ry}" fill="#ffffff"/>'
                       f'<g clip-path="url(#{cid})"><circle cx="{ex + el * 3.2 * s}" cy="{ey + 1.2 * s + gaze_y * 3.5 * s}" r="{pr}" fill="{DARK}"/>'
                       f'<circle cx="{ex + el * 3.2 * s - 1.8 * s}" cy="{ey - 1.6 * s + gaze_y * 3.5 * s}" r="{1.9 * s}" fill="#ffffff"/></g>'
                       f'<path d="M{ex - 10 * s},{ey - ry * 0.35} Q{ex},{ey - ry - 1.5 * s} {ex + 10 * s},{ey - ry * 0.35}" '
                       f'stroke="{DARK}" stroke-width="{2.6 * s}" fill="none" stroke-linecap="round"/>')
        # brows: inner end at the nose side
        by = hy - 14 * s - (prm["eye"] - 1) * 6 * s
        ix, ox = ex - d * 9 * s, ex + d * 10 * s
        iy, oy = by - prm["brow_in"] * s, by - prm["brow_out"] * s
        out.append(f'<path d="M{ix},{iy} Q{(ix + ox) / 2},{min(iy, oy) - 3 * s} {ox},{oy}" stroke="{_shade(hair, -0.1)}" '
                   f'stroke-width="{(3.7 if grown else 4.4) * s}" fill="none" stroke-linecap="round"/>')
    # nose
    nx = hx + fx * 1.3
    out.append(f'<path d="M{nx - 3 * s},{hy + 16 * s} Q{nx + 1 * s},{hy + 21 * s} {nx + 4 * s},{hy + 16 * s}" stroke="{_shade(skin, -0.25)}" '
               f'stroke-width="{2.6 * s}" fill="none" stroke-linecap="round"/>')
    if grown:                               # a soft bridge shadow gives the nose some length
        out.append(f'<path d="M{nx + 3.5 * s},{hy + 1 * s} Q{nx + 6 * s},{hy + 10 * s} {nx + 5 * s},{hy + 16 * s}" stroke="{_shade(skin, -0.16)}" stroke-width="{2.4 * s}" fill="none" stroke-linecap="round" opacity="0.6"/>')
    if p.get("mature"):                     # soft smile lines and a crease beside each eye, nothing more
        ln = _shade(skin, -0.15 if grown else -0.2)
        out += [f'<path d="M{hx + fx + d * 25 * s},{hy + 20 * s} Q{hx + fx + d * 31 * s},{hy + 27 * s} {hx + fx + d * 28 * s},{hy + 36 * s}" stroke="{ln}" stroke-width="{2.2 * s}" '
                f'fill="none" stroke-linecap="round" opacity="0.6"/><path d="M{hx + fx + d * 37 * s},{hy + 7 * s} l{d * 7 * s},{3 * s}" stroke="{ln}" stroke-width="{2 * s}" '
                f'stroke-linecap="round" opacity="0.5"/>' for d in (-1, 1)]
    # mouth
    mx, my = hx + fx * 1.2, hy + 31 * s
    op = max(0.0, min(1.0, prm["open"] + open_extra))
    sm = prm["smile"]
    if grown:
        op, sm = op * 0.72, sm * 0.85
    lip, lw = ("#6a3f3a", 3.2) if grown else (DARK, 3.8)
    w = ((13 + 3 * sm) * s if op < 0.6 else (10 + 3 * sm) * s) * (mouth_w if op > 0.07 else 1.0)
    if op < 0.07:
        out.append(f'<path d="M{mx - w},{my - sm * 2 * s} Q{mx},{my + sm * 10 * s} {mx + w},{my - sm * 2 * s}" stroke="{lip}" '
                   f'stroke-width="{lw * s}" fill="none" stroke-linecap="round"/>')
        if grown:                           # a hint of the lower lip
            out.append(f'<path d="M{mx - 4.5 * s},{my + (sm * 5 + 6.5) * s} Q{mx},{my + (sm * 5 + 8.5) * s} {mx + 4.5 * s},{my + (sm * 5 + 6.5) * s}" stroke="{_shade(skin, -0.2)}" stroke-width="{2 * s}" fill="none" stroke-linecap="round" opacity="0.6"/>')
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
        # two side drapes over the shoulders; the middle stays open so it never reads as a beard
        return "".join(f'<path d="M{hx + d * 40 * s},{hy - 50 * s} Q{hx + d * 80 * s},{hy - 20 * s} {hx + d * 78 * s},{hy + 60 * s} '
                       f'Q{hx + d * 80 * s},{hy + 110 * s} {hx + d * 70 * s},{hy + 128 * s} L{hx + d * 38 * s},{hy + 124 * s} '
                       f'Q{hx + d * 48 * s},{hy + 70 * s} {hx + d * 52 * s},{hy + 20 * s} Z" fill="{hair}"/>' for d in (-1, 1))
    if st == "bob":                         # chin-length, softly turned in (Mom, 2026-12-30); grey = strand colour
        out = "".join(f'<path d="M{hx + d * 34 * s},{hy - 60 * s} C{hx + d * 84 * s},{hy - 46 * s} {hx + d * 90 * s},{hy + 22 * s} {hx + d * 80 * s},{hy + 62 * s} '
                      f'C{hx + d * 74 * s},{hy + 82 * s} {hx + d * 52 * s},{hy + 80 * s} {hx + d * 42 * s},{hy + 68 * s} '
                      f'C{hx + d * 56 * s},{hy + 40 * s} {hx + d * 54 * s},{hy + 10 * s} {hx + d * 50 * s},{hy - 10 * s} Z" fill="{hair}"/>' for d in (-1, 1))
        return out + "".join(f'<path d="M{hx + d * 66 * s},{hy - 20 * s} Q{hx + d * 78 * s},{hy + 20 * s} {hx + d * 68 * s},{hy + 62 * s}" stroke="{p.get("grey", hair)}" '
                             f'stroke-width="{4 * s}" fill="none" stroke-linecap="round" opacity="0.75"/>' for d in (-1, 1))
    return ""


def hair_front(hx, hy, s, p) -> str:
    st, hair = p.get("hair_style", "short"), p["hair"]
    hl = _shade(hair, 0.2)
    if st == "curly":
        return "".join(f'<circle cx="{hx + 62 * s * math.cos(a)}" cy="{hy - 4 * s + 64 * s * math.sin(a)}" r="{21 * s}" fill="{hair}"/>'
                       for a in [math.pi * (1.0 + k / 8) for k in range(9)]) + \
            f'<ellipse cx="{hx}" cy="{hy - 52 * s}" rx="{48 * s}" ry="{22 * s}" fill="{hair}"/>'
    if st == "messy":                       # short sides, three soft tufts falling to one side (Owen, 2026-12-26)
        cap = (f'M{hx - 65 * s},{hy + 4 * s} C{hx - 76 * s},{hy - 40 * s} {hx - 62 * s},{hy - 70 * s} {hx - 34 * s},{hy - 78 * s} '
               f'C{hx - 30 * s},{hy - 92 * s} {hx - 8 * s},{hy - 100 * s} {hx + 8 * s},{hy - 90 * s} '
               f'C{hx + 26 * s},{hy - 102 * s} {hx + 48 * s},{hy - 90 * s} {hx + 48 * s},{hy - 74 * s} '
               f'C{hx + 72 * s},{hy - 62 * s} {hx + 72 * s},{hy - 24 * s} {hx + 65 * s},{hy + 4 * s} '
               f'C{hx + 60 * s},{hy - 16 * s} {hx + 52 * s},{hy - 30 * s} {hx + 40 * s},{hy - 38 * s} '
               f'C{hx + 30 * s},{hy - 26 * s} {hx + 16 * s},{hy - 24 * s} {hx + 6 * s},{hy - 36 * s} '
               f'C{hx - 6 * s},{hy - 22 * s} {hx - 24 * s},{hy - 20 * s} {hx - 34 * s},{hy - 34 * s} '
               f'C{hx - 48 * s},{hy - 26 * s} {hx - 60 * s},{hy - 14 * s} {hx - 65 * s},{hy + 4 * s} Z')
    elif st == "short":
        cap = (f'M{hx - 65 * s},{hy + 2 * s} C{hx - 70 * s},{hy - 58 * s} {hx - 32 * s},{hy - 74 * s} {hx},{hy - 73 * s} '
               f'C{hx + 36 * s},{hy - 74 * s} {hx + 70 * s},{hy - 56 * s} {hx + 65 * s},{hy + 2 * s} '
               f'C{hx + 58 * s},{hy - 22 * s} {hx + 44 * s},{hy - 34 * s} {hx + 18 * s},{hy - 38 * s} '
               f'C{hx - 10 * s},{hy - 32 * s} {hx - 46 * s},{hy - 34 * s} {hx - 65 * s},{hy + 2 * s} Z')
    else:   # bun / long: side-swept fringe with a parting
        cap = (f'M{hx - 66 * s},{hy + 8 * s} C{hx - 72 * s},{hy - 60 * s} {hx - 30 * s},{hy - 76 * s} {hx + 2 * s},{hy - 75 * s} '
               f'C{hx + 40 * s},{hy - 76 * s} {hx + 72 * s},{hy - 54 * s} {hx + 66 * s},{hy + 8 * s} '
               f'C{hx + 58 * s},{hy - 24 * s} {hx + 34 * s},{hy - 40 * s} {hx + 4 * s},{hy - 42 * s} '
               f'C{hx - 22 * s},{hy - 36 * s} {hx - 50 * s},{hy - 26 * s} {hx - 66 * s},{hy + 8 * s} Z')
    if p.get("grey"):                       # a few grey strands swept with the fringe
        return (f'<path d="{cap}" fill="{hair}"/>' + "".join(
            f'<path d="M{hx + a * s},{hy - 70 * s} Q{hx + (a + b) / 2 * s},{hy - 58 * s} {hx + b * s},{hy - e * s}" stroke="{p["grey"]}" stroke-width="{w * s}" '
            f'fill="none" stroke-linecap="round" opacity="0.8"/>' for a, b, e, w in ((-4, -46, 30, 4), (8, 50, 32, 4.5), (18, 58, 18, 3))))
    return (f'<path d="{cap}" fill="{hair}"/>'
            f'<path d="M{hx - 40 * s},{hy - 56 * s} Q{hx - 8 * s},{hy - 70 * s} {hx + 26 * s},{hy - 62 * s}" stroke="{hl}" '
            f'stroke-width="{4.5 * s}" fill="none" stroke-linecap="round" opacity="0.7"/>')


def head(x, y, s, p, prm, *, look=0.0, tilt=0.0, blink=0.0, open_extra=0.0, gaze_y=0.0, dy=0.0, eye_look=None,
         mouth_w=1.0) -> str:
    hx, hy = x + look * 3 * s, y - 92 * s + dy
    skin = p["skin"]
    sh = _shade(skin, -0.12)
    g = [f'<g transform="rotate({tilt:.2f} {x} {y - 30 * s})">', hair_back(hx, hy, s, p)]
    g.append(f'<ellipse cx="{hx - 62 * s + look * -2 * s}" cy="{hy + 6 * s}" rx="{10 * s}" ry="{14 * s}" fill="{sh}"/>'
             f'<ellipse cx="{hx + 62 * s + look * -2 * s}" cy="{hy + 6 * s}" rx="{10 * s}" ry="{14 * s}" fill="{sh}"/>')
    g.append(f'<path d="M{hx},{hy - 66 * s} C{hx + 40 * s},{hy - 66 * s} {hx + 64 * s},{hy - 38 * s} {hx + 63 * s},{hy + 2 * s} '
             f'C{hx + 62 * s},{hy + 44 * s} {hx + 34 * s},{hy + 64 * s} {hx},{hy + 64 * s} '
             f'C{hx - 34 * s},{hy + 64 * s} {hx - 62 * s},{hy + 44 * s} {hx - 63 * s},{hy + 2 * s} '
             f'C{hx - 64 * s},{hy - 38 * s} {hx - 40 * s},{hy - 66 * s} {hx},{hy - 66 * s} Z" fill="{skin}"/>')
    if p.get("grown"):                      # form shadow: under the fringe and on the side away from the light
        d_, cid = -p.get("light", 1), f"hs{abs(hash((round(hx, 1), round(hy, 1)))) % 10 ** 8}"
        g.append(f'<clipPath id="{cid}"><ellipse cx="{hx}" cy="{hy}" rx="{62.5 * s}" ry="{64 * s}"/></clipPath><g clip-path="url(#{cid})" fill="{_shade(skin, -0.3)}">'
                 f'<path d="M{hx + d_ * 66 * s},{hy - 66 * s} H{hx + d_ * 44 * s} Q{hx + d_ * 57 * s},{hy + 6 * s} {hx + d_ * 14 * s},{hy + 66 * s} H{hx + d_ * 66 * s} Z" opacity="0.17"/>'
                 f'<path d="M{hx - 66 * s},{hy + 16 * s} C{hx - 48 * s},{hy - 18 * s} {hx - 22 * s},{hy - 27 * s} {hx + 4 * s},{hy - 32 * s} C{hx + 34 * s},{hy - 30 * s} {hx + 56 * s},{hy - 14 * s} {hx + 66 * s},{hy + 16 * s} V{hy - 70 * s} H{hx - 66 * s} Z" opacity="0.26"/></g>')
    g.append(face(hx, hy, s, p, prm, look=look, blink=blink, open_extra=open_extra, gaze_y=gaze_y, eye_look=eye_look,
                  mouth_w=mouth_w))
    g.append(hair_front(hx, hy, s, p))
    if p.get("grown"):                      # a few strand lines: darker partings and one soft light
        dk, lt = _shade(p["hair"], -0.26), _shade(p["hair"], 0.16)
        g += [f'<path d="M{hx + a * s},{hy + b * s} Q{hx + c * s},{hy + e * s} {hx + f * s},{hy + h_ * s}" stroke="{dk}" stroke-width="{2.6 * s}" fill="none" stroke-linecap="round" opacity="0.6"/>'
              for a, b, c, e, f, h_ in ((2, -72, -30, -60, -56, -20), (4, -70, -14, -56, -34, -36), (6, -72, 40, -62, 60, -18), (6, -68, 26, -56, 42, -36))]
        if p.get("hair_style") == "long":
            g += [f'<path d="M{hx + d * a * s},{hy + 6 * s} Q{hx + d * (a + 4) * s},{hy + 60 * s} {hx + d * (a - 5) * s},{hy + 116 * s}" stroke="{c}" stroke-width="{2.6 * s}" fill="none" stroke-linecap="round" opacity="{o}"/>'
                  for d in (-1, 1) for a, c, o in ((60, dk, .7), (69, lt, .55))]
    g.append("</g>")
    return "".join(g)


# ----------------------------------------------------------------------------------------------------- body
def _limb(pts, col, w) -> str:
    d = "M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in pts)
    return f'<path d="{d}" stroke="{col}" stroke-width="{w:.1f}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'


def _hand(x, y, s, skin, ang=0.0, thumb=1) -> str:
    """Mitten hand pointing along `ang` (degrees, 0 = down) with the thumb on side `thumb` (+1 / -1)."""
    sh = _shade(skin, -0.1)
    return (f'<g transform="rotate({ang:.1f} {x:.1f} {y:.1f})">'
            f'<path d="M{x - 15 * s:.1f},{y - 12 * s:.1f} C{x - 18 * s:.1f},{y + 10 * s:.1f} {x - 12 * s:.1f},{y + 22 * s:.1f} {x:.1f},{y + 22 * s:.1f} '
            f'C{x + 12 * s:.1f},{y + 22 * s:.1f} {x + 18 * s:.1f},{y + 10 * s:.1f} {x + 15 * s:.1f},{y - 12 * s:.1f} Z" fill="{skin}"/>'
            f'<ellipse cx="{x + thumb * 15 * s:.1f}" cy="{y - 2 * s:.1f}" rx="{5.5 * s}" ry="{10 * s}" fill="{skin}" '
            f'transform="rotate({-thumb * 28} {x + thumb * 15 * s:.1f} {y - 2 * s:.1f})"/>'
            f'<path d="M{x - 5 * s:.1f},{y + 8 * s:.1f} L{x - 5 * s:.1f},{y + 17 * s:.1f} M{x + 4 * s:.1f},{y + 8 * s:.1f} L{x + 4 * s:.1f},{y + 17 * s:.1f}" '
            f'stroke="{sh}" stroke-width="{2 * s}" stroke-linecap="round"/></g>')


def _taper(a, b, w0, w1, col) -> str:
    """A limb segment from a (width w0) to b (width w1): a rounded tapered shape instead of a tube."""
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    nx, ny = -math.sin(ang), math.cos(ang)
    p1 = (a[0] + nx * w0 / 2, a[1] + ny * w0 / 2)
    p2 = (b[0] + nx * w1 / 2, b[1] + ny * w1 / 2)
    p3 = (b[0] - nx * w1 / 2, b[1] - ny * w1 / 2)
    p4 = (a[0] - nx * w0 / 2, a[1] - ny * w0 / 2)
    return (f'<path d="M{p1[0]:.1f},{p1[1]:.1f} L{p2[0]:.1f},{p2[1]:.1f} L{p3[0]:.1f},{p3[1]:.1f} L{p4[0]:.1f},{p4[1]:.1f} Z" '
            f'fill="{col}"/><circle cx="{a[0]:.1f}" cy="{a[1]:.1f}" r="{w0 / 2:.1f}" fill="{col}"/>'
            f'<circle cx="{b[0]:.1f}" cy="{b[1]:.1f}" r="{w1 / 2:.1f}" fill="{col}"/>')


UPPER, FORE = 132, 124        # arm bone lengths (x s); every pose is solved with these, so arms never stretch


def solve_elbow(sx, sy, hx, hy, ex, ey, s, bones=None):
    """Two-bone IK: hand pulled within reach, elbow on the side of the hint (ex, ey). Returns (elbow, hand).
    bones = (upper, fore) in px: the pose's own (foreshortened) lengths; default the full-length arm."""
    L1, L2 = bones or (UPPER * s, FORE * s)
    dx, dy = hx - sx, hy - sy
    d = math.hypot(dx, dy) or 1e-6
    dc = max(abs(L1 - L2) + 1e-3, min(L1 + L2 - 1e-3, d))
    if dc != d:
        hx, hy = sx + dx / d * dc, sy + dy / d * dc
    a = (L1 * L1 - L2 * L2 + dc * dc) / (2 * dc)
    hgt = math.sqrt(max(0.0, L1 * L1 - a * a))
    mx, my = sx + dx / d * a, sy + dy / d * a
    c1 = (mx - dy / d * hgt, my + dx / d * hgt)
    c2 = (mx + dy / d * hgt, my - dx / d * hgt)
    e = min((c1, c2), key=lambda c: (c[0] - ex) ** 2 + (c[1] - ey) ** 2)
    return e, (hx, hy)


def _arm(sx, sy, ex, ey, hx, hy, s, sleeve, skin, wrist=0.0, bones=None) -> str:
    """Upper arm (wide at the shoulder) + forearm (narrower) + a ribbed cuff + the hand; soft creases.
    Bone lengths are fixed (IK); wrist = extra hand rotation in degrees."""
    (ex, ey), (hx, hy) = solve_elbow(sx, sy, hx, hy, ex, ey, s, bones)
    ang = math.degrees(math.atan2(hy - ey, hx - ex)) - 90 + wrist  # hand continues the forearm
    thumb = 1 if hx < sx else -1                                 # thumb toward the body's centre line
    cuff = (hx - (hx - ex) * 0.17, hy - (hy - ey) * 0.17)
    crease = _shade(sleeve, -0.14)
    return (_taper((sx, sy), (ex, ey), 50 * s, 38 * s, sleeve)
            + _taper((ex, ey), cuff, 38 * s, 33 * s, sleeve)
            + f'<path d="M{ex - 10 * s:.1f},{ey - 4 * s:.1f} q{8 * s:.1f},{6 * s:.1f} {18 * s:.1f},{2 * s:.1f}" stroke="{crease}" '
              f'stroke-width="{3 * s:.1f}" fill="none" stroke-linecap="round" opacity="0.7"/>'
            + _hand(hx, hy, s * 1.18, skin, ang, thumb)
            + f'<circle cx="{cuff[0]:.1f}" cy="{cuff[1]:.1f}" r="{18 * s:.1f}" fill="{_shade(sleeve, -0.08)}"/>'
            + f'<circle cx="{cuff[0]:.1f}" cy="{cuff[1]:.1f}" r="{12 * s:.1f}" fill="{_shade(sleeve, 0.04)}" opacity="0.6"/>')


def bubble(x, y, text, k, *, tail_to=None, size=40, maxw=760, font="Nunito") -> str:
    """Speech bubble centred at (x, y), fades + scales in/out with k (0..1); the tail points at tail_to (the
    speaker's mouth). Text wraps to maxw; Nunito 800, dark ink on warm white, soft shadow."""
    if k <= 0.01:
        return ""
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if len(trial) * size * 0.53 > maxw and cur:
            lines.append(cur)
            cur = w
        else:
            cur = trial
    lines.append(cur)
    tw = max(len(line) for line in lines) * size * 0.53
    bw, bh = tw + 2.0 * size, len(lines) * size * 1.22 + 1.1 * size
    tail = ""
    if tail_to:
        tx, ty = tail_to
        bx = max(x - bw / 2 + bh * 0.5, min(x + bw / 2 - bh * 0.5, x + (tx - x) * 0.35))
        base = y + bh / 2 - 2
        dx = tx - bx
        tip = (bx + dx * 0.4, base + min(46, (ty - base) * 0.4))
        tail = (f'<path d="M{bx - 18},{base} Q{bx - 6 + dx * 0.2},{base + 22} {tip[0]:.1f},{tip[1]:.1f} '
                f'Q{bx + 10 + dx * 0.15},{base + 16} {bx + 20},{base} Z" fill="#fffaf3"/>')
    body = (f'<g filter="url(#bsh)"><rect x="{x - bw / 2:.1f}" y="{y - bh / 2:.1f}" width="{bw:.1f}" height="{bh:.1f}" '
            f'rx="{min(bh / 2, size * 1.1):.1f}" fill="#fffaf3"/>{tail}</g>')
    ty0 = y - (len(lines) - 1) * size * 0.61 + size * 0.36
    txt = "".join(f'<text x="{x}" y="{ty0 + i * size * 1.22:.1f}" text-anchor="middle" font-family="{font}" font-weight="800" '
                  f'font-size="{size}" fill="#2a2233">{line}</text>' for i, line in enumerate(lines))
    kk = 0.85 + 0.15 * ease(k)
    return (f'<defs><filter id="bsh" x="-20%" y="-30%" width="140%" height="170%"><feDropShadow dx="0" dy="6" stdDeviation="9" '
            f'flood-color="#3a2a1e" flood-opacity="0.22"/></filter></defs>'
            f'<g opacity="{ease(k):.3f}" transform="translate({x},{y + 8 * (1 - ease(k)):.1f}) scale({kk:.3f}) translate({-x},{-y})">{body}{txt}</g>')


def torso(x, y, s, p, breath=0.0, uid="t", light=0) -> str:
    """Sweater: rounded shoulders, slight waist, ribbed hem band and crew collar, two soft folds, side shading."""
    shirt = p["shirt"]
    dark, rib = _shade(shirt, -0.16), _shade(shirt, -0.08)
    sy = y - breath * 2.5 * s                             # shoulders rise a little when breathing in
    path = (f'M{x - 104 * s},{sy + 44 * s} C{x - 108 * s},{sy + 6 * s} {x - 80 * s},{sy - 8 * s} {x - 38 * s},{sy - 8 * s} '
            f'L{x + 38 * s},{sy - 8 * s} C{x + 80 * s},{sy - 8 * s} {x + 108 * s},{sy + 6 * s} {x + 104 * s},{sy + 44 * s} '
            f'C{x + 102 * s},{y + 140 * s} {x + 86 * s},{y + 210 * s} {x + 88 * s},{y + 286 * s} '
            f'L{x + 90 * s},{y + 322 * s} Q{x},{y + 332 * s} {x - 90 * s},{y + 322 * s} L{x - 88 * s},{y + 286 * s} '
            f'C{x - 86 * s},{y + 210 * s} {x - 102 * s},{y + 140 * s} {x - 104 * s},{sy + 44 * s} Z')
    cid = f"tc{uid}"
    return (f'<clipPath id="{cid}"><path d="{path}"/></clipPath><path d="{path}" fill="{shirt}"/>'
            f'<g clip-path="url(#{cid})"><rect x="{x - 120 * s}" y="{sy - 20 * s}" width="{44 * s}" height="{380 * s}" fill="#000" opacity="0.10"/>'
            f'<ellipse cx="{x}" cy="{sy - 2 * s}" rx="{44 * s}" ry="{22 * s}" fill="#000" opacity="0.10"/>'
            f'<rect x="{x - 120 * s}" y="{y + 292 * s}" width="{240 * s}" height="{50 * s}" fill="{rib}"/>'
            + "".join(f'<line x1="{x + k * 14 * s:.1f}" y1="{y + 296 * s:.1f}" x2="{x + k * 14 * s:.1f}" y2="{y + 326 * s:.1f}" '
                      f'stroke="{dark}" stroke-width="{2 * s:.1f}" opacity="0.3"/>' for k in range(-6, 7))
            + f'<path d="M{x - 52 * s},{y + 200 * s} q{22 * s},{18 * s} {40 * s},{8 * s}" stroke="{dark}" stroke-width="{3.5 * s}" '
              f'fill="none" stroke-linecap="round" opacity="0.45"/>'
              f'<path d="M{x + 18 * s},{y + 236 * s} q{20 * s},{12 * s} {38 * s},{2 * s}" stroke="{dark}" stroke-width="{3.5 * s}" '
              f'fill="none" stroke-linecap="round" opacity="0.38"/>'
            + (f'<rect x="{x + light * 112 * s - (46 * s if light > 0 else 0)}" y="{sy - 20 * s}" width="{46 * s}" height="{380 * s}" '
               f'fill="#fff4dc" opacity="0.14"/>' if light else '')
            + (f'<path d="M{x - 32 * s},{sy - 12 * s} L{x - 40 * s},{y + 340 * s} L{x + 40 * s},{y + 340 * s} L{x + 32 * s},{sy - 12 * s} Z" fill="{p["blouse"]}"/>'
               f'<path d="M{x - 34 * s},{sy - 12 * s} Q{x - 54 * s},{y + 90 * s} {x - 42 * s},{y + 340 * s} M{x + 34 * s},{sy - 12 * s} Q{x + 54 * s},{y + 90 * s} {x + 42 * s},{y + 340 * s}" '
               f'stroke="{rib}" stroke-width="{13 * s}" fill="none"/>' + "".join(f'<circle cx="{x}" cy="{y + k * s}" r="{4.5 * s}" fill="{_shade(p["blouse"], -0.18)}"/>' for k in (70, 130, 190, 250))
               if p.get("blouse") else '') + '</g>'
            f'<rect x="{x - 17 * s}" y="{sy - 46 * s}" width="{34 * s}" height="{46 * s}" rx="{8 * s}" fill="{p["skin"]}"/>'
            f'<rect x="{x - 17 * s}" y="{sy - 46 * s}" width="{34 * s}" height="{16 * s}" fill="#000" opacity="0.10"/>'
            f'<path d="M{x - 30 * s},{sy - 8 * s} Q{x},{sy + 26 * s} {x + 30 * s},{sy - 8 * s} Z" fill="{p["skin"]}"/>'
            f'<path d="M{x - 33 * s},{sy - 8 * s} Q{x},{sy + 32 * s} {x + 33 * s},{sy - 8 * s}" stroke="{rib}" '
            f'stroke-width="{9 * s}" fill="none" stroke-linecap="round"/>')


RUN_CADENCE = 1.5


def _side(kind, d, x, y, s, t):
    """(shoulder, elbow, hand) for one arm; d = -1 screen-left arm, +1 screen-right arm."""
    S = (x + d * 92 * s, y + 34 * s)
    if kind == "table":                       # forearm resting on a table top at about y + 150 s
        return S, (x + d * 124 * s, y + 132 * s), (x + d * 58 * s, y + 140 * s)
    if kind == "chin":                        # elbow on the table, hand under the chin
        return S, (x + d * 116 * s, y + 132 * s), (x + d * 16 * s, y - 20 * s)
    if kind == "phone":                       # hand in front of the chest, holding a phone (phone drawn by the scene)
        return S, (x + d * 118 * s, y + 150 * s), (x + d * 30 * s, y + 126 * s)
    if kind == "reach":                       # arm reaching down and out (e.g. to a phone on the couch cushion)
        return S, (x + d * 150 * s, y + 150 * s), (x + d * 232 * s, y + 252 * s)
    if kind == "explain":                     # forearm up, open hand beside the chest (talking gesture)
        return S, (x + d * 134 * s, y + 136 * s), (x + d * 150 * s, y + 40 * s)
    if kind == "open":                        # palms up in front of the chest
        return S, (x + d * 132 * s, y + 138 * s), (x + d * 168 * s, y + 92 * s)
    if kind == "shrug":
        return (x + d * 92 * s, y + 22 * s), (x + d * 142 * s, y + 110 * s), (x + d * 168 * s, y + 58 * s)
    if kind == "paint":                       # arm out to the side at chest height, holding a brush up to a canvas
        return S, (x + d * 150 * s, y + 128 * s), (x + d * 236 * s, y + 52 * s)
    if kind == "run":                         # elbows bent, hands pumping in turn (pair with walk=True, cadence=RUN_CADENCE)
        a = math.sin(t * RUN_CADENCE * 2 * math.pi) * d
        return S, (x + d * 134 * s, y + (142 - 18 * a) * s), (x + d * (72 - 16 * a) * s, y + (96 - 62 * a) * s)
    if kind == "arms_up":                     # both arms high (finish line)
        a = math.sin(t * 7 + d) * 8
        return S, (x + d * 158 * s, y - 42 * s), (x + d * (150 * s + a * s), y - 172 * s)
    if kind == "ear":                         # a phone at the ear (draw the phone with held=)
        return S, (x + d * 158 * s, y + 112 * s), (x + d * 84 * s, y - 62 * s)
    if kind == "wave":
        a = math.sin(t * 7) * 12
        return S, (x + d * 160 * s, y - 20 * s), (x + d * 170 * s + a * s, y - 140 * s)
    return (x + d * 96 * s, y + 34 * s), (x + d * 112 * s, y + 170 * s), (x + d * 108 * s, y + 296 * s)   # down


def arms_for(pose: str, x, y, s, t=0.0, swing=0.0, rest="table"):
    """Pose name: table | down | open | shrug | <gesture>_l / <gesture>_r (one arm gestures, the other rests).
    Returns [(shoulder, elbow, hand) screen-left arm, (...) screen-right arm]."""
    if pose in ("table", "down", "open", "shrug", "run", "arms_up"):
        kinds = (pose, pose)
    elif pose.endswith(("_l", "_r")):
        g = pose[:-2]
        kinds = (g, rest) if pose.endswith("_l") else (rest, g)
    elif pose == "wave":
        kinds = ("down", "wave")
    elif pose == "chin":
        kinds = (rest, "chin")
    elif pose == "phone":                     # both hands hold a phone in front of the chest
        kinds = ("phone", "phone")
    else:
        kinds = ("down", "down")
    out = []
    for d, k in zip((-1, 1), kinds):
        sh, el, ha = _side(k, d, x, y, s, t)
        if k == "down" and swing:
            sw = swing * d * 36 * s
            el, ha = (el[0] - sw * 0.5, el[1]), (ha[0] - sw, ha[1])
        out.append((sh, el, ha))
    return out


def _mix_pts(A, B, k):
    return [tuple((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k) for a, b in zip(pa, pb)) for pa, pb in zip(A, B)]


def pose_points(t, pose, x, y, s, swing=0.0, rest="table", blend=0.55):
    """Arm points for a pose or a keyframed pose list [(time, pose), ...]; changes ease over `blend` s (arcing
    slightly upward in the middle of the move, like a real arm)."""
    if not isinstance(pose, (list, tuple)):
        return arms_for(pose, x, y, s, t, swing, rest)
    cur = arms_for(pose[0][1], x, y, s, t, swing, rest)
    for k_t, name in pose[1:]:
        if t < k_t:
            break
        nxt = arms_for(name, x, y, s, t, swing, rest)
        if t < k_t + blend:
            u = ease_io((t - k_t) / blend)
            m = _mix_pts(cur, nxt, u)
            lift = math.sin(math.pi * u) * 14 * s           # arc instead of a straight slide
            cur = [(sh, (el[0], el[1] - lift * 0.5), (ha[0], ha[1] - lift)) for sh, el, ha in m]
        else:
            cur = nxt
    return cur


def _shoe(fx, fy, s, d, shoes) -> str:
    """Shoe seen from the front-ish: rounded toe, a lighter sole line and a lace highlight."""
    return (f'<path d="M{fx - 40 * s + d * 6 * s:.1f},{fy + 22 * s:.1f} C{fx - 44 * s + d * 6 * s:.1f},{fy - 2 * s:.1f} '
            f'{fx - 20 * s:.1f},{fy - 6 * s:.1f} {fx + d * 6 * s:.1f},{fy - 6 * s:.1f} '
            f'C{fx + 26 * s + d * 8 * s:.1f},{fy - 6 * s:.1f} {fx + 46 * s + d * 8 * s:.1f},{fy + 6 * s:.1f} {fx + 44 * s + d * 8 * s:.1f},{fy + 22 * s:.1f} Z" '
            f'fill="{shoes}"/>'
            f'<rect x="{fx - 40 * s + d * 6 * s:.1f}" y="{fy + 19 * s:.1f}" width="{84 * s:.1f}" height="{7 * s:.1f}" rx="{3.5 * s:.1f}" '
            f'fill="#f3e9dc" opacity="0.85"/>'
            f'<ellipse cx="{fx + d * 4 * s:.1f}" cy="{fy + 2 * s:.1f}" rx="{14 * s:.1f}" ry="{4 * s:.1f}" fill="#ffffff" opacity="0.16"/>')


def legs(x, y, s, p, phase=None) -> str:
    """Hips block + tapered legs from the hips (y + 300 s) to the feet (y + 760 s); phase = walk cycle angle, None
    (standing) or "sit" (seated, front view). Knee crease, trouser hem, shoes with a sole."""
    pants, shoes = p.get("pants", "#3b4a63"), p.get("shoes", "#2a2420")
    crease = _shade(pants, -0.2)
    out = [f'<path d="M{x - 88 * s},{y + 300 * s} L{x + 88 * s},{y + 300 * s} L{x + 82 * s},{y + 372 * s} '
           f'Q{x},{y + 392 * s} {x - 82 * s},{y + 372 * s} Z" fill="{pants}"/>']
    for d in (-1, 1):
        hipx, hipy = x + d * 46 * s, y + 318 * s
        col = pants if d > 0 else _shade(pants, -0.12)
        if phase == "sit":                                            # seated, seen from the front: thighs toward us, short shins
            kx = hipx + d * 18 * s
            out.append(f'<rect x="{min(hipx, kx) - 38 * s:.1f}" y="{hipy - 26 * s:.1f}" width="{abs(kx - hipx) + 76 * s:.1f}" '
                       f'height="{104 * s:.1f}" rx="{36 * s:.1f}" fill="{col}"/>'
                       f'<ellipse cx="{kx:.1f}" cy="{hipy + 50 * s:.1f}" rx="{30 * s:.1f}" ry="{14 * s:.1f}" fill="#ffffff" opacity="0.10"/>')
            knee, foot = (kx, hipy + 54 * s), (kx + d * 6 * s, y + 520 * s)
            out.append(_taper(knee, (foot[0], foot[1] - 20 * s), 60 * s, 50 * s, _shade(col, -0.05)))
            out.append(_shoe(foot[0], foot[1] - 6 * s, s, d, shoes))
            continue
        if isinstance(phase, tuple):                                  # ("run", angle): running toward the viewer, knees lift in turn
            a = max(0.0, math.sin(phase[1] + (0 if d < 0 else math.pi)))
            knee = (hipx + d * 8 * s, y + (530 - 95 * a) * s)
            foot = (hipx + d * (8 - 14 * a) * s, y + (732 - 170 * a) * s)
            col = _shade(col, 0.06 * a)
        elif phase is None:
            knee, foot = (hipx + d * 6 * s, y + 530 * s), (hipx + d * 12 * s, y + 732 * s)
        else:
            a = math.sin(phase + (0 if d < 0 else math.pi))           # -1..1, forward when > 0
            thigh = math.radians(24 * a)
            bend = math.radians(max(0.0, 34 * math.sin(phase + (0 if d < 0 else math.pi) + 1.2)))
            knee = (hipx + math.sin(thigh) * 215 * s, hipy + math.cos(thigh) * 215 * s)
            foot = (knee[0] + math.sin(thigh - bend) * 205 * s, knee[1] + math.cos(thigh - bend) * 205 * s)
        out.append(_taper((hipx, hipy), knee, 76 * s, 58 * s, col))
        out.append(_taper(knee, foot, 58 * s, 54 * s, col))
        out.append(f'<path d="M{knee[0] - 12 * s:.1f},{knee[1] - 4 * s:.1f} q{12 * s:.1f},{8 * s:.1f} {24 * s:.1f},{0:.1f}" stroke="{crease}" '
                   f'stroke-width="{3 * s:.1f}" fill="none" stroke-linecap="round" opacity="0.6"/>')
        out.append(f'<rect x="{foot[0] - 30 * s:.1f}" y="{foot[1] - 10 * s:.1f}" width="{60 * s:.1f}" height="{12 * s:.1f}" '
                   f'rx="{5 * s:.1f}" fill="{crease}" opacity="0.55"/>')
        out.append(_shoe(foot[0], foot[1] + 4 * s, s, d, shoes))
    return "".join(out)


# ----------------------------------------------------------------------------------------------------- public API
def character(p, x, y, s, t, *, expr="calm", talk=None, words=None, look=0.0, tilt=0.0, pose="down",
              full=False, walk=False, cadence=1.7, breathe=True, seed=None, shadow=True, lean=0.0, gaze_y=0.0,
              head_dy=0.0, light=0, gesture=0.0, rest="table", sit=False, held=None) -> str:
    """One character at time t. expr / look / tilt / pose / lean / gaze_y / head_dy may be keyframe lists
    [(time, value), ...]; every change is eased. full=True draws legs (feet at y + 760 s); walk=True animates a walk
    cycle (move x yourself). lean = degrees the upper body tips (+ = toward screen-right) around the hips.
    held = fn([(hand_x, hand_y), ...], s) -> SVG drawn under the raised hand(s), e.g. a phone at the ear.
    gesture = 0..1 how much the raised hand moves with the speech rhythm. light = +1 window on the right, -1 left."""
    seed = seed or f'{p.get("shirt")}{p.get("hair")}'
    prm = expr_at(t, expr)
    lk = keyed(t, look, 0.55)                      # the head turns a little later and slower ...
    lk_eye = keyed(t, look, 0.2)                   # ... than the eyes, which lead
    tl, ln_ = keyed(t, tilt, 0.5), keyed(t, lean, 0.8)
    gy, hdy = keyed(t, gaze_y, 0.3), keyed(t, head_dy, 0.4)
    br = math.sin(t * 2 * math.pi / 3.8 + len(seed)) if breathe else 0.0
    ph = t * cadence * 2 * math.pi if walk else None
    bobv = -abs(math.cos(ph)) * 7 * s if walk else 0.0
    sway = (math.sin(ph) * 1.5) if walk else noise(t, seed + "tilt", 0.18) * 1.6      # slow, irregular head drift
    mo, mw = mouth_shape(t, talk, words, seed)
    # slow speech envelope (for nods, shoulder lift and hand beats): average mouth opening over the last ~0.3 s
    env = sum(mouth_open(t - k * 0.06, talk, words, seed) for k in range(6)) / 6 if talk else 0.0
    env_lag = sum(mouth_open(t - 0.08 - k * 0.06, talk, words, seed) for k in range(6)) / 6 if talk else 0.0
    idle = 0.0 if walk else 1.0
    ln_ = ln_ + idle * noise(t, seed + "lean", 0.11) * 0.9                             # weight shift
    bx = idle * noise(t, seed + "shift", 0.09) * 3.5 * s                               # upper body drifts a few px
    sx_lift = env * 3.0 * s                                                            # shoulders rise when speaking
    out = [f'<g transform="translate(0,{bobv:.2f})">']
    if shadow and (full or sit):
        gy_ = y + (534 if sit else 770) * s - bobv
        out.append(f'<ellipse cx="{x}" cy="{gy_}" rx="{150 * s}" ry="{22 * s}" fill="#3a2a1e" opacity="0.16"/>')
    if full or sit:
        out.append(legs(x, y, s, p, "sit" if sit else ("run", ph) if pose == "run" and walk else ph))
    out.append(f'<g transform="rotate({ln_:.3f} {x} {y + 300 * s}) translate({bx:.2f},0)">')
    out.append(torso(x, y, s, p, br, uid=f"{abs(hash(seed)) % 10 ** 6}{int(x)}", light=light))
    sleeve, skin = _shade(p["shirt"], -0.06), p["skin"]
    swing = math.sin(ph) if walk else 0.0
    ys = y - br * 2.5 * s - sx_lift
    pts = pose_points(t, pose, x, ys, s, swing, rest)
    # bone lengths come from the pose itself (an arm on a table is foreshortened); gestures, beats and fidgets below
    # only move the hand, and IK keeps these lengths, so the arm never stretches or shrinks
    bones = [(math.dist(sh, el), math.dist(el, ha)) for sh, el, ha in pts]
    prev = pose_points(t - 0.07, pose, x, ys, s, swing, rest)         # follow-through: the hand trails the arm
    pts = [(sh, el, (ha[0] * 0.65 + pha[0] * 0.35, ha[1] * 0.65 + pha[1] * 0.35)) for (sh, el, ha), (_, _, pha) in zip(pts, prev)]
    wr = [0.0, 0.0]
    for i, (sh, el, ha) in enumerate(pts):
        raised = ha[1] < y + 100 * s
        fid = noise(t, f"{seed}hand{i}", 0.21)                         # resting hands never freeze completely
        if raised and gesture and talk:
            beat = env_lag * gesture
            pts[i] = (sh, el, (ha[0] + (-1 if i == 0 else 1) * beat * 8 * s, ha[1] - beat * 20 * s))
            wr[i] = (-1 if i == 0 else 1) * (beat * 22 + fid * 5)
        else:
            pts[i] = (sh, el, (ha[0] + fid * 2.2 * s, ha[1] + noise(t, f"{seed}handy{i}", 0.17) * 1.6 * s))
            wr[i] = fid * 4
    front = [i for i, a in enumerate(pts) if a[2][1] < y + 4 * s]
    for i, (sh, el, ha) in enumerate(pts):
        if i not in front:
            out.append(_arm(*sh, *el, *ha, s, sleeve, skin, wr[i], bones[i]))
    blink = max(blink_amount(t, seed), expr_change_blink(t, expr))
    turn = abs(lk_eye - lk)
    blink = max(blink, min(0.6, max(0.0, turn - 0.45) * 1.5))         # eyelids dip on a big head turn
    sc_x, sc_y = saccade(t, seed)
    nod = env * 3.0 * s + idle * noise(t, seed + "nod", 0.13) * 1.4 * s
    out.append(head(x, y - br * 1.5 * s - sx_lift * 0.6, s * HEAD_K, p, prm, look=lk, tilt=tl + sway, blink=blink,
                    open_extra=mo * 0.8, gaze_y=gy + sc_y, dy=hdy * s + nod, eye_look=lk_eye + sc_x, mouth_w=mw))
    if held:
        out.append(held([a[2] for a in pts], s))
    for i in front:
        out.append(_arm(*pts[i][0], *pts[i][1], *pts[i][2], s, sleeve, skin, wr[i], bones[i]))
    out.append("</g></g>")
    return "".join(out)
