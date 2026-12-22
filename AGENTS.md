# Project Rules (Antigravity Build System)

This project is built with the **Antigravity Build System** pipeline (`architect` → `orchestrator` → stateless `build-executor` subagents).

## Standing Rules

- **Single source of truth:** `docs/build/specs/`, `docs/build/plans/`, and `docs/build/manifest.json` (or legacy `docs/superpowers/` if present) govern implementation. On any conflict between memory and committed files, the committed file wins.
- **TDD & honest gates:** Every task follows failing test → confirm fail → minimal implementation → prove gate → scoped commit. Never weaken assertions or stub modules to force a green gate.
- **Strict scope per task:** Executors modify only the paths declared in the task's `Files:` list (plus incidental lockfiles) and never run git commit/push/checkout/reset.
- **Safety floor:** Never commit secrets, `.env` values, private keys, mnemonics, or `storage-state*.json`. Secrets are referenced by environment variable name only. Tasks marked `human_gate: true` (deploys, signed transactions, fund movement, key operations) must never be auto-dispatched to an executor subagent.
- **Model routing:** Plans declare abstract `Effort:` (`low|medium|high|xhigh|max`) and optional `Model tier:` (`top|standard|fast`). Concrete Antigravity models are bound at dispatch time per `.agents/routing.json` and `docs/tollgate/*-tollgate.md`.
