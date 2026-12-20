"""Visual planning and the provider-independent asset registry.

Every scene (one per paragraph, split when long) gets a visual direction, a motif, and an
asset. Assets come from *providers*; the built-in ``local`` provider renders original
abstract backgrounds with Pillow/numpy in the channel palette, so there are no licensing
questions. Other providers (stock footage, AI images) can register assets with the same
record: file, source, license, scene, duration, resolution, aspect ratio.

Motifs (abstract visual metaphors):
  bokeh     — many soft warm lights: people, a crowd, a party, a city at night
  solitary  — one small light in a dark field: loneliness, invisibility, silence
  rain      — streaks on cool glass: sadness, waiting, memory
  dawn      — a horizon warming: hope, change, a new perspective
  threads   — points joined by fine lines: connection, the mind, relationships
"""
from __future__ import annotations

import hashlib
import shutil
import math
import re
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from modules.common import channel_profile, get_logger, now_iso, read_json, write_json
from modules.english_quality_control import split_sentences

log = get_logger("visuals")

MOTIF_KEYWORDS = {
    "solitary": ["alone", "lonely", "loneliness", "invisible", "empty", "silence", "quiet", "isolat", "nobody", "lost"],
    "bokeh": ["friends", "people", "crowd", "party", "city", "lights", "laugh", "table", "together", "night", "friday"],
    "rain": ["rain", "window", "tears", "cry", "grief", "sad", "wait", "memory", "remember", "storm"],
    "dawn": ["hope", "morning", "start", "begin", "change", "peace", "new", "light", "maybe", "let in", "heal"],
    "threads": ["connect", "relationship", "sees", "seen", "mind", "brain", "think", "understand", "why", "question"],
}
SECTION_DEFAULT = {"HOOK": "bokeh", "SITUATION": "bokeh", "QUESTION": "threads", "STORY": "rain",
                   "INSIGHT": "threads", "SHIFT": "dawn", "REFLECTION": "dawn", "CONCLUSION": "dawn"}
AUTO_KEY_SECTIONS = {"HOOK", "SHIFT", "CONCLUSION"}
LOCAL_LICENSE = "Original work generated locally by The Human Side pipeline; no third-party material."
ILLUSTRATION_LICENSE = "Original illustration drawn for The Human Side (SVG character kit); no third-party material."


def fit_cover(img: Image.Image, size: tuple[int, int], focus_y: float = 0.5) -> Image.Image:
    """Resize to cover ``size`` and crop around ``focus_y`` (0 = top, 0.5 = center); no distortion."""
    sw, sh = size
    r = max(sw / img.width, sh / img.height)
    im = img.resize((math.ceil(img.width * r), math.ceil(img.height * r)), Image.LANCZOS)
    x = (im.width - sw) // 2
    y = int(min(max(0, im.height * focus_y - sh / 2), im.height - sh))
    return im.crop((x, y, x + sw, y + sh))

ASPECTS = {"16:9": (1920, 1080), "9:16": (1080, 1920)}
OVERSCAN = 1.15  # backgrounds are larger than the frame so they can slowly push in


@dataclass
class Asset:
    id: str
    file: str
    source: str
    license: str
    scene: int
    duration: float
    resolution: str
    aspect_ratio: str
    motif: str
    created_at: str


@dataclass
class Scene:
    index: int
    paragraph: int
    section: str
    start: float
    end: float
    direction: str
    motif: str
    seed: int
    motion: str               # push_in | push_out | drift_left | drift_right
    key_text: str | None = None
    key_start: float | None = None
    key_end: float | None = None
    asset: str | None = None

    @property
    def duration(self) -> float:
        return round(self.end - self.start, 3)


def _hex(c: str) -> np.ndarray:
    c = c.lstrip("#")
    return np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32)


def palette() -> dict[str, np.ndarray]:
    p = channel_profile()["visual_identity"]["palette"]
    return {k: _hex(v) for k, v in p.items()}


def choose_motif(direction: str, text: str, section: str) -> str:
    hay = f"{direction} {text}".lower()
    scores = {m: sum(hay.count(k) for k in kws) for m, kws in MOTIF_KEYWORDS.items()}
    # the visual direction outweighs narration words
    for m, kws in MOTIF_KEYWORDS.items():
        scores[m] += 3 * sum(direction.lower().count(k) for k in kws)
    return rank_motifs(scores, section)[0]


def rank_motifs(scores: dict[str, int], section: str) -> list[str]:
    ranked = [m for m in sorted(scores, key=scores.get, reverse=True) if scores[m] > 0]
    default = SECTION_DEFAULT.get(section, "bokeh")
    rest = [default] + [m for m in MOTIF_KEYWORDS if m != default]
    return ranked + [m for m in rest if m not in ranked]


def motif_scores(direction: str, text: str) -> dict[str, int]:
    hay = f"{direction} {text}".lower()
    return {m: sum(hay.count(k) for k in kws) + 3 * sum(direction.lower().count(k) for k in kws)
            for m, kws in MOTIF_KEYWORDS.items()}


def auto_key_text(text: str, max_words: int = 6) -> str | None:
    cands = [s for s in split_sentences(text) if len(s.split()) <= max_words and len(s.split()) >= 2]
    return min(cands, key=lambda s: len(s.split())) if cands else None


def estimated_manifest(script, wpm: float = 135.0, gap: float = 0.45) -> dict:
    """Word/segment timings estimated from pace (for storyboards before narration exists)."""
    t, segs, words = 0.0, [], []
    for p in script.paragraphs:
        ws = p.text.split()
        dur = len(ws) / wpm * 60
        for i, w in enumerate(ws):
            words.append({"text": w, "start": t + dur * i / len(ws), "end": t + dur * (i + 1) / len(ws), "paragraph": p.index})
        segs.append({"index": p.index, "section": p.section, "start": round(t, 3), "end": round(t + dur, 3),
                     "pause_after": p.pause_after})
        t += dur + gap + p.pause_after
    return {"duration": round(t, 3), "segments": segs, "words": words, "estimated": True}


def plan_scenes(script, manifest: dict, max_scene_s: float = 14.0) -> list[Scene]:
    segs = manifest["segments"]
    words = manifest.get("words", [])
    total = manifest["duration"]
    scenes: list[Scene] = []
    motions = ["push_in", "drift_right", "push_out", "drift_left"]
    prev_motif = None
    for i, seg in enumerate(segs):
        para = script.paragraphs[seg["index"]]
        start = 0.0 if i == 0 else segs[i]["start"] - min(0.25, (segs[i]["start"] - segs[i - 1]["end"]) / 2)
        end = total if i == len(segs) - 1 else segs[i + 1]["start"] - min(0.25, (segs[i + 1]["start"] - seg["end"]) / 2)
        direction = para.visual or ""
        motif = choose_motif(direction, para.text, para.section)
        writer_keys = any(p.key_text for p in script.paragraphs)  # writer chose key lines: no automatic ones
        key = para.key_text or (auto_key_text(para.text) if para.section in AUTO_KEY_SECTIONS and not writer_keys else None)
        anchor = None
        if key and "| at:" in key:
            key, anchor = [x.strip() for x in key.split("| at:", 1)]
        k_start = k_end = None
        if key:
            pw_all = [w for w in words if w["paragraph"] == para.index]
            k_start, k_end = _sentence_time(anchor or key, pw_all)
            if k_start is None and para.key_text and pw_all:  # explicit key line not spoken verbatim
                log.warning("¶%d key line not found in narration; showing it at paragraph start", para.index + 1)
                k_start, k_end = pw_all[0]["start"] + 0.4, min(pw_all[-1]["end"], pw_all[0]["start"] + 4.5)
        uses_images = any(p.images for p in script.paragraphs)
        if uses_images and not para.images and scenes and scenes[-1].motif == "illustration":
            # keep the story's illustrated look: continue the previous image with a fresh camera move
            para_images = [{"file": scenes[-1].asset, "from": None}]
        else:
            para_images = para.images
        if para_images:  # illustrations chosen by the writer take priority over generated motifs
            pw = [w for w in words if w["paragraph"] == para.index]
            bounds = []
            for k, im in enumerate(para_images):
                t0 = start if k == 0 or not im.get("from") else (_sentence_time(im["from"], pw)[0] or None)
                if t0 is None:
                    raise ValueError(f"¶{para.index + 1}: phrase not found for image: {im['from']!r}")
                bounds.append((t0 - 0.2 if k else t0, im["file"]))
            for k, (t0, file) in enumerate(bounds):
                t1 = bounds[k + 1][0] if k + 1 < len(bounds) else end
                sc = Scene(len(scenes), para.index, para.section, round(t0, 3), round(t1, 3), f"illustration: {file}",
                           "illustration", 0, motions[len(scenes) % len(motions)], asset=file)
                if key and k_start is not None and t0 <= k_start < t1:
                    sc.key_text, sc.key_start, sc.key_end = key, k_start, min(t1, k_end + 1.6)
                scenes.append(sc)
            continue
        n = max(1, math.ceil((end - start) / max_scene_s))
        for j in range(n):
            s0 = start + (end - start) * j / n
            s1 = start + (end - start) * (j + 1) / n
            seed = int(hashlib.md5(f"{script.title}|{para.index}|{j}".encode()).hexdigest()[:8], 16)
            sub_motif = motif
            if n > 1 and not direction:  # each part of a long paragraph follows its own words
                sub_words = " ".join(w["text"] for w in words if w["paragraph"] == para.index and s0 <= w["start"] < s1)
                sub_motif = choose_motif("", sub_words, para.section) if sub_words else motif
            if len(scenes) >= 2 and scenes[-1].motif == scenes[-2].motif == sub_motif:
                # avoid a third identical look in a row: take the next-best motif for these words
                sub_text = " ".join(w["text"] for w in words if w["paragraph"] == para.index and s0 <= w["start"] < s1)
                sub_motif = next(m for m in rank_motifs(motif_scores(direction, sub_text or para.text), para.section)
                                 if m != sub_motif)
            sc = Scene(len(scenes), para.index, para.section, round(s0, 3), round(s1, 3), direction or para.section.lower(),
                       sub_motif, seed, motions[len(scenes) % len(motions)])
            if key and k_start is not None and s0 <= k_start < s1:
                sc.key_text, sc.key_start, sc.key_end = key, k_start, min(s1, k_end + 1.6)
            scenes.append(sc)
        prev_motif = motif
    return scenes


def _sentence_time(sentence: str, words: list[dict]) -> tuple[float | None, float | None]:
    target = [re.sub(r"[^a-z']", "", w.lower()) for w in sentence.split()]
    norm = [re.sub(r"[^a-z']", "", w["text"].lower()) for w in words]
    for i in range(len(norm) - len(target) + 1):
        if norm[i:i + len(target)] == target:
            return words[i]["start"], words[i + len(target) - 1]["end"]
    return None, None


# ---------------------------------------------------------------- local renderer
def _gradient(w: int, h: int, top: np.ndarray, bottom: np.ndarray, curve: float = 1.0) -> np.ndarray:
    t = (np.linspace(0, 1, h, dtype=np.float32) ** curve)[:, None, None]
    return np.broadcast_to(top * (1 - t) + bottom * t, (h, w, 3)).copy()


def _glow(img: Image.Image, cx: float, cy: float, r: float, color: np.ndarray, alpha: float, blur: float) -> Image.Image:
    """Additively blend a blurred disc. Only the disc's neighborhood is blurred (fast)."""
    m = int(r + 3 * blur + 2)
    x0, y0 = max(0, int(cx) - m), max(0, int(cy) - m)
    x1, y1 = min(img.width, int(cx) + m), min(img.height, int(cy) + m)
    if x1 <= x0 or y1 <= y0:
        return img
    layer = Image.new("RGB", (x1 - x0, y1 - y0), (0, 0, 0))
    d = ImageDraw.Draw(layer)
    c = tuple(int(v * alpha) for v in color)
    d.ellipse([cx - r - x0, cy - r - y0, cx + r - x0, cy + r - y0], fill=c)
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    arr = np.asarray(img, np.float32).copy()
    arr[y0:y1, x0:x1] += np.asarray(layer, np.float32)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def render_background(motif: str, seed: int, size: tuple[int, int]) -> Image.Image:
    """Render an original abstract background (oversized for slow camera motion)."""
    rng = np.random.default_rng(seed)
    W, H = int(size[0] * OVERSCAN), int(size[1] * OVERSCAN)
    P = palette()
    ink, warm, ember, dusk = P["ink"], P["warm_light"], P["ember"], P["dusk_blue"]
    scale = min(W, H) / 1080
    if motif == "solitary":
        img = Image.fromarray(_gradient(W, H, ink * 0.8, dusk * 0.45, 1.4).astype(np.uint8))
        # keep the light low and off-center: the upper third is reserved for key lines
        cx, cy = W * rng.uniform(0.56, 0.7), H * rng.uniform(0.58, 0.68)
        img = _glow(img, cx, cy, 160 * scale, ember, 0.35, 120 * scale)
        img = _glow(img, cx, cy, 22 * scale, warm, 0.95, 10 * scale)
        for _ in range(14):  # faint distant specks
            img = _glow(img, rng.uniform(0, W), rng.uniform(0, H), rng.uniform(2, 5) * scale, warm, 0.12, 3 * scale)
    elif motif == "bokeh":
        img = Image.fromarray(_gradient(W, H, ink, dusk * 0.8, 0.9).astype(np.uint8))
        for _ in range(int(rng.integers(26, 40))):
            col = ember if rng.random() < 0.55 else warm
            r = rng.uniform(25, 110) * scale
            img = _glow(img, rng.uniform(0, W), rng.uniform(H * 0.15, H * 0.95), r, col, rng.uniform(0.18, 0.5),
                        rng.uniform(6, 26) * scale)
    elif motif == "rain":
        base = _gradient(W, H, dusk * 0.7, ink, 1.0)
        img = Image.fromarray(base.astype(np.uint8))
        img = _glow(img, W * rng.uniform(0.2, 0.8), H * 0.35, 260 * scale, ember, 0.22, 180 * scale)
        img = img.filter(ImageFilter.GaussianBlur(6 * scale))
        streaks = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(streaks)
        for _ in range(int(450 * scale)):
            x, y = rng.uniform(0, W), rng.uniform(-H * 0.1, H)
            ln = rng.uniform(20, 120) * scale
            d.line([x, y, x + ln * 0.08, y + ln], fill=int(rng.uniform(30, 90)), width=max(1, int(1.5 * scale)))
        for _ in range(int(160 * scale)):
            x, y, r = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(2, 7) * scale
            d.ellipse([x - r, y - r, x + r, y + r], fill=int(rng.uniform(60, 140)))
        streaks = streaks.filter(ImageFilter.GaussianBlur(1.2 * scale))
        arr = np.asarray(img, np.float32) + (np.asarray(streaks, np.float32)[..., None] / 255.0) * warm * 0.55
        img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    elif motif == "dawn":
        top, mid, low = dusk * 0.55, ember * 0.85, warm * 0.95
        t = np.linspace(0, 1, H, dtype=np.float32)
        horizon = rng.uniform(0.55, 0.7)
        rows = np.where(t[:, None] < horizon,
                        top[None] * (1 - (t[:, None] / horizon) ** 2.2) + mid[None] * (t[:, None] / horizon) ** 2.2,
                        mid[None] * (1 - (t[:, None] - horizon) / (1 - horizon)) + ink[None] * 0.6 * (
                            (t[:, None] - horizon) / (1 - horizon)))
        img = Image.fromarray(np.broadcast_to(rows[:, None, :], (H, W, 3)).astype(np.uint8))
        img = _glow(img, W * rng.uniform(0.35, 0.65), H * horizon, 220 * scale, low, 0.55, 140 * scale)
    elif motif == "threads":
        img = Image.fromarray(_gradient(W, H, ink, dusk * 0.6, 1.2).astype(np.uint8))
        pts = [(rng.uniform(0.08, 0.92) * W, rng.uniform(0.1, 0.9) * H) for _ in range(26)]
        lines = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(lines)
        for i, (x, y) in enumerate(pts):
            near = sorted(pts, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2)[1:3]
            for (x2, y2) in near:
                d.line([x, y, x2, y2], fill=70, width=max(1, int(1.4 * scale)))
        lines = lines.filter(ImageFilter.GaussianBlur(0.8 * scale))
        arr = np.asarray(img, np.float32) + (np.asarray(lines, np.float32)[..., None] / 255.0) * warm * 0.6
        img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
        for (x, y) in pts:
            img = _glow(img, x, y, rng.uniform(4, 9) * scale, ember if rng.random() < 0.4 else warm, 0.8, 4 * scale)
    else:
        raise ValueError(f"unknown motif {motif}")
    return img


class AssetRegistry:
    """assets.json for one project: every visual/music asset with its rights record."""

    def __init__(self, path: Path):
        self.path = Path(path)
        self.assets: list[dict] = read_json(self.path, []) or []

    def add(self, asset: Asset) -> None:
        self.assets = [a for a in self.assets if a["id"] != asset.id] + [asdict(asset)]
        write_json(self.path, self.assets)

    def missing_rights(self) -> list[str]:
        return [a["id"] for a in self.assets if not a.get("license") or not a.get("source")]


def build_visuals(script, manifest: dict, out_dir: Path, aspect: str = "16:9",
                  assets_root: Path | None = None) -> tuple[list[Scene], Path]:
    """Plan scenes, render local backgrounds, register assets. Returns (scenes, storyboard path).

    Relative illustration paths in the script resolve against ``assets_root`` (default: out_dir).
    """
    out_dir = Path(out_dir)
    assets_root = Path(assets_root or out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    size = ASPECTS[aspect]
    reg = AssetRegistry(out_dir / "assets.json")
    scenes = plan_scenes(script, manifest)
    if not any(p.key_text for p in script.paragraphs):
        # animated scenes (<image>.anim.mp4) draw their own on-screen text: no automatic key lines on top of them
        for sc in scenes:
            if sc.motif == "illustration" and sc.key_text:
                src = Path(sc.asset)
                src = src if src.is_absolute() else assets_root / src
                if src.with_suffix(".anim.mp4").exists():
                    sc.key_text = None
    for sc in scenes:
        if sc.motif == "illustration":
            src = Path(sc.asset)
            src = src if src.is_absolute() else assets_root / src
            if not src.exists():
                raise FileNotFoundError(f"Illustration not found: {src}")
            fname = out_dir / f"bg_{aspect.replace(':', 'x')}_{sc.index:03d}_illus_{src.stem}.png"
            fit_cover(Image.open(src).convert("RGB"), (int(size[0] * OVERSCAN), int(size[1] * OVERSCAN))).save(fname)
            source, lic = f"illustration {src.name} (modules/illustration_kit.py)", ILLUSTRATION_LICENSE
            anim = src.with_suffix(".anim.mp4")   # real animation (modules/svg_anim.py) travels with its poster
            for ext in (".anim.mp4", ".anim.json"):
                link = fname.with_suffix(ext)
                if anim.exists():
                    shutil.copyfile(src.with_suffix(ext), link)
                elif link.exists():
                    link.unlink()
        else:
            fname = out_dir / f"bg_{aspect.replace(':', 'x')}_{sc.index:03d}_{sc.motif}_{sc.seed:08x}.png"
            if not fname.exists():
                render_background(sc.motif, sc.seed, size).save(fname, optimize=True)
            source, lic = "local generator (modules/visual_asset_manager.py)", LOCAL_LICENSE
        sc.asset = str(fname)
        w, h = Image.open(fname).size
        reg.add(Asset(id=fname.stem, file=str(fname), source=source, license=lic, scene=sc.index,
                      duration=sc.duration, resolution=f"{w}x{h}", aspect_ratio=aspect, motif=sc.motif,
                      created_at=now_iso()))
    write_json(out_dir / f"scenes_{aspect.replace(':', 'x')}.json", [asdict(s) for s in scenes])
    return scenes, write_storyboard(scenes, out_dir, aspect)


def write_storyboard(scenes: list[Scene], out_dir: Path, aspect: str) -> Path:
    """Contact sheet (PNG) of all scenes with timing and key text, for human review."""
    from PIL import ImageFont

    thumb_w = 384 if aspect == "16:9" else 216
    thumb_h = int(thumb_w * (9 / 16 if aspect == "16:9" else 16 / 9))
    cols = 4 if aspect == "16:9" else 6
    rows = math.ceil(len(scenes) / cols)
    pad, label_h = 16, 64
    sheet = Image.new("RGB", (cols * (thumb_w + pad) + pad, rows * (thumb_h + label_h + pad) + pad), (20, 22, 26))
    font = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 15)
    for i, sc in enumerate(scenes):
        x = pad + (i % cols) * (thumb_w + pad)
        y = pad + (i // cols) * (thumb_h + label_h + pad)
        im = Image.open(sc.asset).resize((int(thumb_w * OVERSCAN), int(thumb_h * OVERSCAN)))
        im = im.crop(((im.width - thumb_w) // 2, (im.height - thumb_h) // 2,
                      (im.width - thumb_w) // 2 + thumb_w, (im.height - thumb_h) // 2 + thumb_h))
        sheet.paste(im, (x, y))
        d = ImageDraw.Draw(sheet)
        d.text((x, y + thumb_h + 6), f"#{sc.index + 1} {sc.section} · {sc.start:.1f}–{sc.end:.1f}s · {sc.motif}",
               fill=(242, 230, 216), font=font)
        if sc.key_text:
            d.text((x, y + thumb_h + 28), f"“{sc.key_text}”"[:48], fill=(217, 142, 95), font=font)
    path = out_dir / f"storyboard_{aspect.replace(':', 'x')}.png"
    sheet.save(path)
    return path
