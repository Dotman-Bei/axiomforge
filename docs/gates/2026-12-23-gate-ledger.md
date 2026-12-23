# Gate Ledger — AxiomForge (Zyrelyx Global AI Hackathon 2026)

- **Campaign:** Zyrelyx Global AI Hackathon (`https://zyrelyx-global-ai-hackathon.devpost.com/`)
- **Canonical Repo:** `Dotman-Bei/axiomforge` (`main` @ `fc48270`, visibility: `PUBLIC`)
- **Hard Deadline:** December 31, 2026 @ 4:15 PM GMT+1 (`15:15 UTC` / `10:15 AM EST`)
- **Active Pass:** **COMPLETE — SUBMITTED** (`https://devpost.com/software/axiomforge-b8d9vp`, `5/5 steps done`, `SUBMITTED` ~7d 19h ahead of deadline)
- **Completed Passes:** **Step 3a** (Keys + Live Deploy `https://axiomforge.51-20-253-44.sslip.io`), **Step 2.5** (Unlisted YouTube Demo `https://youtu.be/DMIvWty4GEY`), and **Step 3b** (Gates `5A`–`8` complete & submitted)
- **Created:** 2026-12-23 (session `3e94078a`; closing pass opened in session `30531795`)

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

## Session Tollgate Card — Step 3b Closing Pass (2026-12-23, session `30531795`)

| Row | Requirement | Class | Result | Evidence |
|---|---|---|---|---|
| 5 | Antigravity `browser` subagent available | hard | **PASS** | Built-in `browser` subagent available in this session (`invoke_subagent`) for pause-and-resume Devpost login/CAPTCHA/OTP & draft review handoff |
| 7 | Email inbox reachable (OTP lookup) | conditional | **N-A** | `list_plugin_accounts`: no email plugins connected; user-assisted browser handoff covers any OTP prompts |
| 8 | Burner wallet toolchain | conditional | **N-A** | AI / SaaS hackathon; zero Web3/wallet component |
| 15 | Cross-session secret store writable (`.gitignore` covers `.env`) | degraded | **PASS** | `git check-ignore -v .env` -> `.gitignore:2:.env` |
| CLI | Local CLI, repo sync & visual asset (`git`, `gh`, `uv`, `curl.exe`, `ssh`) | supporting | **PASS** | `main...origin/main` clean @ `15e336f`; `gh` authenticated as `Dotman-Bei` (`Dotman-Bei/axiomforge` `PRIVATE`); `uv 0.11.16`; `curl.exe 7.55.1`; `OpenSSH_for_Windows_8.1p1`; `docs/design/build/landing-desktop.png` present (`True`) |

---

## Declared & Implicit Gate Inventory

| ID | Gate (Manifest Task ID) | Tier (A/B/C + Reason) | Pass | Exact Tool Plan | Human Moment (Tier B/C) | Risk Note | Status |
|---|---|---|---|---|---|---|---|
| **1** | Provision `GEMINI_API_KEY` (Google AI Studio free tier — primary LLM `gemini-3.5-flash-lite` / `gemini-3-flash-preview`) | **B** — Google account login, OAuth/ToS acceptance, possible 2FA/CAPTCHA | `3a (keys + deploy)` | `browser` subagent opens `https://aistudio.google.com/apikey` -> pause for user sign-in & key creation -> store key locally in git-ignored `.env` (`GEMINI_API_KEY=...`) -> verify via non-echoing `run_command` Python/`curl` probe against Gemini API returning HTTP 200 *(if user already holds a key, place directly in `.env` and run probe only)* | Sign into Google AI Studio, accept ToS if prompted, create/provide key into git-ignored `.env` | Free tier requires no card; secret never committed, logged, or echoed in output | `done` |
| **2** | Provision `GROQ_API_KEY` (Groq Console free tier — failover LLM `openai/gpt-oss-120b` / `qwen/qwen3.8-27b`) | **B** — Groq login/OAuth, possible Cloudflare Turnstile/CAPTCHA or email OTP | `3a (keys + deploy)` | `browser` subagent opens `https://console.groq.com/keys` -> pause for user sign-in/CAPTCHA/OTP & key creation -> store key locally in git-ignored `.env` (`GROQ_API_KEY=...`) -> verify via non-echoing `run_command` Python/`curl` probe against Groq API returning HTTP 200 *(if user already holds a key, place directly in `.env` and run probe only)* | Sign into Groq Console, pass any CAPTCHA/OTP, create/provide key into git-ignored `.env` | Free tier requires no card; powers live `Inject Primary Timeout` failover switch; secret never committed or logged | `done` |
| **3A** | Live cloud deploy on **Render** free tier (`deploy-and-docs:5`, `render.yaml`) | **B** — Render login, GitHub OAuth repo grant, secret entry | `3a (keys + deploy)` | Skipped in favor of Gate 3C (24/7 Ubuntu VPS) | — | Free tier spins down (~30–60s cold start) | `declined (skipped for 3C)` |
| **3B** | Live cloud deploy on **Fly.io** (`deploy-and-docs:5`, `fly.toml`) | **C + B** — Payment card/billing setup (Tier C) + `flyctl` | `3a (keys + deploy)` | Skipped in favor of Gate 3C (24/7 Ubuntu VPS) | — | Requires payment card on file | `declined (skipped for 3C)` |
| **3C** | **Selected:** 24/7 Ubuntu VPS deploy for `deploy-and-docs:5` (`human_gate: true`, `gate_profile: "deploy"`) — single-origin FastAPI + built Vite SPA behind Nginx + Let's Encrypt HTTPS (`https://axiomforge.51-20-253-44.sslip.io`) on unused port `127.0.0.1:8085` | **B** — Agent stages app, venv, server `.env`, systemd unit & Nginx config over SSH; **human runs `sudo` install/Nginx/Certbot** (`SUDO_NOPASSWD:NO`) | `3a (keys + deploy)` | **Recommended (~193 MB disk — safe for VPS):** (1) Build `frontend/dist` locally and upload `backend/` + `frontend/dist/` to `~/axiomforge/` over SSH (`tar`); (2) install user-local `uv` & sync Python 3.12 + backend deps into `~/axiomforge/backend/.venv`; (3) stream server `.env` (`chmod 600`, zero echo) with `GEMINI_API_KEY`, `GROQ_API_KEY`, `GEMINI_MODEL=gemini-3.5-flash-lite`, `GROQ_MODEL=openai/gpt-oss-120b`, `AXIOMFORGE_DB_PATH=~/axiomforge/data/axiomforge.db`, `AXIOMFORGE_FRONTEND_DIST=~/axiomforge/frontend/dist`, `AXIOMFORGE_TRUST_PROXY=true`, `PORT=8085`; (4) stage systemd unit (`Restart=always`, persistent SQLite) + Nginx site config (`proxy_pass http://127.0.0.1:8085`, **`proxy_buffering off; proxy_cache off; proxy_read_timeout 300s;`** for SSE) without touching existing co-hosted sites; (5) pause for user `sudo` step to enable systemd unit, enable Nginx site, and run `certbot --nginx -d axiomforge.51-20-253-44.sslip.io --redirect`; (6) verify `GET https://axiomforge.51-20-253-44.sslip.io/health`. | Confirm domain (`axiomforge.51-20-253-44.sslip.io`) and run the prepared `sudo` Nginx/Certbot/systemd command on the VPS | Native `uv`+`uvicorn`+`frontend/dist` (~193 MB) keeps disk healthy (`41G` free). Existing co-hosted services untouched | `done` |
| **4** | Incognito live-URL smoke test & browser verification (`deploy-and-docs:5` gate verification) | **A** — Agent-runnable with per-gate consent (non-interactive CLI + unauthenticated browser check) | `3a (keys + deploy)` | (1) `run_command`: `uv run --project backend python scripts/smoke_e2e.py --base-url https://axiomforge.51-20-253-44.sslip.io` proving `"health_ok": true`, `"spa_ok": true`, `"certified_safe": true`, `"decide_z3_verified": true`; (2) unauthenticated incognito browser check on `/` & `/app` (zero login wall, zero CORS errors, zero console errors); (3) record live URL + evidence in ledger & manifest verification commit (`allow_empty: true`) | None | Passed end-to-end after hotfix `465ab6f` + Gate 3C re-sync (`certified_safe: true`, `1.776 ms` `/decide`, zero console/CORS errors) | `done` |
| **4B** | Consented Unlisted YouTube demo video upload (`Step 2.5 /demo-studio`, Stage 8) | **B** — Verified live YouTube Studio session identity (`Emmanuel Bamigboye / @Heisbei_`) + user file-picker selection in open modal + separate upload consent after Stage 7 Watch Gate | `2.5 (demo-studio)` | `browser` subagent verifies signed-in channel (`@Heisbei_`) -> user selects `demo/exports/demo-final.mp4` (`2:57.8`, `-14.6 LUFS`) -> `browser` subagent populates §7 Title, Description + Disclosures, Audience (`Not made for kids`), Tags, sets **Visibility: Unlisted**, saves, and confirms processing -> logged-out oEmbed + cookie-free incognito Chromium verification -> resolve `submission-draft.md` `demo-video-url` -> delete `demo/storage-state*.json` | Watch final cut + separate upload consent + select `demo-final.mp4` in open YouTube Studio modal | Supervised non-ToS-clean browser automation of user's own content (explicitly authorized in kickoff + Stage 8 consent); zero credentials handled; verified Unlisted (`https://youtu.be/DMIvWty4GEY`, `2:58`) | `done` |
| **5A** | Verify live server high-RPD model config & warm all 3 preset caches (`deal-desk`, `credit-underwriting`, `data-access`) | **A** — Agent-runnable with per-gate consent (non-echoing SSH `.env` key-name/model check + live HTTP preset cache warm) | `3b (closing)` | `run_command`: (1) inspect `GEMINI_MODEL` and `GROQ_MODEL` lines in remote server `.env` over SSH **without echoing API keys** — ensure `GEMINI_MODEL=gemini-3.5-flash-lite` and `GROQ_MODEL=openai/gpt-oss-120b` (replacing 20-RPD `gemini-3-flash-preview` if present); (2) restart `axiomforge` service **only if** `.env` changed and confirm `GET /health` HTTP 200; (3) warm all 3 preset audit/repair caches (`deal-desk`, `credit-underwriting`, `data-access`) against `https://axiomforge.51-20-253-44.sslip.io` and verify `cache_entries >= 3` | None | Prevents async judges hitting 20-RPD quota exhaustion; zero secrets printed or logged | `done` |
| **5B** | Resolve all remaining `TBD-post-build:` markers in `README.md` & `docs/gates/submission-draft.md` | **A** — Agent-runnable with per-gate consent | `3b (closing)` | `edit_file`: wire `https://youtu.be/DMIvWty4GEY`, `https://axiomforge.51-20-253-44.sslip.io`, and `docs/design/build/landing-desktop.png` into `README.md` (lines 8–10) and `docs/gates/submission-draft.md` (lines 15, 17, 23–24); verify zero remaining `TBD-post-build:` markers in both files; re-run `R5-agent-ai v1` README schema check via `run_command` (`PASS`); commit & push | None | Schema check must remain exact `PASS` for `R5-agent-ai v1` | `done` |
| **5C** | Privacy scrub of non-secret internal VPS probe metadata in `docs/gates/2026-12-23-gate-ledger.md` (+ git history audit) | **A** — Agent-runnable with per-gate consent (working-tree edit + honest git-history report; **no history rewrite without separate approval**) | `3b (closing)` | `edit_file`: scrub unrelated host IP, internal SSH aliases/usernames, and co-hosted Nginx site name from `docs/gates/2026-12-23-gate-ledger.md` and `docs/guide/2026-12-22-zyrelyx-global-ai-hackathon-runsheet.md`, keeping public `https://axiomforge.51-20-253-44.sslip.io`; run `git log -S` check and report honestly whether prior commits still contain those strings so user can decide before Gate 6 | Decision on whether to rewrite git history (if prior commits retain scrubbed strings) before flipping repo Public | Scrubbing only HEAD leaves prior commits visible once Public; zero history rewrite performed without explicit user go-ahead | `done` |
| **6** | Flip GitHub repo `Dotman-Bei/axiomforge` from `PRIVATE` to `PUBLIC` | **A** — Agent-runnable with **separate** per-gate consent | `3b (closing)` | `run_command`: (1) confirm `gh auth status` = `Dotman-Bei`; (2) confirm zero secrets / `storage-state*.json` in repo; (3) run `gh repo edit Dotman-Bei/axiomforge --visibility public --accept-visibility-change-consequences`; (4) verify `visibility: PUBLIC` plus logged-out HTTP 200 on `https://github.com/Dotman-Bei/axiomforge` and README rendering | Confirm ready after Gate 5C git-history check | Irreversible public exposure of repo and commit history | `done` |
| **7** | Fill & SAVE Devpost submission **draft** (`zyrelyx-global-ai-hackathon.devpost.com`) — **NO final Submit** | **B** — Devpost login/identity check, possible CAPTCHA/OTP, file-picker/draft preview review | `3b (closing)` | `browser` subagent opens `https://zyrelyx-global-ai-hackathon.devpost.com/` -> verifies live signed-in Devpost identity (pause for user if logged out/CAPTCHA/OTP) -> populates Project Name, Tagline, Built With tags, Story/Write-up + third-party disclosures, Public Repo URL (`https://github.com/Dotman-Bei/axiomforge`), Live URL (`https://axiomforge.51-20-253-44.sslip.io`), Demo Video (`https://youtu.be/DMIvWty4GEY`), attaches `docs/design/build/landing-desktop.png` thumbnail/screenshot -> **saves draft only** (never clicks final Submit) | Sign into Devpost if logged out, pass any CAPTCHA/OTP, select `landing-desktop.png` in file picker + Step 4/5 required file upload, review saved draft preview | Strictly separated from Gate 8 final submit consent; never clicks Submit | `done` |
| **8** | Final irreversible Devpost submission & eligibility attestation | **C** — Human-only final click & rules/student-eligibility attestation | `3b (closing)` | After Gate 7 saved draft review + **separate** explicit consent, user verifies eligibility (`Students only` sidebar vs `/rules` + excluded jurisdictions) and clicks final **Submit** directly in visible Devpost browser pane; `browser` subagent captures submission confirmation URL/screenshot evidence | Confirm eligibility (`Students only` + excluded jurisdictions), accept hackathon rules/IP license, click final **Submit** | Irreversible official hackathon submission before Dec 31, 2026 @ 4:15 PM GMT+1 | `done` |

---

## Recommended Execution Order (Pass 3b — Final Closing Pass)

*(Prior passes complete: Gates `1`, `2`, `3C`, `4`, `4B` are `done`; Gates `3A` and `3B` declined/skipped.)*

1. **Gate 5A (Tier A):** Verify remote server `.env` pins high-RPD `GEMINI_MODEL=gemini-3.5-flash-lite` + `GROQ_MODEL=openai/gpt-oss-120b` (restart only if changed) & warm all 3 preset caches (`deal-desk`, `credit-underwriting`, `data-access`).
2. **Gate 5B (Tier A):** Resolve all remaining `TBD-post-build:` markers in `README.md` (lines 8–10) and `docs/gates/submission-draft.md` (lines 15, 17, 23–24) and confirm `R5-agent-ai v1` schema check passes.
3. **Gate 5C (Tier A):** Scrub non-secret internal VPS probe metadata from `docs/gates/2026-12-23-gate-ledger.md` and review git-history findings before flipping repo Public.
4. **Gate 6 (Tier A — separate consent):** Flip `Dotman-Bei/axiomforge` from `PRIVATE` to `PUBLIC` and verify logged-out HTTP 200 + README rendering.
5. **Gate 7 (Tier B — separate consent):** Fill & **SAVE DRAFT** on Devpost (`https://zyrelyx-global-ai-hackathon.devpost.com/`), attach `docs/design/build/landing-desktop.png`, and verify all links/tags/disclosures.
6. **Gate 8 (Tier C — separate consent / human final click):** Confirm student/jurisdiction eligibility and click final **Submit** on Devpost; record confirmation URL/evidence.

---

## Read-Only VPS Probe Findings (2026-12-23 — Zero Services Modified)

- **Secondary candidate host:** Unreachable on SSH port 22 (`Connection timed out`); skipped.
- **Selected Ubuntu VPS (`https://axiomforge.51-20-253-44.sslip.io`):** SSH key auth succeeded immediately (`BatchMode=yes`).
  - **OS / CPU / RAM:** `Ubuntu 26.04.1 LTS` (`7.0.0-1018-aws`), `2 vCPU`, `7.6 GiB RAM` (`4.8 GiB` available).
  - **Disk Space:** Docker not installed (`docker: command not found`), so native `uv` + `uvicorn` + prebuilt `frontend/dist` (~193 MB) was selected over installing Docker (~2.5+ GB); `41G` disk free post-deploy.
  - **Installed Runtimes / Tools:** `python3` (`3.14.4`), `node` (`v22.22.1`), `npm` (`9.2.0`), `git` (`2.53.0`), `nginx` (`1.28.3`, **active**), `certbot` (`4.0.0`).
  - **Sudo:** `sudo -n true` -> `NO` (requires interactive password -> Tier-B human step for `/etc/nginx`, `certbot`, and systemd unit install).
  - **Reverse Proxy & Ports:** Nginx listens on `:80` and `:443`. Ports `8000` and `8085` were completely unused (`127.0.0.1:8085` selected for AxiomForge). Zero existing co-hosted services touched.

---

## Execution Evidence Log

### Gate 1 — `GEMINI_API_KEY` (`done` — 2026-12-23)
- **Secret Store:** Env var `GEMINI_API_KEY` saved locally in git-ignored `.env` (`git check-ignore -v .env` -> `.gitignore:2:.env`; zero secret values logged or committed).
- **Direct Verification (`GeminiAdapter.complete_json`):**
  - `gemini-3.5-flash-lite`: **HTTP 200**, `4281.63 ms`, valid JSON `{"ok": true}` (set as `GEMINI_MODEL` in local `.env`).
  - `gemini-3-flash-preview`: **HTTP 200**, `1949.66 ms`, valid JSON `{"ok": true}` (verified fast alternative).
- **Model Deprecation Caught:** Repo default `gemini-2.5-flash` returned **HTTP 404** (`"This model models/gemini-2.5-flash is no longer available to new users. Please update your code to use models/gemini-3.5-flash-lite"`). **Action required at Gate 3A/3B:** Set `GEMINI_MODEL=gemini-3.5-flash-lite` (or `gemini-3-flash-preview`) in Render/Fly.io environment variables (and optionally update `render.yaml` / `config.py` defaults via build-pipeline task so Blueprint sync does not revert it).

### Gate 2 — `GROQ_API_KEY` (`done` — 2026-12-23)
- **Secret Store:** Env var `GROQ_API_KEY` saved locally in git-ignored `.env` (`git check-ignore -v .env` -> `.gitignore:2:.env`; zero secret values logged or committed).
- **Direct Verification (`GroqAdapter.complete_json`):**
  - `openai/gpt-oss-120b`: **HTTP 200**, `885.34 ms`, valid JSON `{"ok": true}` (set as `GROQ_MODEL` in local `.env`).
  - `qwen/qwen3.8-27b`: **HTTP 200**, `565.61 ms`, valid JSON `{"ok": true}` (verified fast alternative).
  - `openai/gpt-oss-20b`: **HTTP 200**, `775.87 ms`, valid JSON `{"ok": true}`.
- **Model Deprecation Caught:** Repo default `llama-3.3-70b-versatile` returned **HTTP 404** (`model_not_found`). **Action required at Gate 3A/3B:** Set `GROQ_MODEL=openai/gpt-oss-120b` (or `qwen/qwen3.8-27b`) in Render/Fly.io environment variables.

### Gate 3C — Live 24/7 VPS Deploy (`done` — 2026-12-23)
- **Live URL (`AXIOMFORGE_LIVE_URL`):** `https://axiomforge.51-20-253-44.sslip.io`
- **Runtime & Storage:** Native `uv 0.14.0` + Python `3.12.16` + `z3-solver 4.16.0.0` (`systemd` service `axiomforge`, `Restart=always`, bound to `127.0.0.1:8085`, persistent SQLite WAL at `~/axiomforge/data/axiomforge.db`, server `.env` `chmod 600` with `GEMINI_MODEL=gemini-3.5-flash-lite` & `GROQ_MODEL=openai/gpt-oss-120b`; total footprint `193 MB`, `41G` disk free).
- **Reverse Proxy & TLS:** Nginx `1.28.3` (`/etc/nginx/sites-enabled/axiomforge`) with SSE buffering off (`proxy_buffering off; proxy_cache off; proxy_read_timeout 300s;`) + Certbot Let's Encrypt TLS + HTTP->HTTPS `301` redirect.
- **Direct Verification:**
  - `GET http://axiomforge.51-20-253-44.sslip.io/health` -> **301** to `https://axiomforge.51-20-253-44.sslip.io/health`
  - `GET https://axiomforge.51-20-253-44.sslip.io/health` -> **HTTP 200** `{"status": "ok", "z3_version": "4.16.0", "db_ready": true, "providers": {"gemini_configured": true, "groq_configured": true}, "cache_entries": 0}`
  - `GET https://axiomforge.51-20-253-44.sslip.io/` & `/app` -> **HTTP 200** `text/html; charset=utf-8`
  - `GET https://axiomforge.51-20-253-44.sslip.io/api/v1/presets` -> **HTTP 200** (`3` presets)
  - `systemctl is-active axiomforge nginx` -> `active` / `active`
  - Existing co-hosted service -> **HTTP 200** (untouched)

### Gate 3C Re-Sync — Patched Backend Deployed (`done` — 2026-12-23)
- **Source Commit:** `465ab6f` (includes `7af9841` Gemini 3 `thinkingConfig` + `90s` timeout + `503` retry, `3cde6ca` nested `Expr` AST prompt examples + negative span clamping, `465ab6f` updated model defaults).
- **Sync & Restart:** Uploaded `backend/axiomforge/api/{agents.py,config.py,llm_router.py}` via `scp` to `~/axiomforge/backend/axiomforge/api/`, cleared `__pycache__`, and restarted `uvicorn` cleanly via systemd `Restart=always` (`PID 1504715` -> `PID 1515004`, `systemctl is-active axiomforge` -> `active`).
- **Post-Sync Health Check:** `GET https://axiomforge.51-20-253-44.sslip.io/health` -> **HTTP 200** `{"status":"ok","z3_version":"4.16.0","db_ready":true,"providers":{"gemini_configured":true,"groq_configured":true},"cache_entries":0}` (server `.env` configured with `GEMINI_MODEL=gemini-3-flash-preview`, `GROQ_MODEL=qwen/qwen3.8-27b`, `PORT=8085`).

### Gate 4 — Incognito Live-URL Smoke Test & Browser Verification (`done` — 2026-12-23)
- **Live E2E Smoke Suite (`uv run --project backend python scripts/smoke_e2e.py --base-url https://axiomforge.51-20-253-44.sslip.io`):** **PASS** (exit `0`, duration `1m6s`):
  - `"health_ok": true`
  - `"spa_ok": true` (`/` and `/app` return `200 text/html`)
  - `"policy_id": "pol_8653c3e5da74"`
  - `"certified_version_id": "ver_496d307ea434"`
  - `"certified_safe": true` (full live audit -> Z3 formal verification -> autonomous `PolicyMediator` repair -> Z3 re-verification -> `FormalProofCertificate` with `after_summary.total_defects == 0`)
  - `"decide_decision": "HARD_REJECT"`, `"decide_z3_verified": true`, `"decide_latency_ms": 1.776` ms (`< 10 ms` proof-carrying target met)
  - Post-smoke `GET /health` -> **HTTP 200** with `"cache_entries": 1` (SQLite WAL persistence verified)
- **Incognito Headless Chromium Verification (`/` and `/app`, fresh `browser.newContext()`):** **PASS**
  - `/` -> Title `"AxiomForge — Neuro-Symbolic Policy Compiler & Z3 Verifier"`, H1 `"Enterprise policies that prove themselves safe."`, `5992` chars rendered, `landingHasLoginWall: false`
  - `/app` -> `1238` chars rendered, `appHasLoginWall: false`, `GET /api/v1/presets` -> **HTTP 200** (`3` presets loaded)
  - `consoleErrors: []`, `pageErrors: []`, `failedRequests: []` (zero 4xx/5xx, zero CORS errors)
  - *(Note: built-in `chrome_devtools` browser subagent timed out waiting on local Chrome's "Allow remote debugging?" dialog; verified directly via fresh Playwright incognito Chromium context.)*
- **Prior Blocker Resolution:** Previous Gate 4 failure (`4c56c5c`) caused by Dec 2026 Gemini 3 default thinking tokens / 45s timeout / missing nested `Expr` AST examples / unclamped negative spans was resolved via hotfix commits `7af9841`, `3cde6ca`, and `465ab6f`.
- **Manifest Verification Commit (`deploy-and-docs:5`):** Recorded as `chore(deploy-and-docs): verify live single-origin deployment in incognito mode` (`allow_empty: true`).

### Gate 3C UI Sync — Upgraded V1 Frontend (`57de773`) Deployed (`done` — 2026-12-23)
- **Source Commit:** `57de773` (`feat(frontend): V1 Oxide-grade visual elevation pass`)
- **Sync Method:** Packaged local `frontend/dist/` into a tarball, uploaded via `scp` to the production VPS, extracted into `~/axiomforge/frontend/dist.new`, and performed an atomic directory swap onto `~/axiomforge/frontend/dist/` (old `index-CLUyZZah.js` / `index-CaH8jVzA.css` cleanly removed; `backend/`, `.env`, and `data/` completely untouched; `systemctl is-active axiomforge nginx` -> `active` / `active`).
- **SHA256 Parity (Local == Remote `~/axiomforge/frontend/dist/`):**
  - `hero-monolith.png` (`1,105,546` B): `aa56fd84c489670357083ca597c979c95edecb300e34b82ea1d507641b840bc3`
  - `index.html` (`765` B): `ad04701c4e82e2154310e6f9905f69e318093c12d9cbef15d615bde98a90ab51`
  - `assets/index-BJNhZbNt.js` (`317,026` B): `2e2f3c70029a91421018f6ffbc45b7d956ea11371980dc006a15d467cec918ab`
  - `assets/index-bT5h_c1S.css` (`35,527` B): `76ada123b6ae2325ae7037fd44cf729ad0b486151bd6fa8932e48b3b45a6c301`
- **Direct HTTP Verification (`https://axiomforge.51-20-253-44.sslip.io`):**
  - `GET /` -> **HTTP 200** (`text/html; charset=utf-8`, `765` B; references `index-BJNhZbNt.js` & `index-bT5h_c1S.css`)
  - `GET /hero-monolith.png` -> **HTTP 200** (`image/png`, `1,105,546` B)
  - `GET /assets/index-BJNhZbNt.js` -> **HTTP 200** (`text/javascript; charset=utf-8`, `317,026` B)
  - `GET /assets/index-bT5h_c1S.css` -> **HTTP 200** (`text/css; charset=utf-8`, `35,527` B)
  - `GET /app` -> **HTTP 200** (`text/html; charset=utf-8`, `765` B)
  - `GET /health` -> **HTTP 200** `{"status":"ok","z3_version":"4.16.0","db_ready":true,"providers":{"gemini_configured":true,"groq_configured":true},"cache_entries":1}` (SQLite DB state preserved)
- **Incognito Headless Chromium Verification (`/` & `/app`, `1440x900`):** **PASS**
  - `/` -> H1 `"Enterprise policies that prove themselves safe."`, `6988` chars rendered, `hero-monolith.png` `200 image/png` (`1152x864`), `10` inline SVGs (`TechnicalSchematics`), zero console/page/HTTP errors.
  - `/app` -> Renders all 5 V1 workbench panels (`01 · Policy Intake & Controls` through `05 · Proof-Carrying Decision API & Parallel Ablation Bench`), `2410` chars, `13` buttons, `hasLoginWall: false`, `GET /api/v1/presets` -> **HTTP 200** (`3` presets), `consoleErrors: []`, `consoleWarnings: []`, `pageErrors: []`, `failedRequests: []`, `httpErrors: []` (zero console/CORS errors).

### Gate 4B — Step 2.5 Consented Unlisted YouTube Demo Upload (`done` — 2026-12-23)
- **Session & Consent Provenance:** Step 2.5 (`/demo-studio`, session `5393d533`). Stage 7 Watch Gate approved on revised cut (`7c06622`, `177.83s` / `2:57.83`, `I = -14.6 LUFS`, `true peak = -0.8 dBFS`, zero silences `>= 1.0s`, zero on-screen secrets); separate Stage 8 upload consent granted explicitly by user (supervised non-ToS-clean YouTube Studio browser automation of user's own content).
- **Verified Upload Identity (Account Name Only — Zero Credentials):** YouTube Studio channel **`Emmanuel Bamigboye` (`@Heisbei_`)**, verified live via read-only `browser` subagent check prior to upload; user selected `demo/exports/demo-final.mp4` directly in the open YouTube Studio file picker.
- **Published Metadata & Disclosures:**
  - **Short URL:** `https://youtu.be/DMIvWty4GEY`
  - **Canonical Watch URL:** `https://www.youtube.com/watch?v=DMIvWty4GEY`
  - **Title:** `AxiomForge — Neuro-Symbolic Policy Compiler & Z3 Verifier (Zyrelyx Global AI Hackathon)`
  - **Visibility:** `Unlisted` (confirmed in YouTube Studio Visibility step, published modal, and Channel Content table)
  - **Duration:** `2:58` (`178s` — strictly inside Zyrelyx's mandatory `2:00–4:00` window)
  - **Processing & Copyright Checks:** `Finished processing` (SD/HD complete) · `No copyright issues found`
  - **Embedded Disclosures:** Synthetic built-in Deal-Desk policy preset (zero customer PII); local `kokoro-onnx` (`af_heart`) synthetic voice narration; pure live-LLM waiting spinners accelerated `3.5x` (S3) and `4.5x` (S5) with on-screen disclosure badge (`1.0x` on all clicks, SSE completions, and sub-10ms Z3 evaluations); music `off`.
- **Logged-Out Verification (`2026-12-23`):**
  - **YouTube oEmbed (`GET https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v=DMIvWty4GEY&format=json`):** **HTTP 200** (`title: "AxiomForge — Neuro-Symbolic Policy Compiler & Z3 Verifier (Zyrelyx Global AI Hackathon)"`, `author_name: "Emmanuel Bamigboye"`).
  - **Fresh Cookie-Free Incognito Headless Chromium (`browser.newContext()` -> `https://youtu.be/DMIvWty4GEY`):** **HTTP 200** -> redirects cleanly to `https://www.youtube.com/watch?v=DMIvWty4GEY`, `ytInitialPlayerResponse.playabilityStatus.status == "OK"`, `videoDetails.isPrivate == false`, `videoDetails.lengthSeconds == "178"`.
- **Downstream Artifact Resolution & Mandatory Cleanup:**
  - Resolved `TBD-post-build:demo-video-url` -> `https://youtu.be/DMIvWty4GEY` in `docs/gates/submission-draft.md` and `docs/demo/2026-12-23-demo-script.md` (§7 & §8).
  - Deleted `demo/storage-state*.json` (and verified zero `storage-state*.json` or wallet profiles exist anywhere in the workspace; `demo/build/`, `demo/exports/`, and `.env` verified git-ignored and uncommitted).

### Gate 5A — High-RPD Live Server Config & 3-Preset Cache Warm (`done` — 2026-12-23)
- **Model Drift Caught & Fixed (Zero Key Echo):** Remote server `.env` previously held `GEMINI_MODEL=gemini-3-flash-preview` (20 RPD) and `GROQ_MODEL=qwen/qwen3.8-27b`. Updated in place (`chmod 600` verified) to `GEMINI_MODEL=gemini-3.5-flash-lite` and `GROQ_MODEL=openai/gpt-oss-120b`, restarted `uvicorn` via systemd `Restart=always` (`PID 1515010` -> `PID 1534861`, `systemctl is-active axiomforge` -> `active`), and confirmed active process `/proc/1534861/environ` serves both high-RPD models.
- **3-Preset Cache Warm & Instant-Hit Proof (`https://axiomforge.51-20-253-44.sslip.io`):**
  - `deal-desk`: `status=completed`, `cache_hit=True`, `pv_status=UNSAFE`, `total_defects=27`
  - `credit-underwriting`: warmed on `gemini:gemini-3.5-flash-lite` + `z3-smt:z3-4.16.0` (`14.3s`), verified `cache_hit=True`, `pv_status=UNSAFE`, `total_defects=6`
  - `data-access`: warmed on `gemini:gemini-3.5-flash-lite` + `z3-smt:z3-4.16.0` (`28.6s`, after retrying 1 transient Formalizer schema miss), verified `cache_hit=True`, `pv_status=UNSAFE`, `total_defects=4`
  - Final `GET https://axiomforge.51-20-253-44.sslip.io/health` -> **HTTP 200** `{"status": "ok", "z3_version": "4.16.0", "db_ready": true, "providers": {"gemini_configured": true, "groq_configured": true}, "cache_entries": 3}`.

### Gate 5B — Resolve `TBD-post-build:` Markers & Schema Check (`done` — 2026-12-23)
- **Files Updated:** `README.md` (lines 8–12: YouTube URL `https://youtu.be/DMIvWty4GEY`, live URL `https://axiomforge.51-20-253-44.sslip.io`, relative visual preview `docs/design/build/landing-desktop.png`) and `docs/gates/submission-draft.md` (lines 6, 15, 17, 23–24).
- **Direct Verification:** `R5-agent-ai v1` PowerShell README schema check -> **`PASS`**; `Select-String` for `TBD-post-build` across `README.md` and `docs/gates/submission-draft.md` -> **`0` remaining matches**.

### Gate 5C — Internal VPS Metadata Privacy Scrub & Git History Audit (`done` — 2026-12-23)
- **Working-Tree Scrub:** Removed non-secret internal VPS probe metadata (unrelated host IP, internal SSH aliases/usernames/home paths, and co-hosted Nginx site/port details) from `docs/gates/2026-12-23-gate-ledger.md` and `docs/guide/2026-12-22-zyrelyx-global-ai-hackathon-runsheet.md`, preserving public `https://axiomforge.51-20-253-44.sslip.io`.
- **Direct Working-Tree Verification:** Repo-wide `git grep` confirmed **0** remaining internal VPS metadata matches across the entire working tree (only public GitHub org name `Dotman-Bei/axiomforge` and public YouTube handle `@Heisbei_` remain).
- **Honest Git-History Audit (No Rewrite Performed):** Prior commits on `main` still contain those scrubbed strings in git history (`7c80c11`, `68deb7f`, `15362b2` for unrelated IP & co-hosted Nginx site name; `7c80c11`, `4c56c5c`, `b476321`, `15362b2`, `0d478bd`, `867dd9b`, `15e336f`, `77388e9` for internal SSH alias). User explicitly chose to keep commit history as-is before Gate 6.

### Gate 6 — Flip `Dotman-Bei/axiomforge` `PRIVATE` -> `PUBLIC` (`done` — 2026-12-23)
- **Identity & Pre-Flip Safety Check:** `gh auth status` confirmed signed-in account `Dotman-Bei`; `git ls-files` confirmed zero tracked `.env` or `storage-state*` files; secret-pattern scan confirmed zero real keys (only mock sanitizer test strings in `backend/tests/test_llm_router.py` & plan doc).
- **Visibility Flip:** Executed `gh repo edit Dotman-Bei/axiomforge --visibility public --accept-visibility-change-consequences`; `gh repo view Dotman-Bei/axiomforge --json nameWithOwner,visibility,url` confirmed `"visibility": "PUBLIC"`.
- **Logged-Out Verification (zero auth headers / cookies):**
  - `GET https://github.com/Dotman-Bei/axiomforge` -> **HTTP 200** (`<title>GitHub - Dotman-Bei/axiomforge: Neuro-symbolic multi-agent policy compiler, Z3 formal contradiction prover, and proof-carrying decision API. · GitHub</title>`)
  - `GET https://api.github.com/repos/Dotman-Bei/axiomforge` -> **HTTP 200** (`private: False`, `visibility: "public"`)
  - `GET https://api.github.com/repos/Dotman-Bei/axiomforge/readme` (`application/vnd.github.html+json`) -> **HTTP 200** (`https://axiomforge.51-20-253-44.sslip.io`: `True`, `https://youtu.be/DMIvWty4GEY`: `True`, `landing-desktop.png`: `True`, `TBD-post-build`: `False`)
  - `HEAD https://raw.githubusercontent.com/Dotman-Bei/axiomforge/main/docs/design/build/landing-desktop.png` -> **HTTP 200** (`image/png`, `910,735` bytes)

### Gate 7 — Devpost Submission Draft Fill (`done` — 2026-12-23)
- **Verified Devpost Identity:** `Emmanuel Bamigboye` (`@Heisbei`, `https://devpost.com/Heisbei`) — confirmed registered for Zyrelyx Global AI Hackathon.
- **Draft URLs (`3/5` agent-filled, `5/5` completed after Tier-B user file uploads):**
  - Public Project Page: `https://devpost.com/software/axiomforge-b8d9vp`
  - Manage Submissions: `https://devpost.com/submit-to/32231-zyrelyx-global-ai-hackathon/manage/submissions`
- **Server-Persisted Fields Verified:** Project Name (`AxiomForge`), Tagline (`137` chars), Story Markdown (`5,599` chars incl. verbatim Third-Party Disclosures), `12/12` Built With tags (`python`, `fastapi`, `pydantic`, `z3-solver`, `sqlite`, `typescript`, `react`, `vite`, `docker`, `google-gemini`, `groq`, `server-sent-events`), both Try-It-Out links (`https://axiomforge.51-20-253-44.sslip.io` & `https://github.com/Dotman-Bei/axiomforge`), and Video Demo (`https://youtu.be/DMIvWty4GEY`).
- **Tier-B User File-Picker Uploads Completed & Verified:**
  1. Cover thumbnail (`landing-desktop.png` -> `333x222`, `complete: true`) and gallery screenshot (`543x573`, `alt="AxiomForge – screenshot 1"`, `complete: true`).
  2. Step 4/5 (`Additional info`) required archive: `Current File: axiomforge-source.zip`.

### Gate 8 — Final Devpost Submission Confirmation (`done` — 2026-12-23)
- **Human-Only Execution (Tier C):** User directly verified eligibility, accepted Official Rules & Devpost Terms of Service, and clicked **`Submit project`** on Step 5/5 (`2026-12-23 ~20:53 GMT+1`, ~7d 19h ahead of the Dec 31, 2026 4:15 PM GMT+1 deadline).
- **Read-Only Live Browser Verification (`browser` subagent, zero mutating clicks):**
  - **Public Submission URL:** `https://devpost.com/software/axiomforge-b8d9vp` (`<title>AxiomForge | Devpost</title>`, `<h1>AxiomForge</h1>`)
  - **Verbatim Confirmation Banner:** `Project submitted! Continue to edit your project until the hackathon deadline: December 31, 2026 at 10:15am EST.`
  - **Manage Submissions Card Badge:** `SUBMITTED` (`5/5 steps done`; `Current File: axiomforge-source.zip`)
  - **Hackathon Submission Badge (`#submissions`):** `SUBMITTED TO` -> `Zyrelyx Global AI Hackathon`
  - **Rendered Media & Links Verified on Public Page:**
    - Thumbnail (`333x222`, `complete: true`) & Gallery Image (`543x573`, `complete: true`)
    - YouTube Embed (`786x556`): `https://www.youtube.com/embed/DMIvWty4GEY` (`AxiomForge — Neuro-Symbolic Policy Compiler & Z3 Verifier (Zyrelyx Global AI Hackathon)`)
    - Try-It-Out Links (`2/2`): `https://axiomforge.51-20-253-44.sslip.io/` & `https://github.com/Dotman-Bei/axiomforge`
    - Built With Tags (`12/12`): `docker`, `fastapi`, `google-gemini`, `groq`, `pydantic`, `python`, `react`, `server-sent-events`, `sqlite`, `typescript`, `vite`, `z3-solver`
