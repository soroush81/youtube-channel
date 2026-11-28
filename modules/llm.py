"""LLM provider abstraction for creative/editorial steps (ideas, scripts, editor review).

Two providers:

* ``claude_code`` (default, no extra cost): the pipeline writes a prompt file to
  ``<workdir>/prompts/<task>.md`` and stops with a ``PendingResponse``. You open the
  project in Claude Code (included with Claude Pro) and ask it to complete the pending
  prompts; it saves the answer to ``<workdir>/responses/<task>.<ext>``. Re-running the
  step picks the answer up. This keeps a human in the loop and costs nothing extra.

* ``anthropic``: the pay-per-use Claude API. Claude Pro does NOT include API credit.
  Requires ``ANTHROPIC_API_KEY`` and the ``anthropic`` package. Every call is estimated
  first and must be approved through the cost tracker.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from modules.common import atomic_write_text, env, get_logger, now_iso, settings

log = get_logger("llm")


class PendingResponse(Exception):
    """The prompt has been written; a response file is needed to continue."""

    def __init__(self, prompt_path: Path, response_path: Path):
        super().__init__(f"Waiting for a response. Prompt: {prompt_path} — save the answer to: {response_path}")
        self.prompt_path = prompt_path
        self.response_path = response_path


@dataclass
class LLMResult:
    text: str
    provider: str
    input_tokens: int = 0
    output_tokens: int = 0
    cost_usd: float = 0.0


class ClaudeCodeProvider:
    name = "claude_code"

    def complete(self, task: str, system: str, prompt: str, workdir: Path, response_ext: str = "md") -> LLMResult:
        workdir = Path(workdir)
        prompt_path = workdir / "prompts" / f"{task}.md"
        response_path = workdir / "responses" / f"{task}.{response_ext}"
        if response_path.exists() and response_path.stat().st_size > 0:
            return LLMResult(text=response_path.read_text(encoding="utf-8"), provider=self.name)
        body = (f"<!-- generated {now_iso()} by The Human Side pipeline -->\n"
                f"# Task: {task}\n\n"
                f"**Save your complete answer to:** `{response_path.relative_to(workdir.parent.parent) if _is_rel(response_path, workdir.parent.parent) else response_path}`\n"
                f"(format: {response_ext.upper()}, no extra commentary outside the requested format)\n\n"
                f"## Role and rules\n\n{system}\n\n## Request\n\n{prompt}\n")
        atomic_write_text(prompt_path, body)
        response_path.parent.mkdir(parents=True, exist_ok=True)
        log.info("Prompt written for %s: %s", task, prompt_path)
        raise PendingResponse(prompt_path, response_path)


def _is_rel(p: Path, base: Path) -> bool:
    try:
        p.relative_to(base)
        return True
    except ValueError:
        return False


class AnthropicProvider:
    """Pay-per-use Claude API provider. Untested here without a key; guarded by cost approval."""

    name = "anthropic"

    def __init__(self) -> None:
        cfg = settings()["llm"]
        self.model = cfg.get("anthropic_model", "claude-opus-5-5")
        self.effort = cfg.get("anthropic_effort", "medium")
        self.pricing = cfg.get("anthropic_pricing_per_mtok", {"input": 4.0, "output": 20.0})
        if not env("ANTHROPIC_API_KEY"):
            raise RuntimeError("ANTHROPIC_API_KEY is not set. Use provider 'claude_code' (free with Claude Pro) "
                               "or add a key to .env (API usage is billed separately from Claude Pro).")

    def estimate_cost(self, prompt_chars: int, max_output_tokens: int = 8000) -> float:
        in_tok = prompt_chars / 3.5
        return round(in_tok / 1e6 * self.pricing["input"] + max_output_tokens / 1e6 * self.pricing["output"], 4)

    def complete(self, task: str, system: str, prompt: str, workdir: Path, response_ext: str = "md",
                 cost_tracker=None, max_tokens: int = 32000) -> LLMResult:
        import anthropic  # optional dependency

        est = self.estimate_cost(len(system) + len(prompt), max_output_tokens=min(max_tokens, 8000))
        if cost_tracker is not None:
            cost_tracker.require_approval("anthropic", f"LLM task '{task}' on {self.model}", est)
        client = anthropic.Anthropic()
        with client.beta.messages.stream(
            model=self.model,
            max_tokens=max_tokens,
            system=system,
            thinking={"type": "adaptive"},
            output_config={"effort": self.effort},
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            messages=[{"role": "user", "content": prompt}],
        ) as stream:
            msg = stream.get_final_message()
        if msg.stop_reason == "refusal":
            raise RuntimeError(f"The model declined task '{task}'. Rephrase or complete it in Claude Code.")
        text = "".join(b.text for b in msg.content if b.type == "text")
        cost = (msg.usage.input_tokens / 1e6 * self.pricing["input"]
                + msg.usage.output_tokens / 1e6 * self.pricing["output"])
        if cost_tracker is not None:
            cost_tracker.record("anthropic", f"LLM task '{task}'", round(cost, 4),
                                units=msg.usage.input_tokens + msg.usage.output_tokens, unit_name="tokens")
        resp = Path(workdir) / "responses" / f"{task}.{response_ext}"
        atomic_write_text(resp, text)
        return LLMResult(text, self.name, msg.usage.input_tokens, msg.usage.output_tokens, round(cost, 4))


def get_provider(name: str | None = None):
    name = name or settings()["llm"].get("provider", "claude_code")
    if name == "claude_code":
        return ClaudeCodeProvider()
    if name == "anthropic":
        return AnthropicProvider()
    raise ValueError(f"Unknown LLM provider: {name}")


def extract_json(text: str):
    """Parse JSON from a response that may be wrapped in ```json fences."""
    import json
    import re

    m = re.search(r"```(?:json)?\s*(.*?)```", text, re.DOTALL)
    payload = m.group(1) if m else text
    start = min([i for i in (payload.find("{"), payload.find("[")) if i >= 0], default=0)
    return json.loads(payload[start:])
