import pytest

from modules.cost_tracker import ApprovalRequired, BudgetExceeded, CostTracker, estimate_elevenlabs
from workflow.approval_manager import ApprovalManager


def test_estimate_uses_model_multiplier():
    from modules.cost_tracker import credit_multiplier
    for model in ("eleven_v3", "eleven_flash_v2_5", "some_unknown_model"):
        e = estimate_elevenlabs(1000, model)
        assert e.credits == pytest.approx(1000 * credit_multiplier(model))
    a, b = estimate_elevenlabs(1000, "eleven_v3"), estimate_elevenlabs(2000, "eleven_v3")
    assert b.usd == pytest.approx(2 * a.usd)


def test_paid_operation_requires_explicit_approval(tmp_path):
    t = CostTracker(tmp_path / "c.json", budget_usd=1.0, approve=False, interactive=False)
    with pytest.raises(ApprovalRequired):
        t.require_approval("elevenlabs", "test", 0.10)
    t2 = CostTracker(tmp_path / "c.json", budget_usd=1.0, approve=True, interactive=False)
    t2.require_approval("elevenlabs", "test", 0.10)
    t2.record("elevenlabs", "test", 0.10, units=500, unit_name="characters")
    assert t2.spent == pytest.approx(0.10)


def test_budget_is_a_hard_stop(tmp_path):
    t = CostTracker(tmp_path / "c.json", budget_usd=0.5, approve=True, interactive=False)
    t.record("elevenlabs", "earlier", 0.45)
    with pytest.raises(BudgetExceeded):
        t.require_approval("elevenlabs", "too much", 0.10)


def test_free_operations_need_no_approval(tmp_path):
    CostTracker(tmp_path / "c.json", approve=False, interactive=False).require_approval("x", "free", 0.0)


def test_approval_invalidated_when_artifact_changes(tmp_path):
    f = tmp_path / "script.md"
    f.write_text("v1")
    am = ApprovalManager(tmp_path)
    with pytest.raises(ValueError):
        am.approve("SCRIPT", "  ", f)
    am.approve("SCRIPT", "Soroush", f)
    assert am.is_approved("SCRIPT") and not am.is_approved("FINAL")
    f.write_text("v2")
    assert not ApprovalManager(tmp_path).is_approved("SCRIPT")
