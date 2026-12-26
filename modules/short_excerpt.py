"""Build a Short from an approved long video, reusing its mastered narration (no new TTS cost).

Clips are cut from the long video's narration.wav at word boundaries (word timings from its
manifest), joined with the same breath gap, and written as a new project manifest whose
segments and words line up with a script made of exactly the spoken words.
"""
from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

from PIL import Image

from modules.common import now_iso, read_json, write_json
from modules.illustration_kit import render_svg

GAP = 0.45     # same breath between paragraphs as the long videos
LEAD = 0.12    # audio kept before the first word / after the last word of each clip
TAIL = 0.30
END_HOLD = 1.0  # seconds of silence after the last word


def _ff(*a: str) -> None:
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)


def build_excerpt_audio(src: Path, dst: Path, clips: list[tuple], title: str, gap: float = GAP,
                        end_pad: float | None = None) -> list[str]:
    """clips: (source paragraph index, first word, end word (exclusive) or None, section[, other source dir]).
    The optional 5th item takes that clip from another project dir (e.g. a newly recorded cold-open line).
    gap: silence between clips; end_pad: silent hold at the end (default END_HOLD).
    Returns the spoken text of each clip (for the Short's script)."""
    cache: dict = {}

    def load(d: Path):
        if d not in cache:
            cache[d] = (read_json(d / "audio" / "manifest.json"), d / "audio" / "narration.wav")
        return cache[d]
    audio = dst / "audio"
    (audio / "parts").mkdir(parents=True, exist_ok=True)
    parts, segs, words, texts, t = [], [], [], [], 0.0
    gap_wav = audio / "parts" / "gap.wav"
    _ff("-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", str(gap), str(gap_wav))
    for i, clip in enumerate(clips):
        pi, first, last, section = clip[:4]
        m, src_wav = load(clip[4] if len(clip) > 4 else src)
        allw = [w for w in m["words"] if w["paragraph"] == pi]
        pw = allw[first:last]
        prev_end = max([w["end"] for w in m["words"] if w["end"] <= pw[0]["start"]] or [0.0])
        nxt = [w["start"] for w in m["words"] if w["start"] >= pw[-1]["end"]]
        a = max(pw[0]["start"] - LEAD, (prev_end + pw[0]["start"]) / 2)
        b = pw[-1]["end"] + TAIL if not nxt else min(pw[-1]["end"] + TAIL, (pw[-1]["end"] + nxt[0]) / 2)
        part = audio / "parts" / f"{i}.wav"
        _ff("-i", str(src_wav), "-af", f"atrim={a:.3f}:{b:.3f},asetpts=N/SR/TB,afade=t=in:d=0.02,"
                                         f"areverse,afade=t=in:d=0.08,areverse", str(part))
        parts.append(part)
        text = " ".join(w["text"] for w in pw)
        texts.append(text[0].upper() + text[1:])
        words += [{"text": w["text"], "start": round(w["start"] - a + t, 3), "end": round(w["end"] - a + t, 3),
                   "paragraph": i} for w in pw]
        segs.append({"index": i, "section": section, "start": round(t + pw[0]["start"] - a, 3),
                     "end": round(t + pw[-1]["end"] - a, 3), "pause_after": 0.0, "display_text": text,
                     "tts_text": text, "key": f"excerpt:{pi}:{first}:{last}"})
        t += b - a
        if i < len(clips) - 1:
            parts.append(gap_wav)
            t += gap
    hold = audio / "parts" / "hold.wav"  # short hold on the last image, so the last caption never outlasts the audio
    _ff("-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", str(END_HOLD if end_pad is None else end_pad), str(hold))
    parts.append(hold)
    lst = audio / "parts" / "concat.txt"
    lst.write_text("".join(f"file '{p.resolve()}'\n" for p in parts), encoding="utf-8")
    _ff("-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(audio / "narration.wav"))
    _ff("-i", str(audio / "narration.wav"), "-c:a", "libmp3lame", "-b:a", "192k", str(audio / "narration.mp3"))
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                str(audio / "narration.wav")], capture_output=True, text=True).stdout)
    write_json(audio / "manifest.json", {
        "created_at": now_iso(), "script_title": title, "format": "short",
        "narrator": {**m["narrator"], "source": f"excerpt of {src.name}/audio/narration.wav"},
        "duration": round(dur, 3), "audio": str(audio / "narration.wav"), "segments": segs, "words": words})
    return texts


def vertical_from(svg: str, out: Path, center_x: float = 0.5) -> None:
    """Render a 16:9 SVG at 4K and crop a sharp 9:16 window around ``center_x`` (0–1)."""
    with tempfile.TemporaryDirectory() as tmp:
        big = render_svg(svg, Path(tmp) / "big.png", 3840, 2160)
        im = Image.open(big).convert("RGB")
    cw = round(im.height * 9 / 16)
    left = int(min(max(0, im.width * center_x - cw / 2), im.width - cw))
    im.crop((left, 0, left + cw, im.height)).resize((1080, 1920), Image.LANCZOS).save(out)


def new_short_project(src: Path, dst: Path, video_id: str, working_title: str) -> None:
    dst.mkdir(parents=True, exist_ok=True)
    if not (dst / "project.json").exists():
        s = read_json(src / "project.json")
        idea = {**s["idea"], "id": video_id, "working_title": working_title, "format": "short",
                "estimated_minutes": 1.0, "originality_notes": "Cut-down of the long video; reuses its narration."}
        write_json(dst / "project.json", {"video_id": video_id, "format": "short", "idea": idea, "stage": "SCRIPT",
                                          "created_at": now_iso(), "source_video": src.name, "history": []})
    (dst / "research").mkdir(exist_ok=True)
    for f in ("research_report.json", "research_report.md"):
        if (src / "research" / f).exists():
            (dst / "research" / f).write_bytes((src / "research" / f).read_bytes())
