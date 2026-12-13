"""Animated 9:16 Shorts: motion graphics drawn frame by frame as SVG, rendered in headless Chromium.

Not a slideshow: every frame is computed from the time ``t`` (seconds), so characters blink, breathe,
turn their heads and change expression, phones get typed on key by key, the camera drifts and pushes,
and scenes change with motion transitions synced to the narration's word timings.

Pieces:
- easing / timing helpers (``prog``, ``e_out`` ...), smooth pseudo-random motion (``wob``)
- ``actor``: the illustration-kit characters (same shapes and colors) with animatable face and head
- ``phone_ui``: a chat screen with keyboard, typed draft, send button and thumb
- ``captions``: word-synced burned-in captions with keyword highlights, inside the Shorts safe zone
- ``render_video``: streams frames to modules/motion_render.js (Chromium -> PNG -> ffmpeg)
- audio: original procedurally generated music bed and sound effects, mixed under the narration in numpy

All visuals, music and sound effects are generated here: original work, no third-party material.
"""
from __future__ import annotations

import json
import math
import multiprocessing as mp
import subprocess
import tempfile
import wave
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import numpy as np

from modules.illustration_kit import DEFS, FONTS, _esc, _wrap

W, H, FPS = 1080, 1920, 30          # current canvas; switch with set_canvas("16:9") for long videos
CANVAS = {"9:16": (1080, 1920), "16:9": (1920, 1080)}


def set_canvas(aspect: str) -> tuple[int, int]:
    """Choose the frame size for everything drawn and rendered after this call (module-wide).
    Story files should read ``motion_short.W/H`` at call time (or import after set_canvas)."""
    global W, H
    W, H = CANVAS[aspect]
    return W, H

INK = "#14161A"
CREAM = "#f6f1ea"
LIGHT = "#f2e6d8"
ACCENT = "#E0552B"      # channel accent (thumbnails)
GOLD = "#FFC46B"
NIGHT = "#1b2130"

# ======================================================================== timing & easing
def clamp(x: float, a: float = 0.0, b: float = 1.0) -> float:
    return a if x < a else b if x > b else x


def prog(t: float, a: float, b: float) -> float:
    """0 before a, 1 after b, linear between."""
    return clamp((t - a) / (b - a)) if b > a else float(t >= a)


def lerp(a: float, b: float, k: float) -> float:
    return a + (b - a) * k


def e_out(k: float) -> float:
    return 1 - (1 - clamp(k)) ** 3


def e_in(k: float) -> float:
    return clamp(k) ** 3


def e_io(k: float) -> float:
    k = clamp(k)
    return 4 * k ** 3 if k < 0.5 else 1 - (-2 * k + 2) ** 3 / 2


def e_back(k: float, s: float = 1.9) -> float:
    k = clamp(k)
    return 1 + (s + 1) * (k - 1) ** 3 + s * (k - 1) ** 2


def e_spring(k: float) -> float:
    """Overshoot and settle (for pops)."""
    k = clamp(k)
    return 1 - math.exp(-6 * k) * math.cos(10 * k) if k < 1 else 1.0


def wob(t: float, seed: float = 0.0, speed: float = 1.0) -> float:
    """Smooth deterministic noise in about [-1, 1] (handheld camera, idle motion)."""
    t = t * speed
    return (math.sin(t * 1.13 + seed * 7.1) * 0.5 + math.sin(t * 2.37 + seed * 3.3) * 0.3
            + math.sin(t * 0.61 + seed * 1.7) * 0.2)


def blink(t: float, seed: float = 0.0) -> float:
    """0 = open, 1 = closed. Natural blinks every 2.6-4.2 s, ~0.16 s long."""
    period = 2.6 + (seed * 0.731 % 1.0) * 1.6
    ph = (t + seed * 1.37) % period
    return clamp(1 - abs(ph - 0.08) / 0.08) if ph < 0.16 else 0.0


def pulse(t: float, a: float, d: float = 0.35) -> float:
    """A 0→1→0 bump starting at a (for flashes and punches)."""
    k = (t - a) / d
    return math.sin(math.pi * k) if 0 <= k <= 1 else 0.0


def rng_points(n: int, seed: int) -> np.ndarray:
    return np.random.default_rng(seed).random((n, 4))


# ======================================================================== svg helpers
def g(body: str, tf: str = "", opacity: float = 1.0, extra: str = "") -> str:
    a = f' transform="{tf}"' if tf else ""
    o = f' opacity="{opacity:.3f}"' if opacity < 0.999 else ""
    return f"<g{a}{o}{extra}>{body}</g>" if opacity > 0.001 else ""


def txt(x: float, y: float, s: str, size: float = 60, col: str = LIGHT, weight: int = 900, anchor: str = "middle",
        font: str = "Nunito", stroke: str | None = None, sw: float = 0, opacity: float = 1.0, ls: float = 0) -> str:
    st = f' stroke="{stroke}" stroke-width="{sw}" paint-order="stroke" stroke-linejoin="round"' if stroke else ""
    l = f' letter-spacing="{ls}"' if ls else ""
    o = f' opacity="{opacity:.3f}"' if opacity < 0.999 else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-family="{font}" font-weight="{weight}" '
            f'font-size="{size:.1f}" fill="{col}"{st}{l}{o}>{_esc(s)}</text>')


def text_w(s: str, size: float, font: str = "Nunito") -> float:
    """Approximate rendered width (Nunito 900 / Anton) for layout."""
    k = 0.56 if font == "Nunito" else 0.46
    wide = sum(1 for c in s if c in "MW@mw") * 0.25
    narrow = sum(1 for c in s if c in "il.,'!:;|I ") * -0.28
    return (len(s) + wide + narrow) * size * k


MOTION_DEFS = """<defs>
<radialGradient id="vignette" cx="0.5" cy="0.48" r="0.75"><stop offset="0.55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.55"/></radialGradient>
<radialGradient id="warmleak" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#ffb36b" stop-opacity="0.55"/><stop offset="1" stop-color="#ffb36b" stop-opacity="0"/></radialGradient>
<radialGradient id="screenlight" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#cfe3ff" stop-opacity="0.55"/><stop offset="1" stop-color="#cfe3ff" stop-opacity="0"/></radialGradient>
<radialGradient id="dark_edge" cx="0.5" cy="0.5" r="0.5"><stop offset="0.35" stop-color="#0b0e16" stop-opacity="0"/><stop offset="1" stop-color="#0b0e16" stop-opacity="0.95"/></radialGradient>
<linearGradient id="cap_shade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset="0.5" stop-color="#000" stop-opacity="0.28"/><stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient>
<filter id="softshadow" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="10" stdDeviation="14" flood-color="#000" flood-opacity="0.35"/></filter>
<filter id="blur6"><feGaussianBlur stdDeviation="6"/></filter>
<filter id="blur14"><feGaussianBlur stdDeviation="14"/></filter>
<filter id="whipblur" x="-10%" y="0" width="120%" height="100%"><feGaussianBlur stdDeviation="40 0"/></filter>
</defs>"""


def doc(body: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
            f'style="display:block">{DEFS}{MOTION_DEFS}{body}</svg>').replace("\n", "")


def camera(body: str, t: float, zoom: float = 1.0, cx: float = W / 2, cy: float = H / 2, rot: float = 0.0,
           dx: float = 0.0, dy: float = 0.0, shake: float = 0.0, seed: float = 0.0) -> str:
    """Virtual camera: zoom around (cx, cy), pan, roll, and handheld drift (shake in px)."""
    sx, sy = wob(t, seed, 1.3) * shake, wob(t, seed + 5, 1.1) * shake
    if zoom >= 1.0:  # keep the frame filled: never show past the scene's edges (shake margin included)
        zoom *= 1 + 2.2 * shake / W
        hw, hh = W / 2 / zoom, H / 2 / zoom
        cx, cy = clamp(cx, hw, W - hw), clamp(cy, hh, H - hh)
    r = rot + wob(t, seed + 9, 0.7) * shake * 0.03
    tf = (f"translate({W / 2 + dx + sx:.2f} {H / 2 + dy + sy:.2f}) rotate({r:.3f}) scale({zoom:.4f}) "
          f"translate({-cx:.2f} {-cy:.2f})")
    return g(body, tf)


def grade(t: float, warmth: float = 0.0, vignette: float = 1.0, leak: float = 0.0) -> str:
    """Cinematic finishing layer: warm/cool tint, vignette, drifting light leak."""
    out = []
    if warmth > 0:
        out.append(f'<rect width="{W}" height="{H}" fill="#ff9a4d" opacity="{0.10 * warmth:.3f}" style="mix-blend-mode:soft-light"/>')
    elif warmth < 0:
        out.append(f'<rect width="{W}" height="{H}" fill="#4d6bff" opacity="{-0.12 * warmth:.3f}" style="mix-blend-mode:soft-light"/>')
    if leak > 0:
        lx, ly = W * (0.2 + 0.25 * wob(t, 3, 0.4)), H * (0.25 + 0.1 * wob(t, 7, 0.3))
        out.append(f'<ellipse cx="{lx:.0f}" cy="{ly:.0f}" rx="700" ry="900" fill="url(#warmleak)" opacity="{0.6 * leak:.3f}" '
                   f'style="mix-blend-mode:screen"/>')
    if vignette > 0:
        out.append(f'<rect width="{W}" height="{H}" fill="url(#vignette)" opacity="{vignette:.3f}"/>')
    return "".join(out)


# ======================================================================== color system
# Named moods: every scene picks one, so palettes follow the emotion of the moment. Rich, saturated, warm by
# default; "night" and "teal" are for short tense beats and always carry a vivid warm accent.
MOODS = {
    "golden":  dict(top="#ff8f5a", bottom="#ffd27e", glow="#fff1c4", accent="#E0552B", shadow="#9c3b2c", blob="#ff6f61"),
    "sunrise": dict(top="#ff6f7d", bottom="#ffc46b", glow="#fff3c4", accent="#E0552B", shadow="#93334a", blob="#ffa04d"),
    "day":     dict(top="#5fb8ea", bottom="#ffe0a8", glow="#fff8dc", accent="#E0552B", shadow="#3d6a91", blob="#9be3c8"),
    "dusk":    dict(top="#2d2a78", bottom="#e0627e", glow="#ffb36b", accent="#FFC46B", shadow="#1d1840", blob="#ff8a5c"),
    "plum":    dict(top="#3a1a63", bottom="#a3376f", glow="#ffb36b", accent="#FFC46B", shadow="#1c0b2e", blob="#ff6f91"),
    "night":   dict(top="#0d1847", bottom="#3b2a86", glow="#7fb2ff", accent="#FF7A45", shadow="#060a22", blob="#5a4bd6"),
    "teal":    dict(top="#0b4157", bottom="#1d8a86", glow="#a6f2e2", accent="#FF7A45", shadow="#05232f", blob="#35c3b0"),
    "paper":   dict(top="#fff3df", bottom="#ffd9b0", glow="#ffffff", accent="#E0552B", shadow="#c98a5a", blob="#ffb48a"),
}
# Final channel look, applied when each scene is encoded (ffmpeg, free): a little more color and contrast,
# cool shadows, warm highlights; skin tones stay natural (small amounts).
CHANNEL_LOOK = ("eq=saturation=1.10:contrast=1.05:gamma=0.98,"
                "colorbalance=rs=-0.03:gs=0.0:bs=0.05:rh=0.04:gh=0.01:bh=-0.03")


def backdrop(mood: str, t: float, blobs: int = 3, w: float | None = None, h: float | None = None) -> str:
    """Animated gradient backdrop: a rich two-color gradient plus soft color fields drifting slowly
    (living light instead of a flat fill)."""
    m = MOODS[mood]
    w, h = w or W, h or H
    gid = f"bd_{mood}"
    out = [f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0.25" y2="1"><stop offset="0" stop-color="{m["top"]}"/>'
           f'<stop offset="1" stop-color="{m["bottom"]}"/></linearGradient>'
           f'<radialGradient id="{gid}_b"><stop offset="0" stop-color="{m["blob"]}" stop-opacity="0.55"/><stop offset="1" stop-color="{m["blob"]}" stop-opacity="0"/></radialGradient>'
           f'<radialGradient id="{gid}_g"><stop offset="0" stop-color="{m["glow"]}" stop-opacity="0.6"/><stop offset="1" stop-color="{m["glow"]}" stop-opacity="0"/></radialGradient></defs>',
           f'<rect width="{w}" height="{h}" fill="url(#{gid})"/>']
    for i in range(blobs):
        bx = w * (0.2 + 0.6 * (0.5 + 0.5 * math.sin(t * 0.13 + i * 2.1)))
        by = h * (0.15 + 0.7 * (0.5 + 0.5 * math.sin(t * 0.09 + i * 1.3 + 1)))
        r = max(w, h) * (0.35 + 0.1 * i)
        out.append(f'<circle cx="{bx:.0f}" cy="{by:.0f}" r="{r:.0f}" fill="url(#{gid}_{"b" if i % 2 == 0 else "g"})"/>')
    return "".join(out)


def backlight(x: float, y: float, s: float, mood: str, k: float = 1.0) -> str:
    """Soft colored light behind a character's head and shoulders (separates them from the background)."""
    m = MOODS[mood]
    return (f'<ellipse cx="{x:.1f}" cy="{y - 60 * s:.1f}" rx="{260 * s:.1f}" ry="{240 * s:.1f}" fill="url(#bd_{mood}_g)" '
            f'opacity="{0.9 * k:.2f}"/>' if k > 0 else "") + (
            f'<ellipse cx="{x:.1f}" cy="{y + 335 * s:.1f}" rx="{170 * s:.1f}" ry="{26 * s:.1f}" fill="{m["shadow"]}" opacity="{0.35 * k:.2f}"/>'
            if k > 0 else "")


def mood_overlay(mood: str, k: float) -> str:
    """Cross-fade the whole frame toward another mood's light (emotional color shifts inside a scene)."""
    if k <= 0:
        return ""
    m = MOODS[mood]
    return (f'<rect width="{W}" height="{H}" fill="{m["bottom"]}" opacity="{0.35 * k:.2f}" style="mix-blend-mode:soft-light"/>'
            f'<rect width="{W}" height="{H}" fill="{m["glow"]}" opacity="{0.12 * k:.2f}" style="mix-blend-mode:screen"/>')


def color_stats(video: Path, every_s: float = 2.0) -> list[dict]:
    """Sample frames of a rendered video: mean saturation and brightness (0..1) per sample, for QC."""
    import tempfile as _tf
    from PIL import Image
    with _tf.TemporaryDirectory() as td:
        subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vf", f"fps=1/{every_s},scale=270:-2", f"{td}/f%04d.png"], check=True)
        out = []
        for i, f in enumerate(sorted(Path(td).glob("f*.png"))):
            a = np.asarray(Image.open(f).convert("HSV"), dtype=np.float32).reshape(-1, 3) / 255
            out.append({"t": round(i * every_s, 1), "sat": round(float(a[:, 1].mean()), 3), "val": round(float(a[:, 2].mean()), 3)})
    return out


# ======================================================================== characters
@dataclass
class Look:
    shirt: str
    skin: str
    hair: str
    hair_style: str      # short | long | bun | curly


def actor(p: Look, x: float, y: float, s: float, *, smile: float = 0.5, mouth_open: float = 0.0, blink_k: float = 0.0,
          gaze: tuple[float, float] = (0, 0), tilt: float = 0.0, nod: float = 0.0, worry: float = 0.0,
          happy_eyes: float = 0.0, breath: float = 0.0, opacity: float = 1.0, ghost: bool = False, blush: float = 0.35) -> str:
    """An illustration-kit character (same silhouette as ``illustration_kit._person``) with a live face.

    smile -1..1 (frown..grin), mouth_open 0..1, blink_k 0..1, gaze (-1..1, -1..1) eye direction,
    tilt degrees (head roll), nod px (head down), worry 0..1 (inner brows up), happy_eyes 0..1 (^ ^ eyes),
    breath: shoulders rise (use math.sin(t*2)).
    """
    shirt, skin, hair = (("#7d8799",) * 3) if ghost else (p.shirt, p.skin, p.hair)
    y = y - breath * 2.2 * s
    hx, hy, r = x, y - 92 * s, 64 * s
    head_tf = f"rotate({tilt:.2f} {x:.1f} {y - 20 * s:.1f}) translate({gaze[0] * 3 * s:.2f} {nod:.2f})"
    back, front = [], []
    if p.hair_style == "long":
        back.append(f'<rect x="{x - 72 * s:.1f}" y="{y - 150 * s:.1f}" width="{144 * s:.1f}" height="{190 * s:.1f}" rx="{60 * s:.1f}" fill="{hair}"/>')
    if p.hair_style == "bun":
        front.append(f'<circle cx="{x + 10 * s:.1f}" cy="{y - 178 * s:.1f}" r="{30 * s:.1f}" fill="{hair}"/>')
    body = (f'<path d="M{x - 115 * s:.1f},{y + 330 * s:.1f} L{x - 115 * s:.1f},{y + 70 * s:.1f} Q{x - 112 * s:.1f},{y:.1f} {x - 40 * s:.1f},{y - 4 * s:.1f} '
            f'L{x + 40 * s:.1f},{y - 4 * s:.1f} Q{x + 112 * s:.1f},{y:.1f} {x + 115 * s:.1f},{y + 70 * s:.1f} L{x + 115 * s:.1f},{y + 330 * s:.1f} Z" fill="{shirt}"/>'
            f'<path d="M{x - 26 * s:.1f},{y - 6 * s:.1f} Q{x:.1f},{y + 26 * s:.1f} {x + 26 * s:.1f},{y - 6 * s:.1f}" fill="{skin}"/>'
            f'<rect x="{x - 18 * s:.1f}" y="{y - 40 * s:.1f}" width="{36 * s:.1f}" height="{40 * s:.1f}" fill="{skin}"/>')
    front.append(f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="{r:.1f}" fill="{skin}"/>')
    if p.hair_style in ("short", "long", "bun"):
        front.append(f'<path d="M{hx - r:.1f},{hy + 4 * s:.1f} Q{hx - r - 4 * s:.1f},{hy - r - 12 * s:.1f} {hx + 6 * s:.1f},{hy - r - 4 * s:.1f} '
                     f'Q{hx + r + 8 * s:.1f},{hy - r + 6 * s:.1f} {hx + r:.1f},{hy + 2 * s:.1f} Q{hx + r - 18 * s:.1f},{hy - 34 * s:.1f} {hx - 8 * s:.1f},{hy - 40 * s:.1f} '
                     f'Q{hx - r + 16 * s:.1f},{hy - 34 * s:.1f} {hx - r:.1f},{hy + 4 * s:.1f} Z" fill="{hair}"/>')
    elif p.hair_style == "curly":
        for dx, dy in [(-50, -30), (-30, -58), (0, -68), (30, -58), (50, -30), (-58, 0), (58, 0)]:
            front.append(f'<circle cx="{hx + dx * s:.1f}" cy="{hy + dy * s:.1f}" r="{24 * s:.1f}" fill="{hair}"/>')
    if not ghost:
        front.append(_live_face(hx, hy, s, smile, mouth_open, blink_k, gaze, worry, happy_eyes, blush))
    return g(g("".join(back), head_tf) + body + g("".join(front), head_tf), opacity=opacity)


def _live_face(hx, hy, s, smile, mouth_open, blink_k, gaze, worry, happy_eyes, blush) -> str:
    line = f'stroke="{INK}" stroke-width="{4.5 * s:.2f}" stroke-linecap="round" fill="none"'
    out = [f'<circle cx="{hx - 34 * s:.1f}" cy="{hy + 18 * s:.1f}" r="{10 * s:.1f}" fill="#e8907e" opacity="{blush:.2f}"/>',
           f'<circle cx="{hx + 34 * s:.1f}" cy="{hy + 18 * s:.1f}" r="{10 * s:.1f}" fill="#e8907e" opacity="{blush:.2f}"/>']
    ey = hy + 2 * s
    gx, gy = gaze[0] * 5 * s, gaze[1] * 4 * s
    for side, ex0 in ((-1, -22), (1, 22)):
        ex = hx + ex0 * s
        if happy_eyes > 0.5:
            out.append(f'<path d="M{ex - 9 * s:.1f},{ey + 3 * s:.1f} Q{ex:.1f},{ey - 9 * s:.1f} {ex + 9 * s:.1f},{ey + 3 * s:.1f}" {line}/>')
        elif blink_k > 0.8:
            out.append(f'<path d="M{ex - 7 * s:.1f},{ey + 1 * s:.1f} L{ex + 7 * s:.1f},{ey + 1 * s:.1f}" {line}/>')
        else:
            out.append(f'<ellipse cx="{ex + gx:.1f}" cy="{ey + gy:.1f}" rx="{6 * s:.2f}" ry="{6.4 * s * (1 - blink_k):.2f}" fill="{INK}"/>')
        # brows: worry lifts the inner ends
        by = ey - 17 * s - worry * 2 * s
        inner, outer = ex - side * 10 * s, ex + side * 10 * s
        out.append(f'<path d="M{outer:.1f},{by + worry * 3 * s:.1f} Q{ex:.1f},{by - 3 * s:.1f} {inner:.1f},{by - worry * 7 * s:.1f}" '
                   f'stroke="{INK}" stroke-width="{3.6 * s:.2f}" stroke-linecap="round" fill="none" opacity="0.85"/>')
    my = hy + 28 * s
    w = 15 * s + mouth_open * 5 * s
    if mouth_open > 0.05:
        out.append(f'<path d="M{hx - w:.1f},{my - 2 * s:.1f} Q{hx:.1f},{my + (6 + 26 * mouth_open) * s:.1f} {hx + w:.1f},{my - 2 * s:.1f} '
                   f'Q{hx:.1f},{my + 3 * s:.1f} {hx - w:.1f},{my - 2 * s:.1f} Z" fill="{INK}"/>')
    else:
        out.append(f'<path d="M{hx - w:.1f},{my:.1f} Q{hx:.1f},{my + 14 * smile * s:.1f} {hx + w:.1f},{my:.1f}" {line}/>')
    return "".join(out)


def idle(t: float, seed: float) -> dict:
    """Natural idle motion for an actor: blinks, breathing, tiny head sway."""
    return dict(blink_k=blink(t, seed), breath=math.sin(t * 2.1 + seed), tilt=wob(t, seed, 0.8) * 2.0)


def phone_in_hands(p: Look, x: float, y: float, s: float, lit: float = 1.0, screen: str = "#f6f1ea",
                   thumb: float = 0.0) -> str:
    """Forearms + hands holding a phone in front of the chest of an ``actor`` at (x, y, s).
    thumb 0..1 moves the right thumb (typing)."""
    px, py = x, y + 150 * s
    out = []
    if lit > 0:
        out.append(f'<circle cx="{px:.1f}" cy="{py - 40 * s:.1f}" r="{150 * s:.1f}" fill="url(#glow)" opacity="{0.45 * lit:.2f}"/>')
    for side in (-1, 1):
        out.append(f'<path d="M{x + side * 100 * s:.1f},{y + 330 * s:.1f} Q{x + side * 95 * s:.1f},{py + 70 * s:.1f} {px + side * 40 * s:.1f},{py + 30 * s:.1f}" '
                   f'stroke="{p.shirt}" stroke-width="{46 * s:.1f}" stroke-linecap="round" fill="none"/>'
                   f'<path d="M{x + side * 100 * s:.1f},{y + 330 * s:.1f} Q{x + side * 95 * s:.1f},{py + 70 * s:.1f} {px + side * 40 * s:.1f},{py + 30 * s:.1f}" '
                   f'stroke="#000" stroke-opacity="0.12" stroke-width="{46 * s:.1f}" stroke-linecap="round" fill="none"/>')
    out.append(f'<rect x="{px - 40 * s:.1f}" y="{py - 72 * s:.1f}" width="{80 * s:.1f}" height="{136 * s:.1f}" rx="{13 * s:.1f}" fill="#14161a"/>'
               f'<rect x="{px - 32 * s:.1f}" y="{py - 63 * s:.1f}" width="{64 * s:.1f}" height="{118 * s:.1f}" rx="{8 * s:.1f}" fill="{screen}" opacity="{0.25 + 0.75 * lit:.2f}"/>')
    for side in (-1, 1):
        out.append(f'<ellipse cx="{px + side * 40 * s:.1f}" cy="{py + 28 * s:.1f}" rx="{22 * s:.1f}" ry="{28 * s:.1f}" fill="{p.skin}"/>')
    tx = px + 14 * s - 22 * s * thumb
    ty = py + 6 * s - 14 * s * abs(math.sin(thumb * 9))
    out.append(f'<ellipse cx="{tx:.1f}" cy="{ty:.1f}" rx="{11 * s:.1f}" ry="{17 * s:.1f}" fill="{p.skin}" transform="rotate(-30 {tx:.1f} {ty:.1f})"/>')
    return "".join(out)


def face_light(x: float, y: float, s: float, k: float, col: str = "screenlight") -> str:
    """Phone light falling on a face (screen-lit look)."""
    return f'<ellipse cx="{x:.1f}" cy="{y - 70 * s:.1f}" rx="{150 * s:.1f}" ry="{170 * s:.1f}" fill="url(#{col})" opacity="{k:.2f}" style="mix-blend-mode:screen"/>'


# ======================================================================== phone close-up
KEY_ROWS = ["qwertyuiop", "asdfghjkl", "zxcvbnm"]


def key_pos(ch: str, kx: float, ky: float, kw: float) -> tuple[float, float] | None:
    """Center of a keyboard key in a keyboard whose top-left is (kx, ky), width kw."""
    c = ch.lower()
    step = kw / 10
    if c == " ":
        return kx + kw / 2, ky + 3 * step * 1.32 + step * 0.6
    for r, row in enumerate(KEY_ROWS):
        if c in row:
            off = (10 - len(row)) * step / 2
            return kx + off + row.index(c) * step + step / 2, ky + r * step * 1.32 + step * 0.6
    if c == "\b":
        return kx + kw - step * 0.75, ky + 2 * step * 1.32 + step * 0.6
    return None


def phone_ui(cx: float, cy: float, sc: float, contact: str, bubbles: list[tuple[str, str, float]], draft: str = "",
             cursor: bool = True, send: float = 0.0, key: str | None = None, key_k: float = 0.0,
             thumb: tuple[float, float, float] | None = None, skin: str = "#f1c9a5", sleeve: str = "#c9736b",
             screen_dim: float = 0.0, keyboard: bool = True, header_time: str = "", sent_flash: float = 0.0) -> str:
    """A big phone (600x1180 local units, scaled by sc, centered at cx, cy).

    bubbles: (side 'in'|'out', text, appear 0..1); draft: text in the input; send: 0 dim ... 1 glowing;
    key: the key being pressed (highlight strength key_k); thumb: (x, y, press 0..1) in local units or None.
    """
    pw, ph = 600, 1180
    o = []
    o.append(f'<rect x="-14" y="-14" width="{pw + 28}" height="{ph + 28}" rx="86" fill="#0e1015" filter="url(#softshadow)"/>')
    o.append(f'<rect x="0" y="0" width="{pw}" height="{ph}" rx="72" fill="{CREAM}"/>')
    # header
    o.append(f'<rect x="0" y="0" width="{pw}" height="170" rx="72" fill="#ebe3d8"/><rect x="0" y="100" width="{pw}" height="70" fill="#ebe3d8"/>')
    o.append(f'<rect x="230" y="22" width="140" height="34" rx="17" fill="#0e1015"/>')
    o.append(f'<circle cx="90" cy="120" r="34" fill="#5f8f8b"/>' + txt(90, 133, contact[:1], 36, CREAM))
    o.append(txt(140, 133, contact, 40, "#2a2420", anchor="start"))
    if header_time:
        o.append(txt(pw - 50, 72, header_time, 26, "#5a4f55", weight=800, anchor="end"))
    # input bar geometry first, so bubbles stack above it
    iy = 730 if keyboard else 1040
    dl = _wrap(draft, 19)[-3:] if draft else []
    ih = max(86, 30 + 48 * len(dl))
    # bubbles from the bottom up
    by = iy + 86 - ih - 10
    lines_all = []
    for side, text, k in reversed(bubbles):
        lines = _wrap(text, 20)
        h = 34 + 50 * len(lines)
        by -= h + 22
        lines_all.append((side, lines, by, h, k))
    for side, lines, y0, h, k in lines_all:
        if k <= 0:
            continue
        wmax = max(text_w(l, 38) for l in lines) + 56
        x0 = 40 if side == "in" else pw - 40 - wmax
        col = "#e3dbd0" if side == "in" else ACCENT
        tc = "#2a2420" if side == "in" else "#ffffff"
        sk = e_back(k)
        ox = x0 + (0 if side == "in" else wmax)
        inner = f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{wmax:.1f}" height="{h}" rx="34" fill="{col}"/>'
        inner += "".join(txt(x0 + 28, y0 + 60 + i * 50, l, 38, tc, weight=800, anchor="start") for i, l in enumerate(lines))
        o.append(g(inner, f"translate({ox:.1f} {y0 + h:.1f}) scale({sk:.3f}) translate({-ox:.1f} {-(y0 + h):.1f})", min(1, k * 2)))
    # input bar
    o.append(f'<rect x="30" y="{iy + 86 - ih}" width="440" height="{ih}" rx="43" fill="#ffffff" stroke="#d9cfc2" stroke-width="3"/>')
    for i, l in enumerate(dl):
        o.append(txt(62, iy + 86 - ih + 58 + i * 48, l, 38, "#2a2420", weight=800, anchor="start"))
    if cursor:
        lx = 62 + (text_w(dl[-1], 38) if dl else 0)
        ly = iy + 86 - ih + 22 + max(0, len(dl) - 1) * 48
        o.append(f'<rect x="{lx + 4:.1f}" y="{ly}" width="5" height="46" fill="{ACCENT}"/>')
    sc_send = 1 + 0.12 * send * (0.5 + 0.5 * math.sin(send * 20)) + 0.25 * sent_flash
    o.append(f'<circle cx="530" cy="{iy + 43}" r="{80 * send + 20 * sent_flash}" fill="url(#glow)" opacity="{0.9 * send:.2f}"/>' if send > 0 else "")
    o.append(g(f'<circle cx="530" cy="{iy + 43}" r="43" fill="{ACCENT if send > 0.3 else "#c9b9a6"}"/>'
               f'<path d="M512,{iy + 45} L548,{iy + 43} L512,{iy + 25} L518,{iy + 43} L512,{iy + 61} L548,{iy + 43}" fill="#fff" stroke="#fff" stroke-width="4" stroke-linejoin="round"/>',
               f"translate(530 {iy + 43}) scale({sc_send:.3f}) translate(-530 {-(iy + 43)})"))
    # keyboard
    if keyboard:
        ky, kw = 860, pw - 40
        o.append(f'<rect x="0" y="{ky - 24}" width="{pw}" height="{ph - ky + 24}" fill="#d9d2c8"/>'
                 f'<rect x="0" y="{ph - 80}" width="{pw}" height="80" rx="72" fill="#d9d2c8"/>')
        step = kw / 10
        for r, row in enumerate(KEY_ROWS):
            off = (10 - len(row)) * step / 2
            for i, c in enumerate(row):
                kx0 = 20 + off + i * step
                hl = key_k if key and key.lower() == c else 0
                o.append(f'<rect x="{kx0 + 4:.1f}" y="{ky + r * step * 1.32:.1f}" width="{step - 8:.1f}" height="{step * 1.2:.1f}" rx="9" '
                         f'fill="{"#fff" if not hl else ACCENT}" opacity="{1 if not hl else 0.6 + 0.4 * hl:.2f}"/>')
                o.append(txt(kx0 + step / 2, ky + r * step * 1.32 + step * 0.82, c, 30, "#2a2420" if not hl else "#fff", weight=700))
        o.append(f'<rect x="{20 + step * 2.5:.1f}" y="{ky + 3 * step * 1.32:.1f}" width="{step * 5:.1f}" height="{step * 1.2:.1f}" rx="9" fill="{"#fff" if key != " " else ACCENT}"/>')
        bk = key == "\b"
        o.append(f'<rect x="{20 + kw - step * 1.4:.1f}" y="{ky + 2 * step * 1.32:.1f}" width="{step * 1.3:.1f}" height="{step * 1.2:.1f}" rx="9" '
                 f'fill="{ACCENT if bk and key_k > 0 else "#bfb6aa"}"/>'
                 + txt(20 + kw - step * 0.75, ky + 2 * step * 1.32 + step * 0.84, "⌫", 34, "#fff" if bk and key_k > 0 else "#2a2420"))
    if screen_dim > 0:
        o.append(f'<rect x="0" y="0" width="{pw}" height="{ph}" rx="72" fill="#05070b" opacity="{screen_dim:.3f}"/>')
    if thumb:
        tx, ty, press = thumb
        o.append(_thumb(tx, ty, press, skin, sleeve))
    return g("".join(o), f"translate({cx:.1f} {cy:.1f}) scale({sc:.4f}) translate({-pw / 2} {-ph / 2})")


def _thumb(tx: float, ty: float, press: float, skin: str, sleeve: str) -> str:
    """A thumb coming from the bottom right; its tip at (tx, ty)."""
    s = 1 - 0.06 * press
    return g(f'<path d="M40,30 Q-10,140 60,330 L250,330 Q230,150 120,10 Q90,-40 40,30 Z" fill="{skin}"/>'
             f'<path d="M48,40 Q40,10 70,2 Q100,0 104,30 Q100,60 74,66 Q50,64 48,40 Z" fill="#fff" opacity="0.45"/>'
             f'<rect x="40" y="300" width="260" height="400" rx="40" fill="{sleeve}"/>',
             f"translate({tx - 75:.1f} {ty - 30:.1f}) rotate(-24 75 30) scale({s:.3f})")


def typed_text(full: str, t: float, t0: float, t1: float) -> str:
    """Characters of ``full`` revealed between t0 and t1 (typing)."""
    n = int(len(full) * prog(t, t0, t1) + 1e-6)
    return full[:n]


# ======================================================================== captions
@dataclass
class Word:
    text: str
    start: float
    end: float


def caption_groups(words: list[Word], max_chars: int = 18, max_words: int = 4) -> list[list[Word]]:
    groups, cur = [], []
    for w in words:
        line = " ".join(x.text for x in cur + [w])
        if cur and (len(line) > max_chars or len(cur) >= max_words or w.start - cur[-1].end > 0.35):
            groups.append(cur)
            cur = []
        cur.append(w)
        if w.text[-1] in ".?!,:":
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    return groups


def captions(t: float, groups: list[list[Word]], keywords: set[str], y: float = 1290, size: float = 84,
             hide: list[tuple[float, float]] = ()) -> str:
    """Word-synced captions: the group on screen pops in, the spoken word lifts and turns gold,
    psychologically important words are orange. Safe zone: centered, y≈1200-1400 (clear of Shorts UI)."""
    if any(a <= t < b for a, b in hide):
        return ""
    cur = None
    for i, grp in enumerate(groups):
        end = groups[i + 1][0].start if i + 1 < len(groups) else grp[-1].end + 0.6
        end = min(end, grp[-1].end + 0.7)
        if grp[0].start - 0.05 <= t < end:
            cur = grp
            break
    if not cur:
        return ""
    k_in = e_back(prog(t, cur[0].start - 0.05, cur[0].start + 0.12))
    widths = [text_w(w.text, size) for w in cur]
    gapw = size * 0.28
    total = sum(widths) + gapw * (len(cur) - 1)
    x = W / 2 - total / 2
    out = [f'<rect x="0" y="{y - size * 1.35:.0f}" width="{W}" height="{size * 2.1:.0f}" fill="url(#cap_shade)"/>']
    for w, ww in zip(cur, widths):
        clean = w.text.strip(".,!?\"“”:;").lower()
        active = w.start - 0.03 <= t < w.end + 0.05
        said = t >= w.start
        key = clean in keywords
        col = ACCENT if key and said else GOLD if active else "#ffffff"
        if key and said:
            col = "#FF7A45"
        lift = 8 * e_out(prog(t, w.start - 0.03, w.start + 0.08)) * (1 - prog(t, w.end, w.end + 0.15))
        scl = 1 + (0.10 if key else 0.05) * pulse(t, w.start - 0.03, 0.3)
        cxw = x + ww / 2
        body = txt(cxw, y - lift, w.text, size, col, stroke="#141218", sw=16, font="Nunito")
        out.append(g(body, f"translate({cxw:.1f} {y:.1f}) scale({scl * k_in:.3f}) translate({-cxw:.1f} {-y:.1f})",
                     opacity=1.0 if said else 0.92))
        x += ww + gapw
    return "".join(out)


def kinetic(t: float, a: float, x: float, y: float, text: str, size: float, col: str = "#fff", font: str = "Anton",
            out_t: float | None = None, stroke: str = "#141218", sw: float = 14, style: str = "pop", ls: float = 0) -> str:
    """Big on-screen phrase that pops / slides in at time a (and out at out_t)."""
    k = prog(t, a, a + 0.35)
    if k <= 0:
        return ""
    ko = 1 - e_in(prog(t, out_t, out_t + 0.25)) if out_t is not None else 1.0
    if ko <= 0:
        return ""
    if style == "pop":
        sc = e_spring(k)
        tf = f"translate({x:.1f} {y:.1f}) scale({sc * (0.9 + 0.1 * ko):.3f}) translate({-x:.1f} {-y:.1f})"
        dy = 0
    else:  # slide up
        dy = (1 - e_out(k)) * 60
        tf = ""
    body = txt(x, y + dy, text, size, col, font=font, weight=400 if font == "Anton" else 900, stroke=stroke, sw=sw, ls=ls)
    return g(body, tf, opacity=min(1.0, k * 2) * ko)


# ======================================================================== particles & motifs
def particles(t: float, n: int, seed: int, box: tuple[float, float, float, float], col: str = "#ffd9a8",
              rmax: float = 6, speed: float = 30, opacity: float = 0.6) -> str:
    """Floating dust / bokeh specks drifting upward (depth layer)."""
    x0, y0, w, h = box
    pts = rng_points(n, seed)
    out = []
    for px, py, pr, ph in pts:
        yy = y0 + (py * h - t * speed * (0.4 + pr)) % h
        xx = x0 + px * w + math.sin(t * 0.8 + ph * 6) * 18
        a = opacity * (0.35 + 0.65 * (0.5 + 0.5 * math.sin(t * 1.5 + ph * 9)))
        out.append(f'<circle cx="{xx:.1f}" cy="{yy:.1f}" r="{1.5 + pr * rmax:.1f}" fill="{col}" opacity="{a:.2f}"/>')
    return "".join(out)


def heart_path(x: float, y: float, s: float, fill: str = ACCENT, stroke: str | None = None, sw: float = 0,
               dash: str | None = None, opacity: float = 1.0) -> str:
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<path transform="translate({x:.1f} {y:.1f}) scale({s:.3f})" d="M0,-10 c-30,-45 -90,-15 -60,30 l60,60 l60,-60 '
            f'c30,-45 -30,-75 -60,-30 z" fill="{fill}"{st}{d} opacity="{opacity:.2f}" stroke-linejoin="round"/>')


# ======================================================================== rendering
FONT_FACES = [("Nunito", 700, "Nunito-700.ttf"), ("Nunito", 800, "Nunito-800.ttf"), ("Nunito", 900, "Nunito-900.ttf"),
              ("Anton", 400, "Anton-400.ttf")]
JS = Path(__file__).with_name("motion_render.js")


def _worker(frame_fn: Callable[[float], str], frames: range, fps: int, out: str, fonts_json: str, crf: str) -> None:
    proc = subprocess.Popen(["node", str(JS), out, str(fps), str(W), str(H), fonts_json, crf, CHANNEL_LOOK],
                            stdin=subprocess.PIPE, cwd=str(JS.parent))
    for f in frames:
        proc.stdin.write((json.dumps(frame_fn(f / fps)) + "\n").encode("utf-8"))
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError(f"frame renderer failed for {out}")


def render_video(frame_fn: Callable[[float], str], duration: float, out: Path, fps: int = FPS, workers: int = 3,
                 crf: int = 16, start: float = 0.0) -> Path:
    """Render frames [start, duration) to a silent H.264 MP4 using parallel Chromium workers."""
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="motion_", dir=out.parent))
    fonts = [{"family": f, "weight": w, "uri": (FONTS / fn).resolve().as_uri()} for f, w, fn in FONT_FACES if (FONTS / fn).exists()]
    fonts_json = tmp / "fonts.json"
    fonts_json.write_text(json.dumps(fonts), encoding="utf-8")
    f0, n = int(round(start * fps)), int(math.ceil(duration * fps))
    bounds = np.linspace(f0, n, workers + 1).astype(int)
    parts = [tmp / f"part{i}.mp4" for i in range(workers)]
    ctx = mp.get_context("fork")
    procs = [ctx.Process(target=_worker, args=(frame_fn, range(bounds[i], bounds[i + 1]), fps, str(parts[i]), str(fonts_json), str(crf)))
             for i in range(workers)]
    for p in procs:
        p.start()
    for p in procs:
        p.join()
        if p.exitcode != 0:
            raise RuntimeError("a frame worker failed")
    lst = tmp / "parts.txt"
    lst.write_text("".join(f"file '{p.resolve()}'\n" for p in parts), encoding="utf-8")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(out)], check=True)
    for p in parts:
        p.unlink()
    lst.unlink()
    fonts_json.unlink()
    tmp.rmdir()
    return out


def scene_key(*parts) -> str:
    """Cache key for a rendered scene: anything that changes its pixels must be in ``parts``
    (scene code, neighbor code for transitions, timings, canvas, engine version)."""
    import hashlib
    h = hashlib.sha256()
    for x in (*parts, W, H, Path(__file__).read_bytes(), JS.read_bytes()):
        h.update(x if isinstance(x, bytes) else repr(x).encode("utf-8"))
    return h.hexdigest()[:20]


def _scene_job(job) -> str:
    frame_fn, f0, f1, fps, out, crf = job
    out = Path(out)
    tmp = out.with_name(out.stem + ".partial.mp4")
    fonts = [{"family": f, "weight": w, "uri": (FONTS / fn).resolve().as_uri()} for f, w, fn in FONT_FACES if (FONTS / fn).exists()]
    fj = out.with_name(out.stem + ".fonts.json")
    fj.write_text(json.dumps(fonts), encoding="utf-8")
    _worker(frame_fn, range(f0, f1), fps, str(tmp), str(fj), str(crf))
    fj.unlink()
    tmp.replace(out)   # only complete clips get the cached name
    return str(out)


def render_scenes(frame_fn: Callable[[float], str], cuts: list[tuple[float, str]], duration: float, out: Path,
                  cache_dir: Path, fps: int = FPS, workers: int = 3, crf: int = 16) -> tuple[Path, dict]:
    """Render scene by scene with a cache: ``cuts`` = [(start time, cache key)], one per scene.
    Unchanged scenes are reused from ``cache_dir``; only changed ones are rendered (in parallel).
    Returns the joined silent video and {"rendered": n, "cached": n}."""
    out, cache_dir = Path(out), Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    n_frames = int(math.ceil(duration * fps))
    bounds = [int(round(t * fps)) for t, _ in cuts] + [n_frames]
    clips, jobs = [], []
    for i, (_, key) in enumerate(cuts):
        f0, f1 = bounds[i], bounds[i + 1]
        clip = cache_dir / f"scene{i:02d}_{f0}_{f1}_{key}.mp4"
        clips.append(clip)
        if f1 > f0 and not clip.exists():
            jobs.append((frame_fn, f0, f1, fps, str(clip), crf))
    ctx = mp.get_context("fork")
    if jobs:
        with ctx.Pool(min(workers, len(jobs))) as pool:
            pool.map(_scene_job, sorted(jobs, key=lambda j: j[1] - j[2]), chunksize=1)  # longest first
    lst = cache_dir / "concat.txt"
    lst.write_text("".join(f"file '{c.resolve()}'\n" for c, a, b in zip(clips, bounds, bounds[1:]) if b > a), encoding="utf-8")
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(out)], check=True)
    keep = {c.name for c in clips}
    for old in cache_dir.glob("scene*.mp4"):   # drop stale versions of scenes
        if old.name not in keep:
            old.unlink()
    return out, {"rendered": len(jobs), "cached": len(cuts) - len(jobs)}


def still(frame_fn: Callable[[float], str], times: list[float], out: Path, cols: int = 4, scale: float = 0.33) -> Path:
    """Contact sheet: frames at ``times`` in one PNG (for review)."""
    from PIL import Image, ImageDraw
    with tempfile.TemporaryDirectory() as td:
        vid = Path(td) / "c.mp4"
        # render the chosen frames as a tiny video (1 frame each) and split it
        render_video(lambda tt: frame_fn(times[min(len(times) - 1, int(round(tt * FPS)))]), len(times) / FPS, vid,
                     workers=1, crf=12)
        subprocess.run(["ffmpeg", "-v", "error", "-i", str(vid), str(Path(td) / "f%03d.png")], check=True)
        ims = [Image.open(Path(td) / f"f{i + 1:03d}.png").convert("RGB") for i in range(len(times))]
        tw, th = int(W * scale), int(H * scale)
        rows = math.ceil(len(ims) / cols)
        sheet = Image.new("RGB", (cols * tw + (cols + 1) * 12, rows * (th + 40) + 12), "#202020")
        d = ImageDraw.Draw(sheet)
        for i, (im, tt) in enumerate(zip(ims, times)):
            x, y = 12 + (i % cols) * (tw + 12), 12 + (i // cols) * (th + 40)
            sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y))
            d.text((x + 4, y + th + 8), f"{i + 1}. t={tt:.1f}s", fill="#eeeeee")
        sheet.save(out)
    return out


# ======================================================================== audio: original music + sound effects
SR = 44100


def read_wav(path: Path) -> np.ndarray:
    with wave.open(str(path)) as w:
        data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        if w.getnchannels() == 2:
            data = data.reshape(-1, 2).mean(axis=1)
        assert w.getframerate() == SR, "narration must be 44.1 kHz"
    return data


def write_wav(path: Path, x: np.ndarray) -> Path:
    x = np.clip(x, -1, 1)
    st = x if x.ndim == 2 else np.stack([x, x], axis=1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())
    return path


def _env(n: int, a: float, d: float) -> np.ndarray:
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)


def _tone(freq: float, dur: float, a: float = 0.01, d: float = 1.5, harm=(1, 0.35, 0.12)) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = sum(h * np.sin(2 * np.pi * freq * (k + 1) * t) * np.exp(-t * k * 0.8) for k, h in enumerate(harm))
    return x * _env(n, a, d)


def _note(midi: float) -> float:
    return 440.0 * 2 ** ((midi - 69) / 12)


def _lp(x: np.ndarray, k: float) -> np.ndarray:
    """Gentle low-pass (k 0..1, smaller = darker; like a one-pole filter), done in the frequency domain."""
    fc = -math.log(1 - min(k, 0.999)) * SR / (2 * math.pi)
    spec = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(spec / np.sqrt(1 + (f / fc) ** 2), n=len(x)).astype(np.float32)


def music_bed(duration: float, sections: list[tuple[float, str]], bpm: float = 72, seed: int = 4) -> np.ndarray:
    """Original warm piano + pad bed, generated from scratch (no samples, no third-party material).

    sections: (start time, mood) with mood in quiet | tense | lift | warm | end.
    Progression Am - F - C - G (two beats each chord... one bar per chord)."""
    n = int(duration * SR) + SR
    out = np.zeros(n, np.float32)
    rng = np.random.default_rng(seed)
    beat = 60 / bpm
    bar = beat * 4
    prog_ = [(57, [57, 60, 64]), (53, [53, 57, 60, 64]), (48, [55, 60, 64]), (55, [55, 59, 62])]  # Am F C G (with color)

    def mood_at(tt):
        m = sections[0][1]
        for s0, mm in sections:
            if tt >= s0:
                m = mm
        return m

    t = 0.0
    i = 0
    while t < duration:
        root, chord = prog_[i % 4]
        m = mood_at(t)
        lvl = {"quiet": 0.5, "tense": 0.55, "lift": 0.8, "warm": 1.0, "end": 0.9, "silent": 0.0}[m]
        if lvl > 0:
            # pad: soft sustained chord (slow attack)
            pn = int(bar * 1.15 * SR)
            tt = np.arange(pn) / SR
            pad = np.zeros(pn, np.float32)
            for nt in chord:
                f = _note(nt)
                pad += (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 1.003 * tt + 1) + 0.25 * np.sin(2 * np.pi * f * 2 * tt))
            pad *= np.minimum(1, tt / 0.9) * np.minimum(1, (bar * 1.15 - tt) / 0.5) * 0.05 * lvl
            a = int(t * SR)
            out[a:a + pn] += pad[: n - a]
            # bass
            b = _tone(_note(root - 12), bar, a=0.02, d=2.2, harm=(1, 0.2)) * 0.16 * lvl
            out[a:a + len(b)] += b[: n - a]
            # piano: sparse in quiet/tense, arpeggio in lift/warm
            pattern = {"quiet": [0], "tense": [0, 2.5], "lift": [0, 1, 2, 3], "warm": [0, 1, 1.5, 2, 3, 3.5], "end": [0, 2]}[m]
            for kb, pos in enumerate(pattern):
                nt = chord[kb % len(chord)] + 12 + (12 if m in ("warm", "lift") and kb % 3 == 2 else 0)
                st = a + int(pos * beat * SR + rng.uniform(-0.01, 0.01) * SR)
                ton = _tone(_note(nt), 2.6, a=0.004, d=0.9) * (0.10 if pos == 0 else 0.07) * lvl
                out[st:st + len(ton)] += ton[: max(0, n - st)]
        t += bar
        i += 1
    out = _lp(out, 0.35)
    return out[: int(duration * SR)]


def sfx(kind: str, seed: int = 0) -> np.ndarray:
    """Original synthesized sound effects."""
    rng = np.random.default_rng(seed)
    if kind == "tap":         # soft key tap
        n = int(0.03 * SR)
        x = rng.normal(0, 1, n) * np.exp(-np.arange(n) / SR / 0.004)
        return (_lp(x.astype(np.float32), 0.5) * 0.35)
    if kind == "back":        # backspace: a duller tap
        n = int(0.04 * SR)
        x = rng.normal(0, 1, n) * np.exp(-np.arange(n) / SR / 0.006)
        return (_lp(x.astype(np.float32), 0.25) * 0.45)
    if kind == "whoosh":
        n = int(0.45 * SR)
        t = np.arange(n) / SR
        x = rng.normal(0, 1, n).astype(np.float32)
        sweep = 0.05 + 0.5 * np.sin(np.pi * t / t[-1]) ** 2
        y = np.zeros(n, np.float32)
        acc = 0.0
        for i in range(n):
            acc += sweep[i] * (x[i] - acc)
            y[i] = acc
        return y * np.sin(np.pi * t / t[-1]) ** 1.5 * 0.5
    if kind == "send":        # rising swoosh-blip
        n = int(0.35 * SR)
        t = np.arange(n) / SR
        f = 500 + 900 * (t / t[-1]) ** 2
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.12) * 0.22).astype(np.float32) + sfx("whoosh", seed)[:n] * 0.6
    if kind == "buzz":        # phone vibration: two pulses
        n = int(0.9 * SR)
        t = np.arange(n) / SR
        gate = ((t < 0.32) | ((t > 0.48) & (t < 0.8))).astype(np.float32)
        x = np.sign(np.sin(2 * np.pi * 165 * t)) * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * t))
        return (_lp((x * gate).astype(np.float32), 0.08) * 0.6)
    if kind == "pop":
        n = int(0.12 * SR)
        t = np.arange(n) / SR
        f = 700 + 500 * t / t[-1]
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.03) * 0.25).astype(np.float32)
    if kind == "hit":         # soft low boom (emphasis)
        n = int(1.4 * SR)
        t = np.arange(n) / SR
        f = 70 * np.exp(-t * 1.5) + 42
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.45) * 0.55).astype(np.float32)
    if kind == "riser":
        n = int(1.2 * SR)
        t = np.arange(n) / SR
        x = rng.normal(0, 1, n).astype(np.float32)
        k = (t / t[-1]) ** 2
        y = np.zeros(n, np.float32)
        acc = 0.0
        for i in range(n):
            acc += (0.02 + 0.5 * k[i]) * (x[i] - acc)
            y[i] = acc
        return y * k * 0.35
    if kind == "off":         # screen switching off
        n = int(0.3 * SR)
        t = np.arange(n) / SR
        return (np.sin(2 * np.pi * (220 - 400 * t) * t) * np.exp(-t / 0.06) * 0.3).astype(np.float32)
    if kind == "sparkle":
        out = np.zeros(int(1.0 * SR), np.float32)
        for k, nt in enumerate([88, 91, 95, 100]):
            tn = _tone(_note(nt), 0.8, a=0.002, d=0.25, harm=(1, 0.2)) * 0.07
            s0 = int(k * 0.07 * SR)
            out[s0:s0 + len(tn)] += tn[: len(out) - s0]
        return out
    if kind == "heartbeat":
        out = np.zeros(int(0.9 * SR), np.float32)
        for s0, a in ((0, 1.0), (0.22, 0.7)):
            n = int(0.25 * SR)
            t = np.arange(n) / SR
            th = np.sin(2 * np.pi * 55 * t) * np.exp(-t / 0.07) * 0.6 * a
            i0 = int(s0 * SR)
            out[i0:i0 + n] += th
        return out
    if kind == "rewind":
        n = int(0.5 * SR)
        t = np.arange(n) / SR
        f = 1800 - 1500 * (t / t[-1])
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.08 * np.sin(np.pi * t / t[-1])
        w = sfx("whoosh", seed)[:n]
        x[: len(w)] += w * 0.7
        return x.astype(np.float32)
    raise ValueError(kind)


def mix(narration: np.ndarray, music: np.ndarray, events: list[tuple[float, str, float]], music_gain: float = 0.5,
        duck: float = 0.35) -> np.ndarray:
    """Narration + music (ducked under the voice) + sound effects (time, kind, gain)."""
    n = len(narration)
    m = np.zeros(n, np.float32)
    m[: min(n, len(music))] = music[:n]
    # envelope follower on the narration for ducking
    env = np.abs(narration)
    win = int(0.25 * SR)
    env = np.convolve(env, np.ones(win) / win, mode="same")
    voiced = np.clip(env / (env.max() * 0.15 + 1e-9), 0, 1)
    gain = 1 - (1 - duck) * voiced
    m *= gain * music_gain
    fx = np.zeros(n, np.float32)
    for i, (t, kind, gn) in enumerate(events):
        s = sfx(kind, seed=i)
        a = int(t * SR)
        if a >= n:
            continue
        fx[a:a + len(s)] += s[: n - a] * gn
    return narration + m + fx


def master(video: Path, mix_wav: Path, out: Path, lufs: float = -16.0) -> Path:
    """Mux the mix with the silent video; loudness-normalize (two-pass loudnorm)."""
    meas = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(mix_wav), "-af", f"loudnorm=I={lufs}:TP=-1.5:LRA=11:print_format=json",
                           "-f", "null", "-"], capture_output=True, text=True).stderr
    j = json.loads(meas[meas.rindex("{"):meas.rindex("}") + 1])
    af = (f"loudnorm=I={lufs}:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
          f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-i", str(mix_wav), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-af", af, "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                    str(out)], check=True)
    return out
