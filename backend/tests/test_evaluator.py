# backend/tests/test_evaluator.py
import pytest

from axiomforge.engine.evaluator import (
    PayloadValidationError,
    evaluate_decision,
    synthesize_fallback_cases,
)
from axiomforge.engine.ir import (
    AllOf,
    AtomicClause,
    Compare,
    DomainField,
    PolicyIR,
    PolicyRule,
    SafetyInvariant,
)


def _certified_ir() -> PolicyIR:
    return PolicyIR(
        policy_name="Deal Desk Certified",
        outcomes=["AUTO_APPROVE", "VP_ESCALATE", "HARD_REJECT"],
        fields=[
            DomainField(name="arr", field_type="int", min_value=0, max_value=1000000),
            DomainField(name="margin", field_type="real", min_value=0, max_value=100),
            DomainField(name="tier", field_type="enum", enum_values=["smb", "enterprise"]),
            DomainField(name="vp_ok", field_type="bool"),
        ],
        clauses=[
            AtomicClause(clause_id="C1", text="Margin under 60% is hard rejected.", start_char=0, end_char=34),
            AtomicClause(clause_id="C2", text="Enterprise >= 60% margin auto-approves.", start_char=35, end_char=74),
            AtomicClause(clause_id="C3", text="All other deals escalate to VP.", start_char=75, end_char=106),
        ],
        rules=[
            PolicyRule(
                rule_id="R1",
                name="Margin floor",
                source_clause_id="C1",
                priority=100,
                condition=Compare(field="margin", op="<", value=60),
                outcome="HARD_REJECT",
            ),
            PolicyRule(
                rule_id="R2",
                name="Enterprise auto",
                source_clause_id="C2",
                priority=50,
                condition=AllOf(
                    items=[
                        Compare(field="tier", op="==", value="enterprise"),
                        Compare(field="margin", op=">=", value=60),
                    ]
                ),
                outcome="AUTO_APPROVE",
            ),
            PolicyRule(
                rule_id="R3",
                name="Default escalate",
                source_clause_id="C3",
                priority=10,
                condition=Compare(field="arr", op=">=", value=0),
                outcome="VP_ESCALATE",
            ),
        ],
        invariants=[
            SafetyInvariant(
                invariant_id="INV1",
                name="Margin floor 60%",
                source_clause_id="C1",
                when=Compare(field="margin", op="<", value=60),
                forbidden_outcomes=["AUTO_APPROVE"],
            )
        ],
    )


def test_evaluate_decision_returns_z3_verified_proof_with_decimal_boundary_parity() -> None:
    ir = _certified_ir()
    # Exact boundary: 59.9999 < 60 -> HARD_REJECT
    res_low = evaluate_decision(
        ir, {"arr": 250000, "margin": 59.9999, "tier": "enterprise", "vp_ok": True}
    )
    assert res_low.status == "DECIDED"
    assert res_low.decision == "HARD_REJECT"
    assert res_low.winning_rule_id == "R1"
    assert res_low.source_clause_ids == ["C1"]
    assert res_low.z3_verified is True
    assert "INV1" in res_low.invariants_verified
    assert len(res_low.proof_hash) == 64

    # Exact boundary: 60.0 >= 60 -> AUTO_APPROVE
    res_ok = evaluate_decision(
        ir, {"arr": 250000, "margin": 60.0, "tier": "enterprise", "vp_ok": False}
    )
    assert res_ok.decision == "AUTO_APPROVE"
    assert res_ok.winning_rule_id == "R2"
    assert res_ok.z3_verified is True


def test_evaluate_decision_rejects_invalid_payloads_and_synthesizes_valid_fallbacks() -> None:
    ir = _certified_ir()
    with pytest.raises(PayloadValidationError):
        evaluate_decision(ir, {"arr": True, "margin": 70, "tier": "enterprise", "vp_ok": False})
    with pytest.raises(PayloadValidationError):
        evaluate_decision(ir, {"arr": "1000", "margin": 70, "tier": "enterprise", "vp_ok": False})
    with pytest.raises(PayloadValidationError):
        evaluate_decision(ir, {"arr": 1000, "margin": 150, "tier": "enterprise", "vp_ok": False})
    with pytest.raises(PayloadValidationError):
        evaluate_decision(ir, {"arr": 1000, "margin": 70, "tier": "unknown", "vp_ok": False})

    cases = synthesize_fallback_cases(ir)
    assert len(cases) == 2
    for c in cases:
        r = evaluate_decision(ir, c)
        assert r.status == "DECIDED"
        assert r.z3_verified is True
