# backend/tests/test_smoke_e2e.py
import importlib.util
from pathlib import Path
import httpx
import pytest

from axiomforge.api.app import create_app
from axiomforge.api.config import Settings
from axiomforge.api.llm_router import LLMProvider, LLMResponse, LLMRouter


class _SmokeFakeProvider(LLMProvider):
    provider_name = "gemini"
    model_name = "fake-gemini"

    async def complete_json(self, system_prompt: str, user_prompt: str, timeout_s: float = 45.0) -> LLMResponse:
        safe_ir = {
            "policy_name": "Smoke Deal Desk",
            "outcomes": ["AUTO_APPROVE", "HARD_REJECT"],
            "fields": [
                {"name": "arr_usd", "field_type": "int", "description": "ARR", "min_value": 0, "max_value": 2000000},
                {"name": "discount_pct", "field_type": "real", "description": "Discount", "min_value": 0, "max_value": 60},
                {"name": "gross_margin_pct", "field_type": "real", "description": "Margin", "min_value": 0, "max_value": 100},
                {"name": "payment_terms_days", "field_type": "int", "description": "Terms", "min_value": 15, "max_value": 120},
                {"name": "customer_tier", "field_type": "enum", "description": "Tier", "enum_values": ["smb", "midmarket", "enterprise", "strategic"]},
                {"name": "vp_approved", "field_type": "bool", "description": "VP"},
            ],
            "clauses": [
                {"clause_id": "C1", "text": "Margin < 60 rejects.", "start_char": 0, "end_char": 20, "category": "rule"},
                {"clause_id": "C2", "text": "Margin >= 60 approves.", "start_char": 21, "end_char": 43, "category": "rule"},
            ],
            "rules": [
                {
                    "rule_id": "R1",
                    "name": "Margin reject",
                    "source_clause_id": "C1",
                    "priority": 100,
                    "condition": {"kind": "compare", "field": "gross_margin_pct", "op": "<", "value": 60},
                    "outcome": "HARD_REJECT",
                },
                {
                    "rule_id": "R2",
                    "name": "Healthy approve",
                    "source_clause_id": "C2",
                    "priority": 50,
                    "condition": {"kind": "compare", "field": "gross_margin_pct", "op": ">=", "value": 60},
                    "outcome": "AUTO_APPROVE",
                },
            ],
            "invariants": [
                {
                    "invariant_id": "INV1",
                    "name": "Floor 60",
                    "source_clause_id": "C1",
                    "when": {"kind": "compare", "field": "gross_margin_pct", "op": "<", "value": 60},
                    "forbidden_outcomes": ["AUTO_APPROVE"],
                }
            ],
        }
        if "ClauseExtractor" in system_prompt:
            return LLMResponse(
                data={
                    "policy_name": safe_ir["policy_name"],
                    "outcomes": safe_ir["outcomes"],
                    "fields": safe_ir["fields"],
                    "clauses": safe_ir["clauses"],
                    "invariants": safe_ir["invariants"],
                },
                provider="gemini",
                model="fake-gemini",
                latency_ms=5.0,
            )
        return LLMResponse(data=safe_ir, provider="gemini", model="fake-gemini", latency_ms=5.0)


@pytest.mark.asyncio
async def test_smoke_e2e_verifies_spa_health_audit_certificate_and_decide(tmp_path: Path) -> None:
    dist = tmp_path / "dist"
    dist.mkdir()
    (dist / "index.html").write_text("<!doctype html><html><body>AxiomForge</body></html>", encoding="utf-8")
    settings = Settings(db_path=tmp_path / "smoke.db", frontend_dist=dist)
    router = LLMRouter(settings=settings, primary_override=_SmokeFakeProvider())
    app = create_app(settings=settings, router=router)

    script_path = Path(__file__).resolve().parents[2] / "scripts" / "smoke_e2e.py"
    spec = importlib.util.spec_from_file_location("smoke_e2e", script_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        summary = await mod.run_smoke_suite(client, preset_key="deal-desk", expect_spa=True)
    assert summary["health_ok"] is True
    assert summary["spa_ok"] is True
    assert summary["certified_safe"] is True
    assert summary["decide_z3_verified"] is True
