"""Real animation for illustrated scenes (owner, 2026-12-16: "مگه قرار نشد انیمیشن بشه").

A scene is a function frame(t) -> SVG string (t = seconds on the narration clock). Frames are drawn with one headless
Chromium page and piped into ffmpeg. The result `<name>.anim.mp4` + `<name>.anim.json` ({"t0": ...}) sits next to the
scene's still PNG; `video_editor.render_video` then uses the animation instead of a camera move.

Character helpers draw on top of `illustration_kit._person` (same geometry: head centre = (x, y - 92 s), r = 64 s):
blinks, a talking mouth, and soft easing.
"""
from __future__ import annotations

import json
import math
import subprocess
from pathlib import Path
from typing import Callable

from modules.illustration_kit import FONTS, INK

FPS = 30


def ease(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def ramp(t: float, a: float, b: float) -> float:
    """0 before a, 1 after b, smooth in between."""
    return ease((t - a) / (b - a)) if b > a else float(t >= a)


def pop(t: float, a: float, d: float = 0.35) -> float:
    """Scale for a pop-in: 0 -> 1.08 -> 1."""
    u = (t - a) / d
    if u <= 0:
        return 0.0
    if u >= 1:
        return 1.0
    return ease(u) * (1 + 0.08 * math.sin(math.pi * u))


def scaled(svg: str, cx: float, cy: float, k: float) -> str:
    if k <= 0.001:
        return ""
    return f'<g transform="translate({cx},{cy}) scale({k}) translate({-cx},{-cy})">{svg}</g>'


def blink(x: float, y: float, s: float, skin: str, t: float, phase: float = 0.0, every: float = 3.3) -> str:
    """Closed eyelids for ~0.14 s every few seconds (draw after the person; eyes of smile/calm/look faces)."""
    if (t + phase) % every > 0.14:
        return ""
    hx, ey = x, y - 92 * s + 2 * s
    return "".join(f'<circle cx="{hx + ex * s}" cy="{ey}" r="{9 * s}" fill="{skin}"/>'
                   f'<path d="M{hx + ex * s - 8 * s},{ey + 1 * s} Q{hx + ex * s},{ey + 5 * s} {hx + ex * s + 8 * s},{ey + 1 * s}" '
                   f'stroke="{INK}" stroke-width="{4 * s}" fill="none" stroke-linecap="round"/>' for ex in (-22, 22))


def mouth(x: float, y: float, s: float, skin: str, t: float, talking: bool) -> str:
    """Open/close mouth while the character speaks (covers the drawn mouth)."""
    if not talking:
        return ""
    hy = y - 92 * s
    o = 0.25 + 0.75 * abs(math.sin(t * 15.0)) * (0.7 + 0.3 * math.sin(t * 4.3))
    return (f'<ellipse cx="{x}" cy="{hy + 33 * s}" rx="{24 * s}" ry="{15 * s}" fill="{skin}"/>'
            f'<ellipse cx="{x}" cy="{hy + 33 * s}" rx="{13 * s}" ry="{(3 + 9 * o) * s}" fill="{INK}"/>'
            f'<ellipse cx="{x}" cy="{hy + (35 + 5 * o) * s}" rx="{7 * s}" ry="{3 * o * s}" fill="#c9736b"/>')


def bob(t: float, amp: float = 4.0, speed: float = 1.6, phase: float = 0.0) -> float:
    """Gentle breathing offset in px."""
    return amp * math.sin((t + phase) * speed * 2 * math.pi / 2)


def words_between(words: list[dict], phrase: str) -> tuple[float, float] | None:
    """Narration time span of a phrase (word timings from the narration manifest)."""
    norm = lambda w: "".join(c for c in w.lower() if c.isalnum())  # noqa: E731
    target = [norm(w) for w in phrase.split() if norm(w)]
    seq = [norm(w["text"]) for w in words]
    for i in range(len(seq) - len(target) + 1):
        if seq[i:i + len(target)] == target:
            return words[i]["start"], words[i + len(target) - 1]["end"]
    return None


def _page_html(w: int, h: int) -> str:
    faces = [("Nunito", wt, f"Nunito-{wt}.ttf") for wt in (700, 800, 900)] + [("Anton", 400, "Anton-400.ttf")]
    fonts = "".join(f"@font-face{{font-family:'{fam}';font-weight:{wt};src:url('{(FONTS / f).as_uri()}')}}"
                    for fam, wt, f in faces if (FONTS / f).exists())
    return (f"<html><head><style>{fonts} body{{margin:0;overflow:hidden;background:#000}} svg{{display:block;shape-rendering:geometricPrecision;text-rendering:geometricPrecision;width:{w}px;"
            f"height:{h}px}}</style></head><body><div id='s'></div></body></html>")


def render_animation(frame: Callable[[float], str], t0: float, t1: float, png: Path, w: int = 1080, h: int = 1920,
                     fps: int = FPS, ss: int | None = None, clear_band: bool = False) -> Path:
    """Render frame(t) for t in [t0, t1) to png.with_suffix('.anim.mp4'); also writes the poster PNG and .anim.json.
    Frames are drawn natively by Chromium at w x h x ss (supersampling, default 2 = 3840x2160 for 1080p) and
    downscaled once with Lanczos: even anti-aliasing on thin strokes and text, no shimmer between frames.
    clear_band=True: the scene draws no writing in the caption band, so captions are never skipped over it.
    Intermediate clip: 4:4:4 chroma, CRF 10 (visually lossless; the final encode sets delivery quality)."""
    import os

    from playwright.sync_api import sync_playwright
    ss = ss or int(os.environ.get("ANIM_SS", "2"))

    png = Path(png)
    out = png.with_suffix(".anim.mp4")
    n = max(1, round((t1 - t0) * fps))
    vf = f"scale={w}:{h}:flags=lanczos+accurate_rnd+full_chroma_int" if ss > 1 else "null"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(fps), "-i", "-", "-vf", vf,
                           "-c:v", "libx264", "-preset", "medium", "-tune", "animation", "-crf", "10", "-pix_fmt", "yuv444p",
                           "-r", str(fps), str(out)],
                          stdin=subprocess.PIPE)
    tmp_html = png.with_suffix(".anim.html")
    tmp_html.write_text(_page_html(w, h), encoding="utf-8")
    try:
        with sync_playwright() as p:
            from modules.illustration_kit import _chrome
            b = p.chromium.launch(executable_path=_chrome(), args=["--no-sandbox"])
            page = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=ss)
            page.goto(tmp_html.as_uri())
            page.evaluate("document.fonts.ready")
            for k in range(n):
                t = t0 + k / fps
                page.evaluate("s => document.getElementById('s').innerHTML = s", frame(t))
                img = page.screenshot(type="jpeg", quality=100)   # q100: mean error 0.5/255 vs PNG, 4x faster (q93 rang at edges)
                if k == min(n - 1, round(n * 0.6)):
                    png.write_bytes(page.screenshot(type="png"))      # poster frame for storyboards/contact sheets
                    if ss > 1:
                        from PIL import Image
                        Image.open(png).resize((w, h), Image.LANCZOS).save(png)
                ff.stdin.write(img)
            b.close()
    finally:
        ff.stdin.close()
        ff.wait()
        tmp_html.unlink(missing_ok=True)
    png.with_suffix(".anim.json").write_text(json.dumps({"t0": t0, "t1": t1, "fps": fps, "ss": ss, "clear_band": clear_band}), encoding="utf-8")
    return out
