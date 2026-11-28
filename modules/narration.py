"""Full narration production with the approved narrator (config/narrator.yaml).

* One ElevenLabs request per script paragraph, so any paragraph can be regenerated alone.
* Segments are cached by a hash of (voice, model, settings, tts text): re-running only
  pays for paragraphs that changed or were deleted. This is also crash recovery.
* All uncached segments are estimated first and require explicit cost approval.
* Post-processing: tempo (atempo, pitch preserved), short edge fades, paragraph gaps plus
  scripted [PAUSE] silences, loudness mastering to the narrator target.
* Output: narration.wav (master), narration.mp3 (delivery), manifest.json with segment and
  word timings (used by subtitles, visuals and chapters).
"""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

from modules.common import CONFIG_DIR, atomic_write_bytes, get_logger, load_yaml, now_iso, read_json, write_json
from modules.cost_tracker import CostTracker, estimate_elevenlabs
from modules.elevenlabs_client import ElevenLabsClient, apply_pronunciation_aliases, to_wav_bytes, wav_to_mp3
from modules.script_format import Script
from modules.subtitle_generator import Word, map_to_display, proportional_words, words_from_alignment

log = get_logger("narration")

PARAGRAPH_GAP_S = 0.45      # natural breath between paragraphs, before any scripted [PAUSE]
SAMPLE_RATE = 44100


def narrator() -> dict:
    return load_yaml("narrator.yaml")


def _pron() -> dict:
    return json.loads((CONFIG_DIR / "pronunciation_dictionary.json").read_text(encoding="utf-8"))


def segment_key(voice_id: str, model_id: str, settings: dict, text: str) -> str:
    blob = json.dumps([voice_id, model_id, settings, text], sort_keys=True).encode()
    return hashlib.sha256(blob).hexdigest()[:16]


def plan_segments(script: Script, out_dir: Path) -> list[dict]:
    n = narrator()
    pron = _pron()
    segs = []
    for p in script.paragraphs:
        tts, applied = apply_pronunciation_aliases(p.tts_text, pron)
        key = segment_key(n["voice"]["voice_id"], n["model_id"], n["voice_settings"], tts)
        segs.append({"index": p.index, "section": p.section, "display_text": p.text, "tts_text": tts,
                     "aliases": applied, "pause_after": p.pause_after, "key": key,
                     "cached": (out_dir / "segments" / f"{p.index:03d}_{key}.wav").exists()})
    return segs


def estimate(script: Script, out_dir: Path) -> dict:
    segs = plan_segments(script, out_dir)
    todo = [s for s in segs if not s["cached"]]
    chars = sum(len(s["tts_text"]) for s in todo)
    est = estimate_elevenlabs(chars, narrator()["model_id"])
    return {"segments": len(segs), "to_generate": len(todo), "characters": chars, "credits": est.credits,
            "usd": est.usd, "describe": est.describe()}


def _ffmpeg(*args: str) -> None:
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


def _duration(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def generate(script: Script, out_dir: Path, approve: bool = False, client: ElevenLabsClient | None = None,
             tracker: CostTracker | None = None, tempo: float | None = None) -> Path:
    """Generate (or reuse) all segments, assemble and master. Returns manifest path.

    ``tempo`` overrides the narrator's post_tempo for this project (applied after generation, so
    trying another tempo later costs nothing: the raw segments are reused).
    """
    out_dir = Path(out_dir)
    seg_dir = out_dir / "segments"
    seg_dir.mkdir(parents=True, exist_ok=True)
    n = narrator()
    tempo = float(tempo if tempo is not None else n.get("post_tempo", 1.0))
    segs = plan_segments(script, out_dir)
    todo = [s for s in segs if not s["cached"]]
    if todo:
        est = estimate(script, out_dir)
        tracker = tracker or CostTracker(out_dir.parent / "costs.json", approve=approve)
        tracker.require_approval("elevenlabs", f"Narration: {est['to_generate']} segments, {est['characters']:,} "
                                               f"characters ({n['model_id']})", est["usd"])
        client = client or ElevenLabsClient()
    for s in segs:
        raw = seg_dir / f"{s['index']:03d}_{s['key']}.wav"
        align_path = seg_dir / f"{s['index']:03d}_{s['key']}.alignment.json"
        if not raw.exists():
            res = client.text_to_speech(n["voice"]["voice_id"], s["tts_text"], n["model_id"], n["voice_settings"],
                                        with_timestamps=True)
            atomic_write_bytes(raw, to_wav_bytes(res))
            if res.alignment:
                write_json(align_path, res.alignment)
            billed = res.character_cost or len(s["tts_text"])
            tracker.record("elevenlabs", f"narration ¶{s['index'] + 1}", estimate_elevenlabs(billed, "default").usd,
                           units=billed, unit_name="credits")
            log.info("Generated segment %s (%s credits)", s["index"], billed)
        # tempo + gentle 10 ms edge fades to avoid clicks at joins
        proc = seg_dir / f"{s['index']:03d}_{s['key']}.t{tempo:g}.wav"
        if not proc.exists():
            _ffmpeg("-i", str(raw), "-af", f"atempo={tempo},afade=t=in:d=0.01,areverse,afade=t=in:d=0.03,areverse",
                    "-ar", str(SAMPLE_RATE), "-ac", "1", str(proc))
        s["processed"] = str(proc)
        s["alignment"] = str(align_path) if align_path.exists() else None
    return assemble(script, segs, out_dir, tempo)


def assemble(script: Script, segs: list[dict], out_dir: Path, tempo: float = 1.0) -> Path:
    """Concatenate processed segments with gaps/pauses, master loudness, write manifest."""
    out_dir = Path(out_dir)
    n = narrator()
    parts, t, timeline = [], 0.0, []
    silence_cache: dict[float, Path] = {}

    def silence(d: float) -> Path:
        d = round(d, 3)
        if d not in silence_cache:
            p = out_dir / "segments" / f"silence_{d:.3f}.wav"
            _ffmpeg("-f", "lavfi", "-i", f"anullsrc=r={SAMPLE_RATE}:cl=mono", "-t", f"{d}", str(p))
            silence_cache[d] = p
        return silence_cache[d]

    all_words: list[Word] = []
    for i, s in enumerate(segs):
        dur = _duration(Path(s["processed"]))
        para = script.paragraphs[s["index"]]
        display = [(w, s["index"]) for w in para.text.split()]
        if s.get("alignment"):
            tw = words_from_alignment(read_json(Path(s["alignment"])), time_scale=1 / tempo, offset=t)
            words = map_to_display(tw, display)
        else:
            words = proportional_words(display, t, t + dur)
        all_words += words
        parts.append(Path(s["processed"]))
        timeline.append({"index": s["index"], "section": s["section"], "start": round(t, 3),
                         "end": round(t + dur, 3), "pause_after": s["pause_after"], "display_text": s["display_text"],
                         "tts_text": s["tts_text"], "key": s["key"]})
        t += dur
        if i < len(segs) - 1:
            gap = PARAGRAPH_GAP_S + float(s["pause_after"])
            parts.append(silence(gap))
            t += gap
        elif s["pause_after"]:
            parts.append(silence(float(s["pause_after"])))
            t += float(s["pause_after"])
    concat_list = out_dir / "segments" / "concat.txt"
    concat_list.write_text("".join(f"file '{p.resolve()}'\n" for p in parts), encoding="utf-8")
    raw = out_dir / "narration_raw.wav"
    _ffmpeg("-f", "concat", "-safe", "0", "-i", str(concat_list), "-c", "copy", str(raw))
    master = out_dir / "narration.wav"
    m = n.get("mastering", {})
    _ffmpeg("-i", str(raw), "-af", f"loudnorm=I={m.get('target_lufs', -16)}:TP={m.get('true_peak_db', -1.5)}:LRA=11",
            "-ar", str(SAMPLE_RATE), "-ac", "1", str(master))
    wav_to_mp3(master, out_dir / "narration.mp3")
    manifest = {"created_at": now_iso(), "script_title": script.title, "format": script.format,
                "narrator": {"voice_id": n["voice"]["voice_id"], "model_id": n["model_id"], "tempo": tempo},
                "duration": round(_duration(master), 3), "audio": str(master), "segments": timeline,
                "words": [w.__dict__ for w in all_words]}
    return write_json(out_dir / "manifest.json", manifest)


def manifest_from_single_take(script: Script, wav: Path, alignment: dict | None, out_dir: Path,
                              tempo: float = 1.0) -> Path:
    """Build a manifest from one pre-generated take (e.g. the approved voice sample).

    Applies tempo + mastering and derives paragraph timings from word timings. Free: no API calls.
    """
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    m = narrator().get("mastering", {})
    master = out_dir / "narration.wav"
    _ffmpeg("-i", str(wav), "-af", f"atempo={tempo},loudnorm=I={m.get('target_lufs', -16)}:"
                                   f"TP={m.get('true_peak_db', -1.5)}:LRA=11", "-ar", str(SAMPLE_RATE), "-ac", "1",
            str(master))
    wav_to_mp3(master, out_dir / "narration.mp3")
    dur = _duration(master)
    display = [(w, p.index) for p in script.paragraphs for w in p.text.split()]
    words = (map_to_display(words_from_alignment(alignment, time_scale=1 / tempo), display) if alignment
             else proportional_words(display, 0.0, dur))
    timeline = []
    for p in script.paragraphs:
        pw = [w for w in words if w.paragraph == p.index]
        timeline.append({"index": p.index, "section": p.section, "start": round(pw[0].start, 3),
                         "end": round(pw[-1].end, 3), "pause_after": p.pause_after, "display_text": p.text,
                         "tts_text": p.tts_text, "key": None})
    manifest = {"created_at": now_iso(), "script_title": script.title, "format": script.format,
                "narrator": {**{k: narrator()[k] for k in ("model_id",)}, "voice_id": narrator()["voice"]["voice_id"],
                             "tempo": tempo, "source": str(wav)},
                "duration": round(dur, 3), "audio": str(master), "segments": timeline,
                "words": [w.__dict__ for w in words]}
    return write_json(out_dir / "manifest.json", manifest)
