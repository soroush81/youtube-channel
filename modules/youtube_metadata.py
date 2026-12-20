"""YouTube metadata: titles, description, tags, chapters, pinned comment, thumbnail text.

* The creative text comes from the LLM provider (claude_code by default) via a prompt that
  contains the final script, so metadata is specific to the video, never recycled.
* Chapters are computed from the narration manifest (real timestamps), following YouTube's
  rules: first chapter at 0:00, at least 3 chapters, each at least 10 seconds.
* ``validate_metadata`` enforces honesty and platform limits before anything is approved.
* A standard footer discloses the AI-generated narration voice and adds a care line for
  sensitive topics.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from modules.common import atomic_write_text, content_rules, get_logger, write_json
from modules.llm import PendingResponse, extract_json, get_provider

log = get_logger("metadata")

TITLE_MAX = 70            # YouTube allows 100; ~70 avoids truncation in most surfaces
DESCRIPTION_MAX = 5000
TAGS_MAX_CHARS = 500
TAGS_MIN, TAGS_MIN_CHARS = 15, 350
CLICKBAIT = re.compile(r"(you won't believe|shocking|insane|gone wrong|exposed|\bsecret\b|will change your life|"
                       r"this one trick|!!|\bMUST\b)", re.IGNORECASE)
DISCLOSURE = ("Narration voice generated with ElevenLabs from an original script written for The Human Side. "
              "Illustrations are original artwork.")
CARE_LINE = ("If this topic touches something painful for you, please reach out to someone you trust or a local "
             "support line. You don't have to carry it alone.")

SCHEMA = {
    "title_options": ["three honest, specific titles (≤ 70 characters)"],
    "recommended_title": "one of the options",
    "description": "2–4 short paragraphs: the question, what the video explores, the takeaway. No hashtag spam.",
    "keywords": ["5–10 search phrases people actually use"],
    "tags": ["15–25 tags, 350–480 chars: main keyword + variants, method/research terms, problem words, broad topic, channel"],
    "thumbnail_concept": "one clear image idea consistent with the video",
    "thumbnail_text": "2–4 words, not the title",
    "pinned_comment": "a genuine question inviting reflection, not engagement bait",
    "chapter_titles": {"SECTION_NAME": "short human chapter title"},
}


def fmt_ts(t: float) -> str:
    t = int(t)
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def compute_chapters(manifest: dict, chapter_titles: dict[str, str] | None = None, min_len: float = 10.0) -> list[dict]:
    """One chapter per script section, merged so each is ≥ min_len seconds. [] if rules can't be met."""
    sections: list[dict] = []
    for seg in manifest["segments"]:
        if not sections or sections[-1]["section"] != seg["section"]:
            sections.append({"section": seg["section"], "start": seg["start"]})
    if sections:
        sections[0]["start"] = 0.0
    total = manifest["duration"]
    merged: list[dict] = []
    for i, s in enumerate(sections):
        end = sections[i + 1]["start"] if i + 1 < len(sections) else total
        if merged and (end - s["start"] < min_len or s["start"] - merged[-1]["start"] < min_len):
            continue  # fold short sections into the previous chapter
        merged.append(s)
    while len(merged) > 1 and total - merged[-1]["start"] < min_len:
        merged.pop()
    if len(merged) < 3:
        return []
    titles = chapter_titles or {}
    out, seen = [], {}
    for c in merged:
        n = seen[c["section"]] = seen.get(c["section"], 0) + 1
        # a repeated section can have its own title: "INSIGHT#2"
        title = titles.get(f'{c["section"]}#{n}') or titles.get(c["section"], c["section"].title())
        out.append({"time": fmt_ts(c["start"]), "seconds": round(c["start"], 2), "title": title})
    return out


def build_prompt(script_text: str, title: str, fmt: str) -> tuple[str, str]:
    system = ("You write YouTube metadata for The Human Side, a thoughtful psychology and emotional storytelling "
              "channel. Be honest and specific to THIS video. No clickbait, no promises the video can't keep, no "
              "diagnoses, no ALL CAPS, no emoji in titles. Natural American English.")
    prompt = (f"Video format: {fmt}\nWorking title: {title}\n\nFinal script:\n\n{script_text}\n\n"
              f"Return ONLY JSON with this schema:\n```json\n{json.dumps(SCHEMA, indent=2)}\n```")
    return system, prompt


def request_metadata(script, workdir: Path, provider_name: str | None = None) -> dict | None:
    system, prompt = build_prompt(script.narration_text, script.title, script.format)
    try:
        res = get_provider(provider_name).complete("metadata", system, prompt, workdir, "json")
    except PendingResponse as p:
        print(f"Metadata prompt written: {p.prompt_path}\nSave JSON to: {p.response_path}")
        return None
    return extract_json(res.text)


def assemble_description(meta: dict, chapters: list[dict], script_text: str) -> str:
    parts = [meta["description"].strip()]
    if chapters:
        parts.append("Chapters\n" + "\n".join(f"{c['time']} {c['title']}" for c in chapters))
    care = content_rules().get("care_topics") or []
    if any(re.search(rf"\b{re.escape(t)}\b", script_text, re.IGNORECASE) for t in care):
        parts.append(CARE_LINE)
    parts.append(DISCLOSURE)
    return "\n\n".join(parts)


def validate_metadata(meta: dict, full_description: str, chapters: list[dict], fmt: str) -> list[dict]:
    issues = []
    opts = meta.get("title_options") or []
    if len(opts) != 3:
        issues.append({"severity": "major", "message": f"Expected 3 title options, got {len(opts)}"})
    rec = meta.get("recommended_title", "")
    if rec not in opts:
        issues.append({"severity": "minor", "message": "Recommended title is not one of the options"})
    for t in opts + ([rec] if rec else []):
        if len(t) > TITLE_MAX:
            issues.append({"severity": "major", "message": f"Title over {TITLE_MAX} chars: {t!r}"})
        if CLICKBAIT.search(t):
            issues.append({"severity": "critical", "message": f"Clickbait wording in title: {t!r}"})
        if re.search(r"\b[A-Z]{4,}\b", t):
            issues.append({"severity": "minor", "message": f"ALL CAPS word in title: {t!r}"})
    if len(full_description) > DESCRIPTION_MAX:
        issues.append({"severity": "critical", "message": "Description exceeds 5,000 characters"})
    if CLICKBAIT.search(meta.get("description", "")):
        issues.append({"severity": "major", "message": "Clickbait wording in description"})
    tags = meta.get("tags") or []
    if sum(len(t) for t in tags) + max(0, len(tags) - 1) > TAGS_MAX_CHARS:
        issues.append({"severity": "major", "message": "Tags exceed 500 characters"})
    tag_chars = sum(len(t) for t in tags) + max(0, len(tags) - 1)
    if len(tags) < TAGS_MIN or tag_chars < TAGS_MIN_CHARS:  # owner, 2026-12-09: tags were too narrow
        issues.append({"severity": "minor", "message": f"Only {len(tags)} tags / {tag_chars} chars: use {TAGS_MIN}-25 tags, "
                       f"~{TAGS_MIN_CHARS}-480 chars (main keyword + variants, method/research terms, problem words, broad topic, channel)"})
    words = len((meta.get("thumbnail_text") or "").split())
    if not 1 <= words <= 4:
        issues.append({"severity": "minor", "message": f"Thumbnail text should be 2–4 words (has {words})"})
    if (meta.get("thumbnail_text") or "").strip().lower() == rec.strip().lower():
        issues.append({"severity": "minor", "message": "Thumbnail text repeats the title"})
    if fmt == "long" and not chapters:
        issues.append({"severity": "minor", "message": "No valid chapters (need ≥3 sections of ≥10 s)"})
    if DISCLOSURE not in full_description:
        issues.append({"severity": "major", "message": "AI narration disclosure missing"})
    issues += description_format_issues(meta)
    return issues


_STOP = {"the", "a", "an", "of", "for", "to", "and", "you", "your", "why", "do", "i", "we", "is", "are", "in", "on", "my"}


def description_format_issues(meta: dict) -> list[dict]:
    """Owner, 2026-12-20 (after comparing PsychToons' descriptions): the first sentence names the topic in the viewer's
    search words (it shows under the video and in search), then the story; a comment question; 3-5 hashtags; and a
    'Research behind this video' list (researcher + the idea in one line) before the full Sources with DOI."""
    issues, d = [], (meta.get("description") or "").strip()
    first = re.split(r"(?<=[.?!])\s", d, maxsplit=1)[0].lower() if d else ""
    kws = [k for k in (meta.get("keywords") or []) if k.strip()]
    if kws:
        def hit(k):
            ws = [w for w in re.findall(r"[a-z']+", k.lower()) if w not in _STOP]
            return ws and sum(w in first for w in ws) >= max(1, round(len(ws) * 0.6))
        if not any(hit(k) for k in kws[:3]):
            issues.append({"severity": "minor", "message": f"Description: the first sentence should name the topic in "
                           f"search words (e.g. {kws[0]!r}); the story comes after"})
    tags = re.findall(r"(?<![\w/])#\w+", d)
    if not 3 <= len(tags) <= 5:
        issues.append({"severity": "minor", "message": f"Description: use 3-5 hashtags (has {len(tags)}); the first "
                       "three show above the title"})
    if not re.search(r"\?[^\n]*\b(comments?)\b|\b(comments?)\b[^\n]*\?", d, re.IGNORECASE):
        issues.append({"severity": "minor", "message": "Description: add one specific question for the comments"})
    if "doi.org" in d and "Research behind this video" not in d:
        issues.append({"severity": "minor", "message": "Description: add 'Research behind this video' (researchers + "
                       "the idea, one line each) before the Sources"})
    return issues


def write_metadata(meta: dict, manifest: dict, script, out_dir: Path) -> tuple[dict, list[dict]]:
    chapters = compute_chapters(manifest, meta.get("chapter_titles")) if script.format == "long" else []
    desc = assemble_description(meta, chapters, script.narration_text)
    issues = validate_metadata(meta, desc, chapters, script.format)
    final = {**meta, "chapters": chapters, "full_description": desc, "validation": issues,
             "synthetic_content_note": ("Review YouTube's 'altered or synthetic content' setting before upload. "
                                        "AI narration of an original script with abstract visuals typically does "
                                        "not depict real people or events realistically, but the decision is yours.")}
    write_json(Path(out_dir) / "metadata.json", final)
    md = [f"# {meta.get('recommended_title', '')}", "", "## Title options", ""] + \
         [f"- {t}" for t in meta.get("title_options", [])] + \
         ["", "## Description", "", desc, "", "## Tags", "", ", ".join(meta.get("tags", [])), "",
          "## Thumbnail", "", f"Concept: {meta.get('thumbnail_concept', '')}", f"Text: {meta.get('thumbnail_text', '')}",
          "", "## Pinned comment", "", meta.get("pinned_comment", ""), "", "## Validation", ""] + \
         ([f"- **{i['severity']}** {i['message']}" for i in issues] or ["- OK"])
    atomic_write_text(Path(out_dir) / "metadata.md", "\n".join(md) + "\n")
    return final, issues
