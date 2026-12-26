"""10-second animation quality benchmark (owner, 2026-12-19): the lunch scene of 'time-speeds-up', improved.

Narration 50.1-60.1 s: "At lunch, her friend Jess asks it. "So what did you do this year?" Lena thinks. Hard. "Work?"
She tries May. Nothing."  Shows: irregular blinks, eased head turns and tilts, syllable lip-sync from the word
timings, breathing, talking hand gestures, eased expression changes, posture changes (leaning in / slumping back).

python stories/anim_quality_test.py   -> original + improved MP4s, side-by-side MP4, contact sheet, QC report
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import stories.time_speeds_up_anim as T  # noqa: E402
from modules.character import bubble, character, ease, ease_io, keyed  # noqa: E402
from modules.svg_anim import render_animation  # noqa: E402
from stories.anim_upgrade_sample import lunch_room2  # noqa: E402
from stories.positive_thinking import JESS  # noqa: E402
from stories.why_we_stay_up_late import LENA  # noqa: E402

OUT = ROOT / "exports" / "previews" / "anim_quality_test"
T0, T1 = 50.1, 60.1
LX, JX, SY = 690, 1230, 640          # characters a little closer: a tighter, more intentional two-shot
HARD = dict(brow_in=6, brow_out=-3, eye=0.62, smile=-0.15, open=0.0)    # "Lena thinks. Hard." squint


def fade(t, a, b, d_in=0.25, d_out=0.35):
    return ease((t - a) / d_in) * (1 - ease((t - b) / d_out))


def table3(t: float) -> str:
    def mug(x, lift=0.0):
        y = 812 - lift
        steam = "".join(f'<path d="M{x - 10 + 12 * k},{y - 77 - 4 * k} q{8 * math.sin(t * 2 + k)},-18 0,-36" stroke="#ffffff" '
                        f'stroke-width="5" fill="none" stroke-linecap="round" opacity="{0.3 + 0.12 * math.sin(t * 1.7 + k)}"/>' for k in range(2))
        return (f'<ellipse cx="{x}" cy="814" rx="{44 - lift * 0.3}" ry="7" fill="#3a2a1e" opacity="0.16"/>'
                f'<path d="M{x - 33},{y - 58} L{x + 33},{y - 58} L{x + 29},{y - 3} Q{x},{y + 3} {x - 29},{y - 3} Z" fill="#f7f2ea"/>'
                f'<path d="M{x + 31},{y - 47} q24,2 22,20 q-2,16 -24,16" stroke="#f7f2ea" stroke-width="9" fill="none"/>'
                f'<path d="M{x - 33},{y - 58} L{x - 29},{y - 3} Q{x - 20},{y} {x - 14},{y}" fill="#e2d8ca" opacity="0.8"/>'
                f'<ellipse cx="{x}" cy="{y - 57}" rx="33" ry="7" fill="#7a4a32"/>' + steam)
    return ('<ellipse cx="960" cy="1046" rx="600" ry="28" fill="#3a2a1e" opacity="0.16"/>'
            '<rect x="926" y="846" width="68" height="206" fill="#6b5240"/><rect x="926" y="846" width="68" height="46" fill="#3a2a1e" opacity="0.25"/>'
            '<rect x="380" y="806" width="1160" height="42" rx="14" fill="#8a6d58"/>'
            '<rect x="380" y="806" width="1160" height="9" rx="4.5" fill="#a8896f"/>'
            '<rect x="380" y="836" width="1160" height="12" rx="6" fill="#3a2a1e" opacity="0.12"/>'
            + mug(LX - 150) + mug(JX + 150))


def lena(t):
    return character(
        LENA, LX, SY, 1.0, t, seed="lena", light=1, talk=(56.35, 57.5), words=T.WORDS, gesture=0.6,
        expr=[(0, "calm"), (53.95, "thinking"), (54.9, HARD), (56.25, "hopeful"), (57.75, "worried"), (59.0, "sad")],
        look=[(0, 0.7), (53.95, 0.15), (56.25, 1.0), (57.85, 0.2)],
        gaze_y=[(0, 0.0), (53.95, -1.0), (56.25, 0.0), (57.85, 0.9)],
        tilt=[(0, 0.0), (54.2, -5.0), (56.25, 3.0), (57.9, -2.5)],
        lean=[(0, 0.0), (54.2, -1.6), (56.25, 1.8), (57.9, -2.6)],
        head_dy=[(0, 0.0), (57.9, 5.0)],
        pose=[(0, "table"), (54.05, "chin_r"), (56.15, "open"), (57.7, "table")])


def jess(t):
    return character(
        JESS, JX, SY, 1.0, t, seed="jess", light=1, talk=(52.58, 53.95), words=T.WORDS, gesture=1.0,
        expr=[(0, "happy"), (52.45, "hopeful"), (56.4, "happy"), (57.95, "worried")],
        look=[(0, -0.9), (53.95, -1.0), (57.95, -0.7)],
        tilt=[(0, 2.0), (52.5, 4.0), (54.2, 1.5), (57.95, 6.0)],
        lean=[(0, 0.0), (52.3, -3.2), (54.3, -1.2), (57.95, -3.8)],
        pose=[(0, "table"), (52.4, "explain_l"), (54.05, "table")])


def scene(t: float) -> str:
    people = T.clip_below(lena(t) + jess(t), 826, "qt")
    body = [lunch_room2(t), people, table3(t)]
    # thinking puffs while Lena searches her memory
    k = fade(t, 54.1, 56.1)
    if k > 0.01:
        hx, hy = LX - 70, SY - 230
        body.append(f'<g opacity="{k:.3f}">' + "".join(
            f'<circle cx="{hx - 30 * i}" cy="{hy - 46 * i + 4 * math.sin(t * 3 + i)}" r="{9 + 7 * i}" fill="#fffaf3"/>' for i in range(3))
            + "".join(f'<circle cx="{hx - 106 + 22 * j}" cy="{hy - 140}" r="6" fill="#2a2233" opacity="{0.35 + 0.65 * (math.sin(t * 5 - j) > 0)}"/>'
                      for j in range(3)) + '</g>')
    body.append(bubble(JX - 60, 300, "So what did you do this year?", fade(t, 52.55, 56.3), tail_to=(JX - 18, SY - 61), size=40))
    body.append(bubble(LX + 30, 318, "Work?", fade(t, 56.35, 59.6), tail_to=(LX + 10, SY - 61), size=54))
    # camera: slow push-in plus a gentle drift toward whoever speaks
    pan = keyed(t, [(0, 0.0), (52.4, 18.0), (54.0, -10.0), (56.2, -22.0), (58.5, -8.0)], 1.2)
    zoom = 1.0 + 0.035 * ease_io((t - T0) / (T1 - T0))
    return T.doc(f'<g transform="translate({960 - pan:.2f},540) scale({zoom:.4f}) translate(-960,-540)">{"".join(body)}</g>')


def run() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    new = render_animation(scene, T0, T1, OUT / "improved.png", w=1920, h=1080)
    old = render_animation(T.s_lunch, T0, T1, OUT / "original.png", w=1920, h=1080)
    wav = ROOT / "data/projects/time-speeds-up/audio/narration.wav"
    final = OUT.parent / "anim_quality_test_v1.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(new), "-ss", f"{T0}", "-t", f"{T1 - T0}", "-i", str(wav),
                    "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-tune", "animation", "-crf", "16",
                    "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-shortest", str(final)], check=True)
    sbs = OUT.parent / "anim_quality_test_side_by_side_v1.mp4"
    lab = "drawtext=fontfile=assets/fonts/Nunito-900.ttf:text='{}':x=24:y=24:fontsize=40:fontcolor=white:box=1:boxcolor=black@0.55:boxborderw=10"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(old), "-i", str(new), "-ss", f"{T0}", "-t", f"{T1 - T0}", "-i", str(wav),
                    "-filter_complex", f"[0:v]{lab.format('ORIGINAL')}[a];[1:v]{lab.format('IMPROVED')}[b];[a][b]hstack[v]",
                    "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest",
                    str(sbs)], check=True, cwd=ROOT)
    print(final, sbs)


if __name__ == "__main__":
    run()
