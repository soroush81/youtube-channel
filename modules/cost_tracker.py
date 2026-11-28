"""Cost tracking, budgets, and spend approval.

Rules enforced here:
* Every paid operation is estimated first (``require_approval``).
* If the estimate would push the video over its budget -> ``BudgetExceeded`` (hard stop).
* If approval is needed and was not given explicitly -> ``ApprovalRequired``.
  Approval comes from an explicit ``--approve-cost`` CLI flag or an interactive "yes".
* Actual spend is recorded afterwards in a per-project JSON ledger.
"""
from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

from modules.common import env, get_logger, now_iso, read_json, settings, write_json

log = get_logger("cost")


class BudgetExceeded(RuntimeError):
    pass


class ApprovalRequired(RuntimeError):
    pass


@dataclass
class ElevenLabsEstimate:
    characters: int
    credits: float
    usd: float
    model_id: str

    def describe(self) -> str:
        return (f"{self.characters:,} characters × {self.credits / max(self.characters, 1):g} credit/char "
                f"= {self.credits:,.0f} credits ≈ ${self.usd:.2f} (model {self.model_id})")


def credit_multiplier(model_id: str) -> float:
    table = settings()["elevenlabs"].get("credit_multiplier", {})
    return float(table.get(model_id, table.get("default", 1.0)))


def estimate_elevenlabs(characters: int, model_id: str) -> ElevenLabsEstimate:
    credits = characters * credit_multiplier(model_id)
    usd = credits / 1000.0 * float(settings()["elevenlabs"].get("usd_per_1k_credits", 0.22))
    return ElevenLabsEstimate(characters, credits, round(usd, 4), model_id)


class CostTracker:
    def __init__(self, ledger_path: Path, budget_usd: float | None = None, approve: bool = False,
                 interactive: bool | None = None):
        self.ledger_path = Path(ledger_path)
        budget_env = env("THS_MAX_BUDGET_USD")
        self.budget = float(budget_usd if budget_usd is not None else
                            (budget_env or settings()["budget"].get("max_usd_per_video", 5.0)))
        self.threshold = float(settings()["budget"].get("require_approval_above_usd", 0.0))
        self.approve = approve
        self.interactive = sys.stdin.isatty() if interactive is None else interactive
        self.data = read_json(self.ledger_path, default=None) or {"created": now_iso(), "entries": []}
        self.data["budget_usd"] = self.budget

    # ---------------------------------------------------------------- queries
    @property
    def spent(self) -> float:
        return round(sum(e["usd"] for e in self.data["entries"] if e["kind"] == "actual"), 4)

    @property
    def remaining(self) -> float:
        return round(self.budget - self.spent, 4)

    def summary(self) -> dict:
        by_service: dict[str, float] = {}
        units: dict[str, float] = {}
        for e in self.data["entries"]:
            if e["kind"] == "actual":
                by_service[e["service"]] = round(by_service.get(e["service"], 0) + e["usd"], 4)
                if e.get("unit_name"):
                    k = f"{e['service']}:{e['unit_name']}"
                    units[k] = units.get(k, 0) + (e.get("units") or 0)
        return {"budget_usd": self.budget, "spent_usd": self.spent, "remaining_usd": self.remaining,
                "by_service": by_service, "units": units, "entries": len(self.data["entries"])}

    # ---------------------------------------------------------------- actions
    def require_approval(self, service: str, description: str, estimate_usd: float) -> None:
        """Gate a paid operation. Raises BudgetExceeded / ApprovalRequired, or returns when approved."""
        if self.spent + estimate_usd > self.budget + 1e-9:
            raise BudgetExceeded(f"{description}: estimated ${estimate_usd:.2f} would exceed the budget "
                                 f"(spent ${self.spent:.2f} of ${self.budget:.2f}). Raise the budget explicitly.")
        if estimate_usd <= 0 or estimate_usd <= self.threshold:
            return  # free, or below the user's configured auto-approval threshold (default 0)
        approved_by = None
        if self.approve:
            approved_by = "cli-flag"
        elif self.interactive:
            ans = input(f"\nPaid operation: {description}\nEstimated cost: ${estimate_usd:.2f} "
                        f"(budget remaining ${self.remaining:.2f}). Proceed? [y/N] ").strip().lower()
            if ans in ("y", "yes"):
                approved_by = "interactive"
        if not approved_by:
            raise ApprovalRequired(f"{description} (≈ ${estimate_usd:.2f}) needs approval. Re-run with --approve-cost "
                                   f"after reviewing the estimate.")
        self._add("approval", service, description, estimate_usd, approved_by=approved_by)
        log.info("Approved (%s): %s ≈ $%.4f", approved_by, description, estimate_usd)

    def record(self, service: str, description: str, usd: float, units: float | None = None,
               unit_name: str | None = None, estimated: bool = True) -> None:
        """Record actual spend (``estimated`` marks a price derived from configured rates)."""
        self._add("actual", service, description, usd, units=units, unit_name=unit_name, estimated_price=estimated)

    def _add(self, kind: str, service: str, description: str, usd: float, **extra) -> None:
        self.data["entries"].append({"ts": now_iso(), "kind": kind, "service": service,
                                     "description": description, "usd": round(float(usd), 4), **extra})
        write_json(self.ledger_path, self.data)
