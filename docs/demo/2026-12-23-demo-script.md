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
| Upload target | unlisted YouTube — Emmanuel Bamigboye (@Heisbei_) |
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
| 1 | App running — live 24/7 single-origin FastAPI + Vite SPA deployment (systemd + Nginx + TLS) | https://axiomforge.51-20-253-44.sslip.io responds HTTP 200 on /, /app?preset=deal-desk, and /health (`status=ok`, `z3_version=4.16.0`, `gemini_configured=true`, `groq_configured=true`) | ✓ |
| 2 | Demo data — 3 built-in enterprise policy presets seeded in backend (`deal-desk` 18 clauses, `credit-underwriting` 15 clauses, `data-access` 14 clauses) | GET /api/v1/presets returns 3 presets; `/app?preset=deal-desk` preloads 18-clause Deal-Desk policy and 3 curated adversarial edge cases | ✓ |
| 3 | Wallet state — N/A (pure enterprise AI / web SaaS; zero blockchain or wallet interactions) | N/A — `WALLET-ON-CAMERA` is `none` | ✓ |
| 4 | Browser hygiene — fresh history-free headless Chromium context at 1440×810 (`framed`); zero login wall, no auth session file required, BYOK drawer kept closed | Confirm `plan.json` omits `storageState` and BYOK input drawer stays collapsed throughout capture | ✓ |
| 5 | Desktop hygiene — headless Playwright capture only (zero desktop/window capture); `.env` never opened; zero secrets or BYOK keys reachable on screen | Confirm all §3 rows use `driver=recorder` and `git status` excludes `.env` | ✓ |
| 6 | Capture toolchain — Step 2.5 session tollgate card green (Rows 5, 9, 11, 16, 19 PASS; Row 20 verified post-scaffold) | `docs/tollgate/2026-12-22-tollgate.md` (updated 2026-12-23, session `5393d533`) | ✓ |
| 7 | Assets — inline HTML title & outro cards via `cards.mjs` (outro QR for `https://github.com/Dotman-Bei/axiomforge`); live `/hero-monolith.png` on origin; music `off` | GET `/hero-monolith.png` returns HTTP 200 `image/png`; `MUSIC=off` | ✓ |

## 3 — Shot list

| id | title | seconds | visual (route/action/window) | narration cue | driver | wallet verbs | gate assertion | retakes | take |
|---|---|---|---|---|---|---|---|---|---|
| S0 | AxiomForge | 6 | showCard title (`AxiomForge` + neuro-symbolic policy compiler claim) | S0 "AxiomForge compiles plain-English…" | recorder | — | title card visible with project name and claim | 1 | 1 |
| S1 | The Enterprise Policy Problem | 18 | `/` — Oxide-grade landing hero with obsidian Z3 monolith, switch telemetry tabs `Z3 SMT` -> `DECIDE API` -> `DAG`, inspect 4-stage pipeline strip and `0/0/0/0` matrix | S1 "Enterprise deal-desk, credit…" | recorder | — | hero h1, `/hero-monolith.png` loaded (`naturalWidth > 0`), and `DAG` tab selected | 3 | 1 |
| S2 | Neuro-Symbolic Z3 Architecture | 20 | `/` — scroll through `#architecture` Certification Predicate & SQLite WAL chain, `#proofs` 4 Z3 proof schematics, and `#console` layered `FIG. 1` UNSAT-Core drawer; click `deal-desk` preset to `/app?preset=deal-desk` | S2 "Clauses compile into…" | recorder | — | navigated to `/app` with `deal-desk` preset active and 18-clause policy text populated | 3 | 1 |
| S3 | Live 4-Agent Checkpointed Audit | 24 | `/app?preset=deal-desk` `#panel-intake` & `#panel-trace` — show 18-clause Deal-Desk policy & fault-injection switches, check `force_fresh`, click `Audit Policy`, watch live SSE checkpoints (`ClauseExtractor`, `Formalizer`, `AdversarialVerifier`) complete | S3 "Judges can force…" | recorder | — | `#panel-trace` shows 3 completed checkpoints and live SSE event log with `run_completed` | 3 | 2 |
| S4 | Z3 Proved Defects & UNSAT Cores | 24 | `/app?preset=deal-desk` `#panel-verification` — inspect `UNSAFE` scorecard tiles, click proved defects in `FORMAL FINDINGS` to highlight verbatim colliding English clauses and Z3 counterexample JSON, click `Send to Decision API` | S4 "AdversarialVerifier runs Z3…" | recorder | — | `UNSAFE` status pill, `>= 1` highlighted verbatim clause `<mark>`, and counterexample transferred to `#panel-decide` | 3 | 1 |
| S5 | Auto-Repair, Redlines & Proof Certificate | 30 | `/app?preset=deal-desk` `#panel-mediation` — click `Auto-Repair & Prove`, watch Z3-gated `PolicyMediator` resolve all defects (`Before -> 0`), inspect `modify/add/prune` clause redline diffs, confirm `v2 · CERTIFIED_SAFE`, click `Download Proof Certificate (.json)` | S5 "Now for the…" | recorder | — | topbar shows `CERTIFIED_SAFE`, `afterTotal` equals `0`, redline cards visible, and certificate download triggered | 3 | 1 |
| S6 | Sub-10ms Proof-Carrying /decide API | 22 | `/app?preset=deal-desk` `#panel-decide` (`Decision Playground (/decide)` tab) — evaluate counterexample deal via `Evaluate (/decide)`, inspect `Z3 VERIFIED` verdict, `<10ms` latency pill, `proof_hash` SHA-256, cited clauses, and click `Copy curl` | S6 "Certification activates a…" | recorder | — | `Z3 VERIFIED` pill visible, latency pill rendered, `proof_hash` non-empty, and `Copied curl` confirmed | 3 | 1 |
| S7 | Parallel Raw-LLM vs. Z3 Ablation Bench | 24 | `/app?preset=deal-desk` `#panel-decide` — switch to `Raw-LLM vs. Z3 Ablation (/ablate)` tab, click `Run Raw-LLM vs. Z3 Ablation`, inspect Agreement, Avg Raw-LLM ms, Avg Z3 Engine ms, Avg Speedup tiles, and side-by-side case table | S7 "Our ablation bench…" | recorder | — | ablation summary tiles (`Agreement`, `Avg Speedup`) and multi-row comparison table visible | 3 | 1 |
| S8 | AxiomForge — Try It Live | 8 | showCard outro (QR code + `https://github.com/Dotman-Bei/axiomforge` + `Zyrelyx Global AI Hackathon · Live: axiomforge.51-20-253-44.sslip.io`) | S8 "Test AxiomForge live…" | recorder | — | outro card visible with inline SVG QR code and repository URL | 1 | 1 |

## 4 — Narration script

**S0** · words: 10 · planned: 5.8s @ Kokoro 1.06x · tone: crisp executive hook · gloss: AxiomForge → AX-ee-um-forj; Z3 → zee-three
1. AxiomForge compiles plain-English policies into Z3 proofs and verified APIs.

**S1** · words: 33 · planned: 18.0s @ Kokoro 1.06x · tone: authoritative problem framing · gloss: Z3 → zee-three
1. Enterprise deal-desk, credit, and data policies hide contradictions inside dense prose.
2. Raw language models compound that ambiguity with slow, unverified hallucinations.
3. AxiomForge pairs a multi-agent policy compiler with Microsoft Z3 and zero login.

**S2** · words: 48 · planned: 20.0s @ Kokoro 1.0x · tone: architectural precision · gloss: Policy IR → policy eye-are; SQLite WAL → sequel-lite wall; UNSAT → un-sat; SaaS → sass
1. Clauses compile into a declarative Pydantic Policy IR with zero exec or eval.
2. Every step commits an SQLite WAL checkpoint and runs four Z3 proofs.
3. The layered console previews UNSAT-core witnesses before we enter the live workbench.
4. Let us launch the eighteen-clause SaaS Deal-Desk preset in one click.

**S3** · words: 57 · planned: 25.5s @ Kokoro 1.0x · tone: live engineering walkthrough · gloss: ClauseExtractor → clause extractor; Groq → grok
1. Judges can force fresh runs or inject compiler and provider-timeout faults.
2. We enable force-fresh and run a live audit across eighteen clauses.
3. ClauseExtractor aligns verbatim spans while Formalizer validates the AST with self-healing.
4. If Gemini ever stalls, our circuit breaker fails over cleanly to Groq.
5. All three checkpoints complete live, surfacing eleven proved defects in fifty-five milliseconds.

**S4** · words: 45 · planned: 23.8s @ Kokoro 1.0x · tone: forensic clarity · gloss: AdversarialVerifier → adversarial verifier; UNSAT → un-sat
1. AdversarialVerifier runs Z3 over exact fixed-point decimals and flags the policy unsafe.
2. Tracked UNSAT cores highlight the exact colliding English clauses in place.
3. Z3 also synthesizes concrete counterexample deals exposing loopholes and margin breaches.
4. One click sends a proved counterexample straight to the decision API.

**S5** · words: 64 · planned: 28.8s @ Kokoro 1.0x · tone: high-conviction money shot · gloss: PolicyMediator → policy mediator
1. Now for the money shot: we click Auto-Repair and Prove to launch PolicyMediator.
2. It proposes minimal clause redlines that fix priorities, close gaps, and prune dead rules.
3. Z3 re-verifies every candidate patch until all four defect counts reach zero.
4. Version two certifies safe and mints a downloadable JSON Formal Proof Certificate.
5. Eleven defects drop to zero through surgical margin-floor and catch-all redline diffs.

**S6** · words: 37 · planned: 20.2s @ Kokoro 1.0x · tone: crisp runtime proof · gloss: REST → rest; SHA-256 → shah two-fifty-six; curl → kurl
1. Certification activates a zero-LLM REST endpoint for production deal-desk workflows.
2. Evaluating our former loophole deal returns a Z3-verified verdict in under ten milliseconds.
3. Every response cites verbatim clauses, a SHA-256 proof hash, and a copyable curl command.

**S7** · words: 53 · planned: 25.2s @ Kokoro 1.0x · tone: empirical product takeaway · gloss: LLM → el-el-em
1. Our ablation bench tests an unverified raw LLM against AxiomForge concurrently.
2. Raw prompting burns hundreds of milliseconds and risks boundary drift.
3. AxiomForge runs over a hundred times faster with exact Decimal parity.
4. Even when raw provider quotas throttle, Z3 verifies every case in three milliseconds.
5. Enterprises get LLM authoring speed with theorem-proved runtime certainty.

**S8** · words: 13 · planned: 7.3s @ Kokoro 1.06x · tone: confident close · gloss: AxiomForge → AX-ee-um-forj
1. Test AxiomForge live today with zero login.
2. Enterprise policies that prove themselves safe.

## 5 — Assembly plan

Order: S0 (title card) → S1 → S2 → S3 → S4 → S5 → S6 → S7 → S8 (outro card); cards are `showCard` rows in §3. Transitions: hard cuts. Speed-ramps: pure live-LLM waiting intervals in S3 (two ramps, both exactly 3.5×) and S5 (one ramp, exactly 4.5×) carry an on-screen top-right disclosure tag (`SPED UP DURING LIVE LLM WAIT`) while all clicks, SSE checkpoint transitions, and `<10ms` Z3 evaluations play at 1.0×.
Captions: on, sentence-timed (`compose`), bottom frame margin below 1600×900 product box on `#0B0D12` background so neither scene titles, speed-ramp tags, nor captions ever overlap the UI. Music: off. Finish: `finish.py`, −14 LUFS.
Export: 1080p h264, `exports/demo-final.mp4`. Mechanics: `references/demo-stack.md`.

## 6 — QC record

| check | scene(s) | pass/fail | note |
|---|---|---|---|
| money shot visible | S5 | pass | `06-s5-c.jpg` & `s5.png` clearly show `V2 · CERTIFIED_SAFE`, `11 -> 0` defects (`7 / 1` conflicts/breaches, `3` gaps resolved, `SAFE`), `C4 MODIFY` + `C18 ADD` redline diffs, and `Download Proof Certificate (.json)` |
| text legible at 1080p | S0–S8 | pass | `1440×810` scaled into `1600×900` framed box renders crisp headings, monospace tables, SHA-256 proof hashes, and hero monolith across all 27 QC frames |
| captions present + synced | S0–S8 | pass | All 28 sentence-timed captions verified in `exports/captions.en.srt` and QC frames (`01-s0-a.jpg`..`09-s8-b.jpg`) |
| no capture yellow border | S0–S8 | pass | N/A — 100% headless Playwright `recorder` scenes (zero `gfxcapture` scenes) |
| no secret / no address that shouldn't be on screen | S0–S8 | pass | Hard check passed across all 27 QC frames & 9 PNGs: BYOK drawer closed (`SERVER QUOTA`), zero API keys, zero `.env`, zero personal emails or tokens |
| per-scene duration within budget | S0–S8 | pass (residual on S3, S5) | Narration predicted `179.4s` vs `180s` target; S0–S2, S4, S6–S8 match planned seconds within 1.5s; S3 (`33.0s`) and S5 (`54.4s`) include real 1.0x unedited live LLM completion time |
| total duration within ±10% | S0–S8 | residual (`213.6s` = `3:33.6`) | Narration is `179.4s` (`-0.3%` vs `180s`); real 1.0x live LLM execution in S3/S5 brings total to `213.57s` (`+18.6%` vs `180s`, strictly inside Zyrelyx's mandatory `2:00–4:00` cap) |
| audio present, loudness sane | S0–S8 | pass | `I = -14.7 LUFS`, `true peak = -0.8 dBFS` (`input_i = -25.91 LUFS`, `+1.8 dB` post-pass2 trim; 48 kHz AAC 160 kbps, within `-14 ± 1 LU`) |
| pointer visible at every click | S1–S7 | pass | Blue-white `__demo_pointer` ring verified on tabs, toggles, `Audit Policy`, defects, `Auto-Repair & Prove`, `Copy curl`, and ablation table |
| title and captions clear of the product | S0–S8 | pass | `framed` layout places scene title in top margin (`y=20`) and single-line captions in bottom margin (`MarginV=28`) completely clear of `1600×900` viewport |
| narration matches the recorded result | S0–S8 | pass (residual notes on S4, S7) | S6 shows `2.84ms` (`<10ms` verified) & S7 shows `219.54x` avg speedup (`>100x` verified); residual: S4 clicks `Send to Decision API` mid-scene after `05-s4-a.jpg` shows highlighted clauses; S7 Case 2 shows sanitized raw-LLM Gemini 20-RPD `429` beside `2.66ms` Z3 `FINANCE_REVIEW` |
| page errors reviewed (each listed with a verdict) | S0–S8 | pass | `pageErrors: []` (`0` uncaught browser exceptions in `demo/build/recording.json`) |
| failed take | S3 (take 1) | logged (cut out) | `page.waitForFunction: Timeout 95000ms exceeded.` (cut out automatically by `compose.py`; Take 2 succeeded cleanly in `33.0s`) |
| re-render 2 — total duration | S0–S8 | pass | `177.83s` (`2:57.8`) — inside the requested ~2:55–3:10 band and the 2:00–4:00 mandatory window |
| re-render 2 — silencedetect `-35dB` | S0–S8 | pass | `d=1.5s`: zero; `d=1.0s`: zero; `d=0.5s`: 8 intervals of `0.66–0.69s`, each exactly at a scene boundary (scene tail + next scene lead-in) |
| re-render 2 — loudness | S0–S8 | pass | `I = -14.6 LUFS`, `true peak = -0.8 dBFS` |
| re-render 2 — speed-ramps disclosed | S3, S5 | pass | S3: two ramps exactly 3.5x; S5: one ramp exactly 4.5x; each carries a top-right `SPED UP DURING LIVE LLM WAIT` tag (frames verified); real clicks, SSE checkpoint updates, and final completion at 1.0x |
| re-render 2 — captions synced | S0–S8 | pass | `captions.en.srt` (32 cues) generated from the same trimmed per-sentence PCM timeline that is muxed into the video |
| re-render 2 — S4 readability | S4 | pass | `05-s4-a/b.jpg`: UNSAFE scorecard (7/3/0/1) + highlighted verbatim clauses + counterexample JSON stay on screen through sentences 1–3; `Send to Decision API` click + scroll only on sentence 4 |
| re-render 2 — no secrets | S0–S8 | pass | BYOK drawer closed (`SERVER QUOTA`), no keys/emails in any of the 27 re-extracted QC frames |
| re-render 2 — defect fixed during QC | S7 | fixed | first re-render cloned an outro-card frame into S7's tail (recorder/video clock skew); fixed by ending each scene's real footage 0.4s early and holding the last real frame |

## 7 — Publish block

| field | value |
|---|---|
| Upload target + account | unlisted YouTube — Emmanuel Bamigboye (@Heisbei_) |
| Title | AxiomForge — Neuro-Symbolic Policy Compiler & Z3 Verifier (Zyrelyx Global AI Hackathon) |
| Description | AxiomForge compiles plain-English enterprise policies (SaaS deal-desk discounting, commercial credit underwriting, regulated data access) into a declarative Typed Policy IR (zero exec/eval), proves contradictions, coverage gaps, shadowed rules, and safety-invariant breaches in Microsoft Z3 SMT with minimal UNSAT cores and concrete counterexamples, negotiates verified clause redlines until CERTIFIED_SAFE, and serves a sub-10ms Proof-Carrying /decide REST API with a parallel Raw-LLM vs. Z3 Ablation Bench. Live deployment (zero login wall): https://axiomforge.51-20-253-44.sslip.io · Source repository: https://github.com/Dotman-Bei/axiomforge · Disclosures: Built-in synthetic enterprise policy presets (zero customer PII); synthetic voice narration via Kokoro ONNX (af_heart); pure live-LLM waiting spinners accelerated 3.5x in S3 and 4.5x in S5 with on-screen corner badge (all clicks, checkpoint updates, and <10ms Z3 evaluations at 1.0x); music attribution: none (music off). |
| Tags | AxiomForge, Zyrelyx Global AI Hackathon, neuro-symbolic AI, Z3 SMT solver, multi-agent orchestration, formal verification, enterprise AI governance, FastAPI, React |
| Disclosures | Built-in synthetic enterprise policy presets (Enterprise SaaS Deal-Desk & Margin Governance Policy, 18 clauses, zero customer PII); synthetic voice: Kokoro ONNX (af_heart); sped-up footage: pure live-LLM waiting intervals accelerated 3.5x in S3 and 4.5x in S5 with on-screen disclosure tag (all UI interactions and <10ms Z3 evaluations at 1.0x) |
| Visibility | unlisted |
| URL | https://youtu.be/DMIvWty4GEY |
| Verified logged-out | 2026-12-23 |
| Resolves | submission-draft demo video URL |

## 8 — Status ledger

| date | event | by |
|---|---|---|
| 2026-12-23 | scripted | demo-studio |
| 2026-12-23 | approved | user |
| 2026-12-23 | pre-flight verified | demo-studio |
| 2026-12-23 | superseded-edit (tightened §4 narration from 420 to 311 words after measured Kokoro length gate so audio fits 180s target) | demo-studio |
| 2026-12-23 | recorded (9/9 scenes) | demo-studio |
| 2026-12-23 | narrated (kokoro-onnx full, af_heart) | demo-studio |
| 2026-12-23 | assembled | demo-studio |
| 2026-12-23 | finished (I=-14.7 LUFS) | demo-studio |
| 2026-12-23 | QC passed [residuals: 213.6s (3:33.6) total inside 2:00-4:00 cap from real 1.0x LLM latency in S3/S5; S4 scrolls to Panel 05 mid-scene; S7 Case 2 raw-LLM shows sanitized Gemini 20-RPD 429 beside 2.66ms Z3 pass] | demo-studio |
| 2026-12-23 | superseded-edit (watch-gate revision: added 4 bridging lines in S2/S3/S5/S7 and speed-ramped pure LLM wait intervals in S3 3.5x and S5 4.5x with on-screen corner tag to eliminate all silent gaps >= 1.5s) | demo-studio |
| 2026-12-23 | assembled (retime_and_compose.py: real footage, honest speed-ramps, tightened pauses) | demo-studio |
| 2026-12-23 | finished (I=-14.6 LUFS) | demo-studio |
| 2026-12-23 | QC passed [re-render 2: 177.8s; zero silences >= 1.0s; 8 boundary pauses ~0.67s; S7 raw-LLM row still shows sanitized Gemini free-tier 429 beside Z3 pass] | demo-studio |
| 2026-12-23 | watched | user |
| 2026-12-23 | uploaded (https://youtu.be/DMIvWty4GEY) | demo-studio |
