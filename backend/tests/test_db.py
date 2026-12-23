# backend/tests/test_db.py
from pathlib import Path
import pytest

from axiomforge.api.config import Settings, load_settings
from axiomforge.api.db import AxiomDatabase


def test_load_settings_reads_env_without_hardcoded_keys(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_MODEL", raising=False)
    monkeypatch.delenv("GROQ_MODEL", raising=False)
    monkeypatch.setenv("AXIOMFORGE_LLM_RATE_LIMIT_RPM", "15")
    monkeypatch.setenv("AXIOMFORGE_DECIDE_RATE_LIMIT_RPM", "200")
    monkeypatch.setenv("AXIOMFORGE_TRUST_PROXY", "true")
    s = load_settings()
    assert isinstance(s, Settings)
    assert s.gemini_api_key == ""
    assert s.groq_api_key == ""
    assert s.gemini_model == "gemini-3.5-flash-lite"
    assert s.groq_model == "openai/gpt-oss-120b"
    assert Settings().gemini_model == "gemini-3.5-flash-lite"
    assert Settings().groq_model == "openai/gpt-oss-120b"
    assert s.llm_rate_limit_rpm == 15
    assert s.decide_rate_limit_rpm == 200
    assert s.trust_proxy is True


def test_sqlite_wal_crud_cache_and_version_selection(tmp_path: Path) -> None:
    db_path = tmp_path / "axiomforge.db"
    db = AxiomDatabase(db_path)
    assert db.health_check() is True

    policy = db.create_policy(title="Deal Desk", raw_text="Clause 1", preset_key="deal-desk")
    assert db.get_policy(policy["id"])["title"] == "Deal Desk"

    v1 = db.create_policy_version(
        policy_id=policy["id"],
        version_num=1,
        status="UNSAFE",
        clauses_json="[]",
        ir_json="{}",
        verification_json="{}",
        redline_diff_json=None,
        certificate_json=None,
    )
    assert db.get_latest_policy_version(policy["id"])["id"] == v1["id"]

    v2 = db.create_policy_version(
        policy_id=policy["id"],
        version_num=2,
        status="CERTIFIED_SAFE",
        clauses_json="[]",
        ir_json="{}",
        verification_json="{}",
        redline_diff_json="[]",
        certificate_json='{"certificate_id":"cert-1"}',
    )
    assert db.get_latest_policy_version(policy["id"])["id"] == v2["id"]

    run = db.create_run(
        policy_id=policy["id"],
        mode="audit",
        content_hash="abc123",
        cache_hit=False,
        fault_config_json="{}",
    )
    db.add_checkpoint(
        run_id=run["id"],
        node_name="ClauseExtractor",
        attempt=1,
        status="completed",
        input_json="{}",
        output_json="{}",
        provider="gemini",
        model="gemini-3.5-flash-lite",
        latency_ms=120.5,
        prompt_tokens=100,
        completion_tokens=80,
    )
    seq1 = db.append_event(run["id"], "node_completed", '{"node":"ClauseExtractor"}')
    seq2 = db.append_event(run["id"], "run_completed", '{"status":"completed"}')
    assert seq2 > seq1
    assert len(db.list_events(run["id"], after_seq=seq1)) == 1
    assert len(db.list_checkpoints(run["id"])) == 1

    db.put_audit_cache("abc123", '{"ok":true}', run["id"], run["started_at"])
    cached = db.get_audit_cache("abc123")
    assert cached is not None
    assert cached["original_run_id"] == run["id"]
    assert db.count_audit_cache() == 1

    db.log_decision(
        policy_version_id=v2["id"],
        input_json='{"arr":100}',
        decision="AUTO_APPROVE",
        proof_hash="deadbeef",
        z3_verified=True,
        latency_ms=2.3,
    )
