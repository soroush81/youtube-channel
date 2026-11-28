"""Human approval gates. Nothing advances past a gate, and nothing is published, without
an explicit, recorded human decision.

Gates: SCRIPT, VOICE, FINAL (pre-publish). Approvals are stored in
``<project>/approvals.json`` with a fingerprint (SHA-256) of the approved file, so a file
changed after approval is detected and the approval no longer counts.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

from modules.common import get_logger, now_iso, read_json, write_json

log = get_logger("approval")

GATES = ("SCRIPT", "VOICE", "FINAL")


def _fingerprint(path: Path | None) -> str | None:
    if not path or not Path(path).exists():
        return None
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class ApprovalManager:
    def __init__(self, project_dir: Path):
        self.path = Path(project_dir) / "approvals.json"
        self.data = read_json(self.path, None) or {"approvals": {}, "log": []}

    def approve(self, gate: str, approved_by: str, artifact: Path | None = None, notes: str = "") -> dict:
        if gate not in GATES:
            raise ValueError(f"Unknown gate {gate}")
        if not approved_by.strip():
            raise ValueError("approved_by is required — approvals must be attributable to a person.")
        rec = {"gate": gate, "approved_by": approved_by, "at": now_iso(), "artifact": str(artifact) if artifact else None,
               "sha256": _fingerprint(artifact), "notes": notes}
        self.data["approvals"][gate] = rec
        self.data["log"].append({**rec, "event": "approved"})
        write_json(self.path, self.data)
        log.info("Gate %s approved by %s", gate, approved_by)
        return rec

    def revoke(self, gate: str, reason: str) -> None:
        self.data["approvals"].pop(gate, None)
        self.data["log"].append({"gate": gate, "at": now_iso(), "event": "revoked", "notes": reason})
        write_json(self.path, self.data)

    def is_approved(self, gate: str) -> bool:
        rec = self.data["approvals"].get(gate)
        if not rec:
            return False
        if rec.get("artifact") and rec.get("sha256") != _fingerprint(Path(rec["artifact"])):
            log.warning("Gate %s: approved artifact changed after approval", gate)
            return False
        return True

    def approved_paths(self) -> set[str]:
        return {str(Path(r["artifact"]).resolve()) for r in self.data["approvals"].values() if r.get("artifact")}
