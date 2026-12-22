# backend/tests/test_verifier.py
from axiomforge.engine.ir import (
    AllOf,
    AtomicClause,
    Compare,
    DomainField,
    PolicyIR,
    PolicyRule,
    SafetyInvariant,
)
from axiomforge.engine.verifier import verify_policy_ir


def _unsafe_policy() -> PolicyIR:
    return PolicyIR(
        policy_name="Deal Desk Unsafe",
        outcomes=["AUTO_APPROVE", "VP_ESCALATE", "HARD_REJECT"],
        fields=[
            DomainField(name="arr", field_type="int", min_value=0, max_value=1000000),
            DomainField(name="margin", field_type="real", min_value=0, max_value=100),
        ],
        clauses=[
            AtomicClause(clause_id="C1", text="Large deals auto approve", start_char=0, end_char=24),
            AtomicClause(clause_id="C2", text="Low margin hard rejects", start_char=25, end_char=48),
            AtomicClause(clause_id="C3", text="Shadowed lower priority rule", start_char=49, end_char=77),
        ],
        rules=[
            # Same priority 50 -> contradicts R2 when arr>=200000 and margin<55
            # Also breaches INV1 when arr>=200000 and margin in [55, 60)
            PolicyRule(
                rule_id="R1",
                name="Big ARR approve",
                source_clause_id="C1",
                priority=50,
                condition=Compare(field="arr", op=">=", value=200000),
                outcome="AUTO_APPROVE",
            ),
            PolicyRule(
                rule_id="R2",
                name="Very low margin reject",
                source_clause_id="C2",
                priority=50,
                condition=Compare(field="margin", op="<", value=55),
                outcome="HARD_REJECT",
            ),
            # Strictly shadowed by R1 (priority 10 < 50 and subset of arr>=200000)
            PolicyRule(
                rule_id="R3",
                name="Dead enterprise escalate",
                source_clause_id="C3",
                priority=10,
                condition=Compare(field="arr", op=">=", value=500000),
                outcome="VP_ESCALATE",
            ),
        ],
        invariants=[
            SafetyInvariant(
                invariant_id="INV1",
                name="Margin floor 60%",
                description="No deal under 60% margin may auto-approve",
                source_clause_id="C2",
                when=Compare(field="margin", op="<", value=60),
                forbidden_outcomes=["AUTO_APPROVE"],
            )
        ],
    )


def test_verifier_proves_all_four_defect_classes() -> None:
    report = verify_policy_ir(_unsafe_policy())
    assert report.status == "UNSAFE"
    assert report.is_certified_safe is False
    assert len(report.contradictions) == 1
    assert set(report.contradictions[0].unsat_core_rule_ids) == {"R1", "R2"}
    assert set(report.contradictions[0].unsat_core_clause_ids) == {"C1", "C2"}
    assert report.contradictions[0].counterexample["arr"] >= 200000
    assert report.contradictions[0].counterexample["margin"] < 55

    # Coverage gap exists when arr < 200000 and margin >= 55
    assert len(report.coverage_gaps) >= 1
    gap = report.coverage_gaps[0].counterexample
    assert gap["arr"] < 200000 and gap["margin"] >= 55

    # R3 is shadowed by higher-priority R1
    assert len(report.shadowed_rules) == 1
    assert report.shadowed_rules[0].rule_id == "R3"
    assert report.shadowed_rules[0].reason == "masked_by_higher_priority"
    assert "R1" in report.shadowed_rules[0].masked_by_rule_ids

    # INV1 breached by R1
    assert len(report.invariant_breaches) == 1
    assert report.invariant_breaches[0].invariant_id == "INV1"
    assert report.invariant_breaches[0].rule_id == "R1"
    assert report.invariant_breaches[0].counterexample["margin"] < 60


def test_verifier_certifies_safe_only_when_all_four_defect_counts_are_zero() -> None:
    safe_ir = PolicyIR(
        policy_name="Deal Desk Safe",
        outcomes=["AUTO_APPROVE", "VP_ESCALATE", "HARD_REJECT"],
        fields=[
            DomainField(name="arr", field_type="int", min_value=0, max_value=1000000),
            DomainField(name="margin", field_type="real", min_value=0, max_value=100),
        ],
        clauses=[
            AtomicClause(clause_id="C1", text="Margin < 60 rejects", start_char=0, end_char=19),
            AtomicClause(clause_id="C2", text="Big healthy deals approve", start_char=20, end_char=45),
            AtomicClause(clause_id="C3", text="Default escalate", start_char=46, end_char=62),
        ],
        rules=[
            PolicyRule(
                rule_id="R1",
                name="Margin floor reject",
                source_clause_id="C1",
                priority=100,
                condition=Compare(field="margin", op="<", value=60),
                outcome="HARD_REJECT",
            ),
            PolicyRule(
                rule_id="R2",
                name="Healthy enterprise approve",
                source_clause_id="C2",
                priority=50,
                condition=AllOf(
                    items=[
                        Compare(field="arr", op=">=", value=200000),
                        Compare(field="margin", op=">=", value=60),
                    ]
                ),
                outcome="AUTO_APPROVE",
            ),
            PolicyRule(
                rule_id="R3",
                name="Standard escalate",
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
    report = verify_policy_ir(safe_ir)
    assert report.contradictions == []
    assert report.coverage_gaps == []
    assert report.shadowed_rules == []
    assert report.invariant_breaches == []
    assert report.is_certified_safe is True
    assert report.status == "CERTIFIED_SAFE"
    assert report.solver_latency_ms >= 0
