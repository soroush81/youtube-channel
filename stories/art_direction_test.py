"""Unified art direction test (owner, 2026-12-19): rig v3 characters + "Warm Cinematic Modern" colour identity
(modules/style.cinematic) on 4 representative scenes of 'time-speeds-up', plus one final 10-s sample clip.
Nothing in the real video changes.

python stories/art_direction_test.py stills   -> exports/previews/art_direction/art_direction_before_after_v1.png
python stories/art_direction_test.py clip     -> exports/previews/art_direction_final_sample_v1.mp4 (+ side by side)
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import stories.anim_quality_test as Q  # noqa: E402
import stories.consistency_test as C  # noqa: E402
import stories.time_speeds_up_anim as T  # noqa: E402
from modules.style import CAST, P, brand  # noqa: E402

OUT = ROOT / "exports" / "previews" / "art_direction"

SCENES = [  # name, original scene, new scene (before colour), time, mood
    ("lunch", T.s_lunch, Q.scene, Q.T0 + 6.2, "reflection"),
    ("viewers", T.s_viewers, C.s_viewers2, T.at("nothing comes out") + 0.8, "anxiety"),
    ("tip2", T.s_tip2, C.s_tip2_2, T.at("Since Tuesday") + 0.3, "relationships"),
    ("fuller", T.s_fuller, C.s_fuller2, T.at("It was fuller") + 0.8, "happiness"),
]
V = "v2"


def _lum(hexcol):
    def ch(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (int(hexcol[i:i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def checks(paths) -> dict:
    """Character/background contrast (palette level) + colour consistency across the rendered scenes."""
    import colorsys

    from PIL import Image
    bgs = {"cream wall": P["wall"], "beige wall": P["wall_low"], "sky": brand("#9fc4de"), "grass": brand("#94b585")}
    rows = {name: {bg: round(contrast(c["shirt"], v), 2) for bg, v in bgs.items()} for name, c in CAST.items()}
    scenes = {}
    for name, p in paths.items():
        im = Image.open(p).convert("RGB").resize((192, 108))
        px = [colorsys.rgb_to_hls(*(v / 255 for v in q)) for q in im.getdata()]
        scenes[name] = {"mean_light": round(sum(x[1] for x in px) / len(px), 3), "mean_sat": round(sum(x[2] for x in px) / len(px), 3)}
    return {"shirt_vs_background_contrast": rows, "scene_tone": scenes,
            "note": "lightness contrast; characters also separate from the background by hue + outline/shadow"}


def stills() -> Path:
    from PIL import Image, ImageDraw, ImageFont

    from modules.illustration_kit import render_svg
    OUT.mkdir(parents=True, exist_ok=True)
    f = ImageFont.truetype(str(ROOT / "assets/fonts/Nunito-900.ttf"), 30)
    sheet = Image.new("RGB", (1920, len(SCENES) * 590), "white")
    d = ImageDraw.Draw(sheet)
    done = {}
    for i, (name, before, after, t, mood) in enumerate(SCENES):
        b = render_svg(before(t), OUT / f"{name}_before.png", 1920, 1080)
        a = render_svg(brand(after(t), mood), OUT / f"{name}_after_{V}.png", 1920, 1080)
        done[name] = a
        sheet.paste(Image.open(b).resize((955, 537)), (0, i * 590 + 44))
        sheet.paste(Image.open(a).resize((955, 537)), (965, i * 590 + 44))
        d.text((10, i * 590 + 6), f"{name}: NOW", fill="#222", font=f)
        d.text((975, i * 590 + 6), f"{name}: NEW · Warm Cinematic Modern · mood: {mood}", fill="#222", font=f)
    out = OUT / f"art_direction_before_after_{V}.png"
    sheet.save(out)
    import json
    (OUT / f"checks_{V}.json").write_text(json.dumps(checks(done), indent=1))
    return out


def clip() -> Path:
    from modules.svg_anim import render_animation
    OUT.mkdir(parents=True, exist_ok=True)
    new = render_animation(lambda t: brand(Q.scene(t), "reflection"), Q.T0, Q.T1, OUT / f"final_sample_{V}.png", w=1920, h=1080)
    old = OUT.parent / "anim_quality_test" / "original.anim.mp4"
    wav = ROOT / "data/projects/time-speeds-up/audio/narration.wav"
    final = OUT.parent / f"art_direction_final_sample_{V}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(new), "-ss", f"{Q.T0}", "-t", f"{Q.T1 - Q.T0}", "-i", str(wav),
                    "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-tune", "animation", "-crf", "16",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", str(final)], check=True)
    if old.exists():
        lab = "drawtext=fontfile=assets/fonts/Nunito-900.ttf:text='{}':x=24:y=24:fontsize=40:fontcolor=white:box=1:boxcolor=black@0.55:boxborderw=10"
        sbs = OUT.parent / f"art_direction_side_by_side_{V}.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(old), "-i", str(new), "-ss", f"{Q.T0}", "-t", f"{Q.T1 - Q.T0}", "-i", str(wav),
                        "-filter_complex", f"[0:v]{lab.format('NOW')}[a];[1:v]{lab.format('NEW')}[b];[a][b]hstack,scale=1920:-2[v]",
                        "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac",
                        "-shortest", str(sbs)], check=True, cwd=ROOT)
    return final


if __name__ == "__main__":
    print(stills() if sys.argv[1:] == ["stills"] else clip())
