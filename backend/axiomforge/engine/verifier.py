# backend/axiomforge/engine/verifier.py
from __future__ import annotations

import time
from typing import Any, Literal

import z3
from pydantic import BaseModel, ConfigDict, Field

from axiomforge.engine.ir import PolicyIR, decimal_to_fixed_str, parse_exact_decimal
from axiomforge.engine.z3_compiler import (
    CompiledPolicy,
    compile_policy_to_z3,
    extract_model_payload,
)


class ContradictionDefect(BaseModel):
    model_config = ConfigDict(extra="forbid")

    defect_id: str
    rule_ids: list[str]
    outcomes: list[str]
    priority: int
    unsat_core_rule_ids: list[str]
    unsat_core_clause_ids: list[str]
    counterexample: dict[str, Any]
    summary: str


class CoverageGapDefect(BaseModel):
    model_config = ConfigDict(extra="forbid")

    defect_id: str
    counterexample: dict[str, Any]
    summary: str


class ShadowedRuleDefect(BaseModel):
    model_config = ConfigDict(extra="forbid")

    defect_id: str
    rule_id: str
    clause_id: str
    reason: Literal["unsatisfiable_condition", "masked_by_higher_priority"]
    masked_by_rule_ids: list[str] = Field(default_factory=list)
    summary: str


class InvariantBreachDefect(BaseModel):
    model_config = ConfigDict(extra="forbid")

    defect_id: str
    invariant_id: str
    invariant_name: str
    rule_id: str
    clause_id: str
    outcome: str
    counterexample: dict[str, Any]
    summary: str


class VerificationReport(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal["CERTIFIED_SAFE", "UNSAFE"]
    is_certified_safe: bool
    contradictions: list[ContradictionDefect] = Field(default_factory=list)
    coverage_gaps: list[CoverageGapDefect] = Field(default_factory=list)
    shadowed_rules: list[ShadowedRuleDefect] = Field(default_factory=list)
    invariant_breaches: list[InvariantBreachDefect] = Field(default_factory=list)
    total_defects: int
    solver_version: str
    solver_latency_ms: float


def _point_assertions(payload: dict[str, Any], compiled: CompiledPolicy) -> list[z3.BoolRef]:
    assertions: list[z3.BoolRef] = []
    for field in compiled.ir.fields:
        sym = compiled.symbols[field.name]
        val = payload[field.name]
        if field.field_type == "int":
            assertions.append(sym == z3.IntVal(int(val)))
        elif field.field_type == "real":
            assertions.append(sym == z3.RealVal(decimal_to_fixed_str(parse_exact_decimal(val))))
        elif field.field_type == "bool":
            assertions.append(sym == z3.BoolVal(bool(val)))
        elif field.field_type == "enum":
            assertions.append(sym == z3.IntVal(compiled.enum_to_int[field.name][str(val)]))
    return assertions


def _prove_contradictions(
    compiled: CompiledPolicy,
    timeout_ms: int,
) -> list[ContradictionDefect]:
    ir = compiled.ir
    rule_by_id = {r.rule_id: r for r in ir.rules}
    outcome_to_int = {o: idx for idx, o in enumerate(ir.outcomes)}
    defects: list[ContradictionDefect] = []

    for i in range(len(ir.rules)):
        r_i = ir.rules[i]
        for j in range(i + 1, len(ir.rules)):
            r_j = ir.rules[j]
            if r_i.priority != r_j.priority or r_i.outcome == r_j.outcome:
                continue
            higher_neg = [
                z3.Not(compiled.rule_exprs[r.rule_id])
                for r in ir.rules
                if r.priority > r_i.priority
            ]
            constraint = z3.And(
                *compiled.domain_constraints,
                compiled.rule_exprs[r_i.rule_id],
                compiled.rule_exprs[r_j.rule_id],
                *higher_neg,
            )
            solver = z3.Solver()
            solver.set("timeout", timeout_ms)
            solver.add(constraint)
            check_res = solver.check()
            if check_res == z3.unknown:
                raise RuntimeError(
                    f"Z3 contradiction check timed out/unknown for ({r_i.rule_id}, {r_j.rule_id}); cannot certify."
                )
            if check_res != z3.sat:
                continue

            witness = extract_model_payload(solver.model(), compiled, constraint)

            core_solver = z3.Solver()
            core_solver.set("timeout", timeout_ms)
            core_solver.set("unsat_core", True)
            decision_sym = z3.Int("__axiomforge_decision")
            core_solver.add(*_point_assertions(witness, compiled))
            for r in ir.rules:
                if r.priority == r_i.priority:
                    core_solver.assert_and_track(
                        z3.Implies(
                            compiled.rule_exprs[r.rule_id],
                            decision_sym == z3.IntVal(outcome_to_int[r.outcome]),
                        ),
                        f"rule:{r.rule_id}",
                    )
            if core_solver.check() == z3.unsat:
                core_rule_ids = sorted(
                    str(lbl).removeprefix("rule:") for lbl in core_solver.unsat_core()
                )
            else:
                core_rule_ids = [r_i.rule_id, r_j.rule_id]

            core_clause_ids: list[str] = []
            for rid in core_rule_ids:
                cid = rule_by_id[rid].source_clause_id
                if cid not in core_clause_ids:
                    core_clause_ids.append(cid)

            idx_num = len(defects) + 1
            defects.append(
                ContradictionDefect(
                    defect_id=f"CONTRA-{idx_num}",
                    rule_ids=[r_i.rule_id, r_j.rule_id],
                    outcomes=[r_i.outcome, r_j.outcome],
                    priority=r_i.priority,
                    unsat_core_rule_ids=core_rule_ids,
                    unsat_core_clause_ids=core_clause_ids,
                    counterexample=witness,
                    summary=(
                        f"Rules {r_i.rule_id} ({r_i.outcome}) and {r_j.rule_id} ({r_j.outcome}) "
                        f"collide at priority {r_i.priority}."
                    ),
                )
            )
    return defects


def _prove_coverage_gaps(
    compiled: CompiledPolicy,
    timeout_ms: int,
    max_witnesses: int,
) -> list[CoverageGapDefect]:
    ir = compiled.ir
    any_rule_fires = z3.Or(*[compiled.rule_exprs[r.rule_id] for r in ir.rules])
    base_gap = z3.And(*compiled.domain_constraints, z3.Not(any_rule_fires))

    solver = z3.Solver()
    solver.set("timeout", timeout_ms)
    solver.add(base_gap)

    defects: list[CoverageGapDefect] = []
    for idx in range(1, max_witnesses + 1):
        gap_res = solver.check()
        if gap_res == z3.unknown:
            raise RuntimeError("Z3 coverage-gap check timed out/unknown; cannot certify.")
        if gap_res != z3.sat:
            break
        witness = extract_model_payload(solver.model(), compiled, base_gap)
        defects.append(
            CoverageGapDefect(
                defect_id=f"GAP-{idx}",
                counterexample=witness,
                summary=f"Input satisfies domain bounds but matches zero policy rules (witness #{idx}).",
            )
        )
        diff_terms = [z3.Not(eq) for eq in _point_assertions(witness, compiled)]
        solver.add(z3.Or(*diff_terms))
    return defects


def _prove_shadowed_rules(
    compiled: CompiledPolicy,
    timeout_ms: int,
) -> list[ShadowedRuleDefect]:
    ir = compiled.ir
    defects: list[ShadowedRuleDefect] = []

    for rule in ir.rules:
        s_self = z3.Solver()
        s_self.set("timeout", timeout_ms)
        s_self.add(*compiled.domain_constraints, compiled.rule_exprs[rule.rule_id])
        self_res = s_self.check()
        if self_res == z3.unknown:
            raise RuntimeError(f"Z3 satisfiability check timed out/unknown for {rule.rule_id}; cannot certify.")
        if self_res == z3.unsat:
            idx = len(defects) + 1
            defects.append(
                ShadowedRuleDefect(
                    defect_id=f"SHADOW-{idx}",
                    rule_id=rule.rule_id,
                    clause_id=rule.source_clause_id,
                    reason="unsatisfiable_condition",
                    masked_by_rule_ids=[],
                    summary=f"Rule {rule.rule_id} has an unsatisfiable condition within domain bounds.",
                )
            )
            continue

        higher_rules = [r for r in ir.rules if r.priority > rule.priority]
        if not higher_rules:
            continue
        s_mask = z3.Solver()
        s_mask.set("timeout", timeout_ms)
        s_mask.set("unsat_core", True)
        s_mask.add(*compiled.domain_constraints, compiled.rule_exprs[rule.rule_id])
        for hr in higher_rules:
            s_mask.assert_and_track(
                z3.Not(compiled.rule_exprs[hr.rule_id]),
                f"mask:{hr.rule_id}",
            )
        mask_res = s_mask.check()
        if mask_res == z3.unknown:
            raise RuntimeError(f"Z3 shadowed-rule check timed out/unknown for {rule.rule_id}; cannot certify.")
        if mask_res == z3.unsat:
            masked_by = sorted(
                str(lbl).removeprefix("mask:") for lbl in s_mask.unsat_core()
            )
            idx = len(defects) + 1
            defects.append(
                ShadowedRuleDefect(
                    defect_id=f"SHADOW-{idx}",
                    rule_id=rule.rule_id,
                    clause_id=rule.source_clause_id,
                    reason="masked_by_higher_priority",
                    masked_by_rule_ids=masked_by,
                    summary=(
                        f"Rule {rule.rule_id} can never win because higher-priority rule(s) "
                        f"{', '.join(masked_by)} always fire first."
                    ),
                )
            )
    return defects


def _prove_invariant_breaches(
    compiled: CompiledPolicy,
    timeout_ms: int,
) -> list[InvariantBreachDefect]:
    ir = compiled.ir
    defects: list[InvariantBreachDefect] = []

    for inv in ir.invariants:
        forbidden = set(inv.forbidden_outcomes)
        inv_expr = compiled.invariant_exprs[inv.invariant_id]
        for rule in ir.rules:
            if rule.outcome not in forbidden:
                continue
            higher_neg = [
                z3.Not(compiled.rule_exprs[hr.rule_id])
                for hr in ir.rules
                if hr.priority > rule.priority
            ]
            breach_expr = z3.And(
                *compiled.domain_constraints,
                compiled.rule_exprs[rule.rule_id],
                *higher_neg,
                inv_expr,
            )
            solver = z3.Solver()
            solver.set("timeout", timeout_ms)
            solver.add(breach_expr)
            breach_res = solver.check()
            if breach_res == z3.unknown:
                raise RuntimeError(
                    f"Z3 invariant check timed out/unknown for ({inv.invariant_id}, {rule.rule_id}); cannot certify."
                )
            if breach_res == z3.sat:
                witness = extract_model_payload(solver.model(), compiled, breach_expr)
                idx = len(defects) + 1
                defects.append(
                    InvariantBreachDefect(
                        defect_id=f"INVBREACH-{idx}",
                        invariant_id=inv.invariant_id,
                        invariant_name=inv.name,
                        rule_id=rule.rule_id,
                        clause_id=rule.source_clause_id,
                        outcome=rule.outcome,
                        counterexample=witness,
                        summary=(
                            f"Rule {rule.rule_id} can return forbidden outcome {rule.outcome} "
                            f"while invariant {inv.invariant_id} ({inv.name}) holds."
                        ),
                    )
                )
    return defects


def verify_policy_ir(
    ir: PolicyIR,
    timeout_ms: int = 5000,
    max_gap_witnesses: int = 3,
) -> VerificationReport:
    """Run all four Z3 mathematical proofs over a PolicyIR and return a VerificationReport."""
    t0 = time.perf_counter_ns()
    compiled = compile_policy_to_z3(ir)

    contradictions = _prove_contradictions(compiled, timeout_ms)
    coverage_gaps = _prove_coverage_gaps(compiled, timeout_ms, max_gap_witnesses)
    shadowed_rules = _prove_shadowed_rules(compiled, timeout_ms)
    invariant_breaches = _prove_invariant_breaches(compiled, timeout_ms)

    total = (
        len(contradictions)
        + len(coverage_gaps)
        + len(shadowed_rules)
        + len(invariant_breaches)
    )
    is_safe = total == 0
    elapsed_ms = round((time.perf_counter_ns() - t0) / 1_000_000, 3)

    return VerificationReport(
        status="CERTIFIED_SAFE" if is_safe else "UNSAFE",
        is_certified_safe=is_safe,
        contradictions=contradictions,
        coverage_gaps=coverage_gaps,
        shadowed_rules=shadowed_rules,
        invariant_breaches=invariant_breaches,
        total_defects=total,
        solver_version=z3.get_version_string(),
        solver_latency_ms=elapsed_ms,
    )
