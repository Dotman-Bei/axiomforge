# backend/tests/test_api_app.py
import asyncio
from pathlib import Path
import httpx
import pytest

from axiomforge.api.app import create_app
from axiomforge.api.config import Settings
from axiomforge.api.llm_router import LLMProvider, LLMResponse, LLMRouter, ProviderCallError


def _safe_ir() -> dict:
    return {
        "policy_name": "Mini Deal Desk",
        "outcomes": ["AUTO_APPROVE", "HARD_REJECT"],
        "fields": [
            {"name": "margin", "field_type": "real", "description": "Gross margin %", "min_value": 0, "max_value": 100}
        ],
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
                "outcome": "HARD_REJECT",
            },
            {
                "rule_id": "R2",
                "name": "Approve healthy",
                "source_clause_id": "C2",
                "priority": 50,
                "condition": {"kind": "compare", "field": "margin", "op": ">=", "value": 60},
                "outcome": "AUTO_APPROVE",
            },
        ],
        "invariants": [
            {
                "invariant_id": "INV1",
                "name": "Margin floor",
                "source_clause_id": "C1",
                "when": {"kind": "compare", "field": "margin", "op": "<", "value": 60},
                "forbidden_outcomes": ["AUTO_APPROVE"],
            }
        ],
    }


class _ApiFakeProvider(LLMProvider):
    provider_name = "gemini"
    model_name = "fake-gemini"

    def __init__(self) -> None:
        self.ablate_calls = 0

    async def complete_json(self, system_prompt: str, user_prompt: str, timeout_s: float = 45.0) -> LLMResponse:
        ir = _safe_ir()
        if "ClauseExtractor" in system_prompt:
            return LLMResponse(
                data={
                    "policy_name": ir["policy_name"],
                    "outcomes": ir["outcomes"],
                    "fields": ir["fields"],
                    "clauses": ir["clauses"],
                    "invariants": ir["invariants"],
                },
                provider="gemini",
                model="fake-gemini",
                latency_ms=8.0,
                prompt_tokens=40,
                completion_tokens=30,
            )
        if "Formalizer" in system_prompt:
            return LLMResponse(
                data=ir,
                provider="gemini",
                model="fake-gemini",
                latency_ms=10.0,
                prompt_tokens=60,
                completion_tokens=50,
            )
        self.ablate_calls += 1
        call_num = self.ablate_calls
        await asyncio.sleep(0.02)
        if call_num == 2:
            raise ProviderCallError("Upstream 503 with key=secret_byok_999")
        return LLMResponse(
            data={"decision": "HARD_REJECT", "reasoning": "Margin below 60%."},
            provider="gemini",
            model="fake-gemini",
            latency_ms=25.0,
            prompt_tokens=20,
            completion_tokens=15,
        )


@pytest.mark.asyncio
async def test_api_end_to_end_audit_sse_certificate_decide_ablate_and_rate_limits(tmp_path: Path) -> None:
    fake = _ApiFakeProvider()
    settings = Settings(
        db_path=tmp_path / "api.db",
        llm_rate_limit_rpm=2,
        decide_rate_limit_rpm=10,
    )
    router = LLMRouter(settings=settings, primary_override=fake, byok_factory=lambda _: fake)
    app = create_app(settings=settings, router=router)

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        h = await client.get("/health")
        assert h.status_code == 200
        assert h.json()["db_ready"] is True

        presets = await client.get("/api/v1/presets")
        assert presets.status_code == 200
        assert len(presets.json()["presets"]) == 3

        # Invalid X-LLM-Provider returns 400
        bad_prov = await client.post(
            "/api/v1/runs/audit",
            json={"policy_text": "Margin < 60 rejects. Margin >= 60 approves."},
            headers={"X-LLM-API-Key": "secret_byok_999", "X-LLM-Provider": "invalid_vendor"},
        )
        assert bad_prov.status_code == 400

        # Audit run
        start = await client.post(
            "/api/v1/runs/audit",
            json={"title": "Mini Deal Desk", "policy_text": "Margin < 60 rejects. Margin >= 60 approves."},
        )
        assert start.status_code == 200
        run_id = start.json()["run_id"]
        policy_id = start.json()["policy_id"]

        # Stream SSE to completion
        async with client.stream("GET", f"/api/v1/runs/{run_id}/stream") as sse:
            assert sse.status_code == 200
            body = (await sse.aread()).decode("utf-8")
            assert "event: run_completed" in body
            assert "id: " in body

        detail = await client.get(f"/api/v1/runs/{run_id}")
        assert detail.status_code == 200
        ver_id = detail.json()["policy_version"]["id"]
        assert detail.json()["policy_version"]["status"] == "CERTIFIED_SAFE"

        # Download certificate on clean v1
        cert = await client.get(f"/api/v1/policies/{policy_id}/versions/{ver_id}/certificate")
        assert cert.status_code == 200
        assert cert.json()["after_summary"]["total_defects"] == 0

        # /decide valid + invalid (422)
        dec_ok = await client.post(f"/api/v1/policies/{policy_id}/decide", json={"payload": {"margin": 59.99}})
        assert dec_ok.status_code == 200
        assert dec_ok.json()["decision"] == "HARD_REJECT"
        assert dec_ok.json()["z3_verified"] is True

        dec_bad = await client.post(f"/api/v1/policies/{policy_id}/decide", json={"payload": {"margin": True}})
        assert dec_bad.status_code == 422

        # Parallel /ablate handles one Raw-LLM error cleanly without leaking secret
        abl = await client.post(
            f"/api/v1/policies/{policy_id}/ablate",
            headers={"X-LLM-API-Key": "secret_byok_999", "X-LLM-Provider": "gemini"},
            json={},
        )
        assert abl.status_code == 200
        abl_data = abl.json()
        assert len(abl_data["results"]) == 2
        assert abl_data["summary"]["raw_llm_errors"] == 1
        assert "secret_byok_999" not in str(abl_data)

        # Server-funded LLM rate limit (llm_rpm=2: 1st audit used 1, 2nd uses 2, 3rd returns 429 + Retry-After)
        r2 = await client.post("/api/v1/runs/audit", json={"preset_key": "deal-desk"})
        assert r2.status_code == 200
        r3 = await client.post("/api/v1/runs/audit", json={"preset_key": "deal-desk"})
        assert r3.status_code == 429
        assert int(r3.headers["retry-after"]) >= 1
        await app.state.runner.await_run(r2.json()["run_id"])
