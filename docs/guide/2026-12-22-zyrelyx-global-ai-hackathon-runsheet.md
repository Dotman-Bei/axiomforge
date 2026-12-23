# Campaign Runsheet — Zyrelyx Global AI Hackathon (2026)

## Event / Project
- **Event:** Zyrelyx Global AI Hackathon
- **Project:** **AxiomForge** — Neuro-symbolic multi-agent policy compiler, Z3 formal contradiction prover, and proof-carrying decision API
- **Portal:** https://zyrelyx-global-ai-hackathon.devpost.com/
- **Hard Deadline:** December 31, 2026 @ 4:15PM GMT+1 (`10:15am EST` / `15:15 UTC`) — **~8d 0h remaining** (as of 2026-12-23 15:34 GMT+1)
- **Judging (async):** January 1 @ 4:30AM – January 8 @ 12:30PM GMT+1 · **Winners:** January 9 @ 4:30AM GMT+1
- **Prize Structure (VERIFIED VERBATIM):** `$15,000` badge is **Adaption Labs platform credits/licenses**, NOT withdrawable cash (`$1,750 / $1,250 / $750` per team member, up to 4; solo max = 1/4).
- **Eligibility (VERIFIED VERBATIM):** Overview sidebar says **Students only**, above legal age of majority, excludes **Brazil, Crimea, Cuba, Iran, North Korea, Quebec, Russia** (`/rules` omits these; Discussion `#46262` unanswered; contact `zyrelyx@gmail.com`).
- **Judging Rubric:** `35%` Technical Architecture · `25%` Innovation · `25%` Real-World Utility & Scalability · `15%` Execution & Demo Clarity.

## Canonical Repo & Live URL
- **Repo:** `Dotman-Bei/axiomforge` *(private — must flip **public** at Step 3b closing after scrubbing VPS probe metadata)*
- **URL:** https://github.com/Dotman-Bei/axiomforge
- **Live Production URL:** **`https://axiomforge.51-20-253-44.sslip.io`** *(24/7 systemd + Nginx + Let's Encrypt HTTPS, native `uv`+`uvicorn`+prebuilt `frontend/dist`, 193 MB footprint, zero cold starts, persistent SQLite WAL, zero GitHub↔SSH link)*
- **HEAD:** `4c56c5c`

## Step Status
| Step | Skill | Recommended Model | Status | Baton |
|---|---|---|---|---|
| `0a` | `resource-extractor` | `Gemini Neon (High)` | **DONE** (`13ea126`) | Resource pack + tollgate |
| `0` | `idea-forge` | `Gemini Neon (Extra)` | **DONE** (`fde6e9c`, renamed `7cd8e03`) | `2026-12-22-axiomforge-brief.md` |
| `1` | `architect` | `Gemini Neon (Extra)` | **DONE** (`891a745`, `3fadfe0`, fix `452a1ea`) | Spec, 4 plans, manifest, submission draft, Stack rows |
| `1.5` | `frontend-taste` | `Gemini Neon (High)` | **DONE** (`50c5716`) | Oxide ref + `frontend-ui` plan + history |
| `2` | `orchestrator` | `Gemini Neon (High)` | **28/29 DONE** (`13a612d`) | All code + Oxide visual captures green |
| `3a` | `gate-concierge` (Gates 1–2, 3C) | `Gemini Neon (High)` | **Gates 1, 2, 3C DONE** (`0d87e5d`, `94f6444`) | Keys verified live, `https://axiomforge.51-20-253-44.sslip.io` live & healthy |
| `2c` | `orchestrator` (live-API hotfix) | `Gemini Neon (High)` | **NEXT (kickoff ready)** | Fix Gemini 3 `thinkingConfig` + `timeout_s=90` + `503` retry; `Expr` AST example + clamp negative `start_char/end_char`; update dead model defaults; fix `vitest.config.ts` `include:` |
| `3a-re` | `gate-concierge` (re-sync 3C + Gate 4) | `Gemini Neon (High)` | Pending (after `2c`) | Upload patched `backend/`, restart `axiomforge`, pass `smoke_e2e.py` (`certified_safe: true`) |
| `2.5` | `demo-studio` | `Gemini Carbon (High)` | Pending (after Gate `4`) | Record 2–4 min video against live URL + watch gate + YouTube/Vimeo upload |
| `3b` | `gate-concierge` (`closing`) | `Gemini Neon (High)` | Pending (after `2.5`) | Scrub VPS metadata (`13.50.243.109`, `bei`, `convocation-poster`), resolve `TBD-post-build:` URLs, flip repo public, Devpost submit |

## Single Next Action
Run the **surgical live-API hotfix pass** (`2c`) in a fresh `/orchestrator` session (`Gemini Neon (High)`, `top` / `high`) to fix the 3 real Dec 2026 LLM-API defects caught by Gate `4` + `vitest.config.ts` + deprecated model defaults, then return to `/gate-concierge` with `"re-sync 3C and run gate 4"`.

## Open Blockers / Reminders
- **Gate 4 blockers (queued in `2c`):**
  1. `backend/axiomforge/api/llm_router.py`: `thinkingConfig: {"thinkingLevel": "MINIMAL"}` for Gemini 3 models, `timeout_s` `45.0 -> 90.0`, 1 short-backoff retry on transient `503`.
  2. `backend/axiomforge/api/agents.py`: compact nested `Expr` AST JSON example in `Formalizer` & `PolicyMediator` prompts; clamp negative `start_char`/`end_char` to `0` prior to Pydantic parsing.
  3. Dead defaults (`gemini-2.5-flash` / `llama-3.3-70b-versatile`) in `config.py`, `llm_router.py`, `render.yaml`, `.env.example`, `README.md`, `submission-draft.md` -> `gemini-3.5-flash-lite` / `openai/gpt-oss-120b` (plus `frontend/vitest.config.ts` `include: ['src/**/*.test.{ts,tsx}']`).
- **Privacy scrub before Step `3b` repo-public flip:** Remove non-secret VPS metadata (`13.50.243.109`, `bei`, `51.20.253.44`, `convocation-poster`) from `docs/gates/2026-12-23-gate-ledger.md` before making the repo public (and decide whether to push a clean squashed public history if desired).
- **Eligibility & Prize reminders:** Students-only sidebar vs `/rules` (`zyrelyx@gmail.com`); Adaption Labs platform credits (`$1,750 / $1,250 / $750` per member; solo max 1/4).
