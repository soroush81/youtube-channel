from modules.packaging_check import check_packaging
from modules.retention_check import check_script
from modules.script_format import parse_script

GOOD = {
    "titles": ["Nobody Noticed As Much As You Think", "Why You Think Everyone Noticed", "The Psychology of Feeling Watched"],
    "chosen_title": "Nobody Noticed As Much As You Think",
    "thumbnails": [{"id": "A", "variant": "safe", "text": "EVERYONE SAW?"}, {"id": "B", "variant": "bold", "text": "THEY DIDN'T."}],
    "hooks": ["h1", "h2", "h3"],
    "opening_scene": [{"t": "0:00", "visual": "x", "line": "y"}],
    "why_it_works": "click + watch reason",
}


def test_good_package_ok():
    r = check_packaging(GOOD, "Maya was sure everyone noticed the stain. Nobody noticed.")
    assert r["result"] == "OK", r["issues"]


def test_bait_is_critical_and_missing_parts_warn():
    bad = {"titles": ["Dark Psychology Secrets That Will SHOCK YOU"], "thumbnails": [{"id": "A", "text": "one two three four five"}]}
    r = check_packaging(bad, "Completely unrelated opening words here.")
    rules = {i["rule"] for i in r["issues"]}
    assert r["result"].startswith("FAIL")
    assert {"bait", "title_options", "thumbnail_variants", "thumbnail_words", "hook_options", "opening_scene", "promise_echo"} <= rules


def test_retention_flags_early_cta_and_ending_signal():
    text = ("---\ntitle: T\nformat: long\nvideo_id: t\nidea_id: t\n---\n\n## HOOK\nSubscribe now. Short hook.\n\n"
            "## QUESTION\nWhy?\n\n## STORY\n" + " ".join(["word"] * 300) + ". In conclusion, more.\n\n"
            "## CONCLUSION\n" + " ".join(["word"] * 200) + ".\n")
    rules = {i["rule"] for i in check_script(parse_script(text))["issues"]}
    assert {"early_cta", "ending_signal", "end_cta"} <= rules
