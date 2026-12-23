# Campaign Runsheet — Zyrelyx Global AI Hackathon (2026)

## Event / Project
- **Event:** Zyrelyx Global AI Hackathon
- **Project:** **AxiomForge** — Neuro-symbolic multi-agent policy compiler, Z3 formal contradiction prover, and proof-carrying decision API
- **Portal:** https://zyrelyx-global-ai-hackathon.devpost.com/
- **Hard Deadline:** December 31, 2026 @ 4:15PM GMT+1 (`10:15am EST` / `15:15 UTC`) — **~7d 20h remaining** (as of 2026-12-23 20:18 GMT+1)
- **Judging (async):** January 1 @ 4:30AM – January 8 @ 12:30PM GMT+1 · **Winners:** January 9 @ 4:30AM GMT+1
- **Prize Structure (VERIFIED VERBATIM):** `$15,000` badge is **Adaption Labs platform credits/licenses**, NOT withdrawable cash (`$1,750 / $1,250 / $750` per team member, up to 4; solo max = 1/4).
- **Eligibility (VERIFIED VERBATIM):** Overview sidebar says **Students only**, above legal age of majority, excludes **Brazil, Crimea, Cuba, Iran, North Korea, Quebec, Russia** (`/rules` omits these; Discussion `#46262` unanswered; contact `zyrelyx@gmail.com`).
- **Judging Rubric:** `35%` Technical Architecture · `25%` Innovation · `25%` Real-World Utility & Scalability · `15%` Execution & Demo Clarity.

## Canonical Repo & Live Deliverables
- **Repo:** `Dotman-Bei/axiomforge` *(PUBLIC — verified logged-out HTTP 200 at Gate 6)*
- **URL:** https://github.com/Dotman-Bei/axiomforge
- **Live Production URL:** **`https://axiomforge.51-20-253-44.sslip.io`** *(24/7 systemd + Nginx + Let's Encrypt HTTPS, V1 UI synced `867dd9b`, `1.776ms` Z3 proof `afc5a3a`, zero cold starts, zero console/CORS errors)*
- **Demo Video (Unlisted YouTube, 2:58, logged-out verified):** **`https://youtu.be/DMIvWty4GEY`** *(Emmanuel Bamigboye `@Heisbei_`, `-14.6 LUFS`, zero silences >= 1.0s, `bf43969`)*
- **Devpost Submission (SUBMITTED 2026-12-23):** **`https://devpost.com/software/axiomforge-b8d9vp`** *(`5/5 steps done`, `SUBMITTED TO Zyrelyx Global AI Hackathon`, `axiomforge-source.zip`, thumbnail + gallery + video + live URL + public repo verified)*
- **HEAD:** `fc48270`+ (**zero `storage-state*.json` files remaining**)

## Step Status
| Step | Skill | Recommended Model | Status | Baton |
|---|---|---|---|---|
| `0a` | `resource-extractor` | `Gemini Neon (High)` | **DONE** (`13ea126`) | Resource pack + tollgate |
| `0` | `idea-forge` | `Gemini Neon (Extra)` | **DONE** (`fde6e9c`, renamed `7cd8e03`) | `2026-12-22-axiomforge-brief.md` |
| `1` | `architect` | `Gemini Neon (Extra)` | **DONE** (`891a745`, `3fadfe0`, fix `452a1ea`) | Spec, 4 plans, manifest, submission draft, Stack rows |
| `1.5` | `frontend-taste` | `Gemini Neon (High)` | **DONE** (`50c5716`) | Oxide ref + `frontend-ui` plan + history |
| `2` | `orchestrator` | `Gemini Neon (High)` | **DONE** (`13a612d`, hotfix `465ab6f`) | 28/28 code tasks + 50/50 pytest + 19/19 Vitest + visual gate |
| `3a` | `gate-concierge` (Gates 1–2, 3C, 4, UI sync) | `Gemini Neon (High)` | **DONE** (`0d87e5d`, `94f6444`, `b476321`, `afc5a3a`, `867dd9b`) | Live HTTPS + V1 UI + `1.776ms` Z3 proof |
| `V1` | Visual Elevation Pass | `Gemini Neon (High)` | **DONE** (`57de773`) | Hero monolith, 10 SVGs, layered `FIG. 1`, `/app` polish |
| `2.5` | `demo-studio` | `Gemini Carbon (High)` | **DONE** (`7c06622`, `bf43969`) | `https://youtu.be/DMIvWty4GEY` (2:58 Unlisted, verified logged-out) |
| `3b` | `gate-concierge` (`closing`) | `Gemini Neon (High)` (`top`/`high`) | **DONE** (`3903a63`, `afe489b`, `fc48270`+) | High-RPD server + 3 cached presets, README/draft resolved, VPS scrubbed, repo PUBLIC, Devpost SUBMITTED (`axiomforge-b8d9vp`) |

## Single Next Action
**CAMPAIGN SUBMITTED — DONE!** Keep the live VPS (`https://axiomforge.51-20-253-44.sslip.io`) running through async judging (Jan 1 – Jan 8, 2027) and winners announcement (Jan 9, 2027).

## Remaining Closing Checklist (`3b`)
- [x] Gate 5A: Live server `.env` pinned to high-RPD `GEMINI_MODEL=gemini-3.5-flash-lite` + `GROQ_MODEL=openai/gpt-oss-120b` & all 3 preset caches warmed (`cache_entries: 3`).
- [x] Gate 5B: All `TBD-post-build:` markers resolved in `README.md` and `docs/gates/submission-draft.md` (`R5-agent-ai v1` schema `PASS`).
- [x] Gate 5C: Non-secret internal VPS probe metadata scrubbed from `docs/gates/2026-12-23-gate-ledger.md` and this runsheet (git-history audit reported; user kept commit history as-is).
- [x] Gate 6: `Dotman-Bei/axiomforge` flipped **Public** & verified logged-out HTTP 200 + rendered `README.md`.
- [x] Gate 7–8: Devpost **Filled, Uploaded & SUBMITTED** (`https://devpost.com/software/axiomforge-b8d9vp`, `5/5 steps done`, verified 2026-12-23).
