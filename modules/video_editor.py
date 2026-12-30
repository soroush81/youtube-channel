"""FFmpeg video assembly (provider-independent: it only needs scene images/clips + timings).

Pipeline:
1. Each scene -> a clip with slow camera motion (push in/out, drift), soft film grain and a
   vignette. Clips are rendered slightly longer so neighbors can crossfade.
2. Clips are joined with crossfades (xfade); fade from/to black at the very start/end.
3. One ASS overlay draws key lines (typography) and, optionally, burned-in captions.
4. Narration (+ optional licensed music, ducked under the voice) is muxed; loudness mastered.

Modes: preview (half resolution, fast) and final (1080p, high quality). Aspects 16:9 and 9:16.
Shorts and long videos burn 1-3 word captions in by default (owner, 2026-12-19); the SRT is still written.
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

from modules.common import get_logger
from modules.subtitle_generator import Cue

log = get_logger("video")

from modules.common import ROOT

FONT_DIR = str(ROOT / "assets" / "fonts")   # Nunito (key lines); Inter (captions) resolves via fontconfig
XFADE = 0.8
FPS = 30


@dataclass
class RenderProfile:
    name: str
    width: int
    height: int
    crf: int
    preset: str
    audio_bitrate: str = "192k"


def profile(aspect: str, preview: bool) -> RenderProfile:
    w, h = (1920, 1080) if aspect == "16:9" else (1080, 1920)
    if preview:
        return RenderProfile("preview", w // 2, h // 2, 30, "veryfast", "128k")
    return RenderProfile("final", w, h, 16, "slow", "192k")   # owner 2026-12-19: no unnecessary compression


def _run(args: list[str]) -> None:
    proc = subprocess.run(["ffmpeg", "-v", "error", "-y", *args], capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed: {proc.stderr[-800:]}")


def _motion_filter(motion: str, w: int, h: int, dur: float) -> str:
    """Slow, subtle camera motion via zoompan on a 3x-upscaled still (sub-pixel smooth).

    Constant output size (zoompan ``s=``) keeps the filter graph stable.
    """
    n = max(1, int(round(dur * FPS)))
    up = f"scale={w * 3}:-2:flags=bicubic"
    if motion in ("push_in", "push_out"):
        z = f"1.0+0.07*on/{n}" if motion == "push_in" else f"1.07-0.07*on/{n}"
        x, y = "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    else:  # drift: fixed slight zoom, pan across the spare width
        z = "1.06"
        frac = f"on/{n}" if motion == "drift_right" else f"(1-on/{n})"
        x, y = f"(iw-iw/zoom)*{frac}", "ih/2-(ih/zoom/2)"
    return f"{up},zoompan=z='{z}':x='{x}':y='{y}':d=1:s={w}x{h}:fps={FPS}"


def render_scene_clip(image: Path, out: Path, motion: str, dur: float, prof: RenderProfile) -> Path:
    """Intermediate clip: fast preset at high quality (the final encode sets delivery quality)."""
    if motion.startswith("anim:"):  # pre-rendered animation: cut [offset, offset + dur], hold the last frame if short
        tmp = out.with_name(out.stem + ".partial.mp4")
        # animations already carry their own vignette; film grain on flat vector art only costs bitrate and blurs edges
        vf = (f"scale={prof.width}:{prof.height}:flags=lanczos,tpad=stop_mode=clone:stop_duration={dur:.3f},format=yuv420p")
        _run(["-ss", motion[5:], "-i", str(image), "-t", f"{dur:.3f}", "-vf", vf, "-r", str(FPS),
              "-c:v", "libx264", "-preset", "fast", "-crf", str(max(10, prof.crf - 6)), "-pix_fmt", "yuv420p",
              "-threads", "2", "-an", str(tmp)])
        tmp.replace(out)
        return out
    vf = (f"{_motion_filter(motion, prof.width, prof.height, dur)},"
          f"noise=alls=6:allf=t+u,vignette=angle=PI/5,format=yuv420p")
    tmp = out.with_name(out.stem + ".partial.mp4")  # only a complete clip ever gets the cached name
    _run(["-loop", "1", "-framerate", str(FPS), "-i", str(image), "-t", f"{dur:.3f}", "-vf", vf,
          "-c:v", "libx264", "-preset", "fast", "-crf", str(max(10, prof.crf - 6)), "-pix_fmt", "yuv420p",
          "-threads", "2", "-an", str(tmp)])
    tmp.replace(out)
    return out


def join_with_crossfades(clips: list[Path], durations: list[float], out: Path, prof: RenderProfile) -> Path:
    """clips[i] lasts durations[i] + XFADE (the last: + XFADE/2). Output length = sum(durations)."""
    total = sum(durations)
    if len(clips) == 1:
        vf = f"fade=in:st=0:d=0.6,fade=out:st={total - 1.0:.3f}:d=1.0,format=yuv420p"
        _run(["-i", str(clips[0]), "-vf", vf, "-c:v", "libx264", "-preset", prof.preset, "-crf", str(prof.crf), str(out)])
        return out
    inputs: list[str] = []
    for c in clips:
        inputs += ["-i", str(c)]
    parts, prev, offset = [], "[0:v]", 0.0
    for i in range(1, len(clips)):
        offset += durations[i - 1]
        label = f"[x{i}]"
        parts.append(f"{prev}[{i}:v]xfade=transition=fade:duration={XFADE}:offset={offset - XFADE / 2:.3f}{label}")
        prev = label
    parts.append(f"{prev}fade=in:st=0:d=0.6,fade=out:st={total - 1.0:.3f}:d=1.0,format=yuv420p[v]")
    _run([*inputs, "-filter_complex", ";".join(parts), "-map", "[v]", "-t", f"{total:.3f}", "-c:v", "libx264",
          "-preset", prof.preset, "-crf", str(prof.crf), "-r", str(FPS), str(out)])
    return out


# ---------------------------------------------------------------- key-line placement
def _wrap_key(text: str, max_chars: int = 18) -> str:
    """Wrap a key line into at most two lines, choosing the most even split."""
    import math
    import textwrap
    if len(text) <= max_chars:
        return text
    best = None
    for w in range(math.ceil(len(text) / 2), len(text) + 1):
        lines = textwrap.wrap(text, width=w)
        if len(lines) == 2:  # exactly two lines; a single wide line is what we are avoiding
            diff = abs(len(lines[0]) - len(lines[-1]))
            if best is None or diff < best[0]:
                best = (diff, lines)
            if diff <= 2:
                break
    return "\n".join(best[1]) if best else text


def choose_text_position(image: Path, width: int, height: int, text: str, font_px: int,
                         avoid_bottom: bool = False) -> tuple[int, int]:
    """Pick the calmest area of the scene for a key line (fewest edges = no faces/details under the text).

    Candidates: top, upper corners, middle and sides; a small bias prefers the top-center position.
    """
    import numpy as np
    from PIL import Image

    rgb_im = Image.open(image).convert("RGB")
    r = max(width / rgb_im.width, height / rgb_im.height) * 1.04  # roughly what the camera shows mid-move
    rgb_im = rgb_im.resize((int(rgb_im.width * r), int(rgb_im.height * r)))
    x0, y0 = (rgb_im.width - width) // 2, (rgb_im.height - height) // 2
    rgb = np.asarray(rgb_im, np.float32)[y0:y0 + height, x0:x0 + width]
    a = rgb.mean(axis=2)
    R, G, B = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    # warm, saturated pixels = faces, skin, characters' clothes, props: text should not sit on them
    character = ((R > 110) & (R > G) & (G > B) & (R - B > 45)).astype(np.float32)
    gy, gx = np.gradient(a)
    edges = np.hypot(gx, gy)
    # "occupied" = within ~30 px of any visible edge (bubbles, clocks, dividers, outlines): text must
    # not just avoid lines, it must avoid whole objects
    from PIL import ImageFilter
    small = Image.fromarray(((edges > 6) * 255).astype(np.uint8)).resize((width // 4, height // 4))
    occupied = np.asarray(small.filter(ImageFilter.MaxFilter(15)).resize((width, height)), np.float32) / 255.0
    lines = text.split("\n")
    bw = min(width - 80, int(max(len(l) for l in lines) * font_px * 0.56) + 60)
    bh = int(len(lines) * font_px * 1.25) + 50
    vertical = height > width
    if vertical:
        grid = [(0.5, y, b) for y, b in ((0.18, 0.0), (0.28, 0.05), (0.40, 0.15))]
    else:
        grid = [(x, y, b) for y, b in ((0.15, 0.0), (0.24, 0.03), (0.33, 0.08), (0.42, 0.15), (0.52, 0.30))
                for x in (0.22, 0.3, 0.38, 0.5, 0.62, 0.7, 0.78)]
    best, best_score = (width // 2, int(height * 0.17)), 1e18
    for fx, fy, bias in grid:
        cx, cy = int(width * fx), int(height * fy)
        l, t = max(0, cx - bw // 2), max(0, cy - bh // 2)
        if cx + bw // 2 > width - 40 or cx - bw // 2 < 40:
            continue  # keep the box inside the frame with a margin
        region = edges[t:t + bh, l:l + bw]
        if region.size == 0:
            continue
        score = (10.0 * float(occupied[t:t + bh, l:l + bw].mean()) + 0.3 * float(region.mean())
                 + 150.0 * float(character[t:t + bh, l:l + bw].mean())) * (1 + bias) + 0.05 * bias
        if score < best_score:
            best, best_score = (cx, cy), score
    return best


# ---------------------------------------------------------------- ASS overlay
def _ass_time(t: float) -> str:
    t = max(0.0, t)
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def _ass_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace("{", "(").replace("}", ")").replace("\n", "\\N")


def build_ass(width: int, height: int, key_lines: list[tuple[float, float, str]], captions: list[Cue] | None,
              vertical: bool, lift_at=None) -> str:
    """Key lines: large, light, centered on a soft dark box (legible over any image, incl. white phone screens).
    Captions: readable box at the bottom (or lower third for 9:16)."""
    s = height / 1080 if not vertical else width / 1080
    key_size = int((78 if not vertical else 88) * s)
    cap_size = int((46 if not vertical else 62) * s)
    cap_margin = int((70 if not vertical else 440) * s)  # 9:16: lower, still above the Shorts title/buttons (owner, 2026-12-06)
    key_margin_v = int(height * (0.26 if not vertical else 0.22))
    word_size = int((66 if not vertical else 92) * s)      # word captions (owner 2026-12-19): 1-3 spoken words
    word_ol = 6 if not vertical else 8
    word_margin = int((54 if not vertical else 440) * s)
    # ASS colors are &HAABBGGRR. warm_light F2E6D8 -> D8E6F2 ; ink 14161A -> 1A1614
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Key,Nunito,{key_size},&H00D8E6F2,&H00D8E6F2,&H5A1A1614,&H5A1A1614,-1,0,0,0,100,100,0,0,3,{max(8, int(22 * s))},0,8,{int(120 * s)},{int(120 * s)},{key_margin_v},1
Style: Caption,Inter Medium,{cap_size},&H00FFFFFF,&H00FFFFFF,&H501A1614,&H501A1614,0,0,0,0,100,100,0,0,3,{max(2, int(10 * s))},0,2,{int(160 * s)},{int(160 * s)},{cap_margin},1
Style: Word,Nunito,{word_size},&H00FFFFFF,&H00FFFFFF,&H00221A16,&H8C000000,-1,0,0,0,100,100,1,0,1,{max(3, int(word_ol * s))},{max(1, int(3 * s))},2,{int(120 * s)},{int(120 * s)},{word_margin},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    for item in key_lines:
        start, end, text = item[:3]
        pos = item[3] if len(item) > 3 else None
        if pos:
            x, y = pos
            tag = f"{{\\an5\\move({x},{y + 14},{x},{y},0,700)\\fad(600,800)}}"
        else:
            tag = "{\\fad(700,900)}"
        ev.append(f"Dialogue: 1,{_ass_time(start)},{_ass_time(end)},Key,,0,0,0,,{tag}{_ass_escape(text)}")

    def _n(t: str) -> str:
        return re.sub(r"[^a-z0-9]", "", t.lower())

    if captions and isinstance(captions[0], dict):          # word timings -> 1-3 word captions
        ev += word_caption_events(captions, key_lines, lift_at, width, height, word_margin)
        captions = []
    for c in captions or []:
        # a caption that repeats an on-screen key line is redundant: the key line carries it
        if any(_n(c.text) and _n(c.text) in _n(k[2]) and c.start < k[1] and c.end > k[0] for k in key_lines):
            continue
        ev.append(f"Dialogue: 0,{_ass_time(c.start)},{_ass_time(c.end)},Caption,,0,0,0,,{_ass_escape(c.text)}")
    return head + "\n".join(ev) + "\n"


WORD_YELLOW = "&H003BC3F5&"          # #F5C33B (ASS is BGR)


WORD_CREAM, WORD_KEY = "&HDDEBF3&", "&H8EB4F0&"      # #F3EBDD, #F0B48E (soft terracotta): used when words carry "hl"


def word_groups(words: list[dict], max_words: int = 3, max_chars: int = 18) -> list[list[dict]]:
    """Groups of 1-3 spoken words; never across a sentence end or a paragraph. A highlighted phrase ("hl") stays in one group."""
    groups, cur = [], []
    for w in words:
        if not w.get("text", "").strip():
            continue
        if cur and (bool(w.get("hl")) != bool(cur[-1].get("hl")) or len(cur) == max_words or len(" ".join(x["text"] for x in cur + [w]).strip("\"\u201c\u201d")) > max_chars
                    or w.get("paragraph") != cur[-1].get("paragraph")):
            groups.append(cur)
            cur = []
        cur.append(w)
        if re.search(r"[.?!:;,]\W*$", w["text"].strip()):
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    # a single plain word left alone just before a highlighted phrase takes the word before it along ("can't say" / "I miss you.")
    for p, g, n in zip(groups, groups[1:], groups[2:]):
        if (len(g) == 1 and not g[0].get("hl") and n[0].get("hl") and len(p) == max_words and p[-1].get("paragraph") == g[0].get("paragraph")
                and not p[-1].get("hl") and not re.search(r"[.?!:;,]\W*$", p[-1]["text"].strip())):
            g.insert(0, p.pop())
    return groups


def _norm_txt(t: str) -> str:
    return re.sub(r"[^a-z0-9]", "", re.sub(r"\\N|\{[^}]*\}", " ", t).lower())


def frame_gray(video: Path, t: float, w: int = 480, h: int = 270):
    """One grayscale frame (downscaled) of a clip at time t, as a float array."""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0.0, t):.3f}", "-i", str(video), "-frames:v", "1",
                          "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    if len(raw) < w * h:
        return None
    return np.frombuffer(raw[:w * h], np.uint8).reshape(h, w).astype(np.float32)


def text_lift(gray, cap_px: int, margin: int, height: int) -> int:
    """Minimal lift (output px) so a caption clears drawn text/labels in the caption band of this frame.
    Dense edges = writing; sparse outlines (a body, a table edge) are fine under a caption. 0 if the band is clear or
    clearing it would push the caption too high (then it stays where viewers expect it)."""
    import numpy as np
    if gray is None:
        return 0
    k = gray.shape[0] / height
    gy, gx = np.gradient(gray)
    # writing has dense side edges; a floor line, table edge or shelf is only a horizontal line (2026-12-26: the floor
    # line of vertical scenes switched off most captions of short-owen-dogs)
    e = ((np.hypot(gx, gy) > 14) & (np.abs(gx) > 0.6 * np.abs(gy))).astype(np.float32)
    w = gray.shape[1]
    bottom = int((height - margin + cap_px * 0.35) * k)
    top = int((height - margin - cap_px * 1.25) * k)
    band = e[max(0, top):bottom, int(w * 0.25):int(w * 0.75)]
    rows = band.mean(axis=1) > 0.06
    if not rows.any():
        return 0
    y_top = (max(0, top) + int(np.argmax(rows))) / k            # highest written row in the band (output px)
    lift = int(height - margin - y_top + cap_px * 0.25)
    return lift if lift <= cap_px * 2.4 else 0


def word_caption_events(words: list[dict], key_lines: list | None = None, lift_at=None, width: int = 1920,
                        height: int = 1080, margin: int = 54) -> list[str]:
    """Burned-in captions (owner, 2026-12-19, reference screenshots): what is said at that moment, 1-3 words, bold
    rounded white with a dark outline, the word being spoken in yellow, a tiny pop when a new group starts."""
    ev = []
    groups = word_groups(words)
    keys = [(k[0], k[1], _norm_txt(k[2])) for k in key_lines or []]
    for gi, g in enumerate(groups):
        nxt = groups[gi + 1][0]["start"] if gi + 1 < len(groups) else g[-1]["end"] + 0.6
        g_end = min(nxt, g[-1]["end"] + 0.6)
        gt = _norm_txt(" ".join(x["text"] for x in g))
        # the scene itself shows writing in the caption band right then (a label, a pill): no caption on top of it
        if lift_at and lift_at(g[0]["start"]) > 0:
            continue
        # the same words are already on screen as a key line: don't say them twice (owner, 2026-12-19)
        if gt and any(gt in kt and g[0]["start"] < k1 and g_end > k0 for k0, k1, kt in keys):
            continue
        if "hl" in g[0]:                                    # story asks for calm captions: cream, only key phrases coloured, no pop
            parts = [(f"{{\\c{WORD_KEY}}}{_ass_escape(x['text'])}{{\\c{WORD_CREAM}}}" if x.get("hl") else _ass_escape(x["text"])) for x in g]
            ev.append(f"Dialogue: 0,{_ass_time(g[0]['start'])},{_ass_time(g_end)},Word,,0,0,0,,{{\\c{WORD_CREAM}}}{' '.join(parts)}")
            continue
        for wi, w in enumerate(g):
            st = w["start"]
            en = g[wi + 1]["start"] if wi + 1 < len(g) else g_end
            if en - st < 0.02:
                continue
            parts = [(f"{{\\c{WORD_YELLOW}}}{_ass_escape(x['text'])}{{\\c&H00FFFFFF&}}" if wj == wi else _ass_escape(x["text"]))
                     for wj, x in enumerate(g)]
            pop = "{\\fscx108\\fscy108\\t(0,90,\\fscx100\\fscy100)}" if wi == 0 else ""
            ev.append(f"Dialogue: 0,{_ass_time(st)},{_ass_time(en)},Word,,0,0,0,,{pop}{' '.join(parts)}")
    return ev


def finalize(video: Path, narration: Path, out: Path, prof: RenderProfile, ass_file: Path | None,
             music: dict | None = None) -> Path:
    """Overlay typography/captions, mix narration (+ ducked music), master, write MP4."""
    vf = f"ass={ass_file}:fontsdir={FONT_DIR}" if ass_file else "null"
    args = ["-i", str(video), "-i", str(narration)]
    if music:
        if not music.get("license") or not music.get("source"):
            raise RuntimeError("Music needs a recorded source and license before it can be used.")
        args += ["-stream_loop", "-1", "-i", str(music["file"])]
        gain = music.get("gain", 0.18)
        af = (f"[2:a]volume={gain}[m];[m][1:a]sidechaincompress=threshold=0.02:ratio=6:attack=30:release=600[md];"
              f"[1:a][md]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[a]")
    else:
        af = "[1:a]loudnorm=I=-16:TP=-1.5:LRA=11[a]"
    _run([*args, "-filter_complex", f"[0:v]{vf}[v];{af}", "-map", "[v]", "-map", "[a]", "-c:v", "libx264",
          "-preset", prof.preset, "-crf", str(prof.crf), "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac",
          "-b:a", prof.audio_bitrate, "-ar", "48000", "-shortest", "-movflags", "+faststart", str(out)])
    return out


def render_video(scenes: list, narration_wav: Path, out_path: Path, aspect: str = "16:9", preview: bool = True,
                 captions: list[Cue] | None = None, music: dict | None = None, work_dir: Path | None = None,
                 workers: int = 3) -> Path:
    """Full assembly. ``scenes`` are visual_asset_manager.Scene objects (or dicts) with assets.

    Scene clips render in parallel (zoompan is single-threaded); crossfades, typography,
    captions and audio are then done in ONE final encode.
    """
    from concurrent.futures import ThreadPoolExecutor

    prof = profile(aspect, preview)
    work = Path(work_dir or out_path.parent / f"_work_{prof.name}_{aspect.replace(':', 'x')}")
    work.mkdir(parents=True, exist_ok=True)
    get = (lambda s, k: s[k]) if scenes and isinstance(scenes[0], dict) else (lambda s, k: getattr(s, k))
    durations = [get(s, "end") - get(s, "start") for s in scenes]
    jobs = []
    for i, sc in enumerate(scenes):
        # every clip but the last overlaps the next by XFADE; transitions are centered on the
        # scene boundary, so the last clip needs XFADE/2 extra for the total to equal sum(durations)
        extra = XFADE if i < len(scenes) - 1 else XFADE / 2
        asset = Path(get(sc, "asset"))
        # cache key: same image + motion + length + profile -> reuse the clip (fast re-renders after small fixes)
        key = hashlib.md5(f"{asset.resolve()}|{asset.stat().st_mtime_ns}|{get(sc, 'motion')}|{durations[i] + extra:.3f}|"
                          f"{prof.width}x{prof.height}|{prof.crf}".encode()).hexdigest()[:12]
        anim = asset.with_suffix(".anim.mp4")       # a real animation (modules/svg_anim.py) replaces the camera move
        if anim.exists() and asset.with_suffix(".anim.json").exists():
            t0 = json.loads(asset.with_suffix(".anim.json").read_text())["t0"]
            offset = max(0.0, get(sc, "start") - (XFADE / 2 if i else 0) - t0)
            key = hashlib.md5(f"{anim.resolve()}|{anim.stat().st_mtime_ns}|{offset:.3f}|{durations[i] + extra:.3f}|"
                              f"{prof.width}x{prof.height}|{prof.crf}".encode()).hexdigest()[:12]
            jobs.append((anim, work / f"anim_{key}.mp4", f"anim:{offset:.3f}", durations[i] + extra))
            continue
        jobs.append((asset, work / f"scene_{key}.mp4", get(sc, "motion"), durations[i] + extra))

    def _clip(job):
        return job[1] if job[1].exists() and job[1].stat().st_size > 0 else render_scene_clip(*job, prof)

    with ThreadPoolExecutor(max_workers=workers) as pool:
        clips = list(pool.map(_clip, jobs))
    vertical = aspect == "9:16"
    key_px = int((88 if vertical else 78) * (prof.width / 1080 if vertical else prof.height / 1080))
    keys = []
    for sc in scenes:
        if not get(sc, "key_text"):
            continue
        txt = _wrap_key(get(sc, "key_text"), 16 if vertical else 18)
        pos = choose_text_position(Path(get(sc, "asset")), prof.width, prof.height, txt, key_px,
                                   avoid_bottom=bool(captions))
        keys.append((get(sc, "key_start"), get(sc, "key_end"), txt, pos))
    lift_at = None
    if captions and isinstance(captions[0], dict):          # word captions: lift them over drawn text (sampled frames)
        sc_ = prof.width / 1080 if vertical else prof.height / 1080
        cap_px, margin = int((92 if vertical else 66) * sc_), int((440 if vertical else 54) * sc_)

        def clear(sc) -> bool:                              # the animation says it keeps the caption band free of writing
            js = Path(get(sc, "asset")).with_suffix(".anim.json")
            return js.exists() and json.loads(js.read_text()).get("clear_band", False)

        spans = [(get(sc, "start"), get(sc, "end"), None if clear(sc) else clip) for sc, clip in zip(scenes, clips)]

        def lift_at(t, spans=spans):
            for a, b, clip in spans:
                if a <= t < b:
                    if clip is None:
                        return 0
                    lifts = [text_lift(frame_gray(clip, t - a + d), cap_px, margin, prof.height) for d in (0.05, 0.4)]
                    return max(lifts)
            return 0
    ass = work / "overlay.ass"
    ass.write_text(build_ass(prof.width, prof.height, keys, captions, vertical=(aspect == "9:16"), lift_at=lift_at),
                   encoding="utf-8")
    return _final_pass(clips, durations, Path(narration_wav), out_path, prof, ass, music)


def _final_pass(clips: list[Path], durations: list[float], narration: Path, out: Path, prof: RenderProfile,
                ass_file: Path, music: dict | None) -> Path:
    total = sum(durations)
    args: list[str] = []
    for c in clips:
        args += ["-i", str(c)]
    n = len(clips)
    args += ["-i", str(narration)]
    parts, prev, offset = [], "[0:v]", 0.0
    for i in range(1, n):
        offset += durations[i - 1]
        parts.append(f"{prev}[{i}:v]xfade=transition=fade:duration={XFADE}:offset={offset - XFADE / 2:.3f}[x{i}]")
        prev = f"[x{i}]"
    # Shorts start on the full picture, no fade from black: the first second decides if people stay (2026-12-26); no
    # fade-out either, so the loop back to the start is clean
    fades = "" if prof.height > prof.width else f"fade=in:st=0:d=0.6,fade=out:st={total - 1.0:.3f}:d=1.0,"
    parts.append(f"{prev}trim=duration={total:.3f},{fades}"
                 f"ass={ass_file}:fontsdir={FONT_DIR},format=yuv420p[v]")
    if music:
        if not music.get("license") or not music.get("source"):
            raise RuntimeError("Music needs a recorded source and license before it can be used.")
        args += ["-stream_loop", "-1", "-i", str(music["file"])]
        parts.append(f"[{n + 1}:a]volume={music.get('gain', 0.18)}[m];[m][{n}:a]sidechaincompress=threshold=0.02:"
                     f"ratio=6:attack=30:release=600[md];[{n}:a][md]amix=inputs=2:duration=first:normalize=0,"
                     f"loudnorm=I=-16:TP=-1.5:LRA=11[a]")
    else:
        parts.append(f"[{n}:a]loudnorm=I=-16:TP=-1.5:LRA=11[a]")
    _run_watched([*args, "-filter_complex", ";".join(parts), "-map", "[v]", "-map", "[a]", "-c:v", "libx264",
                  "-preset", prof.preset, "-crf", str(prof.crf), "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac",
                  "-b:a", prof.audio_bitrate, "-ar", "48000", "-t", f"{total:.3f}", "-movflags", "+faststart", str(out)],
                 out)
    return out


def _run_watched(args: list[str], out: Path, stall_s: float = 180.0, retries: int = 1) -> None:
    """Run ffmpeg with a progress watchdog: if the output time stops advancing for ``stall_s``
    seconds, kill it and retry; after ``retries`` stalls, raise a clear error instead of hanging."""
    import tempfile
    import time

    for attempt in range(retries + 1):
        prog = Path(tempfile.mkstemp(suffix=".progress")[1])
        proc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-progress", str(prog), *args],
                                stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
        last, last_change = None, time.time()
        while proc.poll() is None:
            time.sleep(5)
            lines = [l for l in prog.read_text(errors="ignore").splitlines() if l.startswith("out_time_us=")]
            cur = lines[-1] if lines else None
            if cur != last:
                last, last_change = cur, time.time()
            elif time.time() - last_change > stall_s:
                proc.kill()
                proc.wait()
                log.warning("ffmpeg stalled at %s (attempt %d); %s", cur, attempt + 1,
                            "retrying" if attempt < retries else "giving up")
                break
        prog.unlink(missing_ok=True)
        if proc.returncode == 0:
            return
        if proc.returncode is not None and proc.returncode > 0:
            raise RuntimeError(f"ffmpeg failed: {proc.stderr.read()[-800:]}")
    raise RuntimeError(f"ffmpeg stalled repeatedly while writing {out.name}; see logs/pipeline.log")
