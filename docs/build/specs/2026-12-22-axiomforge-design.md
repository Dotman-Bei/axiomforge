# AxiomForge — Architecture & Design Specification

- **Date:** 2026-12-22
- **Project:** AxiomForge — Neuro-Symbolic Multi-Agent Policy Compiler, Z3 Formal Verifier, Autonomous Policy Mediator & Proof-Carrying Decision API
- **Repository:** `Dotman-Bei/axiomforge`
- **Target Event:** Zyrelyx Global AI Hackathon (`https://zyrelyx-global-ai-hackathon.devpost.com/`)
- **Hard Deadline:** December 31, 2026 @ 4:15 PM GMT+1 (`15:15 UTC` / `10:15 AM EST`)
- **Judging Weights (deduplicated 100%):** `35%` Technical Architecture & Engineering Depth · `25%` Innovation & Originality · `25%` Real-World Utility & Scalability · `15%` Execution & Demo Clarity

---

## 1. System Overview & Architectural Decision

AxiomForge translates plain-English enterprise policies into a declarative, strictly typed **Policy Intermediate Representation (Policy IR)**, compiles that IR deterministically into **Z3 SMT** logic (zero `exec()`/`eval()`), formally proves hidden contradictions, coverage loopholes, shadowed/dead rules, and safety-invariant breaches with concrete counterexample payloads and minimal UNSAT cores, autonomously negotiates minimal verified clause repairs until mathematically certified safe, and exposes a zero-LLM, sub-10ms **Proof-Carrying Decision API** alongside a parallel **Raw-LLM vs. Z3 Ablation Bench**.

### Locked Architectural Decisions

1. **Custom Event-Sourced SQLite DAG + Declarative AST IR + Dual-Mode Z3 Engine (Approach A):**
   - No LangGraph/LangChain wrapper bloat; a transparent, event-sourced `asyncio` DAG runner persisted in SQLite WAL (`policies`, `policy_versions`, `runs`, `run_checkpoints`, `run_events`, `llm_cache`, `decision_audit_log`). Every node transition commits a typed checkpoint before emitting an SSE event.
   - Zero arbitrary code execution (`exec()`/`eval()` prohibited everywhere). All LLM structured outputs validate through Pydantic v2 schemas before reaching the deterministic Z3 compiler.
2. **Single-Origin Production Deployment:**
   - One multi-stage Docker container built remotely on Render or Fly.io (local `docker` CLI is not required for development or tests). FastAPI serves `/api/v1/*`, `/health`, and the built Vite React SPA (`frontend/dist`) from the same origin, eliminating CORS failures in incognito browsers.
3. **Multi-Provider LLM Router with Circuit Breaker & BYOK:**
   - Primary provider: Google Gemini Flash (`GEMINI_API_KEY`, default model `gemini-2.5-flash`, override via `GEMINI_MODEL`).
   - Secondary fallback provider: Groq (`GROQ_API_KEY`, default model `llama-3.3-70b-versatile`, override via `GROQ_MODEL`).
   - Optional per-request BYOK override via `X-LLM-API-Key` and optional `X-LLM-Provider` (`gemini` | `groq`, defaults to `gemini`; any other value rejected with HTTP `400`).
4. **Exact Numeric Precision Parity (SMT ⇄ Runtime):**
   - Incoming `real` literals in IR definitions and `/decide` payloads are parsed via a strict Pydantic `BeforeValidator` (`parse_exact_decimal`) that rejects `bool`, `NaN`, `Infinity`, and `-Infinity`, and converts `int | float | str | Decimal` via `Decimal(str(v))`.
   - All `real` literals and bounds in Z3 are constructed exclusively via `z3.RealVal(format(d, "f"))` (fixed-point decimal string, never scientific notation like `1E-7` and never binary IEEE-754 float values).
   - Runtime `/decide` comparisons for `real` fields use exact `Decimal` arithmetic, matching Z3 boundary semantics (`<`, `<=`, `>`, `>=`, `==`, `!=`) identically.
5. **Unambiguous Formal Certification & Honest Cache Transparency:**
   - A policy version achieves `status = "CERTIFIED_SAFE"` **if and only if** Z3 proves ALL FOUR defect classes are zero:
     `contradictions == 0 AND coverage_gaps == 0 AND invariant_breaches == 0 AND shadowed_rules == 0`.
   - `PolicyMediator` explicitly prunes or merges shadowed/dead rules alongside fixing contradictions, gaps, and invariant breaches, recording every change in its clause-level redline diff.
   - `llm_cache` applies strictly to `mode = "audit"` and keys on `sha256(normalize_policy_text(raw_text))`, where `normalize_policy_text(s)` performs line-ending canonicalization ONLY (`s.replace("\r\n", "\n").replace("\r", "\n")`) and the canonicalized text is stored as `policies.raw_text` so verbatim `AtomicClause.start_char`/`end_char` spans remain exact on cache replays.
   - Cached replays **always** return `cache_hit: true`, `original_run_id`, and `original_created_at` on `POST /api/v1/runs/audit`, `GET /api/v1/runs/{run_id}`, and SSE `run_completed` events.
   - Passing `force_fresh: true`, any fault-injection flag (`inject_formalizer_fault: true` or `inject_primary_timeout: true`), OR a BYOK header (`X-LLM-API-Key`) **bypasses both cache read and cache write**.
6. **Zero-Leak Secret Hygiene & Split Per-IP Rate Limits:**
   - `X-LLM-API-Key` values and any provider error bodies echoing API keys, `Bearer` tokens, `x-goog-api-key` headers, or URL query tokens (`?key=...`) are scrubbed through `sanitize_error_message()` before entering `run_checkpoints.error_detail`, `run_events.payload_json`, `runs.error_detail`, `/ablate` `raw_llm.error`, HTTP error responses, or Python logs.
   - Per-IP token-bucket rate limiting extracts client IP via `resolve_client_ip(request)` (`Fly-Client-IP` → first hop of `X-Forwarded-For` when `AXIOMFORGE_TRUST_PROXY=true` → `request.client.host`) and emits an integer `Retry-After` header on HTTP `429`.
   - Server-funded LLM routes (`POST /api/v1/runs/audit`, `POST /api/v1/runs/repair`, `POST /api/v1/policies/{policy_id}/ablate` without `X-LLM-API-Key`) share the strict `LLM` bucket (`AXIOMFORGE_LLM_RATE_LIMIT_RPM=12`).
   - The zero-LLM `<10ms` `POST /api/v1/policies/{policy_id}/decide` route AND BYOK-authenticated LLM requests (`X-LLM-API-Key` present, spending the caller's own quota) use the higher anti-abuse `DECIDE` bucket (`AXIOMFORGE_DECIDE_RATE_LIMIT_RPM=120`).
7. **Parallel Raw-LLM Ablation:**
   - `POST /api/v1/policies/{policy_id}/ablate` executes Raw-LLM evaluations across 2–3 adversarial payloads concurrently via `asyncio.gather(..., return_exceptions=True)` so side-by-side comparison completes in one LLM round-trip (~1.5–3s).

### Explicit Out-of-Scope Boundaries
- No user accounts, login/SSO walls, multi-tenant auth, or billing.
- No arbitrary Python/Z3 `exec()` or `eval()`.
- No PDF OCR, image ingestion, or third-party SaaS OAuth integrations.
- No blockchain, Solidity smart contracts, or wallet connections.
- No Adaption Labs runtime dependency.
- No hardcoded or fabricated agent traces, fake token counts, or simulated Z3 proofs.

---

## 2. Subsystem Architecture & Boundaries

AxiomForge is decomposed into four cleanly bounded subsystems (plus Step 1.5 `frontend-ui`):

```
dotman-bei/axiomforge
├── backend/
│   ├── pyproject.toml                  # Python 3.12, FastAPI, Pydantic v2, z3-solver, httpx, uvicorn, pytest
│   ├── axiomforge/
│   │   ├── __init__.py
│   │   ├── engine/                     # Subsystem 1: pure deterministic IR + Z3 + evaluator + presets
│   │   │   ├── __init__.py
│   │   │   ├── ir.py                   # Pydantic v2 PolicyIR, DomainField, Expr AST, SafetyInvariant, CompilerDiagnostic
│   │   │   ├── validator.py            # Structural/semantic IR validator -> CompilerDiagnostic list
│   │   │   ├── z3_compiler.py          # Deterministic IR -> Z3 symbols, bounds, RealVal(format(d,"f")) encoder, exact model extraction
│   │   │   ├── verifier.py             # 4 formal proofs: contradictions+UNSAT core, coverage gaps, shadowed rules, invariants
│   │   │   ├── evaluator.py            # Sub-10ms deterministic Decimal/typed evaluator + Z3 point-model proof witness
│   │   │   └── presets.py              # 3 enterprise plain-English presets + curated adversarial edge cases
│   │   └── api/                        # Subsystem 2: SQLite WAL store, LLM router, 4-agent DAG, FastAPI + SSE
│   │       ├── __init__.py
│   │       ├── config.py               # Env-var-only Settings (never hardcodes keys)
│   │       ├── db.py                   # SQLite WAL schema, migrations, CRUD for policies/versions/runs/checkpoints/events/cache/audit
│   │       ├── llm_router.py           # GeminiAdapter, GroqAdapter, BYOK override, circuit breaker, sanitizer, fault hooks
│   │       ├── agents.py               # ClauseExtractor, Formalizer (self-heal), AdversarialVerifier, PolicyMediator (Z3-gated)
│   │       ├── dag_runner.py           # Event-sourced asyncio DAG orchestrator, checkpointing, SSE pub/sub, audit cache
│   │       ├── rate_limit.py           # Dual-bucket per-IP token-bucket limiter + proxy IP resolution + Retry-After
│   │       ├── schemas.py              # Request/response Pydantic DTOs for REST + SSE
│   │       ├── app.py                  # FastAPI routes: /health, /presets, /runs/*, /policies/*, /decide, /ablate
│   │       └── static_spa.py           # Subsystem 4: single-origin SPA mount (frontend/dist) + fallback routing
│   └── tests/                          # Unit + integration pytest suites (100% offline deterministic)
├── frontend/                           # Subsystem 3 (frontend-data) + Step 1.5 (frontend-ui)
│   ├── package.json                    # React 19, TypeScript 5.8 strict, Vite 6, Vitest (zero styling packages here)
│   ├── tsconfig.json
│   ├── vite.config.ts
│   ├── vitest.config.ts
│   └── src/
│       ├── types/api.ts                # Exact TypeScript mirrors of FastAPI DTOs & SSE events
│       ├── lib/
│       │   ├── apiClient.ts            # Typed fetch wrapper + BYOK header plumbing + 429 Retry-After normalization
│       │   ├── curlGenerator.ts        # Copyable curl snippet generator for /decide
│       │   └── clauseHighlight.ts      # Verbatim span slicer + redline diff view-model helpers
│       └── hooks/
│           ├── useByokCredentials.ts   # Memory-only BYOK key/provider state (never localStorage)
│           ├── useRunStream.ts         # EventSource SSE consumer + checkpoint/event reducer
│           ├── usePolicyWorkspace.ts   # Presets, audit/repair orchestration, fault toggles, certificate download
│           ├── useDecisionPlayground.ts# Schema-driven input state, /decide caller, counterexample loader
│           └── useAblationBench.ts     # Parallel Raw-LLM vs Z3 ablation runner hook
├── scripts/
│   └── smoke_e2e.py                    # Subsystem 4: live/local incognito E2E smoke test script
├── Dockerfile                          # Subsystem 4: multi-stage Node 22 + Python 3.12 single-origin build
├── .dockerignore
├── render.yaml                         # Render single-origin Docker deployment blueprint
├── fly.toml                            # Fly.io single-origin deployment config
├── .env.example                        # Env var names + purposes only (zero secret values)
└── README.md                           # Subsystem 4: Schema-locked R5-agent-ai v1 README with third-party disclosures
```

---

## 3. Subsystem 1 (`engine`) — Typed Policy IR, Z3 Verifier & Decision Evaluator

### 3.1 Typed Policy IR (`axiomforge/engine/ir.py`)

- **Exact Numeric Helpers:**
  - `parse_exact_decimal(v: Any) -> Decimal`: rejects `isinstance(v, bool)`, parses via `Decimal(str(v))`, rejects `not d.is_finite()` (`NaN`, `Infinity`, `-Infinity`).
  - `decimal_to_fixed_str(d: Decimal) -> str`: normalizes trailing zeros and returns `format(d, "f")` (guaranteed non-scientific fixed-point decimal string suitable for `z3.RealVal(...)`).
  - `ExactDecimal = Annotated[Decimal, BeforeValidator(parse_exact_decimal)]` serialized to JSON as `float` only? No: serialize `Decimal` to JSON numbers cleanly via Pydantic `PlainSerializer` (`lambda d: int(d) if d == d.to_integral_value() else float(d)` for standard JSON wire compatibility, while *all* Python/Z3 parsing converts every incoming numeric via `Decimal(str(v))` so `float(Decimal("59.99"))` -> `"59.99"` -> `Decimal("59.99")` round-trips identically!).
- **`DomainField`:**
  - `name: str` (`^[a-z][a-z0-9_]{0,63}$`)
  - `field_type: Literal["int", "real", "bool", "enum"]`
  - `description: str`
  - `min_value: int | ExactDecimal | None` (required for `int` and `real`; for `int`, must be exact integer; finite only)
  - `max_value: int | ExactDecimal | None` (required for `int` and `real`; `min_value <= max_value`)
  - `enum_values: list[str] | None` (required, `len >= 2`, unique non-empty strings for `enum`; `None` for other types)
- **`AtomicClause`:**
  - `clause_id: str` (e.g., `"C1"`, `"C2"`)
  - `text: str` (verbatim substring of source policy)
  - `start_char: int`, `end_char: int` (`0 <= start_char < end_char`)
  - `category: Literal["rule", "invariant", "definition", "exception"]`
- **Recursive Condition AST (`Expr`, discriminated union on `kind`):**
  - `AllOf(kind="all_of", items: list[Expr])` (`len >= 1`)
  - `AnyOf(kind="any_of", items: list[Expr])` (`len >= 1`)
  - `Not(kind="not", item: Expr)`
  - `Compare(kind="compare", field: str, op: Literal["==", "!=", "<", "<=", ">", ">="], value: int | ExactDecimal | bool | str)`
  - `InSet(kind="in_set", field: str, values: list[int | str])` (`len >= 1`)
- **`PolicyRule`:**
  - `rule_id: str` (e.g., `"R1"`)
  - `name: str`
  - `source_clause_id: str` (must reference a declared `AtomicClause.clause_id`)
  - `priority: int` (`1..1000`; higher integer = higher precedence; equal priorities share a precedence tier)
  - `condition: Expr`
  - `outcome: str` (must belong to `PolicyIR.outcomes`)
  - `rationale: str`
- **`SafetyInvariant`:**
  - `invariant_id: str` (e.g., `"INV1"`)
  - `name: str`
  - `description: str`
  - `source_clause_id: str | None`
  - `when: Expr` (trigger condition over domain variables)
  - `forbidden_outcomes: list[str]` (non-empty subset of `PolicyIR.outcomes`)
- **`PolicyIR`:**
  - `policy_name: str`
  - `outcomes: list[str]` (non-empty unique strings)
  - `fields: list[DomainField]` (non-empty unique field names)
  - `clauses: list[AtomicClause]` (non-empty unique `clause_id`)
  - `rules: list[PolicyRule]` (non-empty unique `rule_id`)
  - `invariants: list[SafetyInvariant]`

### 3.2 Structural Validator (`axiomforge/engine/validator.py`)

`validate_policy_ir(ir: PolicyIR) -> list[CompilerDiagnostic]` returns deterministic machine-readable diagnostics (`code`, `path`, `message`, `suggestion`) catching:
- Unknown field referenced in `Compare` or `InSet`
- Type/operator mismatch:
  - `bool` rejects ordering ops (`<`, `<=`, `>`, `>=`), requires `bool` value, and is rejected in `InSet`
  - `enum` rejects ordering ops (`<`, `<=`, `>`, `>=`), requires string belonging to `enum_values` in `Compare` and `InSet`
  - `int` rejects `bool`, `str`, or fractional decimals (`Decimal % 1 != 0`) in `Compare` and `InSet`
  - `real` rejects `bool` or non-numeric strings in `Compare`, and is explicitly rejected in `InSet` (use bounded range `Compare` instead)
- Numeric literal outside declared `[min_value, max_value]` domain bounds
- Unknown `outcome` in `PolicyRule` or `forbidden_outcomes` in `SafetyInvariant`
- Unknown `source_clause_id` in `PolicyRule` or `SafetyInvariant`
- Duplicate `field.name`, `rule_id`, `clause_id`, `invariant_id`, or `outcomes` entries

Diagnostics are fed verbatim back into the `Formalizer` agent on compiler self-heal retries.

### 3.3 Deterministic IR → Z3 Translation & Exact Model Extraction (`axiomforge/engine/z3_compiler.py`)

- `int` field → `z3.Int(name)` with domain assertion `z3.And(sym >= int(min_value), sym <= int(max_value))`
- `real` field → `z3.Real(name)` with domain assertion `z3.And(sym >= z3.RealVal(decimal_to_fixed_str(min_value)), sym <= z3.RealVal(decimal_to_fixed_str(max_value)))`
- `bool` field → `z3.Bool(name)`
- `enum` field → `z3.Int(name)` with bijective map `enum_to_int` (`0..len-1`) and `int_to_enum`, plus domain assertion `z3.And(sym >= 0, sym <= len - 1)`
- `Compare` on `real` constructs `z3.RealVal(decimal_to_fixed_str(parse_exact_decimal(expr.value)))` — never IEEE-754 float.
- `InSet` on `int` translates to `z3.Or([sym == int(v) for v in expr.values])`; on `enum` translates to `z3.Or([sym == enum_to_int[v] for v in expr.values])`.
- **`extract_model_payload(model, compiled_schema, constraint_expr=None) -> dict[str, int | float | bool | str]` (Locked Precision Contract):**
  - `int`: `val.as_long()` → Python `int`.
  - `bool`: `z3.is_true(val)` → Python `bool`.
  - `enum`: `int_to_enum[val.as_long()]` → Python `str`.
  - `real`: extracts exact integer `num = val.numerator_as_long()`, `den = val.denominator_as_long()`.
    1. Reduces `num, den` by `math.gcd`. If `den` has only prime factors `2` and `5`, computes the exact terminating `Decimal(num) / Decimal(den)` (100% exact).
    2. Otherwise (repeating rational such as `1/3`), finds a guaranteed finite decimal witness by testing `Decimal(num) / Decimal(den)` rounded to `4`, then `6`, then `8` decimal places against `constraint_expr` (if supplied) using `z3.RealVal(decimal_to_fixed_str(cand))`. If none satisfies a razor-thin open interval, solves a single bounded fallback query constraining `sym * 10000` to an integer (`z3.Exists` avoided via an auxiliary `z3.Int` `q` with `sym == z3.ToReal(q) / z3.RealVal("10000")` at scales `10^4`, `10^6`).
    3. Serializes the resulting finite `Decimal` as `int(d)` if integral else `float(d)` (guaranteed finite decimal round-tripping through `Decimal(str(v))` identically in both Python and JSON).

### 3.4 Four Formal Z3 Proofs (`axiomforge/engine/verifier.py`)

All four proofs execute in-process with `z3.Solver()` (`timeout = 5000ms` per query for DoS protection):

1. **Contradictions (`ContradictionDefect`):**
   - For every pair `(r_i, r_j)` (`i < j`) where `r_i.priority == r_j.priority` AND `r_i.outcome != r_j.outcome`:
   - Check `SAT(domain_bounds ∧ cond_i ∧ cond_j ∧ ∧_{k: priority(k) > r_i.priority} ¬cond_k)`.
   - When `SAT`: extract concrete `counterexample` payload `x*`, then run a tracked Z3 UNSAT-core solver asserting `x == x*` (`RealVal(decimal_to_fixed_str(...))`) plus `assert_and_track(z3.Implies(cond_r, decision == outcome_r), f"rule:{r.rule_id}")` for every rule at tier `r_i.priority`, confirming `s.check() == z3.unsat` and extracting `unsat_core_rule_ids` and `unsat_core_clause_ids`.
2. **Coverage Gaps / Loopholes (`CoverageGapDefect`):**
   - Check `SAT(domain_bounds ∧ ¬(∨_i cond_i))`.
   - Extract up to `max_gap_witnesses = 3` distinct concrete counterexamples using blocking clauses (`z3.Or([sym != model_val for sym in domain_syms])`).
3. **Shadowed / Dead Rules (`ShadowedRuleDefect`):**
   - For each rule `r_i`:
     - First check `UNSAT(domain_bounds ∧ cond_i)` → `reason = "unsatisfiable_condition"`, `masked_by_rule_ids = []`.
     - Else check `UNSAT(domain_bounds ∧ cond_i ∧ ∧_{j: priority(j) > priority(i)} ¬cond_j)` → `reason = "masked_by_higher_priority"`, extracting `masked_by_rule_ids` from a tracked UNSAT core over the higher-priority rules.
4. **Hard Safety-Invariant Breaches (`InvariantBreachDefect`):**
   - For each rule `r_i`, define `fires_i = cond_i ∧ ∧_{j: priority(j) > priority(i)} ¬cond_j`.
   - For each `inv` in `ir.invariants` and each rule `r_i` with `r_i.outcome in inv.forbidden_outcomes`:
     - Check `SAT(domain_bounds ∧ fires_i ∧ inv.when)`.
     - When `SAT`, emit `InvariantBreachDefect(invariant_id, invariant_name, rule_id, clause_id, outcome, counterexample)`.

**Certification Predicate (Locked):**
`is_certified_safe = (len(contradictions) == 0 and len(coverage_gaps) == 0 and len(shadowed_rules) == 0 and len(invariant_breaches) == 0)`
`status = "CERTIFIED_SAFE" if is_certified_safe else "UNSAFE"`

### 3.5 Sub-10ms Proof-Carrying Decision Evaluator (`axiomforge/engine/evaluator.py`)

`evaluate_decision(ir: PolicyIR, payload: dict[str, Any]) -> DecisionResult`:
1. Starts `time.perf_counter_ns()`.
2. Strictly validates `payload` against `ir.fields` (exact types rejecting `bool` for numeric fields, rejecting non-finite numbers, checking `[min_value, max_value]` bounds and `enum_values`, converting `real` inputs via `parse_exact_decimal`). Raises `PayloadValidationError` (mapped to HTTP `422` without writing `decision_audit_log`).
3. Evaluates every `PolicyRule.condition` deterministically in Python (`Decimal` exact comparisons matching Z3 `RealVal(decimal_to_fixed_str(...))`).
4. Selects matched rules at the highest matching `priority`:
   - `0` matches → `decision = "NO_MATCH_COVERAGE_GAP"`, `status = "UNDECIDABLE_GAP"`, `z3_verified = False`.
   - `>1` distinct outcomes tie at highest priority → `decision = "CONFLICT_AMBIGUOUS"`, `status = "CONFLICT"`, `z3_verified = False`, citing all colliding `matched_rule_ids` and `source_clause_ids`.
   - Unique winning outcome → picks deterministic winning rule (`rule_id` lexicographic tie-break if concordant), runs an in-process Z3 point-model verification check asserting `x == payload` (`RealVal(decimal_to_fixed_str(...))`) confirming `cond(winning_rule)` holds, no higher-priority rule fires, and no `SafetyInvariant` forbids `decision` (`~1–4ms` total).
5. Computes deterministic `proof_hash = sha256(canonical_json({ir_sha256, normalized_payload, decision, winning_rule_id, matched_rule_ids, invariants_verified}))`.
6. Returns `DecisionResult(decision, status, winning_rule_id, matched_rule_ids, source_clause_ids, source_clauses, invariants_verified, z3_verified, proof_hash, latency_ms)`.

### 3.6 Built-In Enterprise Policy Presets (`axiomforge/engine/presets.py`)

Three realistic, plain-English enterprise policies (each carrying 3 curated adversarial test cases for the Ablation Bench & Decision Playground):
1. **`deal-desk`** — *Enterprise SaaS Deal-Desk & Margin Governance Policy* (18 clauses; variables: `arr_usd`, `discount_pct`, `gross_margin_pct`, `payment_terms_days`, `customer_tier`, `vp_approved`; outcomes: `AUTO_APPROVE`, `FINANCE_REVIEW`, `VP_ESCALATE`, `HARD_REJECT`; hard invariant: `gross_margin_pct < 60` MUST NOT be `AUTO_APPROVE`).
2. **`credit-underwriting`** — *Commercial Credit Underwriting & Sanctions Policy* (15 clauses; variables: `fico_score`, `dti_pct`, `annual_revenue_usd`, `jurisdiction_risk`, `collateral_ratio_pct`, `existing_client`; outcomes: `APPROVE`, `MANUAL_UNDERWRITE`, `DECLINE`; hard invariant: `jurisdiction_risk == "sanctioned"` MUST NOT be `APPROVE` or `MANUAL_UNDERWRITE`).
3. **`data-access`** — *Regulated Healthcare & Financial Data-Access Policy* (14 clauses; variables: `actor_role`, `data_classification`, `mfa_verified`, `region`, `bulk_export`, `has_baa`; outcomes: `GRANT`, `GRANT_MASKED`, `REQUIRE_DPO`, `DENY`; hard invariant: `data_classification == "PHI" and not mfa_verified` MUST NOT be `GRANT` or `GRANT_MASKED`).

---

## 4. Subsystem 2 (`agents-api`) — Checkpointed DAG, LLM Router & FastAPI Service

### 4.1 SQLite WAL Schema (`axiomforge/api/db.py`)

Configured with `PRAGMA journal_mode=WAL; PRAGMA foreign_keys=ON; PRAGMA busy_timeout=5000;`:
- `policies(id TEXT PK, title TEXT, raw_text TEXT, preset_key TEXT NULL, created_at TEXT)`
- `policy_versions(id TEXT PK, policy_id TEXT FK, version_num INT, status TEXT, clauses_json TEXT, ir_json TEXT, verification_json TEXT, redline_diff_json TEXT NULL, certificate_json TEXT NULL, created_at TEXT)`
- `runs(id TEXT PK, policy_id TEXT FK, policy_version_id TEXT NULL, mode TEXT, status TEXT, content_hash TEXT, cache_hit INT, original_run_id TEXT NULL, original_created_at TEXT NULL, fault_config_json TEXT, total_latency_ms REAL, total_tokens INT, error_detail TEXT NULL, started_at TEXT, finished_at TEXT NULL)`
  - `runs.status` enum: `"running" | "completed" | "failed"`
  - `runs.mode` enum: `"audit" | "repair"`
- `run_checkpoints(id TEXT PK, run_id TEXT FK, node_name TEXT, attempt INT, status TEXT, input_json TEXT, output_json TEXT, provider TEXT NULL, model TEXT NULL, latency_ms REAL, prompt_tokens INT, completion_tokens INT, error_detail TEXT NULL, created_at TEXT)`
- `run_events(seq INTEGER PRIMARY KEY AUTOINCREMENT, run_id TEXT FK, event_type TEXT, payload_json TEXT, created_at TEXT)`
  - `event_type` enum: `"node_started" | "node_retry" | "provider_fallback" | "node_completed" | "verification_complete" | "run_completed" | "run_failed"`
- `llm_cache(content_hash TEXT PRIMARY KEY, snapshot_json TEXT, original_run_id TEXT, original_created_at TEXT)` *(strictly for `mode = "audit"`)*
- `decision_audit_log(id TEXT PK, policy_version_id TEXT FK, input_json TEXT, decision TEXT, proof_hash TEXT, z3_verified INT, latency_ms REAL, created_at TEXT)`

### 4.2 Multi-Provider LLM Router & Secret Sanitizer (`axiomforge/api/llm_router.py`)

- `LLMProvider` protocol (`async def complete_json(system_prompt, user_prompt, timeout_s) -> LLMResponse`) implemented by:
  - `GeminiAdapter`: POST to `https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent` with `responseMimeType: "application/json"`, API key passed strictly via `x-goog-api-key` HTTP header (never URL query string).
  - `GroqAdapter`: POST to `https://api.groq.com/openai/v1/chat/completions` with `response_format: {"type": "json_object"}` and `Authorization: Bearer ...`.
- **Circuit Breaker:** Tracks consecutive failures per provider (`threshold = 3`, `open_seconds = 60.0`). While open, requests route directly to the healthy secondary provider.
- **Secret Sanitizer (`sanitize_error_message`):** Redacts any BYOK key, configured `GEMINI_API_KEY`/`GROQ_API_KEY`, `Bearer <token>`, `x-goog-api-key`, and `?key=<token>` patterns. Applied uniformly to `run_checkpoints.error_detail`, `run_events.payload_json`, `runs.error_detail`, `/ablate` `raw_llm.error`, HTTP error payloads, and logs.
- **BYOK Handling:** When `X-LLM-API-Key` is supplied, validates optional `X-LLM-Provider` (`"gemini" | "groq"`, default `"gemini"`, `400` otherwise), constructs an ephemeral request-scoped adapter without mutating global router state, never logs or stores the key, and bypasses `llm_cache` read & write.
- **Controlled Fault-Injection Hook:** `inject_primary_timeout=True` raises a genuine `ProviderTimeoutError("Injected primary provider timeout for failover verification")` on the first primary LLM attempt of the run, triggering real router failover to the secondary provider (or clean retry recovery if only one provider is configured).

### 4.3 Four-Agent Stateful Orchestration DAG (`axiomforge/api/agents.py`, `dag_runner.py`)

#### Audit DAG (`mode = "audit"`):
1. **Audit Cache Check:** Computes `content_hash = sha256(normalize_policy_text(raw_text))`. If `not force_fresh and not byok_used and not inject_formalizer_fault and not inject_primary_timeout` and `llm_cache` contains `content_hash`: replays the cached verified `PolicyVersion` + `checkpoints` into the new `run_id`, marks `cache_hit = True`, `original_run_id`, and `original_created_at`, emits SSE events ending in `run_completed`, and returns immediately.
2. **`ClauseExtractor`:** Segments canonical `raw_text` into `AtomicClause[]`, `DomainField[]`, `outcomes`, and `SafetyInvariant[]`. Runs a deterministic anchor-alignment post-pass verifying/snapping exact `start_char`/`end_char` spans against `raw_text`. Commits checkpoint + emits `node_completed`.
3. **`Formalizer` (Bounded Self-Heal Loop, `max_attempts = 3`):**
   - Calls LLM router to synthesize full `PolicyIR`.
   - When `inject_formalizer_fault=True` and `attempt == 1`, injects a real structural defect (unknown field reference + out-of-range numeric literal) before `validate_policy_ir(ir)` so real `CompilerDiagnostic` errors trigger retry attempt 2.
   - On diagnostics: commits `status="retrying"` checkpoint, emits `node_retry`, feeds diagnostics verbatim into attempt `attempt + 1`. If exhausted after `max_attempts`, marks run `failed` and emits `run_failed`.
4. **`AdversarialVerifier` (Deterministic Z3 Node):**
   - Runs `verify_policy_ir(ir)` in-process (all 4 formal proofs, zero LLM).
   - If `report.is_certified_safe` is already `True` on v1, mints `FormalProofCertificate` JSON (`before_summary == after_summary`, `redline_diffs = []`); otherwise `certificate_json = None`.
   - Persists `PolicyVersion` (`version_num = 1`), commits checkpoint, emits `verification_complete`.
5. **Completion & Cache Write:**
   - **Strict Guard:** Writes to `llm_cache` ONLY when `not force_fresh and not byok_used and not inject_formalizer_fault and not inject_primary_timeout`.
   - Marks run `completed` and emits `run_completed` with `{ run_id, policy_id, policy_version_id, status, cache_hit, original_run_id, original_created_at }`.

#### Repair DAG (`mode = "repair"` — never uses `llm_cache`):
1. **`PolicyMediator` (Bounded Z3-Gated Certification Loop, `max_attempts = 3`):**
   - Loads source `PolicyVersion` (`ir`, `verification`, `clauses`).
   - Attempt `k`: calls LLM router to synthesize minimal repaired `PolicyIR` + structured `ClauseRedlineDiff[]` (`clause_id`, `action: "modify" | "add" | "prune"`, `original_text`, `proposed_text`, `rationale`, `resolved_defect_ids`) addressing ALL contradictions, coverage gaps, invariant breaches, AND shadowed/dead rules.
   - Runs `validate_policy_ir(repaired_ir)` AND `verify_policy_ir(repaired_ir)`.
   - **Hard Certification Gate:** Exits certified ONLY when `diagnostics == []` AND `report.is_certified_safe == True` (`0` contradictions, `0` coverage gaps, `0` shadowed rules, `0` invariant breaches). Otherwise commits `status="retrying"` checkpoint with remaining diagnostics/counterexamples, emits `node_retry`, and continues up to `max_attempts`.
   - **Success:** Mints `FormalProofCertificate` JSON (`certificate_id`, `policy_id`, `policy_version_id`, `certified_at`, `ir_sha256`, `before_summary`, `after_summary`, `solver_version`, `z3_proof_summary`, `redline_diffs`), persists `PolicyVersion` (`version_num = prev + 1`, `status = "CERTIFIED_SAFE"`), and emits `verification_complete` + `run_completed`.
   - **Exhaustion (`attempt == max_attempts` still uncertified):** Marks run `status = "failed"`, stores sanitized remaining defect summary in `runs.error_detail`, emits `run_failed`, NEVER marks `CERTIFIED_SAFE`, and NEVER mints a certificate.

### 4.4 REST & SSE API Contract (`axiomforge/api/app.py`, `schemas.py`)

| Method & Path | Rate Bucket | Contract & Key Response Fields |
|---|---|---|
| `GET /health` | None | `{ status: "ok", z3_version, db_ready, providers: { gemini_configured, groq_configured }, cache_entries }` |
| `GET /api/v1/presets` | None | `{ presets: PolicyPreset[] }` (3 presets with full text, clause count, domain summary, curated adversarial test cases) |
| `POST /api/v1/runs/audit` | `LLM` (`12/min`, or `DECIDE` `120/min` if BYOK) | Accepts `{ preset_key?, title?, policy_text?, force_fresh?, inject_formalizer_fault?, inject_primary_timeout? }`. Validation: at least one of `preset_key` or non-empty `policy_text` required (`422` if neither; if both, `policy_text` is audited while keeping `preset_key` metadata). Returns `{ run_id, policy_id, status, cache_hit, original_run_id, original_created_at }`. |
| `POST /api/v1/runs/repair` | `LLM` (`12/min`, or `DECIDE` `120/min` if BYOK) | Accepts `{ policy_version_id, inject_primary_timeout? }`. Returns `{ run_id, policy_id, status }`. |
| `GET /api/v1/runs/{run_id}` | None | Full `RunDetail`: run metadata, `status`, `cache_hit`, `original_run_id`, `original_created_at`, ordered `checkpoints[]`, `policy_version?`, `error_detail?`. |
| `GET /api/v1/runs/{run_id}/stream` | None | `text/event-stream` SSE framed as `id: <seq>\nevent: <event_type>\ndata: <json>\n\n`, replaying events `seq > Last-Event-ID` until terminal `run_completed` or `run_failed`. |
| `GET /api/v1/policies/{policy_id}/versions/{version_id}` | None | Full `PolicyVersionDetail` (clauses, IR, verification report, redline diffs, certificate). |
| `GET /api/v1/policies/{policy_id}/versions/{version_id}/certificate` | None | `application/json` attachment `FormalProofCertificate` (`409` if version is not `CERTIFIED_SAFE`). |
| `POST /api/v1/policies/{policy_id}/decide` | `DECIDE` (`120/min`) | Accepts `{ version_id?, payload }`. When `version_id` is omitted, selects latest `CERTIFIED_SAFE` version if present, else latest `version_num` (`404` if none). Invalid payload returns `422` without writing `decision_audit_log`. Valid request returns `DecisionResult` (`<10ms`) and logs audit row. |
| `POST /api/v1/policies/{policy_id}/ablate` | `LLM` (`12/min`, or `DECIDE` `120/min` if BYOK) | Accepts `{ version_id?, cases?: AblationCaseInput[] }`. Version selection matches `/decide`. Default cases when omitted: (1) preset curated cases if `preset_key` matches, else (2) up to 3 Z3 counterexamples from the version's verification report, else (3) 2 deterministic domain-valid boundary/midpoint cases synthesized from `ir.fields`. Runs Raw-LLM calls in parallel via `asyncio.gather(..., return_exceptions=True)` and Z3 evaluator locally. On per-case Raw-LLM failure: `raw_llm.decision = None`, `raw_llm.error = sanitize_error_message(...)`, `agrees = False`, `speedup_ratio = None`. Guard: `speedup_ratio = round(raw_ms / max(z3_ms, 0.01), 2)`. |

---

## Frontend contract

> **Scope Boundary (Step 1 → Step 1.5):** This section defines ONLY routes, state models, data flows, user actions, and exported `frontend-data` hook/client contracts. All visual layout, color palette, typography, spacing, motion, and styling belong strictly to **Step 1.5 (`/frontend-taste`)** and its `frontend-ui` plan.

### Routes (Zero Login Wall)

1. **`/` — Landing Page:**
   - Presents AxiomForge's value proposition, neuro-symbolic architecture summary, and one-click preset launch links routing directly to `/app?preset=<preset_key>` (or `/app` for custom policy entry) with zero login wall.
2. **`/app` — AxiomForge Workbench:**
   - Reads optional `?preset=deal-desk|credit-underwriting|data-access` query parameter to preselect a preset immediately on mount.
   - Coordinates five functional areas consuming `frontend-data` hooks:
     1. **Policy Intake & Controls:** Preset switcher (3 presets), editable plain-English policy input + title, fault-injection switches (`inject_formalizer_fault`, `inject_primary_timeout`), `force_fresh` toggle, `"Audit Policy"` action, and memory-only BYOK input controls (`X-LLM-API-Key`, `X-LLM-Provider: gemini | groq`, clear action).
     2. **Live Multi-Agent Execution Trace:** Subscribes to `/api/v1/runs/{run_id}/stream` via `useRunStream`, exposing ordered checkpoints (`ClauseExtractor`, `Formalizer`, `AdversarialVerifier`, `PolicyMediator`), attempt counters, compiler retry diagnostics, active provider + failover events, per-node `latency_ms`, token counts, and explicit cache provenance data (`cache_hit`, `original_run_id`, `original_created_at`) plus a `"Re-run Fresh (Bypass Cache)"` action.
     3. **Verification Scorecard & Clause Evidence Inspector:** Exposes `status` (`UNSAFE` | `CERTIFIED_SAFE`), counts across all four proof categories (`contradictions`, `coverage_gaps`, `shadowed_rules`, `invariant_breaches`), defect selection state, verbatim policy segments highlighted by `buildHighlightedSegments()` for the selected defect's source clauses, and concrete Z3 counterexample payloads with a `"Send to Decision API"` action.
     4. **Autonomous Mediation, Redline Diff & Formal Certificate:** Exposes `"Auto-Repair & Prove"` action (enabled when `UNSAFE`), before/after scorecard delta from `summarizeScorecardDelta()`, clause-level redline diffs (`action: modify | add | prune`, `original_text`, `proposed_text`, `rationale`, `resolved_defect_ids`), and `"Download Proof Certificate (.json)"` action (enabled when `CERTIFIED_SAFE`).
     5. **Proof-Carrying Decision API Playground & Parallel Ablation Bench:**
        - **Decision Playground:** Schema-driven inputs derived from `activeVersion.ir.fields`, counterexample pre-fill action, `"Evaluate (/decide)"` submission returning `DecisionResult` (`decision`, `latency_ms`, `z3_verified`, `winning_rule_id`, `source_clauses`, `proof_hash`), and copyable `curl` string from `buildDecideCurl()`.
        - **Live Ablation Bench:** `"Run Raw-LLM vs. Z3 Ablation"` action calling `POST /api/v1/policies/{id}/ablate`, exposing per-case Raw-LLM result (`decision`, `reasoning`, `latency_ms`, `provider`, `model`, `error`) paired against Z3 Engine `DecisionResult`, `agrees`, `speedup_ratio`, and aggregate summary metrics.

### Required UI States

- `idle`: presets fetched from `GET /api/v1/presets`, ready to audit.
- `streaming`: SSE open, checkpoints/events updating live.
- `cached_replay`: `cache_hit === true`, exposing `original_run_id`, `original_created_at`, and fresh re-run action.
- `unsafe_audited`: audit completed with ≥ 1 Z3 defect; `"Auto-Repair & Prove"` enabled.
- `repairing`: repair SSE open, showing Z3-gated mediation attempts.
- `certified_safe`: all 4 defect counts == 0; certificate download and verified `/decide` active.
- `rate_limited`: HTTP `429` with `retryAfterSeconds` surfaced and BYOK option available.
- `error`: sanitized error string with retry action; never exposes secret keys.

### Exported `frontend-data` Contract (Consumed by Step 1.5 `frontend-ui`)

- `frontend/src/types/api.ts`: `HealthResponse`, `PolicyPreset`, `AdversarialCase`, `AuditRunRequest`, `RepairRunRequest`, `RunStartResponse`, `RunCheckpoint`, `RunStreamEvent`, `RunDetail`, `DomainField`, `AtomicClause`, `PolicyRule`, `SafetyInvariant`, `PolicyIR`, `ContradictionDefect`, `CoverageGapDefect`, `ShadowedRuleDefect`, `InvariantBreachDefect`, `VerificationReport`, `ClauseRedlineDiff`, `FormalProofCertificate`, `PolicyVersionDetail`, `DecisionRequest`, `DecisionResult`, `AblationCaseInput`, `AblationCaseResult`, `AblationResponse`, `ByokCredentials`.
- `frontend/src/lib/apiClient.ts`: `ApiClient`, `ApiError`, `createApiClient(baseUrl?: string)`.
- `frontend/src/lib/curlGenerator.ts`: `buildDecideCurl(origin: string, policyId: string, payload: Record<string, unknown>, versionId?: string)`.
- `frontend/src/lib/clauseHighlight.ts`: `TextSegment`, `ScorecardDelta`, `buildHighlightedSegments(rawText: string, clauses: AtomicClause[], activeClauseIds: string[])`, `summarizeScorecardDelta(before: VerificationReport, after: VerificationReport)`.
- `frontend/src/hooks/useByokCredentials.ts`: `useByokCredentials()`.
- `frontend/src/hooks/useRunStream.ts`: `useRunStream(runId: string | null, baseUrl?: string)`.
- `frontend/src/hooks/usePolicyWorkspace.ts`: `usePolicyWorkspace(client: ApiClient)`.
- `frontend/src/hooks/useDecisionPlayground.ts`: `useDecisionPlayground(client: ApiClient, policyId: string | null, activeVersion: PolicyVersionDetail | null)`.
- `frontend/src/hooks/useAblationBench.ts`: `useAblationBench(client: ApiClient, policyId: string | null, activeVersion: PolicyVersionDetail | null)`.

---

## 6. Deployment, Security, Third-Party Disclosures & Verification Strategy

### 6.1 Single-Origin Packaging (`deploy-and-docs`)
- `backend/axiomforge/api/static_spa.py` mounts `frontend/dist/assets` at `/assets` and serves `frontend/dist/index.html` for `/` and client-side paths (`/app`, etc.) whenever `frontend/dist/index.html` exists, never shadowing `/api/*`, `/health`, `/docs`, or `/openapi.json`.
- Multi-stage `Dockerfile`:
  - Stage 1 (`node:22-slim`): `npm ci` + `npm run build` → `/app/frontend/dist`.
  - Stage 2 (`python:3.12-slim`): installs Python dependencies from `backend/pyproject.toml`, copies `backend/` and `/app/frontend/dist`, sets `AXIOMFORGE_FRONTEND_DIST=/app/frontend/dist` and `AXIOMFORGE_TRUST_PROXY=true`, and launches via shell-form `CMD` so `${PORT:-8000}` expands at runtime:
    `CMD sh -c "uvicorn axiomforge.api.app:create_app --factory --host 0.0.0.0 --port ${PORT:-8000} --proxy-headers --forwarded-allow-ips='*'"`
- Cloud blueprints: `render.yaml` (Render Docker web service) and `fly.toml` (Fly.io Docker service) with `/health` check and env-var placeholders only.
- **Required Third-Party Disclosures (Zyrelyx `/rules` compliance — embedded in `README.md` `R5-agent-ai v1` and `docs/gates/submission-draft.md`):**
  - **Backend Libraries:** `FastAPI`, `Pydantic v2`, `z3-solver` (Microsoft Z3 Theorem Prover, MIT), `httpx`, `uvicorn`, `pytest`, Python standard library (`sqlite3`, `decimal`, `asyncio`, `hashlib`).
  - **Frontend Libraries:** `React 19`, `TypeScript 5.8`, `Vite 6`, `Vitest` (plus Step 1.5 design tokens / Google Fonts recorded in `docs/design/frontend-reference.md`).
  - **Foundation Models & Public APIs:** Google Gemini (`gemini-2.5-flash` via Google Generative Language API) and Groq (`llama-3.3-70b-versatile` via Groq OpenAI-compatible API).
  - **Container Base Images:** Official `node:22-slim` and `python:3.12-slim`.

### 6.2 Testing Strategy
- **`engine` (pytest, real Z3, zero network):** Precision parity (`Decimal`/`RealVal(format(d, "f"))` + repeating-rational witness check), validator diagnostics, all 4 Z3 proof classes (contradictions + minimal UNSAT core, multi-witness coverage gaps, shadowed/dead rules, invariant breaches), `<10ms` `/decide` witness verification, and preset integrity.
- **`agents-api` (pytest, real SQLite WAL + real Z3 + deterministic `FakeLLMProvider`, zero network):** DB WAL CRUD, secret sanitizer (zero key leak across checkpoints/events/errors/ablate), BYOK cache bypass + rate-bucket routing, proxy IP + `Retry-After` dual-bucket rate limiter, circuit breaker + `inject_primary_timeout` failover, `inject_formalizer_fault` self-heal loop, Z3-gated `PolicyMediator` certification + exhaustion failure path, clean-v1 certificate minting, cache-hit provenance (`cache_hit`, `original_run_id`, `original_created_at`) + `force_fresh` bypass, SSE `id: <seq>` replay, `/decide` validation, and parallel `asyncio.gather` `/ablate`.
- **`frontend-data` (Vitest, mocked `fetch`/`EventSource`, zero network):** `apiClient` BYOK headers + `429 Retry-After`, `curlGenerator`, `clauseHighlight`, `useByokCredentials`, `useRunStream`, `usePolicyWorkspace`, `useDecisionPlayground`, and `useAblationBench`.
- **`deploy-and-docs`:** Offline pytest for SPA static mount + `smoke_e2e.py` tests + packaging checks + `R5-agent-ai v1` README schema conformance check, followed by a **`human_gate: true`** live cloud deployment & incognito E2E verification task.

### 6.3 Environment Variables (Names Only — Zero Secret Values)
- `GEMINI_API_KEY` — Primary Google Gemini API key (required for server-funded live LLM runs)
- `GROQ_API_KEY` — Secondary Groq API key for automatic provider fallback
- `GEMINI_MODEL` — Optional override (default `gemini-2.5-flash`)
- `GROQ_MODEL` — Optional override (default `llama-3.3-70b-versatile`)
- `AXIOMFORGE_DB_PATH` — SQLite database path (default `data/axiomforge.db`)
- `AXIOMFORGE_FRONTEND_DIST` — Built SPA directory (default `../frontend/dist`)
- `AXIOMFORGE_TRUST_PROXY` — Trust `Fly-Client-IP` / `X-Forwarded-For` for per-IP rate limits (default `false` locally, `true` in Docker)
- `AXIOMFORGE_LLM_RATE_LIMIT_RPM` — Per-IP RPM for server-funded LLM routes (default `12`)
- `AXIOMFORGE_DECIDE_RATE_LIMIT_RPM` — Per-IP RPM for `/decide` and BYOK routes (default `120`)
- `PORT` — HTTP listen port (default `8000`)
