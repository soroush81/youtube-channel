"""Video 6 'The Spotlight Effect', re-made as a fully animated 16:9 video (owner, 2026-12-13: all videos animated,
as colorful as possible). Reuses the approved script (script_v003) and narration (no new research, no TTS cost);
the approved narration is sped up x1.2 (~175 wpm, owner: "خوبه").

Every frame is drawn from the time t (modules/motion_short.py): live-face characters with arms, a spotlight
metaphor that grows, moves and finally splits into everyone's own spotlight, animated charts with the paper's
numbers (Gilovich, Medvec & Savitsky 2000: 46/23, 48/8, 51/37), word-synced captions, original music + SFX.

New files only: the approved render, script and audio stay untouched.

Run:
  python stories/spotlight_effect_animated.py sheet         -> visuals/contact_sheet_animated.png
  python stories/spotlight_effect_animated.py frame 12.3 40 -> visuals/frames_animated.png
  python stories/spotlight_effect_animated.py render        -> exports/spotlight-effect_animated_v1_16x9.mp4 (+ 720p preview)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules import motion_short as M  # noqa: E402

M.set_canvas("16:9")
from modules.motion_short import (ACCENT, CREAM, GOLD, INK, LIGHT, MOODS, Look, Word, actor, backdrop, backlight,  # noqa: E402
                                  blink, camera, caption_groups, captions, clamp, doc, e_back, e_in, e_io, e_out,
                                  e_spring, face_light, g, grade, heart_path, idle, kinetic, lerp, master, mix,
                                  mood_overlay, music_bed, particles, prog, pulse, read_wav, render_scenes, scene_key,
                                  still, text_w, txt, wob, write_wav)
from modules.common import read_json  # noqa: E402
from modules.illustration_kit import _wrap  # noqa: E402

W, H = M.W, M.H
ROOT = Path(__file__).resolve().parent.parent
VID = "spotlight-effect"
P = ROOT / "data" / "projects" / VID
MANIFEST = P / "audio" / "manifest_t120.json"
NARRATION = P / "audio" / "narration_t120.wav"
END_HOLD = 1.2
SRC_NOTE = "Gilovich, Medvec & Savitsky (2000), J. Personality & Social Psychology"

MAYA = Look("#a9c3d6", "#f0c4a0", "#3b2418", "long")
DEV = Look("#5f8f8b", "#8d5a3b", "#1c1410", "short")
PRIYA = Look("#d9a441", "#c68a5e", "#1f1611", "bun")
BOSS = Look("#7a6fa8", "#e3b48c", "#6b4a2b", "curly")
STUDENT = Look("#f2e6d8", "#e0ac86", "#3a2a20", "short")
YOU = Look("#3aa6a0", "#e9b48f", "#4a3426", "short")
COUNSELOR = Look("#6c9a8b", "#b07a55", "#2b1d16", "bun")
OBS = [Look("#8aa37b", "#f1c9a5", "#6b4a2b", "long"), Look("#c9736b", "#8d5a3b", "#1c1410", "curly"),
       Look("#5b6b8c", "#e3b48c", "#3b2418", "short"), Look("#d9a441", "#c68a5e", "#1f1611", "bun")]
STAIN = "#7a4a2a"
KEYWORDS = {"stain", "spotlight", "notice", "noticed", "half", "quarter", "twice", "loud", "quiet", "adjust", "enough",
            "inside", "own", "smaller", "dimmer", "regret", "tomorrow", "kindness", "alone", "haircut", "watched",
            "watching", "embarrassed", "proud", "everyone", "nobody", "measured", "kinder", "professional"}


# ======================================================================== timeline (approved narration x1.2)
class TL:
    def __init__(self) -> None:
        m = read_json(MANIFEST)
        self.duration = m["duration"] + END_HOLD
        self.segs = m["segments"]
        self.by_seg = [[Word(w["text"], w["start"], w["end"]) for w in m["words"] if w["paragraph"] == i]
                       for i in range(len(self.segs))]
        self.groups = caption_groups([Word(w["text"], w["start"], w["end"]) for w in m["words"]], max_chars=30, max_words=6)

    def w(self, seg: int, i: int) -> float:
        return self.by_seg[seg][min(i, len(self.by_seg[seg]) - 1)].start

    def we(self, seg: int, i: int) -> float:
        return self.by_seg[seg][min(i, len(self.by_seg[seg]) - 1)].end

    def s(self, seg: int) -> float:
        return self.segs[seg]["start"]

    def e(self, seg: int) -> float:
        return self.segs[seg]["end"]


_T: TL | None = None


def tl() -> TL:
    global _T
    if _T is None:
        _T = TL()
    return _T


HUD: list[str] = []


def hud(svg: str) -> str:
    """Add on-screen text to the current scene's overlay (outside the camera, so zooms never crop it)."""
    HUD.append(svg)
    return ""


def run_scene(fn, t: float) -> str:
    HUD.clear()
    body = fn(t)
    return body + "".join(HUD)


def talk(t: float, a: float, b: float, seed: float = 0) -> float:
    """Mouth flaps while a character's line is spoken (a..b)."""
    return 0.25 + 0.35 * abs(math.sin(t * 13 + seed)) if a <= t < b else 0.0


# ======================================================================== drawing helpers
def arm(x0: float, y0: float, a1: float, a2: float, s: float, p: Look, sleeve: bool = True) -> str:
    """Two-segment arm from the shoulder (x0, y0). Angles in degrees: 0 = down, 90 = right, -90 = left, 180 = up."""
    r1, r2 = math.radians(a1), math.radians(a2)
    ex, ey = x0 + math.sin(r1) * 92 * s, y0 + math.cos(r1) * 92 * s
    hx, hy = ex + math.sin(r2) * 82 * s, ey + math.cos(r2) * 82 * s
    up = p.shirt if sleeve else p.skin
    return (f'<path d="M{x0:.1f},{y0:.1f} L{ex:.1f},{ey:.1f}" stroke="{up}" stroke-width="{44 * s:.1f}" stroke-linecap="round"/>'
            f'<path d="M{x0:.1f},{y0:.1f} L{ex:.1f},{ey:.1f}" stroke="#000" stroke-opacity="0.08" stroke-width="{44 * s:.1f}" stroke-linecap="round"/>'
            f'<path d="M{ex:.1f},{ey:.1f} L{hx:.1f},{hy:.1f}" stroke="{p.skin}" stroke-width="{30 * s:.1f}" stroke-linecap="round"/>'
            f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="{19 * s:.1f}" fill="{p.skin}"/>')


def hand_pos(x0, y0, a1, a2, s) -> tuple[float, float]:
    r1, r2 = math.radians(a1), math.radians(a2)
    ex, ey = x0 + math.sin(r1) * 92 * s, y0 + math.cos(r1) * 92 * s
    return ex + math.sin(r2) * 82 * s, ey + math.cos(r2) * 82 * s


def person(p: Look, x: float, y: float, s: float, t: float, seed: float = 0, arms: tuple | None = (8, 4, 8, 4),
           stain_k: float = 0.0, print_: str = "", **face) -> str:
    """Actor + arms (left a1, a2, right a1, a2 as rest-relative angles) + optional coffee stain / shirt print."""
    f = idle(t, seed)
    f.update(face)
    body = actor(p, x, y, s, **f)
    yy = y - f.get("breath", 0) * 2.2 * s
    extra = ""
    if print_:
        extra += shirt_print(x, yy + 150 * s, s, print_)
    if stain_k > 0:
        extra += stain(x - 18 * s, yy + 150 * s, s, stain_k)
    if arms:
        la1, la2, ra1, ra2 = arms
        extra += arm(x - 90 * s, yy + 52 * s, -la1, -la2, s, p) + arm(x + 90 * s, yy + 52 * s, ra1, ra2, s, p)
    return body + extra


def shoulders(x, y, s, side: int) -> tuple[float, float]:
    return x + side * 90 * s, y + 52 * s


def stain(cx: float, cy: float, s: float, k: float) -> str:
    if k <= 0:
        return ""
    r = 42 * s * e_out(clamp(k))
    return (f'<path d="M{cx - r:.1f},{cy:.1f} q{r * .25:.1f},{-r:.1f} {r * 1.1:.1f},{-r * .85:.1f} q{r:.1f},{r * .1:.1f} {r * .95:.1f},{r:.1f} '
            f'q{-r * .1:.1f},{r * .9:.1f} {-r:.1f},{r * .85:.1f} q{-r:.1f},{r * .05:.1f} {-r * 1.05:.1f},{-r:.1f} z" fill="{STAIN}" opacity="0.88"/>'
            f'<circle cx="{cx + r * 1.0:.1f}" cy="{cy + r * 1.35:.1f}" r="{r * .22:.1f}" fill="{STAIN}" opacity="0.88"/>'
            f'<circle cx="{cx - r * .6:.1f}" cy="{cy + r * 1.3:.1f}" r="{r * .14:.1f}" fill="{STAIN}" opacity="0.88"/>')


def shirt_print(cx: float, cy: float, s: float, kind: str) -> str:
    """Big cartoon print on a T-shirt (no real person): 'singer' (embarrassing) or 'star' (proud)."""
    k = s * 0.55
    if kind == "singer":
        return (f'<circle cx="{cx}" cy="{cy - 10 * k}" r="{80 * k}" fill="#ff5fa2"/><circle cx="{cx}" cy="{cy + 8 * k}" r="{52 * k}" fill="#f1c9a5"/>'
                f'<circle cx="{cx - 18 * k}" cy="{cy}" r="{6 * k}" fill="{INK}"/><circle cx="{cx + 18 * k}" cy="{cy}" r="{6 * k}" fill="{INK}"/>'
                f'<ellipse cx="{cx}" cy="{cy + 32 * k}" rx="{13 * k}" ry="{9 * k}" fill="{INK}"/>'
                f'<rect x="{cx + 46 * k}" y="{cy + 16 * k}" width="{14 * k}" height="{64 * k}" fill="{INK}"/><circle cx="{cx + 53 * k}" cy="{cy + 12 * k}" r="{16 * k}" fill="#5a4f55"/>')
    return star(cx, cy, 70 * k, GOLD) + star(cx, cy, 44 * k, ACCENT)


def star(cx, cy, r, col, rot=0.0) -> str:
    pts = []
    for i in range(10):
        a = math.radians(rot - 90 + i * 36)
        rr = r if i % 2 == 0 else r * 0.45
        pts.append(f"{cx + rr * math.cos(a):.1f},{cy + rr * math.sin(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{col}"/>'


def mug(x: float, y: float, s: float, rot: float = 0, full: bool = True) -> str:
    b = (f'<rect x="{-28 * s}" y="{-36 * s}" width="{56 * s}" height="{70 * s}" rx="{10 * s}" fill="#f6f1ea" stroke="{INK}" stroke-width="{3 * s}"/>'
         f'<path d="M{28 * s},{-20 * s} q{26 * s},0 {22 * s},{22 * s} q{-4 * s},{18 * s} {-22 * s},{16 * s}" stroke="#f6f1ea" stroke-width="{9 * s}" fill="none"/>'
         f'<rect x="{-28 * s}" y="{-12 * s}" width="{56 * s}" height="{12 * s}" fill="{ACCENT}"/>')
    if full:
        b += f'<ellipse cx="0" cy="{-34 * s}" rx="{24 * s}" ry="{6 * s}" fill="{STAIN}"/>'
    return g(b, f"translate({x:.1f} {y:.1f}) rotate({rot:.1f})")


def steam(t: float, x: float, y: float, s: float = 1.0, op: float = 0.7) -> str:
    out = []
    for k in range(3):
        ph = (t * 0.6 + k / 3) % 1
        out.append(f'<path d="M{x + (k - 1) * 16 * s:.1f},{y - ph * 70 * s:.1f} q{10 * s},{-14 * s} 0,{-28 * s} q{-10 * s},{-14 * s} 0,{-28 * s}" '
                   f'stroke="#ffffff" stroke-width="{5 * s}" fill="none" stroke-linecap="round" opacity="{op * math.sin(math.pi * ph):.2f}"/>')
    return "".join(out)


def window(x, y, w, h, t, night: float = 0.0) -> str:
    sky1 = "#6cc3f0" if night < 0.5 else "#1b2457"
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{sky1}"/>',
           f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#ffd6a0" opacity="{0.35 * (1 - abs(night - 0.5) * 2) if 0 < night < 1 else 0:.2f}"/>']
    if night < 0.5:
        for k in range(3):
            cx = x + ((k * 170 + t * 14 * (k + 1)) % (w + 160)) - 80
            cy = y + 60 + k * 90
            out.append(f'<g opacity="0.95"><ellipse cx="{cx:.0f}" cy="{cy}" rx="60" ry="20" fill="#fff"/><ellipse cx="{cx + 30:.0f}" cy="{cy - 12}" rx="40" ry="22" fill="#fff"/></g>')
    else:
        out.append(f'<circle cx="{x + w * 0.72}" cy="{y + 80}" r="34" fill="#fff4d0"/><circle cx="{x + w * 0.72 + 14}" cy="{y + 72}" r="30" fill="#1b2457"/>')
        for k in range(6):
            out.append(f'<circle cx="{x + 30 + k * w / 6:.0f}" cy="{y + 40 + (k * 53) % (h - 80):.0f}" r="3" fill="#fff" opacity="{0.5 + 0.5 * math.sin(t * 3 + k):.2f}"/>')
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="none" stroke="#fff6ea" stroke-width="16"/>'
               f'<line x1="{x + w / 2}" y1="{y}" x2="{x + w / 2}" y2="{y + h}" stroke="#fff6ea" stroke-width="12"/>')
    return "".join(out)


def plant(x, y, s, t) -> str:
    out = [f'<path d="M{x - 40 * s},{y} L{x + 40 * s},{y} L{x + 30 * s},{y + 80 * s} L{x - 30 * s},{y + 80 * s} Z" fill="#e07a4f"/>']
    for k, a in enumerate((-40, -15, 10, 35, -60, 60)):
        a2 = a + 4 * math.sin(t * 1.3 + k)
        r = math.radians(a2)
        ln = (110 + 30 * (k % 3)) * s
        ex, ey = x + math.sin(r) * ln, y - math.cos(r) * ln
        out.append(f'<path d="M{x},{y} Q{(x + ex) / 2 - 12 * s},{(y + ey) / 2} {ex:.1f},{ey:.1f}" stroke="#3f9a5b" stroke-width="{16 * s}" stroke-linecap="round" fill="none"/>')
    return "".join(out)


def wall_clock(x, y, r, hours: float) -> str:
    ha = math.radians(hours % 12 * 30)
    ma = math.radians((hours * 60) % 60 * 6)
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fffaf0" stroke="{INK}" stroke-width="{r * 0.1:.1f}"/>'
            + "".join(f'<circle cx="{x + math.sin(math.radians(k * 30)) * r * .78:.1f}" cy="{y - math.cos(math.radians(k * 30)) * r * .78:.1f}" r="{r * .05:.1f}" fill="{INK}"/>' for k in range(12))
            + f'<line x1="{x}" y1="{y}" x2="{x + math.sin(ha) * r * .5:.1f}" y2="{y - math.cos(ha) * r * .5:.1f}" stroke="{INK}" stroke-width="{r * .1:.1f}" stroke-linecap="round"/>'
            f'<line x1="{x}" y1="{y}" x2="{x + math.sin(ma) * r * .75:.1f}" y2="{y - math.cos(ma) * r * .75:.1f}" stroke="{ACCENT}" stroke-width="{r * .06:.1f}" stroke-linecap="round"/>'
            f'<circle cx="{x}" cy="{y}" r="{r * .08:.1f}" fill="{INK}"/>')


def slide_screen(x, y, w, h, title: str, sub: str = "", badge: str = "", hl: str = "", crack: float = 0.0, t: float = 0.0) -> str:
    """Presentation screen: title + a mini weekly schedule; ``hl`` highlights a day (crack 0..1 cracks it)."""
    out = [f'<rect x="{x - 14}" y="{y - 14}" width="{w + 28}" height="{h + 28}" rx="18" fill="#2b2f3a"/>',
           f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#fffaf0"/>',
           txt(x + 40, y + 70, title, 46, INK, anchor="start")]
    if badge:
        out.append(f'<circle cx="{x + w - 60}" cy="{y + 55}" r="34" fill="{ACCENT}"/>' + txt(x + w - 60, y + 70, badge, 40, "#fff"))
    days = ["Mon", "Tue", "Wed", "Thursday", "Fri"]
    cw = (w - 80) / 5
    for i, d in enumerate(days):
        cx = x + 40 + i * cw
        is_hl = hl and d == hl
        fill = "#ffd98a" if is_hl else ["#a9d8f5", "#b9e7c9", "#ffd0b8", "#ffe6a6", "#d8c9f5"][i]
        out.append(f'<rect x="{cx + 6:.0f}" y="{y + 110}" width="{cw - 12:.0f}" height="{h - 150}" rx="12" fill="{fill}"/>')
        lab = d if is_hl else d[:3]
        if not is_hl:
            out.append(txt(cx + cw / 2, y + 160, lab, 30, INK))
            for k in range(2):
                out.append(f'<rect x="{cx + 22:.0f}" y="{y + 190 + k * 40}" width="{cw - 44:.0f}" height="16" rx="8" fill="#ffffff" opacity="0.8"/>')
    if hl:
        i = days.index(hl)
        cx = x + 40 + i * cw + cw / 2
        sh = wob(t, 3, 30) * 6 * crack
        out.append(g(txt(cx, y + 165, "Thu", 34, INK), f"translate({sh:.1f} 0)"))
        if crack > 0:
            pts = " ".join(f"{cx - 60 + k * 15:.0f},{y + 150 + (12 if k % 2 else -12) * crack:.0f}" for k in range(9))
            out.append(f'<polyline points="{pts}" stroke="{ACCENT}" stroke-width="6" fill="none" opacity="{crack:.2f}"/>')
    if sub:
        out.append(txt(x + w / 2, y + h - 18, sub, 26, "#7a6f66", weight=800))
    return "".join(out)


def table_front(y: float = 800, col: str = "#b77b52") -> str:
    return (f'<rect x="-40" y="{y}" width="{W + 80}" height="34" rx="12" fill="#d19a6c"/>'
            f'<rect x="-40" y="{y + 30}" width="{W + 80}" height="{H - y}" fill="{col}"/>'
            f'<rect x="-40" y="{y + 30}" width="{W + 80}" height="14" fill="#000" opacity="0.12"/>')


def laptop(x, y, s, glow: float = 1.0, back: bool = False) -> str:
    """Laptop on a table, seen from the presenter's side (back=True) or from the user's side."""
    if back:
        return (f'<path d="M{x - 90 * s},{y} L{x - 80 * s},{y - 120 * s} L{x + 80 * s},{y - 120 * s} L{x + 90 * s},{y} Z" fill="#c9ced8" stroke="#8a90a0" stroke-width="{4 * s}"/>'
                f'<circle cx="{x}" cy="{y - 62 * s}" r="{12 * s}" fill="#ffffff" opacity="0.8"/>')
    return (f'<rect x="{x - 100 * s}" y="{y - 130 * s}" width="{200 * s}" height="{125 * s}" rx="{8 * s}" fill="#2b2f3a"/>'
            f'<rect x="{x - 90 * s}" y="{y - 120 * s}" width="{180 * s}" height="{105 * s}" fill="#bfe3ff" opacity="{0.4 + 0.6 * glow:.2f}"/>'
            f'<rect x="{x - 120 * s}" y="{y - 6 * s}" width="{240 * s}" height="{14 * s}" rx="{6 * s}" fill="#8a90a0"/>')


def notepad(x, y, s, t, writing: float) -> str:
    out = [f'<rect x="{x - 70 * s}" y="{y - 20 * s}" width="{140 * s}" height="{100 * s}" rx="{6 * s}" fill="#fffbe6" transform="rotate(-8 {x} {y})"/>']
    for k in range(3):
        ln = 100 * s * clamp(writing * 3 - k)
        out.append(f'<line x1="{x - 55 * s}" y1="{y + k * 22 * s}" x2="{x - 55 * s + ln:.1f}" y2="{y + k * 22 * s - ln * 0.14:.1f}" stroke="#6b7fb0" stroke-width="{4 * s}"/>')
    return "".join(out)


def say(cx: float, cy: float, text: str, k: float, size: float = 40, tail: tuple[float, float] | None = None,
        fill: str = "#ffffff", col: str = INK, width_chars: int = 22, think: bool = False) -> str:
    """Speech bubble (or a dark 'inner voice' bubble with think=True) that pops in with k 0..1."""
    if k <= 0:
        return ""
    lines = _wrap(text, width_chars)
    w = max(text_w(l, size) for l in lines) + size * 1.4
    h = len(lines) * size * 1.25 + size * 0.9
    out = []
    if tail:
        tx, ty = tail
        if think:
            for f, r in ((0.45, 14), (0.75, 9)):
                out.append(f'<circle cx="{lerp(cx, tx, f):.1f}" cy="{lerp(cy + h / 2, ty, f):.1f}" r="{r}" fill="{fill}"/>')
        else:
            out.append(f'<path d="M{cx - 22},{cy + h / 2 - 4} L{tx},{ty} L{cx + 22},{cy + h / 2 - 4} Z" fill="{fill}"/>')
    out.append(f'<rect x="{cx - w / 2:.1f}" y="{cy - h / 2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{size * 0.7:.1f}" fill="{fill}" filter="url(#softshadow)"/>')
    for i, l in enumerate(lines):
        out.append(txt(cx, cy - h / 2 + size * 0.45 + (i + 0.85) * size * 1.25 - size * 0.25, l, size, col))
    sc = e_back(clamp(k))
    return g("".join(out), f"translate({cx:.1f} {cy:.1f}) scale({sc:.3f}) translate({-cx:.1f} {-cy:.1f})", opacity=min(1, k * 3))


def spot(t: float, cx: float, top: float, bottom: float, wt: float, wb: float, k: float, gid: str,
         col: str = "#fff2cf", dust: bool = True) -> str:
    """Volumetric spotlight cone with a floor pool and drifting dust (k 0..1 = brightness)."""
    if k <= 0:
        return ""
    fl = 0.93 + 0.07 * math.sin(t * 23) * math.sin(t * 7)  # slight flicker
    op = 0.55 * k * fl
    out = [f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{col}" stop-opacity="{op + 0.2:.2f}"/>'
           f'<stop offset="1" stop-color="{col}" stop-opacity="{op * 0.55:.2f}"/></linearGradient></defs>',
           f'<path d="M{cx - wt / 2:.1f},{top} L{cx + wt / 2:.1f},{top} L{cx + wb / 2:.1f},{bottom} L{cx - wb / 2:.1f},{bottom} Z" fill="url(#{gid})" style="mix-blend-mode:screen"/>',
           f'<ellipse cx="{cx:.1f}" cy="{bottom}" rx="{wb / 2:.1f}" ry="{wb / 9:.1f}" fill="{col}" opacity="{op:.2f}"/>']
    if dust:
        out.append(g(particles(t, 18, int(cx) % 97, (cx - wb / 3, top, wb / 1.5, bottom - top), col="#fff6dd", rmax=3, speed=12, opacity=0.7),
                     opacity=k))
    return "".join(out)


def lamp(cx: float, y: float, k: float, swing: float = 0.0) -> str:
    return g(f'<rect x="-6" y="-200" width="12" height="200" fill="#2a2d36"/>'
             f'<path d="M-60,40 L-34,-10 L34,-10 L60,40 Z" fill="#2a2d36"/><ellipse cx="0" cy="40" rx="58" ry="12" fill="#fff2cf" opacity="{0.2 + 0.8 * k:.2f}"/>',
             f"translate({cx:.1f} {y:.1f}) rotate({swing:.2f})")


def dim(k: float, col: str = "#0b0e1f") -> str:
    return f'<rect width="{W}" height="{H}" fill="{col}" opacity="{0.62 * k:.2f}"/>' if k > 0 else ""


def eye(x, y, s, open_: float = 1.0, gaze=(0, 0), col: str = "#ffffff") -> str:
    ry = 34 * s * max(0.05, open_)
    return (f'<ellipse cx="{x}" cy="{y}" rx="{56 * s}" ry="{ry:.1f}" fill="{col}" stroke="{INK}" stroke-width="{5 * s}"/>'
            + (f'<circle cx="{x + gaze[0] * 18 * s:.1f}" cy="{y + gaze[1] * 8 * s:.1f}" r="{min(22 * s, ry * 0.8):.1f}" fill="{INK}"/>' if open_ > 0.2 else ""))


def scribble(cx, cy, r, t, col="#3a2f55", op=1.0) -> str:
    """Dark 'inner voice' cloud with restless scribbles."""
    out = [f'<circle cx="{cx + dx * r:.0f}" cy="{cy + dy * r:.0f}" r="{rr * r:.0f}" fill="{col}"/>'
           for dx, dy, rr in [(-0.6, 0.1, 0.55), (0, -0.25, 0.7), (0.6, 0.05, 0.55), (0, 0.3, 0.5)]]
    pts = " ".join(f"{cx + 0.75 * r * math.sin(k * 1.7 + t * 5):.0f},{cy + 0.35 * r * math.cos(k * 2.3 + t * 4):.0f}" for k in range(14))
    out.append(f'<polyline points="{pts}" stroke="#ff8a5c" stroke-width="5" fill="none" stroke-linejoin="round"/>')
    return g("".join(out), opacity=op)


def card(x, y, w, h, k: float, fill: str = "#fffaf0", rot: float = 0) -> tuple[str, str]:
    """Card that rises in with k; returns (open tag content wrapper transform, background)."""
    dy = (1 - e_back(clamp(k))) * 120
    tf = f"translate(0 {dy:.1f}) rotate({rot:.2f} {x + w / 2:.0f} {y + h / 2:.0f})"
    return tf, f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="28" fill="{fill}" filter="url(#softshadow)"/>'


def title_tag(x, y, text: str, k: float, col: str = ACCENT, size: float = 44) -> str:
    if k <= 0:
        return ""
    w = text_w(text, size) + size * 1.2
    b = f'<rect x="{x - w / 2:.0f}" y="{y - size * 0.95:.0f}" width="{w:.0f}" height="{size * 1.4:.0f}" rx="{size * 0.7:.0f}" fill="{col}"/>' + txt(x, y, text, size, "#fff")
    return g(b, f"translate({x} {y}) scale({e_back(clamp(k)):.3f}) translate({-x} {-y})")


def bars(t: float, x: float, y: float, items: list[tuple[str, float, str, float]], hmax: float = 520,
         bw: float = 230, gap: float = 120, note: str = "") -> str:
    """Animated bar chart: (label, value %, color, time it grows). Values are the paper's numbers."""
    out = []
    base = y
    for i, (lab, v, col, t0) in enumerate(items):
        k = e_out(prog(t, t0, t0 + 0.9))
        bx = x + i * (bw + gap)
        h = hmax * v / 60 * k
        out.append(f'<rect x="{bx}" y="{base - h:.1f}" width="{bw}" height="{h:.1f}" rx="18" fill="{col}"/>')
        out.append(f'<rect x="{bx}" y="{base - h:.1f}" width="{bw * 0.3:.0f}" height="{h:.1f}" rx="18" fill="#ffffff" opacity="0.18"/>')
        if k > 0.02:
            out.append(txt(bx + bw / 2, base - h - 24, f"{round(v * k)}%", 72, INK, font="Anton", weight=400))
        out.append(txt(bx + bw / 2, base + 56, lab, 38, INK))
    out.append(f'<rect x="{x - 40}" y="{base}" width="{len(items) * (bw + gap) - gap + 80}" height="8" rx="4" fill="{INK}" opacity="0.7"/>')
    if note:
        out.append(txt(x + (len(items) * (bw + gap) - gap) / 2, base + 110, note, 24, "#6d5f55", weight=700))
    return "".join(out)


def walk_bob(t: float, moving: bool) -> float:
    return -abs(math.sin(t * 7.5)) * 10 if moving else 0.0


def icon_scissors(x, y, s, col=ACCENT) -> str:
    return (f'<g transform="translate({x} {y}) scale({s})"><circle cx="-18" cy="22" r="14" fill="none" stroke="{col}" stroke-width="7"/>'
            f'<circle cx="18" cy="22" r="14" fill="none" stroke="{col}" stroke-width="7"/><line x1="-10" y1="10" x2="22" y2="-34" stroke="{col}" stroke-width="7" stroke-linecap="round"/>'
            f'<line x1="10" y1="10" x2="-22" y2="-34" stroke="{col}" stroke-width="7" stroke-linecap="round"/></g>')


def room(t: float, mood: str = "day", screen: str = "", night: float = 0.0, clock: float | None = None,
         door: bool = False) -> str:
    """Office meeting room: colorful backdrop wall, window with clouds, plant, optional screen/clock/door."""
    out = [backdrop(mood, t), f'<rect y="690" width="{W}" height="{H - 690}" fill="{MOODS[mood]["shadow"]}" opacity="0.22"/>',
           f'<rect y="684" width="{W}" height="10" fill="#ffffff" opacity="0.35"/>',
           window(1420, 130, 380, 330, t, night)]
    out.append(plant(1330, 640, 0.9, t))
    for k, (fx, fc) in enumerate(((140, "#ffb48a"), (330, "#9be3c8"))):
        out.append(f'<rect x="{fx}" y="170" width="140" height="110" rx="8" fill="#fff6ea"/><rect x="{fx + 14}" y="184" width="112" height="82" rx="4" fill="{fc}"/>'
                   f'<circle cx="{fx + 50 + k * 20}" cy="{225}" r="22" fill="#ffffff" opacity="0.6"/>')
    if clock is not None:
        out.append(wall_clock(1220, 200, 62, clock))
    if door:
        out.append('<rect x="1130" y="300" width="250" height="420" rx="10" fill="#8a5d3f"/><rect x="1148" y="318" width="214" height="402" fill="#6f4a33"/>'
                   '<circle cx="1340" cy="530" r="12" fill="#f2c46b"/>' + txt(1255, 280, "MEETING ROOM 2", 26, "#ffffff", weight=900))
    if screen:
        out.append(screen)
    return "".join(out)


# ======================================================================== scenes (one per narration paragraph)
def s00_spill(t: float) -> str:
    T = tl()
    ts = T.w(0, 8)  # "spills"
    k_sp = prog(t, ts, ts + 0.5)
    x, y, s = 900, 470, 1.45
    rot = -95 * e_out(k_sp) + 6 * math.sin(t * 2)
    # right hand holds the mug in front of the chest; after the spill it jerks away
    ra1, ra2 = lerp(10, 40, e_out(k_sp)), lerp(-150, -60, e_out(k_sp))
    hx, hy = hand_pos(x + 90 * s, y + 52 * s, ra1, ra2, s)
    shock = e_out(prog(t, ts + 0.1, ts + 0.4))
    out = [room(t, "golden", door=True, clock=9.98),
           backlight(x, y, s, "golden"),
           person(MAYA, x, y, s, t, 1, arms=(10, 2, ra1, ra2), stain_k=prog(t, ts + 0.15, ts + 0.7),
                  smile=lerp(0.25, -0.5, shock), mouth_open=0.55 * shock, worry=shock, gaze=(0, lerp(0, 1, shock)),
                  nod=6 * shock),
           mug(hx, hy - 20 * s, s * 0.9, rot)]
    if 0 < k_sp < 1.4:  # coffee arc
        for k in range(9):
            f = clamp((t - ts) * 2.2 - k * 0.06)
            if 0 < f < 1:
                px = lerp(hx - 10, x - 18 * s, f) + math.sin(k) * 10
                py = lerp(hy - 50, y + 150 * s, f) - math.sin(math.pi * f) * 40
                out.append(f'<circle cx="{px:.0f}" cy="{py:.0f}" r="{12 - k * 0.6:.1f}" fill="{STAIN}"/>')
    ring = pulse(t, T.w(0, 16), 0.9)
    if ring > 0:
        out.append(f'<circle cx="{x - 18 * s}" cy="{y + 150 * s + 20}" r="{90 + 40 * ring:.0f}" fill="none" stroke="{ACCENT}" stroke-width="10" opacity="{ring:.2f}"/>')
    # 30-second countdown
    sec = max(0, 30 - int(t * 1.6))
    out.append(g(f'<rect x="60" y="60" width="300" height="120" rx="30" fill="{INK}" opacity="0.85"/>' + txt(210, 148, f"0:{sec:02d}", 84, GOLD, font="Anton", weight=400),
                 opacity=1 - prog(t, T.e(0), T.e(0) + 0.3)))
    hud(kinetic(t, T.w(0, 4), 960, 150, "HER FIRST BIG PRESENTATION", 70, "#fff", out_t=ts - 0.2))
    body = camera("".join(out), t, zoom=1.0 + 0.12 * e_io(prog(t, 0, ts)) + 0.18 * e_out(k_sp), cx=x - 20, cy=y + 160,
                  shake=8 * pulse(t, ts + 0.1, 0.5))
    return body


def s01_walk(t: float) -> str:
    T = tl()
    a = T.s(1)
    x = lerp(-250, 760, e_io(prog(t, a - 0.1, T.we(1, 3) + 0.3)))
    walking = t < T.we(1, 3) + 0.3
    s = 1.2
    y = 520 + walk_bob(t, walking)
    k_on = e_out(prog(t, T.w(1, 11), T.w(1, 11) + 0.35))
    glow = pulse(t, T.w(1, 13), 0.8)
    out = [room(t, "day", door=True, clock=10.0), dim(k_on),
           lamp(x, 0, k_on, swing=6 * math.sin(t * 1.6) * (1 - k_on)),
           spot(t, x, 30, 1000, 120, 620, k_on, "sp1"),
           person(MAYA, x, y, s, t, 2, arms=(8 + 10 * math.sin(t * 7.5) * walking, 4, 8 - 10 * math.sin(t * 7.5) * walking, 4),
                  stain_k=1, worry=0.6 + 0.4 * k_on, smile=-0.3, gaze=(0.6 if walking else 0, 0.6 * k_on))]
    if glow > 0:
        out.append(f'<circle cx="{x - 18 * s}" cy="{y + 150 * s}" r="{80 + 50 * glow:.0f}" fill="url(#glow)" opacity="{glow:.2f}"/>')
    tm = prog(t, T.w(1, 7), T.w(1, 9) + 0.5)
    if tm > 0:
        out.append(g(wall_clock(1660, 190, 80, 10 + tm * 10 / 60), opacity=min(1, tm * 4) * (1 - k_on * 0.6)))
        hud(kinetic(t, T.w(1, 7), 1660, 340, "10 MINUTES", 54, GOLD, out_t=T.w(1, 11)))
    hud(kinetic(t, T.w(1, 15), 960, 160, "THE ONLY THING ANYONE CAN SEE", 72, "#fff", out_t=T.e(1) + 0.4))
    return camera("".join(out), t, zoom=1.0 + 0.1 * k_on, cx=x, cy=560)


def s02_question(t: float) -> str:
    T = tl()
    out = [backdrop("plum", t), particles(t, 30, 3, (0, 0, W, H), col="#ffb36b", rmax=4, speed=10, opacity=0.4)]
    hud(kinetic(t, T.w(2, 1), 960, 190, "DID THEY NOTICE?", 120, "#fff", out_t=T.w(2, 19)))
    k_eyes = prog(t, T.w(2, 4), T.w(2, 7) + 0.4)
    shift = e_io(prog(t, T.w(2, 19), T.w(2, 21)))
    for i in range(6):
        ki = e_back(clamp(k_eyes * 6 - i))
        if ki <= 0:
            continue
        ex = 360 + i * 240 - shift * 220
        gz = (math.sin(t * 1.5 + i), 0.3 * math.cos(t + i))
        op = 1 - blink(t, i * 1.7)
        out.append(g(eye(ex, 470, 1.25 * ki, op, gz), opacity=1 - 0.5 * shift))
    qk = prog(t, T.w(2, 11), T.w(2, 11) + 0.4)
    if qk > 0:
        hud(kinetic(t, T.w(2, 11), 960 - shift * 220, 690, "HOW MANY ACTUALLY DID?", 64, GOLD, font="Nunito", out_t=T.w(2, 19)))
    mk = e_out(prog(t, T.w(2, 16), T.w(2, 17) + 0.6))
    if mk > 0:  # measuring tape under the eyes
        out.append(g(f'<rect x="300" y="560" width="{1320 * mk:.0f}" height="60" rx="10" fill="#ffd36b"/>'
                     + "".join(f'<rect x="{300 + k * 40}" y="560" width="5" height="{30 if k % 5 == 0 else 18}" fill="{INK}"/>' for k in range(int(33 * mk))),
                     f"translate({-shift * 220:.0f} 0)", opacity=1 - 0.6 * shift))
    if shift > 0:
        mx = lerp(2100, 1500, shift)
        out.append(backlight(mx, 560, 1.0, "plum") + person(MAYA, mx, 560, 1.0, t, 3, stain_k=1, worry=1, smile=-0.4, gaze=(-0.5, -0.5)))
        out.append(g(scribble(mx + 40, 250, 110, t), opacity=shift))
        hk = e_out(prog(t, T.w(2, 25), T.w(2, 25) + 0.5))
        out.append(g(heart_path(620, 600, 2.2 * hk + 0.01, fill="#ffb36b"), opacity=hk))
        hud(kinetic(t, T.w(2, 24), 640, 850, "A LOT KINDER", 90, GOLD))
    return camera("".join(out), t, zoom=1.04, cx=960, cy=540, shake=2)


def s03_moments(t: float) -> str:
    T = tl()
    out = [backdrop("day", t)]
    times = [T.w(3, 4), T.w(3, 11), T.w(3, 23)]
    labels = ["Your voice cracks", "Wrong wave", "Typo to the group"]
    for i, (t0, lab) in enumerate(zip(times, labels)):
        k = prog(t, t0 - 0.3, t0 + 0.3)
        if k <= 0:
            continue
        x0 = 90 + i * 600
        tf, bg = card(x0, 150, 540, 680, k, rot=(-2, 1.5, -1)[i])
        inner = [bg, f'<rect x="{x0 + 20}" y="170" width="500" height="520" rx="20" fill="{["#ffd0b8", "#b9e7c9", "#d8c9f5"][i]}"/>']
        lt = t - t0
        if i == 0:
            inner.append(person(YOU, x0 + 200, 430, 0.8, t, 4, mouth_open=0.5 + 0.3 * math.sin(t * 9), worry=clamp(lt), smile=-0.2))
            pts = " ".join(f"{x0 + 290 + k2 * 22:.0f},{400 + (math.sin(k2 * 1.4 + t * 9) * 18 if k2 < 5 else (40 if k2 % 2 else -40))}" for k2 in range(10))
            inner.append(f'<polyline points="{pts}" stroke="{ACCENT}" stroke-width="7" fill="none" stroke-linejoin="round"/>')
        elif i == 1:
            wav = math.sin(t * 9) * 25 * clamp(lt + 1)
            inner.append(person(OBS[2], x0 + 400, 500, 0.55, t, 5, smile=0.8, arms=(8, 4, 140, 170 + wav)))
            inner.append(person(YOU, x0 + 170, 440, 0.8, t, 6, smile=lerp(0.9, -0.3, clamp(lt - 1)), worry=clamp(lt - 1),
                                arms=(8, 4, 150, 175 + wav)))
        else:
            inner.append(f'<rect x="{x0 + 130}" y="200" width="280" height="460" rx="36" fill="#14161a"/><rect x="{x0 + 146}" y="216" width="248" height="428" rx="26" fill="{CREAM}"/>')
            inner.append(txt(x0 + 270, 262, "Team (12)", 26, "#2a2420"))
            sk = prog(t, t0 + 0.2, t0 + 0.6)
            inner.append(g(f'<rect x="{x0 + 170}" y="420" width="210" height="70" rx="22" fill="#cfe9d6"/>' + txt(x0 + 275, 465, "See you tomorow!", 22, "#2a2420"),
                           f"translate(0 {(1 - e_out(sk)) * 80:.0f})", opacity=sk))
            if lt > 0.9:
                pts = " ".join(f"{x0 + 296 + k2 * 9:.0f},{475 + (4 if k2 % 2 else -2)}" for k2 in range(9))
                inner.append(f'<polyline points="{pts}" stroke="#e53935" stroke-width="3" fill="none"/>')
        inner.append(txt(x0 + 270, 770, lab, 40, INK))
        out.append(g("".join(inner), tf))
    return camera("".join(out), t, zoom=1.03, cx=960 + 40 * math.sin(t * 0.3), cy=540)


def s04_spot_you(t: float) -> str:
    T = tl()
    a = T.w(4, 6)  # "switched"
    k = e_out(prog(t, a, a + 0.25))
    out = [backdrop("night", t), dim(0.4), lamp(960, 0, k, swing=10 * math.sin(t * 2) * (1 - k)),
           spot(t, 960, 40, 1000, 140, 760, k, "sp4"), backlight(960, 520, 1.3, "night", k),
           person(YOU, 960, 520, 1.3, t, 7, worry=k, smile=lerp(0.3, -0.4, k), gaze=(0, -0.3 * k), mouth_open=0.3 * pulse(t, a, 0.6))]
    for i in range(5):  # flashes of being looked at
        ek = prog(t, T.w(4, 9) + i * 0.1, T.w(4, 9) + i * 0.1 + 0.3)
        if ek > 0:
            ex = [260, 520, 1400, 1660, 960][i]
            out.append(eye(ex, [300, 820, 820, 300, 960][i] if i < 4 else 980, 0.8 * e_back(ek), 1 - blink(t, i), ((960 - ex) / 700, 0)))
    hud(kinetic(t, T.w(4, 5), 960, 160, "SPOTLIGHT", 130, ACCENT))
    return camera("".join(out), t, zoom=1.0 + 0.15 * e_io(prog(t, T.s(4), T.e(4))), cx=960, cy=560, shake=6 * pulse(t, a, 0.4))


def s05_present(t: float) -> str:
    T = tl()
    x, y, s = 1300, 470, 1.3
    g_up = e_io(prog(t, T.w(5, 21) - 0.3, T.w(5, 21) + 0.2))
    g_dn = e_io(prog(t, T.w(5, 35) - 0.2, T.w(5, 35) + 0.4))
    early = e_io(clamp(0.5 + 0.5 * math.sin(t * 2.2))) * (1 - prog(t, T.w(5, 17), T.w(5, 17) + 0.3))  # relaxed gestures before "But"
    lift = max(g_up * (1 - g_dn), early * 0.5)
    la1, la2 = lerp(-8, -100, lift), lerp(-4, -150, lift)
    sees = prog(t, T.w(5, 23), T.w(5, 23) + 0.3) * (1 - g_dn * 0.5)
    out = [room(t, "golden", screen=slide_screen(180, 110, 860, 520, "New schedule", "Maya, team meeting"))]
    out.append(backlight(x, y, s, "golden"))
    out.append(person(MAYA, x, y, s, t, 8, arms=(-la1, -la2, 10, 6), stain_k=1, smile=lerp(0.7, -0.2, sees), worry=sees,
                      gaze=(-0.8 * lift if sees < 0.5 else 0, lerp(0, 1, sees)), mouth_open=0.25 + 0.2 * math.sin(t * 11)))
    out.append(table_front(880, "#a86f4a"))
    ck = prog(t, T.w(5, 14), T.w(5, 14) + 0.4)
    for i in range(2):
        cki = e_back(clamp(ck * 2 - i))
        if cki > 0:
            out.append(g(f'<circle cx="0" cy="0" r="36" fill="#3fb97a"/><path d="M-16,0 l10,12 l20,-24" stroke="#fff" stroke-width="9" fill="none" stroke-linecap="round"/>',
                         f"translate({1640 + i * 90} 220) scale({cki:.2f})", opacity=1 - prog(t, T.w(5, 17), T.w(5, 17) + 0.4)))
    hud(kinetic(t, T.w(5, 12), 1680, 330, "PRACTICED TWICE", 46, "#fff", font="Nunito", out_t=T.w(5, 17)))
    return camera("".join(out), t, zoom=1.05 + 0.15 * e_io(prog(t, T.w(5, 17), T.w(5, 26))), cx=lerp(960, x - 100, prog(t, T.w(5, 17), T.w(5, 26))), cy=560)


def s06_slide4(t: float) -> str:
    T = tl()
    c = T.w(6, 5)
    crack = e_out(prog(t, c, c + 0.4)) * (1 - prog(t, T.w(6, 13), T.w(6, 16)))
    x, y, s = 1300, 470, 1.3
    out = [room(t, "golden", screen=slide_screen(180, 110, 860, 520, "New schedule", "", badge="4", hl="Thursday", crack=crack, t=t)),
           backlight(x, y, s, "golden"),
           person(MAYA, x, y, s, t, 9, arms=(100, 150, 10, 6) if t < T.w(6, 13) else (8, 4, 20, -160 + 20 * math.sin(t * 8)), stain_k=1,
                  mouth_open=0.3 + 0.25 * abs(math.sin(t * 12)) * (1 - prog(t, T.w(6, 13), T.w(6, 14))), worry=crack, smile=0.2 - crack,
                  tilt=-6 * crack),
           table_front(880, "#a86f4a")]
    if crack > 0:
        pts = " ".join(f"{x - 90 - k * 26:.0f},{y - 40 + (30 if k % 2 else -30) * crack:.0f}" for k in range(8))
        out.append(f'<polyline points="{pts}" stroke="{ACCENT}" stroke-width="9" fill="none" stroke-linejoin="round"/>')
    hud(kinetic(t, T.w(6, 9), 610, 760, '"THURSDAY."', 84, ACCENT, out_t=T.w(6, 13)))
    pk = prog(t, T.w(6, 14), T.w(6, 16) + 0.3)
    if 0 < pk < 1:
        out.append(f'<circle cx="{x - 80 - 60 * pk:.0f}" cy="{y - 70:.0f}" r="{20 + 30 * pk:.0f}" fill="#ffffff" opacity="{0.6 * (1 - pk):.2f}"/>')
    zoom = 1.1 + 0.25 * e_out(prog(t, c - 0.2, c + 0.3)) - 0.2 * e_io(prog(t, T.w(6, 17), T.e(6)))
    return camera("".join(out), t, zoom=zoom, cx=lerp(700, x - 200, e_out(prog(t, c, c + 0.5))), cy=430, shake=7 * pulse(t, c, 0.5))


def meeting_table(t: float, mood: str, faces: dict | None = None, maya: bool = False, extras: str = "", night: float = 0.0,
                  stain_k: float = 1.0, seat_k: tuple = (1, 1, 1)) -> str:
    """The meeting seen from the room: Priya (notes), Dev (laptop), the manager; Maya optional at the right."""
    faces = faces or {}
    out = [room(t, mood, night=night, screen=slide_screen(560, 90, 640, 400, "New schedule", badge="4"))]
    seats = [(PRIYA, 420, 11), (DEV, 960, 12), (BOSS, 1500, 13)]
    for (p, x, seed), k in zip(seats, seat_k):
        if k <= 0:
            continue
        f = dict(smile=0.4)
        f.update(faces.get(p.shirt, {}))
        dx = f.pop("dx", 0)
        out.append(g(backlight(x + dx, 560, 0.95, mood, 0.6) + person(p, x + dx, 560, 0.95, t, seed, arms=f.pop("arms", (10, 30, 10, 30)), **f), opacity=k))
    if maya:
        out.append(person(MAYA, 1750, 600, 0.9, t, 14, stain_k=stain_k, worry=0.8, smile=-0.2))
    out.append(table_front(780))
    out.append(notepad(470, 860, 1.0, t, faces.get("write", 0)))
    out.append(laptop(960, 880, 1.0, 1.0))
    out.append(f'<rect x="1440" y="840" width="160" height="40" rx="8" fill="#f6f1ea"/>' + mug(1640, 830, 0.8))
    out.append(extras)
    return "".join(out)


def s07_scan(t: float) -> str:
    T = tl()
    tgt = [(T.s(7), 960, 1.0), (T.w(7, 5), 420, 1.55), (T.w(7, 12), 960, 1.55), (T.w(7, 27), 1500, 1.55)]
    cx, z = tgt[0][1], tgt[0][2]
    for i in range(1, len(tgt)):
        k = e_io(prog(t, tgt[i][0] - 0.5, tgt[i][0] + 0.2))
        cx, z = lerp(cx, tgt[i][1], k), lerp(z, tgt[i][2], k)
    para = e_io(prog(t, T.w(7, 10), T.e(7)))
    faces = {PRIYA.shirt: dict(gaze=(0, 1), smile=0.1, arms=(10, 30, 20, -60 + 15 * math.sin(t * 9))),
             DEV.shirt: dict(gaze=(0, 1), smile=0.2 + 0.3 * math.sin(t * 0.7), arms=(10, 40, 10, 40 + 10 * math.sin(t * 12))),
             BOSS.shirt: dict(smile=0.4 + 0.4 * prog(t, T.w(7, 29), T.w(7, 29) + 0.4), happy_eyes=0.0, gaze=(0.6, 0)),
             "write": clamp((t - T.w(7, 6)) / 2.0)}
    bub = (say(420, 260, "Writing what?", prog(t, T.w(7, 10), T.w(7, 10) + 0.3), 44, (470, 400), fill="#2a2340", col="#fff", think=True)
           + say(960, 250, "Is he texting someone about her?", prog(t, T.w(7, 21), T.w(7, 21) + 0.3), 40, (960, 400), fill="#2a2340", col="#fff", think=True, width_chars=18)
           + say(1500, 260, "A sorry-for-you smile?", prog(t, T.w(7, 33), T.w(7, 33) + 0.3), 42, (1500, 400), fill="#2a2340", col="#fff", think=True, width_chars=14))
    body = meeting_table(t, "teal" if para > 0.5 else "day", faces, extras=bub) + mood_overlay("plum", para * 0.8)
    face_glow = face_light(960, 560, 0.95, 0.5)
    return camera(body + face_glow, t, zoom=z, cx=cx, cy=470, shake=2 + 3 * para)


def s08_ends(t: float) -> str:
    T = tl()
    out = [room(t, "dusk", screen=slide_screen(560, 90, 640, 400, "Thanks!", badge=""))]
    leave = [T.w(8, 6), T.w(8, 6) + 0.6, T.w(8, 6) + 1.2]
    for (p, x0, seed), lt in zip([(PRIYA, 420, 11), (DEV, 960, 12), (BOSS, 1500, 13)], leave):
        k = e_in(prog(t, lt, lt + 1.6))
        x = lerp(x0, 2300, k)
        moving = 0 < k < 1
        thanks = prog(t, T.w(8, 4), T.w(8, 4) + 0.3) * (1 - prog(t, lt, lt + 0.4))
        out.append(person(p, x, 560 + walk_bob(t + seed, moving) - 40 * prog(t, lt - 0.4, lt), 0.95, t, seed, smile=0.6,
                          arms=(8 + 12 * math.sin(t * 7.5) * moving, 4, 8 - 12 * math.sin(t * 7.5) * moving, 4)))
        out.append(say(x0, 300, '"Thanks!"', thanks, 40, (x0, 420)))
    out.append(person(MAYA, 1750, 600, 0.9, t, 14, stain_k=1, worry=0.7, smile=-0.1, gaze=(-1, 0.2)))
    out.append(table_front(780))
    hud(kinetic(t, T.w(8, 8), 960, 905, "NOBODY MENTIONS THE STAIN.", 66, "#fff", out_t=T.w(8, 12) + 1.2))
    sk = prog(t, T.w(8, 16), T.w(8, 16) + 0.5)
    if sk > 0:
        out.append(g(scribble(1600, 250, 120, t), opacity=sk))
        hud(kinetic(t, T.w(8, 16), 1600, 450, "...they wouldn't say it to her face", 34, "#fff", font="Nunito"))
    z = 1.0 + 0.35 * e_io(prog(t, T.w(8, 12), T.e(8)))
    return camera("".join(out), t, zoom=z, cx=lerp(960, 1650, e_io(prog(t, T.w(8, 12), T.e(8)))), cy=470)


def s09_day(t: float) -> str:
    T = tl()
    hrs = 12.5 + 2.5 * e_io(prog(t, T.w(9, 7) - 0.3, T.w(9, 8) + 0.6)) + 4 * e_io(prog(t, T.w(9, 15) - 0.3, T.w(9, 16) + 0.5))
    night = e_io(prog(t, T.w(9, 15) - 0.3, T.w(9, 16) + 0.5))
    mood = "golden" if night < 0.5 else "night"
    x, y, s = 700, 500, 1.15
    eating = t < T.w(9, 7)
    texting = t >= T.w(9, 17)
    out = [room(t, mood, night=night, clock=hrs), mood_overlay("dusk", 1 - abs(night - 0.5) * 2)]
    out.append(backlight(x, y, s, mood))
    arms = (10, 4, 15, -150 + 15 * math.sin(t * 3)) if eating else ((40, -120, 40, -130) if texting else (25, 60, 25, 60))
    out.append(person(MAYA, x, y, s, t, 15, arms=arms, stain_k=1, worry=0.5 + 0.5 * (not eating), smile=-0.2,
                      gaze=(0.4, 1) if texting else (0, 0.4), mouth_open=0.3 * abs(math.sin(t * 6)) * eating))
    if texting:
        out.append(face_light(x, y, s, 0.6))
    out.append(table_front(820, "#9b6a48"))
    if eating:
        out.append(f'<path d="M{x + 60},{y + 110} l60,-14 l-10,36 z" fill="#f4d58d" stroke="#b5894a" stroke-width="4"/>')
    rk = prog(t, T.w(9, 10), T.w(9, 10) + 0.4) * (1 - prog(t, T.w(9, 15), T.w(9, 15) + 0.4))
    if rk > 0:  # replay loop of slide four over her head
        rot = (t * 160) % 360
        out.append(g(f'<circle cx="0" cy="0" r="110" fill="#fffaf0"/>' + txt(0, 28, "4", 90, ACCENT, font="Anton", weight=400)
                     + f'<path d="M-130,0 A130,130 0 1 1 0,130" stroke="{ACCENT}" stroke-width="12" fill="none" transform="rotate({rot:.0f})"/>'
                     + f'<polygon points="0,112 0,148 -28,130" fill="{ACCENT}" transform="rotate({rot:.0f})"/>',
                     f"translate({x + 330} 230) scale({e_back(rk):.2f})"))
        hud(kinetic(t, T.w(9, 12), x + 330, 430, "REPLAYING", 50, "#fff"))
    if texting:  # chat card to Jess
        msg = "I think I embarrassed myself in front of the whole team."
        n = int(len(msg) * prog(t, T.w(9, 22), T.we(9, 32)))
        ck = e_back(prog(t, T.w(9, 17), T.w(9, 17) + 0.4))
        lines = _wrap(msg[:n], 24)
        chat = [f'<rect x="1180" y="160" width="560" height="620" rx="44" fill="#14161a"/><rect x="1196" y="176" width="528" height="588" rx="32" fill="{CREAM}"/>',
                f'<rect x="1196" y="176" width="528" height="96" rx="32" fill="#ebe3d8"/>', f'<circle cx="1260" cy="224" r="28" fill="#ff8a5c"/>',
                txt(1260, 236, "J", 32, "#fff"), txt(1306, 236, "Jess", 36, "#2a2420", anchor="start")]
        if lines:
            bh = 30 + len(lines) * 44
            chat.append(f'<rect x="{1300}" y="{560 - bh}" width="400" height="{bh}" rx="24" fill="#cfe9d6"/>')
            for i, l in enumerate(lines):
                chat.append(txt(1320, 560 - bh + 52 + i * 44, l, 32, "#2a2420", anchor="start"))
        out.append(g("".join(chat), f"translate(1460 470) scale({ck:.3f}) translate(-1460 -470)"))
    hud(kinetic(t, T.w(9, 7), 1500, 640 if not texting else 900, "3:00 PM", 70, GOLD, out_t=T.w(9, 15)))
    return camera("".join(out), t, zoom=1.04 + 0.04 * math.sin(t * 0.4), cx=960, cy=540)


def s10_cant_see(t: float) -> str:
    T = tl()
    k = e_io(prog(t, T.s(10), T.w(10, 9) + 0.5))
    out = [room(t, "night"), dim(0.9, "#05060f")]
    for (p, x, seed) in [(PRIYA, 420, 11), (DEV, 960, 12), (BOSS, 1500, 13)]:
        out.append(g(person(p, x, 560, 0.95, t, seed, smile=0.2, arms=(10, 30, 10, 30)), opacity=0.35 + 0.15 * k))
    out.append(spot(t, 1750, 20, 980, 100, 420, 1.0, "sp10"))
    out.append(person(MAYA, 1750, 600, 0.9, t, 14, stain_k=1, worry=1, smile=-0.3, gaze=(0, 0.6)))
    out.append(table_front(780, "#4a3326"))
    out.append(laptop(960, 880, 1.0, 1.0))
    q = prog(t, T.w(10, 14), T.w(10, 14) + 0.35)
    if q > 0:
        out.append(f'<circle cx="960" cy="820" r="{120 + 10 * math.sin(t * 5):.0f}" fill="url(#glow)" opacity="{0.8 * q:.2f}"/>')
        hud(kinetic(t, T.w(10, 14), 960, 720, "?", 150, GOLD))
    hud(kinetic(t, T.w(10, 2), 760, 200, "WHAT MAYA CAN'T SEE", 84, "#fff"))
    return camera("".join(out), t, zoom=lerp(2.0, 1.0, k), cx=lerp(1700, 960, k), cy=lerp(420, 540, k))


def s11_study(t: float) -> str:
    T = tl()
    st_b, st_c = T.w(11, 17) - 0.2, T.w(11, 45) - 0.2
    out = [backdrop("day" if t >= st_b else "paper", t)]
    if t < st_b:  # the paper card
        k = prog(t, T.s(11) - 0.1, T.s(11) + 0.5)
        tf, bg = card(460, 160, 1000, 640, k)
        inner = [bg, txt(960, 330, "2000", 150, ACCENT, font="Anton", weight=400),
                 txt(960, 450, "Thomas Gilovich", 50, INK), txt(960, 520, "Victoria Medvec", 50, INK), txt(960, 590, "Kenneth Savitsky", 50, INK),
                 txt(960, 690, "Journal of Personality and Social Psychology", 30, "#7a6f66", weight=800)]
        for i, wi in enumerate((3, 5, 8)):
            hk = pulse(t, T.w(11, wi), 0.6)
            if hk > 0:
                inner.append(f'<rect x="700" y="{405 + i * 70}" width="520" height="62" rx="12" fill="{GOLD}" opacity="{0.35 * hk:.2f}"/>')
        out.append(g("".join(inner), tf))
        hud(kinetic(t, T.w(11, 10), 960, 905, "PUT TO THE TEST", 70, INK, stroke="#fff"))
    elif t < st_c:  # the T-shirt lands on the student
        lk = e_out(prog(t, T.w(11, 24), T.w(11, 25) + 0.4))
        emb = prog(t, T.w(11, 39), T.w(11, 39) + 0.4)
        out.append(backlight(960, 500, 1.4, "day"))
        out.append(person(STUDENT, 960, 500, 1.4, t, 16, print_="singer" if lk > 0.95 else "", smile=lerp(0.3, -0.4, emb), worry=emb,
                          blush=0.35 + 0.5 * emb, gaze=(0, 0.6 * emb)))
        if lk < 1:  # flying shirt
            fy = lerp(-300, 640, lk)
            out.append(g(f'<path d="M-150,0 L-60,-40 Q0,-10 60,-40 L150,0 L210,90 L150,130 L140,330 L-140,330 L-150,130 L-210,90 Z" fill="#ffffff" stroke="{INK}" stroke-width="5"/>'
                         + shirt_print(0, 150, 1.6, "singer"), f"translate(960 {fy:.0f}) rotate({(1 - lk) * 25:.1f})"))
        hud(kinetic(t, T.w(11, 28), 960, 140, "A BIG PICTURE OF A SINGER", 70, INK, stroke="#fff"))
        hud(kinetic(t, T.w(11, 39), 1450, 330, "EMBARRASSED", 54, ACCENT, stroke="#fff", sw=10))
    else:  # walks into a room of observers, stays a moment, leaves
        xs = [560, 860, 1160, 1460]
        out.append(room(t, "day"))
        for i, (p, x) in enumerate(zip(OBS, xs)):
            out.append(person(p, x, 600, 0.75, t, 20 + i, smile=0.4, arms=(10, 30, 10, 30), gaze=(math.sin(t + i) * 0.5, 0)))
        w_in = e_io(prog(t, T.w(11, 47) - 0.2, T.w(11, 49) + 0.4))
        w_out = e_in(prog(t, T.w(11, 62), T.w(11, 63) + 0.8))
        sx = lerp(-200, 960, w_in) + w_out * 1300
        moving = (0 < w_in < 1) or (0 < w_out < 1)
        out.append(person(STUDENT, sx, 470 + walk_bob(t, moving), 1.05, t, 16, print_="singer", worry=0.8, smile=-0.3, blush=0.8,
                          arms=(8 + 12 * math.sin(t * 7.5) * moving, 4, 8 - 12 * math.sin(t * 7.5) * moving, 4)))
        out.append(table_front(820))
        hud(kinetic(t, T.w(11, 58), 960, 150, "ONLY A MOMENT", 70, "#fff"))
    return camera("".join(out), t, zoom=1.03, cx=960 + 20 * math.sin(t * 0.35), cy=540)


def s12_ask(t: float) -> str:
    T = tl()
    xs = [560, 860, 1160, 1460]
    out = [room(t, "day")]
    for i, (p, x) in enumerate(zip(OBS, xs)):
        out.append(person(p, x, 600, 0.75, t, 20 + i, smile=0.3, arms=(10, 30, 10, 30), worry=0.3, gaze=(0, -0.5)))
        qk = prog(t, T.w(12, 3) + i * 0.15, T.w(12, 3) + i * 0.15 + 0.35)
        hud(kinetic(t, T.w(12, 3) + i * 0.15, x, 390 - 10 * math.sin(t * 3 + i), "?", 110, GOLD) if qk > 0 else "")
    out.append(table_front(820))
    hud(kinetic(t, T.w(12, 4), 960, 170, "WHO WAS ON YOUR SHIRT?", 80, "#fff"))
    return camera("".join(out), t, zoom=1.05 + 0.08 * e_io(prog(t, T.s(12), T.e(12))), cx=960, cy=520)


def s13_guess(t: float) -> str:
    T = tl()
    h_k, e_k = prog(t, T.w(13, 6), T.w(13, 6) + 0.3), prog(t, T.w(13, 7), T.w(13, 7) + 0.3)
    out = [backdrop("golden", t)]
    hud(kinetic(t, T.s(13), 960, 170, "TAKE A GUESS", 90, "#fff"))
    for i in range(6):
        x = 360 + i * 240
        lit = (i < 3 and h_k > 0) or e_k > 0
        kk = e_k if i >= 3 else h_k
        if lit:
            out.append(f'<circle cx="{x}" cy="560" r="{110 * e_back(kk):.0f}" fill="{ACCENT}" opacity="0.85"/>')
        p = [PRIYA, DEV, BOSS, OBS[0], OBS[1], OBS[2]][i]
        out.append(person(p, x, 560, 0.55, t, 30 + i, arms=None, smile=0.4, gaze=(0, 0)))
    out.append(table_front(800, "#a86f4a"))
    hud(kinetic(t, T.w(13, 6), 700, 905, "HALF?", 100, "#fff"))
    hud(kinetic(t, T.w(13, 7), 1250, 905, "EVERYONE?", 100, GOLD))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s14_result1(t: float) -> str:
    T = tl()
    out = [backdrop("paper", t), txt(960, 120, "Study 1: the embarrassing T-shirt", 54, INK)]
    out.append(bars(t, 560, 820, [("They guessed", 46, ACCENT, T.w(14, 2)), ("Actually noticed", 23, "#2ba59a", T.w(14, 6))],
                    note=SRC_NOTE + ", Study 1"))
    tk = prog(t, T.w(14, 14), T.w(14, 14) + 0.35)
    if tk > 0:
        out.append(f'<path d="M1080,330 Q1260,250 1330,520" stroke="{INK}" stroke-width="8" fill="none" stroke-dasharray="14 12" opacity="{tk:.2f}"/>')
        hud(kinetic(t, T.w(14, 14), 1550, 420, "2×", 200, ACCENT))
    return camera("".join(out), t, zoom=1.02 + 0.04 * e_io(prog(t, T.s(14), T.e(14))), cx=960, cy=540)


def coffee_corner(t: float, mood: str = "sunrise") -> str:
    out = [backdrop(mood, t), f'<rect y="690" width="{W}" height="{H - 690}" fill="{MOODS[mood]["shadow"]}" opacity="0.22"/>',
           window(160, 130, 420, 330, t)]
    # coffee machine
    out.append('<rect x="1380" y="380" width="260" height="380" rx="24" fill="#3b3f4c"/><rect x="1410" y="410" width="200" height="90" rx="12" fill="#5d6272"/>'
               f'<circle cx="1470" cy="455" r="18" fill="{ACCENT}"/><circle cx="1530" cy="455" r="18" fill="#7fd1ae"/>'
               '<rect x="1470" y="560" width="80" height="30" fill="#2a2d36"/>' + mug(1510, 690, 0.9) + steam(t, 1510, 640, 0.9))
    out.append('<rect x="-40" y="760" width="2000" height="40" fill="#d19a6c"/><rect x="-40" y="800" width="2000" height="300" fill="#b77b52"/>')
    return "".join(out)


def s15_coffee(t: float) -> str:
    T = tl()
    x, y, s = 760, 470, 1.25
    dk = e_io(prog(t, T.w(15, 17) - 0.1, T.w(15, 17) + 1.2))
    dx = lerp(2200, 1380, dk)
    out = [coffee_corner(t), backlight(x, y, s, "sunrise"),
           person(MAYA, x, y, s, t, 40, arms=(10, -120, 10, -120), smile=0.2, worry=0.3, gaze=(lerp(0, 1, dk), 0.2))]
    out.append(mug(x, y + 118 * s, s * 0.85) + steam(t, x, y + 70 * s, s * 0.8))
    out.append(person(DEV, dx, 470 + walk_bob(t, 0 < dk < 1), 1.2, t, 41, smile=0.6, gaze=(-1, 0)))
    hud(kinetic(t, T.s(15), 960, 140, "THE NEXT MORNING", 80, "#fff", out_t=T.w(15, 17)))
    hud(kinetic(t, T.w(15, 12), 760, 905, "BOTH HANDS THIS TIME", 50, GOLD, font="Nunito", out_t=T.w(15, 17)))
    return camera("".join(out), t, zoom=1.08, cx=lerp(900, 1050, dk), cy=520)


def two_shot(t: float, maya: dict, dev: dict, mood: str = "sunrise", extra: str = "") -> str:
    return (coffee_corner(t, mood) + backlight(640, 470, 1.25, mood) + backlight(1300, 470, 1.25, mood)
            + person(MAYA, 640, 470, 1.25, t, 40, **maya) + person(DEV, 1300, 470, 1.25, t, 41, **dev) + extra)


def s16_sorry(t: float) -> str:
    T = tl()
    a, b = T.w(16, 6), T.we(16, 13)
    cringe = prog(t, T.w(16, 12), T.w(16, 12) + 0.4)
    lines = [("Sorry about yesterday.", 6), ("The coffee stain.", 9), ("Very professional.", 12)]
    bub = ""
    for i, (l, wi) in enumerate(lines):
        bub += say(330, 200 + i * 115, l, prog(t, T.w(16, wi), T.w(16, wi) + 0.3), 42, (520, 360) if i == 2 else None)
    body = two_shot(t, dict(arms=(10, -120, 10, -120), smile=lerp(0.2, 0.6, cringe), worry=0.6, blush=0.4 + 0.5 * cringe,
                            mouth_open=talk(t, a, b), gaze=(0.5, 0.3 * cringe), happy_eyes=0),
                    dict(smile=0.5, gaze=(-1, 0), arms=(8, 4, 30, -110)), extra=mug(640, 470 + 118 * 1.25, 1.05) + bub)
    return camera(body, t, zoom=1.12, cx=lerp(800, 900, prog(t, T.s(16), T.e(16))), cy=480)


def s17_what(t: float) -> str:
    T = tl()
    a = T.w(17, 5)
    hit = e_out(prog(t, a, a + 0.3))
    body = two_shot(t, dict(arms=(10, -120, 10, -120), smile=0.3, worry=0.5, mouth_open=0.45 * prog(t, a + 0.5, a + 0.8), gaze=(0.6, 0)),
                    dict(smile=-0.1, worry=0.8, tilt=-10 * e_out(prog(t, T.w(17, 4), T.w(17, 4) + 0.4)), mouth_open=talk(t, a, T.we(17, 6), 2),
                         gaze=(-0.8, 0), arms=(8, 4, 30, -110)),
                    extra=mug(640, 470 + 118 * 1.25, 1.05) + say(1360, 170, '"What stain?"', hit, 62, (1320, 330))
                    + "".join(kinetic(t, a + 0.15 * i, 1560 + 80 * i, 330 - 30 * i, "?", 90, GOLD) for i in range(2)))
    return camera(body, t, zoom=1.0 + 0.4 * hit, cx=lerp(960, 1300, hit), cy=lerp(520, 420, hit), shake=6 * pulse(t, a, 0.4))


def s18_haircut(t: float) -> str:
    T = tl()
    laugh = 1 - prog(t, T.w(18, 7), T.w(18, 8))
    touch = e_io(prog(t, T.w(18, 10) - 0.3, T.w(18, 10) + 0.2)) * (1 - prog(t, T.w(18, 18), T.w(18, 19)))
    body = [coffee_corner(t, "golden"), backlight(640, 470, 1.15, "golden"), backlight(1000, 470, 1.15, "golden")]
    body.append(person(MAYA, 560, 480, 1.15, t, 40, arms=(10, -120, 10, -120), smile=0.6, gaze=(0.8, 0)))
    body.append(mug(560, 480 + 118 * 1.15, 1.0))
    body.append(person(DEV, 1000, 470, 1.2, t, 41, smile=0.9, happy_eyes=laugh, mouth_open=0.5 * laugh * abs(math.sin(t * 9)),
                       blush=0.4 + 0.4 * laugh, arms=(8, 4, lerp(8, 150, touch), lerp(4, -150, touch)), tilt=4 * laugh * math.sin(t * 8),
                       gaze=(-0.6, 0)))
    # flashback inset: Dev in yesterday's meeting, under his own spotlight
    ik = prog(t, T.w(18, 18) - 0.3, T.w(18, 18) + 0.2)
    if ik > 0:
        stage2 = prog(t, T.w(18, 29), T.w(18, 29) + 0.4)
        inset = [f'<rect x="0" y="0" width="620" height="480" rx="30" fill="#1d1840"/>',
                 spot(t, 310, 0, 470, 70, 360, 1.0, "sp18"),
                 person(DEV, 310, 230, 0.75, t, 42, worry=0.9, smile=-0.2, gaze=(0, 1) if stage2 > 0.5 else (0, -0.4),
                        arms=(10, 30, 10, 30)),
                 f'<rect x="0" y="400" width="620" height="80" fill="#8a5d3f"/>']
        if stage2 < 0.5:
            inset.append(icon_scissors(470, 120, 1.2))
            for i in range(4):
                ex = [70, 160, 470, 560][i]
                inset.append(eye(ex, [300, 120, 260, 360][i], 0.45, 1 - blink(t, i), ((310 - ex) / 300, 0)))
        else:
            inset.append(laptop(310, 460, 0.9, 1.0) + say(470, 90, '"I was next."', prog(t, T.w(18, 39), T.w(18, 39) + 0.3), 36))
        inset.append(f'<rect x="0" y="0" width="620" height="480" rx="30" fill="none" stroke="#ffffff" stroke-width="12"/>')
        inset.append(txt(310, 540, "Yesterday, Dev's view", 32, "#fff", stroke=INK, sw=8))
        body.append(g("".join(inset), f"translate(1240 120) scale({e_back(ik):.3f})"))
    hud(kinetic(t, T.w(18, 10), 1000, 905, "A HAIRCUT. WAY TOO SHORT.", 56, "#fff", out_t=T.w(18, 18) + 0.4))
    return camera("".join(body), t, zoom=1.04, cx=960, cy=540)


def s19_never(t: float) -> str:
    T = tl()
    k = prog(t, T.w(19, 3), T.w(19, 3) + 0.6)
    body = (coffee_corner(t, "golden") + backlight(760, 470, 1.4, "golden")
            + person(MAYA, 760, 470, 1.4, t, 40, arms=(10, -120, 10, -120), smile=lerp(0.2, 0.9, k), happy_eyes=k, worry=0.3 * (1 - k),
                     gaze=(0.8, -0.2), tilt=6 * k) + mug(760, 470 + 118 * 1.4, 1.2)
            + say(1350, 300, "...his haircut?", prog(t, T.w(19, 4), T.w(19, 4) + 0.3), 52, (1000, 380), think=True))
    hud(kinetic(t, T.w(19, 2), 960, 905, "SHE HADN'T NOTICED AT ALL", 70, GOLD))
    return camera(body, t, zoom=1.2, cx=900, cy=460)


def s20_study2(t: float) -> str:
    T = tl()
    out = [backdrop("sunrise", t)]
    proud = prog(t, T.w(20, 19), T.w(20, 19) + 0.4)
    out.append(backlight(430, 500, 1.15, "sunrise"))
    out.append(person(STUDENT, 430, 500, 1.15, t, 50, print_="star", smile=lerp(0.4, 1, proud), happy_eyes=proud, tilt=-4 * proud,
                      arms=(lerp(8, 40, proud), lerp(4, 120, proud), lerp(8, 40, proud), lerp(4, -120, proud))))
    if proud > 0:
        out.append(particles(t, 16, 5, (200, 200, 460, 600), col=GOLD, rmax=5, speed=40, opacity=0.8 * proud))
    hud(kinetic(t, T.w(20, 19), 430, 150, "PROUD TO WEAR", 64, "#fff"))
    out.append(txt(1260, 150, "Study 2: a shirt they liked", 50, INK))
    out.append(bars(t, 930, 820, [("They guessed", 48, ACCENT, T.w(20, 23)), ("Actually noticed", 8, "#2ba59a", T.w(20, 31))],
                    note=SRC_NOTE + ", Study 2"))
    return camera("".join(out), t, zoom=1.03, cx=960, cy=540)


def s21_study3(t: float) -> str:
    T = tl()
    out = [room(t, "day")]
    xs = [460, 800, 1120, 1460]
    good = prog(t, T.w(21, 42), T.w(21, 42) + 0.4)
    stood = prog(t, T.w(21, 49), T.w(21, 52) + 0.5)
    for i, (p, x) in enumerate(zip(OBS, xs)):
        if stood > 0:  # how big each one felt (self-view) vs how the group saw them
            out.append(f'<circle cx="{x}" cy="{470}" r="{120 + 120 * e_out(stood):.0f}" fill="url(#glow)" opacity="{0.9 * stood:.2f}"/>')
        talking = int(t * 0.7) % 4 == i and t < T.w(21, 10)
        out.append(person(p, x, 560, 0.8, t, 60 + i, smile=0.5, mouth_open=0.3 * abs(math.sin(t * 11)) * talking,
                          arms=(10, 30, 10 + 30 * talking, 30 + 60 * talking * math.sin(t * 4)), gaze=(math.sin(t * 0.8 + i), 0),
                          worry=0.6 * stood))
    out.append(table_front(800))
    tk = prog(t, T.w(21, 8) - 0.3, T.w(21, 10) + 0.5)
    if tk > 0 and t < T.w(21, 19):
        mins = 20 * (1 - tk)
        out.append(g(f'<rect x="80" y="60" width="300" height="120" rx="30" fill="{INK}" opacity="0.85"/>' + txt(230, 150, f"{int(mins):02d}:{int(mins * 60) % 60:02d}", 76, GOLD, font="Anton", weight=400)))
    chips = [("Speech errors?", 21), ("Something that might offend?", 28), ("Moved it forward?", 35)]
    for i, (lab, wi) in enumerate(chips):
        k = prog(t, T.w(21, wi), T.w(21, wi) + 0.35)
        if k <= 0:
            continue
        col = "#ffffff" if good <= 0 else ("#ffd0c4" if i < 2 else "#c8f0d6")
        x = 960 + (i - 1) * 560
        w = text_w(lab, 38) + 60
        out.append(g(f'<rect x="{x - w / 2:.0f}" y="120" width="{w:.0f}" height="80" rx="40" fill="{col}" filter="url(#softshadow)"/>' + txt(x, 173, lab, 38, INK),
                     f"translate({x} 160) scale({e_back(k):.3f}) translate({-x} -160)"))
    hud(kinetic(t, T.w(21, 39), 960, 905, "ON EVERY MEASURE", 70, "#fff", out_t=T.w(21, 49)))
    hud(kinetic(t, T.w(21, 49), 960, 905, "THEY THOUGHT THEY STOOD OUT MORE", 64, GOLD))
    return camera("".join(out), t, zoom=1.03 + 0.06 * stood, cx=960, cy=520)


def s22_loud(t: float) -> str:
    T = tl()
    out = [backdrop("plum", t, w=960), g(backdrop("teal", t, w=960), "translate(960 0)")]
    out.append('<rect x="955" y="0" width="10" height="1080" fill="#ffffff" opacity="0.8"/>')
    out.append(wall_clock(160, 140, 70, 15.0))
    out.append(backlight(420, 520, 1.1, "plum") + person(MAYA, 420, 520, 1.1, t, 70, stain_k=1, worry=1, smile=-0.4, arms=(25, 60, 25, 60)))
    loud = prog(t, T.w(22, 24), T.w(22, 24) + 0.3)
    for i in range(9):  # her volume meter: loud
        h = (60 + 360 * abs(math.sin(t * 6 + i * 0.9))) * (0.5 + 0.5 * loud)
        out.append(f'<rect x="{700 + i * 26}" y="{900 - h:.0f}" width="18" height="{h:.0f}" rx="9" fill="{ACCENT if h > 260 else GOLD}"/>')
    rk = prog(t, T.w(22, 10), T.w(22, 10) + 0.5)
    for i, (p, x) in enumerate(zip([PRIYA, DEV, BOSS], [1150, 1440, 1730])):
        out.append(g(person(p, x, 560, 0.7, t, 71 + i, smile=0.5, gaze=(0, 1), arms=(10, 30, 10, 30)), opacity=rk))
        h = 10 + 10 * abs(math.sin(t * 3 + i))
        out.append(g(f'<rect x="{x - 40}" y="{900 - h:.0f}" width="80" height="{h:.0f}" rx="6" fill="#a6f2e2"/>', opacity=rk))
    hud(kinetic(t, T.w(22, 10), 1440, 180, "NOBODY ELSE WAS REPLAYING IT", 44, "#fff", font="Nunito"))
    hud(kinetic(t, T.w(22, 24), 480, 180, "LOUD", 150, ACCENT))
    hud(kinetic(t, T.w(22, 29), 1440, 330, "quiet", 90, "#a6f2e2", font="Nunito"))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540, shake=4 * loud * (t < T.w(22, 28)))


def s23_anchor(t: float) -> str:
    T = tl()
    out = [backdrop("teal", t)]
    bk = prog(t, T.w(23, 6), T.w(23, 11) + 0.4)
    huge = prog(t, T.w(23, 17), T.w(23, 18) + 0.4)
    r = 160 + 140 * e_out(huge)
    shrink = e_io(prog(t, T.w(23, 31) - 0.2, T.w(23, 31) + 0.6))
    cx, cy = lerp(960, 420, shrink), lerp(470, 380, shrink)
    rr = r * lerp(1, 0.6, shrink)
    if bk > 0:
        out.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{rr * e_back(bk):.0f}" fill="#fff2cf" opacity="0.95"/><circle cx="{cx:.0f}" cy="{cy:.0f}" r="{rr * 1.25 * e_back(bk):.0f}" fill="url(#glow)" opacity="0.8"/>')
        out.append(txt(cx, cy - rr - 30, "Maya's own experience", 40 * lerp(1, 0.8, shrink), "#fff"))
        icons = [(20, lambda x, y, s: stain(x, y, s * 1.2, 1)),
                 (22, lambda x, y, s: f'<polyline points="{" ".join(f"{x - 60 * s + k * 15 * s:.0f},{y + (22 if k % 2 else -22) * s:.0f}" for k in range(9))}" stroke="{ACCENT}" stroke-width="{8 * s}" fill="none"/>'),
                 (27, lambda x, y, s: f'<path d="M{x},{y - 50 * s} C{x + 40 * s},{y - 10 * s} {x + 40 * s},{y + 40 * s} {x},{y + 50 * s} C{x - 40 * s},{y + 40 * s} {x - 40 * s},{y - 10 * s} {x},{y - 50 * s} Z" fill="#ff5a3c"/>')]
        for i, (wi, fn) in enumerate(icons):
            ik = e_back(prog(t, T.w(23, wi), T.w(23, wi) + 0.35))
            if ik > 0:
                ang = math.radians(-90 + i * 120 + 10 * math.sin(t))
                out.append(fn(cx + math.cos(ang) * rr * 0.5, cy + math.sin(ang) * rr * 0.5, ik * lerp(1.3, 0.8, shrink)))
    if shrink > 0:  # the adjustment gauge
        gx0, gx1, gy = 860, 1780, 700
        out.append(g(f'<rect x="{gx0}" y="{gy - 22}" width="{gx1 - gx0}" height="44" rx="22" fill="#ffffff" opacity="0.9"/>'
                     + txt(gx0, gy + 90, "few notice", 34, "#fff", anchor="start") + txt(gx1, gy + 90, "everyone notices", 34, "#fff", anchor="end"),
                     opacity=shrink))
        truth = gx0 + (gx1 - gx0) * 0.23
        out.append(g(f'<rect x="{truth - 5:.0f}" y="{gy - 60}" width="10" height="120" fill="#7fe0a8"/>' + txt(truth, gy - 80, "reality", 32, "#7fe0a8"), opacity=shrink))
        adj = e_io(prog(t, T.w(23, 33), T.w(23, 33) + 1.6)) * 0.5 + 0.0 * shrink
        pos = gx0 + (gx1 - gx0) * (0.95 - adj * 0.9)
        out.append(g(f'<circle cx="{pos:.0f}" cy="{gy}" r="40" fill="{ACCENT}" stroke="#fff" stroke-width="8"/>', opacity=shrink))
        gk = prog(t, T.w(23, 48), T.w(23, 48) + 0.4)
        if gk > 0:
            out.append(f'<path d="M{truth + 10:.0f},{gy + 40} Q{(truth + pos) / 2:.0f},{gy + 110} {pos - 10:.0f},{gy + 40}" stroke="{GOLD}" stroke-width="7" fill="none" stroke-dasharray="12 10" opacity="{gk:.2f}"/>')
    hud(kinetic(t, T.w(23, 33), 1320, 470, "WE ADJUST...", 80, "#fff", out_t=T.w(23, 45)))
    hud(kinetic(t, T.w(23, 45), 1320, 470, "JUST NOT ENOUGH.", 90, GOLD))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s24_wait(t: float) -> str:
    T = tl()
    out = [backdrop("day", t)]
    k2 = prog(t, T.w(24, 26), T.w(24, 26) + 0.4)
    sm = e_io(prog(t, T.w(24, 45), T.w(24, 45) + 0.8))
    for i, (x, t_on) in enumerate([(560, T.w(24, 6)), (1360, T.w(24, 26))]):
        k = prog(t, t_on - 0.2, t_on + 0.3)
        if k <= 0:
            continue
        wb = 620 if i == 0 else lerp(620, 380, sm)
        out.append(g(spot(t, x, 0, 940, 110, wb, 0.9, f"sp24{i}") + backlight(x, 520, 1.0, "day", 0.5)
                     + person(STUDENT, x, 520, 1.0, t, 80 + i, print_="singer", worry=0.8 - 0.5 * i * k2, smile=-0.2 + 0.4 * i, blush=0.7), opacity=k))
    if k2 > 0:
        mins = 15 * e_io(prog(t, T.w(24, 31) - 0.2, T.w(24, 33) + 0.4))
        out.append(g(wall_clock(1700, 220, 70, 9 + mins / 60) + txt(1700, 340, f"{int(mins)} min alone", 34, INK), opacity=k2))
    for i, (x, v, t0, lab) in enumerate([(560, 51, T.w(24, 19), "about half"), (1360, 37, T.w(24, 38), "closer to a third")]):
        k = prog(t, t0, t0 + 0.8)
        if k > 0:
            out.append(g(f'<rect x="{x - 210}" y="930" width="420" height="40" rx="20" fill="#ffffff" opacity="0.8"/>'
                         f'<rect x="{x - 210}" y="930" width="{420 * v / 100 * e_out(k):.0f}" height="40" rx="20" fill="{ACCENT if i == 0 else "#2ba59a"}"/>'
                         + txt(x, 905, f"guessed {round(v * e_out(k))}% ({lab})", 36, INK)))
    hud(kinetic(t, T.w(24, 43), 960, 140, "SAME T-SHIRT. SMALLER SPOTLIGHT.", 74, "#fff"))
    out.append(txt(960, 1050, SRC_NOTE + ", Study 5", 22, "#3d6a91", weight=700))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s25_inside(t: float) -> str:
    T = tl()
    off = e_io(prog(t, T.w(25, 7), T.w(25, 10)))
    inner = e_out(prog(t, T.w(25, 14), T.w(25, 16) + 0.4))
    pull = e_io(prog(t, T.w(25, 17), T.e(25) + 0.3))
    out = [backdrop("dusk", t), dim(0.5)]
    out.append(spot(t, 960, 0, 960, 120, 560, 1 - off, "sp25"))
    xs = [(PRIYA, 260), (DEV, 610), (BOSS, 1310), (OBS[0], 1660)]
    for i, (p, x) in enumerate(xs):
        if pull > 0:
            out.append(g(f'<circle cx="{x}" cy="{690}" r="{90 + 10 * math.sin(t * 2 + i)}" fill="url(#glow)" opacity="0.9"/>'
                         + person(p, x, 560, 0.8, t, 90 + i, smile=0.2, worry=0.5, arms=(10, 30, 10, 30)), opacity=pull))
    out.append(f'<circle cx="960" cy="690" r="{180 * inner + 10 * math.sin(t * 2):.0f}" fill="url(#glow)" opacity="{inner:.2f}"/>')
    out.append(person(MAYA, 960, 520, 1.1, t, 91, stain_k=1, worry=lerp(0.9, 0.4, inner), smile=lerp(-0.3, 0.2, inner), gaze=(0, 0.5 * inner)))
    hud(kinetic(t, T.w(25, 13), 960, 160, "IT'S ON THE INSIDE", 84, GOLD, out_t=T.w(25, 17)))
    hud(kinetic(t, T.w(25, 17), 960, 160, "EVERYONE CARRIES THEIR OWN", 80, "#fff"))
    return camera("".join(out), t, zoom=lerp(1.35, 1.0, pull), cx=960, cy=lerp(520, 540, pull))


def s26_room_spots(t: float) -> str:
    T = tl()
    on = T.w(26, 14)
    seats = [(PRIYA, 420, T.w(26, 15), 11), (DEV, 960, T.w(26, 16), 12), (BOSS, 1500, T.w(26, 17), 13)]
    watched = prog(t, T.w(26, 35), T.w(26, 35) + 0.5)
    out = [room(t, "dusk", screen=slide_screen(560, 90, 640, 400, "New schedule", badge="4")), dim(0.55 * prog(t, on - 0.6, on))]
    for p, x, t0, seed in seats:
        k = e_out(prog(t, t0, t0 + 0.3))
        out.append(spot(t, x, 0, 960, 90, 420, k, f"sp26{seed}"))
    out.append(spot(t, 1750, 0, 980, 80, 360, e_out(prog(t, on - 0.4, on)), "sp26m"))
    for p, x, t0, seed in seats:
        out.append(person(p, x, 560, 0.95, t, seed, arms=(10, 30, 10, 30), worry=0.3 + 0.7 * watched, smile=0.3 - 0.4 * watched, gaze=(0, -0.3 * watched)))
    out.append(person(MAYA, 1750, 600, 0.9, t, 14, stain_k=1, worry=0.4, smile=0.1))
    out.append(table_front(780))
    out.append(laptop(960, 880, 1.0, 1.0))
    dk = prog(t, T.w(26, 23), T.w(26, 23) + 0.3)
    if dk > 0:
        out.append(g(f'<circle cx="0" cy="0" r="60" fill="#fffaf0"/>' + icon_scissors(0, 0, 1.0), f"translate(1110 300) scale({e_back(dk):.2f})"))
    pk = prog(t, T.w(26, 27), T.w(26, 27) + 0.3)
    if pk > 0:
        out.append(g(f'<circle cx="0" cy="0" r="60" fill="#fffaf0"/>' + txt(0, 30, "?", 80, ACCENT, font="Anton", weight=400), f"translate(570 300) scale({e_back(pk):.2f})"))
    sk = prog(t, on, on + 0.3)
    if sk > 0:
        out.append(g(f'<circle cx="0" cy="0" r="50" fill="#fffaf0"/>' + stain(-10, -14, 0.9, 1), f"translate(1880 380) scale({e_back(sk):.2f})"))
    hud(kinetic(t, T.s(26), 960, 150, "THE SURPRISING PART", 80, "#fff", out_t=on - 0.3))
    hud(kinetic(t, T.w(26, 35), 960, 150, "EACH ONE SURE THEY WERE WATCHED", 70, GOLD))
    return camera("".join(out), t, zoom=lerp(1.12, 1.0, e_io(prog(t, T.s(26), on + 1))), cx=960, cy=520)


def s27_limits(t: float) -> str:
    T = tl()
    out = [backdrop("paper", t), txt(960, 120, "HONEST LIMITS", 86, INK, font="Anton", weight=400)]
    stage2 = T.w(27, 25) - 0.2
    stage3 = T.w(27, 53) - 0.2
    if t < stage2:
        chips = [("Small studies", 7), ("American college students", 10), ("In a lab", 13), ("Seen only for a moment", 20)]
        for i, (lab, wi) in enumerate(chips):
            k = prog(t, T.w(27, wi), T.w(27, wi) + 0.35)
            if k > 0:
                x, y = (560 if i % 2 == 0 else 1360), (380 if i < 2 else 640)
                tf, bg = card(x - 360, y - 100, 720, 200, k)
                out.append(g(bg + f'<circle cx="{x - 280}" cy="{y}" r="40" fill="{GOLD}"/>' + txt(x - 280, y + 18, "!", 56, INK) + txt(x + 40, y + 18, lab, 46, INK), tf))
    elif t < stage3:
        for i in range(4):
            x = 480 + i * 320
            lit = i == 1 and t > T.w(27, 30)
            if lit:
                out.append(f'<circle cx="{x}" cy="470" r="150" fill="{GOLD}" opacity="0.8"/>')
            out.append(person(OBS[i], x, 470, 0.8, t, 100 + i, arms=None, smile=0.4, gaze=(0, 0) if not lit else (-0.5, 0)))
        hud(kinetic(t, T.w(27, 30), 960, 860, "ABOUT A QUARTER DID NOTICE", 70, ACCENT))
        gk = prog(t, T.w(27, 42), T.w(27, 42) + 0.5)
        if gk > 0:
            pts1 = " ".join(f"{1340 + k * 20},{300 - 60 * math.sin(k * 0.5 + t * 1.5)}" for k in range(25))
            pts2 = " ".join(f"{1340 + k * 20},{340 - 40 * math.sin(k * 0.5 + t * 1.5)}" for k in range(25))
            out.append(g(f'<rect x="1310" y="200" width="540" height="240" rx="20" fill="#ffffff"/>'
                         f'<polyline points="{pts1}" stroke="{ACCENT}" stroke-width="7" fill="none"/><polyline points="{pts2}" stroke="#2ba59a" stroke-width="7" fill="none"/>'
                         + txt(1580, 480, "guesses moved with reality", 30, INK), opacity=gk))
    else:
        hud(kinetic(t, T.w(27, 53), 960, 420, "NOT \"NOBODY EVER NOTICES\"", 76, INK, stroke="#fff"))
        sk = prog(t, T.w(27, 58), T.w(27, 58) + 0.3)
        if sk > 0:
            out.append(f'<line x1="430" y1="400" x2="{430 + 1060 * e_out(sk):.0f}" y2="400" stroke="{ACCENT}" stroke-width="12" stroke-linecap="round"/>')
        hud(kinetic(t, T.w(27, 61), 960, 640, "WE THINK FAR MORE PEOPLE NOTICE", 76, ACCENT, stroke="#fff"))
        hud(kinetic(t, T.w(27, 69), 960, 780, "THAN ACTUALLY DO", 76, INK, stroke="#fff"))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s28_regret(t: float) -> str:
    T = tl()
    bright = e_io(prog(t, T.w(28, 35), T.w(28, 45) + 0.5))
    out = [backdrop("dusk", t), mood_overlay("golden", bright), dim(0.5 * (1 - bright))]
    items = [(18, 420, "singing"), (19, 960, "dancing"), (20, 1500, "speaking up")]
    for wi, x, lab in items:
        k = prog(t, T.w(28, wi), T.w(28, wi) + 0.35)
        if k <= 0:
            continue
        out.append(spot(t, x, 0, 880, 100, lerp(520, 260, bright), lerp(0.25, 0.8, bright), f"sp28{wi}"))
        y = 520
        if lab == "singing":
            body = person(OBS[0], x, y, 0.9, t, 110, smile=0.8, mouth_open=0.5 + 0.3 * math.sin(t * 6) * bright, arms=(8, 4, 20, -150))
            body += f'<rect x="{x - 8}" y="{y + 40}" width="16" height="60" fill="{INK}"/><circle cx="{x}" cy="{y + 36}" r="18" fill="#5a4f55"/>'
        elif lab == "dancing":
            sw = math.sin(t * 5) * bright
            body = g(person(OBS[1], x, y, 0.9, t, 111, smile=0.9, happy_eyes=bright, arms=(120 + 30 * sw, 160, 120 - 30 * sw, 160)),
                     f"rotate({8 * sw:.1f} {x} {y + 300})")
        else:
            body = person(OBS[2], x, y, 0.9, t, 112, smile=0.6, mouth_open=0.3 * bright * abs(math.sin(t * 9)), arms=(8, 4, 160, 180))
        out.append(g(body, f"translate({x} {y}) scale({e_back(k):.3f}) translate({-x} {-y})", opacity=lerp(0.55, 1, bright)))
        out.append(txt(x, 930, lab, 44, "#fff"))
    hud(kinetic(t, T.w(28, 9), 960, 150, "REGRET", 110, GOLD, out_t=T.w(28, 31)))
    hud(kinetic(t, T.w(28, 32), 960, 150, "DIMMER THAN WE THINK", 90, "#fff"))
    return camera("".join(out), t, zoom=1.03, cx=960, cy=540)


def s29_cta(t: float) -> str:
    T = tl()
    out = [backdrop("golden", t), particles(t, 30, 9, (0, 0, W, H), col="#fff1c4", rmax=5, speed=20, opacity=0.6)]
    for i, (p, mood) in enumerate([(MAYA, "sunrise"), (DEV, "teal"), (PRIYA, "plum")]):
        k = prog(t, T.s(29) + i * 0.25, T.s(29) + i * 0.25 + 0.5)
        x = 420 + i * 540
        tf, bg = card(x - 220, 260, 440, 480, k, rot=(-3, 2, -2)[i])
        out.append(g(f'<svg x="0" y="0" width="{W}" height="{H}"><clipPath id="cc{i}"><rect x="{x - 200}" y="280" width="400" height="380" rx="18"/></clipPath></svg>' + bg
                     + g(f'<rect x="{x - 200}" y="280" width="400" height="380" rx="18" fill="{MOODS[mood]["bottom"]}"/>' + person(p, x, 420, 0.8, t, 120 + i, smile=0.8, arms=None),
                         extra=f' clip-path="url(#cc{i})"'), tf))
    hud(kinetic(t, T.w(29, 9), 860, 905, "STORIES LIKE THIS ONE", 84, "#fff"))
    # animated subscribe button (channel colors, drawn by us; no platform logo): pops in, cursor clicks, bell rings
    a = T.w(29, 10)
    k = prog(t, a, a + 0.4)
    if k > 0:
        click = a + 1.3
        done = t >= click
        ring = pulse(t, click, 0.8)
        bx, by = 1560, 880
        pill = (f'<rect x="-190" y="-48" width="380" height="96" rx="48" fill="{"#5a4f55" if done else ACCENT}" filter="url(#softshadow)"/>'
                + txt(-30, 14, "SUBSCRIBED" if done else "SUBSCRIBE", 34 if done else 40, "#fff")
                + g(f'<path d="M0,-26 C-18,-26 -22,-8 -22,6 L-28,18 L28,18 L22,6 C22,-8 18,-26 0,-26 Z" fill="{GOLD}"/><circle cx="0" cy="24" r="7" fill="{GOLD}"/>',
                    f"translate(140 0) rotate({18 * math.sin(t * 30) * ring:.1f})"))
        sc = e_back(k) * (1 - 0.08 * pulse(t, click, 0.25))
        cx_ = lerp(bx + 260, bx + 40, e_io(prog(t, a + 0.5, click)))
        cy_ = lerp(by + 160, by + 10, e_io(prog(t, a + 0.5, click)))
        cursor = f'<path d="M0,0 L0,52 L14,40 L24,62 L34,57 L24,36 L42,36 Z" fill="#fff" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
        hud(g(pill, f"translate({bx} {by}) scale({sc:.3f})") + g(cursor, f"translate({cx_:.0f} {cy_:.0f})", opacity=1 - prog(t, click + 0.6, click + 1.0)))
    return camera("".join(out), t, zoom=1.02 + 0.03 * math.sin(t * 0.5), cx=960, cy=540)


def tip_banner(t: float, a: float, n: str, text: str) -> str:
    k = e_back(prog(t, a - 0.2, a + 0.3))
    if k <= 0:
        return ""
    w = text_w(text, 52) + 190
    return g(f'<rect x="{960 - w / 2:.0f}" y="50" width="{w:.0f}" height="110" rx="55" fill="#ffffff" filter="url(#softshadow)"/>'
             f'<circle cx="{960 - w / 2 + 60:.0f}" cy="105" r="40" fill="{ACCENT}"/>' + txt(960 - w / 2 + 60, 123, n, 52, "#fff", font="Anton", weight=400)
             + txt(960 + 40, 123, text, 52, INK), f"translate(960 105) scale({k:.3f}) translate(-960 -105)")


def s30_three(t: float) -> str:
    T = tl()
    out = [backdrop("sunrise", t), backlight(420, 500, 1.1, "sunrise"),
           person(MAYA, 420, 500, 1.1, t, 130, arms=(8, 4, 20, -150), smile=0.4, gaze=(0.6, -0.5), tilt=-5)]
    for i in range(3):
        k = e_back(prog(t, T.w(30, 9) + i * 0.25, T.w(30, 9) + i * 0.25 + 0.4))
        if k > 0:
            x = 980 + i * 300
            out.append(g(f'<circle cx="0" cy="0" r="110" fill="#ffffff" filter="url(#softshadow)"/>' + txt(0, 46, str(i + 1), 130, ACCENT, font="Anton", weight=400),
                         f"translate({x} {520 + 12 * math.sin(t * 2 + i)}) scale({k:.3f})"))
    hud(kinetic(t, T.w(30, 7), 1280, 220, "THREE SMALL THINGS", 84, "#fff"))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s31_tip1(t: float) -> str:
    T = tl()
    busy = [(PRIYA, 420, T.w(31, 13), "her own day"), (DEV, 960, T.w(31, 16), "his own slides"), (BOSS, 1500, T.w(31, 19), "own haircut")]
    out = [room(t, "day")]
    for p, x, t0, lab in busy:
        out.append(person(p, x, 560, 0.95, t, 140 + x, arms=(10, 30, 10, 30), gaze=(0, 1), smile=0.4))
    out.append(person(MAYA, 1760, 600, 0.85, t, 14, worry=0.4, smile=0.2))
    out.append(table_front(780))
    out.append(notepad(470, 860, 1.0, t, 1) + laptop(960, 880, 1.0, 1.0))
    icons = [lambda x, y: wall_clock(x, y, 46, 10.2), lambda x, y: f'<rect x="{x - 60}" y="{y - 40}" width="120" height="80" rx="8" fill="#fffaf0" stroke="{INK}" stroke-width="5"/>' + txt(x, y + 14, "4", 40, ACCENT, font="Anton", weight=400),
             lambda x, y: icon_scissors(x, y, 1.0)]
    for (p, x, t0, lab), ic in zip(busy, icons):
        k = prog(t, t0 - 0.2, t0 + 0.2)
        if k > 0:
            out.append(g(f'<circle cx="{x + 150}" cy="330" r="70" fill="#ffffff" filter="url(#softshadow)"/>' + ic(x + 150, 330), f"translate({x + 150} 330) scale({e_back(k):.3f}) translate({-x - 150} -330)"))
    ak = e_io(prog(t, T.w(31, 21), T.w(31, 29) + 0.5))
    if ak > 0:  # the attention she feels: arrows that loop back into her own head
        for i, x in enumerate((420, 960, 1500)):
            out.append(f'<path d="M{x + 60},{430} Q{(x + 1760) / 2},{120 - i * 40} {1760},{450}" stroke="{ACCENT}" stroke-width="8" fill="none" stroke-dasharray="{1600 * ak:.0f} 3000" opacity="0.9"/>')
        out.append(f'<circle cx="1760" cy="480" r="{90 + 20 * math.sin(t * 4):.0f}" fill="url(#glow)" opacity="{ak:.2f}"/>')
        hud(kinetic(t, T.w(31, 30), 1500, 905, "INSIDE YOUR OWN HEAD", 64, GOLD))
    out.append(tip_banner(t, T.s(31), "1", "Ask who's actually watching"))
    return camera("".join(out), t, zoom=1.0, cx=960, cy=540)


def s32_tip2(t: float) -> str:
    T = tl()
    out = [backdrop("golden", t)]
    pages = [(T.w(32, 9), "TOMORROW?"), (T.w(32, 10), "NEXT WEEK?")]
    for i, (t0, lab) in enumerate(pages):
        k = prog(t, t0 - 0.2, t0 + 0.3)
        if k > 0:
            x = 560 + i * 380
            flip = e_out(k)
            out.append(g(f'<rect x="-150" y="-170" width="300" height="340" rx="24" fill="#ffffff" filter="url(#softshadow)"/><rect x="-150" y="-170" width="300" height="90" rx="24" fill="{ACCENT}"/>'
                         + txt(0, 40, lab.split("?")[0].split()[0], 50, INK) + txt(0, 110, "?", 70, ACCENT, font="Anton", weight=400),
                         f"translate({x} 500) scale(1 {flip:.3f}) rotate({(i - 0.5) * 6})"))
    nk = prog(t, T.w(32, 17), T.w(32, 17) + 0.3)
    if nk > 0:
        out.append(g(f'<rect x="-230" y="-60" width="460" height="120" rx="20" fill="none" stroke="#2ba59a" stroke-width="12"/>' + txt(0, 30, "PROBABLY NOT", 70, "#2ba59a", font="Anton", weight=400),
                     f"translate(750 500) rotate(-10) scale({2 - e_out(nk):.2f})", opacity=nk))
    rk = prog(t, T.w(32, 22), T.w(32, 22) + 0.3)
    if rk > 0:  # tonight's replay: a film strip that gets shorter
        ln = lerp(700, 220, e_io(prog(t, T.w(32, 24), T.w(32, 25) + 0.5)))
        out.append(g(f'<rect x="1220" y="440" width="{ln:.0f}" height="140" rx="12" fill="{INK}"/>'
                     + "".join(f'<rect x="{1240 + k * 110}" y="460" width="90" height="100" rx="6" fill="#fffaf0"/>' + txt(1285 + k * 110, 525, "4", 50, ACCENT, font="Anton", weight=400)
                               for k in range(int((ln - 20) // 110)))
                     + txt(1220 + ln / 2, 650, "tonight's replay", 40, "#fff"), opacity=rk))
    out.append(tip_banner(t, T.s(32), "2", "The tomorrow test"))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s33_tip3(t: float) -> str:
    T = tl()
    out = [coffee_corner(t, "sunrise"), backlight(640, 470, 1.15, "sunrise"), backlight(1300, 470, 1.15, "sunrise")]
    self_k = e_io(prog(t, T.w(33, 29), T.w(33, 32) + 0.3))
    out.append(person(MAYA, 640, 470, 1.15, t, 150, smile=0.8, happy_eyes=self_k, arms=(8, 4, lerp(8, 25, self_k), lerp(4, -130, self_k))))
    out.append(person(DEV, 1300, 470, 1.15, t, 151, smile=0.7, gaze=(-1, 0)))
    hk = prog(t, T.w(33, 23), T.w(33, 26) + 0.4)
    if 0 < hk:
        hx = lerp(700, 1250, e_io(min(1, hk)))
        hy = 330 - 120 * math.sin(math.pi * min(1, hk))
        out.append(heart_path(hx, hy, 1.1, fill=ACCENT, opacity=1 - self_k))
    if self_k > 0:
        out.append(heart_path(640, 470 + 150 * 1.15 - 30, 0.9 * e_back(self_k), fill="#ff7a8a"))
        out.append(particles(t, 10, 33, (480, 350, 320, 300), col=GOLD, rmax=4, speed=30, opacity=0.8 * self_k))
    hud(kinetic(t, T.w(33, 8), 960, 905, "SHE NEVER NOTICED HIS HAIRCUT", 60, "#fff", out_t=T.w(33, 22)))
    hud(kinetic(t, T.w(33, 29), 960, 905, "GIVE IT TO YOURSELF, ON PURPOSE", 62, GOLD))
    out.append(tip_banner(t, T.s(33), "3", "Treat yourself the way you treated Dev"))
    return camera("".join(out), t, zoom=1.02, cx=960, cy=540)


def s34_pro(t: float) -> str:
    T = tl()
    warm = e_io(prog(t, T.w(34, 18), T.w(34, 25)))
    out = [backdrop("plum", t), mood_overlay("golden", warm), window(1450, 140, 340, 300, t),
           plant(220, 700, 1.0, t)]
    out.append(f'<rect x="300" y="700" width="1320" height="80" rx="40" fill="#e0a26f"/>')
    out.append(backlight(760, 480, 1.1, "dusk", 0.6 + 0.4 * warm) + person(MAYA, 760, 480, 1.1, t, 160, smile=lerp(-0.1, 0.5, warm), worry=lerp(0.7, 0.2, warm),
                                                                       mouth_open=talk(t, T.w(34, 0), T.w(34, 17), 1) * 0.6, gaze=(0.7, 0), arms=(25, 60, 25, 60)))
    out.append(person(COUNSELOR, 1220, 480, 1.1, t, 161, smile=0.6, gaze=(-0.7, 0), arms=(25, 60, 25, 60), tilt=4 * math.sin(t * 0.8)))
    out.append('<rect x="300" y="760" width="1320" height="340" fill="#c78c5c"/>')
    hud(kinetic(t, T.w(34, 21), 960, 170, "TALK TO A PROFESSIONAL", 70, "#fff", out_t=T.w(34, 26)))
    hud(kinetic(t, T.w(34, 26), 960, 170, "YOU DON'T HAVE TO CARRY IT ALONE", 70, GOLD))
    return camera("".join(out), t, zoom=1.04, cx=960, cy=520)


def s35_week(t: float) -> str:
    T = tl()
    x, y, s = 960, 470, 1.35
    d = T.w(35, 6)
    drip = prog(t, d - 0.4, d + 0.2)
    out = [coffee_corner(t, "day"), backlight(x, y, s, "day")]
    ra1, ra2 = 30, -110
    out.append(person(MAYA, x, y, s, t, 170, arms=(8, 4, ra1, ra2), smile=0.4, gaze=(0.6, 0.6 * drip)))
    hx, hy = hand_pos(x + 90 * s, y + 52 * s, ra1, ra2, s)
    out.append(mug(hx, hy - 20, s * 0.85, -20 * drip))
    if drip > 0:
        sx, sy = x + 90 * s + math.sin(math.radians(ra1)) * 60 * s, y + 52 * s + math.cos(math.radians(ra1)) * 60 * s
        out.append(f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="{16 * e_out(drip):.0f}" fill="{STAIN}" opacity="0.9"/>')
    hud(kinetic(t, T.s(35), 960, 150, "A WEEK LATER", 90, "#fff"))
    return camera("".join(out), t, zoom=1.05 + 0.25 * e_io(prog(t, d - 0.6, d + 0.4)), cx=lerp(960, 1080, prog(t, d - 0.6, d + 0.4)), cy=lerp(540, 520, drip))


def s36_shrug(t: float) -> str:
    T = tl()
    sh = pulse(t, T.w(36, 4), 0.9)
    wk = e_in(prog(t, T.w(36, 6), T.e(36) + 0.6))
    x = lerp(860, 1350, wk)
    s = 1.25
    out = [room(t, "day", door=True)]
    out.append(person(MAYA, x, 480 - 25 * sh + walk_bob(t, wk > 0), s, t, 171, smile=0.6 + 0.3 * sh, gaze=(lerp(0.6, 1, wk), lerp(0.6, 0, sh)),
                      tilt=-8 * sh, arms=(lerp(8, 50, sh), lerp(4, 110, sh), lerp(8, 50, sh), lerp(4, -110, sh)), opacity=1 - prog(t, T.e(36), T.e(36) + 0.6)))
    sx = x + 90 * s + 40
    out.append(f'<circle cx="{sx:.0f}" cy="{480 + 140 * s:.0f}" r="10" fill="{STAIN}" opacity="0.8"/>')
    return camera("".join(out), t, zoom=1.05, cx=lerp(960, 1150, wk), cy=520)


def s37_nobody(t: float) -> str:
    T = tl()
    faces = {PRIYA.shirt: dict(gaze=(0, 1), smile=0.5), DEV.shirt: dict(gaze=(0, 1), smile=0.5), BOSS.shirt: dict(smile=0.6)}
    body = meeting_table(t, "golden", faces, maya=False)
    k = prog(t, T.w(37, 2), T.w(37, 2) + 0.5)
    body += backlight(1750, 600, 0.9, "golden") + person(MAYA, 1750, 600, 0.9, t, 14, smile=0.4 + 0.5 * k, happy_eyes=k, arms=(10, 30, 10, 30))
    body += particles(t, 24, 37, (0, 0, W, 700), col="#fff1c4", rmax=5, speed=14, opacity=0.6)
    hud(kinetic(t, T.s(37), 960, 905, "NOBODY NOTICED.", 90, "#fff", out_t=T.w(37, 2)))
    hud(kinetic(t, T.w(37, 5), 960, 905, "NEITHER DID SHE.", 90, GOLD))
    return camera(body, t, zoom=lerp(1.0, 1.3, e_io(prog(t, T.w(37, 2), T.e(37) + 0.6))), cx=lerp(960, 1550, e_io(prog(t, T.w(37, 2), T.e(37) + 0.6))), cy=500)


def s38_end(t: float) -> str:
    T = tl()
    out = [backdrop("golden", t), particles(t, 30, 38, (0, 0, W, H), col="#fff1c4", rmax=5, speed=16, opacity=0.5)]
    out.append(backlight(360, 470, 1.0, "golden") + person(MAYA, 360, 470, 1.0, t, 180, smile=0.9, arms=(8, 4, 150, 170 + 25 * math.sin(t * 8)), gaze=(0.6, 0)))
    k = e_back(prog(t, T.s(38), T.s(38) + 0.5))
    # space for YouTube's end-screen video element (the owner adds it in Studio)
    out.append(g(f'<rect x="900" y="230" width="880" height="495" rx="26" fill="#ffffff" opacity="0.35" stroke="#ffffff" stroke-width="8" stroke-dasharray="26 16"/>',
                 f"translate(1340 478) scale({k:.3f}) translate(-1340 -478)"))
    hud(kinetic(t, T.w(38, 10), 1340, 170, "SAM & JESS'S STORY", 70, "#fff"))
    ak = prog(t, T.w(38, 18), T.w(38, 18) + 0.4)
    if ak > 0:
        out.append(f'<path d="M640,{800 + 8 * math.sin(t * 6):.0f} L860,{800 + 8 * math.sin(t * 6):.0f}" stroke="#fff" stroke-width="14" stroke-linecap="round" opacity="{ak:.2f}"/>'
                   f'<polygon points="890,{800 + 8 * math.sin(t * 6):.0f} 850,{775 + 8 * math.sin(t * 6):.0f} 850,{825 + 8 * math.sin(t * 6):.0f}" fill="#fff" opacity="{ak:.2f}"/>')
    out.append(txt(960, 1045, "The Human Side · Psychology Stories", 30, "#ffffff", weight=800, opacity=0.9))
    return camera("".join(out), t, zoom=1.0, cx=960, cy=540)


# ======================================================================== compositor
SCENES = [  # (scene, transition in, warmth, light leak)
    (s00_spill, "cut", 0.3, 0.3), (s01_walk, "whip", 0.1, 0.0), (s02_question, "flash", 0.0, 0.0), (s03_moments, "zoom", 0.3, 0.3),
    (s04_spot_you, "flash", -0.2, 0.0), (s05_present, "whip", 0.4, 0.4), (s06_slide4, "cut", 0.4, 0.2), (s07_scan, "zoom", 0.0, 0.0),
    (s08_ends, "fade", 0.2, 0.0), (s09_day, "whip", 0.4, 0.3), (s10_cant_see, "fade", -0.2, 0.0), (s11_study, "flash", 0.2, 0.3),
    (s12_ask, "cut", 0.2, 0.2), (s13_guess, "whip", 0.4, 0.3), (s14_result1, "zoom", 0.2, 0.0), (s15_coffee, "whip", 0.5, 0.5),
    (s16_sorry, "cut", 0.5, 0.4), (s17_what, "cut", 0.4, 0.2), (s18_haircut, "zoom", 0.5, 0.4), (s19_never, "cut", 0.5, 0.5),
    (s20_study2, "flash", 0.4, 0.3), (s21_study3, "whip", 0.2, 0.2), (s22_loud, "zoom", 0.0, 0.0), (s23_anchor, "whip", 0.0, 0.0),
    (s24_wait, "zoom", 0.2, 0.2), (s25_inside, "fade", 0.2, 0.0), (s26_room_spots, "flash", 0.3, 0.0), (s27_limits, "whip", 0.2, 0.0),
    (s28_regret, "fade", 0.4, 0.3), (s29_cta, "zoom", 0.6, 0.5), (s30_three, "whip", 0.5, 0.4), (s31_tip1, "whip", 0.3, 0.2),
    (s32_tip2, "whip", 0.5, 0.4), (s33_tip3, "whip", 0.6, 0.5), (s34_pro, "fade", 0.4, 0.2), (s35_week, "flash", 0.4, 0.4),
    (s36_shrug, "cut", 0.5, 0.4), (s37_nobody, "zoom", 0.7, 0.6), (s38_end, "fade", 0.7, 0.6),
]
TRANS = {"cut": 0.0, "flash": 0.22, "whip": 0.3, "zoom": 0.35, "fade": 0.45}
CAP_Y, CAP_SIZE = 1046, 44


def starts() -> list[float]:
    T = tl()
    return [0.0] + [T.s(i) - 0.15 for i in range(1, len(SCENES))]


def frame(t: float) -> str:
    T = tl()
    st = starts()
    i = max(k for k, s in enumerate(st) if s <= t)
    fn, trans, warm, leak = SCENES[i]
    body = run_scene(fn, t)
    d = TRANS[trans]
    if i > 0 and d and t < st[i] + d:
        k = (t - st[i]) / d
        prev = run_scene(SCENES[i - 1][0], t)
        e = e_io(k)
        if trans == "whip":
            body = (g(prev, f"translate({-W * e:.0f} 0)", extra=' filter="url(#whipblur)"')
                    + g(body, f"translate({W * (1 - e):.0f} 0)", extra=' filter="url(#whipblur)"' if k < 0.85 else ""))
        elif trans == "zoom":
            body = (g(prev, f"translate({W / 2} {H / 2}) scale({1 + 1.5 * e:.3f}) translate({-W / 2} {-H / 2})", opacity=1 - e)
                    + g(body, f"translate({W / 2} {H / 2}) scale({0.7 + 0.3 * e:.3f}) translate({-W / 2} {-H / 2})", opacity=e))
        elif trans == "flash":
            body = body + f'<rect width="{W}" height="{H}" fill="#fff8ec" opacity="{1 - k:.2f}"/>'
        elif trans == "fade":
            body = prev + g(body, opacity=e)
    out = [body, grade(t, warm, 0.8, leak), captions(t, T.groups, KEYWORDS, y=CAP_Y, size=CAP_SIZE)]
    fo = prog(t, T.duration - 0.6, T.duration)
    if fo > 0:
        out.append(f'<rect width="{W}" height="{H}" fill="#000" opacity="{fo:.2f}"/>')
    return doc("".join(out))


# ======================================================================== sound
def sound_events() -> list[tuple[float, str, float]]:
    T = tl()
    st = starts()
    ev = [(0.0, "heartbeat", 0.8), (1.1, "heartbeat", 0.6), (T.w(0, 8), "hit", 1.0), (T.w(0, 8) + 0.1, "pop", 0.8),
          (T.w(1, 11), "off", 1.0), (T.w(4, 6), "off", 1.2), (T.w(6, 5), "hit", 0.7), (T.w(13, 6), "pop", 0.8), (T.w(13, 7), "pop", 0.9),
          (T.w(14, 2), "riser", 0.5), (T.w(14, 14), "hit", 0.9), (T.w(17, 5), "hit", 1.0), (T.w(19, 3), "sparkle", 0.9),
          (T.w(20, 23), "riser", 0.4), (T.w(20, 31), "hit", 0.8), (T.w(22, 24), "heartbeat", 1.0), (T.w(23, 48), "pop", 0.7),
          (T.w(24, 45), "sparkle", 0.8), (T.w(25, 16), "sparkle", 0.9), (T.w(27, 58), "back", 1.0), (T.w(28, 35), "sparkle", 1.0),
          (T.w(32, 17), "hit", 0.7), (T.w(33, 29), "sparkle", 1.0), (T.w(35, 6), "pop", 0.6), (T.w(36, 4), "pop", 0.6),
          (T.w(37, 0), "sparkle", 1.0)]
    for x in (T.w(26, 15), T.w(26, 16), T.w(26, 17)):
        ev.append((x, "off", 0.8))
    for i, (_, trans, *_r) in enumerate(SCENES):
        if i and trans in ("whip", "zoom"):
            ev.append((st[i], "whoosh", 0.6))
    msg_t0, msg_t1 = T.w(9, 22), T.we(9, 32)
    for k in range(0, 56, 2):
        ev.append((msg_t0 + (msg_t1 - msg_t0) * k / 56, "tap", 0.5))
    return ev


def build_audio(out_wav: Path) -> Path:
    T = tl()
    narr = read_wav(NARRATION)
    music = music_bed(T.duration, [(0, "tense"), (T.s(5), "quiet"), (T.s(7), "tense"), (T.s(11), "lift"), (T.s(15), "warm"),
                                   (T.s(20), "lift"), (T.s(22), "tense"), (T.s(25), "quiet"), (T.s(28), "warm"), (T.s(34), "quiet"),
                                   (T.s(35), "warm"), (T.s(38), "end")])
    return write_wav(out_wav, mix(narr, music, sound_events(), music_gain=0.42, duck=0.4))


# ======================================================================== main
def sheet_times() -> list[float]:
    st = starts() + [tl().duration]
    return [st[i] + (st[i + 1] - st[i]) * 0.6 for i in range(len(SCENES))]


def scene_cuts() -> list[tuple[float, str]]:
    import inspect
    st = starts() + [tl().duration]
    src = Path(__file__).read_text(encoding="utf-8")
    shared = src.split("# ======================================================================== scenes")[0]
    common = (inspect.getsource(frame), repr(TRANS), sorted(KEYWORDS), MANIFEST.read_bytes(), END_HOLD, CAP_Y, CAP_SIZE,
              inspect.getsource(meeting_table), inspect.getsource(coffee_corner), inspect.getsource(two_shot), inspect.getsource(tip_banner))
    cuts = []
    for i, row in enumerate(SCENES):
        prev = inspect.getsource(SCENES[i - 1][0]) if i else ""
        cuts.append((st[i], scene_key(shared, common, inspect.getsource(row[0]), repr(row[1:]), prev, st[i:i + 2])))
    return cuts


def next_export(ex: Path) -> Path:
    k = 1
    while (ex / f"{VID}_animated_v{k}_16x9.mp4").exists():
        k += 1
    return ex / f"{VID}_animated_v{k}_16x9.mp4"


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "sheet"
    vis = P / "visuals"
    vis.mkdir(parents=True, exist_ok=True)
    if cmd == "sheet":
        print(still(frame, sheet_times(), vis / "contact_sheet_animated.png", cols=6, scale=0.2))
    elif cmd == "frame":
        tt = [float(x) for x in sys.argv[2:]]
        print(still(frame, tt, vis / "frames_animated.png", cols=min(3, len(tt)), scale=0.4))
    elif cmd == "render":
        import subprocess
        ex = P / "exports"
        ex.mkdir(parents=True, exist_ok=True)
        silent, stats = render_scenes(frame, scene_cuts(), tl().duration, ex / "_silent_animated_16x9.mp4", ex / "_cache_animated_16x9", workers=4)
        print("scenes:", stats)
        final = master(silent, build_audio(ex / "_mix_animated.wav"), next_export(ex))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(final), "-vf", "scale=1280:720", "-c:v", "libx264", "-crf", "25",
                        "-preset", "medium", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart",
                        str(final.with_name(final.stem.replace("_16x9", "") + "_preview_720p.mp4"))], check=True)
        print(final)
