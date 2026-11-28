"""Phase 4: subtitles, narration (mocked API), visuals, video assembly, metadata, thumbnails, final QC."""
import base64
import json
import subprocess
from pathlib import Path

import pytest

from modules.script_format import parse_script
from modules.subtitle_generator import (Word, build_cues, map_to_display, parse_srt, to_srt, validate_cues,
                                        words_from_alignment)


def alignment_for(text: str, cps: float = 15.0) -> dict:
    chars = list(text)
    starts = [i / cps for i in range(len(chars))]
    return {"characters": chars, "character_start_times_seconds": starts,
            "character_end_times_seconds": [s + 1 / cps for s in starts]}


def test_cues_and_aliases_never_leak_into_subtitles():
    tts = "[warmly] Keer-kuh-gard wrote this. [softly] She felt alone."
    tw = words_from_alignment(alignment_for(tts), time_scale=1 / 0.92)
    assert [w.text for w in tw] == ["Keer-kuh-gard", "wrote", "this.", "She", "felt", "alone."]
    disp = [(w, 0) for w in "Kierkegaard wrote this. She felt alone.".split()]
    words = map_to_display(tw, disp)
    assert [w.text for w in words][0] == "Kierkegaard"
    assert all(b.start >= a.start for a, b in zip(words, words[1:]))
    cues = build_cues(words)
    assert not validate_cues(cues)
    assert "[" not in to_srt(cues) and "Keer" not in to_srt(cues)


def test_tempo_scales_timing():
    a = alignment_for("Hello there.")
    assert words_from_alignment(a, 1 / 0.5)[-1].end == pytest.approx(words_from_alignment(a)[-1].end * 2)


def test_cue_rules_and_srt_roundtrip():
    words = [Word(f"word{i}" + ("." if i % 7 == 6 else ""), i * 0.3, i * 0.3 + 0.25, 0) for i in range(60)]
    cues = build_cues(words)
    assert all(len(l) <= 42 for c in cues for l in c.text.split("\n"))
    assert all(c.text.count("\n") <= 1 for c in cues)
    assert all(b.start >= a.end for a, b in zip(cues, cues[1:]))
    back = parse_srt(to_srt(cues))
    assert [c.text for c in back] == [c.text for c in cues]


def test_script_cues_and_key_text():
    s = parse_script("---\ntitle: t\n---\n## HOOK\n<!-- text: Alone. -->\n[warmly] Hi. [softly] She's alone. [S1]\n")
    p = s.paragraphs[0]
    assert p.text == "Hi. She's alone." and p.tts_text == "[warmly] Hi. [softly] She's alone."
    assert p.key_text == "Alone." and p.sources == ["S1"]


class FakeClient:
    def __init__(self):
        self.calls = 0

    def text_to_speech(self, voice_id, text, model_id, settings, with_timestamps=True, **kw):
        from modules.elevenlabs_client import TTSResult
        self.calls += 1
        n = 44100 * 2  # 2 s of quiet tone-free PCM is fine for timing tests
        import numpy as np
        pcm = (np.sin(np.linspace(0, 440 * 2 * np.pi * 2, n)) * 3000).astype("<i2").tobytes()
        return TTSResult(audio=pcm, output_format="pcm_44100", sample_rate=44100,
                         alignment=alignment_for(text, cps=len(text) / 1.9), character_cost=len(text) // 2)


def test_narration_generates_once_then_reuses_cache(tmp_path):
    from modules.cost_tracker import ApprovalRequired, CostTracker
    from modules.narration import estimate, generate
    s = parse_script("---\ntitle: t\nformat: short\n---\n## HOOK\nShe waited.\n\n[PAUSE 1.0]\n\n## INSIGHT\nThen she left.\n")
    out = tmp_path / "audio"
    with pytest.raises(ApprovalRequired):
        generate(s, out, approve=False, client=FakeClient(),
                 tracker=CostTracker(tmp_path / "c.json", approve=False, interactive=False))
    client = FakeClient()
    m = json.loads(Path(generate(s, out, client=client, tracker=CostTracker(tmp_path / "c.json", approve=True,
                                                                             interactive=False))).read_text())
    assert client.calls == 2 and estimate(s, out)["to_generate"] == 0
    seg = m["segments"]
    gap = seg[1]["start"] - seg[0]["end"]
    assert gap == pytest.approx(0.45 + 1.0, abs=0.05)  # paragraph gap + scripted pause
    assert abs(m["duration"] - (seg[-1]["end"])) < 0.1
    client2 = FakeClient()
    generate(s, out, client=client2, tracker=CostTracker(tmp_path / "c.json", approve=False, interactive=False))
    assert client2.calls == 0  # fully cached: no paid calls, no approval needed


def manifest_for(script, dur=30.0):
    segs, words, t = [], [], 0.0
    per = dur / len(script.paragraphs)
    for p in script.paragraphs:
        ws = p.text.split()
        for i, w in enumerate(ws):
            words.append({"text": w, "start": t + i * per / len(ws), "end": t + (i + 1) * per / len(ws) - 0.05,
                          "paragraph": p.index})
        segs.append({"index": p.index, "section": p.section, "start": t, "end": t + per - 0.3,
                     "pause_after": p.pause_after})
        t += per
    return {"duration": dur, "segments": segs, "words": words}


def test_visual_plan_motifs_keytext_and_no_triple_repeats(tmp_path):
    from modules.visual_asset_manager import build_visuals
    s = parse_script("---\ntitle: v\n---\n## HOOK\nA party full of friends and lights. She feels alone.\n\n"
                     "## INSIGHT\nLoneliness is quiet. Alone again, empty and silent.\n\n"
                     "## INSIGHT\nAlone, lonely, invisible in the empty room.\n\n## CONCLUSION\nMaybe hope begins.\n")
    scenes, sb = build_visuals(s, manifest_for(s, 40.0), tmp_path, "16:9")
    motifs = [sc.motif for sc in scenes]
    assert not any(a == b == c for a, b, c in zip(motifs, motifs[1:], motifs[2:]))
    assert scenes[-1].motif == "dawn" and sb.exists()
    assert any(sc.key_text == "She feels alone." for sc in scenes)
    reg = json.loads((tmp_path / "assets.json").read_text())
    assert len(reg) == len(scenes) and all(a["license"] and a["source"] for a in reg)


def test_render_preview_duration_matches_audio(tmp_path):
    from modules.video_editor import render_video
    from modules.visual_asset_manager import build_visuals
    s = parse_script("---\ntitle: r\n---\n## HOOK\nShe feels alone.\n\n## CONCLUSION\nMaybe hope begins.\n")
    m = manifest_for(s, 4.0)
    scenes, _ = build_visuals(s, m, tmp_path / "vis", "16:9")
    wav = tmp_path / "n.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=f=220:d=4", str(wav)], check=True)
    out = render_video(scenes, wav, tmp_path / "out.mp4", "16:9", preview=True,
                       captions=build_cues([Word(**w) for w in m["words"]]))
    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=width,height",
                                      "-of", "json", str(out)], capture_output=True, text=True).stdout)
    assert abs(float(info["format"]["duration"]) - 4.0) < 0.1
    assert (info["streams"][0]["width"], info["streams"][0]["height"]) == (960, 540)


def test_chapters_follow_youtube_rules():
    from modules.youtube_metadata import compute_chapters
    m = {"duration": 600, "segments": [{"section": s, "start": t} for s, t in
                                       [("HOOK", 0.3), ("SITUATION", 12), ("QUESTION", 70), ("STORY", 75),
                                        ("INSIGHT", 240), ("CONCLUSION", 590)]]}
    ch = compute_chapters(m, {"HOOK": "Friday night"})
    assert ch[0]["time"] == "0:00" and ch[0]["title"] == "Friday night"
    secs = [c["seconds"] for c in ch] + [600]
    assert all(b - a >= 10 for a, b in zip(secs, secs[1:])) and len(ch) >= 3
    assert compute_chapters({"duration": 40, "segments": [{"section": "HOOK", "start": 0}]}) == []


def test_metadata_validation_blocks_clickbait():
    from modules.youtube_metadata import DISCLOSURE, validate_metadata
    meta = {"title_options": ["You Won't Believe Why You're Lonely", "A", "B"], "recommended_title": "A",
            "description": "x", "tags": ["a"], "thumbnail_text": "Alone at the Table"}
    issues = validate_metadata(meta, "x\n\n" + DISCLOSURE, [], "short")
    assert any(i["severity"] == "critical" for i in issues)


def test_thumbnail_contrast_check(tmp_path):
    from modules.thumbnail_generator import render_thumbnail
    dark = render_thumbnail("Alone at the Table", "solitary", 1, tmp_path / "a.jpg")
    assert dark["passed"] and dark["contrast_ratio"] >= 4.5 and dark["bytes"] < 2_000_000
    assert Path(dark["small_preview"]).exists()


def test_image_directives_drive_scenes(tmp_path):
    from PIL import Image
    from modules.visual_asset_manager import build_visuals
    Image.new("RGB", (540, 960), (200, 120, 90)).save(tmp_path / "a.png")
    Image.new("RGB", (540, 960), (40, 50, 70)).save(tmp_path / "b.png")
    s = parse_script("---\ntitle: i\n---\n## HOOK\n<!-- image: a.png -->\n<!-- image: b.png | from: she feels alone -->\n"
                     "They laugh together tonight. Then she feels alone.\n")
    assert s.paragraphs[0].images == [{"file": "a.png", "from": None}, {"file": "b.png", "from": "she feels alone"}]
    scenes, _ = build_visuals(s, manifest_for(s, 10.0), tmp_path, "9:16")
    assert [sc.motif for sc in scenes] == ["illustration", "illustration"]
    words = manifest_for(s, 10.0)["words"]
    she = next(w for w in words if w["text"] == "she")
    assert abs(scenes[1].start - (she["start"] - 0.2)) < 0.01
    assert Image.open(scenes[0].asset).size == (1242, 2208)
    reg = json.loads((tmp_path / "assets.json").read_text())
    assert all("Original illustration" in a["license"] for a in reg)
