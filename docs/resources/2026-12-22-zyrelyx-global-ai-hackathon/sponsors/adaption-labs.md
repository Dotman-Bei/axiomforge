# Sponsor Brief — Adaption Labs

- **Sponsor Name:** Adaption Labs (`https://adaptionlabs.ai/`)
- **Devpost Link:** `https://adaptionlabs.ai/app` (sole listed sponsor on `https://zyrelyx-global-ai-hackathon.devpost.com/`)
- **Fetched:** 2026-12-22 (live read-only browser check of `adaptionlabs.ai`, `adaptionlabs.ai/app`, `docs.adaptionlabs.ai` + `search_web` verification)
- **Extraction Depth:** Light-to-Targeted (no dedicated cash bounty, no mandatory SDK integration, and no participant credit code published on Devpost)

---

## 1. Role in Zyrelyx Global AI Hackathon

- **Reward Role:** Sole official sponsor underwriting the 1st, 2nd, and 3rd place prize packages as **Adaption Labs AI Infrastructure** platform credits for synthetic data & custom model deployment:
  - 1st Place: `$1,750 USD` per team member (up to 4 members = `$7,000` max)
  - 2nd Place: `$1,250 USD` per team member (up to 4 members = `$5,000` max)
  - 3rd Place: `$750 USD` per team member (up to 4 members = `$3,000` max)
- **Integration Requirement:** **OPTIONAL (NOT mandatory).** Neither Overview, Rules, nor Resources requires using Adaption Labs APIs or SDKs to qualify or win.
- **Participant Free Credits on Devpost:** **None advertised** on `/resources` or `/updates`. (Public AutoScientist schema on `adaptionlabs.ai` notes `"price": "0", "description": "Free to try"` behind app sign-in, while `https://adaptionlabs.ai/pricing` returns HTTP 404.)

---

## 2. Official Documentation & Links

- **Public API Docs (Stainless-powered, no login required):** https://docs.adaptionlabs.ai/
- **Getting Started Guide:** https://docs.adaptionlabs.ai/introduction/getting-started/
- **API Reference:** https://docs.adaptionlabs.ai/api and https://docs.adaptionlabs.ai/api/python
- **Public Docs GitHub Repo:** https://github.com/adaptionlabs/adaption-api-docs
- **GitHub Org (Agent/IDE plugins):** https://github.com/adaptionlabs
- **MCP Integration Docs:** https://docs.adaptionlabs.ai/tools/mcp/
- **OAuth Docs:** https://docs.adaptionlabs.ai/oauth/
- **Private App / Login Portal:** https://adaptionlabs.ai/app (`noindex, nofollow` workspace login; auth route `https://adaptionlabs.ai/app/auth`)
- **Community / Support:** Discord (`https://discord.gg/sHhG8kwVav`), Support (`https://docs.adaptionlabs.ai/resources/support`), FAQ (`https://docs.adaptionlabs.ai/resources/faq/`)

---

## 3. Verified SDK & API Overview (Optional Reference Only)

- **API Base URL:** `https://api.prod.adaptionlabs.ai/api/v1`
- **Python SDK:** `pip install adaption` *(API reference lists `Python 0.0.1` as of 2026-12-22)*
- **Authentication:** API key prefixed `pt_live_...`, read from environment variable `ADAPTION_API_KEY` (generated in the Adaption web app under `Settings -> API keys`; never commit secrets).
  ```python
  from adaption import Adaption

  client = Adaption()  # reads ADAPTION_API_KEY from environment
  ```
- **Three Documented API Pillars:**
  1. **Adaptive Data (`/api/v1/datasets`):**
     - Ingest from local files, HuggingFace, Kaggle, Google Sheets, or public S3/Cloud Storage (`datasets.create`, `datasets.upload`).
     - Optimize, adapt, augment, translate/localize (242 languages), extend multi-turn trajectories, generate synthetic datasets (`/api/v1/datasets/invent`), evaluate dataset quality (`/evaluation`), combine, and export.
     - Supports `brand_controls.blueprint` for persistent policy/specification steering on generated completions.
  2. **AutoScientist (`/api/v1/autoscientist`, `/api/v1/training_models`):**
     - Automated training/research loop co-optimizing data and training recipes to produce trained model weights/checkpoints (`create`, `recommend_hyperparams`, `get`, `list`, `cancel`, `download`, `list_models`).
  3. **Inference Stacks (`/responses`, `/chat/completions`, `/stacks`, tools & models):**
     - Response / chat-completion endpoints, tool listing, and inference stack management.
- **Agent / IDE Connectors:** Public docs list MCP server support plus plugins for Cursor, Claude, ChatGPT & Codex, Hermes, Kilo Code, and OpenCode.

---

## 4. Known Gotchas & Gaps

- **No Free-Tier Quota Published:** `https://adaptionlabs.ai/pricing` returns **404**, and `https://adaptionlabs.ai/app` is login-gated (and timed out waiting on client asset bundles in a read-only unauthenticated browser check). Do **not** assume unlimited free inference/training credits during the build window.
- **Early SDK Version:** Python SDK is listed at `0.0.1` — treat as early-stage if you consider optional integration, and do not make core demo reliability depend on an unverified gated API when the hackathon itself imposes zero Adaption Labs requirement.
