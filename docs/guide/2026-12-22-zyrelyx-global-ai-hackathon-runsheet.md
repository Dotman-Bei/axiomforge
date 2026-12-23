# Campaign Runsheet — Zyrelyx Global AI Hackathon (2026)

## Event / Project
- **Event:** Zyrelyx Global AI Hackathon
- **Project:** **AxiomForge** — Neuro-symbolic multi-agent policy compiler, Z3 formal contradiction prover, and proof-carrying decision API
- **Portal:** https://zyrelyx-global-ai-hackathon.devpost.com/
- **Hard Deadline:** December 31, 2026 @ 4:15PM GMT+1 (`10:15am EST` / `15:15 UTC`) — **~8d 6h remaining** (as of 2026-12-23 09:57 GMT+1)
- **Judging (async):** January 1 @ 4:30AM – January 8 @ 12:30PM GMT+1 · **Winners:** January 9 @ 4:30AM GMT+1
- **Prize Structure (VERIFIED VERBATIM):** `$15,000` badge is **Adaption Labs platform credits/licenses**, NOT withdrawable cash (`$1,750 / $1,250 / $750` per team member, up to 4; solo max = 1/4).
- **Eligibility (VERIFIED VERBATIM):** Overview sidebar says **Students only**, above legal age of majority, excludes **Brazil, Crimea, Cuba, Iran, North Korea, Quebec, Russia** (`/rules` omits these; Discussion `#46262` unanswered; contact `zyrelyx@gmail.com`).
- **Judging Rubric:** `35%` Technical Architecture · `25%` Innovation · `25%` Real-World Utility & Scalability · `15%` Execution & Demo Clarity.
- **Mandatory Deliverables:** Incognito-tested live URL (zero auth wall / CORS) · **Public** GitHub repo + working `README.md` + third-party disclosures · **2–4 min** YouTube/Vimeo video (`Public`/`Unlisted`) · Devpost write-up.

## Canonical Repo
- **Repo:** `Dotman-Bei/axiomforge` *(private — MUST flip **public** at Step 3 closing before deadline)*
- **URL:** https://github.com/Dotman-Bei/axiomforge
- **Local Path:** `c:\Users\bamig\Documents\VIBE CODE\Heisbei Builds\zyrelyx-global-ai-hackathon-2026`
- **HEAD:** `13a612d` (**28/29 tasks GREEN, 0 retries, 0 routing fallbacks**)

## Build Status (28/29 Green @ `13a612d`)
- **`engine:1..7`:** **DONE** (7/7)
- **`agents-api:1..6`:** **DONE** (6/6)
- **`frontend-data:1..5`:** **DONE** (5/5)
- **`deploy-and-docs:1..4`:** **DONE** (4/4)
- **`frontend-ui:1..6`:** **DONE** (6/6 — `docs/design/build/{landing,app}-{desktop,mobile}.png` visually verified against Oxide reference!)
- **Aggregate CI @ `13a612d`:**
  - Backend `pytest`: **PASS** (`37 passed in 7.40s`)
  - Frontend `build`: **PASS** (`tsc --noEmit && vite build`, `288.98 kB` JS / `25.53 kB` CSS)
  - Visual gate (`node --test frontend/scripts/visual_gate.test.mjs`): **PASS** (`1/1`)
  - Frontend `npm --prefix frontend run verify`: **1-line plan bug** — all 10 Vitest suites in `src/` passed (`19 passed`), but `frontend/vitest.config.ts` lacks `include: ['src/**/*.test.{ts,tsx}']`, so Vitest sweeps `frontend/scripts/visual_gate.test.mjs` (`node:test`) and exits 1.
- **`deploy-and-docs:5`:** **PAUSED (`human_gate: true`, `gate_profile: "deploy"`)** — live Render/Fly.io deploy + `GEMINI_API_KEY` / `GROQ_API_KEY` + incognito `smoke_e2e.py`.

## Step Status
| Step | Skill | Recommended Model | Status | Baton |
|---|---|---|---|---|
| `0a` | `resource-extractor` | `Gemini Neon (High)` | **DONE** (`13ea126`) | Resource pack + tollgate |
| `0` | `idea-forge` | `Gemini Neon (Extra)` | **DONE** (`fde6e9c`, renamed `7cd8e03`) | `2026-12-22-axiomforge-brief.md` |
| `1` | `architect` | `Gemini Neon (Extra)` | **DONE** (`891a745`, `3fadfe0`, fix `452a1ea`) | Spec, 4 plans, manifest, submission draft, Stack rows |
| `1.5` | `frontend-taste` | `Gemini Neon (High)` | **DONE** (`50c5716`) | Oxide ref + `frontend-ui` plan + history |
| `2` | `orchestrator` | `Gemini Neon (High)` | **28/29 DONE** (`13a612d`) | All code + visual captures green; tiny `vitest.config.ts` exclude fix left + `deploy-and-docs:5` human gate |
| `3a` | `gate-concierge` (`deploy` + keys) | `Gemini Neon (High)` (`top`/`high` — runs `human_gate: true` deploy!) | **NEXT (after vitest fix)** | `GEMINI_API_KEY`, `GROQ_API_KEY`, live Render/Fly.io deploy (`deploy-and-docs:5`), incognito smoke test |
| `2.5` | `demo-studio` | `Gemini Carbon (High)` (`standard`/`high`) | Pending (record live URL or localhost) | `docs/demo/*-demo-script.md` + 2–4 min YouTube/Vimeo URL |
| `3b` | `gate-concierge` (`closing`) | `Gemini Neon (High)` (`top`/`high`) | Pending (after `2.5`) | Update `README.md` & `submission-draft.md` URLs, flip repo public, verify incognito/logged-out, submit Devpost |

## Single Next Action
1. Apply the 1-line `include: ['src/**/*.test.{ts,tsx}']` fix in `frontend/vitest.config.ts` (via quick `/architect` 1-task fix or executor patch) so `npm --prefix frontend run verify` exits `0`.
2. Run **Step `3a` (`/gate-concierge`)** to provision `GEMINI_API_KEY` + `GROQ_API_KEY`, execute consented live deploy (`deploy-and-docs:5` on Render/Fly.io), and verify the live incognito URL — **before** recording **Step `2.5` (`/demo-studio`)** against the real deployed app (leaving repo-public flip & Devpost submission for Step `3b` closing after the video URL lands).

## Open Blockers / Reminders
- **CI cleanup:** `frontend/vitest.config.ts` sweeping `frontend/scripts/visual_gate.test.mjs`.
- **Eligibility & Prize reminders:** Confirm **Students only** + excluded jurisdictions (`zyrelyx@gmail.com`); Adaption Labs platform credits (`$1,750 / $1,250 / $750` per member; solo max 1/4).
