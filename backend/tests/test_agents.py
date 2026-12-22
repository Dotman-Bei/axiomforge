# backend/tests/test_agents.py
import pytest

from axiomforge.api.agents import (
    ClauseExtractionResult,
    ClauseRedlineDiff,
    align_clause_spans,
    mint_formal_certificate,
    run_clause_extractor,
    run_formalizer_attempt,
    run_policy_mediator_attempt,
    run_raw_llm_decision,
)
from axiomforge.api.config import Settings
from axiomforge.api.llm_router import ByokConfig, LLMProvider, LLMResponse, LLMRouter
from axiomforge.engine.ir import AtomicClause, Compare, DomainField, PolicyIR, PolicyRule
from axiomforge.engine.verifier import VerificationReport, verify_policy_ir


class _ScriptedProvider(LLMProvider):
    provider_name = "gemini"
    model_name = "fake-gemini"

    def __init__(self, responses: list[dict]) -> None:
        self._responses = list(responses)

    async def complete_json(self, system_prompt: str, user_prompt: str, timeout_s: float = 45.0) -> LLMResponse:
        data = self._responses.pop(0)
        return LLMResponse(
            data=data,
            provider=self.provider_name,
            model=self.model_name,
            latency_ms=15.0,
            prompt_tokens=120,
            completion_tokens=90,
        )


def test_align_clause_spans_snaps_inaccurate_offsets() -> None:
    raw = "Intro line.\nEnterprise deals with margin >= 60% auto-approve.\nEnd."
    bad_clause = AtomicClause(
        clause_id="C1",
        text="Enterprise deals with margin >= 60% auto-approve.",
        start_char=0,
        end_char=5,
        category="rule",
    )
    fixed = align_clause_spans(raw, [bad_clause])
    assert raw[fixed[0].start_char : fixed[0].end_char] == bad_clause.text


@pytest.mark.asyncio
async def test_extractor_formalizer_fault_injection_mediator_and_certificate() -> None:
    raw = "Margin < 60 rejects. Margin >= 60 approves."
    safe_ir_dict = {
        "policy_name": "Simple Margin",
        "outcomes": ["APPROVE", "REJECT"],
        "fields": [{"name": "margin", "field_type": "real", "description": "Margin", "min_value": 0, "max_value": 100}],
        "clauses": [
            {"clause_id": "C1", "text": "Margin < 60 rejects.", "start_char": 0, "end_char": 20, "category": "rule"},
            {"clause_id": "C2", "text": "Margin >= 60 approves.", "start_char": 21, "end_char": 43, "category": "rule"},
        ],
        "rules": [
            {
                "rule_id": "R1",
                "name": "Reject low",
                "source_clause_id": "C1",
                "priority": 100,
                "condition": {"kind": "compare", "field": "margin", "op": "<", "value": 60},
                "outcome": "REJECT",
                "rationale": "Floor",
            },
            {
                "rule_id": "R2",
                "name": "Approve healthy",
                "source_clause_id": "C2",
                "priority": 50,
                "condition": {"kind": "compare", "field": "margin", "op": ">=", "value": 60},
                "outcome": "APPROVE",
                "rationale": "Healthy",
            },
        ],
        "invariants": [
            {
                "invariant_id": "INV1",
                "name": "Floor 60",
                "description": "No approve below 60",
                "source_clause_id": "C1",
                "when": {"kind": "compare", "field": "margin", "op": "<", "value": 60},
                "forbidden_outcomes": ["APPROVE"],
            }
        ],
    }
    provider = _ScriptedProvider(
        [
            {
                "policy_name": "Simple Margin",
                "outcomes": safe_ir_dict["outcomes"],
                "fields": safe_ir_dict["fields"],
                "clauses": safe_ir_dict["clauses"],
                "invariants": safe_ir_dict["invariants"],
            },
            safe_ir_dict,
            safe_ir_dict,
            {
                "repaired_ir": safe_ir_dict,
                "redline_diffs": [
                    {
                        "clause_id": "C1",
                        "action": "modify",
                        "original_text": "Margin < 60 rejects.",
                        "proposed_text": "Margin strictly < 60% always rejects with priority 100.",
                        "rationale": "Enforce hard floor precedence",
                        "resolved_defect_ids": ["INVBREACH-1"],
                    }
                ],
            },
            {"decision": "APPROVE", "reasoning": "Margin is 70 which is >= 60."},
        ]
    )
    router = LLMRouter(settings=Settings(), primary_override=provider)

    extraction, _ = await run_clause_extractor(router, "Simple Margin", raw)
    assert len(extraction.clauses) == 2

    # Attempt 1 with inject_formalizer_fault yields real CompilerDiagnostic errors
    ir1, diags1, _ = await run_formalizer_attempt(
        router, extraction, raw, attempt=1, inject_formalizer_fault=True
    )
    assert ir1 is not None
    assert any(d.code == "UNKNOWN_FIELD" for d in diags1)

    # Attempt 2 self-heals cleanly
    ir2, diags2, _ = await run_formalizer_attempt(
        router, extraction, raw, attempt=2, prior_diagnostics=diags1
    )
    assert ir2 is not None and diags2 == []

    report = verify_policy_ir(ir2)
    assert report.is_certified_safe is True

    repaired, diffs, r_diags, _ = await run_policy_mediator_attempt(
        router, ir2, report, raw, attempt=1
    )
    assert repaired is not None and r_diags == [] and len(diffs) == 1

    cert = mint_formal_certificate("pol_1", "ver_2", repaired, report, report, diffs)
    assert cert.policy_id == "pol_1"
    assert cert.after_summary["total_defects"] == 0

    dec, reason, _ = await run_raw_llm_decision(router, raw, ["APPROVE", "REJECT"], {"margin": 70})
    assert dec == "APPROVE"
    assert "70" in reason


def test_mint_certificate_refuses_unsafe_report() -> None:
    unsafe_ir = PolicyIR(
        policy_name="Gap",
        outcomes=["APPROVE"],
        fields=[DomainField(name="x", field_type="int", min_value=0, max_value=10)],
        clauses=[AtomicClause(clause_id="C1", text="x > 5 approves", start_char=0, end_char=14)],
        rules=[
            PolicyRule(
                rule_id="R1",
                name="High",
                source_clause_id="C1",
                priority=10,
                condition=Compare(field="x", op=">", value=5),
                outcome="APPROVE",
            )
        ],
    )
    rep = verify_policy_ir(unsafe_ir)
    assert rep.is_certified_safe is False
    with pytest.raises(ValueError):
        mint_formal_certificate("pol_1", "ver_1", unsafe_ir, rep, rep, [])


def test_mint_certificate_refuses_inconsistent_safe_flag() -> None:
    ir = PolicyIR(
        policy_name="Simple",
        outcomes=["APPROVE"],
        fields=[DomainField(name="x", field_type="int", min_value=0, max_value=10)],
        clauses=[AtomicClause(clause_id="C1", text="all approve", start_char=0, end_char=11)],
        rules=[
            PolicyRule(
                rule_id="R1",
                name="All",
                source_clause_id="C1",
                priority=10,
                condition=Compare(field="x", op=">=", value=0),
                outcome="APPROVE",
            )
        ],
    )
    forged = VerificationReport(
        status="CERTIFIED_SAFE",
        is_certified_safe=True,
        total_defects=1,
        solver_version="4.13.0",
        solver_latency_ms=1.0,
    )
    with pytest.raises(ValueError):
        mint_formal_certificate("pol_1", "ver_1", ir, forged, forged, [])


@pytest.mark.asyncio
async def test_schema_errors_redact_byok_and_server_secrets() -> None:
    server_secret = "srv_secret_token_987654"
    byok_secret = "byok_secret_token_123456"
    raw = "Margin >= 60 approves."
    provider = _ScriptedProvider(
        [
            {
                "policy_name": "Bad",
                "outcomes": ["APPROVE"],
                "fields": [{"name": f"LEAK_{server_secret}_{byok_secret}", "field_type": "bool"}],
                "clauses": [{"clause_id": "C1", "text": "x", "start_char": 0, "end_char": 1}],
                "rules": [],
            },
            {
                "repaired_ir": {
                    "policy_name": "Bad",
                    "outcomes": ["APPROVE"],
                    "fields": [{"name": f"LEAK_{server_secret}_{byok_secret}", "field_type": "bool"}],
                    "clauses": [{"clause_id": "C1", "text": "x", "start_char": 0, "end_char": 1}],
                    "rules": [],
                },
                "redline_diffs": [],
            },
            {"decision": None, "reasoning": None},
        ]
    )
    router = LLMRouter(
        settings=Settings(gemini_api_key=server_secret),
        primary_override=provider,
        byok_factory=lambda _cfg: provider,
    )
    extraction = ClauseExtractionResult(
        policy_name="Simple",
        outcomes=["APPROVE"],
        fields=[DomainField(name="x", field_type="int", min_value=0, max_value=10)],
        clauses=[AtomicClause(clause_id="C1", text="all approve", start_char=0, end_char=11)],
    )
    byok = ByokConfig(api_key=byok_secret, provider="gemini")

    ir, f_diags, _ = await run_formalizer_attempt(router, extraction, raw, attempt=1, byok=byok)
    assert ir is None
    assert len(f_diags) >= 1
    assert all(d.code == "PYDANTIC_SCHEMA_ERROR" for d in f_diags)
    assert any("[REDACTED]" in d.message for d in f_diags)
    for d in f_diags:
        assert server_secret not in d.message
        assert byok_secret not in d.message

    dummy_ir = PolicyIR(
        policy_name="Simple",
        outcomes=["APPROVE"],
        fields=[DomainField(name="x", field_type="int", min_value=0, max_value=10)],
        clauses=[AtomicClause(clause_id="C1", text="all approve", start_char=0, end_char=11)],
        rules=[
            PolicyRule(
                rule_id="R1",
                name="All",
                source_clause_id="C1",
                priority=10,
                condition=Compare(field="x", op=">=", value=0),
                outcome="APPROVE",
            )
        ],
    )
    dummy_rep = verify_policy_ir(dummy_ir)
    repaired, diffs, m_diags, _ = await run_policy_mediator_attempt(
        router, dummy_ir, dummy_rep, raw, attempt=1, byok=byok
    )
    assert repaired is None and diffs == []
    assert len(m_diags) == 1 and m_diags[0].code == "MEDIATOR_SCHEMA_ERROR"
    assert "[REDACTED]" in m_diags[0].message
    assert server_secret not in m_diags[0].message
    assert byok_secret not in m_diags[0].message

    dec, reason, _ = await run_raw_llm_decision(router, raw, ["APPROVE"], {"margin": 70}, byok=byok)
    assert dec == "UNKNOWN"
    assert reason == ""


def test_align_clause_spans_case_insensitive_and_fallback_clamp() -> None:
    raw = "Rule: Margin >= 60 approves."
    mixed_case = AtomicClause(
        clause_id="C1",
        text="margin >= 60 approves.",
        start_char=0,
        end_char=4,
        category="rule",
    )
    missing = AtomicClause(
        clause_id="C2",
        text="not present in source",
        start_char=100,
        end_char=200,
        category="rule",
    )
    fixed = align_clause_spans(raw, [mixed_case, missing])
    assert fixed[0].text == "Margin >= 60 approves."
    assert raw[fixed[0].start_char : fixed[0].end_char] == fixed[0].text
    assert 0 <= fixed[1].start_char < fixed[1].end_char <= len(raw)

    # Empty raw text clamps safely without violating AtomicClause invariants
    empty_fixed = align_clause_spans("", [missing])
    assert empty_fixed[0].start_char == 0 and empty_fixed[0].end_char == 1
