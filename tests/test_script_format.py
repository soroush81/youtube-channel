from modules.script_format import parse_script, render_script

SAMPLE = """---
title: Test
format: long
---
## HOOK
<!-- visual: rain on glass -->
Maya waited. [S1]

[PAUSE 1.5]

## SITUATION
Second paragraph here.
Still the same paragraph.
"""


def test_parse_sections_pauses_visuals_sources():
    s = parse_script(SAMPLE)
    assert s.title == "Test" and s.format == "long"
    assert [p.section for p in s.paragraphs] == ["HOOK", "SITUATION"]
    assert s.paragraphs[0].pause_after == 1.5
    assert s.paragraphs[0].visual == "rain on glass"
    assert s.paragraphs[0].sources == ["S1"]
    assert s.paragraphs[0].text == "Maya waited."
    assert s.paragraphs[1].text == "Second paragraph here. Still the same paragraph."


def test_roundtrip():
    s = parse_script(SAMPLE)
    s2 = parse_script(render_script(s))
    assert [(p.section, p.raw, p.pause_after, p.visual) for p in s.paragraphs] == \
           [(p.section, p.raw, p.pause_after, p.visual) for p in s2.paragraphs]


def test_duration_estimate_includes_pauses():
    s = parse_script(SAMPLE)
    assert abs(s.estimated_seconds(150) - (s.word_count / 150 * 60 + 1.5)) < 1e-6
