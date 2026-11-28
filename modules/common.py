"""Shared utilities: configuration, logging (with secret redaction), safe file I/O.

Every module imports from here so that paths, logging, and file-safety rules are
consistent across the pipeline.
"""
from __future__ import annotations

import json
import logging
import os
import re
import tempfile
import unicodedata
from datetime import datetime, timezone
from functools import lru_cache
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Any

import yaml

try:  # optional: load .env if present
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover
    load_dotenv = None

ROOT = Path(__file__).resolve().parent.parent
CONFIG_DIR = ROOT / "config"

if load_dotenv is not None:
    load_dotenv(ROOT / ".env", override=False)

# Environment variables whose values must never appear in logs or reports.
SECRET_ENV_VARS = ("ELEVENLABS_API_KEY", "ANTHROPIC_API_KEY", "YOUTUBE_CLIENT_SECRET")


# --------------------------------------------------------------------------- config
@lru_cache(maxsize=None)
def load_yaml(name: str) -> dict[str, Any]:
    """Load a YAML file from config/ (cached)."""
    with open(CONFIG_DIR / name, encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {}


def settings() -> dict[str, Any]:
    return load_yaml("settings.yaml")


def channel_profile() -> dict[str, Any]:
    return load_yaml("channel_profile.yaml")


def content_rules() -> dict[str, Any]:
    return load_yaml("content_rules.yaml")


def path_for(key: str) -> Path:
    """Absolute path for a key in settings.paths, created on demand."""
    p = ROOT / settings()["paths"][key]
    p.mkdir(parents=True, exist_ok=True)
    return p


def env(name: str, default: str | None = None) -> str | None:
    """Read an environment variable, treating empty strings as unset."""
    val = os.environ.get(name, "").strip()
    return val or default


# -------------------------------------------------------------------------- logging
class RedactingFilter(logging.Filter):
    """Removes secret values (and anything that looks like an API key) from log records."""

    KEY_PATTERN = re.compile(r"\b(sk[-_][A-Za-z0-9_\-]{12,}|[a-f0-9]{32,})\b")

    def filter(self, record: logging.LogRecord) -> bool:
        msg = record.getMessage()
        record.msg = redact(msg)
        record.args = ()
        return True


def redact(text: str) -> str:
    for var in SECRET_ENV_VARS:
        val = os.environ.get(var, "").strip()
        if len(val) >= 6:
            text = text.replace(val, f"<{var}:redacted>")
    return RedactingFilter.KEY_PATTERN.sub("<redacted>", text)


_LOGGING_READY = False


def get_logger(name: str) -> logging.Logger:
    """Logger writing to logs/pipeline.log (rotating) and stderr, with redaction."""
    global _LOGGING_READY
    if not _LOGGING_READY:
        root = logging.getLogger("ths")
        root.setLevel(logging.INFO)
        fmt = logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
        log_dir = ROOT / "logs"
        log_dir.mkdir(exist_ok=True)
        fh = RotatingFileHandler(log_dir / "pipeline.log", maxBytes=2_000_000, backupCount=5,
                                 encoding="utf-8")
        fh.setFormatter(fmt)
        fh.addFilter(RedactingFilter())
        sh = logging.StreamHandler()
        sh.setLevel(logging.WARNING)
        sh.setFormatter(fmt)
        sh.addFilter(RedactingFilter())
        root.addHandler(fh)
        root.addHandler(sh)
        _LOGGING_READY = True
    return logging.getLogger(f"ths.{name}")


# ------------------------------------------------------------------------- file I/O
def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def slugify(text: str, max_len: int = 60) -> str:
    """Safe, lowercase, ASCII file/folder name."""
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower()
    return (text[:max_len].rstrip("-")) or "untitled"


def atomic_write_text(path: Path, content: str) -> Path:
    """Write via a temp file + rename so an interruption never leaves a half-written file."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(content)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise
    return path


def atomic_write_bytes(path: Path, data: bytes) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise
    return path


def write_json(path: Path, data: Any) -> Path:
    return atomic_write_text(path, json.dumps(data, indent=2, ensure_ascii=False, default=str) + "\n")


def read_json(path: Path, default: Any = None) -> Any:
    path = Path(path)
    if not path.exists():
        return default
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


class ProtectedFileError(RuntimeError):
    """Raised when code tries to overwrite an approved asset without confirmation."""


def save_version(directory: Path, stem: str, content: str, suffix: str = ".md") -> Path:
    """Save content as the next numbered version: <stem>_v001.md, <stem>_v002.md, ...

    Never overwrites an existing version, so every revision is kept.
    """
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    existing = sorted(directory.glob(f"{stem}_v[0-9][0-9][0-9]{suffix}"))
    n = int(existing[-1].stem.rsplit("_v", 1)[1]) + 1 if existing else 1
    return atomic_write_text(directory / f"{stem}_v{n:03d}{suffix}", content)


def guard_overwrite(path: Path, approved_paths: set[str] | None = None, confirm: bool = False) -> None:
    """Refuse to overwrite an approved asset unless confirm=True."""
    if approved_paths and str(Path(path).resolve()) in approved_paths and not confirm:
        raise ProtectedFileError(f"{path} is an approved asset; pass confirm=True to overwrite.")
