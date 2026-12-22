# backend/tests/test_dag_runner.py
import json
from pathlib import Path

import pytest

from axiomforge.api.config import Settings
from axiomforge.api.dag_runner import DagRunner, EventBroker, FaultConfig
from axiomforge.api.db import AxiomDatabase
from axiomforge.api.llm_router import ByokConfig, LLMProvider, LLMResponse, LLMRouter


def _unsafe_ir_payload() -> dict:
    return {
        "policy_name": "Deal Desk",
        "outcomes": ["AUTO_APPROVE", "HARD_REJECT"],
        "fields": [{"name": "margin", "field_type": "real", "description": "Margin", "min_value": 0, "max_value": 100}],
        "clauses": [
            {"clause_id": "C1", "text": "All deals approve.", "start_char": 0, "end_char": 18, "category": "rule"},
            {"clause_id": "C2", "text": "Low margin rejects.", "start_char": 19, "end_char": 38, "category": "rule"},
        ],
        "rules": [
            {
                "rule_id": "R1",
                "name": "Approve all",
                "source_clause_id": "C1",
                "priority": 50,
                "condition": {"kind": "compare", "field": "margin", "op": ">=", "value": 0},
                "outcome": "AUTO_APPROVE",
            },
            {
                "rule_id": "R2",
                "name": "Reject low",
                "source_clause_id": "C2",
                "priority": 50,
                "condition": {"kind": "compare", "field": "margin", "op": "<", "value": 60},
                "outcome": "HARD_REJECT",
            },
        ],
        "invariants": [
            {
                "invariant_id": "INV1",
                "name": "Margin floor",
                "source_clause_id": "C2",
                "when": {"kind": "compare", "field": "margin", "op": "<", "value": 60},
                "forbidden_outcomes": ["AUTO_APPROVE"],
            }
        ],
    }


def _safe_ir_payload() -> dict:
    base = _unsafe_ir_payload()
    base["rules"][1]["priority"] = 100
    base["rules"][0]["condition"] = {"kind": "compare", "field": "margin", "op": ">=", "value": 60}
    return base


class _QueueProvider(LLMProvider):
    def __init__(self, name: str, items: list[dict | Exception]) -> None:
        self.provider_name = name
        self.model_name = f"fake-{name}"
        self._items = list(items)
        self.calls = 0

    async def complete_json(self, system_prompt: str, user_prompt: str, timeout_s: float = 45.0) -> LLMResponse:
        self.calls += 1
        item = self._items.pop(0)
        if isinstance(item, Exception):
            raise item
        return LLMResponse(
            data=item,
            provider=self.provider_name,
            model=self.model_name,
            latency_ms=10.0,
            prompt_tokens=50,
            completion_tokens=40,
        )


@pytest.mark.asyncio
async def test_audit_cache_transparency_force_fresh_byok_and_repair_certification(tmp_path: Path) -> None:
    raw = "All deals approve. Low margin rejects."
    unsafe_ir = _unsafe_ir_payload()
    safe_ir = _safe_ir_payload()
    extract_resp = {
        "policy_name": "Deal Desk",
        "outcomes": unsafe_ir["outcomes"],
        "fields": unsafe_ir["fields"],
        "clauses": unsafe_ir["clauses"],
        "invariants": unsafe_ir["invariants"],
    }
    provider = _QueueProvider(
        "gemini",
        [
            # Run 1 (audit live -> populates cache)
            extract_resp,
            unsafe_ir,
            # Run 3 (force_fresh -> bypasses cache read & write)
            extract_resp,
            safe_ir,
            # Run 4 (BYOK -> bypasses cache read & write)
            extract_resp,
            safe_ir,
            # Repair run (attempt 1 still unsafe -> attempt 2 certified safe)
            {"repaired_ir": unsafe_ir, "redline_diffs": []},
            {
                "repaired_ir": safe_ir,
                "redline_diffs": [
                    {
                        "clause_id": "C2",
                        "action": "modify",
                        "original_text": "Low margin rejects.",
                        "proposed_text": "Low margin (<60%) rejects with highest priority.",
                        "rationale": "Eliminate contradiction and invariant breach",
                        "resolved_defect_ids": ["CONTRA-1", "INVBREACH-1"],
                    }
                ],
            },
        ],
    )
    db = AxiomDatabase(tmp_path / "dag.db")
    router = LLMRouter(settings=Settings(), primary_override=provider, byok_factory=lambda _: provider)
    runner = DagRunner(db=db, router=router, broker=EventBroker())

    # 1. Live audit populates cache
    start1 = await runner.start_audit_run("Deal Desk", raw, preset_key="deal-desk")
    assert start1["cache_hit"] is False
    await runner.await_run(start1["run_id"])
    run1 = db.get_run(start1["run_id"])
    assert run1["status"] == "completed"
    v1 = db.get_policy_version(run1["policy_version_id"])
    assert v1["status"] == "UNSAFE"
    assert v1["certificate_json"] is None

    # 2. Second identical audit hits cache with explicit provenance
    calls_before_cache = provider.calls
    start2 = await runner.start_audit_run("Deal Desk", raw, preset_key="deal-desk")
    assert start2["cache_hit"] is True
    assert start2["original_run_id"] == start1["run_id"]
    assert start2["original_created_at"] == run1["started_at"]
    assert provider.calls == calls_before_cache

    # 3. force_fresh runs live and does NOT overwrite cached entry (still points to run1)
    start3 = await runner.start_audit_run("Deal Desk", raw, force_fresh=True)
    assert start3["cache_hit"] is False
    await runner.await_run(start3["run_id"])
    run3 = db.get_run(start3["run_id"])
    v3 = db.get_policy_version(run3["policy_version_id"])
    assert v3["status"] == "CERTIFIED_SAFE"
    assert v3["certificate_json"] is not None  # clean v1 mints certificate!
    assert json.loads(v3["certificate_json"])["policy_version_id"] == v3["id"]
    cached_after_fresh = db.get_audit_cache(run1["content_hash"])
    assert cached_after_fresh["original_run_id"] == start1["run_id"]

    # 4. BYOK bypasses cache read & write
    start4 = await runner.start_audit_run(
        "Deal Desk", raw, byok=ByokConfig(api_key="byok_secret_xyz", provider="gemini")
    )
    assert start4["cache_hit"] is False
    await runner.await_run(start4["run_id"])
    assert db.get_audit_cache(run1["content_hash"])["original_run_id"] == start1["run_id"]

    # 5. Repair loops from attempt 1 (still unsafe) -> attempt 2 (certified safe)
    rep_start = await runner.start_repair_run(v1["id"])
    await runner.await_run(rep_start["run_id"])
    rep_run = db.get_run(rep_start["run_id"])
    assert rep_run["status"] == "completed"
    v_cert = db.get_policy_version(rep_run["policy_version_id"])
    assert v_cert["status"] == "CERTIFIED_SAFE"
    cert = json.loads(v_cert["certificate_json"])
    assert cert["policy_version_id"] == v_cert["id"]
    assert cert["before_summary"]["total_defects"] > 0
    assert cert["after_summary"]["total_defects"] == 0


@pytest.mark.asyncio
async def test_repair_exhaustion_marks_run_failed_without_certificate(tmp_path: Path) -> None:
    raw = "All deals approve. Low margin rejects."
    unsafe_ir = _unsafe_ir_payload()
    extract_resp = {
        "policy_name": "Deal Desk",
        "outcomes": unsafe_ir["outcomes"],
        "fields": unsafe_ir["fields"],
        "clauses": unsafe_ir["clauses"],
        "invariants": unsafe_ir["invariants"],
    }
    provider = _QueueProvider(
        "gemini",
        [
            extract_resp,
            unsafe_ir,
            {"repaired_ir": unsafe_ir, "redline_diffs": []},
            {"repaired_ir": unsafe_ir, "redline_diffs": []},
            {"repaired_ir": unsafe_ir, "redline_diffs": []},
        ],
    )
    db = AxiomDatabase(tmp_path / "exhaust.db")
    router = LLMRouter(settings=Settings(), primary_override=provider)
    runner = DagRunner(db=db, router=router, broker=EventBroker())

    s1 = await runner.start_audit_run("Deal Desk", raw)
    await runner.await_run(s1["run_id"])
    v1_id = db.get_run(s1["run_id"])["policy_version_id"]

    rep = await runner.start_repair_run(v1_id)
    await runner.await_run(rep["run_id"])
    rep_run = db.get_run(rep["run_id"])
    assert rep_run["status"] == "failed"
    assert rep_run["policy_version_id"] is None
    events = db.list_events(rep["run_id"])
    assert events[-1]["event_type"] == "run_failed"


@pytest.mark.asyncio
async def test_fault_injection_self_heal_failover_sse_and_cache_bypass(tmp_path: Path) -> None:
    raw = "All deals approve. Low margin rejects."
    safe_ir = _safe_ir_payload()
    extract_resp = {
        "policy_name": "Deal Desk",
        "outcomes": safe_ir["outcomes"],
        "fields": safe_ir["fields"],
        "clauses": safe_ir["clauses"],
        "invariants": safe_ir["invariants"],
    }
    primary = _QueueProvider("gemini", [extract_resp, safe_ir, safe_ir])
    secondary = _QueueProvider("groq", [safe_ir])
    db = AxiomDatabase(tmp_path / "fault.db")
    broker = EventBroker()
    router = LLMRouter(settings=Settings(), primary_override=primary, secondary_override=secondary)
    runner = DagRunner(db=db, router=router, broker=broker)

    fc = FaultConfig(inject_formalizer_fault=True, inject_primary_timeout=True)
    start = await runner.start_audit_run("Deal Desk", raw, fault_config=fc)
    assert start["cache_hit"] is False
    sub = broker.subscribe(start["run_id"])
    await runner.await_run(start["run_id"])
    broker.unsubscribe(start["run_id"], sub)
    assert start["run_id"] not in broker._subscribers

    events = db.list_events(start["run_id"])
    event_types = [e["event_type"] for e in events]
    assert "provider_fallback" in event_types
    assert "node_retry" in event_types
    assert "verification_complete" in event_types
    assert event_types[-1] == "run_completed"

    # Fault runs must never populate the audit cache
    assert db.count_audit_cache() == 0
    assert secondary.calls == 1

    # Checkpoints capture both Formalizer retry and successful heal
    checkpoints = db.list_checkpoints(start["run_id"])
    formalizer_chks = [c for c in checkpoints if c["node_name"] == "Formalizer"]
    assert [c["status"] for c in formalizer_chks] == ["retrying", "completed"]


@pytest.mark.asyncio
async def test_server_and_byok_secrets_redacted_on_run_failure(tmp_path: Path) -> None:
    server_key = "srv_secret_token_987654"
    byok_key = "byok_secret_token_123456"
    provider = _QueueProvider(
        "gemini",
        [RuntimeError(f"boom leak {server_key} and {byok_key}")],
    )
    db = AxiomDatabase(tmp_path / "secret.db")
    router = LLMRouter(
        settings=Settings(gemini_api_key=server_key),
        primary_override=provider,
        byok_factory=lambda _cfg: provider,
    )
    runner = DagRunner(db=db, router=router, broker=EventBroker())

    start = await runner.start_audit_run(
        "Deal Desk",
        "All deals approve.",
        byok=ByokConfig(api_key=byok_key, provider="gemini"),
    )
    await runner.await_run(start["run_id"])
    run = db.get_run(start["run_id"])
    assert run["status"] == "failed"
    assert server_key not in run["error_detail"]
    assert byok_key not in run["error_detail"]
    assert "[REDACTED]" in run["error_detail"]

    events = db.list_events(start["run_id"])
    assert events[-1]["event_type"] == "run_failed"
    assert server_key not in events[-1]["payload_json"]
    assert byok_key not in events[-1]["payload_json"]


@pytest.mark.asyncio
async def test_start_repair_run_rejects_unknown_version(tmp_path: Path) -> None:
    db = AxiomDatabase(tmp_path / "missing.db")
    router = LLMRouter(settings=Settings())
    runner = DagRunner(db=db, router=router, broker=EventBroker())
    with pytest.raises(KeyError):
        await runner.start_repair_run("ver_does_not_exist")
