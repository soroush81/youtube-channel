"""Animation engine (modules/motion_short.py): canvas, determinism, captions, scene cache."""
import subprocess

import pytest

from modules import motion_short as ms


@pytest.fixture(autouse=True)
def vertical():
    ms.set_canvas("9:16")
    yield
    ms.set_canvas("9:16")


def test_set_canvas_changes_document_size():
    assert ms.set_canvas("16:9") == (1920, 1080)
    assert 'viewBox="0 0 1920 1080"' in ms.doc("")
    ms.set_canvas("9:16")
    assert 'viewBox="0 0 1080 1920"' in ms.doc("")


def test_camera_never_shows_past_the_edges():
    # zooming toward a corner is clamped so the frame stays filled
    out = ms.camera("<rect/>", 1.0, zoom=1.2, cx=0, cy=0)
    assert "translate(-450.00 -800.00)" in out


def test_frames_are_deterministic():
    p = ms.Look("#c9736b", "#f1c9a5", "#a0522d", "long")
    f = lambda t: ms.doc(ms.actor(p, 540, 900, 1.5, **ms.idle(t, 2)) + ms.particles(t, 20, 3, (0, 0, 1080, 1920)))
    assert f(1.234) == f(1.234)
    assert f(1.234) != f(2.5)


def test_captions_group_short_and_break_on_punctuation():
    words = [ms.Word(w, i * 0.3, i * 0.3 + 0.25) for i, w in enumerate("Two people. Same memory. Same hesitation.".split())]
    groups = [" ".join(w.text for w in g) for g in ms.caption_groups(words)]
    assert groups == ["Two people.", "Same memory.", "Same hesitation."]
    svg = ms.captions(0.35, ms.caption_groups(words), {"memory"}, y=1290)
    assert "people." in svg and "memory" not in svg


def test_scene_key_is_stable_and_sensitive():
    assert ms.scene_key("a", (1.0, 2.0), sorted({"x", "y"})) == ms.scene_key("a", (1.0, 2.0), sorted({"y", "x"}))
    assert ms.scene_key("a", 1.0) != ms.scene_key("a", 1.01)
    ms.set_canvas("16:9")
    k169 = ms.scene_key("a")
    ms.set_canvas("9:16")
    assert k169 != ms.scene_key("a")


def _bg(t: float) -> str:
    return ms.doc(f'<rect width="{ms.W}" height="{ms.H}" fill="#{int(t * 200) % 256:02x}4060"/>')


def test_render_scenes_reuses_unchanged_scenes(tmp_path):
    ms.set_canvas("16:9")
    cuts = [(0.0, "k0"), (0.2, "k1")]
    out, st = ms.render_scenes(_bg, cuts, 0.4, tmp_path / "a.mp4", tmp_path / "cache", fps=10, workers=2)
    assert st == {"rendered": 2, "cached": 0}
    _, st = ms.render_scenes(_bg, [(0.0, "k0"), (0.2, "k1b")], 0.4, tmp_path / "b.mp4", tmp_path / "cache", fps=10, workers=2)
    assert st == {"rendered": 1, "cached": 1}
    size = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height,nb_frames", "-of", "csv=p=0", str(out)],
                          capture_output=True, text=True).stdout.strip()
    assert size == "1920,1080,4"
