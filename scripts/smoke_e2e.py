# scripts/smoke_e2e.py
"""End-to-end incognito-style smoke test for AxiomForge (local ASGI or live URL)."""
from __future__ import annotations

import argparse
import asyncio
import json
import sys
from typing import Any

import httpx


async def _drain_sse_until_done(client: httpx.AsyncClient, run_id: str) -> None:
    async with client.stream("GET", f"/api/v1/runs/{run_id}/stream", timeout=120.0) as resp:
        resp.raise_for_status()
        async for line in resp.aiter_lines():
            if line.startswith("event: run_completed") or line.startswith("event: run_failed"):
                return


async def run_smoke_suite(
    client: httpx.AsyncClient,
    preset_key: str = "deal-desk",
    expect_spa: bool = True,
) -> dict[str, Any]:
    health = await client.get("/health")
    health.raise_for_status()
    health_data = health.json()
    assert health_data["status"] == "ok" and health_data["db_ready"] is True

    spa_ok = False
    if expect_spa:
        for route in ("/", "/app"):
            page = await client.get(route)
            page.raise_for_status()
            assert "text/html" in page.headers.get("content-type", "")
        spa_ok = True

    presets_resp = await client.get("/api/v1/presets")
    presets_resp.raise_for_status()
    presets = presets_resp.json()["presets"]
    preset = next(p for p in presets if p["preset_key"] == preset_key)

    audit_start = await client.post("/api/v1/runs/audit", json={"preset_key": preset_key})
    audit_start.raise_for_status()
    audit_info = audit_start.json()
    await _drain_sse_until_done(client, audit_info["run_id"])

    audit_detail = (await client.get(f"/api/v1/runs/{audit_info['run_id']}")).json()
    assert audit_detail["status"] == "completed", f"Audit failed: {audit_detail.get('error_detail')}"
    version = audit_detail["policy_version"]
    policy_id = audit_info["policy_id"]

    if version["status"] != "CERTIFIED_SAFE":
        rep_start = await client.post("/api/v1/runs/repair", json={"policy_version_id": version["id"]})
        rep_start.raise_for_status()
        rep_info = rep_start.json()
        await _drain_sse_until_done(client, rep_info["run_id"])
        rep_detail = (await client.get(f"/api/v1/runs/{rep_info['run_id']}")).json()
        assert rep_detail["status"] == "completed", f"Repair failed: {rep_detail.get('error_detail')}"
        version = rep_detail["policy_version"]

    assert version["status"] == "CERTIFIED_SAFE"
    cert_resp = await client.get(f"/api/v1/policies/{policy_id}/versions/{version['id']}/certificate")
    cert_resp.raise_for_status()
    assert cert_resp.json()["after_summary"]["total_defects"] == 0

    sample_payload = preset["adversarial_cases"][0]["payload"]
    dec_resp = await client.post(
        f"/api/v1/policies/{policy_id}/decide",
        json={"version_id": version["id"], "payload": sample_payload},
    )
    dec_resp.raise_for_status()
    dec_data = dec_resp.json()
    assert dec_data["z3_verified"] is True

    return {
        "health_ok": True,
        "spa_ok": spa_ok,
        "policy_id": policy_id,
        "certified_version_id": version["id"],
        "certified_safe": True,
        "decide_decision": dec_data["decision"],
        "decide_z3_verified": dec_data["z3_verified"],
        "decide_latency_ms": dec_data["latency_ms"],
    }


async def _main() -> int:
    parser = argparse.ArgumentParser(description="Run AxiomForge E2E incognito smoke suite")
    parser.add_argument("--base-url", required=True, help="Deployed or local base URL")
    parser.add_argument("--preset", default="deal-desk", help="Preset key to test")
    args = parser.parse_args()

    async with httpx.AsyncClient(base_url=args.base_url.rstrip("/"), timeout=120.0) as client:
        result = await run_smoke_suite(client, preset_key=args.preset, expect_spa=True)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(_main()))
