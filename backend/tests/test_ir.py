# backend/tests/test_ir.py
from decimal import Decimal
import pytest
from pydantic import ValidationError

from axiomforge.engine.ir import (
    AllOf,
    AnyOf,
    AtomicClause,
    Compare,
    CompilerDiagnostic,
    DomainField,
    InSet,
    Not,
    PolicyIR,
    PolicyRule,
    SafetyInvariant,
    decimal_to_fixed_str,
    ir_sha256,
    parse_exact_decimal,
)


def test_exact_decimal_helpers_reject_bool_and_non_finite() -> None:
    assert parse_exact_decimal(59.99) == Decimal("59.99")
    assert parse_exact_decimal("0.0000001") == Decimal("0.0000001")
    assert decimal_to_fixed_str(Decimal("0.0000001")) == "0.0000001"
    assert decimal_to_fixed_str(Decimal("60.000")) == "60"
    assert decimal_to_fixed_str(Decimal("-0.0")) == "0"
    assert decimal_to_fixed_str(Decimal("100")) == "100"

    for bad in (True, False, float("nan"), float("inf"), float("-inf"), "NaN", "abc"):
        with pytest.raises(ValueError):
            parse_exact_decimal(bad)


def test_policy_ir_roundtrip_and_deterministic_hash() -> None:
    ir = PolicyIR(
        policy_name="Deal Desk Test",
        outcomes=["AUTO_APPROVE", "HARD_REJECT"],
        fields=[
            DomainField(
                name="gross_margin_pct",
                field_type="real",
                description="Gross margin percentage",
                min_value=0,
                max_value=100,
            ),
            DomainField(
                name="customer_tier",
                field_type="enum",
                description="Customer segment",
                enum_values=["smb", "enterprise"],
            ),
            DomainField(
                name="vp_approved",
                field_type="bool",
                description="VP sign-off",
            ),
        ],
        clauses=[
            AtomicClause(
                clause_id="C1",
                text="Enterprise deals with margin >= 60.5% auto-approve.",
                start_char=0,
                end_char=52,
                category="rule",
            )
        ],
        rules=[
            PolicyRule(
                rule_id="R1",
                name="Enterprise auto approve",
                source_clause_id="C1",
                priority=10,
                condition=AllOf(
                    items=[
                        Compare(field="gross_margin_pct", op=">=", value=60.5),
                        AnyOf(
                            items=[
                                InSet(field="customer_tier", values=["enterprise"]),
                                Not(item=Compare(field="vp_approved", op="==", value=False)),
                            ]
                        ),
                    ]
                ),
                outcome="AUTO_APPROVE",
                rationale="Standard enterprise margin rule",
            )
        ],
        invariants=[
            SafetyInvariant(
                invariant_id="INV1",
                name="Margin floor",
                description="Never auto-approve below 60% margin",
                source_clause_id="C1",
                when=Compare(field="gross_margin_pct", op="<", value=60),
                forbidden_outcomes=["AUTO_APPROVE"],
            )
        ],
    )

    assert isinstance(ir.rules[0].condition.items[0].value, Decimal)
    assert ir.rules[0].condition.items[0].value == Decimal("60.5")
    dumped = ir.model_dump(mode="json")
    reloaded = PolicyIR.model_validate(dumped)
    assert ir_sha256(ir) == ir_sha256(reloaded)
    assert len(ir_sha256(ir)) == 64

    diag = CompilerDiagnostic(
        code="UNKNOWN_FIELD",
        path="rules[0].condition.field",
        message="Field missing",
        suggestion="Use gross_margin_pct",
    )
    assert diag.code == "UNKNOWN_FIELD"


def test_domain_field_bounds_and_enum_validation() -> None:
    with pytest.raises(ValidationError):
        DomainField(
            name="bad_range",
            field_type="int",
            description="Inverted bounds",
            min_value=10,
            max_value=5,
        )
    with pytest.raises(ValidationError):
        DomainField(
            name="bad_enum",
            field_type="enum",
            description="Too few options",
            enum_values=["only_one"],
        )
