# Campaign Runsheet — Zyrelyx Global AI Hackathon (2026)

## Event / Project
- **Event:** Zyrelyx Global AI Hackathon
- **Project:** **AxiomForge** — Neuro-symbolic multi-agent policy compiler, Z3 formal contradiction prover, and proof-carrying decision API
- **Portal:** https://zyrelyx-global-ai-hackathon.devpost.com/
- **Hard Deadline:** December 31, 2026 @ 4:15PM GMT+1 (`10:15am EST` / `15:15 UTC`) — **~8d 19h remaining** (as of 2026-12-22 20:53 GMT+1)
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
- **Judges:** Carmen Ragg (Associate Partner, McKinsey & Company), Sai Santhosh (AI Product Manager & Researcher), Kobi Tioro (AI Product Leader)
- **Mandatory Deliverables:**
  - Live deployed URL (single-origin Docker on Render/Fly.io — must work in **incognito/private window** with no auth wall or CORS errors)
  - **Public** GitHub/GitLab repo + working `README.md` + third-party disclosures
  - **YouTube or Vimeo** walkthrough video (`Public` or `Unlisted`, **2–4 minutes**)
  - Architecture & setup write-up on Devpost

## Canonical Repo
- **Repo:** `Dotman-Bei/axiomforge` *(private — must flip **public** at Step 3 before deadline)*
- **URL:** https://github.com/Dotman-Bei/axiomforge
- **Local Path:** `c:\Users\bamig\Documents\VIBE CODE\Heisbei Builds\zyrelyx-global-ai-hackathon-2026` *(folder retains original name; `origin` points to `Dotman-Bei/axiomforge.git`)*
- **Winning Brief:** [docs/idea-forge/2026-12-22-axiomforge-brief.md](../idea-forge/2026-12-22-axiomforge-brief.md) (`fde6e9c`)
- **Design Spec:** [docs/build/specs/2026-12-22-axiomforge-design.md](../build/specs/2026-12-22-axiomforge-design.md) (`891a745`)
- **Task DAG Manifest:** [docs/build/manifest.json](../build/manifest.json) (`3fadfe0` — 23 tasks, 0 warnings; `frontend-ui` to be appended by Step `1.5`)
- **Submission Draft:** [docs/gates/submission-draft.md](../gates/submission-draft.md) (`3fadfe0`)

## Tollgate Report & Verdicts
- **Report:** [docs/tollgate/2026-12-22-tollgate.md](../tollgate/2026-12-22-tollgate.md) (`3fadfe0` — `## Stack Requirements` appended)
- **All Steps `0a–3`: CLEAR**
  - Row 5 (`browser` / Chrome DevTools MCP): **PASS** (session-scoped — re-verify in Steps `1.5`, `2.5`, `3`)
  - Row 18 (`profile=gemini`): **PASS** (live probes passed: `Neon Low`, `Carbon Low`, `Helium Low` -> `OK`)
  - Stack Requirements: appended (`python >= 3.12`, `uv >= 0.4`, `z3-solver/fastapi/pydantic/uvicorn/httpx/pytest`, `node >= 22`, `npm >= 10`, Docker optional locally — cloud-built)
  - Row 20 (Recorder Chromium): deferred until Step `2.5` scaffold
  - Row 13 (Upload account): deferred until Step `2.5` `UPLOAD` consent
  - Warning: Claude 5.5 models absent from live enum — keep `profile=gemini`

## Routing Profile
- **Profile:** `gemini` (confirmed live on this account; zero fallbacks)
- **Guide Seat Active Model:** `Gemini Helium (High)`
- **Step `0a`:** `Gemini Neon (High)` (`top` / `high`)
- **Step `0`:** `Gemini Neon (Extra)` (`top` / `max`)
- **Step `1`:** `Gemini Neon (Extra)` (`top` / `xhigh`) + 5 `plan-reviewer` passes (`Gemini Carbon (High)`)

## Goal, Strategy & Calendar-Fit Decisions
- **Goal:** Ship AxiomForge as a production MVP and win Zyrelyx Global AI Hackathon.
- **Locked Architecture (Approach A):**
  - Single-origin Docker container (Render or Fly.io; FastAPI serves `/api/v1/*` + Vite React SPA `frontend/dist`)
  - LLM Router: Google Gemini Flash (`GEMINI_API_KEY`) primary + Groq (`GROQ_API_KEY`) secondary + memory-only BYOK (`X-LLM-API-Key` / `X-LLM-Provider`)
  - Authenticity & Quota: Live-first SQLite WAL content-addressed cache (transparent `cache_hit` + `original_run_id` + `original_created_at`) + `"Force Fresh LLM Run"` + dual-bucket per-IP rate limiting
  - Safety: Zero `exec()`/`eval()`, zero auth wall, zero blockchain/wallet, zero Adaption Labs runtime dependency, strict `Decimal`/`RealVal(str)` precision, strict `CERTIFIED_SAFE` (`0` contradictions, `0` gaps, `0` breaches, `0` shadowed rules)
- **Calendar Fit Call:** **ON TRACK** (~8d 19h remaining):
  - Dec 22–23: Step `1.5` (`/frontend-taste`) **+ parallel Step `3` `preflight` (`/gate-concierge`)**
  - Dec 23–27: Step `2` (`/orchestrator` autonomous TDD build — 23 tasks + `frontend-ui` tasks)
  - Dec 27–28: Production deploy (`deploy-and-docs:5`, `human_gate: true`) + incognito E2E smoke test
  - Dec 28–29: Step `2.5` (`/demo-studio` — 2–4 min video + watch gate + YouTube/Vimeo upload)
  - Dec 29–30: Step `3` (`/gate-concierge` closing — flip repo public, verify incognito URL, submit Devpost)

## Step Status
| Step | Skill | Recommended Model | Status | Baton |
|---|---|---|---|---|
| `0a` | `resource-extractor` | `Gemini Neon (High)` (`top`/`high`) | **DONE** (`13ea126`, verified) | `docs/resources/2026-12-22-zyrelyx-global-ai-hackathon/` + tollgate |
| `0` | `idea-forge` | `Gemini Neon (Extra)` (`top`/`max`) | **DONE** (`fde6e9c`, renamed `7cd8e03`, verified) | `docs/idea-forge/2026-12-22-axiomforge-brief.md` |
| `1` | `architect` | `Gemini Neon (Extra)` (`top`/`xhigh`) | **DONE** (`891a745`, `3fadfe0`, verified: 23 tasks, 0 warnings) | `docs/build/{specs,plans,manifest.json}` + `submission-draft.md` + Stack rows |
| `1.5` | `frontend-taste` | `Gemini Neon (High)` (`top`/`high`) | **NEXT (kickoff ready)** | `docs/design/frontend-reference.md` + `docs/design/ref/` + `frontend-ui` plan + updated manifest |
| `3a` | `gate-concierge` (`preflight`) | `Gemini Carbon (High)` (`standard`/`high`) | **READY IN PARALLEL** | `docs/gates/*-gate-ledger.md` (`GEMINI_API_KEY`, `GROQ_API_KEY`, Render/Fly.io readiness) |
| `2` | `orchestrator` | `Gemini Neon (High)` (`top`/`high`) | Blocked on Step `1.5` | Scoped task commits on `main` |
| `2.5` | `demo-studio` | `Gemini Carbon (High)` (`standard`/`high`) | Pending (2–4 min YouTube/Vimeo) | `docs/demo/*-demo-script.md` + video URL |
| `3b` | `gate-concierge` (`closing`) | `Gemini Neon (High)` (`top`/`high`) | Pending (after Step `2.5`) | Public repo flip + incognito check + Devpost submit |

## Single Next Action
Run **Step `1.5` (`/frontend-taste`)** in a fresh session (`Gemini Neon (High)`, `top` / `high`) — and optionally start **Step `3` `preflight` (`/gate-concierge`)** in a second parallel fresh session (`Gemini Carbon (High)`, `standard` / `high`) to get `GEMINI_API_KEY`, `GROQ_API_KEY`, and Render/Fly.io readiness queued before Step `2` finishes.

## Open Blockers / Reminders
- **Eligibility confirmation:** Confirm **Students only** + not in excluded jurisdictions (`Brazil, Crimea, Cuba, Iran, North Korea, Quebec, Russia`), or email `zyrelyx@gmail.com`.
- **Prize reality:** Adaption Labs platform credits (`$1,750 / $1,250 / $750` per team member; solo max 1/4 of headline), not withdrawable cash.
- **Step `1.5` → Step `2` gate:** Do **not** launch `/orchestrator` until Step `1.5` commits `docs/design/frontend-reference.md`, `docs/design/ref/`, `*-frontend-ui.md`, updated `manifest.json` (`validate-manifest.mjs` passing), and appends `frontend-history.md`.
