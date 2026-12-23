# Gate Ledger — AxiomForge (Zyrelyx Global AI Hackathon 2026)

- **Campaign:** Zyrelyx Global AI Hackathon (`https://zyrelyx-global-ai-hackathon.devpost.com/`)
- **Canonical Repo:** `Dotman-Bei/axiomforge` (`main` @ `7773391`, visibility: `PRIVATE`)
- **Hard Deadline:** December 31, 2026 @ 4:15 PM GMT+1 (`15:15 UTC` / `10:15 AM EST`)
- **Active Pass:** **Step 3a — Keys + Live Deploy** (`deploy-and-docs:5`, `human_gate: true`, `gate_profile: "deploy"`)
- **Parked Pass:** **Step 3b — Closing** (URL resolution, repo-public flip, Devpost draft & final submit — parked until Step 2.5 `/demo-studio` resolves the 2–4 min YouTube/Vimeo video URL)
- **Created:** 2026-12-23 (session `3e94078a`)

> **Standing Safety Invariants (Gate Concierge)**
> 1. **Report before action:** Every declared and implicit gate is inventoried below before any execution.
> 2. **Explicit per-gate consent:** Zero gates execute without an explicit command naming the gate ID(s) (e.g., `"run gate 1"`, `"run gates 1-2"`).
> 3. **Zero secrets in git/logs/ledger:** Only env-var names, store paths, HTTP status codes, and public URLs are recorded here — never API keys, tokens, or credentials.

---

## Session Tollgate Card (2026-12-23, session `3e94078a`)

| Row | Requirement | Class | Result | Evidence |
|---|---|---|---|---|
| 5 | Antigravity `browser` subagent available | hard | **PASS** | Built-in `browser` subagent available in this session (`invoke_subagent`) for pause-and-resume user handoff on logins/CAPTCHAs/OTPs |
| 7 | Email inbox reachable (OTP lookup) | conditional | **N-A** | `list_plugin_accounts`: no email plugins connected; user-assisted browser handoff covers any OTP prompts |
| 8 | Burner wallet toolchain | conditional | **N-A** | AI / SaaS hackathon; zero Web3/wallet component |
| 15 | Cross-session secret store writable (`.gitignore` covers `.env`) | degraded | **PASS** | `git check-ignore -v .env` -> `.gitignore:2:.env`; `.env` not yet created; `GEMINI_API_KEY` and `GROQ_API_KEY` not currently set in process or user env |
| CLI | Local CLI & repo sync (`git`, `gh`, `uv`, `curl`) | supporting | **PASS** | `main...origin/main` clean (`7773391`); `gh` authenticated as `Dotman-Bei` (`Dotman-Bei/axiomforge` is `PRIVATE`); `uv 0.11.16`; `curl 7.55.1`; `fly`/`flyctl`/`render` CLIs not installed locally |

> **Deployment Readiness Note:** `Dockerfile` runs `npm ci && npm run build` (`tsc --noEmit && vite build`), which already passed cleanly at `13a612d` (`37/37` backend pytest green; `1/1` visual gate green). The known 1-line `frontend/vitest.config.ts` include filter note in the runsheet affects only `npm run verify` and does **not** block cloud Docker builds.

---

## Declared & Implicit Gate Inventory

| ID | Gate (Manifest Task ID) | Tier (A/B/C + Reason) | Pass | Exact Tool Plan | Human Moment (Tier B/C) | Risk Note | Status |
|---|---|---|---|---|---|---|---|
| **1** | Provision `GEMINI_API_KEY` (Google AI Studio free tier — primary LLM `gemini-2.5-flash`) | **B** — Google account login, OAuth/ToS acceptance, possible 2FA/CAPTCHA | `3a (keys + deploy)` | `browser` subagent opens `https://aistudio.google.com/apikey` -> pause for user sign-in & key creation -> store key locally in git-ignored `.env` (`GEMINI_API_KEY=...`) -> verify via non-echoing `run_command` Python/`curl` probe against Gemini API returning HTTP 200 *(if user already holds a key, place directly in `.env` and run probe only)* | Sign into Google AI Studio, accept ToS if prompted, create/provide key into git-ignored `.env` | Free tier requires no card; secret never committed, logged, or echoed in output | `pending` |
| **2** | Provision `GROQ_API_KEY` (Groq Console free tier — failover LLM `llama-3.3-70b-versatile`) | **B** — Groq login/OAuth, possible Cloudflare Turnstile/CAPTCHA or email OTP | `3a (keys + deploy)` | `browser` subagent opens `https://console.groq.com/keys` -> pause for user sign-in/CAPTCHA/OTP & key creation -> store key locally in git-ignored `.env` (`GROQ_API_KEY=...`) -> verify via non-echoing `run_command` Python/`curl` probe against Groq API returning HTTP 200 *(if user already holds a key, place directly in `.env` and run probe only)* | Sign into Groq Console, pass any CAPTCHA/OTP, create/provide key into git-ignored `.env` | Free tier requires no card; powers live `Inject Primary Timeout` failover switch; secret never committed or logged | `pending` |
| **3A** | **Recommended:** Live cloud deploy on **Render** free tier (`deploy-and-docs:5`, `human_gate: true`, `gate_profile: "deploy"`) using `render.yaml` + `Dockerfile` | **B** — Render login, GitHub OAuth repo grant for private `Dotman-Bei/axiomforge`, secret entry in Render dashboard | `3a (keys + deploy)` | `browser` subagent opens `https://dashboard.render.com/` -> pause for user Render/GitHub sign-in & private repo access grant -> deploy Blueprint (`render.yaml`: `runtime: docker`, `plan: free`, `healthCheckPath: /health`) -> user enters `GEMINI_API_KEY` & `GROQ_API_KEY` in Render Environment Secrets (`sync: false`) -> wait for remote Docker build -> verify `GET <live-url>/health` via `run_command` (`status: ok`, `db_ready: true`, providers configured) | Log into Render, authorize `Dotman-Bei/axiomforge`, paste `GEMINI_API_KEY` & `GROQ_API_KEY` into Render secret fields | **No payment card required.** Render free tier spins down after ~15m idle (~30–60s cold start on first request). Ephemeral SQLite resets on redeploy/restart (presets re-seed automatically) | `pending` |
| **3B** | **Alternative (mutually exclusive with 3A):** Live cloud deploy on **Fly.io** (`deploy-and-docs:5`, `human_gate: true`, `gate_profile: "deploy"`) using `fly.toml` + `Dockerfile` | **C** (payment card/billing setup — human-only) + **B** (`flyctl` install, `fly auth login`, deploy) | `3a (keys + deploy)` *(alt)* | User completes Fly.io account/billing card setup directly (Tier C — never automated); if chosen, install/authenticate `flyctl`, then `run_command`: `fly launch --config fly.toml --no-deploy`, set `GEMINI_API_KEY` & `GROQ_API_KEY` via `fly secrets set` from env vars (no echoing), `fly deploy`, verify `GET <live-url>/health` | Enter payment card/billing details (Tier C), log into Fly.io, approve `flyctl` install & region/scaling config | Requires payment card on file (Tier C); `fly.toml` currently has `auto_stop_machines = "stop"` / `min_machines_running = 0` (keeping warm avoids cold start but incurs small compute billing); `flyctl` is not currently installed locally | `pending (alternative to 3A)` |
| **4** | Incognito live-URL smoke test & browser verification (`deploy-and-docs:5` gate verification) | **A** — Agent-runnable with per-gate consent (non-interactive CLI + unauthenticated browser check) | `3a (keys + deploy)` | (1) `run_command`: `uv run --project backend python scripts/smoke_e2e.py --base-url <live-url>` proving `"health_ok": true`, `"spa_ok": true`, `"certified_safe": true`, `"decide_z3_verified": true`; (2) `browser` subagent verifies `<live-url>/` and `<live-url>/app` unauthenticated with zero login wall, zero CORS errors, zero console errors; (3) record live URL + evidence in ledger & optional manifest verification commit (`allow_empty: true`) | None | Consumes a small number of free-tier Gemini/Groq API tokens during live E2E audit + repair run; depends on Gate 3A or 3B | `pending (depends on 3A or 3B)` |
| **5** | Resolve `TBD-post-build:` markers in `README.md` & `docs/gates/submission-draft.md` | **A** — Agent-runnable with per-gate consent | `3b (closing — PARKED)` | `edit_file` to fill `live-demo-url`, `demo-video-url` (2–4 min Public/Unlisted from Step 2.5), and `demo-screenshot`; re-run `R5-agent-ai v1` README schema check via `run_command`; commit & push | None | Parked until Step 2.5 `/demo-studio` produces verified 2–4 min YouTube/Vimeo URL | `parked (Step 3b)` |
| **6** | Flip GitHub repo `Dotman-Bei/axiomforge` from `PRIVATE` to `PUBLIC` | **A** — Agent-runnable with per-gate consent | `3b (closing — PARKED)` | `run_command`: confirm `gh auth status` (`Dotman-Bei`), scan repo/history for zero secrets, run `gh repo edit Dotman-Bei/axiomforge --visibility public --accept-visibility-change-consequences`, confirm `visibility: PUBLIC` | None | Irreversible public exposure of repo & commit history; parked until Step 3b | `parked (Step 3b)` |
| **7** | Fill & save Devpost submission **draft** (`zyrelyx-global-ai-hackathon.devpost.com`) | **B** — Devpost login/identity check, possible CAPTCHA, draft preview review | `3b (closing — PARKED)` | `browser` subagent opens Devpost portal -> verifies live signed-in identity (pause for user if logged out/mismatch) -> populates project fields, tags, write-up, public repo URL, live URL, 2–4 min video URL, and thumbnail -> **saves draft only** (no final Submit) | Sign into Devpost if needed, pass CAPTCHA, review saved draft preview & verify eligibility (`Students only` sidebar vs `/rules`) | Parked until Step 3b; strictly separated from final submit consent | `parked (Step 3b)` |
| **8** | Final irreversible Devpost submission | **C** — Human-only final click & rules/eligibility attestation | `3b (closing — PARKED)` | After Gate 7 draft preview + separate explicit consent, user clicks final **Submit** directly in visible Devpost browser pane; `browser` subagent captures submission confirmation URL/evidence | Confirm eligibility (`Students only` + excluded jurisdictions), accept hackathon rules/IP license, click final Submit | Irreversible official hackathon submission before Dec 31, 2026 @ 4:15 PM GMT+1; parked until Step 3b | `parked (Step 3b)` |

---

## Recommended Execution Order (Pass 3a Only)

1. **Gate 1 (`GEMINI_API_KEY`)** — Primary LLM key via Google AI Studio free tier (no card).
2. **Gate 2 (`GROQ_API_KEY`)** — Failover LLM key via Groq Console free tier (no card; powers live timeout-failover demo).
3. **Gate 3A (`Render` free-tier Docker deploy — Recommended)** *or* **Gate 3B (`Fly.io` — requires card on file)** — Executes `deploy-and-docs:5` (`human_gate: true`) and produces the live HTTPS URL.
4. **Gate 4 (`smoke_e2e.py` + Incognito Browser Check)** — Proves `"certified_safe": true`, `<10ms` `/decide`, zero login wall, and zero CORS errors on the live URL.
5. **Hand off to Step 2.5 (`/demo-studio`)** to record the 2–4 min walkthrough video against the verified live deployment, then return for **Step 3b (Gates 5–8)**.

---

## Execution Evidence Log

*(Empty — awaiting explicit per-gate user consent before executing any gate.)*
