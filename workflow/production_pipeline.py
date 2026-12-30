"""Production pipeline for one video project, with checkpoints and human gates.

Stages (recorded in project.json; every stage can be re-run, finished work is reused):

  IDEA -> RESEARCH -> SCRIPT -> ENGLISH_QC -> [SCRIPT approval] -> NARRATION -> AUDIO_QC
       -> VISUALS -> ASSEMBLY -> SUBTITLES+METADATA -> FINAL_QC -> PREVIEW -> [FINAL approval]

Gates are enforced here: narration refuses to run without a valid SCRIPT approval (the
approved file must be unchanged), and FINAL approval requires a passing final QC.
"""
from __future__ import annotations

import json
import shutil
from dataclasses import asdict
from pathlib import Path

from modules.audio_quality_control import qc_audio, save_audio_report
from modules.common import get_logger, now_iso, read_json, write_json
from modules.english_quality_control import STATUS_READY, run_english_qc
from modules.final_quality_control import run_final_qc
from modules.narration import generate as generate_narration, manifest_from_single_take, narrator
from modules.research_assistant import load_report, validate_research, write_report_markdown
from modules.script_format import load_script
from modules.script_writer import project_dir
from modules.subtitle_generator import Word, build_cues, validate_cues, write_subtitles
from modules.thumbnail_generator import render_thumbnail
from modules.video_editor import render_video
from modules.visual_asset_manager import build_visuals
from modules.youtube_metadata import write_metadata
from workflow.approval_manager import ApprovalManager

log = get_logger("pipeline")


class GateError(RuntimeError):
    """A human approval gate has not been passed."""


class Project:
    def __init__(self, video_id: str):
        self.id = video_id
        self.dir = project_dir(video_id)
        if not (self.dir / "project.json").exists():
            raise FileNotFoundError(f"No project {video_id}. Create one with: python main.py project new <idea_id>")
        self.data = read_json(self.dir / "project.json")
        self.approvals = ApprovalManager(self.dir)

    def checkpoint(self, stage: str, event: str, **extra) -> None:
        self.data["stage"] = stage
        self.data.setdefault("history", []).append({"ts": now_iso(), "stage": stage, "event": event, **extra})
        write_json(self.dir / "project.json", self.data)

    # ------------------------------------------------------------ scripts
    def latest_script(self) -> Path:
        qc_dir = self.dir / "scripts" / "qc"
        cands = (list(qc_dir.glob("script_v*.edited_v*.md")) + list(qc_dir.glob("script_v*.corrected_v*.md"))
                 + list((self.dir / "scripts").glob("script_v*.md")))
        if not cands:
            raise FileNotFoundError("No script yet. Run: python main.py pipeline script <id>")
        return max(cands, key=lambda p: p.stat().st_mtime_ns)  # newest version wins, wherever it was written

    def approved_script(self) -> Path:
        if not self.approvals.is_approved("SCRIPT"):
            raise GateError("The script has not been approved (or changed after approval). "
                            "Run: python main.py pipeline approve-script <id> --by <your name>")
        return Path(self.approvals.data["approvals"]["SCRIPT"]["artifact"])

    # ------------------------------------------------------------ stages
    def research_check(self) -> list[dict]:
        script = load_script(self.latest_script())
        report = load_report(self.dir / "research" / "research_report.json")
        problems = validate_research(script, report)
        write_json(self.dir / "research" / "validation.json", problems)
        if report:
            write_report_markdown(report, self.dir / "research" / "research_report.md", problems)
        self.checkpoint("RESEARCH", f"validated: {sum(p['severity'] == 'critical' for p in problems)} critical")
        return problems

    def english_qc(self, editor_review: Path | None = None, revisions_applied: bool = False):
        path = self.latest_script()
        report, corrected = run_english_qc(path, self.dir / "scripts" / "qc", editor_review, True, revisions_applied)
        self.checkpoint("ENGLISH_QC", f"{report.status}", script=str(corrected or path))
        return report, corrected or path

    def approve_script(self, by: str, notes: str = "") -> dict:
        qc = read_json(self.dir / "scripts" / "qc" / "english_qc_report.json")
        if not qc or qc["status"] != STATUS_READY:
            raise GateError(f"English QC must be {STATUS_READY} first (now: {qc and qc['status']}).")
        research = read_json(self.dir / "research" / "validation.json")
        if research is None or any(p["severity"] == "critical" for p in research):
            raise GateError("Research validation missing or has critical problems.")
        path = Path(qc["script_path"])
        rec = self.approvals.approve("SCRIPT", by, path, notes)
        self.checkpoint("SCRIPT_APPROVED", f"approved by {by}", script=str(path))
        return rec

    def narrate(self, approve_cost: bool = False, tempo: float | None = None) -> Path:
        approved = Path(self.approved_script())
        versions = sorted((self.dir / "scripts").glob("script_v*.md"))
        if versions and versions[-1].name != approved.name:
            # 2026-12-13, video 9: a failed approve-script left v003 approved and narrate paid to re-record old text.
            raise GateError(f"Newest script is {versions[-1].name} but the approved one is {approved.name}: approve "
                            f"the new version first (no TTS spent).")
        script = load_script(approved)
        tempo = tempo if tempo is not None else self.data.get("narration_tempo")
        manifest = generate_narration(script, self.dir / "audio", approve=approve_cost, tempo=tempo,
                                       segment_tempos=self.data.get("segment_tempos"), phone_segments=self.data.get("phone_segments"))
        self._audio_qc(json.loads(Path(manifest).read_text()))
        return manifest

    def narrate_from_take(self, wav: Path, alignment: Path | None, tempo: float | None = None) -> Path:
        """Use an existing take (e.g. the approved voice-test sample) instead of new API calls."""
        script = load_script(self.approved_script())
        manifest = manifest_from_single_take(script, wav, read_json(alignment) if alignment else None,
                                             self.dir / "audio", tempo or float(narrator().get("post_tempo", 1.0)))
        self._audio_qc(json.loads(Path(manifest).read_text()))
        return manifest

    def _audio_qc(self, manifest: dict) -> None:
        longest_pause = max([s["pause_after"] for s in manifest["segments"]] or [0]) + 0.45
        q = qc_audio(Path(manifest["audio"]), expected_words=len(manifest["words"]), expect_pause_s=longest_pause)
        save_audio_report(q, self.dir / "reports" / "audio_qc")
        self.checkpoint("AUDIO_QC", "PASS" if q.passed else "FAIL", duration=q.duration_s)
        if not q.passed:
            raise RuntimeError(f"Audio QC failed: {[i.message for i in q.issues]}")

    def produce(self, aspect: str = "16:9", final: bool = False, burn_captions: bool | None = None,
                thumbnail_text: str | None = None, thumbnail_image: str | None = None,
                thumbnail_subject: tuple[float, float] | None = None) -> dict:
        script = load_script(self.approved_script())
        manifest = read_json(self.dir / "audio" / "manifest.json")
        if not manifest:
            raise RuntimeError("No narration yet. Run the narration stage first.")
        # Subtitles
        cues = build_cues([Word(**w) for w in manifest["words"]])
        sub_issues = validate_cues(cues, manifest["duration"])
        write_subtitles(cues, self.dir / "subtitles")
        self.checkpoint("SUBTITLES", f"{len(cues)} cues, {len(sub_issues)} issues")
        # Visuals
        scenes, storyboard = build_visuals(script, manifest, self.dir / "visuals", aspect)
        self.checkpoint("VISUALS", f"{len(scenes)} scenes", storyboard=str(storyboard))
        # Assembly
        burn = True if burn_captions is None else burn_captions   # word captions on Shorts and long videos (owner, 2026-12-19)
        snd = read_json(self.dir / "audio" / "soundtrack.json")      # optional original sound bed (file, gain, source, license)
        music = dict(snd, file=self.dir / "audio" / snd["file"]) if snd else None
        tag = f"{'final' if final else 'preview'}_{aspect.replace(':', 'x')}"
        video = render_video(scenes, Path(manifest["audio"]), self.dir / "exports" / f"{self.id}_{tag}.mp4", aspect,
                             preview=not final, captions=manifest["words"] if burn else None, music=music,
                             work_dir=self.dir / "exports" / f"_work_{tag}")
        # scene clips are kept as a cache (exports/_work_*) so later fixes only re-render what changed
        self.checkpoint("ASSEMBLY", f"rendered {video.name}")
        # Metadata (needs the LLM/editor response; optional at preview time)
        meta_resp = self.dir / "responses" / "metadata.json"
        if meta_resp.exists():
            from modules.llm import extract_json
            (self.dir / "metadata").mkdir(exist_ok=True)
            meta, _ = write_metadata(extract_json(meta_resp.read_text(encoding="utf-8")), manifest, script,
                                     self.dir / "metadata")
            thumbnail_text = thumbnail_text or meta.get("thumbnail_text")
        if thumbnail_text:
            hero = next((sc for sc in scenes if sc.key_text), scenes[0])  # the emotional key moment
            illus = hero.motif == "illustration"
            motif = "solitary" if illus or hero.motif == "dawn" else hero.motif
            bg = (self.dir / "visuals" / thumbnail_image) if thumbnail_image else (Path(hero.asset) if illus else None)
            rep = render_thumbnail(thumbnail_text, motif, hero.seed, self.dir / "thumbnails" / "thumbnail.jpg",
                                   accent_word=thumbnail_text.split()[0], background=bg,
                                   subject=thumbnail_subject if thumbnail_image else None)
            write_json(self.dir / "thumbnails" / "thumbnail_report.json", rep)
        # Final QC
        report = run_final_qc(self.dir, video, aspect, final=final)
        self.checkpoint("FINAL_QC", report["result"], video=str(video))
        return {"video": str(video), "storyboard": str(storyboard), "final_qc": report}

    def approve_final(self, by: str, video: Path, notes: str = "") -> dict:
        qc = read_json(self.dir / "reports" / "final_qc.json")
        if not qc or qc["result"] != "PASS" or qc["mode"] != "final":
            raise GateError("A passing final-mode QC report is required before final approval.")
        rec = self.approvals.approve("FINAL", by, video, notes)
        self.checkpoint("FINAL_APPROVED", f"approved by {by}")
        return rec

    def status(self) -> dict:
        return {"video_id": self.id, "stage": self.data.get("stage"),
                "approvals": {g: self.approvals.is_approved(g) for g in ("SCRIPT", "VOICE", "FINAL")},
                "history": self.data.get("history", [])[-8:]}
