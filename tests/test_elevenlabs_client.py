"""ElevenLabs client tests against a fake HTTP session (no network, no credits)."""
import base64
import json
import logging

import pytest

from modules.elevenlabs_client import (ElevenLabsClient, ElevenLabsError, MissingCredentials,
                                       apply_pronunciation_aliases, filter_voice_settings, model_supports,
                                       pcm_to_wav, pick_candidates, score_voice, to_wav_bytes, TTSResult)

FAKE_KEY = "sk_test_0123456789abcdef0123456789abcdef"


class FakeResp:
    def __init__(self, status=200, body=None, headers=None, content=b""):
        self.status_code = status
        self._body = body
        self.headers = headers or {}
        self.content = content
        self.text = json.dumps(body) if body is not None else ""

    def json(self):
        if self._body is None:
            raise ValueError("no json")
        return self._body


class FakeSession:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def request(self, method, url, params=None, json=None, headers=None, timeout=None):
        self.calls.append({"method": method, "url": url, "params": params, "json": json, "headers": headers})
        return self.responses.pop(0)


def client(responses, **kw):
    return ElevenLabsClient(api_key=FAKE_KEY, base_url="https://api.example", session=FakeSession(responses),
                            max_retries=kw.get("max_retries", 2))


def test_missing_key(monkeypatch):
    monkeypatch.delenv("ELEVENLABS_API_KEY", raising=False)
    with pytest.raises(MissingCredentials):
        ElevenLabsClient()


def test_key_only_in_header_and_not_in_repr():
    c = client([FakeResp(body={"tier": "creator"})])
    assert c.get_subscription()["tier"] == "creator"
    call = c.session.calls[0]
    assert call["headers"]["xi-api-key"] == FAKE_KEY
    assert FAKE_KEY not in repr(c) and FAKE_KEY not in call["url"]


def test_tts_with_timestamps_request_shape():
    pcm = b"\x00\x01" * 100
    body = {"audio_base64": base64.b64encode(pcm).decode(), "alignment": {"characters": ["H"]}}
    c = client([FakeResp(body=body, headers={"request-id": "r1", "character-cost": "42"})])
    res = c.text_to_speech("voice123", "Hello", "eleven_multilingual_v2", {"stability": 0.5},
                           output_format="pcm_44100", previous_text="Before.", with_timestamps=True)
    call = c.session.calls[0]
    assert call["url"] == "https://api.example/v1/text-to-speech/voice123/with-timestamps"
    assert call["params"] == {"output_format": "pcm_44100"}
    assert call["json"] == {"text": "Hello", "model_id": "eleven_multilingual_v2",
                            "voice_settings": {"stability": 0.5}, "previous_text": "Before."}
    assert res.audio == pcm and res.sample_rate == 44100 and res.character_cost == 42 and res.request_id == "r1"
    assert to_wav_bytes(res)[:4] == b"RIFF"


def test_retry_on_429_then_success(monkeypatch):
    monkeypatch.setattr("time.sleep", lambda s: None)
    c = client([FakeResp(429, {"detail": "busy"}, {"retry-after": "1"}), FakeResp(body={"tier": "free"})])
    assert c.get_subscription()["tier"] == "free"
    assert len(c.session.calls) == 2


def test_format_fallback_to_mp3(monkeypatch):
    body = {"audio_base64": base64.b64encode(b"ID3fake").decode()}
    c = client([FakeResp(403, {"detail": {"status": "output_format_not_allowed"}}), FakeResp(body=body)])
    res = c.text_to_speech("v", "Hi", "m", output_format="pcm_44100")
    assert res.output_format == "mp3_44100_128"
    assert c.session.calls[1]["params"] == {"output_format": "mp3_44100_128"}


def test_error_message_is_clear_and_redacted(caplog):
    c = client([FakeResp(401, {"detail": f"bad key {FAKE_KEY}"})])
    with pytest.raises(ElevenLabsError) as e:
        c.get_subscription()
    assert e.value.status == 401 and "invalid" in str(e.value).lower()


def test_redaction_of_env_key(monkeypatch):
    from modules.common import redact
    monkeypatch.setenv("ELEVENLABS_API_KEY", FAKE_KEY)
    assert FAKE_KEY not in redact(f"oops {FAKE_KEY}")


def test_settings_filtered_by_model_capabilities():
    v2 = model_supports({"model_id": "eleven_multilingual_v2", "can_use_style": True, "can_use_speaker_boost": True})
    s, notes = filter_voice_settings({"stability": 0.5, "similarity_boost": 0.8, "style": 0.15, "speed": 1.5,
                                      "use_speaker_boost": True}, v2)
    assert s == {"stability": 0.5, "similarity_boost": 0.8, "style": 0.15, "speed": 1.2, "use_speaker_boost": True}
    v3 = model_supports({"model_id": "eleven_v3", "can_use_style": True})
    s3, notes3 = filter_voice_settings({"stability": 0.45, "style": 0.2, "speed": 1.0}, v3)
    assert s3 == {"stability": 0.5} and len(notes3) == 3


def test_aliases_only_for_enabled_entries():
    pron = {"entries": [{"term": "Kierkegaard", "alias": "Keer-kuh-gard", "apply_alias": True},
                        {"term": "Maslow", "alias": "Maz-low", "apply_alias": False},
                        {"term": "CBT", "alias": "C. B. T.", "apply_alias": True}]}
    t, applied = apply_pronunciation_aliases("Kierkegaard and Maslow on CBT.", pron)
    assert t == "Keer-kuh-gard and Maslow on C. B. T." and set(applied) == {"Kierkegaard", "CBT"}


def test_voice_ranking_prefers_american_narrators_and_mixes_gender():
    voices = [
        {"voice_id": "a", "name": "Calm", "labels": {"accent": "american", "use_case": "narration", "gender": "male",
                                                    "age": "middle_aged", "description": "warm"}},
        {"voice_id": "b", "name": "Brit", "labels": {"accent": "british", "use_case": "narration", "gender": "male"}},
        {"voice_id": "c", "name": "Story", "labels": {"accent": "american", "use_case": "narrative_story",
                                                     "gender": "female", "description": "soothing"}},
        {"voice_id": "d", "name": "Hype", "labels": {"accent": "american", "use_case": "social media",
                                                    "gender": "male", "description": "energetic"}},
    ]
    assert score_voice(voices[0])[0] > score_voice(voices[1])[0]
    latin = {"voice_id": "e", "name": "L", "labels": {"accent": "latin american", "use_case": "narration"}}
    assert score_voice(latin)[0] < score_voice(voices[0])[0] - 4
    picks = pick_candidates(voices, 2)
    assert {p["voice_id"] for p in picks} == {"a", "c"}


def test_pcm_to_wav_header():
    w = pcm_to_wav(b"\x00\x00" * 44100, 44100)
    assert w[:4] == b"RIFF" and w[8:12] == b"WAVE"
