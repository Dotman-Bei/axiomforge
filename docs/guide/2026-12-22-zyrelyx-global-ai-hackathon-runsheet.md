# Campaign Runsheet — Zyrelyx Global AI Hackathon (2026)

## Event / Project
- **Event:** Zyrelyx Global AI Hackathon
- **Project:** **AxiomForge** — Neuro-symbolic multi-agent policy compiler, Z3 formal contradiction prover, and proof-carrying decision API
- **Portal:** https://zyrelyx-global-ai-hackathon.devpost.com/
- **Hard Deadline:** December 31, 2026 @ 4:15PM GMT+1 (`10:15am EST` / `15:15 UTC`) — **~7d 23h remaining** (as of 2026-12-23 16:41 GMT+1)
- **Judging (async):** January 1 @ 4:30AM – January 8 @ 12:30PM GMT+1 · **Winners:** January 9 @ 4:30AM GMT+1
- **Prize Structure (VERIFIED VERBATIM):** `$15,000` badge is **Adaption Labs platform credits/licenses**, NOT withdrawable cash (`$1,750 / $1,250 / $750` per team member, up to 4; solo max = 1/4).
- **Eligibility (VERIFIED VERBATIM):** Overview sidebar says **Students only**, above legal age of majority, excludes **Brazil, Crimea, Cuba, Iran, North Korea, Quebec, Russia** (`/rules` omits these; Discussion `#46262` unanswered; contact `zyrelyx@gmail.com`).
- **Judging Rubric:** `35%` Technical Architecture · `25%` Innovation · `25%` Real-World Utility & Scalability · `15%` Execution & Demo Clarity.

## Canonical Repo & Live Production Proof
- **Repo:** `Dotman-Bei/axiomforge` *(private — must flip **public** at Step 3b closing after scrubbing VPS probe metadata)*
- **URL:** https://github.com/Dotman-Bei/axiomforge
- **Live Production URL:** **`https://axiomforge.51-20-253-44.sslip.io`** *(24/7 systemd + Nginx + Let's Encrypt HTTPS, native `uv`+`uvicorn`+prebuilt `frontend/dist`, zero cold starts, persistent SQLite WAL, zero GitHub↔SSH link)*
- **Gate 4 Verified Proof (`afc5a3a`):** `health_ok: true`, `spa_ok: true`, `certified_safe: true`, `decide_decision: "HARD_REJECT"`, `decide_z3_verified: true`, **`decide_latency_ms: 1.776`**, `cache_entries: 1`, incognito Chromium zero console/CORS/4xx/5xx errors.
- **HEAD:** `57de773` (**29/29 manifest tasks complete + V1 Oxide Visual Elevation complete!**)

## Step Status
| Step | Skill | Recommended Model | Status | Baton |
|---|---|---|---|---|
| `0a` | `resource-extractor` | `Gemini Neon (High)` | **DONE** (`13ea126`) | Resource pack + tollgate |
| `0` | `idea-forge` | `Gemini Neon (Extra)` | **DONE** (`fde6e9c`, renamed `7cd8e03`) | `2026-12-22-axiomforge-brief.md` |
| `1` | `architect` | `Gemini Neon (Extra)` | **DONE** (`891a745`, `3fadfe0`, fix `452a1ea`) | Spec, 4 plans, manifest, submission draft, Stack rows |
| `1.5` | `frontend-taste` | `Gemini Neon (High)` | **DONE** (`50c5716`) | Oxide ref + `frontend-ui` plan + history |
| `2` | `orchestrator` | `Gemini Neon (High)` | **DONE** (`13a612d`, hotfix `465ab6f`) | 28/28 code tasks + 50/50 pytest + 19/19 Vitest + visual gate |
| `3a` | `gate-concierge` (Gates 1–2, 3C, 4) | `Gemini Neon (High)` | **DONE** (`0d87e5d`, `94f6444`, `b476321`, `afc5a3a`) | **29/29 COMPLETE** — live HTTPS + `1.776ms` Z3 proof verified |
| `V1` | Visual Elevation Pass | `Gemini Neon (High)` | **DONE** (`57de773`, visually verified!) | Hero monolith render, 10 bespoke SVGs, layered `FIG. 1` drawer, `/app` dot-grid + readiness cards, `gemini-3.5-flash-lite` copy fix |
| `3a-ui` | `gate-concierge` (`frontend/dist` sync) | `Gemini Neon (High)` | **NEXT (10-second sync)** | Upload upgraded `frontend/dist/` from `57de773` to `heisbei:~/axiomforge/frontend/dist/` + verify `/hero-monolith.png` `200` |
| `2.5` | `demo-studio` | `Gemini Carbon (High)` | **READY AFTER `3a-ui`** | Script, record, narrate, assemble `-14 LUFS`, watch gate, upload **2–4 min** YouTube/Vimeo video against live URL |
| `3b` | `gate-concierge` (`closing`) | `Gemini Neon (High)` | Pending (after `2.5`) | Scrub VPS metadata, resolve `TBD-post-build:` URLs, flip repo public, incognito + logged-out checks, Devpost submit |

## Single Next Action
1. In your **`gate-concierge` tab**, run the 10-second `frontend/dist/` sync from `57de773` to `heisbei` and confirm `https://axiomforge.51-20-253-44.sslip.io/hero-monolith.png` returns `200`.
2. Launch **Step `2.5` (`/demo-studio`)** in a fresh Antigravity session (`Gemini Carbon (High)`, `standard` / `high`) targeting `https://axiomforge.51-20-253-44.sslip.io` (2–4 min video, Kokoro local TTS).

## Open Reminders Before Step `3b` Closing
- **Privacy scrub:** Remove non-secret VPS metadata (`13.50.243.109`, `bei`, `51.20.253.44`, `convocation-poster`) from `docs/gates/2026-12-23-gate-ledger.md` before flipping `Dotman-Bei/axiomforge` public (consider clean public history export if desired).
- **Eligibility & Prize reminders:** Students-only sidebar vs `/rules` (`zyrelyx@gmail.com`); Adaption Labs platform credits (`$1,750 / $1,250 / $750` per member; solo max 1/4).
