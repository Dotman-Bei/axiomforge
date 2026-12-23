# Devpost Submission Draft — Zyrelyx Global AI Hackathon

- **Portal:** https://zyrelyx-global-ai-hackathon.devpost.com/
- **Public Submission URL (SUBMITTED 2026-12-23):** https://devpost.com/software/axiomforge-b8d9vp
- **Hard Deadline:** December 31, 2026 @ 4:15 PM GMT+1 (`15:15 UTC` / `10:15 AM EST`)
- **Competition:** Single open-ended overall competition (`Machine Learning/AI`, `Open Ended`, `Web`)
- **Prepared:** 2026-12-22 (pre-filled at Architect Stage 4; all post-build links resolved in Steps 2.5 & 3b)

---

## Required Links & Media

- **Project Name:** AxiomForge
- **Tagline (≤ 140 chars):** Neuro-symbolic multi-agent policy compiler that proves contradictions in Z3 SMT, negotiates repairs, and serves a <10ms Proof-Carrying API.
- **Public GitHub Repository URL:** `https://github.com/Dotman-Bei/axiomforge` *(PUBLIC — verified logged-out HTTP 200 on 2026-12-23)*
- **Live Deployed URL (Incognito-Tested):** `https://axiomforge.51-20-253-44.sslip.io` *(24/7 HTTPS, verified incognito 2026-12-23)*
- **Technical Walkthrough Video (YouTube or Vimeo, Public or Unlisted, 2–4 min):** `https://youtu.be/DMIvWty4GEY` *(Unlisted, 2:58, verified logged-out 2026-12-23)*
- **Thumbnail / Cover Screenshot:** `docs/design/build/landing-desktop.png`

---

## Pre-Submission Compliance Checklist (Verbatim Zyrelyx `/resources` & `/rules`)

- [x] **Incognito Live-URL Verification:** Opened `https://axiomforge.51-20-253-44.sslip.io` in a fresh incognito/private browser window; confirmed `/` and `/app` render with **zero login wall**, **zero console/CORS errors**, and end-to-end Deal-Desk preset audit → Auto-Repair & Prove → `1.776 ms` `/decide` succeeded cleanly (`scripts/smoke_e2e.py --base-url https://axiomforge.51-20-253-44.sslip.io` passed with `"certified_safe": true`).
- [x] **Repository Public & Working `README.md`:** Confirmed `https://github.com/Dotman-Bei/axiomforge` is **Public** (logged-out HTTP 200, `private: False`); `README.md` post-build links resolved, cover image HTTP 200, and complete third-party disclosures verified (`R5-agent-ai v1` schema `PASS`).
- [x] **Demo Video Visibility & Length:** Confirm YouTube/Vimeo video is **Public** or **Unlisted** (not Private), duration strictly **2–4 minutes**, showing real live end-to-end execution (no mockups or fabricated traces). *(Verified 2026-12-23: `https://youtu.be/DMIvWty4GEY` — Unlisted, 2:58 / 178s, `playability: "OK"`, `isPrivate: false` logged-out)*
- [x] **Original Build Window:** Confirmed all core application code, agent orchestration logic, Z3 compiler/verifier, and UI were written during Dec 22–23, 2026 (strictly inside Dec 1 – Dec 31, 2026).
- [x] **Eligibility & Final Submission (`Gate 8`):** Submitted by user (`@Heisbei`) on 2026-12-23 (`5/5 steps done`, `SUBMITTED TO Zyrelyx Global AI Hackathon`, `Current File: axiomforge-source.zip`, public page `https://devpost.com/software/axiomforge-b8d9vp`).

---

## Devpost Written Summary (Architecture, Innovation, Utility & Setup)

### Inspiration & Problem
High-stakes enterprise policies — SaaS deal-desk discounting, commercial credit underwriting, and regulated PHI/PII data access — live in dense plain-English documents packed with hidden contradictions, shadowed/dead rules, uncovered edge-case loopholes, and safety-invariant violations. Deploying standard LLM agents directly over those policies compounds human ambiguity with stochastic hallucinations and unverifiable decisions.

### What AxiomForge Does
AxiomForge is a **neuro-symbolic multi-agent policy compiler and proof-carrying decision runtime**:
1. **Checkpointed 4-Agent Compilation & Self-Heal Loop:** `ClauseExtractor` anchors verbatim English spans and infers bounded domain variables (`int`, `real`, `bool`, `enum`) plus hard safety invariants; `Formalizer` translates clauses into a strict Pydantic-validated **Typed Policy IR** (zero `exec()`/`eval()`) inside a bounded compiler-feedback self-heal loop backed by SQLite WAL checkpoints and live SSE telemetry.
2. **Mathematical Z3 Formal Verification (`AdversarialVerifier`):** Compiles the Typed Policy IR into exact Z3 SMT constraints (`z3.RealVal(format(d, "f"))` fixed-point precision — never binary IEEE-754 floats) and mathematically proves four defect classes:
   - **Pairwise Contradictions** with minimal **UNSAT-core** clause localization and concrete SAT witness deals
   - **Coverage Gaps / Loopholes** yielding concrete SAT counterexample JSON payloads matching zero rules
   - **Shadowed / Dead Rules** with masking-rule UNSAT cores
   - **Hard Safety-Invariant Breaches** (e.g., *"No deal below 60% gross margin may ever auto-approve"*)
3. **Autonomous Mediation & Formal Certification (`PolicyMediator`):** Synthesizes minimal Policy IR amendments and human-readable clause redline diffs (`modify`, `add`, `prune`). A policy cannot reach `CERTIFIED_SAFE` or mint a downloadable JSON **Formal Proof Certificate** until Z3 independently proves **`0 Contradictions · 0 Coverage Gaps · 0 Shadowed Rules · 0 Invariant Breaches`**.
4. **Zero-LLM `<10ms` Proof-Carrying Decision API & Parallel Raw-LLM Ablation Bench:** Every compiled policy exposes `POST /api/v1/policies/{id}/decide`, combining exact `Decimal` evaluation with in-process Z3 point-model verification and SHA-256 derivation proof hashes citing verbatim English clauses. Judges can also fire a one-click parallel `asyncio.gather` ablation comparing an unverified Raw LLM against AxiomForge's Z3-compiled engine side-by-side.

### Technical Architecture & Production Guardrails
- **Event-Sourced SQLite WAL State Machine:** Every agent transition commits typed checkpoints (`policies`, `policy_versions`, `runs`, `run_checkpoints`, `run_events`, `llm_cache`, `decision_audit_log`) before emitting `id: <seq>` SSE events supporting `Last-Event-ID` reconnect replay.
- **Interactive Fault Tolerance & Multi-Provider Failover:** Primary **Google Gemini Flash** (`gemini-3.5-flash-lite`) with sliding-window circuit-breaker failover to **Groq** (`openai/gpt-oss-120b`), demonstrable live via interactive judge fault switches (`Inject Formalizer Fault` and `Inject Primary Timeout`).
- **Honest Caching, BYOK Hygiene & Split Rate Limits:** Content-addressed audit caching transparently surfaces `cache_hit`, `original_run_id`, and `original_created_at` alongside a `"Force Fresh LLM Run"` switch. Optional memory-only BYOK headers (`X-LLM-API-Key` / `X-LLM-Provider`) bypass shared cache and are scrubbed alongside upstream tokens from all checkpoints, SSE events, errors, and logs. Dual-bucket per-IP rate limiting protects server-funded LLM routes while keeping `<10ms` `/decide` highly responsive.
- **Single-Origin Incognito Packaging:** Multi-stage Docker (`node:22-slim` → `python:3.12-slim`) mounts the Vite React SPA inside FastAPI on the same origin for zero CORS errors and zero login friction.

### How to Test / Run Locally
```bash
cp .env.example .env  # set GEMINI_API_KEY and/or GROQ_API_KEY
uv run --project backend pytest backend/tests -v
npm --prefix frontend install && npm --prefix frontend run verify && npm --prefix frontend run build
uv run --project backend uvicorn axiomforge.api.app:create_app --factory --host 127.0.0.1 --port 8000
```
Open `http://127.0.0.1:8000` in an incognito browser, launch **Enterprise SaaS Deal-Desk & Margin Policy**, click **Audit Policy** → **Auto-Repair & Prove** → **Test in Decision API** → **Run Raw-LLM vs. Z3 Ablation**.

---

## Built With (Devpost Tags)
`python`, `fastapi`, `pydantic`, `z3-solver`, `sqlite`, `typescript`, `react`, `vite`, `docker`, `google-gemini`, `groq`, `server-sent-events`

---

## Third-Party Components, APIs & Foundation Models Disclosure (Verbatim Rule Compliance)
All third-party open-source packages, public APIs, pre-trained foundation models, and container base images used in AxiomForge are explicitly credited below (and mirrored in `README.md`):
- **SMT Solver:** Microsoft Z3 Theorem Prover (`z3-solver`, MIT)
- **Backend Libraries:** `FastAPI` (MIT), `Pydantic` v2 (MIT), `uvicorn` (BSD-3-Clause), `httpx` (BSD-3-Clause), `pytest` & `pytest-asyncio` (MIT), Python 3.12 standard library (`sqlite3`, `decimal`, `asyncio`, `hashlib`)
- **Frontend Libraries:** `React` 19 & `ReactDOM` (MIT), `TypeScript` 5.8 (Apache-2.0), `Vite` 6 & `@vitejs/plugin-react` (MIT), `Vitest` & `@testing-library/react` & `jsdom` (MIT), plus open fonts/design tokens recorded in `docs/design/frontend-reference.md`
- **Foundation Models & Public APIs:** Google Gemini (`gemini-3.5-flash-lite` via Google Generative Language API) and Groq (`openai/gpt-oss-120b` via Groq API)
- **Container Base Images:** Official Docker Hub `node:22-slim` and `python:3.12-slim`
- **Note on Adaption Labs:** Not integrated into the runtime path (optional prize infrastructure sponsor only).
