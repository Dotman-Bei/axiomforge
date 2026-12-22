# Campaign Runsheet — Zyrelyx Global AI Hackathon (2026)

## Event / Project
- **Event:** Zyrelyx Global AI Hackathon
- **Project:** **AxiomForge** — Neuro-symbolic multi-agent policy compiler, Z3 formal contradiction prover, and proof-carrying decision API
- **Portal:** https://zyrelyx-global-ai-hackathon.devpost.com/
- **Hard Deadline:** December 31, 2026 @ 4:15PM GMT+1 (`10:15am EST` / `15:15 UTC`) — **~8d 20h remaining** (as of 2026-12-22 20:03 GMT+1)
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
  - Live deployed URL (must work in **incognito/private window** with no auth wall or CORS errors)
  - **Public** GitHub/GitLab repo + working `README.md` + third-party disclosures
  - **YouTube or Vimeo** walkthrough video (`Public` or `Unlisted`, **2–4 minutes**)
  - Architecture & setup write-up on Devpost

## Canonical Repo
- **Repo:** `Dotman-Bei/axiomforge` *(upgraded/renamed from `Dotman-Bei/zyrelyx-global-ai-hackathon-2026` at Step 0; private — must flip **public** at Step 3 before deadline)*
- **URL:** https://github.com/Dotman-Bei/axiomforge
- **Local Path:** `c:\Users\bamig\Documents\VIBE CODE\Heisbei Builds\zyrelyx-global-ai-hackathon-2026` *(folder retains original name; `origin` points to `Dotman-Bei/axiomforge.git`)*
- **Winning Brief:** [docs/idea-forge/2026-12-22-axiomforge-brief.md](../idea-forge/2026-12-22-axiomforge-brief.md) (`fde6e9c`)

## Tollgate Report & Verdicts
- **Report:** [docs/tollgate/2026-12-22-tollgate.md](../tollgate/2026-12-22-tollgate.md) (commit `13ea126`)
- **All Steps `0a–3`: CLEAR**
  - Row 5 (`browser` / Chrome DevTools MCP): **PASS** (session-scoped — re-verify in Steps `1.5`, `2.5`, `3`)
  - Row 18 (`profile=gemini`): **PASS** (live probes passed: `Neon Low`, `Carbon Low`, `Helium Low` -> `OK`)
  - Row 20 (Recorder Chromium): deferred until Step `2.5` scaffold
  - Row 13 (Upload account): deferred until Step `2.5` `UPLOAD` consent
  - Stack rows: **to be appended by `architect` at Step `1` Stage 4** (include Python packages `z3-solver`, `fastapi`, `pydantic`, `uvicorn`, `pytest`, Docker if used)
  - Warning: Claude 5.5 models absent from live enum — keep `profile=gemini`

## Routing Profile
- **Profile:** `gemini` (confirmed live on this account; zero fallbacks)
- **Guide Seat Active Model:** `Gemini Helium (High)`
- **Step `0a` Ran As:** `Gemini Neon (High)` (`top` / `high`)
- **Step `0` Ran As:** `Gemini Neon (Extra)` (`top` / `max`)

## Goal, Strategy & Calendar-Fit Decisions
- **Goal:** Ship AxiomForge as a production MVP and win Zyrelyx Global AI Hackathon.
- **Builder Skills:** TypeScript/React, Python, Solidity/Foundry (using `TypeScript/React + Python`; Solidity omitted to avoid incognito wallet friction).
- **Planned Steps:** `0a (DONE) → 0 (DONE) → 1 → 1.5 (+ Step 3 preflight in parallel) → 2 → 2.5 → 3 (closing)`
- **Track Selection:** Single open-ended overall competition (no sub-tracks; no Adaption Labs runtime dependency).
- **Risk Appetite:** `novel-wow` (disciplined) — locked in **AxiomForge** (`fde6e9c`).
- **Calendar Fit Call (GUIDE — Post-Step 0, 2026-12-22):** **FITS COMFORTABLY** (~8d 20h remaining):
  - Dec 22–23: Step `1` (`/architect`) + Step `1.5` (`/frontend-taste`) *(+ Step `3` `preflight` in parallel)*
  - Dec 23–27: Step `2` (`/orchestrator` autonomous TDD build)
  - Dec 27–28: Production deploy + incognito E2E QA (zero auth wall, zero CORS)
  - Dec 28–29: Step `2.5` (`/demo-studio` — 2–4 min video + watch gate + YouTube/Vimeo upload)
  - Dec 29–30: Step `3` (`/gate-concierge` closing — flip repo public, verify incognito URL, submit Devpost)
  - **Safety buffer:** ~24–40 hours before Dec 31 @ 4:15PM GMT+1.

## Step Status
| Step | Skill | Recommended Model | Status | Baton |
|---|---|---|---|---|
| `0a` | `resource-extractor` | `Gemini Neon (High)` (`top`/`high`) | **DONE** (`13ea126`, verified) | `docs/resources/2026-12-22-zyrelyx-global-ai-hackathon/` + `docs/tollgate/2026-12-22-tollgate.md` |
| `0` | `idea-forge` | `Gemini Neon (Extra)` (`top`/`max`) | **DONE** (`fde6e9c`, repo renamed `7cd8e03`, verified) | `docs/idea-forge/2026-12-22-axiomforge-brief.md` |
| `1` | `architect` | `Gemini Neon (Extra)` (`top`/`xhigh`) | Pending (kickoff ready) | `docs/build/{specs,plans,manifest.json}` + `docs/gates/submission-draft.md` + Stack rows |
| `1.5` | `frontend-taste` | `Gemini Neon (High)` (`top`/`high`) | Pending (runs after Step `1` emits `## Frontend contract` + `frontend-data`) | `docs/design/frontend-reference.md` + `*-frontend-ui.md` |
| `2` | `orchestrator` | `Gemini Neon (High)` (`top`/`high`) | Pending | Scoped task commits on `main` |
| `2.5` | `demo-studio` | `Gemini Carbon (High)` (`standard`/`high`) | Pending (2–4 min YouTube/Vimeo) | `docs/demo/*-demo-script.md` + video URL |
| `3` | `gate-concierge` (×2) | Preflight: `Carbon (High)` · Closing: `Neon (High)` | Pending (preflight after Step `1`; closing after Step `2.5`) | `docs/gates/*-gate-ledger.md` |

## Single Next Action
Paste the filled **Step `1` (`/architect`) kickoff** (including the explicit `## Frontend contract` / `frontend-data`-only boundary for Step `1.5`) into a fresh Antigravity conversation set to `Gemini Neon (Extra)` (`top` / `xhigh`).

## Open Blockers / Reminders
- **Eligibility confirmation (non-blocking for Step 1, critical before heavy spend):** Confirm **Students only** + not in excluded jurisdictions (`Brazil, Crimea, Cuba, Iran, North Korea, Quebec, Russia`), or email `zyrelyx@gmail.com`.
- **Prize reality:** Adaption Labs platform credits (`$1,750 / $1,250 / $750` per team member; solo max 1/4 of headline), not withdrawable cash.
- **Step `1` guardrails to verify at baton review:** `## Frontend contract` + `frontend-data` plan only (no visual decisions / no `frontend-ui` plan), `validate-manifest.mjs` clean, `human_gate: true` on deploy/key tasks, `Stack requirements` appended to tollgate, `docs/gates/submission-draft.md` created.
