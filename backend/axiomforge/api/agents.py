# backend/axiomforge/api/agents.py
from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from axiomforge.api.llm_router import ByokConfig, LLMResponse, LLMRouter, sanitize_error_message
from axiomforge.engine.ir import (
    AtomicClause,
    Compare,
    CompilerDiagnostic,
    DomainField,
    PolicyIR,
    PolicyRule,
    SafetyInvariant,
    ir_sha256,
)
from axiomforge.engine.validator import validate_policy_ir
from axiomforge.engine.verifier import VerificationReport


class ClauseExtractionResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    policy_name: str = Field(min_length=1)
    outcomes: list[str] = Field(min_length=1)
    fields: list[DomainField] = Field(min_length=1)
    clauses: list[AtomicClause] = Field(min_length=1)
    invariants: list[SafetyInvariant] = Field(default_factory=list)


class ClauseRedlineDiff(BaseModel):
    model_config = ConfigDict(extra="forbid")

    clause_id: str = Field(min_length=1)
    action: Literal["modify", "add", "prune"]
    original_text: str = ""
    proposed_text: str = ""
    rationale: str = ""
    resolved_defect_ids: list[str] = Field(default_factory=list)


class FormalProofCertificate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    certificate_id: str
    policy_id: str
    policy_version_id: str
    certified_at: str
    ir_sha256: str
    solver_version: str
    before_summary: dict[str, int]
    after_summary: dict[str, int]
    z3_proof_summary: str
    redline_diffs: list[ClauseRedlineDiff] = Field(default_factory=list)


def _report_counts(report: VerificationReport) -> dict[str, int]:
    return {
        "contradictions": len(report.contradictions),
        "coverage_gaps": len(report.coverage_gaps),
        "shadowed_rules": len(report.shadowed_rules),
        "invariant_breaches": len(report.invariant_breaches),
        "total_defects": report.total_defects,
    }


def _collect_secrets(router: LLMRouter, byok: ByokConfig | None) -> list[str]:
    secrets = [router.settings.gemini_api_key, router.settings.groq_api_key]
    if byok and byok.api_key:
        secrets.append(byok.api_key)
    return [s for s in secrets if s]


def _is_strict_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _clamp_clause_spans(data: Any) -> Any:
    """Clamp negative clause span ints in a shallow copy prior to AtomicClause validation."""
    if not isinstance(data, dict):
        return data
    clauses = data.get("clauses")
    if not isinstance(clauses, list):
        return data
    sanitized_clauses: list[Any] = []
    for item in clauses:
        if not isinstance(item, dict):
            sanitized_clauses.append(item)
            continue
        clause = dict(item)
        start = clause.get("start_char")
        end = clause.get("end_char")
        clamped = False
        if _is_strict_int(start) and start < 0:
            start = 0
            clause["start_char"] = 0
            clamped = True
        if _is_strict_int(end) and end < 0:
            end = 0
            clause["end_char"] = 0
            clamped = True
        if clamped and _is_strict_int(start) and _is_strict_int(end) and end <= start:
            clause["end_char"] = start + 1
        sanitized_clauses.append(clause)
    return {**data, "clauses": sanitized_clauses}


def align_clause_spans(raw_text: str, clauses: list[AtomicClause]) -> list[AtomicClause]:
    """Ensure every AtomicClause start_char/end_char matches raw_text verbatim whenever found."""
    aligned: list[AtomicClause] = []
    lower_raw = raw_text.lower()
    lower_preserves_offsets = len(lower_raw) == len(raw_text)
    max_len = max(len(raw_text), 1)
    for clause in clauses:
        if (
            0 <= clause.start_char < clause.end_char <= len(raw_text)
            and raw_text[clause.start_char : clause.end_char] == clause.text
        ):
            aligned.append(clause)
            continue
        idx = raw_text.find(clause.text)
        if idx == -1 and lower_preserves_offsets:
            idx = lower_raw.find(clause.text.lower())
        if idx >= 0:
            end = min(idx + len(clause.text), len(raw_text))
            if end > idx:
                aligned.append(
                    clause.model_copy(
                        update={
                            "start_char": idx,
                            "end_char": end,
                            "text": raw_text[idx:end],
                        }
                    )
                )
                continue
        safe_start = min(max(clause.start_char, 0), max_len - 1)
        safe_end = min(max(clause.end_char, safe_start + 1), max_len)
        aligned.append(clause.model_copy(update={"start_char": safe_start, "end_char": safe_end}))
    return aligned


def mint_formal_certificate(
    policy_id: str,
    policy_version_id: str,
    ir: PolicyIR,
    before_report: VerificationReport,
    after_report: VerificationReport,
    redline_diffs: list[ClauseRedlineDiff],
) -> FormalProofCertificate:
    """Mint a FormalProofCertificate strictly when after_report proves all 4 defect counts == 0."""
    after_counts = _report_counts(after_report)
    if (
        not after_report.is_certified_safe
        or after_report.status != "CERTIFIED_SAFE"
        or any(count != 0 for count in after_counts.values())
    ):
        raise ValueError("Cannot mint FormalProofCertificate for an UNSAFE VerificationReport")
    return FormalProofCertificate(
        certificate_id=f"cert_{uuid.uuid4().hex[:12]}",
        policy_id=policy_id,
        policy_version_id=policy_version_id,
        certified_at=datetime.now(timezone.utc).isoformat(),
        ir_sha256=ir_sha256(ir),
        solver_version=after_report.solver_version,
        before_summary=_report_counts(before_report),
        after_summary=after_counts,
        z3_proof_summary=(
            f"Z3 {after_report.solver_version} formally proved 0 contradictions, "
            f"0 coverage gaps, 0 shadowed rules, and 0 invariant breaches across "
            f"{len(ir.rules)} rules and {len(ir.invariants)} safety invariants in "
            f"{after_report.solver_latency_ms}ms."
        ),
        redline_diffs=redline_diffs,
    )


_EXTRACTOR_SYSTEM = """You are AxiomForge ClauseExtractor.
Output STRICT JSON matching:
{
  "policy_name": string,
  "outcomes": [string, ...],
  "fields": [{"name": snake_case, "field_type": "int"|"real"|"bool"|"enum", "description": string, "min_value": number|null, "max_value": number|null, "enum_values": [string,...]|null}],
  "clauses": [{"clause_id": "C1", "text": verbatim substring, "start_char": int, "end_char": int, "category": "rule"|"invariant"|"definition"|"exception"}],
  "invariants": [{"invariant_id": "INV1", "name": string, "description": string, "source_clause_id": "C3", "when": Expr, "forbidden_outcomes": [string,...]}]
}
Expr nodes use {"kind":"all_of","items":[...]}, {"kind":"any_of","items":[...]}, {"kind":"not","item":Expr}, {"kind":"compare","field":name,"op":"=="|"!="|"<"|"<="|">"|">=","value":scalar}, or {"kind":"in_set","field":name,"values":[...]}.
Keep numeric fields bounded with min_value/max_value and enum fields with >=2 enum_values. Never invent code."""


_EXPR_EXAMPLE_JSON = (
    '{"kind":"all_of","items":['
    '{"kind":"any_of","items":['
    '{"kind":"compare","field":"margin","op":">=","value":60},'
    '{"kind":"in_set","field":"tier","values":["enterprise","strategic"]}'
    ']},'
    '{"kind":"not","item":{"kind":"compare","field":"sanctioned","op":"==","value":true}}'
    ']}'
)

_EXPR_AST_REFERENCE = (
    "Every rule `condition` and invariant `when` MUST be a structured Expr JSON object "
    "(never a raw expression string) using the exact `kind` discriminator and exact field names:\n"
    '- compare: {"kind":"compare","field":"...","op":"=="|"!="|"<"|"<="|">"|">=","value":<scalar>}\n'
    '- in_set: {"kind":"in_set","field":"...","values":[...]} (int or enum fields only)\n'
    '- all_of: {"kind":"all_of","items":[<Expr>,...]}\n'
    '- any_of: {"kind":"any_of","items":[<Expr>,...]}\n'
    '- not: {"kind":"not","item":<Expr>} (singular `item`, NOT `items`)\n'
    f"Example Expr JSON:\n{_EXPR_EXAMPLE_JSON}"
)


async def run_clause_extractor(
    router: LLMRouter,
    title: str,
    raw_text: str,
    byok: ByokConfig | None = None,
    inject_primary_timeout: bool = False,
) -> tuple[ClauseExtractionResult, LLMResponse]:
    user_prompt = f"Policy title: {title}\n\nPolicy text:\n{raw_text}"
    resp = await router.complete_json(
        system_prompt=_EXTRACTOR_SYSTEM,
        user_prompt=user_prompt,
        byok=byok,
        inject_primary_timeout=inject_primary_timeout,
    )
    extraction = ClauseExtractionResult.model_validate(_clamp_clause_spans(resp.data))
    extraction = extraction.model_copy(update={"clauses": align_clause_spans(raw_text, extraction.clauses)})
    return extraction, resp


_FORMALIZER_SYSTEM = (
    """You are AxiomForge Formalizer.
Translate every extracted policy clause faithfully into a strict PolicyIR JSON object:
{
  "policy_name": string,
  "outcomes": [...],
  "fields": [...],
  "clauses": [...],
  "rules": [{"rule_id": "R1", "name": string, "source_clause_id": "C1", "priority": int (1..1000), "condition": Expr, "outcome": string, "rationale": string}],
  "invariants": [...]
}
CRITICAL: Preserve conflicts, gaps, and priorities faithfully as written in the English policy — do NOT prematurely fix policy bugs during formalization. Use InSet only on int or enum fields."""
    + f"\n\n{_EXPR_AST_REFERENCE}"
)


def _inject_fault_into_ir(ir: PolicyIR) -> PolicyIR:
    """Deterministically inject real structural compiler defects on attempt 1 when judge toggles fault switch."""
    first_clause = ir.clauses[0].clause_id
    first_outcome = ir.outcomes[0]
    faulty_rules: list[PolicyRule] = [
        PolicyRule(
            rule_id="__FAULT_INJECTED_R0",
            name="Injected unknown-field fault",
            source_clause_id=first_clause,
            priority=10,
            condition=Compare(field="__injected_unknown_field", op=">", value=1),
            outcome=first_outcome,
            rationale="Controlled fault injection for compiler self-heal verification",
        )
    ]
    numeric_field = next((f for f in ir.fields if f.field_type in ("int", "real")), None)
    if numeric_field is not None:
        faulty_rules.append(
            PolicyRule(
                rule_id="__FAULT_INJECTED_R1",
                name="Injected out-of-bounds fault",
                source_clause_id=first_clause,
                priority=10,
                condition=Compare(field=numeric_field.name, op=">", value=999999999),
                outcome=first_outcome,
                rationale="Controlled out-of-bounds fault injection",
            )
        )
    return ir.model_copy(update={"rules": [*ir.rules, *faulty_rules]})


async def run_formalizer_attempt(
    router: LLMRouter,
    extraction: ClauseExtractionResult,
    raw_text: str,
    attempt: int,
    prior_diagnostics: list[CompilerDiagnostic] | None = None,
    byok: ByokConfig | None = None,
    inject_formalizer_fault: bool = False,
    inject_primary_timeout: bool = False,
) -> tuple[PolicyIR | None, list[CompilerDiagnostic], LLMResponse]:
    diag_block = ""
    if prior_diagnostics:
        diag_json = json.dumps([d.model_dump(mode="json") for d in prior_diagnostics], indent=2)
        diag_block = f"\n\nFix ALL compiler diagnostics from attempt {attempt - 1}:\n{diag_json}"
    user_prompt = (
        f"Extracted schema and clauses:\n{json.dumps(extraction.model_dump(mode='json'), indent=2)}\n\n"
        f"Original policy text:\n{raw_text}{diag_block}"
    )
    resp = await router.complete_json(
        system_prompt=_FORMALIZER_SYSTEM,
        user_prompt=user_prompt,
        byok=byok,
        inject_primary_timeout=inject_primary_timeout,
    )
    secrets = _collect_secrets(router, byok)
    try:
        ir = PolicyIR.model_validate(resp.data)
    except ValidationError as exc:
        diags = [
            CompilerDiagnostic(
                code="PYDANTIC_SCHEMA_ERROR",
                path=".".join(str(p) for p in err.get("loc", ())),
                message=sanitize_error_message(str(err.get("msg", "Invalid schema")), secrets),
                suggestion="Match PolicyIR JSON schema strictly",
            )
            for err in exc.errors()
        ]
        return None, diags, resp

    ir = ir.model_copy(update={"clauses": align_clause_spans(raw_text, ir.clauses)})
    if inject_formalizer_fault and attempt == 1:
        ir = _inject_fault_into_ir(ir)
    diags = validate_policy_ir(ir)
    return ir, diags, resp


_MEDIATOR_SYSTEM = (
    """You are AxiomForge PolicyMediator.
Synthesize minimal PolicyIR amendments AND human-readable clause redline diffs to resolve EVERY defect in the Z3 VerificationReport:
- Resolve ALL pairwise contradictions (via explicit priority ordering or disjoint conditions)
- Close ALL coverage gaps (ensure total domain coverage, e.g., with a clean lowest-priority fallback clause)
- Prune or merge ALL shadowed/dead rules (0 shadowed_rules required for certification)
- Eliminate ALL safety-invariant breaches (hard invariants must override conflicting approvals)
Output STRICT JSON:
{
  "repaired_ir": <complete valid PolicyIR JSON>,
  "redline_diffs": [
    {"clause_id": "C4", "action": "modify"|"add"|"prune", "original_text": string, "proposed_text": string, "rationale": string, "resolved_defect_ids": [string,...]}
  ]
}"""
    + f"\n\n{_EXPR_AST_REFERENCE}"
)


async def run_policy_mediator_attempt(
    router: LLMRouter,
    current_ir: PolicyIR,
    current_report: VerificationReport,
    raw_text: str,
    attempt: int,
    prior_diagnostics: list[CompilerDiagnostic] | None = None,
    byok: ByokConfig | None = None,
    inject_primary_timeout: bool = False,
) -> tuple[PolicyIR | None, list[ClauseRedlineDiff], list[CompilerDiagnostic], LLMResponse]:
    diag_block = ""
    if prior_diagnostics:
        diag_block = (
            "\n\nFix compiler diagnostics from prior mediation attempt:\n"
            + json.dumps([d.model_dump(mode="json") for d in prior_diagnostics], indent=2)
        )
    user_prompt = (
        f"Attempt {attempt} mediation.\n\n"
        f"Current PolicyIR:\n{json.dumps(current_ir.model_dump(mode='json'), indent=2)}\n\n"
        f"Z3 VerificationReport (MUST reach 0 contradictions, 0 coverage_gaps, 0 shadowed_rules, 0 invariant_breaches):\n"
        f"{json.dumps(current_report.model_dump(mode='json'), indent=2)}\n\n"
        f"Source policy text:\n{raw_text}{diag_block}"
    )
    resp = await router.complete_json(
        system_prompt=_MEDIATOR_SYSTEM,
        user_prompt=user_prompt,
        byok=byok,
        inject_primary_timeout=inject_primary_timeout,
    )
    secrets = _collect_secrets(router, byok)
    try:
        repaired_ir = PolicyIR.model_validate(resp.data["repaired_ir"])
        diffs = [ClauseRedlineDiff.model_validate(d) for d in resp.data.get("redline_diffs", [])]
    except (KeyError, ValidationError, TypeError) as exc:
        diags = [
            CompilerDiagnostic(
                code="MEDIATOR_SCHEMA_ERROR",
                path="repaired_ir",
                message=sanitize_error_message(str(exc), secrets),
                suggestion="Return {repaired_ir: PolicyIR, redline_diffs: ClauseRedlineDiff[]}",
            )
        ]
        return None, [], diags, resp

    diags = validate_policy_ir(repaired_ir)
    return repaired_ir, diffs, diags, resp


_RAW_LLM_DECIDE_SYSTEM = """You are an unverified raw-LLM policy evaluator.
Read the plain-English policy and evaluate the structured case payload.
Output STRICT JSON: {"decision": "<one of the permitted outcomes>", "reasoning": "<1-2 concise sentences>"}"""


async def run_raw_llm_decision(
    router: LLMRouter,
    raw_text: str,
    outcomes: list[str],
    payload: dict[str, Any],
    byok: ByokConfig | None = None,
) -> tuple[str, str, LLMResponse]:
    user_prompt = (
        f"Permitted outcomes: {json.dumps(outcomes)}\n\n"
        f"Plain-English Policy:\n{raw_text}\n\n"
        f"Case Payload:\n{json.dumps(payload, sort_keys=True)}"
    )
    resp = await router.complete_json(
        system_prompt=_RAW_LLM_DECIDE_SYSTEM,
        user_prompt=user_prompt,
        byok=byok,
        timeout_s=30.0,
    )
    decision = str(resp.data.get("decision") or "UNKNOWN").strip() or "UNKNOWN"
    reasoning = str(resp.data.get("reasoning") or "").strip()
    return decision, reasoning, resp
