"""Final quality control: the last automated gate before human approval.

Checks content, language, audio, video, subtitles, rights/policy, metadata, approvals, and
cost, and writes a pass/fail report. Any critical issue -> FAIL (cannot proceed to publishing).
Human items that software cannot judge are listed as a checklist, never auto-ticked.
"""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

from modules.audio_quality_control import qc_audio
from modules.common import atomic_write_text, get_logger, now_iso, read_json, write_json
from modules.subtitle_generator import parse_srt, validate_cues

log = get_logger("final_qc")

EXPECTED = {"16:9": (1920, 1080), "9:16": (1080, 1920)}

HUMAN_CHECKLIST = [
    "Watched the full video once without pausing — it is meaningful, not filler.",
    "The story and insight are original; nothing imitates another creator.",
    "Every research claim matches its source; nothing is overstated.",
    "Narration pronunciation is correct throughout (names, terms, heteronyms).",
    "Visuals support the emotion of each moment; nothing feels repetitive.",
    "Title, thumbnail and description are honest about what the video delivers.",
    "Decided on YouTube's 'altered or synthetic content' (AI use) setting.",
    "Legal: every 'major' item in reports/compliance.md was reviewed and is fine in context (or fixed).",
    "Legal: no real private person is identifiable; real people named are cited researchers, described accurately.",
    "Legal: nothing copied (images, music, lyrics, long quotes, brand characters); all assets are original or licensed.",
    "Policy: no graphic violence, self-harm detail, sexual content, hate or medical advice; sensitive topics have the care line.",
]


def _probe(path: Path) -> dict:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                          "stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate:format=duration",
                          "-of", "json", str(path)], capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def _detect(path: Path, vf: str, pattern: str) -> list[tuple[float, float]]:
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-vf", vf, "-an", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return [(float(a), float(b)) for a, b in re.findall(pattern, err)]


def check_video(video: Path, aspect: str, expected_duration: float | None, final: bool) -> tuple[list[dict], dict]:
    issues: list[dict] = []
    if not video.exists():
        return [{"severity": "critical", "area": "video", "message": "Video file missing"}], {}
    info = _probe(video)
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    dur = float(info["format"]["duration"])
    facts = {"duration": dur, "width": v and v["width"], "height": v and v["height"],
             "fps": v and v["r_frame_rate"], "video_codec": v and v["codec_name"], "audio_codec": a and a["codec_name"]}
    if not v or not a:
        issues.append({"severity": "critical", "area": "video", "message": "Missing video or audio stream"})
        return issues, facts
    ew, eh = EXPECTED[aspect]
    if final and (v["width"], v["height"]) != (ew, eh):
        issues.append({"severity": "critical", "area": "video", "message": f"Resolution {v['width']}x{v['height']}, expected {ew}x{eh}"})
    if abs(v["width"] / v["height"] - ew / eh) > 0.01:
        issues.append({"severity": "critical", "area": "video", "message": "Wrong aspect ratio"})
    if expected_duration and abs(dur - expected_duration) > 0.5:
        issues.append({"severity": "major", "area": "sync", "message": f"Video {dur:.2f}s vs narration {expected_duration:.2f}s"})
    blacks = _detect(video, "blackdetect=d=0.4:pic_th=0.97:pix_th=0.06",
                     r"black_start:([\d.]+)\s+black_end:([\d.]+)")
    # Intentional: fade in at the start and fade out at the end
    unexpected = [b for b in blacks if b[0] > 1.0 and b[1] < dur - 1.5]
    if unexpected:
        issues.append({"severity": "major", "area": "video",
                       "message": f"Black frames at {', '.join(f'{s:.1f}–{e:.1f}s' for s, e in unexpected)}"})
    facts["black_segments"] = blacks
    return issues, facts


def run_final_qc(project_dir: Path, video: Path, aspect: str = "16:9", final: bool = True) -> dict:
    project_dir = Path(project_dir)
    issues: list[dict] = []
    manifest = read_json(project_dir / "audio" / "manifest.json") or {}
    # Language & content
    eqc = read_json(project_dir / "scripts" / "qc" / "english_qc_report.json")
    if not eqc:
        issues.append({"severity": "critical", "area": "language", "message": "No English QC report"})
    elif eqc["status"] not in ("READY_FOR_HUMAN_APPROVAL",):
        sev = "critical" if eqc["status"] == "BLOCKED" else "major"
        issues.append({"severity": sev, "area": "language", "message": f"English QC status is {eqc['status']}"})
    research = read_json(project_dir / "research" / "validation.json")
    if research is None:
        issues.append({"severity": "major", "area": "content", "message": "Research validation not recorded"})
    else:
        for p in research:
            if p["severity"] == "critical":
                issues.append({"severity": "critical", "area": "content", "message": p["message"]})
    # Audio
    audio = Path(manifest.get("audio", project_dir / "audio" / "narration.wav"))
    # scripted [PAUSE] silences + the paragraph gap are intentional, not defects
    longest_pause = max([seg.get("pause_after", 0) for seg in manifest.get("segments", [])] or [0]) + 0.45
    aq = qc_audio(audio, expected_words=len(manifest.get("words", [])) or None, expect_pause_s=longest_pause)
    for i in aq.issues:
        if i.check != "loudness" or i.severity != "minor":
            issues.append({"severity": i.severity, "area": "audio", "message": i.message})
    # Video
    vi, facts = check_video(Path(video), aspect, manifest.get("duration"), final)
    issues += vi
    # Subtitles
    srt = project_dir / "subtitles" / "subtitles.en.srt"
    if not srt.exists():
        issues.append({"severity": "major", "area": "subtitles", "message": "SRT missing"})
    else:
        for s in validate_cues(parse_srt(srt.read_text(encoding="utf-8")), manifest.get("duration")):
            issues.append({**s, "area": "subtitles", "message": f"cue {s['cue']}: {s['message']}"})
    # Rights
    assets = read_json(project_dir / "visuals" / "assets.json", []) or []
    if not assets:
        issues.append({"severity": "major", "area": "rights", "message": "No asset registry"})
    for a in assets:
        if not a.get("license") or not a.get("source"):
            issues.append({"severity": "critical", "area": "rights", "message": f"No license/source for {a['id']}"})
    # Metadata
    meta = read_json(project_dir / "metadata" / "metadata.json")
    if not meta:
        issues.append({"severity": "major", "area": "metadata", "message": "Metadata not generated"})
    else:
        for m in meta.get("validation", []):
            issues.append({**m, "area": "metadata"})
    thumb = read_json(project_dir / "thumbnails" / "thumbnail_report.json")
    if not thumb:
        issues.append({"severity": "minor", "area": "thumbnail", "message": "No thumbnail report"})
    elif not thumb.get("passed"):
        for t in thumb.get("issues", []):
            issues.append({"severity": "minor", "area": "thumbnail", "message": t})
    # Legal / platform compliance (copyright, Community Guidelines, ads, trademarks, people, disclosure)
    from modules.compliance_check import check_project
    comp = check_project(project_dir)
    for c in comp["issues"]:
        issues.append({"severity": c["severity"], "area": f"compliance:{c['area']}", "message": c["message"]})
    # Approvals & cost
    approvals = (read_json(project_dir / "approvals.json", {}) or {}).get("approvals", {})
    if "SCRIPT" not in approvals:
        issues.append({"severity": "critical", "area": "approval", "message": "Script was not approved by a human"})
    costs = read_json(project_dir / "costs.json", {}) or {}
    spent = round(sum(e["usd"] for e in costs.get("entries", []) if e["kind"] == "actual"), 4)
    crit = [i for i in issues if i["severity"] == "critical"]
    report = {
        "checked_at": now_iso(), "video": str(video), "aspect": aspect, "mode": "final" if final else "preview",
        "result": "FAIL" if crit else "PASS", "issues": issues, "video_facts": facts,
        "audio": {"duration": aq.duration_s, "lufs": aq.integrated_lufs, "peak": aq.peak_dbfs, "passed": aq.passed},
        "estimated_duration_min": round((manifest.get("duration") or 0) / 60, 2),
        "production_cost_usd": spent, "assets": [{"id": a["id"], "license": a["license"]} for a in assets],
        "human_checklist": HUMAN_CHECKLIST,
        "approval_status": "FINAL approved" if "FINAL" in approvals else "awaiting human approval",
    }
    write_json(project_dir / "reports" / "final_qc.json", report)
    md = [f"# Final QC — {'PASS' if not crit else 'FAIL'}", "", f"- Video: `{video}` ({aspect}, {report['mode']})",
          f"- Duration: {report['estimated_duration_min']} min · Production cost: ${spent:.2f}",
          f"- Approval: {report['approval_status']}", "", "## Issues", ""]
    md += [f"- **{i['severity']}** [{i['area']}] {i['message']}" for i in issues] or ["- none"]
    md += ["", "## Human checklist (not automated)", ""] + [f"- [ ] {c}" for c in HUMAN_CHECKLIST]
    md += ["", "## Assets", ""] + [f"- {a['id']}: {a['license']}" for a in assets]
    atomic_write_text(project_dir / "reports" / "final_qc.md", "\n".join(md) + "\n")
    return report
