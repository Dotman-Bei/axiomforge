# Campaign Runsheet — Zyrelyx Global AI Hackathon (2026)

## Event / Project
- **Event:** Zyrelyx Global AI Hackathon
- **Portal:** https://zyrelyx-global-ai-hackathon.devpost.com/
- **Hard Deadline:** December 31, 2026 @ 4:15PM GMT+1 (`10:15am EST` / `15:15 UTC`) — 9 days remaining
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
- **Local Path:** `c:\Users\bamig\Documents\VIBE CODE\Heisbei Builds\zyrelyx-global-ai-hackathon-2026`
- **Winning Brief:** [docs/idea-forge/2026-12-22-axiomforge-brief.md](../idea-forge/2026-12-22-axiomforge-brief.md) (`fde6e9c`)

## Tollgate Report & Verdicts
- **Report:** [docs/tollgate/2026-12-22-tollgate.md](../tollgate/2026-12-22-tollgate.md) (commit `13ea126`)
- **All Steps `0a–3`: CLEAR**
  - Row 5 (`browser` / Chrome DevTools MCP): **PASS** (verified live across 12 Devpost pages; session-scoped — re-verify in Steps `2.5` & `3`)
  - Row 18 (`profile=gemini`): **PASS** (live probes passed: `Gemini Neon (Low)`, `Gemini Carbon (Low)`, `Gemini Helium (Low)` all returned `OK`)
  - Row 20 (Recorder Chromium): deferred until Step `2.5` scaffold
  - Row 13 (Upload account): deferred until Step `2.5` `UPLOAD` consent
  - Stack rows: pending Step `1` Stage 4 (`architect`)
  - Warning: Claude 5.5 models absent from live enum — keep `profile=gemini`

## Routing Profile
- **Profile:** `gemini` (confirmed live on this account; zero fallbacks)
- **Guide Seat Active Model:** `Gemini Helium (High)`
- **Step `0a` Ran As:** `Gemini Neon (High)` (`top` / `high`)

## Goal & Strategy Decisions
- **Goal:** Ship a production MVP and win Zyrelyx Global AI Hackathon.
- **Builder Skills:** TypeScript/React, Python, Solidity/Foundry.
- **Planned Steps:** `0a (DONE) → 0 → 1 → 1.5 → 2 → 2.5 → 3`
- **Track Selection (updated post-0a):**
  - **Single open-ended overall competition** (`Machine Learning/AI`, `Open Ended`, `Web`). No sub-tracks or sponsor bounties exist.
  - **Adaption Labs** is **optional** (sole sponsor, underwrites prize credits; `/pricing` returns 404, early SDK `0.0.1`, no free credits published on Devpost) — do **not** make core demo reliability depend on it.
- **Risk Appetite:** **`novel-wow` (disciplined)** — Target one genuinely deep, verifiable, fault-tolerant multi-agent system with inspectable live execution traces & failure recovery (wins `35% Architecture` + `25% Innovation` + `15% Demo`) and clear enterprise/developer ROI for McKinsey/PM judges (`25% Utility`). Must work **incognito without login wall**.
- **Solidity/Foundry Guidance:** Open stack — use `TypeScript/React + Python` as the core; only include `Solidity/Foundry` if an on-chain verification/policy layer genuinely adds rubric value without auth/wallet friction for incognito judges.
- **Calendar Fit (9 days remaining):** Comfortable for full pipeline `0 → 1 → 1.5 → 2 → 2.5 → 3`; re-check calendar fit right after Step `0` commits the brief. Target feature freeze by Dec 29–30 so deploy, incognito QA, 2–4 min video, repo-public flip, and Devpost submission land cleanly before Dec 31 @ 4:15PM GMT+1.

## Step Status
| Step | Skill | Recommended Model | Status | Baton |
|---|---|---|---|---|
| `0a` | `resource-extractor` | `Gemini Neon (High)` (`top`/`high`) | **DONE** (`13ea126`, verified) | `docs/resources/2026-12-22-zyrelyx-global-ai-hackathon/` + `docs/tollgate/2026-12-22-tollgate.md` |
| `0` | `idea-forge` | `Gemini Neon (Extra)` (`top`/`max`) | Pending (kickoff ready — confirm go/no-go first) | `docs/idea-forge/*-brief.md` |
| `1` | `architect` | `Gemini Neon (Extra)` (`top`/`xhigh`) | Pending | `docs/build/{specs,plans,manifest.json}` + `docs/gates/submission-draft.md` |
| `1.5` | `frontend-taste` | `Gemini Neon (High)` (`top`/`high`) | Pending (if UI) | `docs/design/frontend-reference.md` + `*-frontend-ui.md` |
| `2` | `orchestrator` | `Gemini Neon (High)` (`top`/`high`) | Pending | Scoped task commits on `main` |
| `2.5` | `demo-studio` | `Gemini Carbon (High)` (`standard`/`high`) | Pending (2–4 min YouTube/Vimeo) | `docs/demo/*-demo-script.md` + video URL |
| `3` | `gate-concierge` (×2) | Preflight: `Carbon (High)` · Closing: `Neon (High)` | Pending (includes public repo flip + incognito URL check) | `docs/gates/*-gate-ledger.md` |

## Single Next Action
Confirm the two go/no-go checks (**students-only eligibility / country** and **Adaption Labs credit prize structure**), then paste the filled **Step `0` (`/idea-forge`) kickoff** into a fresh Antigravity conversation set to `Gemini Neon (Extra)` (`top` / `max`).

## Open Blockers / Go-No-Go Decisions
- **Eligibility go/no-go:** Confirm you meet **Students only** + not in excluded jurisdictions (`Brazil, Crimea, Cuba, Iran, North Korea, Quebec, Russia`) — or email `zyrelyx@gmail.com` to get written clarification before heavy build investment.
- **Prize expectation go/no-go:** Confirm you're okay competing for **Adaption Labs infrastructure credits** (`$1,750 / $1,250 / $750` per team member; solo max is 1/4 of headline) rather than withdrawable cash.
- **Team size:** Clarify whether solo (1) or teaming up (up to 4) if relevant to Step `3` submission/credit math.
