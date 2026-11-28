import subprocess

from modules.audio_quality_control import qc_audio


def make(path, filt, dur_inputs):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *dur_inputs, "-filter_complex", filt, "-ar", "44100", "-ac", "1",
                    str(path)], check=True)


def test_detects_gap_and_passes_clean_audio(tmp_path):
    gap = tmp_path / "gap.wav"
    make(gap, "[0][1][2]concat=n=3:v=0:a=1", ["-f", "lavfi", "-i", "sine=f=220:d=3", "-f", "lavfi", "-i",
                                               "anullsrc=r=44100:cl=mono:d=3", "-f", "lavfi", "-i", "sine=f=330:d=3"])
    r = qc_audio(gap)
    assert not r.passed and any(i.check == "unexpected_silence" for i in r.issues)
    assert abs(r.duration_s - 9.0) < 0.1
    clean = tmp_path / "clean.wav"
    make(clean, "[0]volume=2.0", ["-f", "lavfi", "-i", "sine=f=220:d=4"])
    r2 = qc_audio(clean)
    assert r2.passed, r2.issues


def test_clipping_detected(tmp_path):
    loud = tmp_path / "loud.wav"
    make(loud, "[0]volume=12", ["-f", "lavfi", "-i", "sine=f=220:d=2"])
    r = qc_audio(loud)
    assert any(i.check == "clipping" for i in r.issues)


def test_missing_file_is_critical(tmp_path):
    r = qc_audio(tmp_path / "nope.wav")
    assert not r.passed and r.issues[0].severity == "critical"
