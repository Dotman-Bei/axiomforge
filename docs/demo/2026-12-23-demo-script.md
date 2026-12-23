<!-- demo-script-schema: v2 -->
# AxiomForge — demo script

## 0 — Production card

| field | value |
|---|---|
| Project | AxiomForge |
| Event | Zyrelyx Global AI Hackathon |
| Target length | 3:00 |
| Resolution / fps | 1920×1080 @ 30 |
| Voice | Kokoro |
| Music | off |
| Wallet on camera | none |
| Upload target | unlisted YouTube — user-verified session account |
| Layout | framed · 1440×810 |
| Assembly | compose |
| Schema | v2 |

## 1 — Story & time budget

Prove: In an incognito browser with zero login wall, AxiomForge compiles an 18-clause enterprise SaaS deal-desk policy through a checkpointed 4-agent pipeline into Z3 SMT proofs, pinpoints real contradictions and margin-floor breaches with minimal UNSAT cores and concrete counterexamples, autonomously negotiates redlined clause repairs until Z3 proves 0 defects (`CERTIFIED_SAFE`) with a downloadable Formal Proof Certificate, and serves a sub-10ms Proof-Carrying `/decide` API alongside a live parallel Raw-LLM vs. Z3 Ablation Bench.
Money shot: scene S5.

| criterion | weight | seconds |
|---|---|---|
| Technical Architecture & Engineering Depth | 35% | 63 |
| Innovation & Originality | 25% | 45 |
| Real-World Utility & Scalability | 25% | 45 |
| Execution & Demo Clarity | 15% | 27 |

Judge-tailored emphasis (McKinsey & AI Product Leaders — Carmen Ragg, Sai Santhosh, Kobi Tioro):
- **Governance & Commercial Impact (25% Utility):** Targets universal Fortune 500 policy bottlenecks (SaaS deal-desk margin floors, credit underwriting, regulated data access) with auditable clause redlines, signed JSON proof certificates, and zero-LLM runtime cost.
- **Neuro-Symbolic Engineering Depth (35% Architecture + 25% Innovation):** Declarative Pydantic v2 Policy IR (`zero exec/eval`), SQLite WAL event-sourced checkpoints with live SSE telemetry, compiler-guided self-healing, Gemini-to-Groq circuit-breaker failover, and exact `Decimal` ⇄ `z3.RealVal` boundary parity proven empirically on the live Raw-LLM vs. Z3 Ablation Bench.
- **Frictionless Verification (15% Demo Clarity):** Single-origin HTTPS deployment (`https://axiomforge.51-20-253-44.sslip.io`) tested end-to-end live with zero login wall, zero secrets on screen, and strictly inside Zyrelyx's mandatory 2:00–4:00 window (`~2:56` planned against `3:00` target).

## 2 — Pre-flight — set up before recording

| # | item | how to verify | ✓ |
|---|---|---|---|
| 1 | App running — live 24/7 single-origin FastAPI + Vite SPA deployment (systemd + Nginx + TLS) | https://axiomforge.51-20-253-44.sslip.io responds HTTP 200 on /, /app?preset=deal-desk, and /health (`status=ok`, `z3_version=4.16.0`, `gemini_configured=true`, `groq_configured=true`) | |
| 2 | Demo data — 3 built-in enterprise policy presets seeded in backend (`deal-desk` 18 clauses, `credit-underwriting` 15 clauses, `data-access` 14 clauses) | GET /api/v1/presets returns 3 presets; `/app?preset=deal-desk` preloads 18-clause Deal-Desk policy and 3 curated adversarial edge cases | |
| 3 | Wallet state — N/A (pure enterprise AI / web SaaS; zero blockchain or wallet interactions) | N/A — `WALLET-ON-CAMERA` is `none` | |
| 4 | Browser hygiene — fresh history-free headless Chromium context at 1440×810 (`framed`); zero login wall, no auth session file required, BYOK drawer kept closed | Confirm `plan.json` omits `storageState` and BYOK input drawer stays collapsed throughout capture | |
| 5 | Desktop hygiene — headless Playwright capture only (zero desktop/window capture); `.env` never opened; zero secrets or BYOK keys reachable on screen | Confirm all §3 rows use `driver=recorder` and `git status` excludes `.env` | |
| 6 | Capture toolchain — Step 2.5 session tollgate card green (Rows 5, 9, 11, 16, 19 PASS; Row 20 verified post-scaffold) | `docs/tollgate/2026-12-22-tollgate.md` (updated 2026-12-23, session `5393d533`) | |
| 7 | Assets — inline HTML title & outro cards via `cards.mjs` (outro QR for `https://github.com/Dotman-Bei/axiomforge`); live `/hero-monolith.png` on origin; music `off` | GET `/hero-monolith.png` returns HTTP 200 `image/png`; `MUSIC=off` | |

## 3 — Shot list

| id | title | seconds | visual (route/action/window) | narration cue | driver | wallet verbs | gate assertion | retakes | take |
|---|---|---|---|---|---|---|---|---|---|
| S0 | AxiomForge | 6 | showCard title (`AxiomForge` + neuro-symbolic policy compiler claim) | S0 "AxiomForge compiles plain-English…" | recorder | — | title card visible with project name and claim | 1 | |
| S1 | The Enterprise Policy Problem | 18 | `/` — Oxide-grade landing hero with obsidian Z3 monolith, switch telemetry tabs `Z3 SMT` -> `DECIDE API` -> `DAG`, inspect 4-stage pipeline strip and `0/0/0/0` matrix | S1 "Enterprise deal-desk, credit…" | recorder | — | hero h1, `/hero-monolith.png` loaded (`naturalWidth > 0`), and `DAG` tab selected | 3 | |
| S2 | Neuro-Symbolic Z3 Architecture | 20 | `/` — scroll through `#architecture` Certification Predicate & SQLite WAL chain, `#proofs` 4 Z3 proof schematics, and `#console` layered `FIG. 1` UNSAT-Core drawer; click `Open Live Console` or `deal-desk` preset to `/app?preset=deal-desk` | S2 "AxiomForge compiles English…" | recorder | — | navigated to `/app` with `deal-desk` preset active and 18-clause policy text populated | 3 | |
| S3 | Live 4-Agent Checkpointed Audit | 24 | `/app?preset=deal-desk` `#panel-intake` & `#panel-trace` — show 18-clause Deal-Desk policy & fault-injection switches, check `force_fresh`, click `Audit Policy`, watch live SSE checkpoints (`ClauseExtractor`, `Formalizer`, `AdversarialVerifier`) complete | S3 "Inside the workbench…" | recorder | — | `#panel-trace` shows 3 completed checkpoints and live SSE event log with `run_completed` | 3 | |
| S4 | Z3 Proved Defects & UNSAT Cores | 24 | `/app?preset=deal-desk` `#panel-verification` — inspect `UNSAFE` scorecard tiles, click proved defects in `FORMAL FINDINGS` to highlight verbatim colliding English clauses and Z3 counterexample JSON, click `Send to Decision API` | S4 "Within milliseconds, AdversarialVerifier…" | recorder | — | `UNSAFE` status pill, `>= 1` highlighted verbatim clause `<mark>`, and counterexample transferred to `#panel-decide` | 3 | |
| S5 | Auto-Repair, Redlines & Proof Certificate | 30 | `/app?preset=deal-desk` `#panel-mediation` — click `Auto-Repair & Prove`, watch Z3-gated `PolicyMediator` resolve all defects (`Before -> 0`), inspect `modify/add/prune` clause redline diffs, confirm `v2 · CERTIFIED_SAFE`, click `Download Proof Certificate (.json)` | S5 "Now for the…" | recorder | — | topbar shows `CERTIFIED_SAFE`, `afterTotal` equals `0`, redline cards visible, and certificate download triggered | 3 | |
| S6 | Sub-10ms Proof-Carrying /decide API | 22 | `/app?preset=deal-desk` `#panel-decide` (`Decision Playground (/decide)` tab) — evaluate counterexample deal via `Evaluate (/decide)`, inspect `Z3 VERIFIED` verdict, `<10ms` latency pill, `proof_hash` SHA-256, cited clauses, and click `Copy curl` | S6 "Certification immediately activates…" | recorder | — | `Z3 VERIFIED` pill visible, latency pill rendered, `proof_hash` non-empty, and `Copied curl` confirmed | 3 | |
| S7 | Parallel Raw-LLM vs. Z3 Ablation Bench | 24 | `/app?preset=deal-desk` `#panel-decide` — switch to `Raw-LLM vs. Z3 Ablation (/ablate)` tab, click `Run Raw-LLM vs. Z3 Ablation`, inspect Agreement, Avg Raw-LLM ms, Avg Z3 Engine ms, Avg Speedup tiles, and side-by-side case table | S7 "Finally, our live…" | recorder | — | ablation summary tiles (`Agreement`, `Avg Speedup`) and multi-row comparison table visible | 3 | |
| S8 | AxiomForge — Try It Live | 8 | showCard outro (QR code + `https://github.com/Dotman-Bei/axiomforge` + `Zyrelyx Global AI Hackathon · Live: axiomforge.51-20-253-44.sslip.io`) | S8 "Try AxiomForge live…" | recorder | — | outro card visible with inline SVG QR code and repository URL | 1 | |

## 4 — Narration script

**S0** · words: 12 · planned: 5.0s @ ~2.4 w/s · tone: crisp executive hook · gloss: AxiomForge → AX-ee-um-forj; Z3 → zee-three
1. AxiomForge compiles plain-English enterprise policies into Z3 proofs and sub-ten-millisecond verified decisions.

**S1** · words: 43 · planned: 17.9s @ ~2.4 w/s · tone: authoritative problem framing · gloss: SaaS → sass; Z3 → zee-three
1. Enterprise deal-desk, credit, and compliance policies hide contradictions and margin loopholes inside dense prose.
2. Running raw language models directly over those documents compounds ambiguity with slow, unverified hallucinations.
3. AxiomForge replaces prompt guessing with a neuro-symbolic policy compiler, formal Z3 prover, and zero-login console.

**S2** · words: 52 · planned: 21.7s @ ~2.4 w/s · tone: architectural precision · gloss: Policy IR → policy eye-are; SQLite WAL → sequel-lite wall; SSE → ess-ess-ee
1. AxiomForge compiles English clauses into a declarative Pydantic Policy IR with zero exec or eval.
2. Every transition commits an event-sourced SQLite WAL checkpoint before streaming Server-Sent Events.
3. Four Z3 proofs inspect contradictions, coverage gaps, shadowed rules, and hard safety invariants.
4. Let us launch the eighteen-clause SaaS Deal-Desk policy with zero login friction.

**S3** · words: 57 · planned: 23.8s @ ~2.4 w/s · tone: live engineering walkthrough · gloss: ClauseExtractor → clause extractor; Groq → grok
1. Inside the workbench, judges can force fresh runs or inject compiler and provider-timeout faults.
2. We enable force-fresh and trigger a live multi-agent audit over all eighteen deal-desk clauses.
3. ClauseExtractor aligns verbatim character spans while Formalizer validates the typed AST with compiler self-healing.
4. If Gemini ever stalls, our circuit breaker fails over automatically to Groq without losing checkpoints.

**S4** · words: 56 · planned: 23.3s @ ~2.4 w/s · tone: forensic clarity · gloss: AdversarialVerifier → adversarial verifier; UNSAT → un-sat
1. Within milliseconds, AdversarialVerifier runs Z3 over exact fixed-point decimals and flags the policy unsafe.
2. Tracked UNSAT cores pinpoint the exact colliding English clauses directly inside the source document.
3. Z3 also synthesizes concrete counterexample deals exposing uncovered loopholes and sixty-percent margin invariant breaches.
4. With one click, we load a proved counterexample deal straight into the decision playground.

**S5** · words: 72 · planned: 30.0s @ ~2.4 w/s · tone: high-conviction money shot · gloss: PolicyMediator → policy mediator; SHA-256 → shah two-fifty-six
1. Now for the money shot: we click Auto-Repair and Prove to launch PolicyMediator.
2. The mediator synthesizes minimal clause redlines that modify priorities, close gaps, and prune dead rules.
3. No policy can self-certify; Z3 re-verifies every candidate patch across all four proof classes.
4. Only when contradictions, gaps, shadowed rules, and breaches all hit zero does version two certify safe.
5. Compliance teams immediately download a signed JSON Formal Proof Certificate with SHA-256 IR provenance.

**S6** · words: 53 · planned: 22.1s @ ~2.4 w/s · tone: crisp runtime proof · gloss: REST → rest; curl → kurl
1. Certification immediately activates a zero-LLM REST endpoint for production deal-desk and underwriting workflows.
2. Evaluating our former loophole deal returns a deterministic verdict in under ten milliseconds.
3. Each response carries an in-process Z3 point-model check, verbatim clause citations, and SHA-256 proof hash.
4. Developers can copy the ready-to-run curl command straight into any enterprise microservice.

**S7** · words: 56 · planned: 23.3s @ ~2.4 w/s · tone: empirical product takeaway · gloss: RealVal → real-val
1. Finally, our live ablation bench pits an unverified raw language model against AxiomForge concurrently.
2. Across adversarial boundary cases, raw prompting burns hundreds of milliseconds and risks boundary drift.
3. AxiomForge delivers over one-hundred-times faster decisions with mathematical parity between Decimal and Z3 RealVal.
4. Enterprises get LLM authoring speed at compile time and theorem-proved certainty on every transaction.

**S8** · words: 19 · planned: 7.9s @ ~2.4 w/s · tone: confident close · gloss: AxiomForge → AX-ee-um-forj
1. Try AxiomForge live today with zero login, or inspect the source repository.
2. AxiomForge: enterprise policies that prove themselves safe.

## 5 — Assembly plan

Order: S0 (title card) → S1 → S2 → S3 → S4 → S5 → S6 → S7 → S8 (outro card); cards are `showCard` rows in §3. Transitions: hard cuts.
Captions: on, sentence-timed (`compose`), bottom frame margin below 1600×900 product box on `#0B0D12` background so neither scene titles nor captions ever overlap the UI. Music: off. Finish: `finish.py`, −14 LUFS.
Export: 1080p h264, `exports/demo-final.mp4`. Mechanics: `references/demo-stack.md`.

## 6 — QC record

| check | scene(s) | pass/fail | note |
|---|---|---|---|
| money shot visible | | | |
| text legible at 1080p | | | |
| captions present + synced | | | |
| no capture yellow border | | | N/A unless a gfxcapture scene exists |
| no secret / no address that shouldn't be on screen | | | |
| per-scene duration within budget | | | |
| total duration within ±10% | | | |
| audio present, loudness sane | | | |
| pointer visible at every click | | | |
| title and captions clear of the product | | | |
| narration matches the recorded result | | | |
| page errors reviewed (each listed with a verdict) | | | |

## 7 — Publish block

| field | value |
|---|---|
| Upload target + account | unlisted YouTube — user-verified session account (confirmed live at Stage 8) |
| Title | AxiomForge — Neuro-Symbolic Policy Compiler & Z3 Verifier (Zyrelyx Global AI Hackathon) |
| Description | AxiomForge compiles plain-English enterprise policies (SaaS deal-desk discounting, commercial credit underwriting, regulated data access) into a declarative Typed Policy IR (zero exec/eval), proves contradictions, coverage gaps, shadowed rules, and safety-invariant breaches in Microsoft Z3 SMT with minimal UNSAT cores and concrete counterexamples, negotiates verified clause redlines until CERTIFIED_SAFE, and serves a sub-10ms Proof-Carrying /decide REST API with a parallel Raw-LLM vs. Z3 Ablation Bench. Live deployment (zero login wall): https://axiomforge.51-20-253-44.sslip.io · Source repository: https://github.com/Dotman-Bei/axiomforge · Disclosures: Built-in synthetic enterprise policy presets (zero customer PII); synthetic voice narration via Kokoro ONNX (af_heart); 1.0x real-time live execution (no sped-up footage); music attribution: none (music off). |
| Tags | AxiomForge, Zyrelyx Global AI Hackathon, neuro-symbolic AI, Z3 SMT solver, multi-agent orchestration, formal verification, enterprise AI governance, FastAPI, React |
| Disclosures | Built-in synthetic enterprise policy presets (Enterprise SaaS Deal-Desk & Margin Governance Policy, 18 clauses, zero customer PII); synthetic voice: Kokoro ONNX (af_heart); sped-up footage: none (1.0x real-time live capture) |
| Visibility | unlisted |
| URL | TBD |
| Verified logged-out | TBD |
| Resolves | submission-draft demo video URL |

## 8 — Status ledger

| date | event | by |
|---|---|---|
| 2026-12-23 | scripted | demo-studio |
