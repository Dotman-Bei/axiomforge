# backend/tests/test_z3_compiler.py
from decimal import Decimal
import z3

from axiomforge.engine.ir import (
    AllOf,
    AtomicClause,
    Compare,
    DomainField,
    InSet,
    PolicyIR,
    PolicyRule,
)
from axiomforge.engine.z3_compiler import (
    compile_policy_to_z3,
    encode_expr,
    extract_model_payload,
)


def test_z3_real_precision_matches_decimal_boundaries() -> None:
    ir = PolicyIR(
        policy_name="Precision Test",
        outcomes=["APPROVE", "REJECT"],
        fields=[
            DomainField(name="rate", field_type="real", min_value=0, max_value=1),
            DomainField(name="tier", field_type="enum", enum_values=["a", "b"]),
        ],
        clauses=[AtomicClause(clause_id="C1", text="Precision clause", start_char=0, end_char=16)],
        rules=[
            PolicyRule(
                rule_id="R1",
                name="Exact 0.3",
                source_clause_id="C1",
                priority=10,
                condition=AllOf(
                    items=[
                        Compare(field="rate", op="==", value=Decimal("0.3")),
                        InSet(field="tier", values=["b"]),
                    ]
                ),
                outcome="APPROVE",
            )
        ],
    )
    compiled = compile_policy_to_z3(ir)
    solver = z3.Solver()
    constraint = z3.And(*compiled.domain_constraints, compiled.rule_exprs["R1"])
    solver.add(constraint)
    assert solver.check() == z3.sat
    payload = extract_model_payload(solver.model(), compiled, constraint)
    assert Decimal(str(payload["rate"])) == Decimal("0.3")
    assert payload["tier"] == "b"

    # Verify exact open interval around repeating rational 1/3 yields a satisfying finite decimal witness
    tight = z3.And(
        *compiled.domain_constraints,
        compiled.symbols["rate"] > z3.RealVal("0.3333"),
        compiled.symbols["rate"] < z3.RealVal("0.3334"),
    )
    s2 = z3.Solver()
    s2.add(tight)
    assert s2.check() == z3.sat
    p2 = extract_model_payload(s2.model(), compiled, tight)
    val = Decimal(str(p2["rate"]))
    assert Decimal("0.3333") < val < Decimal("0.3334")


def test_encode_expr_handles_not_and_scientific_notation_small_decimal() -> None:
    ir = PolicyIR(
        policy_name="Tiny Decimal",
        outcomes=["OK"],
        fields=[DomainField(name="eps", field_type="real", min_value=0, max_value=1)],
        clauses=[AtomicClause(clause_id="C1", text="Small eps", start_char=0, end_char=9)],
        rules=[
            PolicyRule(
                rule_id="R1",
                name="Tiny",
                source_clause_id="C1",
                priority=1,
                condition=Compare(field="eps", op="==", value=Decimal("0.0000001")),
                outcome="OK",
            )
        ],
    )
    compiled = compile_policy_to_z3(ir)
    expr = encode_expr(ir.rules[0].condition, compiled)
    s = z3.Solver()
    s.add(*compiled.domain_constraints, expr)
    assert s.check() == z3.sat
    p = extract_model_payload(s.model(), compiled, expr)
    assert Decimal(str(p["eps"])) == Decimal("0.0000001")
