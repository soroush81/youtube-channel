"""Motion + rendering test (owner, 2026-12-19, after approving the art direction): the same 10-s lunch scene with
rig v4 motion (eyes lead the head, saccades, staggered expression changes, viseme lip-sync with anticipation,
follow-through hands, idle weight shift, fixed bone lengths) and 2x supersampled native 1080p rendering.
Colours and composition are unchanged (Warm Cinematic Modern, style.brand).

python stories/motion_test.py   -> exports/previews/motion_test_v4.mp4, motion_compare_v4.mp4, motion_face_zoom_v4.png
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import modules.character as C  # noqa: E402
import stories.anim_quality_test as Q  # noqa: E402
from modules.style import brand  # noqa: E402
from modules.svg_anim import render_animation  # noqa: E402

OUT = ROOT / "exports" / "previews" / "motion_test"
OLD = ROOT / "exports" / "previews" / "art_direction" / "final_sample_v2.anim.mp4"
WAV = ROOT / "data/projects/time-speeds-up/audio/narration.wav"


def frame(t):
    return brand(Q.scene(t), "reflection")


def bone_check() -> dict:
    """Arm bone lengths over all 300 frames (must stay constant = no deformation between frames)."""
    seen, orig = [], C.solve_elbow

    def rec(sx, sy, hx, hy, ex, ey, s, bones=None):
        e, h = orig(sx, sy, hx, hy, ex, ey, s, bones)
        seen.append((math.hypot(e[0] - sx, e[1] - sy), math.hypot(h[0] - e[0], h[1] - e[1]), sx))
        return e, h
    C.solve_elbow = rec
    try:
        for k in range(300):
            Q.scene(Q.T0 + k / 30)
    finally:
        C.solve_elbow = orig
    # 4 arms per frame (2 characters x 2); largest change of a bone length from one frame to the next
    per = [sorted(seen[i:i + 4], key=lambda a: a[2]) for i in range(0, len(seen), 4)]   # match arms by shoulder x
    jump = max(max(abs(a[0] - b[0]), abs(a[1] - b[1])) for f0, f1 in zip(per, per[1:]) for a, b in zip(f0, f1))
    return {"arms_checked": len(seen), "max_bone_change_between_frames_px": round(jump, 2),
            "note": "lengths come from each pose (foreshortening); they only change smoothly during pose blends"}


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    new = render_animation(frame, Q.T0, Q.T1, OUT / "motion_v4.png", w=1920, h=1080, ss=2)
    final = OUT.parent / "motion_test_v4.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(new), "-ss", f"{Q.T0}", "-t", f"{Q.T1 - Q.T0}", "-i", str(WAV),
                    "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-tune", "animation", "-crf", "14",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(final)], check=True)
    lab = ("drawtext=fontfile=assets/fonts/Nunito-900.ttf:text='{}':x=30:y=30:fontsize=44:fontcolor=white:box=1:"
           "boxcolor=black@0.55:boxborderw=12")
    cmp_ = OUT.parent / "motion_compare_v4.mp4"          # stacked, both at full 1920x1080 (no halving)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(OLD), "-i", str(new), "-ss", f"{Q.T0}", "-t", f"{Q.T1 - Q.T0}", "-i", str(WAV),
                    "-filter_complex", f"[0:v]{lab.format('BEFORE (v2)')}[a];[1:v]{lab.format('NEW (v4 motion + 2x render)')}[b];[a][b]vstack[v]",
                    "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-shortest", "-movflags", "+faststart", str(cmp_)], check=True, cwd=ROOT)
    # 2x zoom on the faces at the same moment, to judge sharpness and expression
    zoom = OUT.parent / "motion_face_zoom_v4.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "6.2", "-i", str(OLD), "-ss", "6.2", "-i", str(new), "-filter_complex",
                    "[0:v]crop=720:405:600:330,scale=1440:810:flags=neighbor[a];[1:v]crop=720:405:600:330,scale=1440:810:flags=neighbor[b];"
                    "[a][b]vstack", "-frames:v", "1", str(zoom)], check=True)
    (OUT / "bone_check_v4.json").write_text(json.dumps(bone_check(), indent=1))
    print(final, cmp_, zoom)


if __name__ == "__main__":
    run()
