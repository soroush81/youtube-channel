import json
from pathlib import Path

from modules.compliance_check import check_project

SCRIPT = """---
title: Test
format: short
video_id: t
---

## HOOK
He saw the gore on the floor and said, "this is a very long quotation that goes on and on with far too many words to be a fair short quote from a book that someone else wrote."

## INSIGHT
Research by Jane Doe suggests you have depression if you feel sad. Mia smiles.

## CONCLUSION
That's it.
"""


def _project(tmp: Path, title="A Disney Story", desc="No disclosure here.") -> Path:
    p = tmp / "proj"
    (p / "scripts").mkdir(parents=True)
    (p / "scripts" / "script_v001.md").write_text(SCRIPT)
    (p / "metadata").mkdir()
    (p / "metadata" / "metadata.json").write_text(json.dumps({
        "title_options": [title], "recommended_title": title, "full_description": desc,
        "tags": ["psychology", "viral"], "thumbnail_text": "Look", "pinned_comment": "Hi"}))
    (p / "visuals").mkdir()
    (p / "visuals" / "assets.json").write_text(json.dumps([{"id": "a", "license": "Getty Images", "source": "web"}]))
    return p


def test_flags_violations(tmp_path):
    r = check_project(_project(tmp_path))
    areas = {(i["severity"], i["area"]) for i in r["issues"]}
    assert r["result"] == "FAIL"
    assert ("critical", "graphic_violence") in areas
    assert ("critical", "trademark") in areas            # brand in the title
    assert ("critical", "disclosure") in areas
    assert ("critical", "copyright") in areas            # unlicensed asset
    assert ("major", "copyright") in areas               # long quote
    assert ("major", "medical_claims") in areas
    assert ("major", "metadata") in areas                # spam tag
    assert any(i["area"] == "people" and "Jane Doe" in i["message"] for i in r["issues"])


def test_clean_project_passes(tmp_path):
    p = _project(tmp_path, title="A Quiet Story",
                 desc="Narration voice generated with ElevenLabs from an original script.")
    (p / "scripts" / "script_v001.md").write_text(SCRIPT.replace("the gore on the floor", "the boxes").replace(
        "you have depression if you feel sad", "people misjudge others").replace("Jane Doe", "a team"))
    (p / "visuals" / "assets.json").write_text(json.dumps([{"id": "a", "license": "original", "source": "kit"}]))
    m = json.loads((p / "metadata" / "metadata.json").read_text()); m["tags"] = ["psychology"]
    (p / "metadata" / "metadata.json").write_text(json.dumps(m))
    r = check_project(p)
    assert r["result"] == "PASS", r["issues"]
