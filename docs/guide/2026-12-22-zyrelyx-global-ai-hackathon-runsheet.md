# Campaign Runsheet — Zyrelyx Global AI Hackathon (2026)

## Event / Project
- **Event:** Zyrelyx Global AI Hackathon
- **Project:** **AxiomForge** — Neuro-symbolic multi-agent policy compiler, Z3 formal contradiction prover, and proof-carrying decision API
- **Portal:** https://zyrelyx-global-ai-hackathon.devpost.com/
- **Hard Deadline:** December 31, 2026 @ 4:15PM GMT+1 (`10:15am EST` / `15:15 UTC`) — **~8d 19h remaining** (as of 2026-12-22 21:21 GMT+1)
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
- **Visual Reference:** [docs/design/frontend-reference.md](../design/frontend-reference.md) (`50c5716` — **Oxide Computer Company**, dark systems-engineering telemetry console; 6 screenshots archived in `docs/design/ref/`)
- **Task DAG Manifest:** [docs/build/manifest.json](../build/manifest.json) (`50c5716` — **29 tasks, 0 warnings**; `engine`:7, `agents-api`:6, `frontend-data`:5, `frontend-ui`:6, `deploy-and-docs`:5; `human_gate: true` on `deploy-and-docs:5`)
- **Submission Draft:** [docs/gates/submission-draft.md](../gates/submission-draft.md) (`3fadfe0`)

## Tollgate Report & Verdicts
- **Report:** [docs/tollgate/2026-12-22-tollgate.md](../tollgate/2026-12-22-tollgate.md) (`3fadfe0` — `## Stack Requirements` appended)
- **All Steps `0a–3`: CLEAR**
  - Row 5 (`browser` / Chrome DevTools MCP): **PASS** (session-scoped — re-verify in Steps `2.5` & `3`)
  - Row 18 (`profile=gemini`): **PASS** (live probes passed: `Neon Low`, `Carbon Low`, `Helium Low` -> `OK`)
  - Stack Requirements: host runtimes verified (`python >= 3.12`, `uv >= 0.4`, `node >= 22`, `npm >= 10`, Docker cloud-build-only); Python packages probed by `orchestrator` after `engine:1` creates `backend/pyproject.toml`
  - Row 20 (Recorder Chromium): deferred until Step `2.5` scaffold
  - Row 13 (Upload account): deferred until Step `2.5` `UPLOAD` consent
  - **Row 18 Warning:** Claude 5.5 models absent from live enum — keep `profile=gemini`

## Routing Profile
- **Profile:** `gemini` (confirmed live on this account; zero fallbacks)
- **Guide Seat Active Model:** `Gemini Helium (High)`
- **Step `0a`:** `Gemini Neon (High)` (`top` / `high`)
- **Step `0`:** `Gemini Neon (Extra)` (`top` / `max`)
- **Step `1`:** `Gemini Neon (Extra)` (`top` / `xhigh`) + 5 `plan-reviewer` passes (`Gemini Carbon (High)`)
- **Step `1.5`:** `Gemini Neon (High)` (`top` / `high`) + `plan-reviewer` approved

## Goal, Strategy & Calendar-Fit Decisions
- **Goal:** Ship AxiomForge as a production MVP and win Zyrelyx Global AI Hackathon.
- **Step `2` Orchestrator Settings Recommendation:**
  - **`REVIEW MODE: autonomous`** (recommended — 29 validated TDD tasks with independent gate re-runs, scope checks, diff review, and `human_gate: true` on `deploy-and-docs:5`; switch to `checkpoint` only if you want to approve every diff manually).
  - **`PARALLELISM: sequential`** (safest default on Windows single repo — zero worktree/merge churn).
  - **`ROUTING: profile=gemini`** (live probes all PASS).
- **Parallel Opportunity:** Step `3a` (`preflight` `/gate-concierge`) is **not yet run** — run in parallel during Step `2` to prepare `GEMINI_API_KEY`, `GROQ_API_KEY`, and Render/Fly.io account readiness ahead of `deploy-and-docs:5`.
- **Calendar Fit Call:** **ON TRACK** (~8d 19h remaining — ahead of schedule, entering Step `2` on Day 1!).

## Step Status
| Step | Skill | Recommended Model | Status | Baton |
|---|---|---|---|---|
| `0a` | `resource-extractor` | `Gemini Neon (High)` (`top`/`high`) | **DONE** (`13ea126`, verified) | `docs/resources/2026-12-22-zyrelyx-global-ai-hackathon/` + tollgate |
| `0` | `idea-forge` | `Gemini Neon (Extra)` (`top`/`max`) | **DONE** (`fde6e9c`, renamed `7cd8e03`, verified) | `docs/idea-forge/2026-12-22-axiomforge-brief.md` |
| `1` | `architect` | `Gemini Neon (Extra)` (`top`/`xhigh`) | **DONE** (`891a745`, `3fadfe0`, verified) | `docs/build/{specs,plans,manifest.json}` + `submission-draft.md` + Stack rows |
| `1.5` | `frontend-taste` | `Gemini Neon (High)` (`top`/`high`) | **DONE** (`50c5716`, verified: 29 tasks, 0 warnings) | `docs/design/frontend-reference.md` + `docs/design/ref/` + `frontend-ui` plan + history |
| `2` | `orchestrator` | `Gemini Neon (High)` (`top`/`high`) | **NEXT (green-lit, kickoff ready)** | Scoped task commits on `main` (28 auto + `deploy-and-docs:5` paused for human gate) |
| `3a` | `gate-concierge` (`preflight`) | `Gemini Carbon (High)` (`standard`/`high`) | **RECOMMENDED IN PARALLEL** | `docs/gates/*-gate-ledger.md` (`GEMINI_API_KEY`, `GROQ_API_KEY`, Render/Fly.io) |
| `2.5` | `demo-studio` | `Gemini Carbon (High)` (`standard`/`high`) | Pending (after Step `2` green) | `docs/demo/*-demo-script.md` + 2–4 min YouTube/Vimeo URL |
| `3b` | `gate-concierge` (`closing`) | `Gemini Neon (High)` (`top`/`high`) | Pending (after Step `2.5`) | Deploy + public repo flip + incognito check + Devpost submit |

## Single Next Action
Launch **Step `2` (`/orchestrator`)** in a fresh Antigravity session (`Gemini Neon (High)`, `top` / `high`, `REVIEW MODE: autonomous`, `PARALLELISM: sequential`, `ROUTING: profile=gemini`). Optionally run **Step `3a` (`preflight` `/gate-concierge`)** in parallel (`Gemini Carbon (High)`).

## Open Blockers / Reminders
- **Eligibility confirmation:** Confirm **Students only** + not in excluded jurisdictions (`Brazil, Crimea, Cuba, Iran, North Korea, Quebec, Russia`), or email `zyrelyx@gmail.com`.
- **Prize reality:** Adaption Labs platform credits (`$1,750 / $1,250 / $750` per team member; solo max 1/4 of headline), not withdrawable cash.
- **Step `2` pause expectation:** `orchestrator` will automatically execute tasks 1–28 and **pause on `deploy-and-docs:5` (`human_gate: true`)** — hand deployment to Step `3` closing with your keys & hosting account ready from preflight.
