"""Short from video 8 (ADHD), new format (owner, 2026-12-19: pitch + merge approved, voices Ellie = Sarah, Ben = Will).

Audio only: excerpt of the approved video-8 narration (tempo 1.25, no research paragraphs) with Ben's and Ellie's
lines in their own voices (takes recorded 2026-12-19, 346 credits incl. candidates) and the story-tied follow line.
No new TTS here: every take already exists in data/projects/short-adhd-just-focus/voices/.

Run:  python stories/adhd_short_audio.py   -> audio/narration.wav + manifest.json + scripts/script_v003_text.md
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.common import atomic_write_text, now_iso, read_json, write_json  # noqa: E402
from modules.short_excerpt import build_excerpt_audio  # noqa: E402
from modules.subtitle_generator import map_to_display, words_from_alignment  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "projects" / "adhd-just-focus"
DST = ROOT / "data" / "projects" / "short-adhd-just-focus"
VOICES = DST / "voices"
SCRIPT_TEXT = "script_v003_text.md"   # v001 = first closing line (follow); text-only base, image directives -> script_v003.md
TITLE = "It Was a Five-Minute Email. It Took All Day."
CHAR_TEMPO = 1.1     # dialogue a little slower than the 1.25 narration; Ellie's long line 0.9 (measured ~229 wpm at 1.1)
WATCH_TEMPO = 1.2   # take 1 measured ~146 wpm raw -> ~175 at 1.2, like the narration
FOLLOW_TEMPO = 1.0   # measured: at 1.2 the line ran ~215 wpm vs ~180 narration (rule: re-recorded lines not >10% faster)

# take name -> (wav file, display text, tempo, speaker)
TAKES = {
    "ben_one_email": ("ben_will_one_email.wav", "\"You were home all day. It's one email. If you really cared, you'd just do it.\"", CHAR_TEMPO, "ben"),
    "ellie_i_know": ("ellie_sarah_i_know.wav", "\"I know.\"", CHAR_TEMPO, "ellie"),
    "ellie_starting": ("ellie_sarah_starting.wav", "\"I wasn't avoiding it. I was trying to start it all day. Starting is the hard part.\"", 0.9, "ellie"),
    "ben_first_line": ("ben_will_first_line.wav", "\"Read me the first line.\"", CHAR_TEMPO, "ben"),
    # v2 closing line (owner chose option C, 2026-12-19: "همون سی خوبه، تأیید، ضبطش کن"): points to the long video
    "follow": ("narrator_annie_watch_t1.wav", "What actually helped her? It's in the full story, linked below. If this felt familiar, follow.", WATCH_TEMPO, "narrator"),
}

# (source paragraph, first word, end word (exclusive) or None, section[, take dir])
def clips(tk: Path) -> list[tuple]:
    return [(0, 0, None, "HOOK"),                       # five-minute email ... still says "Hi Mark."
            (8, 0, 13, "STORY"),                        # She looks up at eleven. ... it's two.
            (14, 0, 12, "STORY"),                       # At six, Ben comes home. He sees the laptop, the same email.
            (0, 0, None, "STORY", tk / "ben_one_email"),
            (16, 0, 2, "STORY"),                        # Ellie says,
            (0, 0, None, "STORY", tk / "ellie_i_know"),
            (16, 4, None, "STORY"),                     # She's heard versions ... Lazy.
            (21, 0, None, "STORY"),                     # Later that night ... She explains.
            (22, 0, 18, "STORY"),                       # She shows Ben her day ... coffee gone cold.
            (0, 0, None, "STORY", tk / "ellie_starting"),
            (25, 0, 19, "CONCLUSION"),                  # The next morning ... and says,
            (0, 0, None, "CONCLUSION", tk / "ben_first_line"),
            (26, 0, None, "CONCLUSION"),                # It takes five minutes ...
            (0, 0, None, "CONCLUSION", tk / "follow")]


def _ff(*a: str) -> None:
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)


def take_dir(tk: Path, name: str) -> Path:
    wav, display, tempo, speaker = TAKES[name]
    d = tk / name
    (d / "audio").mkdir(parents=True, exist_ok=True)
    _ff("-i", str(VOICES / wav), "-af", f"atempo={tempo},loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "44100", "-ac", "1",
        str(d / "audio" / "narration.wav"))
    al = read_json(VOICES / wav.replace(".wav", ".alignment.json"))
    words = map_to_display(words_from_alignment(al, time_scale=1 / tempo), [(w, 0) for w in display.split()])
    write_json(d / "audio" / "manifest.json", {"narrator": {"speaker": speaker, "tempo": tempo},
                                                "segments": [], "words": [w.__dict__ for w in words]})
    return d


def build() -> float:
    with tempfile.TemporaryDirectory() as td:
        tk = Path(td) / "takes"
        for name in TAKES:
            take_dir(tk, name)
        src = Path(td) / "adhd-just-focus"
        (src / "audio").mkdir(parents=True)
        (src / "audio" / "manifest.json").write_bytes((SRC / "audio" / "manifest.json").read_bytes())
        _ff("-i", str(SRC / "audio" / "narration.mp3"), "-ar", "44100", "-ac", "1", str(src / "audio" / "narration.wav"))
        texts = build_excerpt_audio(src, DST, clips(tk), TITLE, gap=0.3, end_pad=1.2)
    m = read_json(DST / "audio" / "manifest.json")
    m["narrator"] = {"voice_id": "XW70ikSsadUbinwLMZ5w", "model_id": "eleven_v3", "tempo": 1.25,
                     "source": "excerpt of adhd-just-focus/audio/narration.mp3 (approved, tempo 1.25) + character takes "
                               "(Ellie = Sarah, Ben = Will, tempo 1.1) + closing line (Annie, take 1, tempo 1.2)"}
    m["created_at"] = now_iso()
    write_json(DST / "audio" / "manifest.json", m)
    p = texts
    script = f"""---
title: "{TITLE}"
format: short
video_id: short-adhd-just-focus
source: "Excerpt of the approved video 8 script (adhd-just-focus, script_v005) without research paragraphs; Ben and Ellie in their own voices; closing line points to the full video (owner chose it 2026-12-19). Owner approved the pitch 2026-12-19."
---

## HOOK
{p[0]}

## STORY
{p[1]}

{p[2]}

{{ben}}{p[3]}

{p[4]}

{{ellie}}{p[5]}

{p[6]}

{p[7]}

{p[8]}

{{ellie}}{p[9]}

## CONCLUSION
{p[10]}

{{ben}}{p[11]}

{p[12]}

{p[13]}
"""
    atomic_write_text(DST / "scripts" / SCRIPT_TEXT, script)
    return m["duration"]


if __name__ == "__main__":
    print("duration:", build())
