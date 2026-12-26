"""Animated Short (9:16) cut from 'Why We Don't Reach Out to Old Friends'. Reuses the approved narration (no new TTS).

Not a slideshow: every frame is drawn from the time t (modules/motion_short.py). Characters blink, breathe and
change expression; the message is typed and deleted key by key in sync with the narration; the camera pushes,
pans and flips; metaphors (dashed "expected" heart vs the real one, drifting contacts, the long silence) carry
the research point. Structure: HOOK (the unsent message) -> CURIOSITY (Maya hesitates too) -> REVELATION
(Liu, Rim, Min & Min 2023) -> PAYOFF (she sends it; "being remembered").

Run:
  python stories/reach_out_short_animated.py audio      -> project + excerpt narration (data/projects/short-reach-out-animated)
  python stories/reach_out_short_animated.py sheet      -> contact sheet visuals/contact_sheet.png
  python stories/reach_out_short_animated.py render [--preview]  -> exports/short-reach-out_final_9x16.mp4 (+ 720p preview)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.common import atomic_write_text, read_json  # noqa: E402
from modules.motion_short import (ACCENT, CREAM, GOLD, H, INK, LIGHT, W, Look, Word, actor, blink, camera, caption_groups,  # noqa: E402
                                  captions, clamp, doc, e_back, e_in, e_io, e_out, e_spring, face_light, g, grade,
                                  heart_path, idle, key_pos, kinetic, lerp, master, mix, music_bed, particles,
                                  phone_in_hands, phone_ui, prog, backdrop, backlight, mood_overlay, pulse, read_wav, render_scenes, render_video, scene_key, still, text_w, txt,
                                  wob, write_wav)
from modules.short_excerpt import build_excerpt_audio, new_short_project  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "projects" / "why-we-dont-reach-out"
VID = "short-reach-out-animated"
DST = ROOT / "data" / "projects" / VID
TITLE = "She Typed It, Then Deleted It"

# (source paragraph, first word, end word (exclusive) or None, section)
CLIPS = [(6, 1, 10, "HOOK"), (1, 0, 18, "HOOK"), (2, 0, None, "HOOK"),
         (7, 0, 5, "CURIOSITY"), (7, 30, None, "CURIOSITY"), (8, 0, None, "CURIOSITY"), (9, 0, 6, "CURIOSITY"),
         (10, 0, 9, "REVELATION"), (13, 0, 10, "REVELATION [S1]"), (18, 29, None, "REVELATION [S1]"),
         (22, 0, None, "PAYOFF"), (28, 0, None, "PAYOFF"), (29, 0, 6, "PAYOFF"), (30, 15, None, "PAYOFF")]
GAP, END_PAD = 0.28, 1.2

SCRIPT = """---
title: "{title}"
format: short
video_id: short-reach-out-animated
source: "Excerpt of the approved script of 'Why We Don't Reach Out to Old Friends' (script_v002). Narration reused, no new audio. Animated motion-graphics Short (stories/reach_out_short.py)."
---

## HOOK
{p0}

{p1}

{p2}

## CURIOSITY
{p3}

{p4}

{p5}

{p6}

## REVELATION
{p7}

{p8} [S1]

{p9} [S1]

## PAYOFF
{p10}

{p11}

{p12}

{p13}
"""

CLAIRE = Look("#c9736b", "#f1c9a5", "#a0522d", "long")
MAYA = Look("#5f8f8b", "#8d5a3b", "#1c1410", "curly")
WRITER = Look("#d9a441", "#c68a5e", "#1f1611", "short")
FRIEND = Look("#8aa37b", "#e9b48f", "#6b4a2b", "bun")
MESSAGE = "Hey! This song just came on and I thought of you."
FINAL_MSG = "Our song just came on in the grocery store. I laughed out loud next to the oatmeal. I miss you."
KEYWORDS = {"two-line", "hard", "send", "deletes", "letter", "can't", "see", "text", "long", "anymore", "closes",
            "psychologists", "tested", "appreciated", "more", "expected", "drifted", "surprise", "awkward",
            "misjudge", "most", "silence", "weird", "matter", "presses", "buzzes", "interrupting", "remembered"}


# ======================================================================== timeline from the narration
class TL:
    def __init__(self) -> None:
        m = read_json(DST / "audio" / "manifest.json")
        self.duration = m["duration"]
        self.segs = m["segments"]
        self.words = [Word(w["text"], w["start"], w["end"]) for w in m["words"]]
        for i in range(len(self.segs)):  # sentence case at the start of every clip ("why" -> "Why")
            first = next(w for w, mw in zip(self.words, m["words"]) if mw["paragraph"] == i)
            first.text = first.text[0].upper() + first.text[1:]
        self.by_seg = [[Word(w["text"], w["start"], w["end"]) for w in m["words"] if w["paragraph"] == i]
                       for i in range(len(self.segs))]
        self.groups = caption_groups(self.words)

    def w(self, seg: int, i: int) -> float:
        return self.by_seg[seg][i].start

    def we(self, seg: int, i: int) -> float:
        return self.by_seg[seg][i].end

    def s(self, seg: int) -> float:
        return self.segs[seg]["start"]

    def e(self, seg: int) -> float:
        return self.segs[seg]["end"]


T: TL | None = None


def tl() -> TL:
    global T
    if T is None:
        T = TL()
    return T


def type_schedule(seg: int, first_word: int, text: str) -> list[float]:
    """Time at which each character of ``text`` is typed, spread over the spoken words."""
    ws = tl().by_seg[seg][first_word:]
    times, wi = [], 0
    toks = text.split(" ")
    for k, tok in enumerate(toks):
        w = ws[min(wi, len(ws) - 1)]
        a, b = w.start - 0.08, max(w.end - 0.05, w.start + 0.05)
        for j, _ in enumerate(tok):
            times.append(a + (b - a) * j / max(1, len(tok)))
        if k < len(toks) - 1:
            times.append(b)  # the space
        wi += 1
    return times


# ======================================================================== shared drawing
def bubble(cx: float, cy: float, text: str, w: float, k: float, tail: tuple[float, float] | None = None,
           dim: float = 0.0, size: float = 50) -> str:
    """Thought bubble that pops in (k 0..1) and can wilt (dim 0..1)."""
    if k <= 0:
        return ""
    from modules.illustration_kit import _wrap
    lines = _wrap(text, max(8, int(w / (size * 0.52))))
    h = 70 + len(lines) * size * 1.15
    col = "#ffffff" if dim < 0.5 else "#cfc8be"
    out = [f'<ellipse cx="{cx}" cy="{cy}" rx="{w / 2 + 30}" ry="{h / 2 + 22}" fill="{col}"/>']
    for dx, dy, r in [(-w / 2.6, -h / 2.2, 46), (0, -h / 2 - 6, 52), (w / 2.6, -h / 2.2, 46), (-w / 2.2, h / 2.6, 40), (w / 2.2, h / 2.6, 40)]:
        out.append(f'<circle cx="{cx + dx}" cy="{cy + dy}" r="{r}" fill="{col}"/>')
    if tail:
        tx, ty = tail
        for f, r in ((0.55, 20), (0.8, 12)):
            out.append(f'<circle cx="{lerp(cx, tx, f)}" cy="{lerp(cy + h / 2, ty, f)}" r="{r}" fill="{col}"/>')
    for i, l in enumerate(lines):
        out.append(txt(cx, cy - (len(lines) - 1) * size * 0.575 + i * size * 1.15 + size * 0.36, l, size, "#2a2420" if dim < 0.5 else "#6d655c"))
    sc = e_back(k) * (1 - 0.25 * dim)
    return g("".join(out), f"translate({cx} {cy + dim * 40}) scale({sc:.3f}) translate({-cx} {-cy})", opacity=min(1, k * 2) * (1 - 0.45 * dim))


def kitchen_photo(x: float, y: float, w: float, h: float, laugh_t: float = 0.0) -> str:
    """The shared memory: Claire and Maya laughing in their tiny kitchen (animated)."""
    s = h / 420
    vw = 420 * w / h
    people = (actor(CLAIRE, vw / 2 - 70, 330, 0.5, smile=1, mouth_open=0.6 + 0.3 * abs(math.sin(laugh_t * 7)), happy_eyes=1,
                    tilt=4 * math.sin(laugh_t * 5))
              + actor(MAYA, vw / 2 + 70, 330, 0.5, smile=1, mouth_open=0.7 + 0.3 * abs(math.sin(laugh_t * 6 + 1)), happy_eyes=1,
                      tilt=-4 * math.sin(laugh_t * 5 + 1)))
    return (f'<rect x="{x - 14}" y="{y - 14}" width="{w + 28}" height="{h + 28}" fill="#ffffff" filter="url(#softshadow)"/>'
            f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="0 0 {vw} 420" preserveAspectRatio="xMidYMid slice">'
            f'<rect width="100%" height="420" fill="#f3d9b8"/><rect y="250" width="100%" height="170" fill="#c9a27e"/>'
            f'<rect x="20" y="40" width="120" height="90" fill="#a9c3d6"/><rect x="{vw - 140}" y="60" width="110" height="20" fill="#8a6d58"/>'
            f'<circle cx="{vw - 110}" cy="50" r="14" fill="#d98e5f"/>{people}</svg>')


def notes(t: float, x: float, y: float, n: int = 4, col: str = GOLD, opacity: float = 1.0) -> str:
    """Floating music notes (the song) drifting up and swaying."""
    out = []
    for k in range(n):
        ph = (t * 0.45 + k / n) % 1.0
        nx = x + (k - n / 2) * 120 + math.sin(t * 2 + k) * 30
        ny = y - ph * 520
        a = math.sin(math.pi * ph) * opacity
        rot = -20 + 15 * math.sin(t * 3 + k)
        out.append(g(f'<ellipse cx="0" cy="0" rx="22" ry="16" fill="{col}" transform="rotate(-20)"/>'
                     f'<rect x="16" y="-80" width="7" height="80" fill="{col}"/><path d="M23,-80 q30,10 26,40" stroke="{col}" stroke-width="7" fill="none"/>',
                     f"translate({nx:.1f} {ny:.1f}) rotate({rot:.1f}) scale({0.9 + 0.3 * (k % 2)})", opacity=a))
    return "".join(out)


def aisle(t: float, pan: float) -> str:
    """Grocery aisle with three parallax depths (pan in px moves layers at different speeds)."""
    cols = ["#ffb627", "#ef476f", "#06d6a0", "#3a86ff", "#ff7f50", "#8ecae6"]
    out = [backdrop("day", t), f'<rect y="0" width="{W}" height="220" fill="#ffffff" opacity="0.25"/>']
    for i in range(6):   # ceiling lights
        lx = (i * 260 - pan * 0.2) % (W + 260) - 130
        out.append(f'<rect x="{lx}" y="90" width="180" height="22" rx="11" fill="#fff8e6"/><ellipse cx="{lx + 90}" cy="140" rx="160" ry="60" fill="url(#softglow)" opacity="0.6"/>')
    for depth, (y0, sh, sp) in enumerate([(300, 0.75, 0.35), (260, 1.0, 0.7)]):
        for side in (-1, 1):
            base = 0 if side < 0 else W - 360 * sh
            for r in range(5):
                y = y0 + r * 230 * sh
                out.append(f'<rect x="{base - 40}" y="{y + 175 * sh}" width="{400 * sh + 80}" height="{18 * sh}" fill="#8a6d58"/>')
                for c in range(6):
                    bx = base + ((c * 70 * sh - pan * sp * side) % (420 * sh)) - 30
                    out.append(f'<rect x="{bx:.1f}" y="{y + (40 + (c % 2) * 14) * sh:.1f}" width="{56 * sh:.1f}" height="{(130 - (c % 2) * 14) * sh:.1f}" '
                               f'rx="6" fill="{cols[(r + c + depth + (side > 0)) % 6]}"/>')
    out.append(f'<rect y="1500" width="{W}" height="420" fill="#f0a868"/><rect y="1500" width="{W}" height="12" fill="#c9733f" opacity="0.6"/>')
    out.append(f'<rect x="390" y="230" width="300" height="56" rx="14" fill="#8a6d58"/>' + txt(540, 272, "AISLE 7", 36, LIGHT))
    return "".join(out)


def office(t: float) -> str:
    """Maya's office on her lunch break: window with drifting clouds, desk, plant."""
    out = [backdrop("golden", t), '<rect x="140" y="230" width="800" height="620" rx="10" fill="#6cc3f0" stroke="#7a4a3a" stroke-width="18"/>',
           '<rect x="140" y="230" width="800" height="300" fill="#ffffff" opacity="0.18"/>']
    for k in range(3):
        cx = (200 + k * 320 + t * 18 * (k + 1)) % 1000 + 60
        out.append(f'<g opacity="0.9"><ellipse cx="{cx}" cy="{360 + k * 120}" rx="90" ry="30" fill="#fff"/>'
                   f'<ellipse cx="{cx + 50}" cy="{345 + k * 120}" rx="60" ry="32" fill="#fff"/></g>')
    out.append('<circle cx="820" cy="330" r="46" fill="#fff4dc" opacity="0.9"/>')
    out.append('<line x1="540" y1="230" x2="540" y2="850" stroke="#5a4a40" stroke-width="14"/>')
    out.append('<rect x="760" y="900" width="220" height="80" rx="14" fill="#8a6d58"/>' + txt(870, 955, "12:40", 46, LIGHT))
    return "".join(out)


def thumb_trem(t: float, amt: float) -> tuple[float, float]:
    return wob(t, 11, 14) * amt, wob(t, 13, 17) * amt


# ======================================================================== scenes
def s_hook(t: float) -> str:
    """0. The unsent message: glowing send button, a trembling thumb that won't press."""
    T_ = tl()
    hard = T_.w(0, 6)
    send_w = T_.w(0, 8)
    b = [backdrop("night", t), particles(t, 40, 3, (0, 0, W, H), "#a9c4ff", 5, 12, 0.45)]
    b.append(f'<circle cx="540" cy="1150" r="{700 + 40 * math.sin(t * 3)}" fill="url(#glow)" opacity="0.18"/>')
    # thumb approaches send, freezes just above it, pulls back at "send?"
    sx, sy = 530, 773
    approach = e_io(prog(t, 0.0, hard))
    retreat = e_out(prog(t, send_w, send_w + 0.6))
    tx = lerp(420, sx + 6, approach) + 60 * retreat
    ty = lerp(1000, sy + 40, approach) + 120 * retreat
    dx, dy = thumb_trem(t, 6 + 10 * prog(t, hard - 0.4, hard))
    ui = phone_ui(540, 1120, 1.08, "Maya", [("in", "Happy birthday!! Miss you", 1.0)], draft=MESSAGE, cursor=(t * 2) % 1 < 0.5,
                  send=0.6 + 0.4 * math.sin(t * 6), thumb=(tx + dx, ty + dy, 0), skin=CLAIRE.skin, sleeve=CLAIRE.shirt)
    b.append(ui)
    ring = (t * 1.4) % 1.0
    b.append(f'<circle cx="{540 + (530 - 300) * 1.08:.0f}" cy="{1120 + (773 - 590) * 1.08:.0f}" r="{50 + 120 * ring:.0f}" fill="none" '
             f'stroke="{ACCENT}" stroke-width="6" opacity="{(1 - ring) * 0.8:.2f}"/>')
    z = lerp(1.0, 1.12, e_io(prog(t, 0, 3.2)))
    return camera("".join(b), t, zoom=z, cx=620, cy=1200, shake=4, seed=1)


def s_aisle_type(t: float) -> str:
    """1. Cereal aisle (parallax), the song is playing; she takes out her phone and types the message key by key."""
    T_ = tl()
    hey = T_.w(1, 7)
    sched = type_schedule(1, 7, MESSAGE)
    zoom_in = e_io(prog(t, hey - 0.55, hey - 0.05))
    out = []
    if zoom_in < 1:
        pan = t * 40
        lift = e_back(prog(t, T_.s(1) - 0.1, T_.w(1, 4)))
        world = [aisle(t, pan)]
        world.append(notes(t, 540, 760, 4, GOLD, 0.9))
        cs = 2.0
        world.append(backlight(540, 1080, cs, "day"))
        world.append(actor(CLAIRE, 540, 1080, cs, smile=0.8, **idle(t, 2), gaze=(0.3 * lift, 0.6 * lift)))
        if lift > 0:
            world.append(g(phone_in_hands(CLAIRE, 540, 1080, cs, lit=lift), f"translate(0 {(1 - lift) * 500:.0f})"))
            world.append(face_light(540, 900, cs, 0.5 * lift))
        out.append(camera("".join(world), t, zoom=lerp(1.0, 5.5, e_in(zoom_in)), cx=540, cy=1380, shake=3, seed=2))
    if zoom_in > 0:
        n = sum(1 for x in sched if x <= t)
        typed = MESSAGE[:n]
        nxt = MESSAGE[n] if n < len(MESSAGE) else None
        tnext = sched[n] if n < len(sched) else t + 1
        tprev = sched[n - 1] if n > 0 else t - 1
        kp = key_pos(nxt, 20, 860, 560) if nxt else None
        press = max(0.0, 1 - (t - tprev) / 0.08) if n else 0
        thumb = (kp[0], kp[1], press) if kp else (470, 1000, 0)
        if kp and n:
            kprev = key_pos(MESSAGE[n - 1], 20, 860, 560) or kp
            k = e_io(prog(t, tprev, tnext))
            thumb = (lerp(kprev[0], kp[0], k), lerp(kprev[1], kp[1], k) - 18 * math.sin(math.pi * k), press)
        key = MESSAGE[n - 1] if n else None
        ui = [backdrop("sunrise", t), notes(t, 540, 700, 3, "#ffffff", 0.55)]
        ui.append(phone_ui(540, 1140, 1.08, "Maya", [("in", "Happy birthday!! Miss you", 1.0)], draft=typed, cursor=True,
                           send=0.25 if typed else 0, key=key, key_k=press, thumb=thumb, skin=CLAIRE.skin, sleeve=CLAIRE.shirt))
        sc = lerp(1.6, 1.0, e_out(prog(t, hey - 0.35, hey + 0.2)))
        out.append(g(camera("".join(ui), t, zoom=sc * lerp(1.0, 1.06, prog(t, hey, T_.e(1))), cx=540, cy=1150, shake=2, seed=3),
                     opacity=e_out(prog(t, hey - 0.35, hey - 0.1))))
    return "".join(out)


def s_delete(t: float) -> str:
    """2. She stares at it... then deletes it, one letter at a time. Deleted letters float away like ash."""
    T_ = tl()
    d0, d1 = T_.w(2, 2), T_.e(2) + 0.1
    n_del = int(len(MESSAGE) * (e_in(prog(t, d0, d1)) * 0.7 + prog(t, d0, d1) * 0.3))
    typed = MESSAGE[: len(MESSAGE) - n_del]
    b = [backdrop("night", t),
         f'<circle cx="540" cy="760" r="620" fill="url(#glow)" opacity="{0.22 - 0.12 * prog(t, d0, d1):.2f}"/>']
    # her face above the phone, lit by the screen
    sad = prog(t, d0 - 0.4, d0 + 0.6)
    b.append(actor(CLAIRE, 540, 820, 2.5, smile=lerp(0.2, -0.5, sad), worry=lerp(0.2, 1.0, sad), gaze=(0, 1),
                   blink_k=blink_shut(t, d1 - 0.2), nod=10 * sad, breath=math.sin(t * 2), tilt=-3 * sad))
    b.append(face_light(540, 620, 2.5, 0.55))
    press = pulse(t * 1.0, d0 + ((t - d0) // 0.09) * 0.09, 0.09) if d0 <= t <= d1 else 0
    kp = key_pos("\b", 20, 860, 560)
    ui = phone_ui(540, 1330, 0.98, "Maya", [("in", "Happy birthday!! Miss you", 1.0)], draft=typed, cursor=(t * 2) % 1 < 0.5,
                  send=0.25 if typed else 0, key="\b" if d0 <= t <= d1 else None, key_k=press,
                  thumb=(kp[0], kp[1], press) if t >= d0 - 0.3 else (470, 1030, 0), skin=CLAIRE.skin, sleeve=CLAIRE.shirt)
    b.append(ui)
    # ash: each deleted character drifts up and fades
    for i in range(n_del):
        ci = len(MESSAGE) - 1 - i
        ch = MESSAGE[ci]
        if ch == " ":
            continue
        td = d0 + (d1 - d0) * (i / len(MESSAGE))
        a = t - td
        if a < 0 or a > 1.6:
            continue
        x0 = 540 + (-200 + (ci % 19) * 24) * 0.98
        y0 = 1330 + (760 - 590) * 0.98 - (ci // 19) * 46
        b.append(txt(x0 + math.sin(a * 3 + ci) * 30, y0 - a * 260, ch, 46, LIGHT, opacity=max(0, 1 - a / 1.6)))
    z = lerp(1.0, 1.12, e_io(prog(t, T_.s(2) - 0.4, d1)))
    return camera("".join(b), t, zoom=z, cx=540, cy=1100, rot=-1.5 * prog(t, d0, d1), shake=2, seed=4)


def blink_shut(t: float, a: float) -> float:
    """A slow, deliberate eye-close at time a (disappointment)."""
    return pulse(t, a, 0.5) if a <= t <= a + 0.5 else 0.0


def s_cant_see(t: float) -> str:
    """3. 'Here's what Claire can't see': camera pulls back and whip-pans across the country to Maya."""
    T_ = tl()
    a, b_ = T_.s(3) - 0.15, T_.e(3) + 0.25
    k = e_io(prog(t, a + 0.2, b_))
    pano = []
    # sky changes from evening (Claire) to midday (Maya)
    pano.append(f'<defs><linearGradient id="pano_sky" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#2d2a78"/>'
                f'<stop offset="0.35" stop-color="#e0627e"/><stop offset="0.6" stop-color="#ffb36b"/><stop offset="1" stop-color="#5fb8ea"/></linearGradient></defs>'
                f'<rect x="0" y="0" width="{3 * W}" height="{H}" fill="url(#pano_sky)"/>')
    pano.append('<circle cx="300" cy="420" r="60" fill="#f4ead8"/><circle cx="2700" cy="380" r="80" fill="#fff4dc"/>')
    for layer, (yb, col, sp) in enumerate([(1250, "#5a3f8a", 0.6), (1400, "#2f2560", 1.0)]):
        pts = " ".join(f"{x},{yb - 120 * abs(math.sin(x / (300 + layer * 140)))}" for x in range(0, 3 * W + 60, 60))
        pano.append(f'<polygon points="0,{H} {pts} {3 * W},{H}" fill="{col}" opacity="{0.8 + 0.2 * layer}"/>')
    for cx_ in (420, 2740):   # two little cities
        for i in range(6):
            hgt = 160 + (i * 53) % 140
            pano.append(f'<rect x="{cx_ - 180 + i * 62}" y="{1330 - hgt}" width="52" height="{hgt}" fill="#24324a"/>'
                        f'<rect x="{cx_ - 168 + i * 62}" y="{1350 - hgt}" width="10" height="12" fill="#f5c77e" opacity="0.8"/>')
    # dotted path and a traveling spark
    path_pts = [(420 + i * (2320 / 40), 1000 - 260 * math.sin(math.pi * i / 40)) for i in range(41)]
    for i, (px, py) in enumerate(path_pts):
        if i % 2 == 0:
            pano.append(f'<circle cx="{px:.0f}" cy="{py:.0f}" r="7" fill="{LIGHT}" opacity="0.7"/>')
    sp = path_pts[int(k * 40)]
    pano.append(f'<circle cx="{sp[0]:.0f}" cy="{sp[1]:.0f}" r="60" fill="url(#glow)"/><circle cx="{sp[0]:.0f}" cy="{sp[1]:.0f}" r="14" fill="#fff"/>')
    pano.append(txt(420, 1560, "Claire", 54, LIGHT) + txt(2740, 1560, "Maya", 54, "#2a2420"))
    pano.append(f'<circle cx="420" cy="1180" r="90" fill="url(#glow)" opacity="0.8"/><circle cx="420" cy="1180" r="14" fill="{ACCENT}"/>')
    pano.append(f'<circle cx="2740" cy="1180" r="14" fill="#5f8f8b"/>')
    pano.append(particles(t, 30, 9, (0, 0, 3 * W, 1100), "#ffffff", 3, 10, 0.4))
    cam_x = lerp(420, 2740, k)
    zoom = 1.0 + 0.12 * (1 - math.sin(math.pi * k))
    world = camera("".join(pano), t, zoom=zoom, cx=cam_x, cy=1100, shake=2, seed=5)
    # whip blur in the fastest part
    blur = math.sin(math.pi * k) ** 3
    out = world if blur < 0.2 else g(world, extra=' filter="url(#whipblur)"')
    out += kinetic(t, T_.w(3, 2), 540, 420, "WHAT CLAIRE", 120, LIGHT, out_t=b_ - 0.1)
    out += kinetic(t, T_.w(3, 3), 540, 560, "CAN'T SEE", 140, GOLD, out_t=b_ - 0.1)
    return out


def s_maya(t: float) -> str:
    """4. Maya on her lunch break: the old photo, 'I should text Claire'... then the doubts circle in."""
    T_ = tl()
    t_should, t_then, t_prob = T_.w(4, 2), T_.w(4, 6), T_.w(4, 12)
    doubt = e_io(prog(t, t_then, T_.e(4)))
    b = [office(t)]
    b.append(f'<rect x="60" y="1420" width="960" height="40" rx="10" fill="#8a6d58"/>')
    # the memory floats up from her phone
    ph_k = e_out(prog(t, T_.s(4) - 0.2, T_.s(4) + 0.6))
    py_ = lerp(1300, 660, ph_k) + 10 * math.sin(t * 1.6)
    b.append(g(kitchen_photo(300, py_ - 180, 480, 330, t), f"rotate({-4 + 3 * math.sin(t * 0.9)} 540 {py_})",
               opacity=ph_k * (1 - 0.55 * doubt)))
    ms = 1.9
    b.append(backlight(540, 1180, ms, "golden", 1 - doubt))
    b.append(actor(MAYA, 540, 1180, ms, smile=lerp(0.9, -0.45, doubt), worry=doubt, gaze=(lerp(0, -0.5, doubt), lerp(-0.6, 1, doubt)),
                   nod=18 * doubt, **{k: v for k, v in idle(t, 6).items() if k != "tilt"}, tilt=lerp(-4, 3, doubt) + wob(t, 6) * 1.5))
    b.append(phone_in_hands(MAYA, 540, 1180, ms, lit=1.0, thumb=0.5 + 0.5 * math.sin(t * 3) * (1 - doubt)))
    b.append(face_light(540, 1000, ms, 0.4))
    # thoughts
    k1 = prog(t, t_should - 0.1, t_should + 0.3)
    b.append(bubble(540 + 30 * wob(t, 2), 380, "I should text Claire.", 640, k1, tail=(560, 720), dim=prog(t, t_then, t_then + 0.5)))
    if t >= t_then:
        # doubts orbit her head (overthinking)
        thoughts = [("It's been so long.", t_then + 0.5), ("She probably doesn't", t_prob), ("even think about me", T_.w(4, 16)),
                    ("anymore.", T_.w(4, 19))]
        for i, (s, ta) in enumerate(thoughts):
            kk = prog(t, ta - 0.1, ta + 0.25)
            if kk <= 0:
                continue
            ang = (t - ta) * 0.55 + i * 1.57
            cx, cy = 540 + 70 * math.cos(ang * 1.4), 560 + i * 96 + 14 * math.sin(ang * 1.4)
            b.append(g(txt(cx, cy, s, 48, "#ffffff", stroke="#2b2f3a", sw=12), opacity=e_out(kk) * (0.75 + 0.25 * math.sin(ang))))
    # shadows creep in from the edges
    b.append(mood_overlay("teal", doubt) + f'<rect width="{W}" height="{H}" fill="url(#dark_edge)" opacity="{0.6 * doubt:.2f}"/>')
    z = lerp(1.0, 1.25, e_io(prog(t, t_then, T_.e(4) + 0.3)))
    return camera("".join(b), t, zoom=z, cx=540, cy=lerp(1100, 950, doubt), shake=2, seed=6)


def s_close(t: float) -> str:
    """5. 'She closes the app.' The photo on her screen collapses like an old TV, the room dims."""
    T_ = tl()
    a = T_.w(5, 1)
    k = prog(t, a, a + 0.45)
    b = [backdrop("plum", t)]
    b.append(f'<circle cx="540" cy="900" r="700" fill="url(#glow)" opacity="{0.3 * (1 - k):.2f}"/>')
    b.append(f'<rect x="200" y="260" width="680" height="1300" rx="90" fill="#0e1015"/>')
    sy = max(0.01, 1 - e_in(k * 1.6))
    sx = 1 - e_in(prog(k, 0.6, 1.0))
    scr = (f'<rect x="232" y="292" width="616" height="1236" rx="64" fill="{CREAM}"/>' + kitchen_photo(280, 600, 520, 400, t)
           + txt(540, 1150, "3 years ago", 44, "#8a6d58", weight=800))
    if sx > 0.01:
        b.append(g(scr + f'<rect x="232" y="292" width="616" height="1236" rx="64" fill="#fff" opacity="{0.8 * prog(k, 0.3, 0.6):.2f}"/>',
                   f"translate(540 910) scale({sx:.3f} {sy:.3f}) translate(-540 -910)"))
    # her thumb taps the home bar
    b.append(g(f'<path d="M0,0 Q-30,120 20,300 L200,300 Q190,140 100,-10 Q60,-50 0,0 Z" fill="{MAYA.skin}"/>',
               f"translate({620 + 30 * (1 - prog(t, a - 0.3, a))} {1430 + 60 * (1 - prog(t, a - 0.3, a))}) rotate(-20)"))
    return camera("".join(b), t, zoom=lerp(1.08, 1.0, prog(t, T_.s(5) - 0.2, a + 0.5)), cx=540, cy=900, shake=1.5, seed=7)


def s_split(t: float) -> str:
    """6. 'Two people. Same memory. Same hesitation.' Split screen, the same photo between them."""
    T_ = tl()
    t_two, t_mem, t_hes = T_.w(6, 0), T_.w(6, 2), T_.w(6, 4)
    op = e_out(prog(t, t_two - 0.2, t_two + 0.35))
    top = [backdrop("dusk", t, 2, W, 960) + f'<rect width="{W}" height="0" fill="none"/><rect x="760" y="120" width="220" height="260" fill="#1b2638" stroke="#5a4a40" stroke-width="10"/>'
           '<circle cx="920" cy="190" r="22" fill="#f4ead8"/>']
    hes = prog(t, t_hes - 0.1, t_hes + 0.5)
    mem = prog(t, t_mem - 0.1, t_mem + 0.4)
    top.append(actor(CLAIRE, 300, 620, 1.35, smile=lerp(0.4, -0.2, hes), worry=hes, gaze=(0.6 * mem, 0.8), **idle(t, 2)))
    top.append(phone_in_hands(CLAIRE, 300, 620, 1.35, lit=1))
    top.append(face_light(300, 520, 1.35, 0.4))
    bot = [f'<g transform="translate(0 960)">{backdrop("golden", t, 2, W, 960)}</g><rect y="960" width="{W}" height="0" fill="none"/><rect x="100" y="1080" width="220" height="260" fill="#a9c3d6" stroke="#5a4a40" stroke-width="10"/>']
    bot.append(actor(MAYA, 780, 1560, 1.35, smile=lerp(0.4, -0.2, hes), worry=hes, gaze=(-0.6 * mem, -0.8), **idle(t, 5)))
    bot.append(phone_in_hands(MAYA, 780, 1560, 1.35, lit=1))
    out = [g("".join(top), f"translate(0 {-(1 - op) * 960:.0f})"), g("".join(bot), f"translate(0 {(1 - op) * 960:.0f})")]
    out.append(f'<rect x="0" y="952" width="{W}" height="16" fill="{GOLD}" opacity="{op:.2f}"/>')
    if mem > 0:
        out.append(g(kitchen_photo(330, 820, 420, 280, t), f"translate(540 960) scale({e_back(mem) * (1 + 0.03 * math.sin(t * 4)):.3f}) rotate({4 * math.sin(t * 1.3):.1f}) translate(-540 -960)"))
    # hovering, trembling thumbs: the hesitation
    if hes > 0:
        for (px, py) in ((300, 620 + 150 * 1.35), (780, 1560 + 150 * 1.35)):
            dx, dy = thumb_trem(t, 5)
            out.append(f'<circle cx="{px + dx:.0f}" cy="{py - 40 + dy:.0f}" r="{36 + 12 * math.sin(t * 9):.0f}" fill="none" stroke="{ACCENT}" stroke-width="5" opacity="{0.8 * hes:.2f}"/>')
    out.append(kinetic(t, t_two, 540, 260, "TWO PEOPLE.", 120, LIGHT, out_t=t_mem - 0.15))
    out.append(kinetic(t, t_mem, 540, 260, "SAME MEMORY.", 120, GOLD, out_t=t_hes - 0.15))
    out.append(kinetic(t, t_hes, 540, 260, "SAME HESITATION.", 104, ACCENT))
    return camera("".join(out), t, zoom=lerp(1.0, 1.05, prog(t, t_two, T_.e(6))), shake=2, seed=8)


def s_tested(t: float) -> str:
    """7. 'Psychologists have tested exactly this moment': a research paper slides in, stamped TESTED."""
    T_ = tl()
    t_psy, t_test, t_moment = T_.w(7, 3), T_.w(7, 5), T_.w(7, 6)
    b = [backdrop("teal", t)]
    gs = (t * 20) % 60
    for i in range(-1, 34):
        b.append(f'<line x1="0" y1="{i * 60 + gs:.0f}" x2="{W}" y2="{i * 60 + gs:.0f}" stroke="#ffffff" stroke-opacity="0.08" stroke-width="2"/>')
    for i in range(0, 19):
        b.append(f'<line x1="{i * 60}" y1="0" x2="{i * 60}" y2="{H}" stroke="#ffffff" stroke-opacity="0.06" stroke-width="2"/>')
    k = e_back(prog(t, t_psy - 0.4, t_psy + 0.2), 1.2)
    paper = [f'<rect x="150" y="330" width="780" height="900" rx="24" fill="#ffffff" filter="url(#softshadow)"/>',
             txt(540, 430, "Journal of Personality and", 40, "#8a6d58", weight=800),
             txt(540, 480, "Social Psychology · 2023", 40, "#8a6d58", weight=800),
             f'<rect x="230" y="515" width="620" height="5" fill="{ACCENT}"/>',
             txt(540, 600, "The Surprise of Reaching Out:", 46, INK),
             txt(540, 660, "Appreciated More Than We Think", 46, INK),
             txt(540, 740, "Liu, Rim, Min & Min", 42, "#5a4f55", weight=800)]
    for i in range(5):
        paper.append(f'<rect x="230" y="{800 + i * 40}" width="{620 - (i % 3) * 90}" height="16" rx="8" fill="#e3dbd0"/>')
    paper.append(txt(540, 1110, "13 studies · nearly 6,000 people", 44, ACCENT))
    b.append(g("".join(paper), f"translate(0 {(1 - k) * 1200:.0f}) rotate({-3 * (1 - k) + 1.5 * math.sin(t * 0.8):.2f} 540 780)"))
    # the moment under the magnifier: two phones, both hesitating
    mk = e_out(prog(t, t_moment - 0.2, t_moment + 0.4))
    if mk > 0:
        mx, my = lerp(1300, 720, mk), 960 + 30 * math.sin(t * 2)
        lens = (f'<circle cx="{mx}" cy="{my}" r="180" fill="#fff8ec" stroke="#3a3f4f" stroke-width="22"/>'
                f'<rect x="{mx - 100}" y="{my - 70}" width="70" height="120" rx="12" fill="#14161a"/><rect x="{mx - 93}" y="{my - 62}" width="56" height="104" rx="8" fill="{GOLD}"/>'
                f'<rect x="{mx + 30}" y="{my - 70}" width="70" height="120" rx="12" fill="#14161a"/><rect x="{mx + 37}" y="{my - 62}" width="56" height="104" rx="8" fill="{GOLD}"/>'
                f'<path d="M{mx - 30},{my - 10} q30,-40 60,0" stroke="{ACCENT}" stroke-width="6" fill="none" stroke-dasharray="10 10"/>'
                f'<line x1="{mx + 125}" y1="{my + 125}" x2="{mx + 260}" y2="{my + 260}" stroke="#3a3f4f" stroke-width="40" stroke-linecap="round"/>')
        b.append(g(lens, opacity=mk))
    sk = prog(t, t_test, t_test + 0.18)
    if sk > 0:
        s = lerp(2.4, 1.0, e_out(sk))
        b.append(g(f'<rect x="-230" y="-70" width="460" height="140" rx="18" fill="none" stroke="{ACCENT}" stroke-width="12"/>'
                   + txt(0, 38, "TESTED", 110, ACCENT, font="Anton", weight=400, ls=6),
                   f"translate(560 1330) rotate(-8) scale({s:.3f})", opacity=sk))
    z = lerp(1.06, 1.0, e_out(prog(t, T_.s(7) - 0.3, T_.e(7))))
    return camera("".join(b), t, zoom=z, cx=540, cy=900, shake=2 + 14 * pulse(t, t_test, 0.25), seed=9)


def s_hearts(t: float) -> str:
    """8. 'The friends appreciated the notes more than the writers expected': the real heart outgrows the dashed one."""
    T_ = tl()
    t_app, t_notes, t_more, t_exp = T_.w(8, 2), T_.w(8, 4), T_.w(8, 5), T_.w(8, 9)
    b = [backdrop("plum", t), f'<circle cx="540" cy="760" r="620" fill="url(#glow)" opacity="0.25"/>',
         particles(t, 50, 12, (0, 0, W, H), GOLD, 4, 18, 0.5)]
    # writer (left) and friend (right) at the bottom
    b.append(actor(WRITER, 250, 1500, 1.1, smile=lerp(0.2, 0.7, prog(t, t_exp, t_exp + 0.5)), worry=0.5 * (1 - prog(t, t_exp, t_exp + 0.6)),
                   gaze=(0.8, -0.2), **idle(t, 3)))
    happy = prog(t, t_app, t_app + 0.4)
    b.append(actor(FRIEND, 830, 1500, 1.1, smile=lerp(0.3, 1, happy), mouth_open=0.5 * happy, happy_eyes=happy, gaze=(-0.8, -0.2), **idle(t, 4)))
    # the note flies from writer to friend
    nk = e_io(prog(t, T_.s(8) - 0.3, t_app + 0.1))
    if 0 < nk < 1:
        nx, ny = lerp(330, 750, nk), 1250 - 260 * math.sin(math.pi * nk)
        b.append(g('<rect x="-50" y="-34" width="100" height="68" rx="6" fill="#fff"/><path d="M-50,-34 L0,8 L50,-34" stroke="#d9cfc2" stroke-width="5" fill="none"/>',
                   f"translate({nx:.0f} {ny:.0f}) rotate({lerp(-20, 20, nk):.0f})"))
    # dashed heart = what the writer expected; solid heart = what the friend felt
    cx, cy = 540, 740
    exp_s = 3.0 * e_out(prog(t, T_.s(8) - 0.2, T_.s(8) + 0.5))
    felt = 3.0 * e_out(prog(t, t_app, t_app + 0.5)) + 1.3 * e_spring(prog(t, t_more, t_more + 0.7))
    b.append(heart_path(cx, cy, felt * (1 + 0.03 * math.sin(t * 8)), fill=ACCENT, opacity=0.95))
    b.append(heart_path(cx, cy, exp_s, fill="none", stroke="#ffffff", sw=4 / max(exp_s, 0.1), dash="6 5", opacity=0.9))
    if t > t_more:
        for i in range(10):   # sparkles where it overflows
            a = i * 0.628 + t * 0.6
            r = 300 + 40 * math.sin(t * 3 + i)
            k = pulse(t, t_more + i * 0.05, 1.2)
            b.append(f'<circle cx="{cx + r * math.cos(a):.0f}" cy="{cy + 40 + r * 0.9 * math.sin(a):.0f}" r="{8 * k:.1f}" fill="{GOLD}"/>')
    b.append(g(txt(250, 1180, "expected", 44, "#ffffff", stroke="#2a2234", sw=8), opacity=prog(t, T_.s(8), T_.s(8) + 0.4)))
    b.append(g(txt(830, 1180, "felt", 44, GOLD, stroke="#2a2234", sw=8), opacity=prog(t, t_app, t_app + 0.4)))
    b.append(kinetic(t, t_more, 540, 300, "MORE THAN EXPECTED", 104, GOLD))
    b.append(g(txt(540, 410, "Liu, Rim, Min & Min (2023)", 34, "#cfc6bb", weight=800), opacity=0.9))
    return camera("".join(b), t, zoom=lerp(1.0, 1.08, prog(t, T_.s(8), T_.e(8))), cx=540, cy=800, shake=2 + 10 * pulse(t, t_more, 0.3), seed=10)


def s_drift(t: float) -> str:
    """9. Drifted contacts orbit far out; a message to one of them is the biggest surprise — and the biggest misjudgment."""
    T_ = tl()
    t_drift, t_surp, t_so, t_mis = T_.w(9, 5), T_.w(9, 10), T_.w(9, 11), T_.w(9, 24)
    cx, cy = 540, 820
    b = [backdrop("night", t), particles(t, 70, 21, (0, 0, W, H), "#c9d6ff", 3, 6, 0.6)]
    for r, op in ((230, 0.35), (430, 0.22)):
        b.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{r}" ry="{r * 0.92}" fill="none" stroke="#5b6b8c" stroke-width="3" stroke-dasharray="8 14" opacity="{op}"/>')
    rot = t * 0.18
    near = [Look("#d9a441", "#e0ac86", "#3a2a20", "bun"), Look("#5b6b8c", "#c68a5e", "#2b1d16", "short")]
    far = [Look("#8aa37b", "#f1c9a5", "#6b4a2b", "curly"), Look("#c9736b", "#8d5a3b", "#1c1410", "short"), MAYA]
    for i, p in enumerate(near):
        a = rot + i * math.pi
        b.append(actor(p, cx + 230 * math.cos(a), cy + 210 * math.sin(a) + 30, 0.42, smile=0.7, **idle(t, 10 + i)))
    drift = e_io(prog(t, t_drift - 0.2, t_drift + 1.0))
    hit = prog(t, t_surp - 0.35, t_surp + 0.1)
    for i, p in enumerate(far):
        a = -rot * 0.6 + i * 2.1 + 0.4 if i < 2 else 2.45 + 0.08 * math.sin(t * 0.7)  # Maya stays lower-left
        rr = 430 + (120 * drift if i == 2 else 0)
        x, y = cx + rr * math.cos(a), cy + rr * 0.92 * math.sin(a) + 30
        lit = hit if i == 2 else 0
        b.append(actor(p, x, y, 0.42 if i < 2 else 0.5, smile=lerp(0.2, 1, lit), happy_eyes=lit, mouth_open=0.5 * lit,
                       ghost=(lit < 0.5), opacity=lerp(0.45, 1, lit), **idle(t, 20 + i)))
        if i == 2:
            fx, fy = x, y - 40
            if t_surp - 0.9 < t < t_surp:
                mk = e_in(prog(t, t_surp - 0.9, t_surp - 0.1))
                b.append(f'<rect x="{lerp(cx, fx, mk) - 34:.0f}" y="{lerp(cy, fy, mk) - 22:.0f}" width="68" height="44" rx="20" fill="{ACCENT}"/>')
            burst = prog(t, t_surp - 0.1, t_surp + 0.9)
            if 0 < burst < 1:
                for j in range(14):
                    aj = j * 0.449
                    rj = 40 + 220 * e_out(burst)
                    b.append(f'<circle cx="{fx + rj * math.cos(aj):.0f}" cy="{fy + rj * math.sin(aj):.0f}" r="{10 * (1 - burst):.1f}" fill="{GOLD if j % 2 else ACCENT}"/>')
                b.append(f'<circle cx="{fx:.0f}" cy="{fy:.0f}" r="{220 * e_out(burst):.0f}" fill="url(#glow)" opacity="{1 - burst:.2f}"/>')
            if t > t_mis - 0.2:   # biggest gap: tiny dashed expectation, huge real feeling
                mk = e_out(prog(t, t_mis - 0.2, t_mis + 0.5))
                b.append(heart_path(fx, fy - 170, 1.6 * mk + 0.15 * math.sin(t * 7) * mk, fill=ACCENT, opacity=0.95))
                b.append(heart_path(fx, fy - 170, 0.6 * mk, fill="none", stroke="#fff", sw=6, dash="6 5"))
    # "you" at the center: Claire with her phone
    b.append(actor(CLAIRE, cx, cy + 40, 0.62, smile=lerp(0.0, 0.6, prog(t, t_surp, t_surp + 0.5)),
                   worry=0.7 * prog(t, t_so, t_so + 0.4) * (1 - prog(t, t_mis, t_mis + 0.6)), **idle(t, 2)))
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{150 + 10 * math.sin(t * 2)}" fill="url(#glow)" opacity="0.25"/>')
    b.append(kinetic(t, t_drift, 540, 1560, "DRIFTED AWAY", 90, "#9fb4ff", out_t=t_surp - 0.2, sw=12))
    b.append(kinetic(t, t_surp, 540, 330, "SURPRISE", 150, GOLD, out_t=t_so - 0.1))
    z = lerp(1.15, 1.0, e_out(prog(t, T_.s(9) - 0.3, T_.s(9) + 1.5))) + 0.06 * prog(t, t_mis, T_.e(9))
    return camera("".join(b), t, zoom=z, cx=540, cy=lerp(820, 640, prog(t, t_mis - 0.4, t_mis + 0.6)), rot=2 * wob(t, 4, 0.3), shake=2, seed=11)


def s_other_side(t: float) -> str:
    """10. From the other side: a long silence, then a message. Not 'weird' — 'You still matter to me.'"""
    T_ = tl()
    t_long, t_weird, t_it, t_still = T_.w(10, 9), T_.w(10, 16), T_.w(10, 17), T_.w(10, 21)
    t_msg = T_.w(10, 5)
    b = [backdrop("day", t)]
    warm = prog(t, t_still - 0.3, t_still + 0.8)
    b.append(g(backdrop("golden", t), opacity=warm))
    # the chat: years of silence scrolling past, then a message arrives
    scroll = e_io(prog(t, T_.s(10) + 0.2, t_msg + 0.6))
    chat = [f'<rect x="140" y="250" width="800" height="1250" rx="60" fill="{CREAM}" filter="url(#softshadow)"/>',
            f'<rect x="140" y="250" width="800" height="130" rx="60" fill="#ebe3d8"/><rect x="140" y="320" width="800" height="60" fill="#ebe3d8"/>',
            f'<circle cx="230" cy="320" r="38" fill="#c9736b"/>' + txt(230, 334, "C", 40, CREAM) + txt(290, 335, "Claire", 44, "#2a2420", anchor="start")]
    inner = []
    off = -scroll * 2600
    for i in range(14):
        yy = 1350 + off + i * 200
        if i < 3:
            inner.append(f'<rect x="{200 if i % 2 else 560}" y="{yy}" width="320" height="70" rx="35" fill="{"#e3dbd0" if i % 2 else ACCENT}" opacity="0.6"/>')
        else:
            inner.append(f'<circle cx="540" cy="{yy}" r="5" fill="#c9b9a6"/>')
    chat.append(f'<svg x="140" y="380" width="800" height="1080" viewBox="140 380 800 1080">{"".join(inner)}</svg>')
    mk = prog(t, t_msg - 0.1, t_msg + 0.3)
    if mk > 0:
        chat.append(g(f'<rect x="190" y="1080" width="620" height="200" rx="40" fill="#e3dbd0"/>'
                      + txt(230, 1160, "Our song just came on…", 44, "#2a2420", anchor="start")
                      + txt(230, 1225, "I thought of you.", 44, "#2a2420", anchor="start"),
                      f"translate(190 1280) scale({e_back(mk):.3f}) translate(-190 -1280)"))
    shake = 10 * pulse(t, t_msg, 0.35)
    b.append(g("".join(chat), f"translate({shake * math.sin(t * 90):.1f} 0)"))
    b.append(kinetic(t, t_long, 540, 200, "a long silence…", 70, "#8a7e74", font="Nunito", sw=0, stroke="none", out_t=t_weird - 0.1))
    # WEIRD? appears grey, then gets crossed out
    wk = prog(t, t_weird - 0.1, t_weird + 0.2)
    if wk > 0 and t < t_still:
        cross = e_out(prog(t, t_weird + 0.35, t_weird + 0.7))
        fade = 1 - prog(t, t_it + 0.2, t_it + 0.6)
        b.append(g(txt(540, 240, "WEIRD?", 160, "#7d7f8a", font="Anton", weight=400, stroke="#e9dfd2", sw=8)
                   + f'<line x1="300" y1="190" x2="{300 + 480 * cross:.0f}" y2="{190 - 30 * cross:.0f}" stroke="{ACCENT}" stroke-width="22" stroke-linecap="round"/>',
                   opacity=wk * fade))
    if warm > 0:
        b.append(g(f'<rect x="90" y="300" width="900" height="420" rx="50" fill="#fff6e6" filter="url(#softshadow)"/>'
                   + txt(540, 470, "You still", 120, ACCENT, font="Anton", weight=400)
                   + txt(540, 620, "matter to me.", 120, ACCENT, font="Anton", weight=400),
                   f"translate(540 510) scale({e_spring(warm):.3f}) translate(-540 -510)", opacity=min(1, warm * 2)))
        for i in range(8):
            a = i * 0.785 + t * 0.4
            b.append(heart_path(540 + 470 * math.cos(a), 520 + 330 * math.sin(a), 0.35 * warm, fill=GOLD, opacity=0.8 * warm))
    b.append(particles(t, 30, 31, (0, 0, W, H), "#ffb36b", 5, 25, 0.5 * warm))
    flip = prog(t, T_.s(10) - 0.35, T_.s(10) + 0.05)   # card-flip in: "from the other side"
    sx = max(0.02, abs(math.cos(math.pi * (1 - flip) / 2)))
    return g(camera("".join(b), t, zoom=lerp(1.0, 1.06, prog(t, t_still, T_.e(10))), cx=540, cy=800, shake=2, seed=12),
             f"translate(540 0) scale({sx:.3f} 1) translate(-540 0)")


def s_send(t: float) -> str:
    """11. Parking lot, evening: the same thumb, the same button — this time she presses send."""
    T_ = tl()
    t_send = T_.w(11, 2)
    sent = prog(t, t_send, t_send + 0.45)
    b = [backdrop("dusk", t),
         f'<circle cx="820" cy="640" r="120" fill="#ffd9a0" opacity="0.7"/>',
         f'<rect y="1250" width="{W}" height="670" fill="#3b2f6b"/><rect y="1250" width="{W}" height="10" fill="#ffb36b" opacity="0.5"/>']
    for i in range(4):   # parked cars, parallax
        x = (i * 360 - t * 30) % 1500 - 200
        b.append(f'<rect x="{x}" y="1130" width="300" height="130" rx="40" fill="#5b6b8c" opacity="0.8"/><circle cx="{x + 70}" cy="1260" r="34" fill="#1d222c"/><circle cx="{x + 230}" cy="1260" r="34" fill="#1d222c"/>')
    draft = FINAL_MSG if sent < 0.3 else ""
    bub = [("in", "Happy birthday!! Miss you", 1.0)] + ([("out", FINAL_MSG, e_out(prog(t, t_send + 0.1, t_send + 0.45)))] if sent > 0 else [])
    approach = e_io(prog(t, T_.s(11) - 0.2, t_send))
    tx, ty = lerp(420, 536, approach), lerp(1050, 780, approach)
    press = pulse(t, t_send - 0.05, 0.25)
    dx, dy = thumb_trem(t, 7 * (1 - approach))
    b.append(phone_ui(540, 1130, 1.08, "Maya", bub, draft=draft, cursor=not sent, send=1.0 if sent < 0.5 else 0.2,
                      sent_flash=pulse(t, t_send, 0.4), thumb=(tx + dx, ty + dy + 10 * press, press), skin=CLAIRE.skin, sleeve=CLAIRE.shirt))
    # flash ring on send
    rk = prog(t, t_send, t_send + 0.6)
    if 0 < rk < 1:
        b.append(f'<circle cx="{540 + 230 * 1.08:.0f}" cy="{1130 + 183 * 1.08:.0f}" r="{60 + 500 * e_out(rk):.0f}" fill="none" stroke="{GOLD}" stroke-width="{14 * (1 - rk):.1f}"/>')
    return camera("".join(b), t, zoom=lerp(1.12, 1.0, e_out(prog(t, T_.s(11) - 0.3, t_send))) + 0.05 * pulse(t, t_send, 0.3),
                  cx=620, cy=1150, shake=3, seed=13)


def s_reply(t: float) -> str:
    """12. 'Four minutes later, her phone buzzes.' Time-lapse sky, buzz, Maya's reply, Claire lights up."""
    T_ = tl()
    t_buzz = T_.w(12, 4)
    lapse = prog(t, T_.s(12) - 0.3, t_buzz)
    b = [backdrop("dusk", t), g(backdrop("sunrise", t), opacity=0.0),
         f'<circle cx="{820 - 200 * lapse:.0f}" cy="{560 + 300 * lapse:.0f}" r="110" fill="#ffd9a0" opacity="{0.7 * (1 - 0.5 * lapse):.2f}"/>',
         f'<rect y="1350" width="{W}" height="570" fill="#3b2f6b"/><rect y="1350" width="{W}" height="10" fill="#ffb36b" opacity="0.5"/>']
    # a clock ring sweeping four minutes
    if lapse < 1:
        b.append(g(f'<circle cx="540" cy="380" r="110" fill="none" stroke="#ffffff" stroke-opacity="0.25" stroke-width="16"/>'
                   f'<circle cx="540" cy="380" r="110" fill="none" stroke="{GOLD}" stroke-width="16" stroke-dasharray="{691 * lapse:.0f} 691" transform="rotate(-90 540 380)"/>'
                   + txt(540, 405, f"+{int(4 * lapse)} min", 64, "#fff"), opacity=1 - prog(t, t_buzz, t_buzz + 0.3)))
    buzz = prog(t, t_buzz - 0.05, t_buzz + 0.9)
    joy = prog(t, t_buzz + 0.3, t_buzz + 1.0)
    vib = 12 * math.sin(t * 95) * (1 if 0 < buzz < 0.8 else 0)
    cs = 1.75
    b.append(backlight(540, 1350, cs, "sunrise", 0.4 + 0.6 * joy))
    b.append(actor(CLAIRE, 540, 1350, cs, smile=lerp(0.2, 1, joy), mouth_open=0.7 * joy, happy_eyes=joy, gaze=(0, 1 - joy * 1.6),
                   blink_k=blink(t, 2), breath=math.sin(t * 2), tilt=6 * joy + wob(t, 2) * 2))
    b.append(g(phone_in_hands(CLAIRE, 540, 1350, cs, lit=1), f"translate({vib:.1f} 0)"))
    if 0 < buzz < 0.85:
        for side in (-1, 1):
            for k in range(2):
                x0 = 540 + side * (95 + k * 30)
                b.append(f'<path d="M{x0},{1560} q{side * 14},20 0,40 q{-side * 14},20 0,40" stroke="#ffffff" stroke-width="7" fill="none" opacity="{0.8 - 0.3 * k}"/>')
    # reply bubbles pop in
    for i, (s, dt) in enumerate((("Claire! Oh my gosh.", 0.15), ("I miss you too.", 0.7), ("Call me this weekend?", 1.2))):
        k = prog(t, t_buzz + dt, t_buzz + dt + 0.3)
        if k > 0:
            w = text_w(s, 52) + 70
            y = 300 + i * 150
            b.append(g(f'<rect x="{150}" y="{y}" width="{w:.0f}" height="110" rx="55" fill="#ffffff" filter="url(#softshadow)"/>'
                       + txt(185, y + 72, s, 52, "#2a2420", anchor="start"),
                       f"translate(150 {y + 110}) scale({e_back(k):.3f}) translate(-150 {-(y + 110)})"))
    if joy > 0:
        b.append(particles(t, 26, 40, (100, 900, 880, 700), GOLD, 7, 60, 0.8 * joy))
    return camera("".join(b), t, zoom=lerp(1.0, 1.1, prog(t, t_buzz, T_.e(12) + 0.6)), cx=540, cy=1000,
                  shake=2 + 8 * pulse(t, t_buzz, 0.5), seed=14)


def s_end(t: float) -> str:
    """13. 'To you... interrupting. To them... being remembered.' A warm thread connects the two of them."""
    T_ = tl()
    t_you, t_int, t_them, t_rem = T_.w(13, 0), T_.w(13, 6), T_.w(13, 7), T_.w(13, 13)
    them = e_io(prog(t, t_them - 0.3, t_them + 0.5))
    rem = prog(t, t_rem - 0.1, t_rem + 0.6)
    b = [backdrop("dusk", t), g(backdrop("golden", t), opacity=them)]
    # Claire (top), Maya (bottom), the message as a small spark between them
    b.append(actor(CLAIRE, 540, 640, 1.15, smile=lerp(0.1, 0.8, them), worry=0.6 * (1 - them), gaze=(0, 1), **idle(t, 2)))
    b.append(phone_in_hands(CLAIRE, 540, 640, 1.15, lit=1))
    b.append(actor(MAYA, 540, 1360, 1.15, smile=lerp(0.3, 1.0, them), mouth_open=0.4 * rem, happy_eyes=rem, gaze=(0, -1), **idle(t, 5)))
    b.append(phone_in_hands(MAYA, 540, 1360, 1.15, lit=1))
    # thread of light from phone to phone
    y0, y1 = 640 + 150 * 1.15, 1360 + 150 * 1.15 - 70
    k = e_io(prog(t, t_you - 0.2, t_them + 0.6))
    ym = lerp(y0, y1, k)
    b.append(f'<path d="M540,{y0:.0f} C{540 + 160 * math.sin(t)},{lerp(y0, y1, 0.33):.0f} {540 - 160 * math.sin(t)},{lerp(y0, y1, 0.66):.0f} 540,{y1:.0f}" '
             f'stroke="{GOLD}" stroke-width="{4 + 6 * them:.1f}" fill="none" stroke-dasharray="{(y1 - y0) * 1.3 * k:.0f} 4000" opacity="0.9"/>')
    b.append(f'<circle cx="540" cy="{ym:.0f}" r="{18 + 30 * them:.0f}" fill="url(#glow)"/><circle cx="540" cy="{ym:.0f}" r="10" fill="#fff"/>')
    if them > 0:
        b.append(f'<circle cx="540" cy="{y1:.0f}" r="{260 * them + 20 * math.sin(t * 3):.0f}" fill="url(#glow)" opacity="{0.6 * them:.2f}"/>')
    b.append(kinetic(t, t_int, 540, 260, "INTERRUPTING", 110, "#9aa0ad", out_t=t_them - 0.15))
    b.append(kinetic(t, t_rem, 540, 230, "BEING", 120, LIGHT))
    b.append(kinetic(t, t_rem + 0.15, 540, 370, "REMEMBERED.", 140, GOLD))
    b.append(particles(t, 40, 50, (0, 0, W, H), "#ffd9a8", 6, 20, 0.6 * them))
    return camera("".join(b), t, zoom=lerp(1.0, 1.1, prog(t, T_.s(13), T_.duration)), cx=540, cy=1000, shake=2, seed=15)


# scene table: function, caption y, transition into the scene, grade warmth, light leak
SCENES = [
    (s_hook, 250, "cut", -0.5, 0.0),
    (s_aisle_type, 250, "zoomout", 0.4, 0.4),
    (s_delete, 250, "cut", -0.7, 0.0),
    (s_cant_see, 1290, "flash", 0.0, 0.0),
    (s_maya, 1440, "whip", 0.5, 0.5),
    (s_close, 1440, "cut", -0.5, 0.0),
    (s_split, None, "zoom", 0.0, 0.0),
    (s_tested, 1470, "flash", 0.4, 0.3),
    (s_hearts, 1300, "whip", 0.3, 0.0),
    (s_drift, 1440, "zoom", -0.3, 0.0),
    (s_other_side, 1440, "flip", 0.6, 0.6),
    (s_send, 250, "whip", 0.6, 0.4),
    (s_reply, 1010, "cut", 0.8, 0.6),
    (s_end, 1010, "fade", 0.8, 0.7),
]
TRANS = {"cut": 0.0, "flash": 0.22, "whip": 0.28, "zoom": 0.3, "zoomout": 0.0, "flip": 0.0, "fade": 0.4}


def starts() -> list[float]:
    T_ = tl()
    return [0.0] + [T_.s(i) - 0.15 for i in range(1, len(SCENES))]


def frame(t: float) -> str:
    T_ = tl()
    st = starts()
    i = max(k for k, s in enumerate(st) if s <= t)
    fn, cap_y, trans, warm, leak = SCENES[i]
    body = fn(t)
    d = TRANS[trans]
    if i > 0 and d and t < st[i] + d:
        k = (t - st[i]) / d
        prev = SCENES[i - 1][0](t)
        if trans == "whip":
            e = e_io(k)
            body = (g(prev, f"translate({-W * e:.0f} 0)", extra=' filter="url(#whipblur)"')
                    + g(body, f"translate({W * (1 - e):.0f} 0)", extra=' filter="url(#whipblur)"' if k < 0.85 else ""))
        elif trans == "zoom":
            e = e_io(k)
            body = (g(prev, f"translate(540 960) scale({1 + 1.5 * e:.3f}) translate(-540 -960)", opacity=1 - e)
                    + g(body, f"translate(540 960) scale({0.7 + 0.3 * e:.3f}) translate(-540 -960)", opacity=e))
        elif trans == "flash":
            body = body + f'<rect width="{W}" height="{H}" fill="#fff8ec" opacity="{1 - k:.2f}"/>'
        elif trans == "fade":
            body = prev + g(body, opacity=e_io(k))
    out = [body, grade(t, warm, 1.0, leak)]
    if cap_y:
        out.append(captions(t, T_.groups, KEYWORDS, y=cap_y))
    # gentle fade-in of the first frames is avoided on purpose (hook from frame 1); fade out at the very end
    fo = prog(t, T_.duration - 0.5, T_.duration)
    if fo > 0:
        out.append(f'<rect width="{W}" height="{H}" fill="#000" opacity="{fo:.2f}"/>')
    return doc("".join(out))


# ======================================================================== sound design
def sound_events() -> list[tuple[float, str, float]]:
    T_ = tl()
    ev: list[tuple[float, str, float]] = [(0.0, "heartbeat", 0.9), (1.2, "heartbeat", 0.7), (T_.w(0, 6), "heartbeat", 1.0)]
    for x in type_schedule(1, 7, MESSAGE):
        ev.append((x, "tap", 0.8))
    d0, d1 = T_.w(2, 2), T_.e(2) + 0.1
    prev = -1
    for kk in range(len(MESSAGE)):
        # times at which each delete happens (inverse of the deletion curve)
        for step in range(400):
            tt = d0 + (d1 - d0) * step / 400
            n = int(len(MESSAGE) * (e_in(prog(tt, d0, d1)) * 0.7 + prog(tt, d0, d1) * 0.3))
            if n > kk:
                if tt - prev > 0.05:
                    ev.append((tt, "back", 0.7))
                    prev = tt
                break
    st = starts()
    ev += [(st[3], "whoosh", 1.0), (st[3] + 0.5, "riser", 0.6), (st[4], "whoosh", 1.0), (T_.w(5, 1), "off", 1.2),
           (st[6], "whoosh", 0.8), (T_.w(6, 2), "pop", 0.8), (T_.w(6, 4), "heartbeat", 0.8),
           (st[7], "hit", 0.9), (T_.w(7, 5), "hit", 1.0), (st[8], "whoosh", 0.8), (T_.w(8, 5), "sparkle", 1.0),
           (st[9], "whoosh", 0.7), (T_.w(9, 10) - 0.05, "sparkle", 1.0), (T_.w(9, 10), "pop", 0.8), (T_.w(9, 24), "hit", 0.8),
           (st[10], "whoosh", 0.8), (T_.w(10, 5), "buzz", 0.6), (T_.w(10, 16) + 0.35, "pop", 0.6), (T_.w(10, 21), "sparkle", 1.0),
           (st[11], "whoosh", 0.7), (T_.w(11, 2), "send", 1.0), (T_.w(12, 4), "buzz", 1.0), (T_.w(12, 4) + 0.2, "pop", 0.6),
           (T_.w(12, 4) + 0.75, "pop", 0.6), (T_.w(12, 4) + 1.25, "pop", 0.6), (T_.w(13, 13), "sparkle", 1.0)]
    return ev


def build_audio(out_wav: Path) -> Path:
    T_ = tl()
    narr = read_wav(DST / "audio" / "narration.wav")
    st = starts()
    music = music_bed(T_.duration, [(0, "silent"), (st[1], "quiet"), (st[4], "tense"), (st[7], "lift"),
                                    (st[10], "warm"), (st[13], "end")])
    return write_wav(out_wav, mix(narr, music, sound_events(), music_gain=0.55, duck=0.4))


# ======================================================================== main
def build_project_audio() -> None:
    new_short_project(SRC, DST, VID, TITLE + " (Short)")
    texts = build_excerpt_audio(SRC, DST, CLIPS, TITLE, gap=GAP, end_pad=END_PAD)
    atomic_write_text(DST / "scripts" / "script_v001.md", SCRIPT.format(title=TITLE, **{f"p{i}": t for i, t in enumerate(texts)}))


def sheet_times() -> list[float]:
    T_ = tl()
    st = starts() + [T_.duration]
    out = []
    for i in range(len(SCENES)):
        out += [st[i] + (st[i + 1] - st[i]) * f for f in (0.3, 0.85)]
    return out


def scene_cuts() -> list[tuple[float, str]]:
    """(start, cache key) per scene. A scene's pixels depend on its own code, the previous scene's code
    (transition), the frame compositor, timings and the narration timing data."""
    import inspect
    st = starts()
    common = (inspect.getsource(frame), repr(TRANS), sorted(KEYWORDS), (DST / "audio" / "manifest.json").read_bytes(), END_PAD)
    shared = Path(__file__).read_text(encoding="utf-8").split("# ======================================================================== scenes")[0]
    cuts = []
    for i, row in enumerate(SCENES):
        prev = inspect.getsource(SCENES[i - 1][0]) if i else ""
        cuts.append((st[i], scene_key(shared, common, inspect.getsource(row[0]), repr(row[1:]), prev, st[i:i + 2])))
    return cuts


def next_version(ex: Path) -> Path:
    """The final export path; once a FINAL approval exists, renders go to a new versioned file."""
    approved = (read_json(DST / "approvals.json", {}) or {}).get("approvals", {}).get("FINAL")
    base = ex / f"{VID}_final_9x16.mp4"
    if not approved:
        return base
    k = 2
    while (ex / f"{VID}_v{k}_9x16.mp4").exists():
        k += 1
    return ex / f"{VID}_v{k}_9x16.mp4"


def finalize() -> dict:
    """Subtitles (SRT/VTT for upload), metadata, asset registry, final QC (pipeline gates unchanged)."""
    from modules.common import now_iso, write_json
    from modules.final_quality_control import run_final_qc
    from modules.llm import extract_json
    from modules.script_format import load_script
    from modules.subtitle_generator import Word as SWord, build_cues, write_subtitles
    from modules.youtube_metadata import write_metadata
    from workflow.production_pipeline import Project
    p = Project(VID)
    m = read_json(DST / "audio" / "manifest.json")
    cues = build_cues([SWord(**w) for w in m["words"]])
    write_subtitles(cues, DST / "subtitles")
    (DST / "metadata").mkdir(exist_ok=True)
    write_metadata(extract_json((DST / "responses" / "metadata.json").read_text(encoding="utf-8")), m,
                   load_script(p.approved_script()), DST / "metadata")
    lic = "Original work of The Human Side, generated in code; no third-party material."
    st = starts() + [m["duration"]]
    assets = [{"id": f"motion_{i:02d}_{fn.__name__}", "file": "stories/reach_out_short.py", "scene": i,
               "source": f"animated scene {fn.__name__} (modules/motion_short.py, illustration-kit characters)",
               "license": "Original animated illustration drawn for The Human Side; no third-party material.",
               "duration": round(st[i + 1] - st[i], 3), "aspect_ratio": "9:16", "created_at": now_iso()}
              for i, (fn, *_r) in enumerate(SCENES)]
    assets += [{"id": "music_bed", "file": "modules/motion_short.py#music_bed", "source": "procedurally generated piano/pad bed",
                "license": lic, "created_at": now_iso()},
               {"id": "sound_effects", "file": "modules/motion_short.py#sfx", "source": "synthesized sound effects",
                "license": lic, "created_at": now_iso()},
               {"id": "fonts", "file": "assets/fonts", "source": "Nunito, Anton", "license": "OFL (SIL Open Font License)", "created_at": now_iso()}]
    write_json(DST / "visuals" / "assets.json", assets)
    write_json(DST / "thumbnails" / "thumbnail_report.json", {"text": "n/a (Short: frame chosen in the app)", "issues": [], "passed": True})
    rep = run_final_qc(DST, DST / "exports" / f"{VID}_final_9x16.mp4", "9:16", final=True)
    p.checkpoint("FINAL_QC", rep["result"], video=str(DST / "exports" / f"{VID}_final_9x16.mp4"))
    return rep


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
    if cmd in ("audio", "all"):
        build_project_audio()
    if cmd in ("sheet", "all"):
        (DST / "visuals").mkdir(parents=True, exist_ok=True)
        print(still(frame, sheet_times(), DST / "visuals" / "contact_sheet.png", cols=7, scale=0.2))
    if cmd in ("finalize", "all"):
        r = finalize()
        print("Final QC:", r["result"], [i for i in r["issues"] if i["severity"] != "minor"])
    if cmd in ("frame",):
        tt = [float(x) for x in sys.argv[2:]]
        print(still(frame, tt, DST / "visuals" / "frames.png", cols=min(4, len(tt)), scale=0.4))
    if cmd in ("render", "all"):
        import subprocess
        ex = DST / "exports"
        ex.mkdir(parents=True, exist_ok=True)
        dur = tl().duration
        silent, stats = render_scenes(frame, scene_cuts(), dur, ex / "_silent_9x16.mp4", ex / "_cache_9x16", workers=3)
        print("scenes:", stats)
        mixed = build_audio(ex / "_mix.wav")
        final = master(silent, mixed, next_version(ex))   # never overwrites an approved export
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(final), "-vf", "scale=720:1280", "-c:v", "libx264", "-crf", "24",
                        "-preset", "medium", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart",
                        str(final.with_name(final.stem.replace("_9x16", "") + "_preview_720p.mp4"))], check=True)
        print(final)
