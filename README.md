<!-- readme-schema: R5-agent-ai v1 -->
# AxiomForge

Neuro-symbolic multi-agent policy compiler that proves contradictions and loopholes in Z3 SMT, negotiates verified repairs, and serves a sub-10ms Proof-Carrying Decision API.

## Demo

- **Walkthrough Video (2–4 min):** [Watch on YouTube (2:58, Unlisted)](https://youtu.be/DMIvWty4GEY)
- **Live Deployment (Incognito-Ready, Zero Login Wall):** https://axiomforge.51-20-253-44.sslip.io
- **Visual Preview:** [`docs/design/build/landing-desktop.png`](docs/design/build/landing-desktop.png)

![AxiomForge Desktop Preview](docs/design/build/landing-desktop.png)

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
- Primary **Google Gemini Flash** (`gemini-3.5-flash-lite`) with automatic circuit-breaker failover to **Groq** (`openai/gpt-oss-120b`) — demonstrable live via the `inject_primary_timeout` switch.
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
| `GEMINI_MODEL` | `gemini-3.5-flash-lite` | Primary Gemini model identifier |
| `GROQ_MODEL` | `openai/gpt-oss-120b` | Secondary Groq model identifier |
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
- **Pre-Trained Foundation Models & Public APIs:** Google Gemini (`gemini-3.5-flash-lite` via Google Generative Language API) and Groq-hosted open-weight models (`openai/gpt-oss-120b` via Groq OpenAI-compatible API).
- **Container Base Images:** Official Docker Hub `node:22-slim` and `python:3.12-slim`.

## Roadmap

- **Known Hackathon Scope Limits:** No authentication/multi-tenant SSO, no PDF OCR or SaaS OAuth connectors (Salesforce/Jira/Slack), and single-node SQLite WAL persistence.
- **Next Steps:** PostgreSQL + Redis event bus for horizontally scaled multi-tenant deployments, versioned policy GitOps webhook sync, and batched SMT equivalence checks across policy releases.

## License

MIT
