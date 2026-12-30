from modules.idea_generator import Idea, IdeaBank
from modules.research_assistant import ResearchReport, Source, validate_research
from modules.script_format import parse_script

BASE = dict(topic="loneliness", target_audience="young adults", viewer_problem="feeling alone with friends",
            emotional_hook="laughing at a party but feeling invisible", main_takeaway="connection is about being seen",
            storytelling_angle="one evening, one character", thumbnail_concept="empty chair at a full table",
            estimated_minutes=10, format="long")


def test_duplicate_ideas_rejected(tmp_path):
    bank = IdeaBank(tmp_path / "ideas.json")
    acc, rej = bank.add([{**BASE, "working_title": "Why We Feel Lonely Even Around People"},
                         {**BASE, "working_title": "Why Do We Feel Lonely Even Around Other People?"},
                         {**BASE, "working_title": "The Psychology of People Who Never Ask for Help",
                          "topic": "help-seeking", "main_takeaway": "asking for help is a skill"}])
    assert len(acc) == 2 and len(rej) == 1 and "near-duplicate" in rej[0]["reason"]
    assert IdeaBank(tmp_path / "ideas.json").get(acc[0].id).working_title.startswith("Why We Feel")


def test_clickbait_title_rejected(tmp_path):
    acc, rej = IdeaBank(tmp_path / "i.json").add([{**BASE, "working_title": "You Won't Believe Why You're Lonely"}])
    assert not acc and rej


def test_research_validation():
    s = parse_script("---\ntitle: t\n---\nResearch shows loneliness hurts. [S1]\n\nAbout 40 percent agree.")
    probs = validate_research(s, None)
    assert sum(p["severity"] == "critical" for p in probs) == 2
    rep = ResearchReport(video_id="t", sources=[Source(id="S1", claim="x", source_title="y",
                                                       url="https://example.org", verified=True, verified_by="me")])
    probs = validate_research(s, rep)
    assert [p["severity"] for p in probs] == ["critical"]  # only the untagged statistic remains


def test_clock_times_are_not_statistics():
    s = parse_script("---\ntitle: t\n---\n9:04 p.m. The dishes are done.\n\n10:58. You look up.\n\nAt 9:58, 40 people came.")
    probs = validate_research(s, None)
    assert [p["message"].split(":")[0] for p in probs if p["severity"] == "critical"] == ["¶3"]
