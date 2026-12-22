# Project Brief — AxiomForge

- **Date:** 2026-12-22
- **Hackathon:** Zyrelyx Global AI Hackathon (`https://zyrelyx-global-ai-hackathon.devpost.com/`)
- **Hard Deadline:** December 31, 2026 @ 4:15PM GMT+1 (`10:15am EST` / `15:15 UTC`)
- **Project Slug / Repo:** `Dotman-Bei/axiomforge` *(upgraded from `Dotman-Bei/zyrelyx-global-ai-hackathon-2026`; must flip Public at Step 3 before deadline)*
- **Stack Direction:** Python (`FastAPI`, `z3-solver`, `Pydantic`, `SQLite`) + TypeScript/React (Vite/Next.js) — zero blockchain/wallet friction, zero Adaption Labs runtime dependency

---

## Problem

Enterprises govern high-stakes operational decisions — deal-desk discounting, credit underwriting, and regulated data access — with dense natural-language policies that frequently harbor hidden contradictions, shadowed rules, and uncovered edge-case loopholes. Deploying standard LLM agents directly over those documents compounds the risk with stochastic hallucinations and unverifiable decisions, leaving organizations with no automated way to formally prove policy soundness before deployment or guarantee deterministic, auditable enforcement at runtime.

---

## Solution

AxiomForge is a neuro-symbolic multi-agent policy compiler and runtime that translates natural-language enterprise policies into typed Z3 SMT logic, mathematically proves hidden contradictions and loopholes with concrete counterexamples, autonomously negotiates verified repairs, and publishes a sub-10ms Proof-Carrying Decision API.

---

## Must-Have Demo Features

1. **Checkpointed Multi-Agent Policy Compiler & Z3 Formal Verification Loop**
   - Stateful, event-sourced 4-agent orchestration DAG persisted in SQLite with real-time SSE streaming to the web UI (displaying per-node inputs/outputs, latency, token usage, retries, and provider fallback state):
     - **ClauseExtractor Agent:** Segments raw English policy prose into anchored atomic clauses (with verbatim source character spans) and infers a typed domain schema (enums, bounded numerics, booleans).
     - **Formalizer Agent (Bounded Compiler Self-Heal Loop):** Translates atomic clauses into a strict Pydantic-validated **Typed Policy IR** (never arbitrary `exec()` Python code); any schema/type/compiler diagnostic from the deterministic IR-to-Z3 translator feeds back into a bounded self-repair retry loop logged live in the execution trace.
     - **AdversarialVerifier Agent + Real Z3 SMT Engine:** Executes four deterministic mathematical proofs over the compiled Z3 constraints: (a) **Pairwise Contradictions** with minimal UNSAT-core clause localization, (b) **Coverage Gaps / Loopholes** yielding concrete Z3 SAT counterexample JSON payloads that match zero rules, (c) **Shadowed / Dead Rules** that can never fire, and (d) **Hard Safety-Invariant Breaches** (e.g., *"No deal below 60% gross margin may ever be approved"*).
     - **Fault-Tolerance & Recovery Switch:** Interactive toggle allowing incognito judges to inject a controlled Formalizer schema fault or primary-LLM provider timeout mid-run and watch the checkpointed DAG recover cleanly via compiler-guided retry or automatic secondary-provider fallback without losing upstream checkpoints.
2. **Autonomous Policy Mediation, Redline Diff & Formal Certification**
   - Closed-loop **PolicyMediator Agent** that synthesizes minimal Typed Policy IR amendments plus human-readable English redline diffs to resolve every proved contradiction, loophole, and invariant violation while preserving business intent.
   - Cannot mark a run certified until the Z3 Verifier re-runs and mathematically proves **`0 Contradictions · 0 Invariant Breaches · 100% Coverage`**, emitting a downloadable JSON **Formal Proof Certificate** and before/after policy integrity scorecard.
   - Ships with **3 realistic one-click enterprise policy presets** (Enterprise SaaS Deal-Desk & Margin Policy, Credit Underwriting & Sanctions Policy, Regulated Data-Access / Compliance Policy) plus custom plain-English policy input — working immediately in an incognito browser with zero login wall.
3. **Live Proof-Carrying Decision API & Side-by-Side Raw-LLM Ablation Bench**
   - Every Z3-verified policy immediately activates a live callable REST endpoint (`POST /api/v1/policies/{id}/decide`, with interactive tester and copyable `curl` snippet) that evaluates arbitrary structured requests deterministically in `<10ms` and returns the decision alongside a machine-checkable derivation proof citing exact source policy clauses.
   - Includes a one-click **Live Ablation Comparison** executing the exact same adversarial edge-case inputs against both an unverified Raw LLM policy evaluator and AxiomForge's Z3-compiled Decision Engine side-by-side, visually exposing raw LLM latency/inconsistency against deterministic formal proof execution.

---

## Target Track(s) / Bounties

- **Target:** Single open-ended overall competition — **Zyrelyx Global AI Hackathon** (`Machine Learning/AI`, `Open Ended`, `Web`), competing for overall 1st (`Grand Laureate of Autonomous Systems`), 2nd (`Distinguished Systems Architect Award`), and 3rd (`Frontier Innovation Award`).
- **Sub-tracks / Sponsor Bounties:** None exist (`tracks.md`).
- **Adaption Labs Status:** Optional sole sponsor underwriting prize credits only; **explicitly NOT integrated into the core demo path** (`/pricing` returns 404, early `0.0.1` SDK, login-gated app, zero free credits advertised on Devpost).

---

## Published Judging Criteria & Weights

Verbatim from `docs/resources/2026-12-22-zyrelyx-global-ai-hackathon/event.md` *(deduplicated to 100%; live Devpost DOM duplicates item #3 verbatim for a raw 125% sum)*:

1. **Technical Architecture & Engineering Depth — 35%**
   > Evaluates the underlying system design, multi-agent orchestration logic, tool-use reliability, state/memory management, latency optimization, and overall code quality. Judges look for production-grade engineering rather than thin API wrappers.
2. **Innovation & Originality — 25%**
   > Assesses the novelty of the problem-solving approach, creative application of autonomous AI workflows, and differentiation from existing market tools. Highlights projects introducing genuinely new agentic patterns or technical capabilities.
3. **Real-World Utility & Scalability — 25%**
   > Measures practical business or developer impact, commercial viability, security/guardrail readiness, and how effectively the solution can scale to real-world production workloads and enterprise users.
4. **Execution & Demo Clarity — 15%**
   > Evaluates the completeness of the working prototype, user experience, documentation clarity, and the quality of the live deployment and technical walkthrough video demonstrating end-to-end agent execution.

**Named Judges:** Carmen Ragg *(Associate Partner, McKinsey & Company)* · Sai Santhosh *(AI Product Manager and Researcher)* · Kobi Tioro *(AI Product Leader)*.

---

## Why It Wins

- **White-Space Gap (vs. `prior-art.md` & 2026 Agent Winners):**
  - Prior Devpost multi-agent winners cluster into generic workflow automation (*SalesShortcut*, *Energy Agent AI*, *Edu.AI*), visual DAG editors (*Bleach*), or infrastructure/data ops (*Voltaros*, *GreenOps*, *Project Blackbox*). Only *Particle Physics Agent* paired multi-agent orchestration with deterministic symbolic verification — and it remained an academic niche (Feynman diagrams).
  - **AxiomForge** occupies clear white space: a **general-purpose neuro-symbolic enterprise policy compiler, formal Z3 contradiction/loophole prover, closed-loop repair mediator, and zero-hallucination Proof-Carrying Decision API** — combining formal theorem proving with stateful, observable multi-agent fault recovery.
- **Evidence-Bound Judge's-Eye Head-to-Head Edge:**
  - **vs. *Particle Physics Agent*:** Matches symbolic verification rigor while adding a closed-loop compiler-verifier-repair multi-agent state machine + UNSAT-core localization (**35% Architecture edge**), and delivers a decisive win on **25% Real-World Utility & Scalability** by solving a universal Fortune 500 governance/deal-desk/underwriting bottleneck squarely tailored to McKinsey Associate Partner Carmen Ragg and AI product leaders Sai Santhosh & Kobi Tioro.
  - **vs. *Voltaros*:** Wins decisively on **15% Execution & Demo Clarity** and **25% Utility** — every async judge can execute real formal verification, fault recovery, repair mediation, and live API calls directly in an incognito browser without requiring cloud/Kubernetes cluster access.
  - **vs. *Project Blackbox*:** Goes beyond metadata-graph evidence gates by mathematically proving contradictions/loopholes via SMT solving, synthesizing concrete counterexamples and verified policy patches, AND preserving the high-impact **Live Ablation** pattern (Raw LLM vs. Z3-verified engine).
- **Zero Stochastic Demo Fragility:** Unlike prompt-injection demos that can break if an LLM stochastically refuses an attack during async judging, AxiomForge's contradiction discovery, counterexample generation, coverage certification, and `<10ms` runtime decision proofs are 100% mathematical Z3 theorems — guaranteed reproducible on every incognito judge run without faking a single trace.

---

## Demo Money Shot

In an incognito browser with zero login, a judge clicks **"Audit Deal-Desk & Margin Policy (18 Clauses)"**: within ~10 seconds, the live multi-agent DAG streams real clause decomposition, typed IR compilation (with visible compiler-feedback verification and real ms/token telemetry), and Z3 immediately surfaces **3 mathematically proved defects** — highlighting the exact colliding English clauses alongside concrete counterexample deals (`arr=$250,000, discount=32%, payment_terms=Net-90, margin=54%` triggering both `AUTO_APPROVE` and `HARD_REJECT`). The judge clicks **"Auto-Repair & Prove"**: the Mediator Agent negotiates minimal redlined clause patches, Z3 re-verifies in milliseconds and flips the policy badge from **UNSAFE (3 PROVED DEFECTS)** to **Z3 CERTIFIED SAFE (100% Coverage · 0 Contradictions)**, and testing the exact former-loophole deal in the live **Proof-Carrying API vs. Raw LLM Ablation** returns a **4ms formally proved decision** citing exact policy clauses while exposing raw LLM latency and drift.

---

## Out of Scope (Explicit)

- **No authentication / login wall / multi-tenant SSO / billing:** The deployed app MUST work immediately in an incognito/private browser window with zero signup barrier.
- **No arbitrary code execution (`exec()` / `eval()`) of LLM-generated Python/Z3 code:** All LLM output compiles strictly through a declarative Pydantic Typed Policy IR translated deterministically to Z3 constraints (hard security boundary for a public incognito deployment).
- **No PDF OCR, scanned-document ingestion, or enterprise SaaS OAuth integrations** (Salesforce, Jira, Slack, etc.) — policy inputs are clean plain text / Markdown presets and custom user text.
- **No blockchain, Solidity smart contracts, or wallet connections** (zero rubric lift for an AI hackathon; introduces incognito UX friction).
- **No Adaption Labs SDK/API runtime dependency** (optional prize sponsor only; unverified free quota and early `0.0.1` SDK).
- **No hardcoded or fabricated agent traces, fake metrics, or simulated Z3 proofs:** Every Z3 proof, UNSAT core, SAT counterexample, SQLite checkpoint, and LLM call must execute genuinely on the live backend.

---

## Feasibility Notes for the Architect

- **Core Stack & Deterministic Verification Engine:**
  - **Backend:** Python 3.12 + `FastAPI` + `Pydantic v2` + `z3-solver` (MIT-licensed, local in-process SMT proofs in ~5–50ms, ~30MB RAM, zero external solver infrastructure) + `SQLite` (WAL mode, event-sourced run checkpoints, agent telemetry, compiled IR versions, and audit logs).
  - **Frontend:** TypeScript + React + Tailwind CSS (clean enterprise control-plane UI with live SSE execution DAG viewer, source-clause span highlighter, interactive counterexample inspector, redline diff view, live API playground + `curl` generator, and side-by-side Raw-LLM vs. Z3 ablation panel).
  - **No Sponsor SDK Required:** Zero Adaption Labs integration in the critical path (per `docs/resources/2026-12-22-zyrelyx-global-ai-hackathon/sponsors/adaption-labs.md`, Adaption Labs is optional prize infrastructure only).
- **LLM Budget, Multi-Provider Resilience & Incognito Judge Traffic ($0/Low-Cost):**
  - Keep LLM usage ultra-compact (~3–5 structured JSON calls per compile/repair pipeline; `<10ms` zero-LLM execution for all `/decide` API calls once compiled!).
  - Implement a real **multi-provider LLM router with automatic fallback & circuit breaker** (e.g., Google Gemini Flash free tier primary + Groq/OpenRouter secondary fallback configured strictly via environment variables like `GEMINI_API_KEY` / `GROQ_API_KEY`, never hardcoded), plus **optional user BYOK header override** (`X-LLM-API-Key`) and per-IP rate limiting + content-addressed caching of identical immutable verification inputs (with a "Force Fresh Run" toggle so judges can always watch live fresh LLM calls).
  - Note on **Incognito & CORS Compliance:** Serve the built React frontend from the same origin as FastAPI (or configure explicit permissive CORS headers for the deployed frontend origin) and test explicitly in an incognito/private browser window before submission.
- **Typed Policy IR Safety Contract (Critical Architectural Boundary):**
  - Design a clean, expressive, strongly typed JSON Policy IR supporting: typed domain variables (`int`, `float`, `bool`, `enum`), bounded ranges, rule conditions (`and`, `or`, `not`, comparisons `==, !=, <, <=, >, >=`, set membership `in`), explicit rule priority/specificity, outcome enum (`APPROVE`, `REJECT`, `ESCALATE`, `REQUIRE_VP`, etc.), and named safety invariants (`forall` constraints checked by negating into Z3 SAT queries).
  - Include deterministic IR-to-Z3 translation tests covering: contradiction + UNSAT core extraction, coverage-gap SAT counterexample generation, shadowed-rule detection, invariant-breach probing, and runtime single-case decision + proof-trace generation.
- **Deployment Targets (Judge-Ready):**
  - Single-container Dockerized deploy (FastAPI serving API + built static React bundle, or Vercel frontend + Render/Fly.io/Railway Python backend) with health endpoint (`/health`), automated startup DB migration/preset seeding, and verified incognito E2E smoke test.
