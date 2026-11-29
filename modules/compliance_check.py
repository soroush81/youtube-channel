"""Legal and platform compliance check for one video project.

Scans everything the viewer sees or hears (narration, on-screen key lines, text drawn in the
illustrations, title options, description, tags, thumbnail text, pinned comment) against
config/compliance_rules.yaml, and checks asset provenance (licenses, fonts, external images).

Covers: copyright (quotes, lyrics, third-party assets, fonts), YouTube Community Guidelines
(self-harm, graphic violence, sexual content, hate), advertiser-friendly content (profanity,
drugs, violence mentions), medical claims, trademarks/brands, defamation and privacy (named
real people), misleading metadata, AI disclosure.

critical -> final QC fails. major -> a human must confirm it is fine in context.
This is a safety net, not legal advice.
"""
from __future__ import annotations

import re
from pathlib import Path

from modules.common import atomic_write_text, load_yaml, now_iso, read_json, write_json

NAME_RE = re.compile(r"\b([A-Z][a-z]+(?:-[A-Z][a-z]+)?) ([A-Z][a-z]+(?:-[A-Z][a-z]+)?)\b")
QUOTE_RE = re.compile(r"[\"“]([^\"”]+)[\"”]")
NOT_NAMES = {"The", "So", "But", "And", "When", "If", "On", "By", "In", "At", "For", "From", "Every", "Last", "Next",
             "United", "New", "States", "Kingdom", "York", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday",
             "Saturday", "Sunday", "January", "February", "March", "April", "May", "June", "July", "August",
             "September", "October", "November", "December", "University", "Germany", "America"}
SVG_TEXT_RE = re.compile(r"<text[^>]*>(.*?)</text>", re.S)


def _term_re(term: str) -> re.Pattern:
    return re.compile(r"(?<![\w'])" + re.escape(term) + r"(?![\w'])", re.IGNORECASE)


def _sources(project_dir: Path) -> dict[str, str]:
    """What the viewer sees/hears, by place."""
    from modules.script_format import load_script
    out: dict[str, str] = {}
    approved = (read_json(project_dir / "approvals.json", {}) or {}).get("approvals", {}).get("SCRIPT", {}).get("artifact")
    script_path = Path(approved) if approved and Path(approved).exists() else None
    if script_path is None:
        cands = sorted((project_dir / "scripts").glob("script_v*.md"))
        script_path = cands[-1] if cands else None
    if script_path:
        s = load_script(script_path)
        out["narration"] = s.narration_text
        keys = [p.key_text for p in s.paragraphs if p.key_text]
        if keys:
            out["on-screen text"] = "\n".join(keys)
        out["_script_title"] = s.title
    ill = project_dir / "visuals" / "illustrations"
    texts = []
    for svg in sorted(ill.glob("*.svg")) if ill.exists() else []:
        texts += [re.sub(r"<[^>]+>", "", t) for t in SVG_TEXT_RE.findall(svg.read_text(encoding="utf-8"))]
    if texts:
        out["illustration text"] = "\n".join(texts)
    meta = read_json(project_dir / "metadata" / "metadata.json") or {}
    if meta:
        out["title"] = "\n".join(meta.get("title_options", []) + [meta.get("recommended_title", "")])
        out["description"] = meta.get("full_description") or meta.get("description", "")
        out["tags"] = ", ".join(meta.get("tags", []))
        out["thumbnail text"] = meta.get("thumbnail_text", "")
        out["pinned comment"] = meta.get("pinned_comment", "")
    return out


def check_project(project_dir: Path) -> dict:
    project_dir = Path(project_dir)
    R = load_yaml("compliance_rules.yaml")
    issues: list[dict] = []
    src = _sources(project_dir)
    visible = {k: v for k, v in src.items() if not k.startswith("_")}

    def add(sev, area, msg, where=None):
        issues.append({"severity": sev, "area": area, "message": msg, **({"where": where} if where else {})})

    # 1. Content categories (Community Guidelines, advertiser-friendly, medical)
    for cat, spec in R["categories"].items():
        for where, text in visible.items():
            for term in spec["terms"]:
                for m in _term_re(term).finditer(text):
                    ctx = text[max(0, m.start() - 50):m.end() + 50].replace("\n", " ")
                    add(spec["severity"], cat, f"“{term}” … {ctx!r}", where)
                    break
    # 2. Trademarks / brands
    tm = R["trademarks"]
    for where, text in visible.items():
        for term in tm["terms"]:
            if _term_re(term).search(text):
                sev = "critical" if where in ("title", "thumbnail text", "tags", "illustration text") else tm["severity"]
                add(sev, "trademark", f"Brand/franchise name “{term}” (avoid in titles/thumbnails/tags and artwork)", where)
    # 3. Copyright: long quotes and lyrics
    q = R["quotes"]
    for where in ("narration", "description"):
        text = src.get(where, "")
        for m in QUOTE_RE.finditer(text):
            n = len(m.group(1).split())
            if n > q["max_quoted_words"]:
                add("major", "copyright", f"Quotation of {n} words; needs a source and fair-use reason, or paraphrase: "
                                          f"“{m.group(1)[:80]}…”", where)
        for t in q["lyrics_markers"]:
            if _term_re(t).search(text):
                add("major", "copyright", f"Possible song lyrics (“{t}”): lyrics are copyrighted; don't quote them", where)
    # 4. Defamation / privacy: real people named must be the cited researchers (public, in context)
    research = read_json(project_dir / "research" / "research_report.json", {}) or {}
    known = " ".join(s.get("authors", "") for s in research.get("sources", []))
    characters = set()
    for f in sorted((Path(__file__).resolve().parent.parent / "stories").glob("*.py")):
        characters |= set(re.findall(r"^([A-Z]{3,})\s*=\s*dict\(", f.read_text(encoding="utf-8"), re.M))
    for a, b in set(NAME_RE.findall(src.get("narration", ""))):
        full = f"{a} {b}"
        if a in known and b in known:
            continue
        if a.upper() in characters or b.upper() in characters or a in NOT_NAMES or b in NOT_NAMES:
            continue
        add("major", "people", f"“{full}” looks like a real person's name: make sure it is a cited public figure, "
                               f"said accurately, or clearly a fictional character", "narration")
    # 5. Assets: licenses, fonts, external images, music
    allowed = set(R["assets"]["allowed_licenses"])
    for a in read_json(project_dir / "visuals" / "assets.json", []) or []:
        lic = str(a.get("license", ""))
        if not any(lic.lower().startswith(x.lower()) for x in allowed):
            add("critical", "copyright", f"Asset {a.get('id')} has license “{lic}” (allowed: {sorted(allowed)})")
    fonts = Path(__file__).resolve().parent.parent / R["assets"]["fonts_dir"]
    if fonts.exists():
        lic_texts = list(fonts.glob("*OFL*")) + list(fonts.glob("*LICENSE*")) + list(fonts.glob("*.txt"))
        if any(fonts.glob("*.ttf")) and not lic_texts:
            add("critical", "copyright", "Fonts in assets/fonts have no license file")
    if R["assets"].get("forbid_external_images"):
        ill = project_dir / "visuals" / "illustrations"
        for svg in sorted(ill.glob("*.svg")) if ill.exists() else []:
            if re.search(r'href="https?://', svg.read_text(encoding="utf-8")):
                add("critical", "copyright", f"{svg.name} loads an external image (unknown license)")
    if list((project_dir / "audio").glob("music*")) or list((project_dir / "audio").glob("*bgm*")):
        add("major", "copyright", "Music file found: confirm its license (YouTube Audio Library or owned)")
    # 6. Metadata honesty
    tags = src.get("tags", "").lower()
    for t in R["metadata"]["forbidden_in_tags"]:
        if _term_re(t).search(tags):
            add("major", "metadata", f"Tag “{t}” is spammy/misleading (YouTube spam policy)", "tags")
    if src.get("description") and "ElevenLabs" not in src["description"]:
        add("critical", "disclosure", "AI narration disclosure missing from the description", "description")
    crit = [i for i in issues if i["severity"] == "critical"]
    report = {"checked_at": now_iso(), "result": "FAIL" if crit else "PASS", "issues": issues,
              "checked_places": sorted(visible),
              "note": "Automated safety net, not legal advice. 'major' items need a human decision in context."}
    write_json(project_dir / "reports" / "compliance.json", report)
    md = [f"# Compliance check: {report['result']}", "", f"Checked: {', '.join(report['checked_places'])}", ""]
    md += [f"- **{i['severity']}** [{i['area']}]{' (' + i['where'] + ')' if i.get('where') else ''} {i['message']}"
           for i in issues] or ["- No issues found."]
    md += ["", "_" + report["note"] + "_"]
    atomic_write_text(project_dir / "reports" / "compliance.md", "\n".join(md) + "\n")
    return report
