# Gate Ledger — AxiomForge (Zyrelyx Global AI Hackathon 2026)

- **Campaign:** Zyrelyx Global AI Hackathon (`https://zyrelyx-global-ai-hackathon.devpost.com/`)
- **Canonical Repo:** `Dotman-Bei/axiomforge` (`main` @ `0d478bd` / UI `57de773`, visibility: `PRIVATE`)
- **Hard Deadline:** December 31, 2026 @ 4:15 PM GMT+1 (`15:15 UTC` / `10:15 AM EST`)
- **Active Pass:** **Step 3a — Keys + Live Deploy** (`deploy-and-docs:5`, `human_gate: true`, `gate_profile: "deploy"`)
- **Parked Pass:** **Step 3b — Closing** (URL resolution, repo-public flip, Devpost draft & final submit — ready to resume now that Step 2.5 `/demo-studio` resolved the 2:58 Unlisted YouTube video URL `https://youtu.be/DMIvWty4GEY`)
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
| **1** | Provision `GEMINI_API_KEY` (Google AI Studio free tier — primary LLM `gemini-3.5-flash-lite` / `gemini-3-flash-preview`) | **B** — Google account login, OAuth/ToS acceptance, possible 2FA/CAPTCHA | `3a (keys + deploy)` | `browser` subagent opens `https://aistudio.google.com/apikey` -> pause for user sign-in & key creation -> store key locally in git-ignored `.env` (`GEMINI_API_KEY=...`) -> verify via non-echoing `run_command` Python/`curl` probe against Gemini API returning HTTP 200 *(if user already holds a key, place directly in `.env` and run probe only)* | Sign into Google AI Studio, accept ToS if prompted, create/provide key into git-ignored `.env` | Free tier requires no card; secret never committed, logged, or echoed in output | `done` |
| **2** | Provision `GROQ_API_KEY` (Groq Console free tier — failover LLM `openai/gpt-oss-120b` / `qwen/qwen3.8-27b`) | **B** — Groq login/OAuth, possible Cloudflare Turnstile/CAPTCHA or email OTP | `3a (keys + deploy)` | `browser` subagent opens `https://console.groq.com/keys` -> pause for user sign-in/CAPTCHA/OTP & key creation -> store key locally in git-ignored `.env` (`GROQ_API_KEY=...`) -> verify via non-echoing `run_command` Python/`curl` probe against Groq API returning HTTP 200 *(if user already holds a key, place directly in `.env` and run probe only)* | Sign into Groq Console, pass any CAPTCHA/OTP, create/provide key into git-ignored `.env` | Free tier requires no card; powers live `Inject Primary Timeout` failover switch; secret never committed or logged | `done` |
| **3A** | Live cloud deploy on **Render** free tier (`deploy-and-docs:5`, `render.yaml`) | **B** — Render login, GitHub OAuth repo grant, secret entry | `3a (keys + deploy)` | Skipped in favor of Gate 3C (24/7 SSH VPS `heisbei`) | — | Free tier spins down (~30–60s cold start) | `declined (skipped for 3C)` |
| **3B** | Live cloud deploy on **Fly.io** (`deploy-and-docs:5`, `fly.toml`) | **C + B** — Payment card/billing setup (Tier C) + `flyctl` | `3a (keys + deploy)` | Skipped in favor of Gate 3C (24/7 SSH VPS `heisbei`) | — | Requires payment card on file | `declined (skipped for 3C)` |
| **3C** | **Selected:** 24/7 VPS deploy on **`heisbei`** (`51.20.253.44`) for `deploy-and-docs:5` (`human_gate: true`, `gate_profile: "deploy"`) — single-origin FastAPI + built Vite SPA behind Nginx + Let's Encrypt HTTPS (`https://axiomforge.51-20-253-44.sslip.io`) on unused port `127.0.0.1:8085` | **B** — Agent stages app, venv, server `.env`, systemd unit & Nginx config over SSH; **human runs `sudo` install/Nginx/Certbot** (`SUDO_NOPASSWD:NO` on `heisbei`) | `3a (keys + deploy)` | **Recommended (~193 MB disk — safe for VPS):** (1) Build `frontend/dist` locally and upload `backend/` + `frontend/dist/` to `heisbei:~/axiomforge/` over SSH (`tar`); (2) install user-local `uv` & sync Python 3.12 + backend deps into `~/axiomforge/backend/.venv`; (3) stream server `.env` (`chmod 600`, zero echo) with `GEMINI_API_KEY`, `GROQ_API_KEY`, `GEMINI_MODEL=gemini-3.5-flash-lite`, `GROQ_MODEL=openai/gpt-oss-120b`, `AXIOMFORGE_DB_PATH=/home/heisbei/axiomforge/data/axiomforge.db`, `AXIOMFORGE_FRONTEND_DIST=/home/heisbei/axiomforge/frontend/dist`, `AXIOMFORGE_TRUST_PROXY=true`, `PORT=8085`; (4) stage systemd unit (`Restart=always`, persistent SQLite) + Nginx site config (`proxy_pass http://127.0.0.1:8085`, **`proxy_buffering off; proxy_cache off; proxy_read_timeout 300s;`** for SSE) without touching `convocation-poster`; (5) pause for user `sudo` step to enable systemd unit, enable Nginx site, and run `certbot --nginx -d axiomforge.51-20-253-44.sslip.io --redirect`; (6) verify `GET https://axiomforge.51-20-253-44.sslip.io/health`. | Confirm domain (`axiomforge.51-20-253-44.sslip.io`) and run the prepared `sudo` Nginx/Certbot/systemd command on `heisbei` | Native `uv`+`uvicorn`+`frontend/dist` (~193 MB) keeps disk healthy (`41G` free). Existing site `https://51-20-253-44.sslip.io` (`127.0.0.1:5391`) untouched | `done` |
| **4** | Incognito live-URL smoke test & browser verification (`deploy-and-docs:5` gate verification) | **A** — Agent-runnable with per-gate consent (non-interactive CLI + unauthenticated browser check) | `3a (keys + deploy)` | (1) `run_command`: `uv run --project backend python scripts/smoke_e2e.py --base-url https://axiomforge.51-20-253-44.sslip.io` proving `"health_ok": true`, `"spa_ok": true`, `"certified_safe": true`, `"decide_z3_verified": true`; (2) unauthenticated incognito browser check on `/` & `/app` (zero login wall, zero CORS errors, zero console errors); (3) record live URL + evidence in ledger & manifest verification commit (`allow_empty: true`) | None | Passed end-to-end after hotfix `465ab6f` + Gate 3C re-sync (`certified_safe: true`, `1.776 ms` `/decide`, zero console/CORS errors) | `done` |
| **4B** | Consented Unlisted YouTube demo video upload (`Step 2.5 /demo-studio`, Stage 8) | **B** — Verified live YouTube Studio session identity (`Emmanuel Bamigboye / @Heisbei_`) + user file-picker selection in open modal + separate upload consent after Stage 7 Watch Gate | `2.5 (demo-studio)` | `browser` subagent verifies signed-in channel (`@Heisbei_`) -> user selects `demo/exports/demo-final.mp4` (`2:57.8`, `-14.6 LUFS`) -> `browser` subagent populates §7 Title, Description + Disclosures, Audience (`Not made for kids`), Tags, sets **Visibility: Unlisted**, saves, and confirms processing -> logged-out oEmbed + cookie-free incognito Chromium verification -> resolve `submission-draft.md` `demo-video-url` -> delete `demo/storage-state*.json` | Watch final cut + separate upload consent + select `demo-final.mp4` in open YouTube Studio modal | Supervised non-ToS-clean browser automation of user's own content (explicitly authorized in kickoff + Stage 8 consent); zero credentials handled; verified Unlisted (`https://youtu.be/DMIvWty4GEY`, `2:58`) | `done` |
| **5** | Resolve `TBD-post-build:` markers in `README.md` & `docs/gates/submission-draft.md` | **A** — Agent-runnable with per-gate consent | `3b (closing — PARKED)` | `edit_file` to fill `live-demo-url`, `demo-video-url` (2–4 min Public/Unlisted from Step 2.5), and `demo-screenshot`; re-run `R5-agent-ai v1` README schema check via `run_command`; commit & push | None | Parked until Step 2.5 `/demo-studio` produces verified 2–4 min YouTube/Vimeo URL | `parked (Step 3b)` |
| **6** | Flip GitHub repo `Dotman-Bei/axiomforge` from `PRIVATE` to `PUBLIC` | **A** — Agent-runnable with per-gate consent | `3b (closing — PARKED)` | `run_command`: confirm `gh auth status` (`Dotman-Bei`), scan repo/history for zero secrets, run `gh repo edit Dotman-Bei/axiomforge --visibility public --accept-visibility-change-consequences`, confirm `visibility: PUBLIC` | None | Irreversible public exposure of repo & commit history; parked until Step 3b | `parked (Step 3b)` |
| **7** | Fill & save Devpost submission **draft** (`zyrelyx-global-ai-hackathon.devpost.com`) | **B** — Devpost login/identity check, possible CAPTCHA, draft preview review | `3b (closing — PARKED)` | `browser` subagent opens Devpost portal -> verifies live signed-in identity (pause for user if logged out/mismatch) -> populates project fields, tags, write-up, public repo URL, live URL, 2–4 min video URL, and thumbnail -> **saves draft only** (no final Submit) | Sign into Devpost if needed, pass CAPTCHA, review saved draft preview & verify eligibility (`Students only` sidebar vs `/rules`) | Parked until Step 3b; strictly separated from final submit consent | `parked (Step 3b)` |
| **8** | Final irreversible Devpost submission | **C** — Human-only final click & rules/eligibility attestation | `3b (closing — PARKED)` | After Gate 7 draft preview + separate explicit consent, user clicks final **Submit** directly in visible Devpost browser pane; `browser` subagent captures submission confirmation URL/evidence | Confirm eligibility (`Students only` + excluded jurisdictions), accept hackathon rules/IP license, click final Submit | Irreversible official hackathon submission before Dec 31, 2026 @ 4:15 PM GMT+1; parked until Step 3b | `parked (Step 3b)` |

---

## Recommended Execution Order (Pass 3a Only)

1. **Gate 1 (`GEMINI_API_KEY`)** — `done` (`gemini-3.5-flash-lite` & `gemini-3-flash-preview` HTTP 200).
2. **Gate 2 (`GROQ_API_KEY`)** — `done` (`openai/gpt-oss-120b` & `qwen/qwen3.8-27b` HTTP 200).
3. **Gate 3C (`heisbei` VPS deploy — `deploy-and-docs:5`)** — `done` (backend re-synced at `465ab6f`; upgraded V1 `frontend/dist/` from `57de773` atomically synced & verified live at `https://axiomforge.51-20-253-44.sslip.io`). *(Gates 3A Render & 3B Fly.io skipped.)*
4. **Gate 4 (`smoke_e2e.py` + Incognito Browser Check)** — `done` (`"certified_safe": true`, `1.776 ms` `/decide`, zero login wall, zero console/CORS errors).
5. **Hand off to Step 2.5 (`/demo-studio`)** to record the 2–4 min walkthrough video against the verified live deployment, then return for **Step 3b (Gates 5–8)**.

---

## Read-Only VPS Probe Findings (2026-12-23 — Zero Services Modified)

- **`bei` (`13.50.243.109`, user `ubuntu`):** SSH port 22 timed out (`Connection timed out`).
- **`heisbei` (`51.20.253.44`, user `heisbei`):** SSH key auth succeeded immediately (`BatchMode=yes`).
  - **OS / CPU / RAM:** `Ubuntu 26.04.1 LTS` (`7.0.0-1018-aws`), `2 vCPU`, `7.6 GiB RAM` (`4.8 GiB` available).
  - **Disk Space:** `/dev/root` `77G` total, `74G` used, **`3.0G` free (`97%` full)** — **Docker is NOT installed** (`docker: command not found`), so native `uv` + `uvicorn` + prebuilt `frontend/dist` (~150 MB) is strongly preferred over installing Docker (~2.5+ GB).
  - **Installed Runtimes / Tools:** `python3` (`3.14.4`), `node` (`v22.22.1`), `npm` (`9.2.0`), `git` (`2.53.0`), `gh` (`2.46.0`, logged out), `nginx` (`1.28.3`, **active**), `certbot` (`4.0.0`); `uv`, `docker`, `caddy`, `pm2`, `cloudflared` not installed.
  - **Sudo:** `sudo -n true` -> `NO` (requires interactive password -> Tier-B human step for `/etc/nginx`, `certbot`, and systemd unit install).
  - **Existing Reverse Proxy & Ports:** Nginx listens on `:80` and `:443`; sole enabled site is `/etc/nginx/sites-enabled/convocation-poster` serving `https://51-20-253-44.sslip.io` -> `http://127.0.0.1:5391` (Certbot Let's Encrypt). Ports `8000` and `8085` are completely unused (`127.0.0.1:8085` selected). Zero existing services touched.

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

### Gate 3C — Live 24/7 VPS Deploy on `heisbei` (`done` — 2026-12-23)
- **Live URL (`AXIOMFORGE_LIVE_URL`):** `https://axiomforge.51-20-253-44.sslip.io`
- **Runtime & Storage:** Native `uv 0.14.0` + Python `3.12.16` + `z3-solver 4.16.0.0` (`systemd` service `axiomforge`, `Restart=always`, bound to `127.0.0.1:8085`, persistent SQLite WAL at `/home/heisbei/axiomforge/data/axiomforge.db`, server `.env` `chmod 600` with `GEMINI_MODEL=gemini-3.5-flash-lite` & `GROQ_MODEL=openai/gpt-oss-120b`; total footprint `193 MB`, `41G` disk free).
- **Reverse Proxy & TLS:** Nginx `1.28.3` (`/etc/nginx/sites-enabled/axiomforge`) with SSE buffering off (`proxy_buffering off; proxy_cache off; proxy_read_timeout 300s;`) + Certbot Let's Encrypt TLS + HTTP->HTTPS `301` redirect.
- **Direct Verification:**
  - `GET http://axiomforge.51-20-253-44.sslip.io/health` -> **301** to `https://axiomforge.51-20-253-44.sslip.io/health`
  - `GET https://axiomforge.51-20-253-44.sslip.io/health` -> **HTTP 200** `{"status": "ok", "z3_version": "4.16.0", "db_ready": true, "providers": {"gemini_configured": true, "groq_configured": true}, "cache_entries": 0}`
  - `GET https://axiomforge.51-20-253-44.sslip.io/` & `/app` -> **HTTP 200** `text/html; charset=utf-8`
  - `GET https://axiomforge.51-20-253-44.sslip.io/api/v1/presets` -> **HTTP 200** (`3` presets)
  - `systemctl is-active axiomforge nginx` -> `active` / `active`
  - Existing hosted site `https://51-20-253-44.sslip.io/` -> **HTTP 200** (untouched)

### Gate 3C Re-Sync — Patched Backend Deployed on `heisbei` (`done` — 2026-12-23)
- **Source Commit:** `465ab6f` (includes `7af9841` Gemini 3 `thinkingConfig` + `90s` timeout + `503` retry, `3cde6ca` nested `Expr` AST prompt examples + negative span clamping, `465ab6f` updated model defaults).
- **Sync & Restart:** Uploaded `backend/axiomforge/api/{agents.py,config.py,llm_router.py}` via `scp` to `heisbei:~/axiomforge/backend/axiomforge/api/`, cleared `__pycache__`, and restarted `uvicorn` cleanly via systemd `Restart=always` (`PID 1504715` -> `PID 1515004`, `systemctl is-active axiomforge` -> `active`).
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

### Gate 3C UI Sync — Upgraded V1 Frontend (`57de773`) Deployed on `heisbei` (`done` — 2026-12-23)
- **Source Commit:** `57de773` (`feat(frontend): V1 Oxide-grade visual elevation pass`)
- **Sync Method:** Packaged local `frontend/dist/` into a tarball, uploaded via `scp` to `heisbei`, extracted into `~/axiomforge/frontend/dist.new`, and performed an atomic directory swap onto `~/axiomforge/frontend/dist/` (old `index-CLUyZZah.js` / `index-CaH8jVzA.css` cleanly removed; `backend/`, `.env`, and `data/` completely untouched; `systemctl is-active axiomforge nginx` -> `active` / `active`).
- **SHA256 Parity (Local == Remote `heisbei:~/axiomforge/frontend/dist/`):**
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
