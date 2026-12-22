# backend/axiomforge/engine/ir.py
from __future__ import annotations

import hashlib
import json
import re
from decimal import Decimal, InvalidOperation
from typing import Annotated, Any, Literal, Union

from pydantic import (
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
    PlainSerializer,
    field_serializer,
    field_validator,
    model_validator,
)

_FIELD_NAME_RE = re.compile(r"^[a-z][a-z0-9_]{0,63}$")


def parse_exact_decimal(v: Any) -> Decimal:
    """Parse a finite numeric value via string representation, rejecting booleans and NaN/Inf."""
    if isinstance(v, bool):
        raise ValueError("Boolean is not a valid numeric value")
    if isinstance(v, Decimal):
        d = v
    elif isinstance(v, (int, float, str)):
        raw = str(v).strip()
        if not raw:
            raise ValueError("Empty string is not a valid numeric value")
        try:
            d = Decimal(raw)
        except InvalidOperation as exc:
            raise ValueError(f"Invalid numeric value: {v!r}") from exc
    else:
        raise ValueError(f"Unsupported numeric type: {type(v).__name__}")
    if not d.is_finite():
        raise ValueError(f"Numeric value must be finite: {v!r}")
    return d


def decimal_to_fixed_str(d: Decimal) -> str:
    """Convert a finite Decimal into a non-scientific fixed-point decimal string for Z3 RealVal."""
    if not d.is_finite():
        raise ValueError(f"Decimal must be finite: {d!r}")
    if d == 0:
        return "0"
    fixed = format(d, "f")
    if "." in fixed:
        fixed = fixed.rstrip("0").rstrip(".")
    return "0" if fixed in ("", "-0") else fixed


def _serialize_decimal_json(d: Decimal) -> int | float:
    if d == d.to_integral_value():
        return int(d)
    return float(d)


ExactDecimal = Annotated[
    Decimal,
    BeforeValidator(parse_exact_decimal),
    PlainSerializer(_serialize_decimal_json, return_type=int | float, when_used="json"),
]


def _normalize_scalar(v: Any) -> bool | int | Decimal | str:
    if isinstance(v, bool):
        return v
    if isinstance(v, int):
        return v
    if isinstance(v, (float, Decimal)):
        return parse_exact_decimal(v)
    if isinstance(v, str):
        return v
    raise ValueError(f"Unsupported literal value type: {type(v).__name__}")


def _serialize_scalar_json(v: Any) -> Any:
    if isinstance(v, Decimal):
        return _serialize_decimal_json(v)
    return v


class DomainField(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    field_type: Literal["int", "real", "bool", "enum"]
    description: str = ""
    min_value: int | ExactDecimal | None = None
    max_value: int | ExactDecimal | None = None
    enum_values: list[str] | None = None

    @field_validator("name")
    @classmethod
    def _check_name(cls, v: str) -> str:
        if not _FIELD_NAME_RE.match(v):
            raise ValueError(f"Invalid field name {v!r}; must match ^[a-z][a-z0-9_]{{0,63}}$")
        return v

    @field_validator("min_value", "max_value", mode="before")
    @classmethod
    def _check_bound(cls, v: Any) -> int | Decimal | None:
        if v is None:
            return None
        if isinstance(v, bool):
            raise ValueError("Bound cannot be boolean")
        if isinstance(v, int):
            return v
        return parse_exact_decimal(v)

    @model_validator(mode="after")
    def _check_type_constraints(self) -> DomainField:
        if self.field_type in ("int", "real"):
            if self.min_value is None or self.max_value is None:
                raise ValueError(f"Numeric field {self.name!r} requires min_value and max_value")
            if self.enum_values is not None:
                raise ValueError(f"Numeric field {self.name!r} must not declare enum_values")
            min_d = parse_exact_decimal(self.min_value)
            max_d = parse_exact_decimal(self.max_value)
            if min_d > max_d:
                raise ValueError(f"Field {self.name!r} min_value ({min_d}) > max_value ({max_d})")
            if self.field_type == "int":
                if min_d != min_d.to_integral_value() or max_d != max_d.to_integral_value():
                    raise ValueError(f"Integer field {self.name!r} bounds must be exact integers")
                self.min_value = int(min_d)
                self.max_value = int(max_d)
            else:
                self.min_value = min_d
                self.max_value = max_d
        elif self.field_type == "enum":
            if not self.enum_values or len(self.enum_values) < 2:
                raise ValueError(f"Enum field {self.name!r} requires at least 2 enum_values")
            if any(not isinstance(x, str) or not x.strip() for x in self.enum_values):
                raise ValueError(f"Enum field {self.name!r} values must be non-empty strings")
            if len(set(self.enum_values)) != len(self.enum_values):
                raise ValueError(f"Enum field {self.name!r} has duplicate enum_values")
            if self.min_value is not None or self.max_value is not None:
                raise ValueError(f"Enum field {self.name!r} must not declare numeric bounds")
        elif self.field_type == "bool":
            if self.min_value is not None or self.max_value is not None or self.enum_values is not None:
                raise ValueError(f"Bool field {self.name!r} must not declare bounds or enum_values")
        return self


class AtomicClause(BaseModel):
    model_config = ConfigDict(extra="forbid")

    clause_id: str = Field(min_length=1)
    text: str = Field(min_length=1)
    start_char: int = Field(ge=0)
    end_char: int = Field(gt=0)
    category: Literal["rule", "invariant", "definition", "exception"] = "rule"

    @model_validator(mode="after")
    def _check_span(self) -> AtomicClause:
        if self.end_char <= self.start_char:
            raise ValueError(f"Clause {self.clause_id!r} end_char must be > start_char")
        return self


class Compare(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: Literal["compare"] = "compare"
    field: str = Field(min_length=1)
    op: Literal["==", "!=", "<", "<=", ">", ">="]
    value: Any

    @field_validator("value", mode="before")
    @classmethod
    def _normalize_value(cls, v: Any) -> bool | int | Decimal | str:
        return _normalize_scalar(v)

    @field_serializer("value", when_used="json")
    def _ser_value(self, v: Any) -> Any:
        return _serialize_scalar_json(v)


class InSet(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: Literal["in_set"] = "in_set"
    field: str = Field(min_length=1)
    values: list[Any] = Field(min_length=1)

    @field_validator("values", mode="before")
    @classmethod
    def _normalize_values(cls, v: Any) -> list[Any]:
        if not isinstance(v, list) or len(v) == 0:
            raise ValueError("InSet.values must be a non-empty list")
        return [_normalize_scalar(item) for item in v]

    @field_serializer("values", when_used="json")
    def _ser_values(self, v: list[Any]) -> list[Any]:
        return [_serialize_scalar_json(item) for item in v]


class AllOf(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: Literal["all_of"] = "all_of"
    items: list[Expr] = Field(min_length=1)


class AnyOf(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: Literal["any_of"] = "any_of"
    items: list[Expr] = Field(min_length=1)


class Not(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: Literal["not"] = "not"
    item: Expr


Expr = Annotated[
    Union[AllOf, AnyOf, Not, Compare, InSet],
    Field(discriminator="kind"),
]

AllOf.model_rebuild()
AnyOf.model_rebuild()
Not.model_rebuild()


class PolicyRule(BaseModel):
    model_config = ConfigDict(extra="forbid")

    rule_id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    source_clause_id: str = Field(min_length=1)
    priority: int = Field(ge=1, le=1000)
    condition: Expr
    outcome: str = Field(min_length=1)
    rationale: str = ""


class SafetyInvariant(BaseModel):
    model_config = ConfigDict(extra="forbid")

    invariant_id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    description: str = ""
    source_clause_id: str | None = None
    when: Expr
    forbidden_outcomes: list[str] = Field(min_length=1)


class PolicyIR(BaseModel):
    model_config = ConfigDict(extra="forbid")

    policy_name: str = Field(min_length=1)
    outcomes: list[str] = Field(min_length=1)
    fields: list[DomainField] = Field(min_length=1)
    clauses: list[AtomicClause] = Field(min_length=1)
    rules: list[PolicyRule] = Field(min_length=1)
    invariants: list[SafetyInvariant] = Field(default_factory=list)


class CompilerDiagnostic(BaseModel):
    model_config = ConfigDict(extra="forbid")

    code: str
    path: str
    message: str
    suggestion: str = ""


def ir_sha256(ir: PolicyIR) -> str:
    """Return deterministic SHA-256 hex digest of a canonical PolicyIR JSON serialization."""
    canonical = json.dumps(ir.model_dump(mode="json"), sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()
