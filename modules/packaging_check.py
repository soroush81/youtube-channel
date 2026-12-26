"""Packaging check: titles, thumbnails, hooks and the opening scene (warnings, never blocks).

Reads `data/projects/<id>/responses/packaging.json` (format: config/templates/packaging.md) and,
if present, the latest script, to check that the title's promise is echoed in the first ~45 seconds.
Rules: config/packaging_rules.yaml. Report: reports/packaging.md.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import yaml

from modules.script_format import load_script

ROOT = Path(__file__).resolve().parent.parent
RULES_PATH = ROOT / "config" / "packaging_rules.yaml"


def load_rules() -> dict:
    return yaml.safe_load(RULES_PATH.read_text(encoding="utf-8"))


def _words(t: str) -> list[str]:
    return re.findall(r"[a-z0-9']+", t.lower())


def _content(t: str, stop: set[str]) -> set[str]:
    out = set()
    for w in _words(t):
        if w in stop or len(w) < 3:
            continue
        out.add(re.sub(r"(ing|ed|es|s|e)$", "", w) or w)  # crude stem: noticed/notice -> notic
    return out


def check_packaging(pkg: dict, narration_text: str | None = None, rules: dict | None = None) -> dict:
    r = rules or load_rules()
    stop = set(r["stopwords"])
    issues: list[dict] = []

    def add(sev, rule, msg):
        issues.append({"severity": sev, "rule": rule, "message": msg})

    titles = [t["text"] if isinstance(t, dict) else t for t in pkg.get("titles", [])]
    chosen = pkg.get("chosen_title") or (titles[0] if titles else "")
    # Search check (owner, 2026-12-08): titles use the words viewers actually search (vidIQ keyword research)
    sc = pkg.get("search_check") or {}
    if not sc.get("keyword") or sc.get("monthly_searches") in (None, ""):
        add("warning", "search_check", "No search check: add \"search_check\": {keyword, monthly_searches, competition, "
                                       "source} from vidIQ keyword research, and use the viewer's words in the title.")
    elif chosen and not (_content(sc["keyword"], stop) & _content(chosen, stop)):
        add("warning", "search_words", f"Chosen title shares no words with the searched keyword '{sc['keyword']}'.")
    if len(titles) < r["title"]["min_options"]:
        add("warning", "title_options", f"{len(titles)} title option(s); write at least {r['title']['min_options']}.")
    if not chosen:
        add("warning", "title", "No chosen title.")
    else:
        n = len(chosen)
        if n > r["title"]["max_chars"]:
            add("warning", "title_length", f"Title is {n} characters (max {r['title']['max_chars']}): it gets cut off on phones.")
        elif n > r["title"]["ideal_max_chars"]:
            add("info", "title_length", f"Title is {n} characters; ≤ {r['title']['ideal_max_chars']} reads best.")
        caps = [w for w in re.findall(r"\b[A-Z]{2,}\b", chosen) if w not in {"ADHD", "OK", "AM", "PM", "I"}]
        if len(caps) > r["title"]["max_all_caps_words"]:
            add("warning", "title_caps", f"Too many ALL-CAPS words in the title ({', '.join(caps)}).")
        vs = r["title"].get("viewer_shapes", [])
        if vs and not any(re.search(p, chosen.lower()) for p in vs):
            add("warning", "title_viewer", "Title should name the viewer or people like them ('Why Some People...', "
                "'Psychology of People Who...', 'Why You...'). Owner rule 2026-12-08.")
        if not any(re.search(p, chosen.lower()) for p in r["title"]["proven_shapes"]):
            add("info", "title_shape", "Title doesn't use a proven shape (fine if intentional; see packaging_rules.yaml).")

    thumbs = pkg.get("thumbnails", [])
    if len(thumbs) < r["thumbnail"]["min_variants"]:
        add("warning", "thumbnail_variants", "Need at least 2 thumbnails (one safe, one bold but true) for Test & Compare.")
    kinds = {t.get("variant") for t in thumbs}
    if thumbs and not {"safe", "bold"} <= kinds:
        add("info", "thumbnail_variants", "Label one thumbnail variant 'safe' and one 'bold' so the A/B test answers a question.")
    want = set(r["thumbnail"].get("required_formats", []))
    have = {t.get("format") for t in thumbs}
    if thumbs and want and not want <= have:
        add("warning", "thumbnail_format", "Thumbnails need format " + " + ".join(sorted(want)) +
            f" (one each, 'format' field; have: {', '.join(sorted(str(h) for h in have))}). Owner rule 2026-12-08.")
    if thumbs and r["thumbnail"].get("require_bright") and not any(str(t.get("style", "")).startswith("bright") for t in thumbs):
        add("warning", "thumbnail_style", "No thumbnail in the bright style (saturated background in the video's own colour, "
            "white-outlined sticker character, red ring + arrow, yellow tilted Anton; set \"style\": \"bright (...)\"). "
            "Owner rule 2026-12-13.")
    title_words = _content(chosen, stop)
    for t in thumbs:
        txt = t.get("text", "")
        nw = len(_words(txt))
        if nw > r["thumbnail"]["max_words"]:
            add("warning", "thumbnail_words", f"Thumbnail {t.get('id')} text has {nw} words (max {r['thumbnail']['max_words']}).")
        overlap = _content(txt, stop) & title_words
        if len(overlap) > r["thumbnail"]["max_title_overlap_words"]:
            add("info", "thumbnail_repeat", f"Thumbnail {t.get('id')} repeats the title ({', '.join(sorted(overlap))}); let it add something.")

    for label, text in [("title", t) for t in titles] + [("thumbnail", t.get("text", "")) for t in thumbs]:
        low = text.lower()
        for b in r["banned_phrases"]:
            if b in low:
                add("critical", "bait", f"Banned bait phrase '{b}' in {label}: \"{text}\".")

    hooks = pkg.get("hooks", [])
    if len(hooks) < r["hook"]["min_options"]:
        add("warning", "hook_options", f"{len(hooks)} hook option(s); write at least {r['hook']['min_options']} and pick one.")
    if not pkg.get("opening_scene"):
        add("warning", "opening_scene", "No opening-scene plan (first 30 s, shot by shot).")
    if not pkg.get("why_it_works"):
        add("info", "analysis", "Add 'why_it_works' (click reason + watch reason) so we can learn from the result.")

    if narration_text and title_words:
        first = " ".join(narration_text.split()[: r["hook"]["title_echo_within_words"]])
        if not (_content(first, stop) & title_words):
            add("warning", "promise_echo", "No word from the title appears in the first ~45 s of narration: viewers may "
                                           "feel the video isn't what they clicked.")

    worst = "critical" if any(i["severity"] == "critical" for i in issues) else None
    warnings = sum(1 for i in issues if i["severity"] == "warning")
    result = "FAIL (bait)" if worst else ("OK" if warnings == 0 else f"{warnings} warning(s)")
    return {"chosen_title": chosen, "issues": issues, "result": result}


def report_markdown(r: dict) -> str:
    lines = [f"# Packaging check: {r['chosen_title']}", "", f"Result: **{r['result']}**", ""]
    lines += [f"- {i['severity']} [{i['rule']}] {i['message']}" for i in r["issues"]] or ["No items."]
    return "\n".join(lines) + "\n"


def check_project(project_dir: Path) -> dict:
    pkg_path = project_dir / "responses" / "packaging.json"
    if not pkg_path.exists():
        raise ValueError(f"No packaging brief: {pkg_path} (template: config/templates/packaging.md)")
    pkg = json.loads(pkg_path.read_text(encoding="utf-8"))
    narration = None
    if list((project_dir / "scripts").glob("script_v*.md")):
        from workflow.production_pipeline import Project
        narration = load_script(Project(project_dir.name).latest_script()).narration_text
    r = check_packaging(pkg, narration)
    out = project_dir / "reports" / "packaging.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(report_markdown(r), encoding="utf-8")
    return r
