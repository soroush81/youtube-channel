"""Script writing: project creation, script prompt packets, structural validation.

A video project lives in ``data/projects/<video_id>/``:
  project.json            idea, status, history (checkpoint for recovery)
  research/               research_report.json / .md
  scripts/                script_v001.md (original), qc/ (corrected versions + QC reports)
  prompts/, responses/    LLM prompt packets (claude_code provider)
  audio/, visuals/, subtitles/, thumbnails/, exports/, reports/
"""
from __future__ import annotations

import json
from pathlib import Path

import yaml

from modules.common import CONFIG_DIR, channel_profile, get_logger, now_iso, path_for, read_json, save_version, settings, write_json
from modules.idea_generator import Idea
from modules.llm import PendingResponse, get_provider
from modules.script_format import Script, load_script, parse_script

log = get_logger("script_writer")

PROJECT_DIRS = ("research", "scripts", "prompts", "responses", "audio", "visuals", "subtitles", "thumbnails",
                "exports", "reports")


def project_dir(video_id: str) -> Path:
    return path_for("projects") / video_id


def create_project(idea: Idea, video_id: str | None = None) -> Path:
    vid = video_id or idea.id
    d = project_dir(vid)
    if (d / "project.json").exists():
        return d
    for sub in PROJECT_DIRS:
        (d / sub).mkdir(parents=True, exist_ok=True)
    write_json(d / "project.json", {"video_id": vid, "format": idea.format, "idea": idea.model_dump(),
                                    "stage": "IDEA", "created_at": now_iso(), "history": [
                                        {"ts": now_iso(), "stage": "IDEA", "event": "project created"}]})
    return d


def request_script(video_id: str, provider_name: str | None = None) -> Path | None:
    """Write (or fetch) the script for a project. Returns the saved script path, or None if pending."""
    d = project_dir(video_id)
    proj = read_json(d / "project.json")
    fmt = proj["format"]
    template = (CONFIG_DIR / "templates" / ("short.md" if fmt == "short" else "long_form.md")).read_text(encoding="utf-8")
    guide = (CONFIG_DIR / "american_english_style_guide.md").read_text(encoding="utf-8")
    standard = (CONFIG_DIR / "templates" / "writing_standard.md").read_text(encoding="utf-8")
    research = (d / "research" / "research_report.json")
    research_txt = research.read_text(encoding="utf-8") if research.exists() else "(no research report yet — write " \
                                                                                    "without research claims)"
    system = ("You are the head writer of The Human Side: an elite psychological storyteller and audience-retention "
              "strategist. You write original, cinematic, emotionally honest narration in natural American English "
              "that makes viewers recognise themselves and stay to the last second. You never imitate another "
              "creator's style and never invent facts.\n\nWRITING STANDARD (every script must meet it):\n" + standard
              + "\n\nCHANNEL PROFILE:\n" + yaml.safe_dump(channel_profile(), sort_keys=False)
              + "\n\nSTYLE GUIDE:\n" + guide)
    prompt = (template + "\n\n## The idea\n```json\n" + json.dumps(proj["idea"], indent=2) + "\n```\n\n"
              "## Research report (only these sources may be cited)\n```json\n" + research_txt + "\n```\n\n"
              f"Use `video_id: {video_id}` and `idea_id: {proj['idea']['id']}` in the front matter. "
              "First write the script brief (hooks, visuals, transitions, sound mood, duration, retention analysis, "
              "titles) as described in the writing standard, critique the draft against its checklist and rewrite "
              "weak sections. Return only the final script in the required Markdown format; save the brief to "
              "responses/script_brief.md.")
    try:
        res = get_provider(provider_name).complete("script", system, prompt, d, "md")
    except PendingResponse as p:
        print(f"Script prompt written: {p.prompt_path}\nSave the script to: {p.response_path}")
        return None
    path = save_version(d / "scripts", "script", res.text.strip() + "\n")
    proj["stage"] = "SCRIPT"
    proj["history"].append({"ts": now_iso(), "stage": "SCRIPT", "event": f"script saved {path.name}"})
    write_json(d / "project.json", proj)
    return path


def validate_structure(script: Script) -> list[dict]:
    """Check sections and length against the template for the script's format."""
    from modules.common import content_rules

    rules = content_rules()
    cfg = settings()["script"]
    wpm = cfg["words_per_minute"]
    probs = []
    expected = rules["short_structure"] if script.format == "short" else rules["long_form_structure"]
    missing = [s for s in expected if s not in script.sections]
    if missing:
        probs.append({"severity": "major", "message": f"Missing sections: {', '.join(missing)}"})
    order = [s for s in script.sections if s in expected]
    if order != [s for s in expected if s in order]:
        probs.append({"severity": "minor", "message": f"Section order differs from template: {order}"})
    secs = script.estimated_seconds(wpm)
    if script.format == "short":
        lo, hi = cfg["short"]["min_seconds"], cfg["short"]["max_seconds"]
    else:
        lo, hi = cfg["long_form"]["min_minutes"] * 60, cfg["long_form"]["max_minutes"] * 60
    if not lo <= secs <= hi:
        probs.append({"severity": "major", "message": f"Estimated length {secs/60:.1f} min outside {lo/60:.1f}–{hi/60:.1f} min"})
    if script.paragraphs:
        hook_words = sum(p.word_count for p in script.paragraphs if p.section == "HOOK")
        if hook_words > 45:
            probs.append({"severity": "minor", "message": f"Hook is {hook_words} words (aim for 15–40)."})
    return probs
