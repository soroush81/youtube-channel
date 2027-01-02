from modules.retention_check import check_script
from modules.script_format import parse_script

HEAD = "---\ntitle: T\nformat: long\nvideo_id: t\nidea_id: t\n---\n\n"


def _words(n: int, word: str = "word") -> str:
    return " ".join([word] * n) + "."


def test_good_structure_has_no_warnings():
    body = ("## HOOK\n" + _words(30) + "\n\n## QUESTION\nWhy do we do it?\n\n## STORY\n"
            + "\n\n".join(_words(100) + " What happened next?" for _ in range(6))
            + "\n\n## INSIGHT\n" + _words(120) + " [S1]\n\n" + _words(80) + " But here's the surprising part.\n\n"
            + _words(120) + " [S2]\n\nThis channel is full of stories like this one.\n\n## CONCLUSION\n" + _words(100) + " Remember?\n")
    r = check_script(parse_script(HEAD + body))
    assert [i for i in r["issues"] if i["severity"] == "warning" and i["rule"] != "length"] == []


def test_flags_long_hook_late_question_and_long_research_run():
    body = ("## HOOK\n" + _words(80) + "\n\n## SITUATION\n" + _words(120) + "\n\n## QUESTION\nWhy?\n\n"
            "## INSIGHT\n" + _words(120) + " [S1]\n\n" + _words(120) + " [S2]\n")
    rules = {i["rule"] for i in check_script(parse_script(HEAD + body))["issues"]}
    assert {"hook_length", "promise", "research_run", "length"} <= rules


def test_mid_cta_missing_and_generic_cta():
    body = ("## HOOK\n" + _words(30) + "\n\n## STORY\n" + "\n\n".join(_words(120) for _ in range(6))
            + "\n\n## CONCLUSION\nDon't forget to like and subscribe.\n")
    rules = {i["rule"] for i in check_script(parse_script(HEAD + body))["issues"]}
    assert {"mid_cta", "generic_cta"} <= rules


def test_research_credits_in_narration():
    body = ("## HOOK\n" + _words(30) + "\n\n## INSIGHT\nResearchers at the University of Sheffield asked 162 adults. [S1]\n\n"
            "A 2022 study asked researchers one question. [S2]\n")
    hits = [i for i in check_script(parse_script(HEAD + body))["issues"] if i["rule"] == "research_credits"]
    assert len(hits) == 1 and "University of Sheffield" in hits[0]["message"]


def test_stock_follow_line_is_flagged_in_long_and_short():
    line = "If you've ever lost a day, this channel is for you. Follow."
    for head in (HEAD, HEAD.replace("format: long", "format: short")):
        bad = check_script(parse_script(head + "## HOOK\n" + _words(8) + "\n\n## CONCLUSION\n" + line + "\n"))
        ok = check_script(parse_script(head + "## HOOK\n" + _words(8) + "\n\n## CONCLUSION\nFollow along to Lena.\n"))
        assert "stock_cta" in {i["rule"] for i in bad["issues"]}
        assert "stock_cta" not in {i["rule"] for i in ok["issues"]}


def test_first_frame_options(tmp_path):
    import json

    from modules.retention_check import first_frame_issues
    assert first_frame_issues(tmp_path)[0]["rule"] == "first_frame"
    (tmp_path / "responses").mkdir()
    o = {"picture": "a phone in a plastic bag in the shower", "question": "why is it there?", "why_curious": "who does that?", "answered_by": "he cannot miss one text"}
    f = tmp_path / "responses" / "first_frames.json"
    f.write_text(json.dumps({"options": [o, o], "chosen": ""}))
    assert len(first_frame_issues(tmp_path)) == 2
    f.write_text(json.dumps({"options": [o, o, o], "chosen": 1}))
    assert first_frame_issues(tmp_path) == []
