# backend/axiomforge/engine/evaluator.py
from __future__ import annotations

import hashlib
import json
import time
from decimal import Decimal
from typing import Any, Literal

import z3
from pydantic import BaseModel, ConfigDict, Field

from axiomforge.engine.ir import (
    AllOf,
    AnyOf,
    AtomicClause,
    Compare,
    DomainField,
    Expr,
    InSet,
    Not,
    PolicyIR,
    decimal_to_fixed_str,
    ir_sha256,
    parse_exact_decimal,
)
from axiomforge.engine.z3_compiler import CompiledPolicy, compile_policy_to_z3


class PayloadValidationError(ValueError):
    def __init__(self, errors: list[str]) -> None:
        self.errors = errors
        super().__init__("; ".join(errors))


class DecisionResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    decision: str
    status: Literal["DECIDED", "UNDECIDABLE_GAP", "CONFLICT"]
    winning_rule_id: str | None = None
    matched_rule_ids: list[str] = Field(default_factory=list)
    source_clause_ids: list[str] = Field(default_factory=list)
    source_clauses: list[AtomicClause] = Field(default_factory=list)
    invariants_verified: list[str] = Field(default_factory=list)
    z3_verified: bool
    proof_hash: str
    latency_ms: float


def _normalize_and_validate_payload(
    ir: PolicyIR,
    payload: dict[str, Any],
) -> dict[str, int | Decimal | bool | str]:
    if not isinstance(payload, dict):
        raise PayloadValidationError(["Payload must be a JSON object"])
    errors: list[str] = []
    normalized: dict[str, int | Decimal | bool | str] = {}

    for field in ir.fields:
        if field.name not in payload:
            errors.append(f"Missing required field {field.name!r}")
            continue
        raw = payload[field.name]
        if field.field_type == "bool":
            if not isinstance(raw, bool):
                errors.append(f"Field {field.name!r} must be a boolean")
            else:
                normalized[field.name] = raw
        elif field.field_type == "enum":
            allowed = field.enum_values or []
            if not isinstance(raw, str) or raw not in allowed:
                errors.append(f"Field {field.name!r} must be one of {allowed}")
            else:
                normalized[field.name] = raw
        elif field.field_type == "int":
            if isinstance(raw, (bool, str)):
                errors.append(f"Field {field.name!r} must be an integer, not {type(raw).__name__}")
                continue
            try:
                dec = parse_exact_decimal(raw)
            except ValueError:
                errors.append(f"Field {field.name!r} must be a finite integer")
                continue
            if dec != dec.to_integral_value():
                errors.append(f"Field {field.name!r} must be an exact integer")
                continue
            val_int = int(dec)
            min_int = int(parse_exact_decimal(field.min_value))
            max_int = int(parse_exact_decimal(field.max_value))
            if val_int < min_int or val_int > max_int:
                errors.append(
                    f"Field {field.name!r}={val_int} out of bounds [{field.min_value}, {field.max_value}]"
                )
            else:
                normalized[field.name] = val_int
        elif field.field_type == "real":
            if isinstance(raw, bool):
                errors.append(f"Field {field.name!r} must be a number, not boolean")
                continue
            try:
                dec = parse_exact_decimal(raw)
            except ValueError:
                errors.append(f"Field {field.name!r} must be a finite decimal number")
                continue
            min_d = parse_exact_decimal(field.min_value)
            max_d = parse_exact_decimal(field.max_value)
            if dec < min_d or dec > max_d:
                errors.append(
                    f"Field {field.name!r}={dec} out of bounds [{min_d}, {max_d}]"
                )
            else:
                normalized[field.name] = dec

    if errors:
        raise PayloadValidationError(errors)
    return normalized


def _eval_expr(
    expr: Expr,
    values: dict[str, int | Decimal | bool | str],
    field_map: dict[str, DomainField],
) -> bool:
    if isinstance(expr, AllOf):
        return all(_eval_expr(item, values, field_map) for item in expr.items)
    if isinstance(expr, AnyOf):
        return any(_eval_expr(item, values, field_map) for item in expr.items)
    if isinstance(expr, Not):
        return not _eval_expr(expr.item, values, field_map)
    if isinstance(expr, Compare):
        field = field_map[expr.field]
        lhs = values[expr.field]
        rhs: Any = expr.value
        if field.field_type == "real":
            rhs = parse_exact_decimal(rhs)
        elif field.field_type == "int":
            rhs = int(parse_exact_decimal(rhs))
        if expr.op == "==":
            return lhs == rhs
        if expr.op == "!=":
            return lhs != rhs
        if expr.op == "<":
            return lhs < rhs
        if expr.op == "<=":
            return lhs <= rhs
        if expr.op == ">":
            return lhs > rhs
        if expr.op == ">=":
            return lhs >= rhs
        raise ValueError(f"Unsupported operator: {expr.op}")
    if isinstance(expr, InSet):
        field = field_map[expr.field]
        lhs = values[expr.field]
        if field.field_type == "int":
            return lhs in {int(parse_exact_decimal(v)) for v in expr.values}
        return lhs in set(expr.values)
    raise ValueError(f"Unsupported expr: {type(expr).__name__}")


def _z3_verify_point_decision(
    compiled: CompiledPolicy,
    values: dict[str, int | Decimal | bool | str],
    winning_rule_id: str,
    winning_priority: int,
    decision: str,
) -> tuple[bool, list[str]]:
    point_eqs: list[z3.BoolRef] = []
    for field in compiled.ir.fields:
        sym = compiled.symbols[field.name]
        val = values[field.name]
        if field.field_type == "int":
            point_eqs.append(sym == z3.IntVal(int(val)))
        elif field.field_type == "real":
            if not isinstance(val, Decimal):
                raise ValueError(f"Expected Decimal for real field {field.name!r}")
            point_eqs.append(sym == z3.RealVal(decimal_to_fixed_str(val)))
        elif field.field_type == "bool":
            point_eqs.append(sym == z3.BoolVal(bool(val)))
        elif field.field_type == "enum":
            point_eqs.append(sym == z3.IntVal(compiled.enum_to_int[field.name][str(val)]))

    solver = z3.Solver()
    solver.set("timeout", 2000)
    solver.add(*point_eqs)
    solver.add(compiled.rule_exprs[winning_rule_id])
    for rule in compiled.ir.rules:
        if rule.priority > winning_priority:
            solver.add(z3.Not(compiled.rule_exprs[rule.rule_id]))
    invariants_verified: list[str] = []
    for inv in compiled.ir.invariants:
        if decision in inv.forbidden_outcomes:
            solver.add(z3.Not(compiled.invariant_exprs[inv.invariant_id]))
        invariants_verified.append(inv.invariant_id)

    z3_ok = solver.check() == z3.sat
    return z3_ok, (invariants_verified if z3_ok else [])


def _canonical_payload_json(values: dict[str, int | Decimal | bool | str]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for k, v in values.items():
        if isinstance(v, Decimal):
            out[k] = decimal_to_fixed_str(v)
        else:
            out[k] = v
    return out


def _compute_proof_hash(
    *,
    ir: PolicyIR,
    values: dict[str, int | Decimal | bool | str],
    decision: str,
    winning_rule_id: str | None,
    matched_rule_ids: list[str],
    invariants_verified: list[str],
) -> str:
    proof_input = {
        "ir_sha256": ir_sha256(ir),
        "payload": _canonical_payload_json(values),
        "decision": decision,
        "winning_rule_id": winning_rule_id,
        "matched_rule_ids": matched_rule_ids,
        "invariants_verified": invariants_verified,
    }
    return hashlib.sha256(
        json.dumps(proof_input, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()


def evaluate_decision(ir: PolicyIR, payload: dict[str, Any]) -> DecisionResult:
    """Deterministically evaluate a structured payload and produce a Z3-verified derivation proof."""
    t0 = time.perf_counter_ns()
    values = _normalize_and_validate_payload(ir, payload)
    field_map = {f.name: f for f in ir.fields}
    clause_map = {c.clause_id: c for c in ir.clauses}

    matched = [r for r in ir.rules if _eval_expr(r.condition, values, field_map)]
    if not matched:
        proof_hash = _compute_proof_hash(
            ir=ir,
            values=values,
            decision="NO_MATCH_COVERAGE_GAP",
            winning_rule_id=None,
            matched_rule_ids=[],
            invariants_verified=[],
        )
        elapsed_ms = round((time.perf_counter_ns() - t0) / 1_000_000, 3)
        return DecisionResult(
            decision="NO_MATCH_COVERAGE_GAP",
            status="UNDECIDABLE_GAP",
            winning_rule_id=None,
            matched_rule_ids=[],
            source_clause_ids=[],
            source_clauses=[],
            invariants_verified=[],
            z3_verified=False,
            proof_hash=proof_hash,
            latency_ms=elapsed_ms,
        )

    max_priority = max(r.priority for r in matched)
    top_rules = sorted(
        [r for r in matched if r.priority == max_priority],
        key=lambda r: r.rule_id,
    )
    distinct_outcomes = sorted({r.outcome for r in top_rules})

    if len(distinct_outcomes) > 1:
        clause_ids = list(dict.fromkeys(r.source_clause_id for r in top_rules))
        matched_ids = [r.rule_id for r in top_rules]
        proof_hash = _compute_proof_hash(
            ir=ir,
            values=values,
            decision="CONFLICT_AMBIGUOUS",
            winning_rule_id=None,
            matched_rule_ids=matched_ids,
            invariants_verified=[],
        )
        elapsed_ms = round((time.perf_counter_ns() - t0) / 1_000_000, 3)
        return DecisionResult(
            decision="CONFLICT_AMBIGUOUS",
            status="CONFLICT",
            winning_rule_id=None,
            matched_rule_ids=matched_ids,
            source_clause_ids=clause_ids,
            source_clauses=[clause_map[cid] for cid in clause_ids if cid in clause_map],
            invariants_verified=[],
            z3_verified=False,
            proof_hash=proof_hash,
            latency_ms=elapsed_ms,
        )

    winner = top_rules[0]
    compiled = compile_policy_to_z3(ir)
    z3_ok, inv_verified = _z3_verify_point_decision(
        compiled=compiled,
        values=values,
        winning_rule_id=winner.rule_id,
        winning_priority=winner.priority,
        decision=winner.outcome,
    )
    clause_ids = list(dict.fromkeys(r.source_clause_id for r in top_rules))
    matched_ids = [r.rule_id for r in top_rules]
    proof_hash = _compute_proof_hash(
        ir=ir,
        values=values,
        decision=winner.outcome,
        winning_rule_id=winner.rule_id,
        matched_rule_ids=matched_ids,
        invariants_verified=inv_verified,
    )
    elapsed_ms = round((time.perf_counter_ns() - t0) / 1_000_000, 3)

    return DecisionResult(
        decision=winner.outcome,
        status="DECIDED",
        winning_rule_id=winner.rule_id,
        matched_rule_ids=matched_ids,
        source_clause_ids=clause_ids,
        source_clauses=[clause_map[cid] for cid in clause_ids if cid in clause_map],
        invariants_verified=inv_verified,
        z3_verified=z3_ok,
        proof_hash=proof_hash,
        latency_ms=elapsed_ms,
    )


def synthesize_fallback_cases(ir: PolicyIR) -> list[dict[str, Any]]:
    """Deterministically synthesize 2 domain-valid boundary/midpoint payloads from ir.fields."""
    low_case: dict[str, Any] = {}
    mid_case: dict[str, Any] = {}
    for field in ir.fields:
        if field.field_type == "int":
            lo = int(parse_exact_decimal(field.min_value))
            hi = int(parse_exact_decimal(field.max_value))
            low_case[field.name] = lo
            mid_case[field.name] = (lo + hi) // 2
        elif field.field_type == "real":
            lo_d = parse_exact_decimal(field.min_value)
            hi_d = parse_exact_decimal(field.max_value)
            mid_d = (lo_d + hi_d) / Decimal("2")
            low_case[field.name] = int(lo_d) if lo_d == lo_d.to_integral_value() else float(lo_d)
            mid_case[field.name] = int(mid_d) if mid_d == mid_d.to_integral_value() else float(mid_d)
        elif field.field_type == "bool":
            low_case[field.name] = False
            mid_case[field.name] = True
        elif field.field_type == "enum":
            vals = field.enum_values or []
            low_case[field.name] = vals[0]
            mid_case[field.name] = vals[-1]
    return [low_case, mid_case]
