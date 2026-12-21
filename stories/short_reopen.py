"""New versions of Shorts S5 and S6 that open on a stronger line (owner, 2026-12-07: S3 opened calm, 45% stayed).

Each new version = one newly narrated cold-open line (same narrator and settings as the long videos) + the approved
excerpt narration, with one paragraph dropped or trimmed so the Short stays ~70 s. The approved v1 projects are not touched.
Illustrations are copied from v1; the cold open reuses one of them.

Run:  ELEVENLABS_API_KEY=proxy-injected python stories/short_reopen.py [--estimate]
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.common import atomic_write_text, read_json  # noqa: E402
from modules.short_excerpt import build_excerpt_audio, new_short_project  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
P = ROOT / "data" / "projects"

SHORTS = {
    "short-stay-up-late-v2": {
        "v1": "short-stay-up-late", "src": "why-we-stay-up-late",
        "title": "Why She's Still Awake at 1:14 A.M.",
        # [S4] Dutch interview study: a 24-year-old woman: 'I deserved it.' (verbatim, research_report S4)
        "hook": '"I deserved it." That\'s how one woman explained staying up later than she meant to.',
        "hook_image": "illustrations/one_more.png", "hook_tag": " [S4]",
        # v1 clips with the quote clip trimmed so 'Another, a woman of fifty...' follows the cold open's woman
        "replace_clip": {(16, 28, None): (16, 36, None)},
        "drop_clip": [],
        "text_edits": [('One woman put it simply: "I deserved it." Another,', "Another,")],
    },
    "short-spotlight-v2": {
        "v1": "short-spotlight", "src": "spotlight-effect",
        "title": "She Was Sure Everyone Saw the Stain",
        "hook": 'She was sure everyone saw the stain. Then her coworker said two words: "What stain?"',
        "hook_image": "illustrations/what_stain_vertical.png",
        "replace_clip": {},
        "drop_clip": [(1, 0, None)],  # 'She walks in anyway...': the cold open now says it
        "text_edits": [("<!-- image: illustrations/walk_in.png -->\n<!-- image: illustrations/spotlight_on.png | from: And for the next -->\n", "")],
    },
}


def v1_clips(v1: str) -> list[tuple]:
    m = read_json(P / v1 / "audio" / "manifest.json")
    out = []
    for s in m["segments"]:
        _, pi, first, last = s["key"].split(":")
        out.append((int(pi), int(first), None if last == "None" else int(last), s["section"]))
    return out


def hook_audio(vid: str, cfg: dict, estimate_only: bool) -> Path:
    """Narrate only the cold-open line, as a tiny one-paragraph project (cached: re-runs cost nothing)."""
    from modules import narration
    from modules.script_format import load_script
    d = P / vid / "cold_open"
    (d / "audio").mkdir(parents=True, exist_ok=True)
    md = d / "cold_open.md"
    md.write_text(f"---\ntitle: cold open\nformat: short\nvideo_id: {vid}\n---\n\n## HOOK\n{cfg['hook']}\n", encoding="utf-8")
    script = load_script(md)
    est = narration.estimate(script, d / "audio")
    print(vid, "estimate:", est)
    if not estimate_only:
        tempo = read_json(P / cfg["src"] / "project.json").get("narration_tempo", 0.95)
        narration.generate(script, d / "audio", approve=True, tempo=tempo)
    return d


def build(vid: str, cfg: dict, estimate_only: bool) -> None:
    v1, src, dst = P / cfg["v1"], P / cfg["src"], P / vid
    new_short_project(src, dst, vid, cfg["title"] + " (Short)")
    cold = hook_audio(vid, cfg, estimate_only)
    if estimate_only:
        return
    clips = [(0, 0, None, "HOOK", cold)]
    for c in v1_clips(cfg["v1"]):
        key = c[:3]
        if key in cfg["drop_clip"]:
            continue
        r = cfg["replace_clip"].get(key)
        clips.append((*r, c[3]) if r else c)
    texts = build_excerpt_audio(src, dst, clips, cfg["title"])
    # script: v1 script with the cold open added on top of HOOK and the same edits as the audio
    s = (v1 / "scripts" / "script_v001.md").read_text(encoding="utf-8")
    s = s.replace(f"video_id: {cfg['v1']}", f"video_id: {vid}").replace("(script_v", "(cold open newly narrated; rest from script_v").replace(
        "Narration reused, no new audio.", "Narration reused except the first line (newly narrated, same narrator and settings).")
    s = s.replace("## HOOK\n", f"## HOOK\n<!-- image: {cfg['hook_image']} -->\n{texts[0]}{cfg.get('hook_tag', '')}\n\n", 1)
    for a, b in cfg["text_edits"]:
        assert a in s, a
        s = s.replace(a, b)
    for c in cfg["drop_clip"]:
        seg = next(x for x in read_json(v1 / "audio" / "manifest.json")["segments"] if x["key"] == f"excerpt:{c[0]}:{c[1]}:{c[2]}")
        assert seg["display_text"] in s
        s = s.replace(seg["display_text"], "", 1)
    atomic_write_text(dst / "scripts" / "script_v001.md", s)
    shutil.copytree(v1 / "visuals" / "illustrations", dst / "visuals" / "illustrations", dirs_exist_ok=True)
    for f in ("responses/metadata.json", "responses/editor_review.json"):
        (dst / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(v1 / f, dst / f)
    print("Built", dst, f"({read_json(dst / 'audio' / 'manifest.json')['duration']:.1f} s)")


if __name__ == "__main__":
    for vid, cfg in SHORTS.items():
        build(vid, cfg, "--estimate" in sys.argv)
