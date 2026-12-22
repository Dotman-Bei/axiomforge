# Campaign Runsheet — Zyrelyx Global AI Hackathon (2026)

## Event / Project
- **Event:** Zyrelyx Global AI Hackathon
- **Project:** **AxiomForge** — Neuro-symbolic multi-agent policy compiler, Z3 formal contradiction prover, and proof-carrying decision API
- **Portal:** https://zyrelyx-global-ai-hackathon.devpost.com/
- **Hard Deadline:** December 31, 2026 @ 4:15PM GMT+1 (`10:15am EST` / `15:15 UTC`) — **~8d 18h remaining** (as of 2026-12-22 22:13 GMT+1)
- **Judging (async):** January 1 @ 4:30AM – January 8 @ 12:30PM GMT+1 · **Winners:** January 9 @ 4:30AM GMT+1
- **Prize Structure (VERIFIED VERBATIM — CRITICAL):**
  - Badges say `$15,000 in cash` (`$7,000 / $5,000 / $3,000`), **but verbatim footnote confirms awards are Adaption Labs platform credits/licenses, NOT withdrawable cash** (`*Allocated as live enterprise infrastructure keys, API credits, and active licenses...`).
  - Allocated **per team member (up to 4 members)**: 1st `$1,750` · 2nd `$1,250` · 3rd `$750` per member (solo max = 1/4 of headline).
- **Eligibility (VERIFIED VERBATIM — GO/NO-GO):**
  - Overview sidebar: **Students only**, above legal age of majority, companies/orgs excluded, excludes **Brazil, Crimea, Cuba, Iran, North Korea, Quebec, Russia**.
  - `/rules` omits these clauses; Discussion `#46262` unanswered (`0 comments`). Organizer contact: `zyrelyx@gmail.com`.
- **Judging Rubric (VERIFIED VERBATIM — deduplicated 100%):**
  - `35%` Technical Architecture & Engineering Depth
  - `25%` Innovation & Originality
  - `25%` Real-World Utility & Scalability *(duplicated twice in live Devpost DOM; raw sum 125%)*
  - `15%` Execution & Demo Clarity
- **Mandatory Deliverables:** Live incognito-tested URL (no auth wall / CORS errors) · **Public** GitHub repo + working `README.md` + third-party disclosures · **2–4 min** YouTube/Vimeo video (`Public`/`Unlisted`) · Devpost architecture/setup write-up.

## Canonical Repo
- **Repo:** `Dotman-Bei/axiomforge` *(private — must flip **public** at Step 3 closing before deadline)*
- **URL:** https://github.com/Dotman-Bei/axiomforge
- **Local Path:** `c:\Users\bamig\Documents\VIBE CODE\Heisbei Builds\zyrelyx-global-ai-hackathon-2026`
- **HEAD:** `6d605c0` (22/29 tasks complete, zero retries, clean working tree)

## Build Progress (Step 2 — 22/29 Green @ `6d605c0`)
- **`engine:1..7`:** **DONE** (7/7 — `z3 4.16.0`, typed IR, validator, compiler, verifier, evaluator, presets)
- **`agents-api:1..6`:** **DONE** (6/6 — SQLite WAL, multi-provider router, 4 agents, DAG runner, rate limit, FastAPI app)
- **`frontend-data:1..5`:** **DONE** (5/5 — typed API, client, lib, BYOK+SSE stream, hooks; `verify`: 5 files / 10 passed, `tsc --noEmit` exit 0)
- **`deploy-and-docs:1..4`:** **DONE** (4/4 — SPA mount, Dockerfile/Render/Fly blueprints, `smoke_e2e.py`, R5-agent-ai `README.md` PASS)
- **Aggregate CI:** Backend `37 passed in 2.49s` · Frontend data `10 passed in 3.61s` · `profile=gemini` zero fallbacks / zero retries
- **`frontend-ui:1..6`:** **PAUSED — 1-task `plan-bug` in `frontend-ui:1`** (`vitest:css-empty-post` stubs `../tokens.css?raw` to `""` when `frontend/vitest.config.ts` lacks `test.css: true`; confirmed only Task 1 uses `?raw`, and Task 6's `node:fs` is in `.mjs` files excluded from `tsconfig.json`)
- **`deploy-and-docs:5`:** **PENDING (`human_gate: true`, `gate_profile: "deploy"`)** — live Render/Fly.io deploy + incognito `smoke_e2e.py`

## Step Status
| Step | Skill | Recommended Model | Status | Baton |
|---|---|---|---|---|
| `0a` | `resource-extractor` | `Gemini Neon (High)` | **DONE** (`13ea126`) | Resource pack + tollgate |
| `0` | `idea-forge` | `Gemini Neon (Extra)` | **DONE** (`fde6e9c`, renamed `7cd8e03`) | `2026-12-22-axiomforge-brief.md` |
| `1` | `architect` | `Gemini Neon (Extra)` | **DONE** (`891a745`, `3fadfe0`) | Spec, 4 plans, manifest, submission draft, Stack rows |
| `1.5` | `frontend-taste` | `Gemini Neon (High)` | **DONE** (`50c5716`) | Oxide ref + `frontend-ui` plan + history |
| `2a` | `orchestrator` (Wave 1) | `Gemini Neon (High)` | **22/29 DONE** (`6d605c0`) | Backend + frontend-data + packaging/docs complete; paused on `frontend-ui:1` plan-bug |
| `1b` | `architect` (1-task fix) | `Gemini Neon (High)` (`top`/`high`) | **NEXT (kickoff ready)** | Patch `frontend-ui:1` (`css: true` in `frontend/vitest.config.ts`) + regenerate `manifest.json` |
| `2b` | `orchestrator` (resume) | `Gemini Neon (High)` (`top`/`high`) | Pending (after `1b`) | Execute `frontend-ui:1..6` (pause at `deploy-and-docs:5`) |
| `3a` | `gate-concierge` (`preflight`) | `Gemini Carbon (High)` | **READY IN PARALLEL** | `GEMINI_API_KEY`, `GROQ_API_KEY`, Render/Fly.io readiness |
| `2.5` | `demo-studio` | `Gemini Carbon (High)` | Pending (after `2b` + live URL) | `docs/demo/*-demo-script.md` + 2–4 min YouTube/Vimeo URL |
| `3b` | `gate-concierge` (`closing`) | `Gemini Neon (High)` | Pending (after `2.5`) | Deploy + public repo flip + incognito check + Devpost submit |

## Single Next Action
Run a **1-task `/architect` plan-bug fix** (`Gemini Neon (High)`, `top` / `high`) to add `Modify: frontend/vitest.config.ts` (`css: true`) to `frontend-ui:1` and re-validate `docs/build/manifest.json`, then resume `/orchestrator` for `frontend-ui:1..6`.

## Open Blockers / Reminders
- **Plan bug:** `frontend-ui:1` (`docs/build/plans/2026-12-22-frontend-ui.md`) missing `frontend/vitest.config.ts` (`test.css: true`).
- **Pre-deploy reminder:** Run Step `3a` (`preflight` `/gate-concierge`) in parallel if you haven't set up `GEMINI_API_KEY`, `GROQ_API_KEY`, and Render/Fly.io yet.
- **Eligibility & Prize reminders:** Students-only sidebar vs `/rules` discrepancy (`zyrelyx@gmail.com`); Adaption Labs platform credits (`$1,750 / $1,250 / $750` per team member; solo max 1/4 of headline).
