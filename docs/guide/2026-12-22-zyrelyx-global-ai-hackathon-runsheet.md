# Campaign Runsheet — Zyrelyx Global AI Hackathon (2026)

## Event / Project
- **Event:** Zyrelyx Global AI Hackathon
- **Portal:** https://zyrelyx-global-ai-hackathon.devpost.com/
- **Calendar Deadline:** Dec 31, 2026 @ 4:15 PM (9 days remaining from 2026-12-22)
- **Async Judging (preliminary search):** Jan 1–8, 2027 · Winners: Jan 9, 2027 *(verify verbatim in Step 0a)*
- **Prize Pool (preliminary search):** $15,000 USD cash (1st: $7,000 · 2nd: $5,000 · 3rd: $3,000; potential partner/infra perks such as Adaption Labs credits — *verify verbatim in Step 0a*)
- **Eligibility Alert:** Preliminary search reports **students only** (above legal age of majority, standard Devpost regional exceptions, no companies/orgs). Confirm verbatim in Step 0a rules tab before investing build hours.

## Canonical Repo
- **Repo:** `Dotman-Bei/zyrelyx-global-ai-hackathon-2026` (private)
- **Local Path:** `c:\Users\bamig\Documents\VIBE CODE\Heisbei Builds\zyrelyx-global-ai-hackathon-2026`
- **Note:** Initial event-named repo; Step `0` (`idea-forge`) will rename it to `<project-slug>` once the winning concept is locked per `repo-bootstrap.md`.

## Tollgate Report & Preliminary Probes
- **Formal Report:** Pending — will be created at `docs/tollgate/2026-12-22-tollgate.md` by Step `0a` (`/resource-extractor` Stage 0).
- **Preliminary Guide Checks (2026-12-22, read-only):**
  - Row 1 (`git` + identity): PASS (`git 2.54.0.windows.1`, `Dotman-Bei` / `bamigboyeemmanuel401@gmail.com`)
  - Row 2 (`gh` auth): PASS (`Dotman-Bei`, scopes include `repo`, `workflow`, `read:org`, `gist`, `delete_repo`)
  - Row 3 (Kit installed): PASS (`C:\Users\bamig\.gemini\config\{skills,agents,references}` + `task-contract.md` present)
  - Row 4 (Canonical repo): PASS (`Dotman-Bei/zyrelyx-global-ai-hackathon-2026` created private)
  - Row 5 (`browser` subagent): Available in current session *(session-scoped; re-verify inside Step 0a)*
  - Row 9 (Node / npm): PASS (`Node v22.23.4`, `npm 10.9.9` — meets `demo-studio` Node ≥ 22 requirement)
  - Row 10 (`ffmpeg` + `gfxcapture`/`ddagrab`): PASS (`ffmpeg 9.0.2`, `gfxcapture` + `ddagrab` present)
  - Row 11 (Python 3.10–3.13): PASS (`Python 3.12`)
  - Row 14 (Event portal reachable): PASS via `search_web`; Devpost JS tabs to be fetched verbatim via `browser` subagent in Step `0a`
  - Row 15 (`.gitignore` covers `.env`): PASS (seeded in initial commit)
  - Row 16 (Free disk ≥ 2 GB): PASS (`50.83 GB` free on `C:`)
  - Row 17 (Custom agents discovered): PASS (`build-executor`, `build-executor-pro`, `mastermind-judge`, `pipeline-step-runner`, `plan-reviewer` present)
  - Row 19 (`ffmpeg` `libx264` + `aac` + `subtitles`/`libass`): PASS
  - Row 13 (Upload account) & Row 18 (Routing probe): Pending / session-scoped — verify in Step `0a` / `2.5` / `2`

## Routing Profile
- **Profile:** `gemini` *(default from `C:\Users\bamig\.gemini\config\routing.json` — user left placeholder unchosen; confirm if switching to `claude`, `hybrid`, or `free`)*
- **Guide Seat Active Model:** `Gemini Helium (High)` *(free/fallback binding; `gemini` default prefers `Gemini Carbon (High)` for `guide`, `Gemini Neon (High/Extra)` for `top` seats — if Neon/Carbon are greyed out on your plan, pass `ROUTING: profile=free`)*

## Goal & Strategy Decisions
- **Goal:** Ship a production MVP and win Zyrelyx Global AI Hackathon.
- **Builder Skills:** TypeScript/React, Python, Solidity/Foundry.
- **Calendar Window:** 9 days until Dec 31, 2026 @ 4:15 PM (comfortable window for full pipeline + polish + deploy + demo video).
- **Planned Steps:** `0a → 0 → 1 → 1.5 → 2 → 2.5 → 3` (all steps active):
  - **Step `0a` (`resource-extractor`):** RUN — Need verbatim Devpost rules, judging rubric weights, eligibility clauses, exact prize/sponsor breakdown (e.g., Adaption Labs or any unlisted sponsor tracks), and submission checklist.
  - **Step `0` (`idea-forge`):** RUN — Fresh start, no locked idea yet.
  - **Step `1` (`architect`):** RUN — Produces spec, TDD subsystem plans, `manifest.json`, `docs/gates/submission-draft.md`, and appends Stack rows to tollgate.
  - **Step `1.5` (`frontend-taste`):** RUN (conditional on `## Frontend contract` in spec) — Strongly recommended; judges inspect a live deployed AI product and recorded demo walkthrough, so a cohesive reference-backed UI (landing page + live agent app view) matters.
  - **Step `2` (`orchestrator`):** RUN — Full autonomous TDD build.
  - **Step `2.5` (`demo-studio`):** RUN — Mandatory technical video walkthrough required by Devpost submission rules.
  - **Step `3` (`gate-concierge`, 2 passes):** RUN — Preflight (after Step 1: API keys, hosting/deploy targets, repo prep) + closing (after Step 2.5: public repo flip if required, live deploy verification, Devpost submission form).
- **Track / Focus Shortlist (≤3 — provisional pending Step 0a verbatim confirmation):**
  1. **Autonomous & Multi-Agent Execution (Main / Grand Prize — $7k/$5k/$3k):** Strongest fit for TypeScript/React + Python (orchestrator/worker graph, deterministic tool runtime, observable state machine). Avoids shallow prompt wrappers.
  2. **Resilient Tooling, State & Orchestration:** Highest judging leverage for fault tolerance, retries, checkpointing, audit trails, and tool-execution guardrails — directly maps to Zyrelyx's stated engineering rubric.
  3. **Optional Verifiable Execution / On-Chain Guardrail Differentiation (using Solidity/Foundry — only if it earns its weight):** Do *not* force Web3 if Zyrelyx has no blockchain track; only consider Solidity/Foundry if Step 0a shows zero restriction AND an immutable policy/audit/escrow layer genuinely strengthens "verifiable autonomous execution" without bloating build time.
- **Risk Appetite Recommendation:** **`novel-wow` (disciplined)** — With 9 days left and a strong TypeScript/React + Python skill stack, a `safe-feasible` CRUD wrapper will lose to top engineering entries in an agent-architecture-judged hackathon. Aim for one unmistakably deep, fault-tolerant multi-agent core with live observable execution and real tool-failure recovery — scoped tightly inside Step `0` so the deployed MVP is rock-solid 24–36h before the Dec 31 deadline.
- **Sponsor Extraction Depth:** **Light-to-Targeted** — Preliminary search shows a single cash-prize pool with possible partner/infra perks (e.g., Adaption Labs). In Step `0a`, extract the **full Devpost Prizes/Sponsors/Rules tabs verbatim** first; go **deep** (`sponsors/<slug>.md` with exact SDK signatures/endpoints/keys) **only** for any sponsor that offers a dedicated cash track, mandatory integration, or free credits worth integrating.

## Step Status
| Step | Skill | Recommended Model | Status | Baton |
|---|---|---|---|---|
| `0a` | `resource-extractor` | `Gemini Neon (High)` (`top`/`high`) | Pending (kickoff ready) | `docs/resources/<date>-zyrelyx-global-ai-hackathon/` + `docs/tollgate/2026-12-22-tollgate.md` |
| `0` | `idea-forge` | `Gemini Neon (Extra)` (`top`/`max`) | Pending | `docs/idea-forge/*-brief.md` |
| `1` | `architect` | `Gemini Neon (Extra)` (`top`/`xhigh`) | Pending | `docs/build/{specs,plans,manifest.json}` + `docs/gates/submission-draft.md` |
| `1.5` | `frontend-taste` | `Gemini Neon (High)` (`top`/`high`) | Pending (if UI) | `docs/design/frontend-reference.md` + `*-frontend-ui.md` |
| `2` | `orchestrator` | `Gemini Neon (High)` (`top`/`high`) | Pending | Scoped task commits on `main` |
| `2.5` | `demo-studio` | `Gemini Carbon (High)` (`standard`/`high`) | Pending | `docs/demo/*-demo-script.md` + video URL |
| `3` | `gate-concierge` (×2) | Preflight: `Carbon (High)` · Closing: `Neon (High)` | Pending | `docs/gates/*-gate-ledger.md` |

## Single Next Action
Paste the filled **Step `0a` (`/resource-extractor`) kickoff** into a fresh Antigravity conversation (set to `top` / `high`: `Gemini Neon (High)`, or `Gemini Helium (Extra)` if on Free/Plus).

## Open Blockers
- **Verify eligibility:** Confirm the **students-only** rule verbatim in Step `0a` (no code blocker, but critical go/no-go check).
- **Confirm routing profile:** Active `.agents/routing.json` profile is `gemini` (default). Confirm whether your plan exposes `Gemini Neon`/`Carbon` or if we should switch to `free` (`Gemini Helium`/`Hydrogen`) or `claude`/`hybrid`.
