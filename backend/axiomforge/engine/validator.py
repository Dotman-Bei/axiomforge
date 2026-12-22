# backend/axiomforge/engine/validator.py
from __future__ import annotations

from typing import Any

from axiomforge.engine.ir import (
    AllOf,
    AnyOf,
    Compare,
    CompilerDiagnostic,
    DomainField,
    Expr,
    InSet,
    Not,
    PolicyIR,
    parse_exact_decimal,
)

_ORDER_OPS = {"<", "<=", ">", ">="}


def _check_numeric_value(
    field: DomainField,
    raw_val: Any,
    path: str,
    diags: list[CompilerDiagnostic],
) -> None:
    if isinstance(raw_val, bool):
        diags.append(
            CompilerDiagnostic(
                code="TYPE_MISMATCH",
                path=path,
                message=f"Field {field.name!r} ({field.field_type}) cannot compare against boolean {raw_val!r}",
                suggestion=f"Use a numeric literal between {field.min_value} and {field.max_value}",
            )
        )
        return
    if field.field_type == "int" and isinstance(raw_val, str):
        diags.append(
            CompilerDiagnostic(
                code="TYPE_MISMATCH",
                path=path,
                message=f"Integer field {field.name!r} cannot compare against string {raw_val!r}",
                suggestion="Use an unquoted whole integer literal",
            )
        )
        return
    try:
        dec = parse_exact_decimal(raw_val)
    except ValueError:
        diags.append(
            CompilerDiagnostic(
                code="TYPE_MISMATCH",
                path=path,
                message=f"Field {field.name!r} ({field.field_type}) requires a finite numeric literal, got {raw_val!r}",
                suggestion=f"Provide a number in [{field.min_value}, {field.max_value}]",
            )
        )
        return
    if field.field_type == "int" and dec != dec.to_integral_value():
        diags.append(
            CompilerDiagnostic(
                code="TYPE_MISMATCH",
                path=path,
                message=f"Integer field {field.name!r} cannot use fractional literal {raw_val!r}",
                suggestion="Use a whole integer literal",
            )
        )
        return
    min_d = parse_exact_decimal(field.min_value)
    max_d = parse_exact_decimal(field.max_value)
    if dec < min_d or dec > max_d:
        diags.append(
            CompilerDiagnostic(
                code="OUT_OF_BOUNDS",
                path=path,
                message=f"Literal {dec} for field {field.name!r} is outside declared range [{min_d}, {max_d}]",
                suggestion=f"Clamp literal to [{min_d}, {max_d}] or expand DomainField bounds",
            )
        )


def _validate_expr(
    expr: Expr,
    field_map: dict[str, DomainField],
    path: str,
    diags: list[CompilerDiagnostic],
) -> None:
    if isinstance(expr, (AllOf, AnyOf)):
        for idx, child in enumerate(expr.items):
            _validate_expr(child, field_map, f"{path}.items[{idx}]", diags)
        return
    if isinstance(expr, Not):
        _validate_expr(expr.item, field_map, f"{path}.item", diags)
        return
    if isinstance(expr, Compare):
        field = field_map.get(expr.field)
        if field is None:
            diags.append(
                CompilerDiagnostic(
                    code="UNKNOWN_FIELD",
                    path=f"{path}.field",
                    message=f"Unknown field {expr.field!r}",
                    suggestion=f"Declared fields: {', '.join(sorted(field_map))}",
                )
            )
            return
        if field.field_type in ("bool", "enum") and expr.op in _ORDER_OPS:
            diags.append(
                CompilerDiagnostic(
                    code="INVALID_OPERATOR",
                    path=f"{path}.op",
                    message=f"Operator {expr.op!r} is not valid for {field.field_type} field {field.name!r}",
                    suggestion="Use '==' or '!='",
                )
            )
        if field.field_type == "bool":
            if not isinstance(expr.value, bool):
                diags.append(
                    CompilerDiagnostic(
                        code="TYPE_MISMATCH",
                        path=f"{path}.value",
                        message=f"Boolean field {field.name!r} requires true/false, got {expr.value!r}",
                        suggestion="Use true or false",
                    )
                )
        elif field.field_type == "enum":
            allowed = field.enum_values or []
            if not isinstance(expr.value, str) or expr.value not in allowed:
                diags.append(
                    CompilerDiagnostic(
                        code="INVALID_ENUM_VALUE",
                        path=f"{path}.value",
                        message=f"Value {expr.value!r} is not in enum {field.name!r}: {allowed}",
                        suggestion=f"Use one of: {', '.join(allowed)}",
                    )
                )
        else:
            _check_numeric_value(field, expr.value, f"{path}.value", diags)
        return
    if isinstance(expr, InSet):
        field = field_map.get(expr.field)
        if field is None:
            diags.append(
                CompilerDiagnostic(
                    code="UNKNOWN_FIELD",
                    path=f"{path}.field",
                    message=f"Unknown field {expr.field!r}",
                    suggestion=f"Declared fields: {', '.join(sorted(field_map))}",
                )
            )
            return
        if field.field_type not in ("int", "enum"):
            diags.append(
                CompilerDiagnostic(
                    code="INSET_UNSUPPORTED_TYPE",
                    path=f"{path}.field",
                    message=f"InSet is only supported on int and enum fields, got {field.field_type} ({field.name!r})",
                    suggestion="Replace InSet with Compare expressions",
                )
            )
            return
        for idx, val in enumerate(expr.values):
            if field.field_type == "enum":
                allowed = field.enum_values or []
                if not isinstance(val, str) or val not in allowed:
                    diags.append(
                        CompilerDiagnostic(
                            code="INVALID_ENUM_VALUE",
                            path=f"{path}.values[{idx}]",
                            message=f"Value {val!r} is not in enum {field.name!r}: {allowed}",
                            suggestion=f"Use one of: {', '.join(allowed)}",
                        )
                    )
            else:
                _check_numeric_value(field, val, f"{path}.values[{idx}]", diags)


def validate_policy_ir(ir: PolicyIR) -> list[CompilerDiagnostic]:
    """Validate structural & semantic invariants of a PolicyIR before Z3 compilation."""
    diags: list[CompilerDiagnostic] = []

    if len(set(ir.outcomes)) != len(ir.outcomes):
        diags.append(
            CompilerDiagnostic(
                code="DUPLICATE_OUTCOME",
                path="outcomes",
                message="Policy outcomes list contains duplicates",
                suggestion="Deduplicate outcomes",
            )
        )
    outcome_set = set(ir.outcomes)

    field_map: dict[str, DomainField] = {}
    for idx, field in enumerate(ir.fields):
        if field.name in field_map:
            diags.append(
                CompilerDiagnostic(
                    code="DUPLICATE_FIELD",
                    path=f"fields[{idx}].name",
                    message=f"Duplicate field name {field.name!r}",
                    suggestion="Ensure every DomainField has a unique name",
                )
            )
        field_map[field.name] = field

    clause_ids: set[str] = set()
    for idx, clause in enumerate(ir.clauses):
        if clause.clause_id in clause_ids:
            diags.append(
                CompilerDiagnostic(
                    code="DUPLICATE_CLAUSE",
                    path=f"clauses[{idx}].clause_id",
                    message=f"Duplicate clause_id {clause.clause_id!r}",
                    suggestion="Assign unique clause_id values",
                )
            )
        clause_ids.add(clause.clause_id)

    rule_ids: set[str] = set()
    for idx, rule in enumerate(ir.rules):
        if rule.rule_id in rule_ids:
            diags.append(
                CompilerDiagnostic(
                    code="DUPLICATE_RULE",
                    path=f"rules[{idx}].rule_id",
                    message=f"Duplicate rule_id {rule.rule_id!r}",
                    suggestion="Assign unique rule_id values",
                )
            )
        rule_ids.add(rule.rule_id)
        if rule.source_clause_id not in clause_ids:
            diags.append(
                CompilerDiagnostic(
                    code="UNKNOWN_CLAUSE",
                    path=f"rules[{idx}].source_clause_id",
                    message=f"Rule {rule.rule_id!r} references unknown clause {rule.source_clause_id!r}",
                    suggestion=f"Use one of: {', '.join(sorted(clause_ids))}",
                )
            )
        if rule.outcome not in outcome_set:
            diags.append(
                CompilerDiagnostic(
                    code="UNKNOWN_OUTCOME",
                    path=f"rules[{idx}].outcome",
                    message=f"Rule {rule.rule_id!r} references unknown outcome {rule.outcome!r}",
                    suggestion=f"Use one of: {', '.join(ir.outcomes)}",
                )
            )
        _validate_expr(rule.condition, field_map, f"rules[{idx}].condition", diags)

    inv_ids: set[str] = set()
    for idx, inv in enumerate(ir.invariants):
        if inv.invariant_id in inv_ids:
            diags.append(
                CompilerDiagnostic(
                    code="DUPLICATE_INVARIANT",
                    path=f"invariants[{idx}].invariant_id",
                    message=f"Duplicate invariant_id {inv.invariant_id!r}",
                    suggestion="Assign unique invariant_id values",
                )
            )
        inv_ids.add(inv.invariant_id)
        if inv.source_clause_id is not None and inv.source_clause_id not in clause_ids:
            diags.append(
                CompilerDiagnostic(
                    code="UNKNOWN_CLAUSE",
                    path=f"invariants[{idx}].source_clause_id",
                    message=f"Invariant {inv.invariant_id!r} references unknown clause {inv.source_clause_id!r}",
                    suggestion=f"Use one of: {', '.join(sorted(clause_ids))}",
                )
            )
        for f_idx, out in enumerate(inv.forbidden_outcomes):
            if out not in outcome_set:
                diags.append(
                    CompilerDiagnostic(
                        code="UNKNOWN_OUTCOME",
                        path=f"invariants[{idx}].forbidden_outcomes[{f_idx}]",
                        message=f"Invariant {inv.invariant_id!r} forbids unknown outcome {out!r}",
                        suggestion=f"Use one of: {', '.join(ir.outcomes)}",
                    )
                )
        _validate_expr(inv.when, field_map, f"invariants[{idx}].when", diags)

    return diags
