# backend/axiomforge/engine/z3_compiler.py
from __future__ import annotations

import math
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from typing import Any

import z3

from axiomforge.engine.ir import (
    AllOf,
    AnyOf,
    Compare,
    DomainField,
    Expr,
    InSet,
    Not,
    PolicyIR,
    decimal_to_fixed_str,
    parse_exact_decimal,
)
from axiomforge.engine.validator import validate_policy_ir


@dataclass(frozen=True)
class CompiledPolicy:
    ir: PolicyIR
    field_map: dict[str, DomainField]
    symbols: dict[str, z3.ExprRef]
    enum_to_int: dict[str, dict[str, int]]
    int_to_enum: dict[str, dict[int, str]]
    domain_constraints: list[z3.BoolRef]
    rule_exprs: dict[str, z3.BoolRef]
    invariant_exprs: dict[str, z3.BoolRef]


def _encode_literal(field: DomainField, raw_value: Any, compiled: CompiledPolicy) -> z3.ExprRef:
    if field.field_type == "bool":
        if not isinstance(raw_value, bool):
            raise ValueError(f"Boolean field {field.name!r} requires bool literal, got {raw_value!r}")
        return z3.BoolVal(raw_value)
    if field.field_type == "int":
        dec = parse_exact_decimal(raw_value)
        if dec != dec.to_integral_value():
            raise ValueError(f"Integer field {field.name!r} requires integral literal, got {raw_value!r}")
        return z3.IntVal(int(dec))
    if field.field_type == "real":
        dec = parse_exact_decimal(raw_value)
        return z3.RealVal(decimal_to_fixed_str(dec))
    if field.field_type == "enum":
        if not isinstance(raw_value, str):
            raise ValueError(f"Enum field {field.name!r} requires str literal, got {raw_value!r}")
        return z3.IntVal(compiled.enum_to_int[field.name][raw_value])
    raise ValueError(f"Unsupported field_type: {field.field_type}")


def encode_expr(expr: Expr, compiled: CompiledPolicy) -> z3.BoolRef:
    """Deterministically translate a validated Expr AST node into a Z3 BoolRef."""
    if isinstance(expr, AllOf):
        return z3.And(*[encode_expr(item, compiled) for item in expr.items])
    if isinstance(expr, AnyOf):
        return z3.Or(*[encode_expr(item, compiled) for item in expr.items])
    if isinstance(expr, Not):
        return z3.Not(encode_expr(expr.item, compiled))
    if isinstance(expr, Compare):
        field = compiled.field_map[expr.field]
        sym = compiled.symbols[expr.field]
        lit = _encode_literal(field, expr.value, compiled)
        if expr.op == "==":
            return sym == lit
        if expr.op == "!=":
            return sym != lit
        if expr.op == "<":
            return sym < lit
        if expr.op == "<=":
            return sym <= lit
        if expr.op == ">":
            return sym > lit
        if expr.op == ">=":
            return sym >= lit
        raise ValueError(f"Unsupported operator: {expr.op}")
    if isinstance(expr, InSet):
        field = compiled.field_map[expr.field]
        sym = compiled.symbols[expr.field]
        lits = [_encode_literal(field, v, compiled) for v in expr.values]
        return z3.Or(*[sym == lit for lit in lits])
    raise ValueError(f"Unsupported expression node: {type(expr).__name__}")


def compile_policy_to_z3(ir: PolicyIR) -> CompiledPolicy:
    """Validate and deterministically compile a PolicyIR into Z3 symbols and formulas."""
    diagnostics = validate_policy_ir(ir)
    if diagnostics:
        summary = "; ".join(f"{d.code}@{d.path}: {d.message}" for d in diagnostics)
        raise ValueError(f"PolicyIR failed validation: {summary}")

    field_map: dict[str, DomainField] = {}
    symbols: dict[str, z3.ExprRef] = {}
    enum_to_int: dict[str, dict[str, int]] = {}
    int_to_enum: dict[str, dict[int, str]] = {}
    domain_constraints: list[z3.BoolRef] = []

    for field in ir.fields:
        field_map[field.name] = field
        if field.field_type == "int":
            sym = z3.Int(field.name)
            symbols[field.name] = sym
            domain_constraints.append(sym >= z3.IntVal(int(field.min_value)))
            domain_constraints.append(sym <= z3.IntVal(int(field.max_value)))
        elif field.field_type == "real":
            sym = z3.Real(field.name)
            symbols[field.name] = sym
            min_s = decimal_to_fixed_str(parse_exact_decimal(field.min_value))
            max_s = decimal_to_fixed_str(parse_exact_decimal(field.max_value))
            domain_constraints.append(sym >= z3.RealVal(min_s))
            domain_constraints.append(sym <= z3.RealVal(max_s))
        elif field.field_type == "bool":
            symbols[field.name] = z3.Bool(field.name)
        elif field.field_type == "enum":
            sym = z3.Int(field.name)
            symbols[field.name] = sym
            vals = field.enum_values or []
            e2i = {label: idx for idx, label in enumerate(vals)}
            i2e = {idx: label for idx, label in enumerate(vals)}
            enum_to_int[field.name] = e2i
            int_to_enum[field.name] = i2e
            domain_constraints.append(sym >= z3.IntVal(0))
            domain_constraints.append(sym <= z3.IntVal(len(vals) - 1))

    placeholder = CompiledPolicy(
        ir=ir,
        field_map=field_map,
        symbols=symbols,
        enum_to_int=enum_to_int,
        int_to_enum=int_to_enum,
        domain_constraints=domain_constraints,
        rule_exprs={},
        invariant_exprs={},
    )
    rule_exprs = {rule.rule_id: encode_expr(rule.condition, placeholder) for rule in ir.rules}
    invariant_exprs = {inv.invariant_id: encode_expr(inv.when, placeholder) for inv in ir.invariants}

    return CompiledPolicy(
        ir=ir,
        field_map=field_map,
        symbols=symbols,
        enum_to_int=enum_to_int,
        int_to_enum=int_to_enum,
        domain_constraints=domain_constraints,
        rule_exprs=rule_exprs,
        invariant_exprs=invariant_exprs,
    )


def _is_terminating_decimal_denominator(den: int) -> bool:
    rem = abs(den)
    if rem == 0:
        return False
    while rem % 2 == 0:
        rem //= 2
    while rem % 5 == 0:
        rem //= 5
    return rem == 1


def _payload_satisfies_constraint(
    payload: dict[str, Any],
    compiled: CompiledPolicy,
    constraint_expr: z3.BoolRef,
) -> bool:
    checker = z3.Solver()
    checker.set("timeout", 2000)
    checker.add(constraint_expr)
    for field in compiled.ir.fields:
        sym = compiled.symbols[field.name]
        lit = _encode_literal(field, payload[field.name], compiled)
        checker.add(sym == lit)
    return checker.check() == z3.sat


def _decimal_to_wire_number(dec: Decimal) -> int | float:
    if dec == dec.to_integral_value():
        return int(dec)
    return float(dec)


def extract_model_payload(
    model: z3.ModelRef,
    compiled: CompiledPolicy,
    constraint_expr: z3.BoolRef | None = None,
) -> dict[str, int | float | bool | str]:
    """Extract a finite, Decimal-exact JSON payload from a Z3 SAT model."""
    payload: dict[str, int | float | bool | str] = {}
    repeating_real_fields: list[tuple[DomainField, int, int]] = []

    for field in compiled.ir.fields:
        sym = compiled.symbols[field.name]
        val = model.eval(sym, model_completion=True)
        if field.field_type == "int":
            payload[field.name] = int(val.as_long())
        elif field.field_type == "bool":
            payload[field.name] = bool(z3.is_true(val))
        elif field.field_type == "enum":
            payload[field.name] = compiled.int_to_enum[field.name][int(val.as_long())]
        elif field.field_type == "real":
            num = int(val.numerator_as_long())
            den = int(val.denominator_as_long())
            g = math.gcd(abs(num), abs(den))
            num //= g
            den //= g
            if _is_terminating_decimal_denominator(den):
                dec = Decimal(num) / Decimal(den)
                payload[field.name] = _decimal_to_wire_number(dec)
            else:
                repeating_real_fields.append((field, num, den))
                dec = (Decimal(num) / Decimal(den)).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)
                payload[field.name] = _decimal_to_wire_number(dec)

    if repeating_real_fields and constraint_expr is not None:
        if not _payload_satisfies_constraint(payload, compiled, constraint_expr):
            for places in ("0.000001", "0.00000001"):
                for field, num, den in repeating_real_fields:
                    dec = (Decimal(num) / Decimal(den)).quantize(Decimal(places), rounding=ROUND_HALF_UP)
                    payload[field.name] = _decimal_to_wire_number(dec)
                if _payload_satisfies_constraint(payload, compiled, constraint_expr):
                    return payload

            repeating_names = {f.name for f, _, _ in repeating_real_fields}
            for scale in (10_000, 1_000_000):
                grid_solver = z3.Solver()
                grid_solver.set("timeout", 2000)
                grid_solver.add(constraint_expr)
                for field in compiled.ir.fields:
                    if field.name in repeating_names:
                        q = z3.Int(f"__grid_{field.name}")
                        grid_solver.add(
                            compiled.symbols[field.name] == z3.ToReal(q) / z3.RealVal(str(scale))
                        )
                    else:
                        grid_solver.add(
                            compiled.symbols[field.name] == _encode_literal(field, payload[field.name], compiled)
                        )
                if grid_solver.check() == z3.sat:
                    gm = grid_solver.model()
                    for field in compiled.ir.fields:
                        if field.name in repeating_names:
                            gv = gm.eval(compiled.symbols[field.name], model_completion=True)
                            dec = Decimal(gv.numerator_as_long()) / Decimal(gv.denominator_as_long())
                            payload[field.name] = _decimal_to_wire_number(dec)
                    return payload

    return payload
