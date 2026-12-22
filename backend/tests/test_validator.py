# backend/tests/test_validator.py
from axiomforge.engine.ir import (
    AllOf,
    AtomicClause,
    Compare,
    DomainField,
    InSet,
    PolicyIR,
    PolicyRule,
    SafetyInvariant,
)
from axiomforge.engine.validator import validate_policy_ir


def _base_ir() -> PolicyIR:
    return PolicyIR(
        policy_name="Validation Fixture",
        outcomes=["APPROVE", "REJECT"],
        fields=[
            DomainField(name="arr", field_type="int", min_value=0, max_value=1000000),
            DomainField(name="margin", field_type="real", min_value=0, max_value=100),
            DomainField(name="tier", field_type="enum", enum_values=["smb", "enterprise"]),
            DomainField(name="vp_ok", field_type="bool"),
        ],
        clauses=[AtomicClause(clause_id="C1", text="Sample clause", start_char=0, end_char=13)],
        rules=[
            PolicyRule(
                rule_id="R1",
                name="Valid rule",
                source_clause_id="C1",
                priority=10,
                condition=AllOf(
                    items=[
                        Compare(field="arr", op=">=", value=10000),
                        Compare(field="margin", op=">=", value=60.5),
                        InSet(field="tier", values=["enterprise"]),
                        Compare(field="vp_ok", op="==", value=True),
                    ]
                ),
                outcome="APPROVE",
            )
        ],
        invariants=[
            SafetyInvariant(
                invariant_id="INV1",
                name="Floor",
                source_clause_id="C1",
                when=Compare(field="margin", op="<", value=50),
                forbidden_outcomes=["APPROVE"],
            )
        ],
    )


def test_valid_ir_produces_zero_diagnostics() -> None:
    assert validate_policy_ir(_base_ir()) == []


def test_validator_catches_unknown_field_bounds_types_inset_and_outcomes() -> None:
    ir = _base_ir()
    ir.rules.append(
        PolicyRule(
            rule_id="R2",
            name="Broken rule",
            source_clause_id="C999",
            priority=10,
            condition=AllOf(
                items=[
                    Compare(field="ghost_field", op="==", value=1),
                    Compare(field="arr", op=">", value=2000000),
                    Compare(field="tier", op="<", value="smb"),
                    InSet(field="margin", values=[50, 60]),
                    InSet(field="vp_ok", values=[True]),
                    Compare(field="arr", op="==", value=10.5),
                    Compare(field="arr", op="==", value="100"),
                    Compare(field="vp_ok", op="==", value="yes"),
                ]
            ),
            outcome="UNKNOWN_OUTCOME",
        )
    )
    diags = validate_policy_ir(ir)
    codes = {d.code for d in diags}
    assert "UNKNOWN_CLAUSE" in codes
    assert "UNKNOWN_OUTCOME" in codes
    assert "UNKNOWN_FIELD" in codes
    assert "OUT_OF_BOUNDS" in codes
    assert "INVALID_OPERATOR" in codes
    assert "INSET_UNSUPPORTED_TYPE" in codes
    assert "TYPE_MISMATCH" in codes
