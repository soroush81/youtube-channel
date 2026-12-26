"""Automatic visual QC for rendered animations (`<scene>.anim.mp4`).

Checks per scene: resolution / fps, blank or near-empty frames, flicker (a frame that differs sharply from both
neighbours while they match each other) and sudden jumps (a big change between two frames inside one scene).
Writes a contact sheet (3 frames per scene: start, middle, end) and a JSON report.

python -m modules.anim_qc <dir with .anim.mp4> [out_prefix]
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SW, SH = 160, 90


def _probe(p: Path) -> dict:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,r_frame_rate,nb_frames", "-of", "json", str(p)],
                         capture_output=True, text=True).stdout
    s = json.loads(out)["streams"][0]
    num, den = s["r_frame_rate"].split("/")
    return {"w": s["width"], "h": s["height"], "fps": round(int(num) / int(den), 2), "frames": int(s.get("nb_frames", 0))}


def _frames(p: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-vf", f"scale={SW}:{SH}", "-f", "rawvideo",
                          "-pix_fmt", "gray", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, SH, SW).astype(np.float32)


def check(p: Path, expect=(1920, 1080), fps=30) -> dict:
    info = _probe(p)
    f = _frames(p)
    issues = []
    if (info["w"], info["h"]) != tuple(expect):
        issues.append(f"resolution {info['w']}x{info['h']} (expected {expect[0]}x{expect[1]})")
    if abs(info["fps"] - fps) > 0.01:
        issues.append(f"fps {info['fps']} (expected {fps})")
    std = f.reshape(len(f), -1).std(1)
    blank = np.where(std < 3)[0]
    if len(blank):
        issues.append(f"{len(blank)} blank/flat frames (first at {blank[0] / fps:.2f}s)")
    d = np.abs(np.diff(f, axis=0)).mean((1, 2)) if len(f) > 1 else np.zeros(0)
    flicker = [i for i in range(1, len(f) - 1)
               if d[i - 1] > 6 and d[i] > 6 and np.abs(f[i + 1] - f[i - 1]).mean() < 0.35 * min(d[i - 1], d[i])]
    if flicker:
        issues.append(f"flicker at {', '.join(f'{i / fps:.2f}s' for i in flicker[:5])}")
    med = float(np.median(d)) if len(d) else 0.0
    jumps = [i for i in range(len(d)) if d[i] > max(18.0, 10 * med)]
    if jumps:
        issues.append(f"sudden jumps at {', '.join(f'{(i + 1) / fps:.2f}s' for i in jumps[:5])}")
    return {"scene": p.name.replace(".anim.mp4", ""), **info, "motion_median": round(med, 3),
            "still_scene": med < 0.05, "issues": issues}


def contact_sheet(files: list[Path], out: Path, cols: int = 3) -> Path:
    tw, th = 384, 216
    font = ImageFont.truetype(str(ROOT / "assets/fonts/Nunito-800.ttf"), 18)
    rows = (len(files) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (3 * tw + 16), rows * (th + 34)), "white")
    d = ImageDraw.Draw(sheet)
    for i, p in enumerate(files):
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                   capture_output=True, text=True).stdout or 0)
        x0, y0 = (i % cols) * (3 * tw + 16), (i // cols) * (th + 34)
        for k, tt in enumerate((0.05, dur / 2, max(0.0, dur - 0.1))):
            png = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{tt:.2f}", "-i", str(p), "-frames:v", "1", "-vf",
                                  f"scale={tw}:{th}", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
            if png:
                import io
                sheet.paste(Image.open(io.BytesIO(png)), (x0 + k * tw, y0))
        d.text((x0 + 6, y0 + th + 4), f"{i + 1}. {p.name.replace('.anim.mp4', '')}", fill="#222", font=font)
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    return out


def run(folder: Path, prefix: Path | None = None) -> dict:
    files = sorted(Path(folder).glob("*.anim.mp4"), key=lambda p: p.stat().st_mtime)
    prefix = prefix or Path(folder) / "anim_qc"
    report = [check(p) for p in files]
    sheet = contact_sheet(files, Path(f"{prefix}_sheet.png"))
    bad = [r for r in report if r["issues"]]
    summary = {"scenes": len(report), "with_issues": len(bad), "sheet": str(sheet), "report": report}
    Path(f"{prefix}_report.json").write_text(json.dumps(summary, indent=1))
    return summary


if __name__ == "__main__":
    s = run(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else None)
    print(f"{s['scenes']} scenes, {s['with_issues']} with issues; sheet: {s['sheet']}")
    for r in s["report"]:
        if r["issues"]:
            print(" -", r["scene"], "|", "; ".join(r["issues"]))
