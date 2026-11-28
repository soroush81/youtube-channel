from modules.english_quality_control import (STATUS_AWAITING_EDITOR, STATUS_BLOCKED, STATUS_NEEDS_REVISION, EnglishQC,
                                             needs_an, split_sentences)
from modules.script_format import parse_script

QC = EnglishQC()


def rules(report):
    return {i.rule.split(":")[0] for i in report.issues}


def test_british_spelling_detected_and_autocorrected():
    text = "She realised her behaviour had changed. The colours of the centre felt grey."
    r = QC.check_text(text)
    found = {i.excerpt.lower() for i in r.issues if i.rule == "british_spelling"}
    assert {"realised", "behaviour", "colours", "centre", "grey"} <= found
    fixed, changes = QC.autocorrect(parse_script("---\ntitle: t\n---\n" + text))
    assert fixed.paragraphs[0].text == "She realized her behavior had changed. The colors of the center felt gray."
    assert len(changes) == 5


def test_autocorrect_preserves_capitalization_and_meaning():
    fixed, _ = QC.autocorrect(parse_script("---\ntitle: t\n---\nColour matters. COLOUR matters."))
    assert fixed.paragraphs[0].text == "Color matters. COLOR matters."


def test_literal_translation_patterns():
    r = QC.check_text("We discussed about it. She explained me the plan. He did a mistake. I am agree.")
    excerpts = " | ".join(i.excerpt.lower() for i in r.issues)
    for frag in ("discussed about", "explained me", "did a mistake", "am agree"):
        assert frag in excerpts
    assert r.status == STATUS_BLOCKED  # "am agree" is critical


def test_unsourced_claim_is_critical_but_tagged_claim_passes():
    bad = QC.check_text("Studies show that loneliness hurts.")
    assert any(i.rule == "unsourced_claim" and i.severity == "critical" for i in bad.issues)
    good = QC.check_text("Studies show that loneliness hurts. [S1]")
    assert not any(i.rule == "unsourced_claim" for i in good.issues)
    assert "[S1]" not in parse_script("---\ntitle: t\n---\nIt hurts. [S1]").paragraphs[0].text


def test_articles():
    assert needs_an("hour") and needs_an("honest") and needs_an("apple") and needs_an("MRI")
    assert needs_an("university") is False and needs_an("European") is False and needs_an("one-time") is False
    assert needs_an("uninformed")
    r = QC.check_text("It was a honest mistake made in a hour.")
    assert sum(1 for i in r.issues if i.rule == "a_an") == 2


def test_spoken_rules():
    long = "This sentence " + " ".join(["keeps going"] * 18) + " forever."
    r = QC.check_text(long + " She felt tired; he left (quietly). About 40% agreed, e.g. most.")
    rs = rules(r)
    assert {"sentence_length", "symbol", "numeral"} <= rs


def test_cliche_and_generic_opening():
    r = QC.check_text("Hey guys, welcome back to my channel. Today we unlock your potential.")
    assert "generic_opening" in rules(r) and "cliches_major" in rules(r)
    assert r.status in (STATUS_NEEDS_REVISION, STATUS_BLOCKED)


def test_pronunciation_dictionary_and_unknown_acronym():
    r = QC.check_text("Kierkegaard wrote about anxiety. Many people try CBT and XYZQ.")
    terms = {n["term"] for n in r.pronunciation_notes}
    assert "Kierkegaard" in terms and "CBT" in terms
    assert any(i.rule == "unknown_acronym" and i.excerpt == "XYZQ" for i in r.issues)
    assert r.pronunciation_risk > 0


def test_clean_script_awaits_editor_never_auto_approves():
    text = ("Maya stood at the window for a long time. The rain had stopped, but she didn't move.\n\n"
            "Sometimes we wait for a sign. Sometimes the sign is that nothing changes.")
    r = QC.check_text(text)
    assert r.status == STATUS_AWAITING_EDITOR
    assert all(v >= 90 for v in r.scores.values())


def test_editor_scores_are_applied_conservatively():
    r = QC.check_script(parse_script("---\ntitle: t\n---\nShe smiled and looked away."),
                        editor_review="complete", editor_scores={"naturalness": 80})
    assert r.scores["naturalness"] == 80 and r.status == STATUS_NEEDS_REVISION


def test_sentence_splitter_handles_abbreviations():
    s = split_sentences('Dr. Lee smiled. "Are you okay?" she asked. Yes.')
    assert s == ["Dr. Lee smiled.", '"Are you okay?" she asked.', "Yes."]


def test_doubled_word_allowed_exceptions():
    r = QC.check_text("I know that that is hard. He said the the end.")
    doubled = [i.excerpt.lower() for i in r.issues if i.rule == "doubled_word"]
    assert doubled == ["the the"]
