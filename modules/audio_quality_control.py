"""Local audio QC with FFmpeg: duration, peaks/clipping, loudness, silences, pacing.

Works on any audio file FFmpeg can read. No network, no cost.
"""
from __future__ import annotations

import json
import re
import subprocess
from dataclasses import asdict, dataclass, field
from pathlib import Path

from modules.common import atomic_write_text, get_logger, now_iso, settings, write_json

log = get_logger("audio_qc")


@dataclass
class AudioIssue:
    severity: str  # critical | major | minor | info
    check: str
    message: str


@dataclass
class AudioQCReport:
    file: str
    checked_at: str
    duration_s: float
    sample_rate: int | None
    channels: int | None
    peak_dbfs: float | None
    rms_dbfs: float | None
    integrated_lufs: float | None
    true_peak_dbtp: float | None
    loudness_range_lu: float | None
    leading_silence_s: float
    trailing_silence_s: float
    internal_silences: list[dict]
    words: int | None
    words_per_minute: float | None
    passed: bool
    issues: list[AudioIssue] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


def _run_ffmpeg_filters(path: Path, filters: str) -> str:
    proc = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", filters, "-f", "null", "-"],
                          capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed on {path}: {proc.stderr[-400:]}")
    return proc.stderr


def probe(path: Path) -> dict:
    proc = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=sample_rate,channels,codec_name",
                           "-of", "json", str(path)], capture_output=True, text=True, check=True)
    data = json.loads(proc.stdout)
    st = (data.get("streams") or [{}])[0]
    return {"duration": float(data.get("format", {}).get("duration", 0) or 0),
            "sample_rate": int(st["sample_rate"]) if st.get("sample_rate") else None,
            "channels": st.get("channels"), "codec": st.get("codec_name")}


def analyze(path: Path, silence_db: float = -45, min_silence: float = 0.35) -> dict:
    """Loudness (EBU R128 via loudnorm), peak/RMS (astats), silences (silencedetect)."""
    err = _run_ffmpeg_filters(path, f"silencedetect=noise={silence_db}dB:d={min_silence},astats=metadata=0,"
                                    "loudnorm=print_format=json")
    out: dict = {}
    m = re.search(r"\{\s*\"input_i\".*?\}", err, re.DOTALL)
    if m:
        ln = json.loads(m.group(0))
        f = lambda k: (float(ln[k]) if ln.get(k) not in (None, "-inf", "inf") else None)  # noqa: E731
        out.update(integrated_lufs=f("input_i"), true_peak_dbtp=f("input_tp"), loudness_range_lu=f("input_lra"))
    overall = err.split("Overall")[-1] if "Overall" in err else err
    pk = re.search(r"Peak level dB:\s*(-?[\d.]+|-inf)", overall)
    rms = re.search(r"RMS level dB:\s*(-?[\d.]+|-inf)", overall)
    out["peak_dbfs"] = float(pk.group(1)) if pk and pk.group(1) != "-inf" else None
    out["rms_dbfs"] = float(rms.group(1)) if rms and rms.group(1) != "-inf" else None
    starts = [float(x) for x in re.findall(r"silence_start:\s*(-?[\d.]+)", err)]
    ends = re.findall(r"silence_end:\s*([\d.]+)\s*\|\s*silence_duration:\s*([\d.]+)", err)
    silences = []
    for i, s in enumerate(starts):
        if i < len(ends):
            silences.append({"start": max(0.0, s), "end": float(ends[i][0]), "duration": float(ends[i][1])})
        else:
            silences.append({"start": max(0.0, s), "end": None, "duration": None})  # runs to end of file
    out["silences"] = silences
    return out


def qc_audio(path: Path | str, expected_words: int | None = None, expect_pause_s: float = 0.0,
             cfg: dict | None = None) -> AudioQCReport:
    """Run all audio checks. ``expect_pause_s`` = longest deliberate [PAUSE] in the script."""
    path = Path(path)
    cfg = cfg or settings()["audio_qc"]
    issues: list[AudioIssue] = []
    if not path.exists() or path.stat().st_size == 0:
        return AudioQCReport(str(path), now_iso(), 0, None, None, None, None, None, None, None, 0, 0, [], expected_words,
                             None, False, [AudioIssue("critical", "missing", "Audio file is missing or empty.")])
    info = probe(path)
    dur = info["duration"]
    a = analyze(path, cfg.get("silence_threshold_db", -45))
    sil = a["silences"]
    lead = sil[0]["duration"] if sil and sil[0]["start"] <= 0.01 and sil[0]["duration"] else 0.0
    trail = 0.0
    if sil and (sil[-1]["end"] is None or abs((sil[-1]["end"] or 0) - dur) < 0.05):
        trail = dur - sil[-1]["start"]
    internal = [s for s in sil if s["start"] > 0.01 and s["end"] is not None and abs(s["end"] - dur) >= 0.05]

    if dur < 1.0:
        issues.append(AudioIssue("critical", "duration", f"Audio is only {dur:.2f}s long."))
    pk = a.get("peak_dbfs")
    if pk is not None and pk > cfg.get("clip_peak_dbfs", -0.3):
        issues.append(AudioIssue("major", "clipping", f"Peak at {pk:.2f} dBFS — possible clipping/distortion."))
    if a.get("rms_dbfs") is None or (a.get("rms_dbfs") or -99) < -50:
        issues.append(AudioIssue("critical", "silence", "Audio is silent or nearly silent."))
    lufs = a.get("integrated_lufs")
    target, tol = cfg.get("target_lufs", -16.0), cfg.get("lufs_tolerance", 3.0)
    if lufs is not None and abs(lufs - target) > tol:
        issues.append(AudioIssue("minor", "loudness", f"Integrated loudness {lufs:.1f} LUFS (target {target}±{tol}). "
                                                     "Will be normalized in mastering."))
    max_gap = max(cfg.get("max_internal_silence_s", 1.8), expect_pause_s + 0.6)
    for s in internal:
        if s["duration"] > max_gap:
            issues.append(AudioIssue("major", "unexpected_silence",
                                     f"{s['duration']:.2f}s silence at {s['start']:.2f}s (max expected {max_gap:.1f}s)."))
    if lead > 1.0:
        issues.append(AudioIssue("minor", "leading_silence", f"{lead:.2f}s of silence at the start."))
    if trail > 1.5:
        issues.append(AudioIssue("minor", "trailing_silence", f"{trail:.2f}s of silence at the end."))
    wpm = None
    if expected_words:
        # Narration pace convention: words over spoken duration including natural pauses
        # (only leading/trailing silence is excluded).
        speech_s = max(0.1, dur - lead - trail)
        wpm = round(expected_words / speech_s * 60, 1)
        lo, hi = cfg.get("wpm_range", [120, 175])
        if wpm < lo or wpm > hi:
            issues.append(AudioIssue("minor", "pacing", f"Pace is {wpm} words/min (expected {lo}–{hi})."))
    passed = not any(i.severity in ("critical", "major") for i in issues)
    return AudioQCReport(str(path), now_iso(), round(dur, 3), info["sample_rate"], info["channels"], pk,
                         a.get("rms_dbfs"), lufs, a.get("true_peak_dbtp"), a.get("loudness_range_lu"), round(lead, 3),
                         round(trail, 3), internal, expected_words, wpm, passed, issues)


def save_audio_report(report: AudioQCReport, out_base: Path) -> None:
    write_json(out_base.with_suffix(".json"), report.to_dict())
    lines = [f"# Audio QC — {Path(report.file).name}", "", f"- **Result:** {'PASS' if report.passed else 'FAIL'}",
             f"- Duration: {report.duration_s:.2f}s · Sample rate: {report.sample_rate} · Channels: {report.channels}",
             f"- Peak: {report.peak_dbfs} dBFS · RMS: {report.rms_dbfs} dBFS",
             f"- Loudness: {report.integrated_lufs} LUFS · True peak: {report.true_peak_dbtp} dBTP · LRA: {report.loudness_range_lu} LU",
             f"- Leading / trailing silence: {report.leading_silence_s}s / {report.trailing_silence_s}s",
             f"- Internal pauses: {len(report.internal_silences)} · Pace: {report.words_per_minute} wpm", "", "## Issues", ""]
    lines += [f"- **{i.severity}** `{i.check}` — {i.message}" for i in report.issues] or ["- none"]
    atomic_write_text(out_base.with_suffix(".md"), "\n".join(lines) + "\n")
