"""Cloudflare Workers AI image generation, FREE allocation only (owner, 2026-12-19).

Facts read in Cloudflare's docs on 2026-12-19 (pricing page dated 2026-12-14, klein-4b changelog 2026-01-15):
- Free allocation: 10,000 Neurons per day, reset 00:00 UTC. On the Workers Free plan usage above it fails with an
  error (no charge). On Workers Paid it is billed at $0.011 / 1,000 Neurons -> keep the account on Workers Free.
- @cf/black-forest-labs/flux-2-klein-4b: 5.37 Neurons per input 512x512 tile, 26.05 per output 512x512 tile;
  multipart form: prompt, width/height (256-1920), input_image_0..3 (each smaller than 512x512); steps fixed at 4.
- @cf/black-forest-labs/flux-1-schnell: 4.80 Neurons per 512x512 tile + 9.60 per step (max 8); JSON: prompt, steps.
- REST: POST https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}/ai/run/{model}, Bearer token.

Safety rules (owner): only the models in ALLOWED_MODELS, never an automatic switch to another model or provider;
a local per-UTC-day Neuron ledger with a hard cap below the free 10,000; on a quota/limit/auth error stop at once
(raise) and never return a placeholder image. Credentials only from the environment: CLOUDFLARE_ACCOUNT_ID, and
CLOUDFLARE_API_TOKEN (in the cloud session the proxy injects the token; run with CLOUDFLARE_API_TOKEN=proxy-injected).
"""
from __future__ import annotations

import base64
import datetime as dt
import io
import json
import math
import os
import time
from pathlib import Path

import requests
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
LEDGER = ROOT / "data" / "usage" / "cloudflare_neurons.json"
FREE_DAILY = 10_000
DEFAULT_CAP = 8_000          # stop well below the free allocation (our estimate can be off)

KLEIN_4B = "@cf/black-forest-labs/flux-2-klein-4b"
SCHNELL = "@cf/black-forest-labs/flux-1-schnell"
ALLOWED_MODELS = {KLEIN_4B, SCHNELL}


class CloudflareImageError(RuntimeError):
    """Any failure. Generation stops; nothing is substituted."""


class QuotaExhausted(CloudflareImageError):
    """Daily cap / free allocation reached: stop and tell the owner."""


def _tiles(w: int, h: int) -> int:
    return math.ceil(w / 512) * math.ceil(h / 512)


def estimate_neurons(model: str, width: int, height: int, n_inputs: int = 0, steps: int = 4) -> float:
    """Conservative estimate (rounds tiles up)."""
    if model == KLEIN_4B:
        return 26.05 * _tiles(width, height) + 5.37 * n_inputs
    if model == SCHNELL:
        return 4.80 * _tiles(1024, 1024) + 9.60 * steps
    raise CloudflareImageError(f"model not allowed: {model}")


def _today() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")


def usage_today() -> dict:
    data = json.loads(LEDGER.read_text()) if LEDGER.exists() else {}
    return data.get(_today(), {"neurons_estimated": 0.0, "images": 0, "calls": []})


def _record(entry: dict) -> None:
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    data = json.loads(LEDGER.read_text()) if LEDGER.exists() else {}
    day = data.setdefault(_today(), {"neurons_estimated": 0.0, "images": 0, "calls": []})
    day["neurons_estimated"] = round(day["neurons_estimated"] + entry["neurons_estimated"], 2)
    day["images"] += 1 if entry.get("ok") else 0
    day["calls"].append(entry)
    LEDGER.write_text(json.dumps(data, indent=1))


def cap() -> float:
    try:
        return min(float(os.environ.get("CF_DAILY_NEURON_CAP", DEFAULT_CAP)), FREE_DAILY)
    except ValueError:
        return DEFAULT_CAP


def check_budget(neurons: float) -> None:
    used = usage_today()["neurons_estimated"]
    if used + neurons > cap():
        raise QuotaExhausted(f"Daily Neuron cap reached: used ~{used:.0f}, this call ~{neurons:.0f}, cap {cap():.0f} "
                             f"(free allocation {FREE_DAILY}/day, resets 00:00 UTC). Stopped; nothing generated.")


def _ref_png(path: Path) -> bytes:
    """Reference image resized to fit inside 511x511 (docs: inputs must be smaller than 512x512)."""
    im = Image.open(path).convert("RGB")
    im.thumbnail((511, 511))
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return buf.getvalue()


def generate(prompt: str, out_png: Path, width: int = 1280, height: int = 720, references: list[Path] | None = None,
             model: str = KLEIN_4B, timeout: int = 180) -> dict:
    """Generate one image, save it to out_png, return a usage record. Raises on any problem (no fallback)."""
    if model not in ALLOWED_MODELS:
        raise CloudflareImageError(f"model not allowed (free models only): {model}")
    account = os.environ.get("CLOUDFLARE_ACCOUNT_ID")
    token = os.environ.get("CLOUDFLARE_API_TOKEN")
    if not account or not token:
        raise CloudflareImageError("CLOUDFLARE_ACCOUNT_ID / CLOUDFLARE_API_TOKEN not set")
    refs = list(references or [])[:4]
    if model == SCHNELL and refs:
        raise CloudflareImageError("flux-1-schnell takes no reference images")
    if not (256 <= width <= 1920 and 256 <= height <= 1920):
        raise CloudflareImageError("width/height must be 256-1920")
    neurons = estimate_neurons(model, width, height, len(refs))
    check_budget(neurons)

    url = f"https://api.cloudflare.com/client/v4/accounts/{account}/ai/run/{model}"
    headers = {"Authorization": f"Bearer {token}"}
    t0 = time.time()
    entry = {"time": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "model": model,
             "size": f"{width}x{height}", "inputs": len(refs), "neurons_estimated": round(neurons, 2),
             "out": str(out_png.relative_to(ROOT)) if out_png.is_absolute() and ROOT in out_png.parents else str(out_png)}
    resp = None
    for attempt in range(3):
        try:
            if model == KLEIN_4B:
                files = {"prompt": (None, prompt), "width": (None, str(width)), "height": (None, str(height))}
                for i, r in enumerate(refs):
                    files[f"input_image_{i}"] = (f"ref{i}.png", _ref_png(Path(r)), "image/png")
                resp = requests.post(url, headers=headers, files=files, timeout=timeout)
            else:
                resp = requests.post(url, headers=headers, json={"prompt": prompt, "steps": 4}, timeout=timeout)
        except requests.RequestException as e:
            if attempt == 2:
                raise CloudflareImageError(f"network error: {e}") from e
            time.sleep(5 * (attempt + 1))
            continue
        if resp.status_code >= 500 and attempt < 2:
            time.sleep(5 * (attempt + 1))
            continue
        break

    text = resp.text[:500]
    low = text.lower()
    if resp.status_code in (401, 403):
        _record({**entry, "ok": False, "neurons_estimated": 0, "error": f"HTTP {resp.status_code}"})
        raise CloudflareImageError(f"auth failed (HTTP {resp.status_code}): check the token / account. {text}")
    if resp.status_code == 429 or resp.status_code != 200 and any(k in low for k in ("neuron", "quota", "daily free", "allocation", "exceeded")):
        _record({**entry, "ok": False, "neurons_estimated": 0, "error": f"HTTP {resp.status_code} quota"})
        raise QuotaExhausted(f"Cloudflare says the free allocation/rate limit is used up (HTTP {resp.status_code}). "
                             f"Stopped; nothing generated. {text}")
    if resp.status_code != 200:
        _record({**entry, "ok": False, "neurons_estimated": 0, "error": f"HTTP {resp.status_code}"})
        raise CloudflareImageError(f"HTTP {resp.status_code}: {text}")
    try:
        body = resp.json()
        b64 = (body.get("result") or {}).get("image") or body.get("image")
        raw = base64.b64decode(b64)
        Image.open(io.BytesIO(raw)).verify()
    except Exception as e:  # noqa: BLE001
        _record({**entry, "ok": False, "error": "bad response"})
        raise CloudflareImageError(f"no valid image in the response: {text[:200]}") from e
    out_png = Path(out_png)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    Image.open(io.BytesIO(raw)).convert("RGB").save(out_png)
    entry.update(ok=True, seconds=round(time.time() - t0, 1))
    _record(entry)
    return entry
