# Deploy & Docs Implementation Plan

**Goal:** Package AxiomForge as a single-origin FastAPI + Vite React Docker container for Render/Fly.io (zero CORS, zero login wall), build an automated incognito E2E smoke test script, author the schema-locked `R5-agent-ai v1` README with Zyrelyx-mandated third-party disclosures, and define the human-gated live cloud deployment verification task.
**Architecture:** FastAPI mounts the compiled `frontend/dist` bundle on the same origin (`backend/axiomforge/api/static_spa.py`) with safe path-traversal checks and non-API fallback to `index.html`. Multi-stage `Dockerfile` (`node:22-slim` -> `python:3.12-slim`) builds cleanly in cloud runners (Render or Fly.io) without requiring local Docker.
**Tech Stack:** Python 3.12+, FastAPI StaticFiles, multi-stage Docker (node:22-slim + python:3.12-slim), Render (`render.yaml`), Fly.io (`fly.toml`), httpx, pytest, PowerShell 5.1 (`R5-agent-ai v1` README check)
**Source spec:** docs/build/specs/2026-12-22-axiomforge-design.md

---

### Task 1: Mount single-origin SPA static bundle in FastAPI

**Files:**
- Create: `backend/axiomforge/api/static_spa.py`
- Modify: `backend/axiomforge/api/app.py`
- Test: `backend/tests/test_static_spa.py`

**Depends on:** agents-api:6
**Effort:** medium
**Provides:** `mount_spa(app: FastAPI, dist_dir: Path) -> bool`
**Requires:** `create_app(settings: Settings | None = None, router: LLMRouter | None = None) -> FastAPI`, `Settings`

- [ ] **Step 1: Write the failing test**
      ```python
      # backend/tests/test_static_spa.py
      from pathlib import Path
      import httpx
      import pytest

      from axiomforge.api.app import create_app
      from axiomforge.api.config import Settings
      from axiomforge.api.static_spa import mount_spa


      @pytest.mark.asyncio
      async def test_single_origin_spa_routes_and_api_404_isolation(tmp_path: Path) -> None:
          dist = tmp_path / "dist"
          assets = dist / "assets"
          assets.mkdir(parents=True)
          (dist / "index.html").write_text("<!doctype html><html><body>AxiomForge SPA</body></html>", encoding="utf-8")
          (assets / "bundle.js").write_text("console.log('ok');", encoding="utf-8")

          settings = Settings(db_path=tmp_path / "spa.db", frontend_dist=dist)
          app = create_app(settings=settings)
          assert callable(mount_spa)

          transport = httpx.ASGITransport(app=app)
          async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
              root = await client.get("/")
              assert root.status_code == 200
              assert "AxiomForge SPA" in root.text

              app_route = await client.get("/app")
              assert app_route.status_code == 200
              assert "AxiomForge SPA" in app_route.text

              asset = await client.get("/assets/bundle.js")
              assert asset.status_code == 200
              assert "console.log" in asset.text

              # Missing /api/* routes MUST remain JSON 404, never SPA index.html
              missing_api = await client.get("/api/v1/does-not-exist")
              assert missing_api.status_code == 404
              assert "AxiomForge SPA" not in missing_api.text

              # /health remains JSON
              health = await client.get("/health")
              assert health.status_code == 200
              assert health.json()["status"] == "ok"
      ```
- [ ] **Step 2: Run to confirm it fails**
      Run: `uv run --project backend pytest backend/tests/test_static_spa.py -v`
      Expected: FAIL — `ModuleNotFoundError: No module named 'axiomforge.api.static_spa'`
- [ ] **Step 3: Minimal implementation**
      Create `backend/axiomforge/api/static_spa.py`, and in `backend/axiomforge/api/app.py` import `mount_spa` from `axiomforge.api.static_spa` and call `mount_spa(app, cfg.frontend_dist)` immediately before `return app` inside `create_app(...)`.
      ```python
      # backend/axiomforge/api/static_spa.py
      from __future__ import annotations

      from pathlib import Path

      from fastapi import FastAPI, HTTPException
      from fastapi.responses import FileResponse
      from fastapi.staticfiles import StaticFiles


      def mount_spa(app: FastAPI, dist_dir: Path) -> bool:
          """Mount built Vite SPA bundle on the same origin without shadowing /api/* or /health."""
          dist_root = Path(dist_dir).resolve()
          index_file = dist_root / "index.html"
          if not index_file.is_file() and Path(dist_dir) == Path("frontend/dist"):
              repo_fallback = (Path(__file__).resolve().parents[3] / "frontend" / "dist").resolve()
              if (repo_fallback / "index.html").is_file():
                  dist_root = repo_fallback
                  index_file = dist_root / "index.html"
          if not index_file.is_file():
              return False

          assets_dir = dist_root / "assets"
          if assets_dir.is_dir():
              app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="spa-assets")

          @app.get("/", include_in_schema=False)
          async def spa_root() -> FileResponse:
              return FileResponse(index_file)

          @app.get("/{full_path:path}", include_in_schema=False)
          async def spa_fallback(full_path: str) -> FileResponse:
              clean = full_path.lstrip("/")
              if (
                  clean == "api"
                  or clean.startswith("api/")
                  or clean in ("health", "docs", "redoc", "openapi.json")
              ):
                  raise HTTPException(status_code=404, detail="Not found")
              candidate = (dist_root / clean).resolve()
              if candidate.is_relative_to(dist_root) and candidate.is_file():
                  return FileResponse(candidate)
              return FileResponse(index_file)

          return True
      ```
      Edit `backend/axiomforge/api/app.py` (add import and call `mount_spa(app, cfg.frontend_dist)` at the end of `create_app`):
      ```python
      # Add import at top of backend/axiomforge/api/app.py:
      from axiomforge.api.static_spa import mount_spa

      # Immediately before `return app` at the end of `create_app(...)`:
      mount_spa(app, cfg.frontend_dist)
      return app
      ```
- [ ] **Step 4: Run to confirm it passes**
      Run: `uv run --project backend pytest backend/tests/test_static_spa.py -v`
      Expected: passed
- [ ] **Step 5: Commit (orchestrator-performed — executor skips this)**
      The orchestrator re-runs the gate, scope-checks the worktree against `Files:`, reviews the diff, and commits exactly those declared paths with the message below. Executors never touch git write commands. This message is the single authored source for `manifest.json`'s `commit` field — the two must match byte-for-byte.
      Message: `feat(deploy-and-docs): mount single-origin SPA static bundle in FastAPI`

---

### Task 2: Author multi-stage Dockerfile, Render/Fly.io blueprints and `.env.example`

**Files:**
- Create: `Dockerfile`
- Create: `.dockerignore`
- Create: `render.yaml`
- Create: `fly.toml`
- Create: `.env.example`
- Test: `backend/tests/test_packaging.py`

**Depends on:** Task 1, frontend-data:5
**Effort:** low
**Model tier:** fast
**Provides:** `Dockerfile`, `render.yaml`, `fly.toml`, `.env.example`
**Requires:** `mount_spa(app: FastAPI, dist_dir: Path) -> bool`, `frontend/package.json`

- [ ] **Step 1: Write the failing test**
      ```python
      # backend/tests/test_packaging.py
      from pathlib import Path


      def test_single_origin_docker_and_cloud_packaging_files() -> None:
          root = Path(__file__).resolve().parents[2]
          dockerfile = (root / "Dockerfile").read_text(encoding="utf-8")
          assert "FROM node:22-slim" in dockerfile
          assert "FROM python:3.12-slim" in dockerfile
          assert "AXIOMFORGE_FRONTEND_DIST=/app/frontend/dist" in dockerfile
          assert "AXIOMFORGE_TRUST_PROXY=true" in dockerfile
          assert "${PORT:-8000}" in dockerfile
          assert "--proxy-headers" in dockerfile
          assert "sh -c" in dockerfile

          render_yaml = (root / "render.yaml").read_text(encoding="utf-8")
          assert "runtime: docker" in render_yaml
          assert "healthCheckPath: /health" in render_yaml
          assert "GEMINI_API_KEY" in render_yaml
          assert "GROQ_API_KEY" in render_yaml

          fly_toml = (root / "fly.toml").read_text(encoding="utf-8")
          assert "internal_port = 8000" in fly_toml
          assert 'path = "/health"' in fly_toml

          env_ex = (root / ".env.example").read_text(encoding="utf-8")
          for var_name in (
              "GEMINI_API_KEY=",
              "GROQ_API_KEY=",
              "AXIOMFORGE_DB_PATH=",
              "AXIOMFORGE_LLM_RATE_LIMIT_RPM=",
              "AXIOMFORGE_DECIDE_RATE_LIMIT_RPM=",
              "AXIOMFORGE_TRUST_PROXY=",
          ):
              assert var_name in env_ex
          # Confirm zero real token prefixes exist in committed config templates
          for text in (dockerfile, render_yaml, fly_toml, env_ex):
              assert "AIza" not in text
              assert "gsk_" not in text
      ```
- [ ] **Step 2: Run to confirm it fails**
      Run: `uv run --project backend pytest backend/tests/test_packaging.py -v`
      Expected: FAIL — `FileNotFoundError` for `Dockerfile`
- [ ] **Step 3: Minimal implementation**
      ```dockerfile
      # Dockerfile
      FROM node:22-slim AS frontend-builder
      WORKDIR /build/frontend
      COPY frontend/package*.json ./
      RUN npm ci
      COPY frontend/ ./
      RUN npm run build

      FROM python:3.12-slim AS runtime
      ENV PYTHONDONTWRITEBYTECODE=1 \
          PYTHONUNBUFFERED=1 \
          AXIOMFORGE_FRONTEND_DIST=/app/frontend/dist \
          AXIOMFORGE_DB_PATH=/app/data/axiomforge.db \
          AXIOMFORGE_TRUST_PROXY=true \
          PORT=8000

      WORKDIR /app
      COPY backend/pyproject.toml /app/backend/pyproject.toml
      COPY backend/axiomforge /app/backend/axiomforge
      RUN pip install --no-cache-dir /app/backend
      COPY --from=frontend-builder /build/frontend/dist /app/frontend/dist
      RUN mkdir -p /app/data

      EXPOSE 8000
      CMD sh -c "uvicorn axiomforge.api.app:create_app --factory --host 0.0.0.0 --port ${PORT:-8000} --proxy-headers --forwarded-allow-ips='*'"
      ```
      ```text
      # .dockerignore
      .git
      .env
      .env.*
      !.env.example
      node_modules
      frontend/node_modules
      frontend/dist
      backend/.venv
      **/__pycache__
      **/*.pyc
      data
      *.db
      *.db-wal
      *.db-shm
      docs
      ```
      ```yaml
      # render.yaml
      services:
        - type: web
          name: axiomforge
          runtime: docker
          dockerfilePath: ./Dockerfile
          plan: free
          healthCheckPath: /health
          envVars:
            - key: GEMINI_API_KEY
              sync: false
            - key: GROQ_API_KEY
              sync: false
            - key: GEMINI_MODEL
              value: gemini-2.5-flash
            - key: GROQ_MODEL
              value: llama-3.3-70b-versatile
            - key: AXIOMFORGE_TRUST_PROXY
              value: "true"
            - key: AXIOMFORGE_LLM_RATE_LIMIT_RPM
              value: "12"
            - key: AXIOMFORGE_DECIDE_RATE_LIMIT_RPM
              value: "120"
      ```
      ```toml
      # fly.toml
      app = "axiomforge-demo"
      primary_region = "iad"

      [build]
        dockerfile = "Dockerfile"

      [env]
        AXIOMFORGE_TRUST_PROXY = "true"
        AXIOMFORGE_LLM_RATE_LIMIT_RPM = "12"
        AXIOMFORGE_DECIDE_RATE_LIMIT_RPM = "120"

      [http_service]
        internal_port = 8000
        force_https = true
        auto_stop_machines = "stop"
        auto_start_machines = true
        min_machines_running = 0

      [[http_service.checks]]
        interval = "30s"
        timeout = "5s"
        grace_period = "15s"
        method = "GET"
        path = "/health"
      ```
      ```dotenv
      # .env.example — Variable names and defaults only (never commit secret values)
      GEMINI_API_KEY=
      GROQ_API_KEY=
      GEMINI_MODEL=gemini-2.5-flash
      GROQ_MODEL=llama-3.3-70b-versatile
      AXIOMFORGE_DB_PATH=data/axiomforge.db
      AXIOMFORGE_FRONTEND_DIST=frontend/dist
      AXIOMFORGE_TRUST_PROXY=false
      AXIOMFORGE_LLM_RATE_LIMIT_RPM=12
      AXIOMFORGE_DECIDE_RATE_LIMIT_RPM=120
      PORT=8000
      ```
- [ ] **Step 4: Run to confirm it passes**
      Run: `uv run --project backend pytest backend/tests/test_packaging.py -v`
      Expected: passed
- [ ] **Step 5: Commit (orchestrator-performed — executor skips this)**
      The orchestrator re-runs the gate, scope-checks the worktree against `Files:`, reviews the diff, and commits exactly those declared paths with the message below. Executors never touch git write commands. This message is the single authored source for `manifest.json`'s `commit` field — the two must match byte-for-byte.
      Message: `chore(deploy-and-docs): add multi-stage Dockerfile, cloud blueprints and .env.example`

---

### Task 3: Implement incognito E2E smoke test script

**Files:**
- Create: `scripts/smoke_e2e.py`
- Test: `backend/tests/test_smoke_e2e.py`

**Depends on:** Task 1
**Effort:** medium
**Provides:** `scripts/smoke_e2e.py`
**Requires:** `create_app(settings: Settings | None = None, router: LLMRouter | None = None) -> FastAPI`, `Settings`, `LLMRouter`, `LLMProvider`, `LLMResponse`

- [ ] **Step 1: Write the failing test**
      ```python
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
      ```
- [ ] **Step 2: Run to confirm it fails**
      Run: `uv run --project backend pytest backend/tests/test_smoke_e2e.py -v`
      Expected: FAIL — `FileNotFoundError` for `scripts/smoke_e2e.py`
- [ ] **Step 3: Minimal implementation**
      ```python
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
      ```
- [ ] **Step 4: Run to confirm it passes**
      Run: `uv run --project backend pytest backend/tests/test_smoke_e2e.py -v`
      Expected: passed
- [ ] **Step 5: Commit (orchestrator-performed — executor skips this)**
      The orchestrator re-runs the gate, scope-checks the worktree against `Files:`, reviews the diff, and commits exactly those declared paths with the message below. Executors never touch git write commands. This message is the single authored source for `manifest.json`'s `commit` field — the two must match byte-for-byte.
      Message: `feat(deploy-and-docs): add incognito E2E smoke test script`

---

### Task 4: Write schema-locked R5-agent-ai README with Zyrelyx third-party disclosures

**Files:**
- Modify: `README.md`

**Depends on:** Task 2, Task 3
**Effort:** medium
**Provides:** `README.md`
**Requires:** `Dockerfile`, `render.yaml`, `fly.toml`, `.env.example`, `scripts/smoke_e2e.py`

- [ ] **Step 1: Write the failing test**
      Verify the current temporary bootstrap `README.md` fails the `R5-agent-ai v1` schema conformance check (missing stamp `<!-- readme-schema: R5-agent-ai v1 -->` and locked heading sequence).
- [ ] **Step 2: Run to confirm it fails**
      Run: `$want = @('# AxiomForge','## Demo','## What it does','## Quickstart','## Built at Zyrelyx Global AI Hackathon','## How the agent works','## Prompts & safety','## Run it','## Tech stack','## Roadmap','## License'); $stamp = '<!-- readme-schema: R5-agent-ai v1 -->'; $lines = Get-Content README.md -Encoding UTF8; $inFence = $false; $got = foreach ($l in $lines) { if ($l -match '^\x60{3}') { $inFence = -not $inFence } elseif (-not $inFence -and $l -cmatch '^#{1,2} ') { $l } }; $ok = ($got.Count -eq $want.Count); if ($ok) { for ($i = 0; $i -lt $want.Count; $i++) { if ($got[$i] -cne $want[$i]) { $ok = $false } } }; if ($ok -and ($lines[0] -ceq $stamp)) { 'PASS' } else { 'FAIL'; exit 1 }`
      Expected: FAIL
- [ ] **Step 3: Minimal implementation**
      Replace `README.md` using schema **`R5-agent-ai v1`** with exact stamp `<!-- readme-schema: R5-agent-ai v1 -->`, exact locked headings in order, `TBD-post-build:` markers in `## Demo`, env-var names only in `## Run it`, and explicit Zyrelyx-required third-party disclosures under `## Tech stack`:
      ````markdown
      <!-- readme-schema: R5-agent-ai v1 -->
      # AxiomForge

      Neuro-symbolic multi-agent policy compiler that proves contradictions and loopholes in Z3 SMT, negotiates verified repairs, and serves a sub-10ms Proof-Carrying Decision API.

      ## Demo

      - **Walkthrough Video (2–4 min):** TBD-post-build:demo-video-url
      - **Live Deployment (Incognito-Ready, Zero Login Wall):** TBD-post-build:live-demo-url
      - **Visual Preview:** TBD-post-build:demo-screenshot

      ## What it does

      Enterprise operational policies — deal-desk discounting, commercial credit underwriting, and regulated data access — routinely contain hidden contradictions, shadowed rules, uncovered edge-case loopholes, and safety-invariant violations buried inside plain English. Running stochastic LLM agents directly over those documents compounds ambiguity with unverified hallucinations.

      AxiomForge compiles natural-language policies through a checkpointed 4-agent DAG into a strictly typed **Policy IR** (zero `exec()`/`eval()`), runs four mathematical **Z3 SMT** proofs to surface minimal UNSAT cores and concrete counterexample payloads, autonomously mediates minimal redlined repairs until mathematically certified safe (`0` contradictions, `0` coverage gaps, `0` shadowed rules, `0` invariant breaches), and exposes a zero-LLM `<10ms` **Proof-Carrying Decision API** with a parallel **Raw-LLM vs. Z3 Ablation Bench**.

      ## Quickstart

      ```bash
      # 1. Configure provider environment variables (copy template, add GEMINI_API_KEY and/or GROQ_API_KEY)
      cp .env.example .env

      # 2. Run backend tests (100% offline deterministic Z3 + SQLite WAL + FastAPI)
      uv run --project backend pytest backend/tests -v

      # 3. Run headless frontend data-layer tests & strict TypeScript verification
      npm --prefix frontend install && npm --prefix frontend run verify

      # 4. Build the single-origin UI bundle and launch FastAPI locally
      npm --prefix frontend run build
      uv run --project backend uvicorn axiomforge.api.app:create_app --factory --host 127.0.0.1 --port 8000
      ```

      Open `http://127.0.0.1:8000` in an incognito browser window (zero login wall), select **"Enterprise SaaS Deal-Desk & Margin Policy"**, click **Audit Policy**, then **Auto-Repair & Prove**, and test the live `<10ms` Proof-Carrying Decision API + Raw-LLM Ablation Bench.

      ## Built at Zyrelyx Global AI Hackathon

      - **Event:** Zyrelyx Global AI Hackathon (`https://zyrelyx-global-ai-hackathon.devpost.com/`)
      - **Competition:** Single open-ended overall competition (`Machine Learning/AI`, `Open Ended`, `Web`)
      - **Built during the event window (Dec 1 – Dec 31, 2026):** All AxiomForge core backend Python modules (`backend/axiomforge/{engine,api}`), Typed Policy IR AST, deterministic Z3 SMT verifier and evaluator, event-sourced SQLite WAL DAG runner, multi-provider LLM router with fault-injection recovery, React/TypeScript frontend, packaging (`Dockerfile`, `render.yaml`, `fly.toml`), and automated E2E smoke test suite (`scripts/smoke_e2e.py`).

      ## How the agent works

      AxiomForge executes an event-sourced 4-node DAG persisted in SQLite WAL (`policies`, `policy_versions`, `runs`, `run_checkpoints`, `run_events`, `llm_cache`, `decision_audit_log`) with live Server-Sent Events (`GET /api/v1/runs/{run_id}/stream`, supporting `Last-Event-ID` reconnect replay):

      1. **`ClauseExtractor`:** Segments plain-English policies into character-span-anchored `AtomicClause` units, infers typed bounded `DomainField` variables (`int`, `real`, `bool`, `enum`), outcomes, and hard `SafetyInvariant` declarations.
      2. **`Formalizer` (Bounded Compiler Self-Heal Loop, max 3 attempts):** Translates anchored clauses into a Pydantic-validated `PolicyIR` JSON AST. Any structural/type/bound diagnostic from `validate_policy_ir()` feeds verbatim into attempt `k+1` (provable live via the `inject_formalizer_fault` judge switch).
      3. **`AdversarialVerifier` (Deterministic Z3 SMT):** Compiles `PolicyIR` using exact fixed-point `z3.RealVal(decimal_to_fixed_str(d))` literals (never IEEE-754 floats) and proves four classes mathematically: pairwise contradictions with minimal UNSAT cores, multi-witness coverage gaps, shadowed/dead rules, and hard safety-invariant breaches.
      4. **`PolicyMediator` (Z3-Gated Certification Loop, max 3 attempts):** Synthesizes minimal `PolicyIR` amendments and plain-English clause redline diffs (`modify`, `add`, `prune`). A version flips to `CERTIFIED_SAFE` and mints a downloadable `FormalProofCertificate` JSON **only** after Z3 independently proves all four defect counts equal `0`.

      ### Multi-Provider Routing & Fault Tolerance
      - Primary **Google Gemini Flash** (`gemini-2.5-flash`) with automatic circuit-breaker failover to **Groq** (`llama-3.3-70b-versatile`) — demonstrable live via the `inject_primary_timeout` switch.
      - Content-addressed audit caching (`llm_cache`) transparently reports `cache_hit`, `original_run_id`, and `original_created_at`, and is bypassed cleanly by `force_fresh`, fault-injection toggles, or BYOK headers.
      - Parallel Raw-LLM vs. Z3 ablation (`POST /api/v1/policies/{id}/ablate`) runs Raw-LLM trials concurrently via `asyncio.gather` against deterministic `<10ms` Z3 proof execution.

      ## Prompts & safety

      - **Zero arbitrary code execution:** LLM outputs never pass through `exec()`, `eval()`, or dynamic Python/Z3 code generation. Every model response must deserialize into the declarative Pydantic `PolicyIR` AST (`AllOf`, `AnyOf`, `Not`, `Compare`, `InSet`) and pass `validate_policy_ir()` before touching Z3.
      - **Exact numeric parity:** Both Z3 solving (`RealVal(format(d, "f"))`) and runtime `/decide` evaluation (`Decimal(str(v))`) reject booleans, `NaN`, and `Infinity`, guaranteeing identical boundary decisions.
      - **BYOK & secret hygiene:** Optional `X-LLM-API-Key` / `X-LLM-Provider` headers stay strictly in browser memory (never `localStorage`), bypass shared `llm_cache`, and are scrubbed alongside upstream `Bearer` / `x-goog-api-key` / `?key=` tokens before reaching SQLite checkpoints, SSE events, error responses, or logs.
      - **Split per-IP rate limiting:** Strict token bucket protects server-funded LLM routes (`/audit`, `/repair`, `/ablate`) with HTTP `429` + `Retry-After`, while the zero-LLM `<10ms` `/decide` endpoint and BYOK traffic use a separate higher ceiling.

      ## Run it

      ### Environment Variables (Names & Purposes Only)

      | Variable | Default | Purpose |
      |---|---|---|
      | `GEMINI_API_KEY` | *(required for primary)* | Google Gemini API key for server-funded LLM runs |
      | `GROQ_API_KEY` | *(optional fallback)* | Groq API key for automatic circuit-breaker failover |
      | `GEMINI_MODEL` | `gemini-2.5-flash` | Primary Gemini model identifier |
      | `GROQ_MODEL` | `llama-3.3-70b-versatile` | Secondary Groq model identifier |
      | `AXIOMFORGE_DB_PATH` | `data/axiomforge.db` | SQLite WAL persistence file path |
      | `AXIOMFORGE_FRONTEND_DIST` | `frontend/dist` | Built single-origin SPA directory mounted by FastAPI |
      | `AXIOMFORGE_TRUST_PROXY` | `false` (`true` in Docker) | Trust `Fly-Client-IP` / `X-Forwarded-For` behind cloud reverse proxies |
      | `AXIOMFORGE_LLM_RATE_LIMIT_RPM` | `12` | Per-IP requests/min cap on server-funded LLM endpoints |
      | `AXIOMFORGE_DECIDE_RATE_LIMIT_RPM` | `120` | Per-IP requests/min cap on zero-LLM `/decide` and BYOK requests |
      | `PORT` | `8000` | HTTP listen port |

      ### Production Container & Smoke Verification

      ```bash
      # Deploy via Render (render.yaml) or Fly.io (fly.toml) using the multi-stage Dockerfile,
      # then verify zero login wall, zero CORS, certification, and <10ms /decide:
      uv run --project backend python scripts/smoke_e2e.py --base-url https://your-deployed-url
      ```

      ## Tech stack

      - **Backend & Symbolic Engine:** Python 3.12, FastAPI, Pydantic v2, `z3-solver` (Microsoft Z3 SMT Theorem Prover), SQLite (WAL mode), `httpx`, `uvicorn`, `pytest`, `pytest-asyncio`
      - **Frontend:** TypeScript 5.8 (`strict`), React 19, Vite 6, Vitest, `@testing-library/react`
      - **Packaging & Hosting:** Single-origin multi-stage Docker (`node:22-slim` + `python:3.12-slim`) targeting Render or Fly.io

      ### Third-Party Libraries, Frameworks & Foundation Models Disclosure

      Per Zyrelyx Global AI Hackathon rules, all third-party open-source packages, public APIs, foundation models, and base images used in AxiomForge are explicitly credited below:

      - **Microsoft Z3 Theorem Prover (`z3-solver`):** MIT-licensed SMT solver powering formal contradiction, UNSAT core, coverage-gap, shadowed-rule, invariant, and runtime point-model verification.
      - **Python Ecosystem:** `FastAPI` (MIT), `Pydantic` v2 (MIT), `uvicorn` (BSD-3-Clause), `httpx` (BSD-3-Clause), `pytest` & `pytest-asyncio` (MIT), Python 3.12 standard library (`sqlite3`, `decimal`, `asyncio`, `hashlib`).
      - **Frontend Ecosystem:** `React` 19 & `ReactDOM` (MIT), `TypeScript` 5.8 (Apache-2.0), `Vite` 6 & `@vitejs/plugin-react` (MIT), `Vitest` & `@testing-library/react` & `jsdom` (MIT), plus open fonts/design tokens recorded in `docs/design/frontend-reference.md`.
      - **Pre-Trained Foundation Models & Public APIs:** Google Gemini (`gemini-2.5-flash` via Google Generative Language API) and Groq-hosted Llama (`llama-3.3-70b-versatile` via Groq OpenAI-compatible API).
      - **Container Base Images:** Official Docker Hub `node:22-slim` and `python:3.12-slim`.

      ## Roadmap

      - **Known Hackathon Scope Limits:** No authentication/multi-tenant SSO, no PDF OCR or SaaS OAuth connectors (Salesforce/Jira/Slack), and single-node SQLite WAL persistence.
      - **Next Steps:** PostgreSQL + Redis event bus for horizontally scaled multi-tenant deployments, versioned policy GitOps webhook sync, and batched SMT equivalence checks across policy releases.

      ## License

      MIT
      ````
- [ ] **Step 4: Run to confirm it passes**
      Run: `$want = @('# AxiomForge','## Demo','## What it does','## Quickstart','## Built at Zyrelyx Global AI Hackathon','## How the agent works','## Prompts & safety','## Run it','## Tech stack','## Roadmap','## License'); $stamp = '<!-- readme-schema: R5-agent-ai v1 -->'; $lines = Get-Content README.md -Encoding UTF8; $inFence = $false; $got = foreach ($l in $lines) { if ($l -match '^\x60{3}') { $inFence = -not $inFence } elseif (-not $inFence -and $l -cmatch '^#{1,2} ') { $l } }; $ok = ($got.Count -eq $want.Count); if ($ok) { for ($i = 0; $i -lt $want.Count; $i++) { if ($got[$i] -cne $want[$i]) { $ok = $false } } }; if ($ok -and ($lines[0] -ceq $stamp)) { 'PASS' } else { 'FAIL'; exit 1 }`
      Expected: PASS
- [ ] **Step 5: Commit (orchestrator-performed — executor skips this)**
      The orchestrator re-runs the gate, scope-checks the worktree against `Files:`, reviews the diff, and commits exactly those declared paths with the message below. Executors never touch git write commands. This message is the single authored source for `manifest.json`'s `commit` field — the two must match byte-for-byte.
      Message: `docs(deploy-and-docs): write schema-locked R5-agent-ai README with third-party disclosures`

---

### Task 5: Deploy single-origin container and verify live incognito URL

**Files:**

**Depends on:** Task 2, Task 3, Task 4
**Effort:** high
**Model tier:** top
**Provides:** `AXIOMFORGE_LIVE_URL`
**Requires:** `Dockerfile`, `render.yaml`, `fly.toml`, `scripts/smoke_e2e.py`

- [ ] **Step 1: Confirm cloud service & secret configuration (HUMAN GATE — never auto-dispatched)**
      Provision the single-origin Docker service on Render (importing `render.yaml`) or Fly.io (`fly launch --config fly.toml --no-deploy`), and set `GEMINI_API_KEY` and `GROQ_API_KEY` exclusively in the host provider's secret manager (never committed to git).
- [ ] **Step 2: Deploy and confirm `/health` responds**
      Trigger the remote cloud Docker build & deploy, export the resulting HTTPS URL as `$env:AXIOMFORGE_LIVE_URL`, and confirm `GET $env:AXIOMFORGE_LIVE_URL/health` returns `"db_ready": true` and at least one configured LLM provider.
- [ ] **Step 3: Open live URL in an incognito/private browser window**
      Verify `/` and `/app` load with zero login wall, zero console errors, and zero CORS errors; run the Deal-Desk preset audit -> Auto-Repair & Prove -> Decision API -> Ablation flow end-to-end.
- [ ] **Step 4: Run automated E2E smoke check against live deployment**
      Run: `uv run --project backend python scripts/smoke_e2e.py --base-url $env:AXIOMFORGE_LIVE_URL`
      Expected: "certified_safe": true
- [ ] **Step 5: Commit (orchestrator-performed — executor skips this)**
      Human-gated deployment verification task (`allow_empty: true`); no repository source files are modified. Record the verified live URL in `docs/gates/submission-draft.md` and `README.md` during Step 3 (`gate-concierge`).
      Message: `chore(deploy-and-docs): verify live single-origin deployment in incognito mode`
