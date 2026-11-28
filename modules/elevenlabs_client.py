"""ElevenLabs API client (REST via requests; no SDK dependency).

Design rules:
* The API key is read from ELEVENLABS_API_KEY and sent only in the ``xi-api-key`` header.
  It is never logged, printed, or written to disk.
* Nothing is assumed about the account: voices, models and model capabilities are
  discovered from the API and settings are filtered to what the chosen model supports.
* Retries with exponential backoff on 429 / 5xx / timeouts. Clear errors otherwise.
* Preferred intermediate format is 16-bit PCM wrapped into WAV locally; if the plan
  does not allow PCM, we fall back to MP3 and convert to WAV with FFmpeg.

Endpoints used (ElevenLabs API v1/v2):
  GET  /v1/user/subscription               plan + character usage
  GET  /v1/models                          models and capability flags
  GET  /v2/voices  (fallback /v1/voices)   voices available to the account
  POST /v1/text-to-speech/{voice_id}[/with-timestamps]?output_format=...
"""
from __future__ import annotations

import base64
import io
import re
import subprocess
import tempfile
import time
import wave
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import requests

from modules.common import env, get_logger, redact, settings

log = get_logger("elevenlabs")

RETRY_STATUS = {429, 500, 502, 503, 504}


class ElevenLabsError(RuntimeError):
    def __init__(self, message: str, status: int | None = None, detail: Any = None):
        super().__init__(redact(message))
        self.status = status
        self.detail = detail


class MissingCredentials(ElevenLabsError):
    pass


@dataclass
class TTSResult:
    audio: bytes
    output_format: str
    sample_rate: int | None
    alignment: dict | None = None
    normalized_alignment: dict | None = None
    request_id: str | None = None
    character_cost: int | None = None
    headers: dict = field(default_factory=dict)


class ElevenLabsClient:
    def __init__(self, api_key: str | None = None, base_url: str | None = None, timeout: float | None = None,
                 max_retries: int | None = None, session: requests.Session | None = None):
        cfg = settings()["elevenlabs"]
        self._api_key = api_key or env("ELEVENLABS_API_KEY")
        if not self._api_key:
            raise MissingCredentials("ELEVENLABS_API_KEY is not set. See README → 'ElevenLabs setup'.")
        self.base_url = (base_url or cfg.get("base_url", "https://api.elevenlabs.io")).rstrip("/")
        self.timeout = float(timeout or cfg.get("timeout_seconds", 120))
        self.max_retries = int(max_retries if max_retries is not None else cfg.get("max_retries", 3))
        self.session = session or requests.Session()

    def __repr__(self) -> str:  # never show the key
        return f"ElevenLabsClient(base_url={self.base_url!r})"

    # ------------------------------------------------------------------ transport
    def _request(self, method: str, path: str, *, params: dict | None = None, json: dict | None = None,
                 accept: str = "application/json") -> requests.Response:
        url = f"{self.base_url}{path}"
        headers = {"xi-api-key": self._api_key, "Accept": accept}
        last_exc: Exception | None = None
        for attempt in range(self.max_retries + 1):
            try:
                resp = self.session.request(method, url, params=params, json=json, headers=headers, timeout=self.timeout)
            except (requests.Timeout, requests.ConnectionError) as exc:
                last_exc = exc
                wait = min(2 ** attempt, 30)
                log.warning("ElevenLabs %s %s network error (%s); retry %d in %ss", method, path,
                            type(exc).__name__, attempt + 1, wait)
                if attempt < self.max_retries:
                    time.sleep(wait)
                    continue
                raise ElevenLabsError(f"Network error calling ElevenLabs {path}: {type(exc).__name__}") from exc
            if resp.status_code in RETRY_STATUS and attempt < self.max_retries:
                wait = float(resp.headers.get("retry-after") or min(2 ** attempt, 30))
                log.warning("ElevenLabs %s %s -> %s; retry %d in %.0fs", method, path, resp.status_code, attempt + 1, wait)
                time.sleep(wait)
                continue
            if resp.status_code >= 400:
                raise self._error(resp, path)
            return resp
        raise ElevenLabsError(f"ElevenLabs {path} failed after retries: {last_exc}")

    @staticmethod
    def _error(resp: requests.Response, path: str) -> ElevenLabsError:
        try:
            detail = resp.json().get("detail", resp.text)
        except ValueError:
            detail = resp.text[:500]
        hint = {401: "API key invalid or missing permission for this endpoint.",
                402: "Plan/credits do not allow this request.",
                403: "Forbidden — the plan may not include this feature or output format.",
                404: "Not found — check the voice_id / model_id.",
                422: "Invalid request parameters.",
                429: "Rate limited or concurrent request limit reached."}.get(resp.status_code, "")
        return ElevenLabsError(f"ElevenLabs {path} -> HTTP {resp.status_code}. {hint} Detail: {detail}",
                               status=resp.status_code, detail=detail)

    # ------------------------------------------------------------------ discovery
    def get_subscription(self) -> dict:
        return self._request("GET", "/v1/user/subscription").json()

    def list_models(self) -> list[dict]:
        return self._request("GET", "/v1/models").json()

    def list_voices(self) -> list[dict]:
        voices: list[dict] = []
        try:
            token = None
            for _ in range(20):
                params = {"page_size": 100, "include_total_count": "false"}
                if token:
                    params["next_page_token"] = token
                data = self._request("GET", "/v2/voices", params=params).json()
                voices += data.get("voices", [])
                token = data.get("next_page_token")
                if not data.get("has_more") or not token:
                    break
            return voices
        except ElevenLabsError as exc:
            if exc.status not in (404, 405):
                raise
        return self._request("GET", "/v1/voices").json().get("voices", [])

    # ------------------------------------------------------------------ synthesis
    def text_to_speech(self, voice_id: str, text: str, model_id: str, voice_settings: dict | None = None,
                       output_format: str | None = None, previous_text: str | None = None,
                       next_text: str | None = None, seed: int | None = None, with_timestamps: bool = True,
                       allow_format_fallback: bool = True) -> TTSResult:
        cfg = settings()["elevenlabs"]
        fmt = output_format or cfg.get("preferred_output_format", "pcm_44100")
        body: dict[str, Any] = {"text": text, "model_id": model_id}
        if voice_settings:
            body["voice_settings"] = voice_settings
        if previous_text:
            body["previous_text"] = previous_text
        if next_text:
            body["next_text"] = next_text
        if seed is not None:
            body["seed"] = int(seed)
        path = f"/v1/text-to-speech/{voice_id}" + ("/with-timestamps" if with_timestamps else "")
        try:
            resp = self._request("POST", path, params={"output_format": fmt}, json=body,
                                 accept="application/json" if with_timestamps else "audio/*")
        except ElevenLabsError as exc:
            fallback = cfg.get("fallback_output_format", "mp3_44100_128")
            if allow_format_fallback and fmt != fallback and exc.status in (400, 402, 403, 422):
                log.warning("Output format %s rejected (%s); falling back to %s", fmt, exc.status, fallback)
                return self.text_to_speech(voice_id, text, model_id, voice_settings, fallback, previous_text,
                                           next_text, seed, with_timestamps, allow_format_fallback=False)
            raise
        hdr = {k.lower(): v for k, v in resp.headers.items()}
        cost = hdr.get("character-cost") or hdr.get("x-character-count")
        common = dict(output_format=fmt, sample_rate=_sample_rate(fmt), request_id=hdr.get("request-id"),
                      character_cost=int(cost) if cost and str(cost).isdigit() else None,
                      headers={k: v for k, v in hdr.items() if k in ("request-id", "character-cost", "x-character-count")})
        if with_timestamps:
            data = resp.json()
            return TTSResult(audio=base64.b64decode(data["audio_base64"]), alignment=data.get("alignment"),
                             normalized_alignment=data.get("normalized_alignment"), **common)
        return TTSResult(audio=resp.content, **common)


# ---------------------------------------------------------------------- helpers
def _sample_rate(fmt: str) -> int | None:
    m = re.match(r"(?:pcm|mp3|wav|ulaw|alaw|opus)_(\d+)", fmt)
    return int(m.group(1)) if m else None


def model_supports(model: dict) -> dict[str, bool]:
    """Capabilities of a model from /v1/models (falls back to conservative defaults)."""
    mid = model.get("model_id", "")
    is_v3 = mid.startswith("eleven_v3")
    langs = [l.get("language_id") for l in model.get("languages", []) if isinstance(l, dict)]
    return {
        "tts": bool(model.get("can_do_text_to_speech", True)),
        "style": bool(model.get("can_use_style", False)) and not is_v3,
        "speaker_boost": bool(model.get("can_use_speaker_boost", False)),
        "speed": not is_v3,           # tested 2026-11: v3 accepts speed=0.90 but pace did not change; slow v3 in post (atempo)
        "discrete_stability": is_v3,  # v3 accepts 0.0 / 0.5 / 1.0 (Creative / Natural / Robust)
        "english": (not langs) or ("en" in langs),
    }


def filter_voice_settings(requested: dict, caps: dict[str, bool]) -> tuple[dict, list[str]]:
    """Keep only settings the model supports, clamp to valid ranges. Returns (settings, notes)."""
    out: dict[str, Any] = {}
    notes: list[str] = []
    if "stability" in requested:
        s = min(1.0, max(0.0, float(requested["stability"])))
        if caps.get("discrete_stability"):
            snapped = min((0.0, 0.5, 1.0), key=lambda v: abs(v - s))
            if snapped != s:
                notes.append(f"stability {s} snapped to {snapped} (model accepts 0, 0.5, 1)")
            s = snapped
        out["stability"] = s
    if "similarity_boost" in requested:
        out["similarity_boost"] = min(1.0, max(0.0, float(requested["similarity_boost"])))
    if "style" in requested:
        if caps.get("style"):
            out["style"] = min(1.0, max(0.0, float(requested["style"])))
        else:
            notes.append("style exaggeration not supported by this model — omitted")
    if "use_speaker_boost" in requested:
        if caps.get("speaker_boost"):
            out["use_speaker_boost"] = bool(requested["use_speaker_boost"])
        else:
            notes.append("speaker boost not supported by this model — omitted")
    if "speed" in requested:
        if caps.get("speed"):
            out["speed"] = min(1.2, max(0.7, float(requested["speed"])))
        else:
            notes.append("speed not supported by this model — omitted")
    return out, notes


def apply_pronunciation_aliases(text: str, pron: dict) -> tuple[str, list[str]]:
    """Replace dictionary terms with TTS-friendly aliases (TTS text only; never subtitles)."""
    applied = []
    for e in sorted(pron.get("entries", []), key=lambda e: -len(e["term"])):
        if not (e.get("apply_alias") and e.get("alias")):
            continue
        rx = re.compile(rf"(?<![\w-]){re.escape(e['term'])}(?![\w-])", 0 if e["term"].isupper() else re.IGNORECASE)
        if rx.search(text):
            alias = e["alias"]
            text = rx.sub(lambda _m: alias, text)
            if alias.endswith("."):  # "C. B. T." at a sentence end must not become "C. B. T.."
                text = text.replace(alias + ".", alias)
            applied.append(e["term"])
    return text, applied


VOICE_POSITIVE = ("warm", "calm", "soothing", "deep", "mature", "trustworth", "comfort", "gentle", "narrat",
                  "storytell", "resonant", "smooth", "rich", "natural", "clear", "documentary", "reflect")
VOICE_NEGATIVE = ("child", "cartoon", "anime", "villain", "hyper", "energetic", "shout", "whisper", "asmr",
                  "robot", "elderly", "old", "teen", "news", "commercial", "ad read", "character")


def score_voice(v: dict) -> tuple[float, list[str]]:
    """Heuristic fit of a voice to The Human Side narrator profile. Higher is better."""
    labels = {k.lower(): str(val).lower() for k, val in (v.get("labels") or {}).items()}
    text = " ".join([v.get("name", ""), v.get("description") or "", " ".join(labels.values())]).lower()
    score, why = 0.0, []
    accent = labels.get("accent", "")
    if accent in ("american", "us", "en-us", "general american") or accent.startswith(("american", "us ")):
        score += 4; why.append("American accent")
    elif accent:
        score -= 3; why.append(f"accent: {accent}")
    use = labels.get("use_case", "") + " " + labels.get("use case", "")
    if any(k in use for k in ("narrat", "audiobook", "story", "documentary", "informative")):
        score += 3; why.append(f"use case: {use.strip()}")
    for k in VOICE_POSITIVE:
        if k in text:
            score += 0.75; why.append(k)
    for k in VOICE_NEGATIVE:
        if k in text:
            score -= 1.5; why.append(f"-{k}")
    age = labels.get("age", "")
    if "middle" in age:
        score += 1; why.append("middle-aged")
    elif "young" in age:
        score += 0.25
    if v.get("category") in ("premade", "professional", "high_quality"):
        score += 0.5
    return round(score, 2), why


def pick_candidates(voices: list[dict], n: int = 2) -> list[dict]:
    """Best-scoring voices, preferring different genders for a meaningful comparison."""
    ranked = sorted(voices, key=lambda v: score_voice(v)[0], reverse=True)
    ranked = [v for v in ranked if score_voice(v)[0] > 0] or ranked
    picks: list[dict] = []
    genders: set[str] = set()
    for v in ranked:
        g = str((v.get("labels") or {}).get("gender", "")).lower()
        if len(picks) < n and (g not in genders or len(ranked) <= n):
            picks.append(v); genders.add(g)
    for v in ranked:
        if len(picks) >= n:
            break
        if v not in picks:
            picks.append(v)
    return picks[:n]


def pcm_to_wav(pcm: bytes, sample_rate: int, channels: int = 1) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(channels)
        w.setsampwidth(2)
        w.setframerate(sample_rate)
        w.writeframes(pcm)
    return buf.getvalue()


def to_wav_bytes(result: TTSResult) -> bytes:
    """Convert any TTS result to WAV bytes (PCM wrapped directly; MP3 decoded via FFmpeg)."""
    if result.output_format.startswith("pcm_"):
        return pcm_to_wav(result.audio, result.sample_rate or 44100)
    with tempfile.TemporaryDirectory() as td:
        src = Path(td) / "in.bin"
        dst = Path(td) / "out.wav"
        src.write_bytes(result.audio)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-ac", "1", "-ar", "44100", str(dst)],
                       check=True)
        return dst.read_bytes()


def wav_to_mp3(wav_path: Path, mp3_path: Path, bitrate: str = "192k") -> Path:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav_path), "-codec:a", "libmp3lame", "-b:a", bitrate,
                    str(mp3_path)], check=True)
    return mp3_path
