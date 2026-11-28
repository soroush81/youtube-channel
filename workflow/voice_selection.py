"""Narrator selection: discover -> plan (cost) -> generate samples -> compare -> human approves.

No full video narration is generated until a voice has been approved here.

Files (all under data/voice_tests/, git-ignored):
  sample_script.md          the 30–45 s test script (QC'd like any script)
  discovery.json            plan, models, voices (no secrets)
  plan.json                 candidates, settings, cost estimate
  <run>/<voice>/sample.wav  intermediate audio (WAV)
  <run>/<voice>/sample.mp3  listening copy
  <run>/comparison.md       side-by-side report for review
  <run>/listen.html         local page with both players
  approved_voice.json       the human decision
"""
from __future__ import annotations

import html
from pathlib import Path

from modules.audio_quality_control import qc_audio, save_audio_report
from modules.common import (atomic_write_bytes, atomic_write_text, env, get_logger, load_yaml, now_iso, path_for,
                            read_json, settings, slugify, write_json)
from modules.cost_tracker import CostTracker, estimate_elevenlabs
from modules.elevenlabs_client import (ElevenLabsClient, apply_pronunciation_aliases, filter_voice_settings,
                                       model_supports, pick_candidates, score_voice, to_wav_bytes, wav_to_mp3)
from modules.script_format import load_script

log = get_logger("voice_selection")


def _dir() -> Path:
    return path_for("voice_tests")


def sample_text() -> tuple[str, int, int]:
    """(tts_text, word_count, longest_pause) of the voice-test script, with aliases applied."""
    import json

    script = load_script(_dir() / "sample_script.md")
    pron = json.loads((Path(__file__).resolve().parent.parent / "config" / "pronunciation_dictionary.json")
                      .read_text(encoding="utf-8"))
    parts = []
    for p in script.paragraphs:
        t, _ = apply_pronunciation_aliases(p.text, pron)
        parts.append(t)
    longest_pause = max([p.pause_after for p in script.paragraphs] or [0])
    # Paragraph breaks give the model natural pauses; one request keeps the sample cheap.
    return "\n\n".join(parts), script.word_count, longest_pause


def discover(client: ElevenLabsClient | None = None) -> dict:
    """Query the account: plan/usage, models, voices. Free API calls (no characters used)."""
    client = client or ElevenLabsClient()
    try:
        sub = client.get_subscription()
    except Exception as exc:  # restricted keys may lack user_read; plan info is optional
        from modules.elevenlabs_client import ElevenLabsError
        if not isinstance(exc, ElevenLabsError) or exc.status not in (401, 403):
            raise
        log.warning("Subscription info unavailable (%s); continuing without credit balance.", exc.status)
        sub = {"tier": "unknown (key lacks user_read permission)"}
    models = client.list_models()
    voices = client.list_voices()
    keep_sub = {k: sub.get(k) for k in ("tier", "status", "character_count", "character_limit",
                                        "next_character_count_reset_unix", "can_extend_character_limit",
                                        "voice_limit", "professional_voice_limit", "currency")}
    model_rows = [{"model_id": m.get("model_id"), "name": m.get("name"), "caps": model_supports(m),
                   "max_chars_subscribed": m.get("max_characters_request_subscribed_user"),
                   "cost_factor": (m.get("model_rates") or {}).get("character_cost_multiplier")}
                  for m in models if m.get("can_do_text_to_speech", True)]
    voice_rows = []
    for v in voices:
        s, why = score_voice(v)
        voice_rows.append({"voice_id": v.get("voice_id"), "name": v.get("name"), "category": v.get("category"),
                           "labels": v.get("labels"), "description": v.get("description"),
                           "preview_url": v.get("preview_url"), "fit_score": s, "fit_reasons": why})
    voice_rows.sort(key=lambda r: r["fit_score"], reverse=True)
    data = {"discovered_at": now_iso(), "subscription": keep_sub, "models": model_rows, "voices": voice_rows}
    write_json(_dir() / "discovery.json", data)
    return data


def plan(discovery: dict | None = None, model_id: str | None = None, voice_ids: list[str] | None = None) -> dict:
    """Choose candidates + settings and estimate cost. Makes no paid calls."""
    discovery = discovery or read_json(_dir() / "discovery.json")
    if not discovery:
        raise RuntimeError("Run discovery first: python main.py voice discover")
    cfg = settings()["elevenlabs"]
    model_id = model_id or env("ELEVENLABS_MODEL_ID") or cfg["default_model_id"]
    model = next((m for m in discovery["models"] if m["model_id"] == model_id), None)
    if model is None:
        avail = ", ".join(m["model_id"] for m in discovery["models"])
        raise RuntimeError(f"Model {model_id} is not available on this account. Available: {avail}")
    vs, notes = filter_voice_settings(cfg["voice_settings"], model["caps"])
    if voice_ids:
        cands = [v for v in discovery["voices"] if v["voice_id"] in voice_ids]
    else:
        cands = pick_candidates([{**v, "labels": v.get("labels") or {}} for v in discovery["voices"]],
                                int(cfg["voice_test"].get("candidates", 2)))
    text, n_words, pause = sample_text()
    est = estimate_elevenlabs(len(text), model_id)
    sub = discovery.get("subscription", {})
    remaining = None
    if sub.get("character_limit") is not None and sub.get("character_count") is not None:
        remaining = int(sub["character_limit"]) - int(sub["character_count"])
    p = {
        "planned_at": now_iso(), "model_id": model_id, "voice_settings": vs, "settings_notes": notes,
        "candidates": [{"voice_id": c["voice_id"], "name": c["name"], "labels": c.get("labels"),
                        "fit_score": c.get("fit_score"), "fit_reasons": c.get("fit_reasons")} for c in cands],
        "sample_characters": len(text), "sample_words": n_words,
        "per_voice": est.__dict__, "total_credits": est.credits * len(cands), "total_usd": round(est.usd * len(cands), 4),
        "account_credits_remaining": remaining,
        "fits_in_remaining_credits": (remaining is None) or (est.credits * len(cands) <= remaining),
    }
    write_json(_dir() / "plan.json", p)
    return p


def run_samples(approve: bool = False, client: ElevenLabsClient | None = None) -> Path:
    """Generate one sample per candidate (paid). Requires explicit cost approval."""
    p = read_json(_dir() / "plan.json")
    if not p:
        raise RuntimeError("Run planning first: python main.py voice plan")
    if not p["fits_in_remaining_credits"]:
        raise RuntimeError("The voice test would exceed the account's remaining credits.")
    tracker = CostTracker(_dir() / "costs.json", approve=approve)
    tracker.require_approval("elevenlabs", f"Voice test: {len(p['candidates'])} samples × "
                                           f"{p['sample_characters']} chars on {p['model_id']}", p["total_usd"])
    client = client or ElevenLabsClient()
    text, n_words, pause = sample_text()
    run_dir = _dir() / now_iso().replace(":", "").replace("+0000", "Z")
    results = []
    for c in p["candidates"]:
        vdir = run_dir / slugify(f"{c['name']}-{c['voice_id'][:6]}")
        res = client.text_to_speech(c["voice_id"], text, p["model_id"], p["voice_settings"], with_timestamps=True)
        est = estimate_elevenlabs(res.character_cost or len(text), p["model_id"])
        tracker.record("elevenlabs", f"voice test {c['name']}", est.usd, units=res.character_cost or len(text),
                       unit_name="characters")
        wav = atomic_write_bytes(vdir / "sample.wav", to_wav_bytes(res))
        mp3 = wav_to_mp3(wav, vdir / "sample.mp3")
        if res.alignment:
            write_json(vdir / "alignment.json", res.alignment)
        qc = qc_audio(wav, expected_words=n_words, expect_pause_s=pause)
        save_audio_report(qc, vdir / "audio_qc")
        results.append({**c, "wav": str(wav), "mp3": str(mp3), "output_format": res.output_format,
                        "request_id": res.request_id, "characters_billed": res.character_cost,
                        "estimated_usd": est.usd, "qc": qc.to_dict()})
    write_json(run_dir / "results.json", {"plan": p, "results": results, "generated_at": now_iso()})
    _write_comparison(run_dir, p, results, tracker)
    write_json(_dir() / "state.json", {"status": "awaiting_voice_selection", "run": str(run_dir), "updated": now_iso()})
    return run_dir


def _write_comparison(run_dir: Path, p: dict, results: list[dict], tracker: CostTracker) -> None:
    lines = ["# Narrator Voice Test — The Human Side", "", f"Model: `{p['model_id']}` · Settings: `{p['voice_settings']}`"]
    if p["settings_notes"]:
        lines.append("Notes: " + "; ".join(p["settings_notes"]))
    lines += ["", "| | " + " | ".join(r["name"] for r in results) + " |", "|---|" + "---|" * len(results)]
    rows = [("Voice ID", lambda r: f"`{r['voice_id']}`"), ("Fit score", lambda r: r.get("fit_score")),
            ("Duration", lambda r: f"{r['qc']['duration_s']:.1f}s"), ("Pace (wpm)", lambda r: r["qc"]["words_per_minute"]),
            ("Loudness (LUFS)", lambda r: r["qc"]["integrated_lufs"]), ("Peak (dBFS)", lambda r: r["qc"]["peak_dbfs"]),
            ("Audio QC", lambda r: "PASS" if r["qc"]["passed"] else "FAIL"),
            ("Characters billed", lambda r: r.get("characters_billed") or "n/a"),
            ("Est. cost", lambda r: f"${r['estimated_usd']:.3f}"), ("Listen", lambda r: Path(r["mp3"]).relative_to(run_dir))]
    for label, fn in rows:
        lines.append(f"| {label} | " + " | ".join(str(fn(r)) for r in results) + " |")
    lines += ["", "## Listen for", "", "- Naturalness: does it sound like a person thinking, not reading?",
              "- Warmth and calm without sounding sleepy; emotion without drama.",
              "- Pronunciation of every word; American accent consistency.",
              "- Pauses at paragraph breaks; pacing around 140–160 wpm.", "",
              f"Total spent on this test (estimated): ${tracker.spent:.3f}", "",
              "## Decide", "", "```", "python main.py voice approve --voice-id <VOICE_ID>", "```"]
    atomic_write_text(run_dir / "comparison.md", "\n".join(lines) + "\n")
    players = "".join(f"<section><h2>{html.escape(r['name'])}</h2><p><code>{r['voice_id']}</code> · "
                      f"{r['qc']['duration_s']:.1f}s · {r['qc']['words_per_minute']} wpm</p>"
                      f"<audio controls src='{Path(r['mp3']).relative_to(run_dir)}'></audio></section>" for r in results)
    atomic_write_text(run_dir / "listen.html", f"<!doctype html><meta charset=utf-8><title>Voice test</title>"
                      f"<style>body{{font-family:system-ui;max-width:720px;margin:2rem auto;padding:0 1rem}}"
                      f"section{{margin:1.5rem 0}}audio{{width:100%}}</style><h1>The Human Side — voice test</h1>{players}")


def approve_voice(voice_id: str, notes: str = "") -> Path:
    state = read_json(_dir() / "state.json", {}) or {}
    p = read_json(_dir() / "plan.json", {}) or {}
    cand = next((c for c in p.get("candidates", []) if c["voice_id"] == voice_id), None)
    rec = {"voice_id": voice_id, "name": cand["name"] if cand else None, "model_id": p.get("model_id"),
           "voice_settings": p.get("voice_settings"), "approved_at": now_iso(), "approved_by": "human (CLI)",
           "from_run": state.get("run"), "notes": notes}
    out = write_json(_dir() / "approved_voice.json", rec)
    write_json(_dir() / "state.json", {**state, "status": "voice_approved", "voice_id": voice_id, "updated": now_iso()})
    return out


def run_variants(voice_id: str, voice_name: str, variants: list[dict], approve: bool = False,
                 client: ElevenLabsClient | None = None, label: str = "tuning") -> Path:
    """Generate the sample script with ONE voice under several model/setting variants.

    Each variant: {"name", "model_id", "voice_settings", optional "text" (TTS-only text, e.g. with
    v3 audio tags)}. Settings are filtered against the model's discovered capabilities.
    """
    disc = read_json(_dir() / "discovery.json")
    if not disc:
        raise RuntimeError("Run discovery first: python main.py voice discover")
    caps = {m["model_id"]: m["caps"] for m in disc["models"]}
    base_text, n_words, pause = sample_text()
    from modules.cost_tracker import estimate_elevenlabs as est_fn
    total = sum(est_fn(len(v.get("text") or base_text), v["model_id"]).usd for v in variants)
    tracker = CostTracker(_dir() / "costs.json", approve=approve)
    tracker.require_approval("elevenlabs", f"Voice tuning: {len(variants)} variants of {voice_name}", total)
    client = client or ElevenLabsClient()
    run_dir = _dir() / (now_iso().replace(":", "").replace("+0000", "Z") + f"-{label}")
    results = []
    for v in variants:
        if v["model_id"] not in caps:
            raise RuntimeError(f"Model {v['model_id']} not available on this account")
        if v.get("force_settings"):  # deliberate experiment: send settings unfiltered; the API validates
            vs, notes = dict(v["voice_settings"]), ["settings sent unfiltered (experiment)"]
        else:
            vs, notes = filter_voice_settings(v["voice_settings"], caps[v["model_id"]])
        text = v.get("text") or base_text
        try:
            res = client.text_to_speech(voice_id, text, v["model_id"], vs, with_timestamps=True)
        except Exception as exc:  # some models may not support timestamps; retry plain once
            from modules.elevenlabs_client import ElevenLabsError
            if not isinstance(exc, ElevenLabsError) or exc.status not in (400, 404, 422):
                raise
            log.warning("Timestamps unavailable for %s (%s); retrying without", v["model_id"], exc.status)
            res = client.text_to_speech(voice_id, text, v["model_id"], vs, with_timestamps=False)
        billed = res.character_cost or len(text)
        cost = est_fn(billed, "default").usd  # header reports credits actually charged
        tracker.record("elevenlabs", f"tuning {voice_name} {v['name']}", cost, units=billed, unit_name="credits")
        vdir = run_dir / slugify(v["name"])
        wav = atomic_write_bytes(vdir / "sample.wav", to_wav_bytes(res))
        mp3 = wav_to_mp3(wav, vdir / "sample.mp3")
        if res.alignment:
            write_json(vdir / "alignment.json", res.alignment)
        qc = qc_audio(wav, expected_words=n_words, expect_pause_s=pause)
        save_audio_report(qc, vdir / "audio_qc")
        results.append({"name": v["name"], "voice_id": voice_id, "model_id": v["model_id"], "voice_settings": vs,
                        "settings_notes": notes, "tts_text": text, "wav": str(wav), "mp3": str(mp3),
                        "credits_billed": res.character_cost, "estimated_usd": cost, "qc": qc.to_dict()})
    write_json(run_dir / "results.json", {"voice": voice_name, "results": results, "generated_at": now_iso()})
    return run_dir
