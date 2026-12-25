"""Long test video "Psychology of People Who Overthink" (psychology-of-overthinking): animated scenes on the narration clock.

Owner 2026-12-24: script v004 approved ("اوکی همین خوبه"), narration approved ("اوکی"), "آره ادامه بده" to the animation
(stills first, full render after the OK). Look: WARM CINEMATIC MODERN + rig v4 (modules/character.py) in the channel
cast colours, every frame through modules/style.brand(). Same helpers as video 10 (stories/time_speeds_up_anim.py).
Running symbols: the memory bubble that darkens, Jess's half-second pause (red -> gold), the half-finished sailboat
puzzle on Lena's nightstand.

Run:  python -m stories.overthinking_anim stills [scene ...]   -> contact sheet of poster frames
      python -m stories.overthinking_anim render [scene ...]   -> <scene>.anim.mp4 next to illustrations/anim/<scene>.png
      python -m stories.overthinking_anim directives           -> script_v005 = v004 text + image directives
"""
from __future__ import annotations

import json
import math
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.character import character as _rig  # noqa: E402
from modules.illustration_kit import render_svg  # noqa: E402
from modules.style import CAST, brand  # noqa: E402
from modules.svg_anim import pop, ramp, render_animation, scaled  # noqa: E402
from stories.positive_thinking_anim import RED, YELLOW, anton, cam, digital, doc, pill, push, speech  # noqa: E402
from stories.why_we_stay_up_late import INK, clip_below, desk, laptop, mug, office, text  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PRJ = ROOT / "data" / "projects" / "psychology-of-overthinking"
DST = PRJ / "visuals" / "illustrations" / "anim"
W, H = 1920, 1080
_M = json.loads((PRJ / "audio" / "manifest.json").read_text())
WORDS, END = _M["words"], _M["duration"]
NIGHT = "#161a22"
GOLD = "#ffcf5c"
LAV = CAST["lena"]["shirt"]
CORAL = CAST["jess"]["shirt"]
SEA = "#4f8fb0"


# ----------------------------------------------------------------------------------- narration clock
def _norm(w: str) -> str:
    return "".join(c for c in w.lower() if c.isalnum())


def span(phrase: str, after: float = 0.0) -> tuple[float, float]:
    target = [_norm(w) for w in phrase.split() if _norm(w)]
    ws = [w for w in WORDS if w["start"] >= after - 0.05]
    seq = [_norm(w["text"]) for w in ws]
    for i in range(len(seq) - len(target) + 1):
        if seq[i:i + len(target)] == target:
            return ws[i]["start"], ws[i + len(target) - 1]["end"]
    raise KeyError(phrase)


def at(phrase: str, after: float = 0.0) -> float:
    return span(phrase, after)[0]


def talk(first: str, last: str, after: float = 0.0, pad: float = 0.3) -> tuple[float, float]:
    a = at(first, after)
    return a, span(last, a)[1] + pad


# ----------------------------------------------------------------------------------- characters
def person(who, x, y, s, t, expr="calm", talk_=None, look=0.0, pose="down", clip=None, cid="c", seed="", **kw) -> str:
    g = _rig(CAST[who], x, y, s, t, expr=expr, talk=talk_, words=WORDS, look=look, pose=pose, rest="down",
             gesture=0.5 if talk_ else 0.0, seed=f"{who}{seed}", light=1, **kw)
    return clip_below(g, clip, cid) if clip else g


def lena(x, y, s, t, expr="worried", **kw) -> str:
    return person("lena", x, y, s, t, expr, **kw)


# ----------------------------------------------------------------------------------- environments
def bedroom(t, lamp=0.0) -> str:
    """Night bedroom: window with moon, bed (top y=700), nightstand at x 1430-1680 with the sailboat puzzle."""
    out = [f'<rect width="1920" height="1080" fill="{NIGHT}"/>',
           '<rect x="1380" y="140" width="340" height="360" rx="8" fill="#1b2638" stroke="#2c2a33" stroke-width="16"/>'
           '<line x1="1550" y1="140" x2="1550" y2="500" stroke="#2c2a33" stroke-width="12"/>'
           '<circle cx="1640" cy="230" r="30" fill="#f4ead8" opacity="0.8"/><circle cx="1654" cy="220" r="27" fill="#1b2638"/>',
           '<rect x="360" y="420" width="1000" height="300" rx="40" fill="#2d2f3b"/>',
           '<rect x="1430" y="700" width="250" height="250" rx="14" fill="#2a2520"/>',
           '<rect x="1450" y="760" width="210" height="10" rx="5" fill="#3a332c"/>']
    if lamp:
        out.append(f'<circle cx="1640" cy="600" r="{420 + 8 * math.sin(t * 1.5)}" fill="#ffcf8a" opacity="{0.10 * lamp}"/>'
                   f'<path d="M1600,560 L1680,560 L1700,630 L1580,630 Z" fill="#e9c27a" opacity="{0.4 + 0.6 * lamp}"/>'
                   '<rect x="1634" y="630" width="12" height="60" fill="#6b5240"/><rect x="1605" y="688" width="70" height="12" rx="6" fill="#6b5240"/>')
    return "".join(out)


def blanket(y=770) -> str:
    return (f'<path d="M320,{y} Q860,{y - 60} 1400,{y} L1400,960 L320,960 Z" fill="#4b4f72"/>'
            f'<path d="M320,{y} Q860,{y - 60} 1400,{y}" stroke="#5d6188" stroke-width="14" fill="none"/>'
            '<rect x="320" y="940" width="1080" height="140" fill="#22242f"/>')


def pillow() -> str:
    return '<rect x="560" y="470" width="600" height="190" rx="70" fill="#d9d3e6" opacity="0.35"/>'


def lena_in_bed(t, expr="worried", x=860, look=-0.3, gaze_y=-0.5, **kw) -> str:
    return pillow() + lena(x, 640, 1.0, t, expr, look=look, gaze_y=gaze_y, clip=790, cid="bed", **kw) + blanket()


def puzzle(x, y, s, frac=0.5, glow=0.0, t=0.0) -> str:
    """Sailboat jigsaw on a board (centre x, y); frac = share of the 12 pieces in place."""
    w, h = 300 * s, 210 * s
    x0, y0 = x - w / 2, y - h / 2
    cid = f"pz{int(x)}{int(y)}{int(s * 100)}"
    pic = (f'<rect x="{x0}" y="{y0}" width="{w}" height="{h * 0.55}" fill="#bfdbe8"/>'
           f'<circle cx="{x0 + w * 0.8}" cy="{y0 + h * 0.18}" r="{h * 0.09}" fill="#f6d28b"/>'
           f'<rect x="{x0}" y="{y0 + h * 0.55}" width="{w}" height="{h * 0.45}" fill="{SEA}"/>'
           f'<path d="M{x0 + w * 0.32},{y0 + h * 0.62} L{x0 + w * 0.68},{y0 + h * 0.62} L{x0 + w * 0.6},{y0 + h * 0.74} L{x0 + w * 0.4},{y0 + h * 0.74} Z" fill="#8a5a3c"/>'
           f'<path d="M{x0 + w * 0.5},{y0 + h * 0.14} L{x0 + w * 0.5},{y0 + h * 0.6} L{x0 + w * 0.3},{y0 + h * 0.6} Z" fill="#ffffff"/>'
           f'<path d="M{x0 + w * 0.52},{y0 + h * 0.22} L{x0 + w * 0.52},{y0 + h * 0.6} L{x0 + w * 0.66},{y0 + h * 0.6} Z" fill="#f2e6d8"/>'
           f'<path d="M{x0},{y0 + h * 0.8} q{w * 0.12},-{h * 0.05} {w * 0.25},0 t{w * 0.25},0 t{w * 0.25},0 t{w * 0.25},0" stroke="#7fb3cc" stroke-width="{4 * s}" fill="none"/>')
    n = round(12 * max(0.0, min(1.0, frac)))
    order = [0, 4, 8, 1, 5, 9, 2, 6, 10, 3, 7, 11]
    rects = "".join(f'<rect x="{x0 + (k % 4) * w / 4}" y="{y0 + (k // 4) * h / 3}" width="{w / 4 + 0.5}" height="{h / 3 + 0.5}"/>'
                    for k in order[:n])
    grid = "".join(f'<line x1="{x0 + i * w / 4}" y1="{y0}" x2="{x0 + i * w / 4}" y2="{y0 + h}" stroke="#00000022" stroke-width="{2 * s}"/>' for i in range(1, 4))
    grid += "".join(f'<line x1="{x0}" y1="{y0 + j * h / 3}" x2="{x0 + w}" y2="{y0 + j * h / 3}" stroke="#00000022" stroke-width="{2 * s}"/>' for j in range(1, 3))
    gl = f'<circle cx="{x}" cy="{y}" r="{260 * s}" fill="{GOLD}" opacity="{0.18 * glow * (1 + 0.3 * math.sin(t * 3))}"/>' if glow else ""
    return (gl + f'<rect x="{x0 - 16 * s}" y="{y0 - 16 * s}" width="{w + 32 * s}" height="{h + 32 * s}" rx="{10 * s}" fill="#c9a27e"/>'
            f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="#e9dccb"/>'
            f'<defs><clipPath id="{cid}">{rects}</clipPath></defs><g clip-path="url(#{cid})">{pic}</g>{grid}')


def piece(x, y, s, col=SEA) -> str:
    r = 18 * s
    return (f'<path d="M{x - 30 * s},{y - 22 * s} h{22 * s} a{r * 0.6},{r * 0.6} 0 1 1 {16 * s},0 h{22 * s} v{44 * s} h-{60 * s} Z" '
            f'fill="{col}" stroke="#2a2f3a" stroke-width="{3 * s}"/>')


def restaurant() -> str:
    out = ['<rect width="1920" height="1080" fill="#5a3b34"/>', '<rect width="1920" height="560" fill="#7a4d40"/>',
           '<rect x="1320" y="120" width="440" height="340" rx="8" fill="#1f2a3e" stroke="#4a3128" stroke-width="16"/>',
           '<rect y="860" width="1920" height="220" fill="#3e2a25"/>']
    for k in range(14):  # string lights
        x = 60 + k * 140
        y = 90 + 26 * math.sin(k * 0.9)
        out.append(f'<circle cx="{x}" cy="{y}" r="11" fill="#ffd58a"/><circle cx="{x}" cy="{y}" r="34" fill="#ffd58a" opacity="0.15"/>')
    out.append('<path d="M0,90 ' + " ".join(f"L{60 + k * 140},{90 + 26 * math.sin(k * 0.9)}" for k in range(14)) + '" stroke="#2a1d19" stroke-width="3" fill="none"/>')
    return "".join(out)


def cake(x, y, s=1.0, t=0.0) -> str:
    fl = "".join(f'<ellipse cx="{x + dx * s}" cy="{y - 92 * s + 2 * math.sin(t * 9 + dx)}" rx="{6 * s}" ry="{11 * s}" fill="#ffcf5c"/>'
                 f'<rect x="{x + dx * s - 3 * s}" y="{y - 82 * s}" width="{6 * s}" height="{26 * s}" fill="#f6f1ea"/>' for dx in (-30, 0, 30))
    return (f'<rect x="{x - 80 * s}" y="{y - 58 * s}" width="{160 * s}" height="{58 * s}" rx="{10 * s}" fill="#f2d9e0"/>'
            f'<rect x="{x - 80 * s}" y="{y - 58 * s}" width="{160 * s}" height="{16 * s}" rx="{8 * s}" fill="#e9a0b4"/>' + fl)


def glass(x, y, s=1.0) -> str:
    return (f'<path d="M{x - 16 * s},{y - 70 * s} L{x + 16 * s},{y - 70 * s} L{x + 10 * s},{y - 36 * s} L{x - 10 * s},{y - 36 * s} Z" fill="#c9736b" opacity="0.85"/>'
            f'<rect x="{x - 3 * s}" y="{y - 36 * s}" width="{6 * s}" height="{30 * s}" fill="#e8eef2"/>'
            f'<rect x="{x - 16 * s}" y="{y - 8 * s}" width="{32 * s}" height="{8 * s}" rx="{4 * s}" fill="#e8eef2"/>')


def dinner(t, quiet=0.0, freeze=False, lena_talk=None, jess_talk=None, jess_expr="happy", lena_expr="happy") -> str:
    """The birthday dinner: Jess stands raising a glass (left), Lena seated (right), two friends."""
    body = [restaurant(),
            person("stranger", 420, 600, 0.85, t, "happy", seed="f1", clip=812, cid="f1"),
            person("nora", 1500, 600, 0.85, t, "laugh" if not quiet else "calm", seed="f2", clip=812, cid="f2"),
            person("jess", 780, 470, 1.0, t, "calm" if quiet > 0.5 else jess_expr, talk_=jess_talk, look=0.6, pose="wave_l" if not quiet else "down", seed="j"),
            lena(1150, 600, 0.9, t, lena_expr, talk_=lena_talk, look=-0.8, clip=812, cid="dl"),
            '<rect x="260" y="800" width="1400" height="36" rx="14" fill="#8a6d58"/><rect x="300" y="836" width="1320" height="80" fill="#6b5240"/>',
            cake(960, 800, 1.0, t), glass(640, 800), glass(1230, 800), glass(1420, 800), glass(500, 800)]
    if freeze:
        body.append('<rect x="14" y="14" width="1892" height="1052" rx="20" fill="none" stroke="#e0552b" stroke-width="18" opacity="0.9"/>'
                    '<rect width="1920" height="1080" fill="#000" opacity="0.18"/>')
    return "".join(body)


def memory(t, dark=0.0, pause=0.0, gold=0.0) -> str:
    """Mini dinner inside a memory bubble (drawn at full size; callers scale it). dark 0..1 greys it out."""
    jess_ex = "worried" if dark > 0.6 else ("calm" if pause else "happy")
    body = dinner(t, quiet=pause, jess_expr=jess_ex)
    if dark:
        body += f'<rect width="1920" height="1080" fill="#2a2d38" opacity="{0.55 * dark}"/>'
    if pause:
        col = RED if not gold else GOLD
        body += f'<rect x="560" y="120" width="440" height="680" rx="40" fill="none" stroke="{col}" stroke-width="{18 + 10 * pause}" opacity="0.95"/>'
    return body


def bubble(cx, cy, w, h, t, k=1.0, dark=0.0, pause=0.0, gold=0.0, inner=None, tail=None, rewind=0.0) -> str:
    """Cloud-shaped memory bubble with a scaled scene inside; tail: (x, y) of the small circles' end."""
    if k <= 0.01:
        return ""
    cid = f"bb{int(cx)}{int(cy)}{int(w)}"
    lumps = [(cx + w * dx, cy + h * dy, r) for dx, dy, r in
             [(-0.42, 0.05, 0.32), (-0.2, -0.3, 0.36), (0.12, -0.34, 0.38), (0.4, -0.08, 0.34), (0.3, 0.28, 0.32),
              (-0.05, 0.32, 0.36), (-0.35, 0.3, 0.28)]]
    cloud = f'<ellipse cx="{cx}" cy="{cy}" rx="{w * 0.48}" ry="{h * 0.42}"/>' + "".join(
        f'<circle cx="{x}" cy="{y}" r="{r * min(w, h)}"/>' for x, y, r in lumps)
    sc = min(w * 0.9 / 1920, h * 0.9 / 1080) * 1.25
    inner_svg = inner if inner is not None else memory(t, dark, pause, gold)
    content = f'<g transform="translate({cx},{cy}) scale({sc}) translate({-960},{-560})">{inner_svg}</g>'
    out = [f'<defs><clipPath id="{cid}">{cloud}</clipPath></defs>',
           f'<g fill="#f3eefb" filter="url(#soft)">{cloud}</g>',
           f'<g clip-path="url(#{cid})">{content}</g>']
    if rewind:
        a = (t * 4) % (2 * math.pi)
        out.append(f'<g transform="rotate({-math.degrees(a)} {cx} {cy})" opacity="{rewind}">'
                   f'<path d="M{cx + w * 0.36},{cy} A{w * 0.36},{h * 0.34} 0 1 1 {cx + w * 0.3},{cy - h * 0.2}" stroke="#ffffff" stroke-width="10" fill="none"/>'
                   f'<path d="M{cx + w * 0.3 - 20},{cy - h * 0.2 - 18} l34,6 l-10,32 Z" fill="#ffffff"/></g>')
    if tail:
        tx, ty = tail
        for i, f in enumerate((0.25, 0.55, 0.8)):
            out.append(f'<circle cx="{cx + (tx - cx) * f}" cy="{cy + h * 0.4 + (ty - cy - h * 0.4) * f}" r="{22 - i * 6}" fill="#f3eefb"/>')
    return scaled("".join(out), cx, cy, k)


def lab(t) -> str:
    return ('<rect width="1920" height="1080" fill="#e6ebef"/><rect y="840" width="1920" height="240" fill="#c9d1d8"/>'
            '<rect x="140" y="140" width="380" height="300" rx="8" fill="#cfe0ea" stroke="#9aa8b4" stroke-width="10"/>'
            '<line x1="330" y1="140" x2="330" y2="440" stroke="#9aa8b4" stroke-width="8"/>'
            '<rect x="1500" y="150" width="300" height="200" rx="10" fill="#f6f1ea" stroke="#9aa8b4" stroke-width="6"/>'
            '<circle cx="1650" cy="250" r="60" fill="none" stroke="#9aa8b4" stroke-width="6"/>'
            f'<line x1="1650" y1="250" x2="{1650 + 40 * math.cos(t)}" y2="{250 + 40 * math.sin(t)}" stroke="#5b6670" stroke-width="6"/>')


def student(x, t, expr="calm", who="stranger", seed="s") -> str:
    return (person(who, x, 600, 0.95, t, expr, seed=seed, clip=812, cid=f"st{seed}")
            + desk(x - 300, 812, 600))


def card(x, y, s, label, k=1.0, rot=0.0, col="#fffaf0", tcol=INK, size=34, w=None) -> str:
    if k <= 0.01:
        return ""
    lines = label.split("|")
    w = w or max(len(ln) for ln in lines) * size * 0.56 + 70
    h = len(lines) * size * 1.25 + 50
    body = (f'<g transform="rotate({rot} {x} {y})" filter="url(#soft)"><rect x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}" rx="14" fill="{col}"/>'
            + "".join(text(x, y - h / 2 + 50 + i * size * 1.25 + size * 0.2, ln, size, tcol, weight=900) for i, ln in enumerate(lines)) + "</g>")
    return scaled(body, x, y, k * s)


def phone_big(x, y, s, msgs, k=1.0, typing=0.0, dots=0.0, sent=False, cross=()) -> str:
    """Big phone screen. msgs: list of (text, side) with side 'me' or 'her'; cross: indexes struck through."""
    if k <= 0.01:
        return ""
    w, h = 560 * s, 900 * s
    out = [f'<rect x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}" rx="{60 * s}" fill="#14161a"/>',
           f'<rect x="{x - w / 2 + 22 * s}" y="{y - h / 2 + 22 * s}" width="{w - 44 * s}" height="{h - 44 * s}" rx="{44 * s}" fill="#f4f6f8"/>',
           f'<rect x="{x - w / 2 + 22 * s}" y="{y - h / 2 + 22 * s}" width="{w - 44 * s}" height="{110 * s}" rx="{44 * s}" fill="#e3e8ee"/>',
           f'<circle cx="{x - w / 2 + 90 * s}" cy="{y - h / 2 + 78 * s}" r="{30 * s}" fill="{CORAL}"/>',
           text(x - w / 2 + 140 * s, y - h / 2 + 90 * s, "Jess", 34 * s, INK, anchor="start", weight=900)]
    yy = y - h / 2 + 190 * s
    for i, (m, side) in enumerate(msgs):
        lines = _wrap(m, 20) or [" "]
        bw = max(len(ln) for ln in lines) * 17 * s + 50 * s
        bh = len(lines) * 40 * s + 30 * s
        bx = x + w / 2 - 50 * s - bw if side == "me" else x - w / 2 + 50 * s
        col = LAV if side == "me" else CORAL
        out.append(f'<rect x="{bx}" y="{yy}" width="{bw}" height="{bh}" rx="{26 * s}" fill="{col}"/>')
        for j, ln in enumerate(lines):
            out.append(text(bx + 25 * s, yy + 44 * s + j * 40 * s, ln, 30 * s, "#ffffff", anchor="start", weight=800))
        if i in cross:
            out.append(f'<line x1="{bx - 10 * s}" y1="{yy + bh / 2}" x2="{bx + bw + 10 * s}" y2="{yy + bh / 2}" stroke="{RED}" stroke-width="{8 * s}"/>')
        yy += bh + 26 * s
    if dots:
        bx = x - w / 2 + 50 * s
        out.append(f'<rect x="{bx}" y="{yy}" width="{130 * s}" height="{64 * s}" rx="{30 * s}" fill="#d5dbe2"/>')
        for d in range(3):
            o = 0.4 + 0.6 * (0.5 + 0.5 * math.sin(dots * 8 - d))
            out.append(f'<circle cx="{bx + 35 * s + d * 30 * s}" cy="{yy + 32 * s}" r="{9 * s}" fill="#6b7580" opacity="{o}"/>')
    if typing:
        out.append(f'<rect x="{x - w / 2 + 40 * s}" y="{y + h / 2 - 120 * s}" width="{w - 80 * s}" height="{70 * s}" rx="{35 * s}" fill="#ffffff" stroke="#c9d1d8" stroke-width="{3 * s}"/>'
                   f'<rect x="{x - w / 2 + 70 * s + 300 * s * typing}" y="{y + h / 2 - 105 * s}" width="{4 * s}" height="{40 * s}" fill="{INK}"/>')
    if sent:
        out.append(text(x + w / 2 - 60 * s, yy - 4 * s, "Sent", 24 * s, "#6b7580", anchor="end", weight=800))
    return scaled("".join(out), x, y, k)


def _wrap(s: str, n: int) -> list[str]:
    words, lines, cur = s.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > n and cur:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    return lines + [cur] if cur else lines


def cap(t, phrase, label, x=960, y=150, size=64, col=YELLOW, after=0.0) -> str:
    """Pop-in Anton label at the narration time of `phrase` (top area, out of the caption band)."""
    try:
        a = at(phrase, after)
    except KeyError:
        return ""
    return scaled(anton(x, y, label, size, col, INK, 12), x, y - size / 3, pop(t, a, 0.35))


def clock(x, y, label, s=0.8) -> str:
    return digital(x, y, s, label)


# ----------------------------------------------------------------------------------- scenes
def s_hook(t):
    body = [bedroom(t), puzzle(1555, 650, 0.6, 0.5), lena_in_bed(t, "worried", look=-0.5, gaze_y=-0.8),
            bubble(560, 330, 560, 330, t, k=pop(t, 0.3, 0.6), tail=(760, 470)), clock(1555, 820, "1:14", 0.6)]
    return doc(cam("".join(body), push(t, 0, 9, 1.0, 1.05), cx=760, cy=500))


def s_rewind(t):
    a = at("She's sure")
    body = [bedroom(t), puzzle(1555, 650, 0.6, 0.5, glow=0.4, t=t), lena_in_bed(t, "thinking", look=-0.5, gaze_y=-0.8),
            bubble(560, 330, 560, 330, t, rewind=ramp(t, a, a + 0.6), tail=(760, 470)), clock(1555, 820, "1:14", 0.6)]
    return doc(cam("".join(body), push(t, a, a + 8, 1.05, 1.1), cx=900, cy=520))


def s_dinner(t):
    jt = talk("I quit my job", "design studio")
    body = [dinner(t, jess_talk=jt, lena_expr="happy")]
    body.append(speech(780, 170, "I QUIT MY JOB!", pop(t, jt[0], 0.3), size=48))
    return doc(cam("".join(body), push(t, at("Here's what happened"), jt[1] + 3, 1.0, 1.05), cx=900))


def s_comment(t):
    lt = talk("Wow", "big risk")
    jt = talk("Thanks", "Mom", after=lt[1])
    q = at("for half a second")
    quiet = ramp(t, q, q + 0.4)
    body = [dinner(t, quiet=quiet, lena_talk=lt, jess_talk=jt, lena_expr="worried" if t > lt[0] else "happy",
                   freeze=t > q + 0.6)]
    body.append(speech(1180, 230, "ARE YOU SURE?", pop(t, lt[0], 0.3) * (1 - ramp(t, jt[0], jt[0] + 0.3)), size=44))
    body.append(speech(780, 170, "THANKS, MOM.", pop(t, jt[0], 0.3) * (1 - ramp(t, q, q + 0.3)), size=44))
    k = push(t, q, q + 1.5, 1.0, 1.35)
    return doc(cam("".join(body), k, cx=780, cy=420))


def s_halfsec(t):
    a = at("Half a second. Lena has")
    body = [dinner(t, quiet=1.0, freeze=True, jess_expr="calm"), '<rect width="1920" height="1080" fill="#000" opacity="0.25"/>',
            ]
    lab_ = scaled(anton(960, 200, "0.5 SECONDS", 110, "#ffffff", RED, 14), 960, 160, pop(t, a, 0.4))
    return doc(cam("".join(body), push(t, a, a + 5, 1.35, 1.45), cx=780, cy=420), lab_)


def mini_room(x, y, w, h, t, inner_label, seed) -> str:
    cid = f"mr{seed}"
    body = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{NIGHT}"/>'
            f'<rect x="{x + w * 0.1}" y="{y + h * 0.62}" width="{w * 0.8}" height="{h * 0.4}" rx="20" fill="#4b4f72"/>')
    who = ["stranger", "nora", "jess"][seed]
    body += person(who, x + w / 2, y + h * 0.55, 0.42, t, "worried", seed=f"m{seed}", look=-0.3, clip=y + h * 0.66, cid=f"mc{seed}")
    body += f'<path d="M{x + w * 0.1},{y + h * 0.66} Q{x + w / 2},{y + h * 0.6} {x + w * 0.9},{y + h * 0.66} L{x + w * 0.9},{y + h} L{x + w * 0.1},{y + h} Z" fill="#4b4f72"/>'
    body += card(x + w / 2, y + h * 0.2, 1.0, inner_label, 1.0, size=28)
    return (f'<defs><clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="24"/></clipPath></defs>'
            f'<g clip-path="url(#{cid})">{body}</g><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="24" fill="none" stroke="#3a3f55" stroke-width="8"/>')


def s_viewers(t):
    a = at("If you overthink")
    labels = [("A TEXT YOU SENT", "A text you sent"), ("THE MEETING", "Something you said"), ("THAT JOKE", "The joke at eight")]
    body = ['<rect width="1920" height="1080" fill="#202432"/>']
    for i, (lab_, ph) in enumerate(labels):
        k = pop(t, at(ph, a) - 0.1, 0.4)
        body.append(scaled(mini_room(110 + i * 590, 200, 520, 600, t, lab_, i), 370 + i * 590, 500, k))
    return doc(cam("".join(body), push(t, a, a + 12, 1.0, 1.04)))


def s_hold(t):
    a = at("And before Lena")
    turn = ramp(t, a, a + 1.0)
    body = [bedroom(t), puzzle(1555, 650, 0.6, 0.5), lena_in_bed(t, "tired", look=-0.6 + 1.2 * turn, gaze_y=-0.2),
            clock(1555, 820, "1:20", 0.6)]
    return doc(cam("".join(body), push(t, a, a + 7, 1.0, 1.04), cx=900))


def s_rounds(t):
    r1 = at("Round one")
    r5 = at("Round five")
    r12 = at("Round twelve")
    stage = 0 if t < r5 else (1 if t < r12 else 2)
    dark = [0.0, 0.45, 0.85][stage]
    pause = [0.2, 0.5, 1.0][stage]
    label = ["ROUND 1", "ROUND 5", "ROUND 12"][stage]
    secs = ["0.5 s", "2 s", "5 s"][stage]
    wiggle = 4 * math.sin(t * 20) if t > r12 else 0
    body = ['<rect width="1920" height="1080" fill="#1b1e2a"/>',
            bubble(960 + wiggle, 470, 1240, 760, t, dark=dark, pause=pause),
            scaled(pill(300, 130, label, 52, "#14161a", YELLOW), 300, 110, pop(t, [r1, r5, r12][stage], 0.3)),
            scaled(pill(1620, 130, secs, 52, RED, "#ffffff"), 1620, 110, pop(t, [r1, r5, r12][stage] + 0.4, 0.3))]
    return doc("".join(body))


def s_wrong(t):
    a = at("What's wrong with me")
    body = [bedroom(t), lena_in_bed(t, "sad", look=0.0, gaze_y=0.4),
            bubble(560, 330, 580, 340, t, dark=1.0, pause=1.0,
                   inner='<rect width="1920" height="1080" fill="#2a2d38"/>' + anton(960, 640, "WHAT'S WRONG WITH ME?", 150, "#ffffff", INK, 14),
                   tail=(760, 470))]
    return doc(cam("".join(body), push(t, a, a + 4, 1.0, 1.12), cx=760, cy=480))


def head_room(t, inside: str) -> str:
    """Big head outline seen from the side; `inside` is drawn within it."""
    cid = "headroom"
    shape = 'M560,980 L560,820 C380,760 330,560 420,380 C520,170 820,90 1080,130 C1360,170 1520,380 1500,600 C1490,700 1560,760 1520,800 L1460,820 L1460,980 Z'
    return (f'<rect width="1920" height="1080" fill="#202432"/><path d="{shape}" fill="#e3b48c" opacity="0.95"/>'
            f'<defs><clipPath id="{cid}"><path d="{shape}"/></clipPath></defs><g clip-path="url(#{cid})">{inside}</g>'
            f'<path d="{shape}" fill="none" stroke="{INK}" stroke-width="10"/>')


def s_detective(t):
    a = at("It feels like work")
    inside = ['<rect width="1920" height="1080" fill="#f1e6d6"/>']
    for i, (px, py, rot) in enumerate([(700, 320, -8), (1000, 280, 6), (1260, 420, -4), (820, 560, 5), (1120, 620, -7)]):
        inner = memory(t, dark=0.2 * i, pause=0.5)
        inside.append(f'<g transform="rotate({rot} {px} {py})"><rect x="{px - 130}" y="{py - 90}" width="260" height="180" fill="#ffffff"/>'
                      f'<g transform="translate({px},{py}) scale(0.12) translate(-960,-540)">{inner}</g></g>'
                      f'<circle cx="{px}" cy="{py - 92}" r="10" fill="{RED}"/>')
    walk_x = 760 + 400 * (0.5 + 0.5 * math.sin((t - a) * 0.6))
    inside.append(_rig(CAST["lena"], walk_x, 900 - 760 * 0.45, 0.45, t, expr="thinking", full=True, walk=True, pose="explain_r",
                       rest="down", seed="det", light=1))
    gx, gy = walk_x + 70, 900 - 760 * 0.45 + 30
    inside.append(f'<circle cx="{gx + 30}" cy="{gy - 40}" r="34" fill="#cfe0ea" opacity="0.6" stroke="{INK}" stroke-width="8"/>'
                  f'<line x1="{gx + 6}" y1="{gy - 16}" x2="{gx - 20}" y2="{gy + 14}" stroke="{INK}" stroke-width="10"/>')
    return doc(cam(head_room(t, "".join(inside)), push(t, a, a + 10, 1.0, 1.05)))


def screen(x, y, w, h, inner, label, col) -> str:
    cid = f"scr{int(x)}"
    return (f'<rect x="{x - 18}" y="{y - 18}" width="{w + 36}" height="{h + 36}" rx="20" fill="#2a2f3a"/>'
            f'<defs><clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10"/></clipPath></defs>'
            f'<g clip-path="url(#{cid})"><g transform="translate({x},{y}) scale({w / 1920})">{inner}</g></g>'
            + pill(x + w / 2, y - 50, label, 46, col, "#ffffff"))


def s_channels(t):
    a = at("Every few minutes")
    w1 = at("What if she's mad")
    w2 = at("Then back to")
    which = 1 if w1 - 0.2 < t < w2 else 0
    future = (street_scene(t))
    body = ['<rect width="1920" height="1080" fill="#252a3a"/>', '<rect y="860" width="1920" height="220" fill="#1c2030"/>',
            screen(150, 200, 700, 394, memory(t, 0.3, 0.6), "WHY?  (PAST)", RED if which == 0 else "#3a3f55"),
            screen(1070, 200, 700, 394, future, "WHAT IF?  (FUTURE)", "#3f7fb0" if which == 1 else "#3a3f55")]
    target = 1420 if which else 500
    lx = 500 + (target - 500) * ramp(t, (w1 if which else w2) - 0.2, (w1 if which else w2) + 0.6) if t > w1 - 0.2 else 500
    if t > w2:
        lx = 1420 + (500 - 1420) * ramp(t, w2 - 0.2, w2 + 0.6)
    body.append(_rig(CAST["lena"], lx, 860 - 760 * 0.42, 0.42, t, expr="worried", full=True, walk=abs(lx - target) > 20,
                     pose="down", rest="down", seed="ch", light=1, look=1 if which else -1))
    return doc(cam("".join(body), push(t, a, a + 12, 1.0, 1.03)))


def street_scene(t) -> str:
    out = ['<rect width="1920" height="1080" fill="#cfe0ea"/><rect y="760" width="1920" height="320" fill="#a39486"/>']
    cols = ["#d8b4a0", "#b9c9a8", "#e3cf9e", "#c4b3cf"]
    for k in range(6):
        out.append(f'<rect x="{k * 330 - 40}" y="{240 + (k * 37) % 90}" width="310" height="{520 - (k * 37) % 90}" fill="{cols[k % 4]}"/>')
    jx = 1100 + 200 * ramp((t % 6), 0, 6)
    out.append(_rig(CAST["jess"], jx, 760 - 760 * 0.8, 0.8, t, expr="calm", full=True, walk=True, look=1, pose="down", rest="down",
                    seed="jw", light=1))
    return "".join(out)


def s_lab(t):
    a = at("Researchers tested")
    k = pop(t, at("Their feelings") - 0.3, 0.4)
    body = [lab(t), student(960, t, "thinking", seed="a"),
            card(960, 230, 1.0, "WHY YOU REACT|THE WAY YOU DO", k, rot=-2, size=46),
            scaled(pill(1650, 470, "8 MIN", 52, "#14161a", YELLOW), 1650, 450, pop(t, at("eight minutes", a), 0.3)),
            scaled(pill(300, 560, "ALREADY FEELING LOW", 36, "#5b6670", "#ffffff"), 300, 540, pop(t, at("already feeling low", a), 0.3))]
    return doc(cam("".join(body), push(t, a, a + 10, 1.0, 1.05)))


def s_cards(t):
    a = at("Nothing negative on the cards")
    flip = ramp(t, a, a + 0.8)
    labels = ["YOUR FEELINGS", "WHAT THEY MIGHT MEAN", "WHY YOU REACT|THE WAY YOU DO"]
    body = [lab(t), '<rect width="1920" height="1080" fill="#e6ebef" opacity="0.7"/>']
    for i, lb in enumerate(labels):
        sx = 1.0 - 2 * min(flip, 0.5) if flip < 0.5 else 2 * (flip - 0.5)
        body.append(f'<g transform="translate({480 + i * 480},440) scale({max(0.02, sx)},1) translate({-(480 + i * 480)},-440)">'
                    + card(480 + i * 480, 440, 1.0, lb if flip > 0.5 else "?", 1.0, size=40, w=420) + "</g>")
    body.append(scaled(pill(960, 760, "NOTHING NEGATIVE", 52, "#3f8f8a", "#ffffff"), 960, 740, pop(t, a + 0.9, 0.3)))
    return doc("".join(body))


def s_darker(t):
    a = at("Afterward, everyday situations")
    d = ramp(t, a, a + 2)
    inner = ('<rect width="1920" height="1080" fill="#cfe0ea"/>' + street_scene(t)
             + f'<rect width="1920" height="1080" fill="#3a3f4f" opacity="{0.5 * d}"/>'
             + "".join(f'<ellipse cx="{500 + i * 450}" cy="{200 + 30 * math.sin(t + i)}" rx="200" ry="80" fill="#6b7280" opacity="{d}"/>' for i in range(3)))
    body = [lab(t), student(560, t, "sad" if d > 0.5 else "worried", seed="b"),
            bubble(1300, 380, 760, 500, t, inner=inner, tail=(700, 400))]
    stamp_k = pop(t, at("this is just how I am") - 0.1, 0.3)
    body.append(scaled(f'<g transform="rotate(-10 1300 640)"><rect x="1050" y="580" width="500" height="120" rx="16" fill="none" stroke="{RED}" stroke-width="12"/>'
                       + anton(1300, 670, "ALWAYS", 84, RED, RED, 0) + "</g>", 1300, 640, stamp_k))
    return doc(cam("".join(body), push(t, a, a + 10, 1.0, 1.04)))


def meter(x, y, frac, k=1.0) -> str:
    return scaled(f'<rect x="{x}" y="{y}" width="220" height="30" rx="15" fill="#d5dbe2"/>'
                  f'<rect x="{x}" y="{y}" width="{220 * frac}" height="30" rx="15" fill="#e0a84f"/>', x + 110, y + 15, k)


def s_hopes(t):
    a = at("When they wrote down")
    items = [("A NEW JOB", "\u2192"), ("A TRIP", "\u2192"), ("A GOOD FRIEND", "\u2192")]
    body = [lab(t), student(420, t, "worried", seed="c"),
            f'<rect x="900" y="150" width="760" height="640" rx="20" fill="#fffaf0" filter="url(#soft)"/>',
            text(1280, 230, "MY FUTURE", 54, INK, weight=900)]
    lk = at("believed in them less")
    for i, (lb, _) in enumerate(items):
        k = pop(t, a + 0.8 + i * 0.6, 0.3)
        body.append(scaled(text(960, 360 + i * 140, lb, 46, INK, anchor="start", weight=900), 1100, 340 + i * 140, k))
        body.append(meter(1380, 330 + i * 140, 0.85 - 0.55 * ramp(t, lk, lk + 1.0), k))
    body.append(scaled(pill(1280, 880 - 90, "LIKELY?", 44, "#14161a", YELLOW), 1280, 770, pop(t, lk, 0.3)))
    return doc(cam("".join(body), push(t, a, a + 10, 1.0, 1.03)))


def s_onemore(t):
    a = at("That's the thing about")
    body = [bedroom(t), puzzle(1555, 650, 0.6, 0.5), lena_in_bed(t, "tired", look=0.0, gaze_y=-0.9),
            bubble(560, 330, 560, 330, t, dark=0.6 + 0.3 * ramp(t, a, a + 6), pause=0.8, tail=(760, 470)),
            clock(1555, 820, "1:41", 0.6)]
    return doc(cam("".join(body), push(t, a, a + 8, 1.0, 1.05), cx=860, cy=480))


def s_problems(t):
    a = at("And it didn't stop")
    w = at("weakest solutions")
    body = [lab(t), student(480, t, "worried", seed="d"),
            card(1240, 260, 1.0, "A FRIEND SEEMS TO BE|AVOIDING YOU", pop(t, at("a friend seems", a) - 0.2, 0.4), rot=2, size=44)]
    gk = ramp(t, w - 0.3, w + 0.8)
    for i, (lb, v, col) in enumerate([("WHY", 0.42, RED), ("OTHERS", 0.62, "#7a8a96"), ("OTHERS", 0.64, "#7a8a96"), ("OTHERS", 0.65, "#7a8a96")]):
        x = 980 + i * 150
        hgt = 300 * v * gk
        body.append(f'<rect x="{x}" y="{780 - 300 * v}" width="100" height="{300 * v}" rx="10" fill="none" stroke="#9aa8b4" stroke-width="5" stroke-dasharray="14 10"/>'
                    f'<rect x="{x}" y="{780 - hgt}" width="100" height="{hgt}" rx="10" fill="{col}"/>'
                    + text(x + 50, 820, lb, 26, INK, weight=900))
    return doc(cam("".join(body), push(t, a, a + 10, 1.0, 1.03)))


DRAFTS = ["Sorry if I was weird tonight.", "Hey, I hope I didn't upset you.", "I'm so happy for you, I didn't mean...",
          "Hope you got home ok!", "Hey! Just wanted to say...", "Can we talk tomorrow?", "Ignore me, I'm tired lol"]


def s_drafts(t):
    a = at("Just before two")
    marks = [at("Delete"), at("Gone"), at("Erased")]
    n = 1 + sum(t > m - 1.2 for m in marks[1:])
    cross = tuple(i for i, m in enumerate(marks) if t > m)
    msgs = [(DRAFTS[i], "me") for i in range(min(n, 3))]
    body = [bedroom(t), pillow(), lena(560, 640, 1.0, t, "worried", look=0.6, gaze_y=0.5, pose="phone_r", clip=790, cid="dl"),
            blanket(), phone_big(1300, 500, 0.85, msgs, k=pop(t, a + 0.4, 0.4), typing=(t * 0.7) % 1, cross=cross),
            clock(240, 160, "1:58", 0.6)]
    return doc(cam("".join(body), push(t, a, a + 8, 1.0, 1.04)))


def s_seven(t):
    a = at("Seven drafts")
    body = ['<rect width="1920" height="1080" fill="#1b1e2a"/>']
    for i, d in enumerate(DRAFTS):
        k = pop(t, a + i * 0.12, 0.3)
        ang = -30 + i * 10
        x = 960 + (i - 3) * 150
        body.append(scaled(f'<g transform="rotate({ang} {x} 620)">' + card(x, 520, 1.0, "\n".join(_wrap(d, 14)).replace("\n", "|"), 1.0, size=26, w=260)
                           + f'<line x1="{x - 120}" y1="520" x2="{x + 120}" y2="520" stroke="{RED}" stroke-width="7"/></g>', x, 520, k))
    body.append(scaled(anton(960, 170, "7 DRAFTS.  0 SENT.", 110, "#ffffff", INK, 14), 960, 130, pop(t, at("Zero messages"), 0.35)))
    return doc("".join(body))


def door(x, y, label, col, k=1.0, open_k=0.0) -> str:
    return scaled(f'<rect x="{x - 130}" y="{y - 360}" width="260" height="400" rx="10" fill="#3a3f4f"/>'
                  f'<rect x="{x - 115}" y="{y - 345}" width="{230 * (1 - 0.7 * open_k)}" height="370" rx="8" fill="{col}"/>'
                  f'<circle cx="{x + 80 - 160 * open_k}" cy="{y - 150}" r="12" fill="#ffd58a"/>'
                  + pill(x, y - 420, label, 40, "#14161a", "#ffffff"), x, y - 160, k)


def chair(x, y, label) -> str:
    return (f'<rect x="{x - 110}" y="{y - 260}" width="220" height="200" rx="40" fill="#8271b5"/>'
            f'<rect x="{x - 140}" y="{y - 90}" width="280" height="90" rx="30" fill="#6f5fa3"/>'
            f'<rect x="{x - 120}" y="{y}" width="20" height="70" fill="#4a3f6a"/><rect x="{x + 100}" y="{y}" width="20" height="70" fill="#4a3f6a"/>'
            + pill(x, y - 320, label, 40, "#14161a", "#ffffff"))


def s_door(t):
    a = at("And even a good answer")
    m = at("more time to think", a)
    turn = ramp(t, m - 0.5, m + 0.6)
    x = 1150 - 500 * turn
    body = ['<rect width="1920" height="1080" fill="#e9dccb"/><rect y="860" width="1920" height="220" fill="#b48a66"/>',
            door(1500, 860, "DO IT", "#3f8f8a"), chair(420, 860, "THINK MORE"),
            _rig(CAST["stranger"], x, 860 - 760 * 0.85, 0.85, t, expr="worried", full=True, walk=0 < turn < 1, look=-1 if turn > 0.1 else 1,
                 pose="phone_r", rest="down", seed="dr", light=1),
            f'<g transform="translate({x + 30},{860 - 760 * 0.85 + 130})"><rect x="-10" y="-30" width="20" height="50" rx="6" fill="{GOLD}"/>'
            '<circle cx="0" cy="-40" r="18" fill="none" stroke="#ffcf5c" stroke-width="8"/></g>']
    return doc(cam("".join(body), push(t, a, a + 10, 1.0, 1.03)))


def ghost(x, y, s, label, t, ph) -> str:
    dy = 14 * math.sin(t * 1.4 + ph)
    return card(x, y + dy, s, label, 1.0, size=26, col="#ffffff", w=300).replace('fill="#ffffff"', 'fill="#ffffff" opacity="0.55"', 1)


def s_trap(t):
    a = at("More time to think. At two")
    body = [bedroom(t), puzzle(1555, 650, 0.6, 0.5), lena_in_bed(t, "tired", look=0.2, gaze_y=-0.6),
            '<rect x="1000" y="732" width="130" height="30" rx="8" fill="#14161a" transform="rotate(-4 1065 747)"/>',
            clock(1555, 820, "2:00", 0.6)]
    for i in range(5):
        body.append(ghost(380 + i * 260, 230 + (i % 2) * 120, 1.0, _wrap(DRAFTS[i], 14)[0], t, i))
    body.append(cap(t, "confidence to pick one", "NOT ANOTHER SENTENCE", 960, 110, 60))
    return doc(cam("".join(body), push(t, a, a + 10, 1.0, 1.04), cx=900))


def couch_scene(t, mood_grey=1.0) -> str:
    return (f'<rect width="1920" height="1080" fill="#9aa1ab"/><rect y="840" width="1920" height="240" fill="#7d848e"/>'
            '<rect x="560" y="560" width="800" height="230" rx="60" fill="#6b7280"/><rect x="560" y="740" width="800" height="150" rx="40" fill="#5b6270"/>'
            '<rect x="520" y="660" width="110" height="230" rx="50" fill="#5f6674"/><rect x="1290" y="660" width="110" height="230" rx="50" fill="#5f6674"/>')


def s_odd(t):
    a = at("So why not just")
    items = ["GO FOR A WALK", "CALL A FRIEND", "PUT ON MUSIC"]
    body = [couch_scene(t), _rig(CAST["stranger"], 960, 560, 0.9, t, expr="tired", sit=True, pose="down", rest="down", seed="cc", light=1),
            f'<rect x="1400" y="160" width="440" height="420" rx="18" fill="#fffaf0" filter="url(#soft)"/>']
    for i, it in enumerate(items):
        k = pop(t, at("agreed", a) + i * 0.4, 0.3)
        body.append(scaled(text(1440, 270 + i * 110, it, 36, INK, anchor="start", weight=900) +
                           f'<g transform="translate(1790,{256 + i * 110})"><circle r="30" fill="#3f8f8a"/>' + text(0, 12, "\u2713", 36, "#ffffff", weight=900) + "</g>",
                           1620, 256 + i * 110, k))
    body.append(cap(t, "less willing", "...BUT DOESN'T MOVE", 760, 160, 64))
    return doc(cam("".join(body), push(t, a, a + 10, 1.0, 1.03)))


def s_tease(t):
    a = at("Lena knows that feeling")
    body = [bedroom(t), puzzle(1555, 650, 0.6, 0.5, glow=ramp(t, at("way out", a), at("way out", a) + 1), t=t),
            piece(1660, 690, 0.8), lena_in_bed(t, "tired", look=1.0, gaze_y=0.3)]
    k = push(t, at("way out", a) - 0.5, at("Half finished") + 1, 1.0, 1.7)
    return doc(cam("".join(body), k, cx=1520, cy=640))


def office_scene(t, cold=0.0, rescroll=0.0) -> str:
    body = [office(), desk(300, 840, 1320), lena(820, 640, 1.0, t, "tired", look=0.8, gaze_y=0.3, clip=840, cid="of"),
            laptop(1180, 840, 1.1), mug(500, 840, 0.9, steam=cold < 0.5)]
    sy = 640 - 60 * ((rescroll * 3) % 1)
    body.append(f'<rect x="1032" y="{sy - 8}" width="290" height="22" rx="8" fill="{YELLOW}" opacity="0.7"/>')
    return "".join(body)


def s_morning(t):
    a = at("Morning. She's at work")
    body = [office_scene(t, rescroll=ramp(t, a, a + 6)),
            bubble(1500, 300, 420, 280, t, dark=0.4, pause=0.6, k=pop(t, at("sneaks back in") - 0.1, 0.4), tail=(1000, 420))]
    return doc(cam("".join(body), push(t, a, a + 8, 1.0, 1.05), cx=1000))


def s_focus(t):
    a = at("By morning, it reaches")
    f = at("about a third")
    body = ['<rect width="1920" height="1080" fill="#e4ddd2"/>',
            '<rect x="260" y="140" width="900" height="620" rx="20" fill="#ffffff" filter="url(#soft)"/>']
    for k in range(9):
        body.append(f'<rect x="320" y="{220 + k * 56}" width="{760 - (k * 53) % 200}" height="22" rx="10" fill="#c9d1d8"/>')
    fill = 0.37 * ramp(t, f - 0.3, f + 0.8)
    body.append('<rect x="1280" y="200" width="120" height="560" rx="60" fill="#d5dbe2"/>'
                f'<rect x="1280" y="{760 - 560 * fill}" width="120" height="{560 * fill}" rx="60" fill="#3f8f8a"/>'
                + text(1340, 820, "FOCUS", 40, INK, weight=900))
    body.append(scaled(anton(1580, 520, "~1/3", 130, YELLOW, INK, 14), 1580, 480, pop(t, f, 0.35)))
    rr = at("re-read")
    body.append(scaled(f'<path d="M1100,700 C1220,600 1220,300 1100,220" stroke="{RED}" stroke-width="12" fill="none"/>'
                       f'<path d="M1090,200 l40,10 l-30,30 Z" fill="{RED}"/>', 1150, 450, pop(t, rr - 0.2, 0.3)))
    return doc(cam("".join(body), push(t, a, a + 8, 1.0, 1.03)))


def s_desk(t):
    a = at("Lena scrolls back up")
    body = [office_scene(t, cold=1.0, rescroll=ramp(t, a, a + 3)),
            bubble(1500, 300, 420, 280, t, dark=0.5, pause=0.7, tail=(1000, 420))]
    # translucent restaurant behind Lena: part of her is still at the table
    p = ramp(t, at("still sitting"), at("still sitting") + 1.2)
    body.insert(1, f'<g opacity="{0.35 * p}">{restaurant()}</g>')
    return doc(cam("".join(body), push(t, a, a + 6, 1.05, 1.1), cx=900))


def sun_cloud(x, y, sunny: bool, t) -> str:
    if sunny:
        return (f'<circle cx="{x}" cy="{y}" r="70" fill="#f6d28b"/>'
                + "".join(f'<line x1="{x + 95 * math.cos(a)}" y1="{y + 95 * math.sin(a)}" x2="{x + 125 * math.cos(a)}" y2="{y + 125 * math.sin(a)}" stroke="#f6d28b" stroke-width="10" stroke-linecap="round"/>'
                          for a in [k * math.pi / 4 + t * 0.3 for k in range(8)]))
    return (f'<ellipse cx="{x}" cy="{y}" rx="130" ry="60" fill="#6b7280"/><circle cx="{x - 50}" cy="{y - 30}" r="55" fill="#6b7280"/>'
            f'<circle cx="{x + 40}" cy="{y - 40}" r="65" fill="#6b7280"/>')


def s_ties(t):
    a = at("Here's what ties")
    body = ['<rect width="960" height="1080" fill="#d9dde3"/><rect x="960" width="960" height="1080" fill="#f4ead8"/>',
            '<rect y="840" width="1920" height="240" fill="#b9ad9d"/>',
            sun_cloud(480, 220, False, t), sun_cloud(1440, 220, True, t),
            student(480, t, "sad", who="stranger", seed="g1"), student(1440, t, "calm", who="nora", seed="g2"),
            scaled(pill(1440, 470, "8 MIN: FINE", 44, "#3f8f8a", "#ffffff"), 1440, 450, pop(t, at("nothing bad happened"), 0.3)),
            scaled(pill(480, 470, "8 MIN: WORSE", 44, RED, "#ffffff"), 480, 450, pop(t, a + 0.6, 0.3))]
    body.append(cap(t, "asking why again", "WHY  +  LOW MOOD", 960, 130, 70))
    return doc("".join(body))


def ocean(t, x0=0, y0=0, w=1920, h=1080, boat_x=None) -> str:
    bx = boat_x if boat_x is not None else x0 + w * (0.15 + 0.7 * ((t * 0.03) % 1))
    out = [f'<rect x="{x0}" y="{y0}" width="{w}" height="{h * 0.55}" fill="#bfdbe8"/>',
           f'<rect x="{x0}" y="{y0 + h * 0.55}" width="{w}" height="{h * 0.45}" fill="{SEA}"/>',
           f'<circle cx="{x0 + w * 0.82}" cy="{y0 + h * 0.2}" r="{h * 0.08}" fill="#f6d28b"/>']
    for k in range(5):
        yy = y0 + h * (0.62 + k * 0.08)
        off = (t * 30 * (1 + k * 0.3)) % 120
        out.append(f'<path d="M{x0 - 120 + off},{yy} ' + " ".join(f"q30,-12 60,0 t60,0" for _ in range(int(w / 120) + 3)) +
                   '" stroke="#7fb3cc" stroke-width="5" fill="none"/>')
    by = y0 + h * 0.6 + 6 * math.sin(t * 2)
    s = h / 1080
    out.append(f'<g transform="translate({bx},{by}) scale({s * 1.4}) rotate({3 * math.sin(t * 1.6)})">'
               '<path d="M-110,0 L110,0 L80,50 L-80,50 Z" fill="#8a5a3c"/><rect x="-4" y="-230" width="8" height="230" fill="#5a3b2a"/>'
               '<path d="M0,-220 L0,-10 L-100,-10 Z" fill="#ffffff"/><path d="M10,-190 L10,-10 L80,-10 Z" fill="#f2e6d8"/></g>')
    return "".join(out)


def bus(x, y, s, t) -> str:
    return (f'<g transform="translate({x},{y}) scale({s})"><rect x="-200" y="-260" width="400" height="260" rx="20" fill="#c9473b"/>'
            '<rect x="-200" y="-130" width="400" height="8" fill="#a33a30"/>'
            + "".join(f'<rect x="{-180 + i * 90}" y="-240" width="70" height="80" rx="8" fill="#dfeef3"/><rect x="{-180 + i * 90}" y="-115" width="70" height="80" rx="8" fill="#dfeef3"/>' for i in range(4))
            + f'<circle cx="-120" cy="0" r="34" fill="#2a2f3a"/><circle cx="120" cy="0" r="34" fill="#2a2f3a"/></g>')


def s_boat(t):
    a = at("So what happens if")
    c1 = at("A boat slowly")
    c2 = at("A double-decker")
    body = [lab(t)]
    k1, k2 = pop(t, c1 - 0.2, 0.4), pop(t, c2 - 0.2, 0.4)
    cid = "boatcard"
    body.append(scaled(f'<g filter="url(#soft)"><rect x="200" y="180" width="700" height="460" rx="24" fill="#ffffff"/></g>'
                       f'<defs><clipPath id="{cid}"><rect x="230" y="210" width="640" height="400" rx="14"/></clipPath></defs>'
                       f'<g clip-path="url(#{cid})">{ocean(t, 230, 210, 640, 400)}</g>', 550, 410, k1))
    body.append(scaled('<g filter="url(#soft)"><rect x="1020" y="180" width="700" height="460" rx="24" fill="#ffffff"/></g>'
                       '<rect x="1050" y="210" width="640" height="400" rx="14" fill="#cfe0ea"/><rect x="1050" y="520" width="640" height="90" fill="#a39486"/>'
                       + bus(1100 + ((t * 60) % 700), 540, 0.7, t), 1370, 410, k2))
    body.append(scaled(pill(960, 120, "ALSO FEELING LOW", 44, "#5b6670", "#ffffff"), 960, 100, pop(t, at("Also feeling low"), 0.3)))
    return doc(cam("".join(body), push(t, a, a + 10, 1.0, 1.03)))


def s_lifted(t):
    a = at("Their mood lifted")
    body = ['<rect width="1920" height="1080" fill="#e8f1f5"/><rect y="840" width="1920" height="240" fill="#c9d8df"/>',
            sun_cloud(1600, 200, True, t), student(560, t, "calm" if t < a + 1 else "happy", seed="h")]
    ok = at("about as good")
    for i, (lb, v, col) in enumerate([("DISTRACTED", 0.64, "#3f8f8a"), ("NOT LOW", 0.66, "#7a8a96")]):
        x = 1100 + i * 260
        hgt = 380 * v * ramp(t, ok - 0.3, ok + 0.8)
        body.append(f'<rect x="{x}" y="{780 - hgt}" width="160" height="{hgt}" rx="12" fill="{col}"/>' + text(x + 80, 820, lb, 28, INK, weight=900))
    body.append(cap(t, "Their mood lifted", "MOOD \u2191", 560, 160, 80, "#3f8f8a"))
    return doc(cam("".join(body), push(t, a, a + 8, 1.0, 1.03)))


def s_eight(t):
    a = at("Eight minutes. A boat")
    body = [ocean(t, boat_x=300 + 1300 * ramp(t, a - 0.5, a + 4)),
            f'<rect x="760" y="120" width="400" height="170" rx="30" fill="#14161a" opacity="0.85"/>'
            + text(960, 240, "8:00", 120, "#ffffff", weight=900)]
    return doc("".join(body))


def lena_at_puzzle(t, frac, expr="calm", bubble_k=1.0, dark=0.4, hands=True, extra="") -> str:
    """Evening: Lena sitting on the bed edge, the puzzle board on a low table in front of her."""
    body = [bedroom(t, lamp=1.0), '<rect x="320" y="690" width="1080" height="260" rx="30" fill="#252733"/>',
            _rig(CAST["lena"], 760, 520, 1.0, t, expr=expr, sit=True, pose="table" if hands else "down", rest="table",
                 seed="pz", light=1, look=0.4, gaze_y=0.8),
            '<rect x="560" y="800" width="560" height="26" rx="10" fill="#8a6d58"/><rect x="600" y="826" width="20" height="200" fill="#6b5240"/><rect x="1060" y="826" width="20" height="200" fill="#6b5240"/>',
            puzzle(840, 760, 0.9, frac), extra]
    if bubble_k > 0.01:
        body.append(bubble(480, 330, 480 * bubble_k + 80, 290 * bubble_k + 50, t, dark=dark, pause=0.6, tail=(640, 430)))
    return "".join(body)


def s_evening(t):
    a = at("That evening")
    p = at("picks up one piece")
    body = [lena_at_puzzle(t, 0.5, "tired" if t < p else "thinking", bubble_k=1.0, extra=piece(1180, 760, 1.0) if t < p else "")]
    return doc(cam("".join(body), push(t, a, a + 10, 1.0, 1.06), cx=860, cy=560))


def s_puzzle(t):
    a = at("Then another")
    f = 0.5 + 0.45 * ramp(t, a, a + 7)
    bk = 1.0 - 0.75 * ramp(t, a, a + 7)
    clk = int(ramp(t, a, a + 7) * 8)
    body = [lena_at_puzzle(t, f, "calm", bubble_k=bk, dark=0.3), clock(1555, 820, f"9:{12 + clk:02d}", 0.6)]
    return doc(cam("".join(body), push(t, a, a + 8, 1.15, 1.3), cx=840, cy=700))


def s_catch(t):
    a = at("One honest catch")
    push_k = ramp(t, a + 0.5, a + 1.5) * (1 - ramp(t, at("bounce right back") - 0.2, at("bounce right back") + 0.4))
    by = 560 + 260 * push_k
    body = ['<rect width="1920" height="1080" fill="#cfe0ea"/>', f'<rect y="600" width="1920" height="480" fill="{SEA}"/>',
            f'<circle cx="960" cy="{by - 60}" r="110" fill="#f3eefb" stroke="{INK}" stroke-width="8"/>'
            + text(960, by - 40, "WHY?", 54, INK, weight=900),
            f'<rect y="600" width="1920" height="480" fill="{SEA}" opacity="0.55"/>',
            f'<path d="M1010,{by - 260} q80,-20 110,-90" stroke="#e3b48c" stroke-width="60" stroke-linecap="round" fill="none" opacity="{push_k}"/>']
    body.append(cap(t, "The break isn't the fix", "NOT THE FIX", 960, 170, 80, RED))
    return doc("".join(body))


def s_reset(t):
    a = at("The break works")
    body = [lena_at_puzzle(t, 0.95, "hopeful", bubble_k=0.35, dark=0.0)]
    body.append(cap(t, "a reset, not an escape", "RESET, NOT ESCAPE", 1300, 160, 70))
    return doc(cam("".join(body), push(t, a, a + 6, 1.0, 1.04), cx=860, cy=560))


def s_doors(t):
    a = at("And when you come back, the question")
    h1 = at("How will I decide")
    body = ['<rect width="1920" height="1080" fill="#e9dccb"/><rect y="860" width="1920" height="220" fill="#b48a66"/>',
            door(560, 860, "WHY DID THIS HAPPEN?", "#5b6270", open_k=0.0),
            door(1360, 860, "HOW WILL I DECIDE NEXT?", "#3f8f8a", open_k=ramp(t, h1, h1 + 1.0))]
    for k in range(6):  # spiral behind the why door
        r = 120 - k * 18
        body.append(f'<circle cx="560" cy="{640 + k * 6}" r="{r}" fill="none" stroke="#3a3f4f" stroke-width="6" opacity="0.5"/>')
    body.append(f'<path d="M1360,860 L1360,960 L1700,960" stroke="{GOLD}" stroke-width="14" fill="none" stroke-dasharray="30 20" opacity="{ramp(t, h1 + 0.5, h1 + 1.2)}"/>')
    return doc(cam("".join(body), push(t, a, a + 10, 1.0, 1.04)))


def s_reflect(t):
    a = at("That's the line between")
    k = ramp(t, a, a + 3)
    import math as _m
    loop = " ".join(f"{'M' if i == 0 else 'L'}{560 + 180 * _m.cos(i / 60 * 2 * _m.pi * 3) + i * 0.5},{540 + 180 * _m.sin(i / 60 * 2 * _m.pi * 3)}"
                    for i in range(int(180 * k) + 1))
    arrow = f'M1150,700 Q1300,{700 - 400 * k} {1150 + 600 * k},{360}'
    body = ['<rect width="1920" height="1080" fill="#202432"/>',
            f'<path d="{loop}" stroke="{RED}" stroke-width="12" fill="none" stroke-linecap="round"/>',
            f'<path d="{arrow}" stroke="#3f8f8a" stroke-width="12" fill="none" stroke-linecap="round"/>',
            scaled(pill(560, 860 - 60, "RUMINATION: CIRCLES", 40, RED, "#ffffff"), 560, 780, pop(t, at("Rumination just circles"), 0.3)),
            scaled(pill(1400, 860 - 60, "REFLECTION: MOVES", 40, "#3f8f8a", "#ffffff"), 1400, 780, pop(t, at("Reflection moves"), 0.3))]
    body.append(scaled(door(1760, 420, "STEP", "#3f8f8a", open_k=k), 1760, 300, 0.5))
    return doc("".join(body))


def s_planning(t):
    a = at("And in one study, planning")
    b = at("Brooding did")
    body = ['<rect width="1920" height="1080" fill="#e4ddd2"/>',
            f'<rect x="300" y="240" width="520" height="480" rx="20" fill="#fffaf0" filter="url(#soft)"/>',
            text(560, 320, "PLAN", 54, INK, weight=900)]
    for i in range(3):
        body.append(f'<rect x="360" y="{380 + i * 100}" width="50" height="50" rx="10" fill="#3f8f8a"/>' + text(440, 420 + i * 100, f"Step {i + 1}", 40, INK, anchor="start", weight=800))
    tx = 1340
    knot = "".join(f'<ellipse cx="{tx + 40 * math.cos(i)}" cy="{480 + 30 * math.sin(i * 1.7)}" rx="{150 - i * 8}" ry="{90 + i * 6}" '
                   f'transform="rotate({i * 23} {tx} 480)" fill="none" stroke="{RED}" stroke-width="10"/>' for i in range(8))
    stick = 40 * ramp(t, b - 0.3, b + 0.6)
    body.append(f'<g transform="translate(0,{-stick})">{knot}</g>')
    body.append(scaled(pill(560, 820, "PUT DOWN EASILY", 40, "#3f8f8a", "#ffffff"), 560, 800, pop(t, a + 1.0, 0.3)))
    body.append(scaled(pill(1340, 820, "FOLLOWS YOU", 40, RED, "#ffffff"), 1340, 800, pop(t, b, 0.3)))
    return doc(cam("".join(body), push(t, a, a + 8, 1.0, 1.03)))


def s_step1(t):
    a = at("So Lena tries it")
    n = at("There's the loop")
    body = [lena_at_puzzle(t, 0.6, "thinking", bubble_k=0.8, dark=0.3),
            scaled(pill(400, 470, '"WHY" LOOP', 44, "#14161a", YELLOW), 400, 450, pop(t, n, 0.3)),
            scaled(pill(1500, 130, "STEP 1: NAME IT", 48, "#14161a", "#ffffff"), 1500, 110, pop(t, a + 1.0, 0.3))]
    return doc(cam("".join(body), push(t, a, a + 10, 1.0, 1.04), cx=860, cy=560))


def s_step2(t):
    a = at("Step two: a break")
    f = 0.6 + 0.3 * ramp(t, a, a + 10)
    tm = 8 - int(ramp(t, a, a + 10) * 8)
    body = [lena_at_puzzle(t, f, "calm", bubble_k=0.5 - 0.3 * ramp(t, a, a + 10), dark=0.2),
            '<rect x="1380" y="420" width="300" height="130" rx="26" fill="#14161a" opacity="0.9"/>' + text(1530, 510, f"{tm}:00", 80, "#ffffff", weight=900),
            scaled(pill(1500, 130, "STEP 2: A REAL BREAK", 48, "#14161a", "#ffffff"), 1500, 110, pop(t, a + 0.5, 0.3))]
    return doc(cam("".join(body), push(t, a, a + 10, 1.0, 1.05), cx=900, cy=600))


def s_step3(t):
    a = at("Step three")
    q = at("What's my next step", a)
    body = [lena_at_puzzle(t, 0.92, "hopeful", bubble_k=0.0, extra='<rect x="1020" y="748" width="110" height="26" rx="8" fill="#14161a"/>'),
            scaled(card(960, 210, 1.0, "WHAT'S MY NEXT STEP?", 1.0, col="#fffaf0", size=56), 960, 210, pop(t, q, 0.4)),
            f'<circle cx="960" cy="210" r="{320 + 10 * math.sin(t * 2)}" fill="{GOLD}" opacity="{0.12 * ramp(t, q, q + 0.6)}"/>',
            scaled(pill(1500, 380, "STEP 3: A BETTER QUESTION", 40, "#14161a", "#ffffff"), 1500, 360, pop(t, a + 0.5, 0.3))]
    return doc(cam("".join(body), push(t, a, a + 8, 1.0, 1.04), cx=900, cy=560))


def s_boring(t):
    a = at("The answer is almost boring")
    body = ['<rect width="1920" height="1080" fill="#f4ead8"/>',
            scaled(phone_big(960, 520, 0.7, [("...", "me")]), 960, 520, pop(t, a + 0.3, 0.4)),
            scaled(pill(560, 300, "ONE TEXT", 56, "#14161a", "#ffffff"), 560, 280, pop(t, at("One text"), 0.3)),
            scaled(pill(1360, 300, "NOT SEVEN", 56, RED, "#ffffff"), 1360, 280, pop(t, at("Not seven"), 0.3)),
            scaled(pill(1360, 760, "NEXT MINUTE", 44, "#3f8f8a", "#ffffff"), 1360, 740, pop(t, at("next minute"), 0.3))]
    return doc("".join(body))


MSG = "Hey. I think that came out wrong last night. I'm really proud of you. Your studio is going to be amazing."


def s_typing(t):
    a, b = span("Hey. I think that came out wrong")[0], span("going to be amazing")[1]
    n = int(len(MSG) * ramp(t, a, b))
    body = [bedroom(t, lamp=1.0), pillow(), lena(560, 640, 1.0, t, "hopeful", look=0.6, gaze_y=0.5, pose="phone_r", clip=790, cid="ty"), blanket(),
            phone_big(1300, 500, 0.85, [(MSG[:n] or " ", "me")], typing=1.0)]
    return doc(cam("".join(body), push(t, a, b + 1, 1.0, 1.04)))


def s_send(t):
    a = at("Send")
    d = at("Three dots")
    whoosh = ramp(t, a, a + 0.5)
    body = ['<rect width="1920" height="1080" fill="#f4ead8"/>',
            phone_big(960, 520, 0.85, [(MSG, "me")], sent=t > a + 0.3, dots=(t - d) if t > d else 0)]
    if 0 < whoosh < 1:
        body.append(f'<path d="M1100,{700 - 300 * whoosh} l120,-40" stroke="{LAV}" stroke-width="14" stroke-linecap="round" opacity="{1 - whoosh}"/>')
    return doc(cam("".join(body), push(t, a, d + 2, 1.0, 1.06)))


def s_reply(t):
    m1 = at("Wait, what")
    m2 = at("I went quiet")
    m3 = at("Honestly? I needed")
    msgs = [(MSG, "me")]
    if t > m1 - 0.1:
        msgs.append(("Wait, what? You didn't say anything wrong.", "her"))
    if t > m2 - 0.1:
        msgs.append(("I went quiet because that's exactly what I keep asking myself. I'm kind of terrified.", "her"))
    if t > m3 - 0.1:
        msgs.append(("Honestly? I needed someone to ask.", "her"))
    jt = (m1, span("someone to ask")[1] + 0.3)
    body = ['<rect width="1920" height="1080" fill="#3b3550"/>', '<rect y="840" width="960" height="240" fill="#2c2840"/>',
            '<rect x="140" y="560" width="700" height="230" rx="60" fill="#6f5fa3"/>',
            _rig(CAST["jess"], 480, 520, 0.95, t, expr="worried", talk=jt, words=WORDS, sit=True, pose="phone_r", rest="down", seed="jr", light=1),
            '<rect x="340" y="700" width="200" height="120" rx="10" fill="#dfe9f2"/>' + "".join(f'<rect x="360" y="{720 + i * 22}" width="160" height="10" rx="5" fill="#a9b6c6"/>' for i in range(4)),
            phone_big(1380, 540, 0.95, msgs[-3:])]
    return doc("".join(body))


def s_gold(t):
    a = at("Half a second. Lena spent")
    g = ramp(t, at("being scared") - 0.5, at("being scared") + 1.0)
    body = [bedroom(t, lamp=1.0), lena_in_bed(t, "laugh" if t > a + 1.5 else "shocked", look=-0.3, gaze_y=-0.5),
            bubble(560, 330, 580, 340, t, pause=1.0, gold=g, tail=(760, 470))]
    body.append(f'<circle cx="560" cy="330" r="{340}" fill="{GOLD}" opacity="{0.12 * g}"/>')
    return doc(cam("".join(body), push(t, a, a + 8, 1.0, 1.05), cx=760, cy=480))


def corkboard(t, shown, hi=-1) -> str:
    out = ['<rect width="1920" height="1080" fill="#e9dccb"/>', '<rect x="260" y="140" width="1400" height="700" rx="20" fill="#c9a27e"/>',
           '<rect x="290" y="170" width="1340" height="640" rx="12" fill="#d8b58f"/>']
    labels = [("NOTICE THE", "WHY LOOP"), ("TAKE A", "REAL BREAK"), ("ONE NEXT", "STEP")]
    icons = ["\u21bb", "\u26f5", "\u2794"]
    for i in range(3):
        k = shown[i]
        if k <= 0.01:
            continue
        x = 520 + i * 440
        rot = [-4, 3, -2][i]
        big = 1.12 if hi == i else 1.0
        c = (f'<g transform="rotate({rot} {x} 480)" filter="url(#soft)"><rect x="{x - 170}" y="290" width="340" height="380" rx="12" fill="#fffaf0"/>'
             f'<circle cx="{x}" cy="300" r="16" fill="{RED}"/>' + text(x, 470, icons[i], 120, LAV, weight=900)
             + text(x, 570, labels[i][0], 38, INK, weight=900) + text(x, 620, labels[i][1], 38, INK, weight=900) + "</g>")
        out.append(scaled(c, x, 480, k * big))
    return "".join(out)


def s_honest(t):
    a = at("One honest note")
    body = [corkboard(t, [0, 0, 0]),
            card(960, 480, 1.0, "MOSTLY LAB STUDIES|STUDENTS, MILDLY DOWN|ONE STORY, NOT A PROMISE", pop(t, a + 0.3, 0.4), size=44)]
    n = at("Not every awkward moment")
    body.append(scaled(pill(960, 820 - 40, "SOMETIMES SOMETHING DOES NEED FIXING", 36, "#14161a", "#ffffff"), 960, 760, pop(t, n, 0.3)))
    return doc("".join(body))


def s_tips(t):
    f1, f2, f3 = at("First, notice"), at("Second, take"), at("Third, come back")
    shown = [pop(t, f1, 0.4), pop(t, f2, 0.4), pop(t, f3, 0.4)]
    hi = 0 if t < f2 else (1 if t < f3 else 2)
    return doc(cam(corkboard(t, shown, hi), push(t, f1, f3 + 8, 1.0, 1.04)))


def s_care(t):
    a = at("And if repeating thoughts")
    body = ['<rect width="1920" height="1080" fill="#2a2530"/>', f'<circle cx="1500" cy="420" r="{420 + 8 * math.sin(t)}" fill="#ffcf8a" opacity="0.12"/>',
            '<rect y="840" width="1920" height="240" fill="#3a3040"/>',
            '<rect x="560" y="520" width="800" height="230" rx="60" fill="#8271b5"/><rect x="560" y="700" width="800" height="160" rx="40" fill="#6f5fa3"/>',
            '<rect x="520" y="620" width="110" height="240" rx="50" fill="#7466ab"/><rect x="1290" y="620" width="110" height="240" rx="50" fill="#7466ab"/>',
            '<path d="M1460,420 L1560,420 L1590,500 L1430,500 Z" fill="#e9c27a"/><rect x="1504" y="500" width="12" height="320" fill="#6b5240"/>']
    return doc(cam("".join(body), push(t, a, a + 10, 1.0, 1.05)))


def s_asleep(t):
    a = at("That night, Lena is asleep")
    body = [bedroom(t, lamp=0.4), puzzle(1555, 650, 0.6, 1.0, glow=0.6, t=t), pillow(),
            _rig(CAST["lena"], 860, 640, 1.0, t, expr="tired", seed="sl", light=1, look=-0.2, pose="down", rest="down").replace("", ""),
            blanket(), '<rect x="1460" y="770" width="120" height="60" rx="10" fill="#14161a"/><path d="M1520,812 l-14,-14 a9,9 0 0 1 14,-10 a9,9 0 0 1 14,10 Z" fill="#e0552b"/>']
    return doc(cam("".join(body), push(t, a, a + 8, 1.0, 1.05), cx=1000))


def s_story(t):
    a = at("She'll still replay")
    st = at("the story your mind")
    small = bubble(560, 300, 260, 170, t, dark=0.2, pause=0.3, k=1 - ramp(t, at("another question ready") , at("another question ready") + 1.5), tail=(760, 470))
    foot = scaled(f'<circle cx="560" cy="300" r="70" fill="{GOLD}" opacity="0.85"/>' + text(560, 324, "\u2794", 70, INK, weight=900),
                  560, 300, ramp(t, at("another question ready") + 1.0, at("another question ready") + 1.8))
    body = [bedroom(t, lamp=0.3), puzzle(1555, 650, 0.6, 1.0), lena_in_bed(t, "calm", look=-0.2, gaze_y=-0.4), small, foot]
    body.append(cap(t, "the story your mind", "THE STORY YOU BUILD AROUND IT", 960, 130, 62))
    return doc(cam("".join(body), push(t, a, st + 5, 1.0, 1.05), cx=860, cy=480))


def s_follow(t):
    a = at("If you've ever replayed")
    e = at("And if your mind also")
    body = ['<rect width="1920" height="1080" fill="#161a22"/>', f'<circle cx="1420" cy="540" r="{380 + 10 * math.sin(t * 2)}" fill="#ffcf8a" opacity="0.08"/>',
            lena(1440, 640, 1.05, t, "calm", look=-1)]
    if t > e - 0.3:
        body.append(scaled('<rect x="200" y="300" width="880" height="495" rx="24" fill="#0e1015" stroke="#3a3f55" stroke-width="6"/>'
                           + text(640, 580, "\u25b6", 120, "#3a3f55", weight=900), 640, 540, pop(t, e - 0.3, 0.4)))
    else:
        body.append(puzzle(640, 540, 1.3, 1.0, glow=0.8, t=t))
    return doc(cam("".join(body), push(t, a, a + 8, 1.0, 1.03)))


# (scene, function, phrase where it starts) in script order
SCENES = [
    ("hook", s_hook, None), ("rewind", s_rewind, "She's sure"), ("dinner", s_dinner, "Here's what happened"),
    ("comment", s_comment, "And Lena said"), ("halfsec", s_halfsec, "Half a second. Lena has"),
    ("viewers", s_viewers, "If you overthink"), ("hold", s_hold, "And before Lena"), ("rounds", s_rounds, "Round one"),
    ("wrong", s_wrong, "What's wrong with me"), ("detective", s_detective, "It feels like work"),
    ("channels", s_channels, "Every few minutes"), ("lab", s_lab, "Researchers tested"), ("cards", s_cards, "Nothing negative on the cards"),
    ("darker", s_darker, "Afterward, everyday situations"), ("hopes", s_hopes, "When they wrote down"),
    ("onemore", s_onemore, "That's the thing about"), ("problems", s_problems, "And it didn't stop"),
    ("drafts", s_drafts, "Just before two"), ("seven", s_seven, "Seven drafts"), ("door", s_door, "And even a good answer"),
    ("trap", s_trap, "More time to think. At two"), ("odd", s_odd, "So why not just"), ("tease", s_tease, "Lena knows that feeling"),
    ("morning", s_morning, "Morning. She's at work"), ("focus", s_focus, "By morning, it reaches"), ("desk", s_desk, "Lena scrolls back up"),
    ("ties", s_ties, "Here's what ties"), ("boat", s_boat, "So what happens if"), ("lifted", s_lifted, "Their mood lifted"),
    ("eight", s_eight, "Eight minutes. A boat"), ("evening", s_evening, "That evening"), ("puzzle", s_puzzle, "Then another"),
    ("catch", s_catch, "One honest catch"), ("reset", s_reset, "The break works"), ("doors", s_doors, "And when you come back, the question"),
    ("reflect", s_reflect, "That's the line between"), ("planning", s_planning, "And in one study, planning"),
    ("step1", s_step1, "So Lena tries it"), ("step2", s_step2, "Step two: a break"), ("step3", s_step3, "Step three"),
    ("boring", s_boring, "The answer is almost boring"), ("typing", s_typing, "Hey. I think that came out wrong"),
    ("send", s_send, "Send"), ("reply", s_reply, "Wait, what"), ("gold", s_gold, "Half a second. Lena spent"),
    ("honest", s_honest, "One honest note"), ("tips", s_tips, "So, three small things"), ("care", s_care, "And if repeating thoughts"),
    ("asleep", s_asleep, "That night, Lena is asleep"), ("story", s_story, "She'll still replay"), ("follow", s_follow, "If you've ever replayed"),
]
FN = {n: f for n, f, _ in SCENES}
MOOD = {"hook": "anxiety", "rounds": "anxiety", "wrong": "anxiety", "trap": "anxiety", "onemore": "anxiety",
        "puzzle": "reflection", "gold": "happiness", "asleep": "relationships", "care": "reflection", "reply": "relationships"}


def windows() -> dict[str, tuple[float, float]]:
    starts, last = [], 0.0
    for _, _, ph in SCENES:
        s0 = 0.0 if ph is None else at(ph, last)
        starts.append(s0)
        last = s0
    out = {}
    for k, (n, _, _) in enumerate(SCENES):
        a = max(0.0, starts[k] - 0.9)
        b = (starts[k + 1] if k + 1 < len(SCENES) else END + 0.5) + 1.2
        out[n] = (a, b)
    return out


def _render(name: str) -> str:
    a, b = windows()[name]
    DST.mkdir(parents=True, exist_ok=True)
    render_animation(lambda t: brand(FN[name](t), MOOD.get(name)), a, b, DST / f"{name}.png", w=W, h=H)
    return name


def stills(names=None) -> Path:
    from PIL import Image, ImageDraw
    names = names or [n for n, _, _ in SCENES]
    win = windows()
    tmp = DST / "_stills"
    tmp.mkdir(parents=True, exist_ok=True)
    ims = []
    for n in names:
        a, b = win[n]
        tt = a + 0.9 + (b - a - 2.1) * 0.7
        render_svg(brand(FN[n](tt), MOOD.get(n)), tmp / f"{n}.png", W, H)
        im = Image.open(tmp / f"{n}.png").convert("RGB").resize((384, 216))
        ImageDraw.Draw(im).text((6, 4), n, fill="white")
        ims.append(im)
    cols = 6
    sheet = Image.new("RGB", (cols * 392, ((len(ims) + cols - 1) // cols) * 224), "white")
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % cols) * 392, (i // cols) * 224))
    sheet.save(tmp / "sheet.png")
    return tmp / "sheet.png"


def directives() -> Path:
    """script_v005 = script_v004 text + one image directive at the paragraph where each scene starts."""
    src = (PRJ / "scripts" / "script_v004.md").read_text()
    out, used = [], set()
    win_phr = [(n, ph) for n, _, ph in SCENES]
    paras = src.split("\n")
    for line in paras:
        if line.startswith("<!-- visual:"):
            out.append(line)
            continue
        plain = re.sub(r"\{\w+\}", "", line)
        for n, ph in win_phr:
            if n in used:
                continue
            if (ph is None and line.startswith("[calm] Lena is still")) or (ph and ph in plain):
                out.append(f"<!-- image: illustrations/anim/{n}.png -->")
                used.add(n)
        out.append(line)
    dst = PRJ / "scripts" / "script_v005.md"
    dst.write_text("\n".join(out))
    missing = [n for n, _ in win_phr if n not in used]
    if missing:
        print("directives missing for:", missing)
    return dst


if __name__ == "__main__":
    cmd, rest = (sys.argv[1], sys.argv[2:]) if len(sys.argv) > 1 else ("stills", [])
    if cmd == "stills":
        print(stills(rest or None))
    elif cmd == "render":
        with ProcessPoolExecutor(3) as ex:
            for n in ex.map(_render, rest or [n for n, _, _ in SCENES]):
                print("rendered", n, flush=True)
    elif cmd == "directives":
        print(directives())
