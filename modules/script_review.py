"""Editor review: the judgment layer on top of the rule-based English QC.

A native-level American English editor (an LLM through modules/llm.py, or a human)
reviews the script for what rules cannot judge: natural phrasing, rhythm, tone, and
whether a sentence sounds translated. The editor must not change meaning.

Workflow:
1. ``request_editor_review(script, qc_report, workdir)`` writes the prompt (claude_code
   provider) or calls the API (anthropic provider).
2. The response is JSON (schema below), saved as ``responses/editor_review.json``.
3. ``load_editor_review`` turns it into QC issues; ``apply_editor_revisions`` creates a
   new script version from the suggested paragraph rewrites (originals are kept).
"""
from __future__ import annotations

import json
from pathlib import Path

from modules.common import CONFIG_DIR, get_logger, read_json, save_version
from modules.english_quality_control import CATEGORIES, Issue, QCReport
from modules.llm import PendingResponse, extract_json, get_provider
from modules.script_format import Script, parse_script, render_script

log = get_logger("script_review")

RESPONSE_SCHEMA = {
    "verdict": "pass | revise",
    "scores": {c: "0-100" for c in CATEGORIES if c != "pronunciation"},
    "issues": [{"paragraph": "1-based int", "category": "|".join(CATEGORIES), "severity": "critical|major|minor|info",
                "excerpt": "exact text", "suggestion": "replacement", "message": "why"}],
    "revised_paragraphs": [{"paragraph": "1-based int", "text": "full corrected paragraph, keep [S#] tags"}],
    "meaning_changes": "Describe any change of meaning. Must be 'none' unless a factual error was fixed.",
}

SYSTEM = """You are a senior American English script editor for "The Human Side", a YouTube channel about
psychology and emotional storytelling, narrated in American English for a global audience.
The writer is not a native English speaker. Your job is to make every sentence sound like a
thoughtful, warm, native American narrator — without changing the meaning, the story, or the facts.

Rules:
- Follow the style guide below exactly (American spelling and vocabulary, writing for the ear).
- Flag anything that sounds translated, stiff, overly formal, cliché, preachy, or hard to say aloud.
- Do not add new facts, studies, statistics, or quotations. Keep every [S#] source tag attached to its claim.
- Keep paragraph count and order. Only rewrite paragraphs that need it.
- Score honestly. 90+ means a native editor would publish it as is.
- Output ONLY valid JSON matching the schema. No commentary outside JSON."""


def build_review_prompt(script: Script, report: QCReport | None = None) -> tuple[str, str]:
    guide = (CONFIG_DIR / "american_english_style_guide.md").read_text(encoding="utf-8")
    numbered = "\n\n".join(f"[¶{p.index + 1} · {p.section}]\n{p.raw}" for p in script.paragraphs)
    auto = ""
    if report is not None:
        open_issues = [i for i in report.issues if not i.auto_fixed and i.severity in ("critical", "major", "minor")]
        auto = "\n".join(f"- ¶{(i.paragraph or 0) + 1} [{i.severity}] {i.message} “{i.excerpt}”" for i in open_issues[:60])
    system = SYSTEM + "\n\n--- STYLE GUIDE ---\n" + guide
    prompt = (f"Title: {script.title}\nFormat: {script.format}\n\n"
              f"Automated checker findings (verify; they may contain false positives):\n{auto or '- none'}\n\n"
              f"Script (paragraphs numbered):\n\n{numbered}\n\n"
              f"Return JSON with this schema:\n```json\n{json.dumps(RESPONSE_SCHEMA, indent=2)}\n```")
    return system, prompt


def request_editor_review(script: Script, report: QCReport | None, workdir: Path, provider_name: str | None = None,
                          cost_tracker=None) -> dict | None:
    """Return the parsed review, or None if a prompt was written and a response is pending."""
    system, prompt = build_review_prompt(script, report)
    provider = get_provider(provider_name)
    try:
        if provider.name == "anthropic":
            res = provider.complete("editor_review", system, prompt, workdir, "json", cost_tracker=cost_tracker)
        else:
            res = provider.complete("editor_review", system, prompt, workdir, "json")
    except PendingResponse as pending:
        log.info(str(pending))
        print(f"\nEditor review prompt written:\n  {pending.prompt_path}\n"
              f"Complete it in Claude Code and save JSON to:\n  {pending.response_path}\n")
        return None
    return extract_json(res.text)


def load_editor_review(path: Path | str | None, revisions_applied: bool = False) -> tuple[list[Issue], str, dict]:
    """Convert a saved editor review JSON into QC issues. Returns (issues, state, editor_scores).

    With ``revisions_applied=True`` (QC is running on the version that includes the editor's
    rewrites), issues in rewritten paragraphs are treated as resolved by that rewrite.
    """
    if not path or not Path(path).exists():
        return [], "pending", {}
    data = read_json(Path(path)) if str(path).endswith(".json") else extract_json(Path(path).read_text(encoding="utf-8"))
    rewritten = {int(r["paragraph"]) for r in data.get("revised_paragraphs", []) if r.get("text")}
    issues = []
    for it in data.get("issues", []):
        if revisions_applied and it.get("paragraph") and int(it["paragraph"]) in rewritten:
            continue
        cat = it.get("category", "naturalness")
        if cat not in CATEGORIES:
            cat = "naturalness"
        sev = it.get("severity", "minor")
        if sev not in ("critical", "major", "minor", "info"):
            sev = "minor"
        para = it.get("paragraph")
        issues.append(Issue(cat, sev, "Editor: " + it.get("message", ""), it.get("excerpt", ""),
                            it.get("suggestion", ""), (int(para) - 1) if para else None, "editor"))
    scores = {k: float(v) for k, v in (data.get("scores") or {}).items()
              if k in CATEGORIES and isinstance(v, (int, float))}
    return issues, "complete", scores


def apply_editor_revisions(script: Script, review: dict, out_dir: Path, stem: str) -> Path | None:
    """Create a new script version with the editor's paragraph rewrites. Original is untouched."""
    revs = {int(r["paragraph"]) - 1: r["text"].strip() for r in review.get("revised_paragraphs", []) if r.get("text")}
    if not revs:
        return None
    new = parse_script(render_script(script))
    for p in new.paragraphs:
        if p.index in revs:
            p.raw = revs[p.index]
    new.meta = {**new.meta, "revised_by": "editor_review",
                "meaning_changes": review.get("meaning_changes", "unspecified")}
    path = save_version(out_dir, stem, render_script(new))
    log.info("Editor revisions applied -> %s", path)
    return path
