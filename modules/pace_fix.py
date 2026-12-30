"""Free pacing fixes on a recorded narration: slow a rushed paragraph, lengthen or shorten a pause (no new credits).

fix(project_dir, {segment_index: (speed, [(time, delta), ...])})
  speed: relative to the current assembly (0.92 = 8% slower)
  time:  a moment inside a pause, on the current manifest's clock; delta: seconds to add (+) or cut (-) there
Always starts from the untouched take kept in segments/orig, so pass ALL edits of a segment, timed on the manifest from before
its first fix (kept as segments/orig/manifest.json). Then run `pipeline narrate` again: it reuses the segments, 0 credits.
"""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path


def _run(*a):
    return subprocess.run(a, check=True, capture_output=True, text=True).stdout


def fix(project: Path, edits: dict[int, tuple[float, list[tuple[float, float]]]]) -> None:
    seg_dir = Path(project) / "audio" / "segments"
    orig = seg_dir / "orig"
    orig.mkdir(exist_ok=True)
    if not (orig / "manifest.json").exists():
        shutil.copy(seg_dir.parent / "manifest.json", orig / "manifest.json")
    man = json.loads((orig / "manifest.json").read_text())
    tempo = float(man["narrator"]["tempo"])
    for i, (speed, gaps) in edits.items():
        s = man["segments"][i]
        stem = f"{i:03d}_{s['key']}"
        al = seg_dir / f"{stem}.alignment.json"
        if not (orig / al.name).exists():
            shutil.copy(al, orig / al.name)
        raw = seg_dir / f"{stem}.wav"
        dur = float(_run("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(raw)))
        k = tempo * speed
        pieces, pos = [], 0.0                       # (raw start, raw end, silence after, output s)
        marks = sorted(((t - s["start"]) * tempo, d) for t, d in gaps)
        for m, d in marks:
            half = max(0.0, -d) * k / 2
            pieces.append((pos, m - half, max(0.0, d)))
            pos = m + half
        pieces.append((pos, dur, 0.0))
        fc = [f"[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,atempo={k:.4f}" + (f",apad=pad_dur={g}" if g else "") + f"[p{n}]"
              for n, (a, b, g) in enumerate(pieces)]
        fc.append("".join(f"[p{n}]" for n in range(len(pieces))) + f"concat=n={len(pieces)}:v=0:a=1,afade=t=in:d=0.01,areverse,afade=t=in:d=0.03,areverse[o]")
        _run("ffmpeg", "-v", "error", "-y", "-i", str(raw), "-filter_complex", ";".join(fc), "-map", "[o]", "-ar", "44100", "-ac", "1",
             str(seg_dir / f"{stem}.t{tempo:g}.wav"))

        def out(x):                                  # raw time -> time in the new segment
            t = 0.0
            for a, b, g in pieces:
                if x <= b:
                    return t + max(0.0, x - a) / k
                t += (b - a) / k + g
            return t
        data = json.loads((orig / al.name).read_text())
        for key in ("character_start_times_seconds", "character_end_times_seconds"):
            data[key] = [out(x) * tempo for x in data[key]]
        al.write_text(json.dumps(data))
