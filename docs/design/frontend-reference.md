# Frontend Visual Reference — AxiomForge

- **Date:** 2026-12-22
- **Product One-Liner:** AxiomForge is an enterprise neuro-symbolic policy compiler, Z3 formal verifier, autonomous policy mediator, and sub-10ms proof-carrying decision API for AI/risk/compliance engineers and hackathon judges — the UI must evoke **mathematical precision and verifiable engineering authority**.
- **Reference Screenshots Directory:** `docs/design/ref/` (`oxide-desktop.png`, `oxide-mobile.png`, `keplr-desktop.png`, `keplr-mobile.png`, `parallel-desktop.png`, `parallel-mobile.png`).
- **Originality Rule:** Reproduce layout grammar, hierarchy, color tokens, typography scale, border geometry, and interactive console patterns ONLY — never copy Oxide's logo, brand name, hardware rack photography, illustrations, or copy.

---

## Chosen

- **Name:** Oxide Computer Company
- **Seesaw Entry URL:** https://www.seesaw.website/websites/oxide
- **Live URL:** https://oxide.computer/
- **Seesaw Categories:** `Cloud`, `Developer Tools`, `Developers`, `Hardware`, `Infrastructure`, `Networking`
- **One-Line Reason:** Oxide Computer Company, because its obsidian-dark hairline grid, phosphor-emerald verification telemetry badges, uppercase monospace technical index labels, and built-in dark Web Console showcase translate directly into both an authoritative engineering landing page (`/`) and a high-density Z3 formal-verification workbench (`/app`).

---

## Shortlist (Why the Other Two Lost)

1. **Keplr** (`https://www.seesaw.website/websites/keplr` → `https://www.kepler.ai/`, `docs/design/ref/keplr-desktop.png`, `keplr-mobile.png`):
   - **Why it lost:** Inspecting the real full-page desktop and mobile screenshots revealed large blank white regions where scroll-gated sections failed to paint statically, paired with a conventional centered hero that lacks a dense multi-pane console grammar for streaming agent checkpoints, redline diffs, and live API testing.
2. **Parallel Web Systems** (`https://www.seesaw.website/websites/parallel` → `https://parallel.ai/`, `docs/design/ref/parallel-desktop.png`, `parallel-mobile.png`):
   - **Why it lost:** Its bright sky-blue hero banner, safety-orange CTAs, and spacious consumer-editorial marketing cards feel like a web-search marketing site rather than a formal-methods SMT compiler and deterministic decision engine; mid-page lazy blocks also left empty grey placeholders in the live capture.

---

## Layout Archetype

`dark systems-engineering telemetry console`

---

## Page Anatomy

### 1. Landing Page (`/`) — Top-to-Bottom Section Order

Directly mirrors `oxide-desktop.png` / `oxide-mobile.png` while adapting every visual block to AxiomForge's neuro-symbolic Z3 compiler and 3 built-in presets:

1. **Sticky Top Navigation Bar (`64px` height, single line on desktop):**
   - Left: AxiomForge geometric monogram + wordmark (`AXIOMFORGE` in phosphor-emerald `#00D892`).
   - Center: 4 uppercase wide-tracked monospace anchor links (`ARCHITECTURE`, `PROOFS`, `CONSOLE`, `PRESETS`).
   - Right: Secondary mono text link (`OPEN WORKBENCH` → `/app`) + signature dark-emerald bordered CTA button (`AUDIT POLICY` → `/app?preset=deal-desk`).
   - Mobile (`< 768px`): Compact brand left + single primary `WORKBENCH` CTA + collapsible menu toggle; single-row bar `<= 60px`.
2. **Asymmetric Hero (`min-h-[680px]` / fits cleanly in `1440×900` above the fold, max `pt-16`):**
   - 12-column desktop grid (`grid-cols-1 lg:grid-cols-12`, hairline bottom border `#1F2124`).
   - Left column (`lg:col-span-6`, vertical stack):
     - Upper technical terminal frame (`#06090B` inset panel, `1px solid #1F2124`, `3px` radius) with mono tab header (`Z3 SMT`, `DECIDE API`, `DAG`) displaying a real deterministic verification trace snippet (`compile_policy_to_z3 -> 0 contradictions · 0 gaps · 0 breaches -> CERTIFIED_SAFE · 2.1ms`).
     - Lower display headline (`h1`, `48px`–`56px`, regular/medium Swiss sans, max 2 lines): *"Enterprise policies that prove themselves safe."*
     - Concise 1-sentence subtext (`<= 20 words`, `#9D9E9F`): *"Compile plain-English governance into Z3 SMT proofs, repair conflicts automatically, and serve sub-10ms verified decisions."*
     - Action row: Primary dark-emerald CTA (`LAUNCH WORKBENCH` → `/app`) + ghost hairline CTA (`TRY DEAL-DESK PRESET` → `/app?preset=deal-desk`).
   - Right column (`lg:col-span-6`): Structured dark telemetry showcase panel (`#0E1317`, `1px solid #1F2124`) showing a live-styled architectural proof schematic (4-node DAG pipeline `ClauseExtractor -> Formalizer -> AdversarialVerifier -> PolicyMediator` + live proof-status matrix with phosphor-emerald `UNSAT CORE` / `CERTIFIED_SAFE` indicators).
   - Bottom hero strip (separated by `1px solid #1F2124`): 4 quiet monospaced engineering invariant badges (`Z3 4.13 SMT`, `ZERO EXEC/EVAL`, `SUB-10MS /DECIDE`, `NO LOGIN WALL`).
3. **Two-Tone Editorial Statement + Asymmetric Showcase Band:**
   - Single-column lead statement (`max-w-4xl`, `28px`–`34px` regular sans) using Oxide's signature two-tone emphasis: bright `#DEDEDE` opening phrase + muted `#8A9096` middle clause + bright `#DEDEDE` closing sentence (*"One deterministic pipeline. Plain English in, formal Z3 proofs and verifiable clauses out. Every decision carries a SHA-256 witness."*).
   - Directly below: 2-column asymmetric technical showcase (`lg:grid-cols-12`, 4 cols left compact status card showing `CERTIFIED_SAFE` certificate summary + 8 cols right wide clause-to-Z3 IR compilation diagram).
4. **4-Column Telemetry Proof Pillars (`grid-cols-1 sm:grid-cols-2 lg:grid-cols-4`, `1px` grid borders):**
   - Mirrors Oxide's 4-column telemetry row (`ELASTIC COMPUTE / NETWORKING / POWER / STORAGE`).
   - Four equal hairline-bordered cards for AxiomForge's 4 formal Z3 proof classes:
     1. `01 CONTRADICTIONS` (mini paired-rule conflict bar readout + UNSAT core spec rows)
     2. `02 COVERAGE GAPS` (mini domain-partition matrix readout + multi-witness blocking spec rows)
     3. `03 SHADOWED RULES` (mini priority-tier masking readout + dead-rule pruning spec rows)
     4. `04 SAFETY INVARIANTS` (mini invariant-guard bar readout + forbidden-outcome proof spec rows)
   - Each card has an uppercase mono title with `->`, an `#06090B` mini telemetry visualization using `#00D892` / `#D95B7A` / `#2E3134` bars, and 3 tight `label + value` spec lines.
5. **2-Column Architecture Comparison ("Two Approaches"):**
   - Mirrors Oxide's *"Traditional on-prem"* vs *"The public cloud"* two-column hairline layout.
   - Left column (`border-t border-l border-[#1F2124]`): **Raw LLM Policy Guessing** — minimal geometric diagram + 4 bold-lead failure bullets (hallucinated edge cases, non-deterministic answers, `400ms–1800ms` latency, no proof trail).
   - Right column (`border-t border-l border-[#1F2124]`): **AxiomForge Neuro-Symbolic Z3** — minimal emerald-accented diagram + 4 bold-lead engineering bullets (exact `Decimal` ⇄ `z3.RealVal` parity, exhaustive 4-class proof check, `<10ms` zero-LLM `/decide`, cryptographic `proof_hash`).
6. **2×2 Feature Bento Grid:**
   - Bold display section header (`36px`–`42px`, `#DEDEDE`): *"LLM velocity meets mathematical certification."*
   - 2×2 asymmetric grid (`grid-cols-1 md:grid-cols-2 gap-4`):
     - Cell 1: **Bounded Self-Healing Formalizer** (compact dark console card showing `Attempt 1 Diagnostic -> Attempt 2 Validated` emerald chip)
     - Cell 2: **Sub-10ms Proof-Carrying API** (split terminal card showing `curl POST /decide` + JSON `proof_hash` response in `#002923` tint)
     - Cell 3: **Autonomous Policy Mediation** (clause redline diff mini-card showing `MODIFY` / `PRUNE` badges resolving defects `4 -> 0`)
     - Cell 4: **Parallel Raw-LLM vs. Z3 Ablation** (compact speedup telemetry readout comparing `Raw LLM` vs `Z3 Engine` latency & agreement)
7. **Full-Width Console Preview (`FIG. 1 · AXIOMFORGE WEB CONSOLE`):**
   - Mirrors Oxide's signature `FIG. 1 · OXIDE WEB CONSOLE` frame.
   - Mono caption `FIG. 1 · AXIOMFORGE VERIFICATION WORKBENCH` above a `#181A1D` bordered window (`1px solid #2E3134`) displaying a faithful preview of the live `/app` workbench (left sidebar, tabular verification rows, emerald `CERTIFIED_SAFE` pills) with a direct button to open `/app`.
8. **3-Column One-Click Enterprise Presets Launcher:**
   - Mirrors Oxide's hairline-divided workload grid.
   - 3 crisp clickable cards (`grid-cols-1 md:grid-cols-3`, `1px solid #1F2124`) routing straight to `/app?preset=<preset_key>` with zero login wall:
     1. **Deal-Desk & Margin Governance** (`/app?preset=deal-desk`) — 18 clauses · `gross_margin_pct < 60` hard invariant
     2. **Commercial Credit Underwriting** (`/app?preset=credit-underwriting`) — 15 clauses · sanctions hard invariant
     3. **Regulated PHI & Financial Access** (`/app?preset=data-access`) — 14 clauses · PHI MFA hard invariant
9. **Bottom Callout Banner + Compact Footer:**
   - Left: Display prompt (*"Verify your enterprise policy"* / *"Zero login wall. Open the workbench."*) + solid dark-emerald primary CTA (`LAUNCH WORKBENCH` → `/app`) + mono secondary link (`CUSTOM POLICY` → `/app`).
   - Right: Subtle phosphor-emerald vertical-bar matrix graphic (echoing Oxide's bottom-right matrix motif).
   - Footer (`border-t border-[#1F2124]`): Left brand mark + 3 compact link columns (`WORKBENCH`, `PRESETS`, `ARCHITECTURE`) + legal/hackathon attribution line.

---

### 2. Product App Workbench (`/app`) — Dedicated Console Shell

Directly inherits Oxide's `FIG. 1 · WEB CONSOLE` architecture (`#0A0E11` outer shell, `#12161A` console cards, `#181A1D` active inspector panes, `1px solid #1F2124` structural dividers, `#00D892` emerald proof indicators):

- **Top Console Bar (`56px`, sticky):**
  - Left: `AXIOMFORGE` link back to `/` + breadcrumb `/ WORKBENCH` + active `policy_id` / version badge (`v1 UNSAFE` in rose-crimson or `v2 CERTIFIED_SAFE` in emerald).
  - Center: Current UI-state telemetry pill (`IDLE` | `STREAMING SSE` | `CACHED REPLAY` | `UNSAFE` | `REPAIRING` | `CERTIFIED SAFE` | `RATE LIMITED 429` | `ERROR`).
  - Right: Memory-only **BYOK Credentials** toggle pill (`SERVER QUOTA` vs `BYOK: GEMINI/GROQ`) opening an inline collapsible credentials bar (never persisted to `localStorage`) + Z3 solver status tag.
- **Responsive Two-Column Console Layout (Desktop `1440px`: `260px` left rail + fluid `1fr` workspace; Mobile `390px`: stacked single column with horizontal scrollable section tabs):**
  - **Left Navigation & Intake Rail (`260px` desktop, collapsible/stacked on mobile):**
    - Section jumper (`01 POLICY INTAKE`, `02 EXECUTION TRACE`, `03 VERIFICATION & CLAUSES`, `04 MEDIATION & CERT`, `05 DECISION & ABLATION`) with live badge counters (defect count, checkpoints count, certified checkmark).
    - Quick Preset Switcher (3 enterprise presets — honors `?preset=` URL param on mount).
    - Fault-injection & cache switches (`force_fresh`, `inject_formalizer_fault`, `inject_primary_timeout`).
  - **Main Fluid Console Canvas (ordered stacked console panels, `gap-4`):**
    1. **Panel 01 — Policy Intake & Controls:** Policy title input, verbatim plain-English policy `<textarea>`, BYOK inline drawer (when expanded: provider select `gemini | groq`, password-masked API key input, clear button, memory-only notice), primary `AUDIT POLICY` button, and contextual `429 Rate Limited` banner (showing `Retry-After` seconds + one-click "Use BYOK Key" cue) or sanitized error alert with retry.
    2. **Panel 02 — Live Multi-Agent Execution Trace:** Ordered checkpoint strip & tabular event log (`ClauseExtractor`, `Formalizer`, `AdversarialVerifier`, `PolicyMediator`) showing attempt counter, status badge, compiler retry diagnostics, active provider + `provider_fallback` failover badge, `latency_ms`, and token totals. When `cache_hit === true`, renders an explicit top **Cache Provenance Bar** (`CACHED REPLAY · original_run_id · original_created_at`) with a one-click `RE-RUN FRESH (BYPASS CACHE)` button.
    3. **Panel 03 — Verification Scorecard & Clause Evidence Inspector:**
       - Top 4-tile tabular scorecard (`CONTRADICTIONS`, `COVERAGE GAPS`, `SHADOWED RULES`, `INVARIANT BREACHES`) + solver version & `solver_latency_ms`.
       - Split 2-column inspector (`lg:grid-cols-12`):
         - Left (`lg:col-span-5`): Selectable defect list grouped by proof class with `defect_id`, rule IDs, UNSAT core chips, and counterexample summary.
         - Right (`lg:col-span-7`): Verbatim source policy viewer rendering `buildHighlightedSegments(rawText, clauses, activeClauseIds)` with high-contrast highlighted spans + selected defect's concrete Z3 counterexample JSON block and a `SEND TO DECISION API` button.
    4. **Panel 04 — Autonomous Mediation, Redline Diff & Formal Certificate:**
       - Action bar: `AUTO-REPAIR & PROVE` button (enabled when `UNSAFE`, disabled while repairing) + `DOWNLOAD PROOF CERTIFICATE (.JSON)` button (enabled when `CERTIFIED_SAFE`).
       - Before → After 4-class scorecard delta strip computed via `summarizeScorecardDelta(auditVersion.verification, activeVersion.verification)`.
       - Structured clause-level redline diff list (`MODIFY` amber badge, `ADD` emerald badge, `PRUNE` rose badge) showing `clause_id`, `original_text`, `proposed_text`, `rationale`, and `resolved_defect_ids`.
    5. **Panel 05 — Proof-Carrying Decision API Playground & Parallel Ablation Bench:**
       - Console tab switcher (`DECISION PLAYGROUND (/decide)` | `RAW-LLM VS Z3 ABLATION (/ablate)` — both accessible with one click and visible state indicators):
         - **Decision Playground:** Schema-driven form inputs generated dynamically from `activeVersion.ir.fields` (`int`, `real`, `bool`, `enum` with min/max labels), `EVALUATE (/DECIDE)` CTA, sub-10ms `DecisionResult` proof card (`decision`, `status`, `latency_ms`, `z3_verified` badge, `winning_rule_id`, cited `source_clauses`, full `proof_hash`), and copyable `curl` box generated via `buildDecideCurl()`.
         - **Parallel Ablation Bench:** `RUN RAW-LLM VS. Z3 ABLATION` CTA, aggregate summary telemetry bar (`TOTAL CASES`, `AGREEMENT`, `RAW AVG MS`, `Z3 AVG MS`, `AVG SPEEDUP`), and side-by-side comparison table contrasting each case's `Raw LLM` outcome (decision, reasoning, latency, provider/model, or sanitized error) against `Z3 Engine` (`decision`, `latency_ms`, `z3_verified`, `proof_hash`, `agrees` badge, `speedup_ratio`).

---

## Navigation Pattern

- **Landing (`/`):** Sticky single-line `64px` dark top navigation (`#0A0E11` with `1px solid #1F2124` bottom hairline). Brand wordmark left, 4 uppercase wide-tracked mono anchor links center, right-aligned text link + bordered dark-emerald primary CTA button. Mobile collapses center links into a minimal toggle drawer while keeping brand + CTA on one clean row.
- **Workbench (`/app`):** Sticky `56px` console top bar (brand link back to `/`, status telemetry pill, BYOK toggle) paired with a persistent `260px` left-rail console index on desktop (`>= 1024px`) that switches to a compact horizontal scrollable pill nav on tablet/mobile (`< 1024px`). Client-side navigation between `/` and `/app` uses History API (`window.history.pushState` + `popstate`) so direct URLs `/`, `/app`, and `/app?preset=deal-desk` all work seamlessly under FastAPI's single-origin SPA mount.

---

## Typography

- **Seesaw Listed Fonts (Oxide):** `Suisse International` (Swiss neo-grotesque display & body), `GT America Mono` (uppercase technical labels, metrics, buttons, code), `UI Monospace`.
- **Selected Free Google Fonts (Closest Equivalents):**
  - Display & Body Sans: **`IBM Plex Sans`** (`400`, `500`, `600`) — closest free Swiss/neo-grotesque equivalent to `Suisse International`, with disciplined x-height and clean tabular figures. Fallback stack: `'IBM Plex Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif`.
  - Technical / Mono / Buttons / Telemetry: **`IBM Plex Mono`** (`400`, `500`, `600`) — closest free technical monospace equivalent to `GT America Mono`, crisp at `11px`–`13px` uppercase tracking. Fallback stack: `'IBM Plex Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace`.
- **Size & Weight Hierarchy:**
  - Hero Display (`h1`): `44px`–`56px` (`2.75rem`–`3.5rem`), weight `400`, line-height `1.08`, letter-spacing `-0.03em`, `#DEDEDE`.
  - Section Display (`h2`): `32px`–`40px` (`2rem`–`2.5rem`), weight `400`, line-height `1.14`, letter-spacing `-0.025em`, `#DEDEDE`.
  - Lead Editorial Statement: `24px`–`32px` (`1.5rem`–`2rem`), weight `400`, line-height `1.3`, two-tone `#DEDEDE` + `#8A9096`.
  - Panel / Card Heading (`h3`): `18px`–`20px` (`1.125rem`–`1.25rem`), weight `500`, line-height `1.3`, `#DEDEDE`.
  - Body Copy: `15px`–`16px` (`0.9375rem`–`1rem`), weight `400`, line-height `1.6`, `#9D9E9F` (max measure `65ch`).
  - Console Data / Code / JSON: `13px` (`0.8125rem`), `IBM Plex Mono`, weight `400`, line-height `1.55`, `font-variant-numeric: tabular-nums`.
  - Micro-Labels / Buttons / Nav / Table Headers: `11px`–`12px` (`0.6875rem`–`0.75rem`), `IBM Plex Mono`, weight `500`, `text-transform: uppercase`, letter-spacing `0.08em`–`0.12em`.

---

## Color Roles (Observed Directly from `oxide-desktop.png` & `oxide-mobile.png`)

| Semantic Role | CSS Custom Property | Hex Value | Observed Usage on Oxide Reference |
|---|---|---|---|
| **Background (Canvas)** | `--bg-canvas` | `#0A0E11` | Global page background, top nav bar, outer shell |
| **Background (Deep Canvas)** | `--bg-canvas-alt` | `#0B0E12` | Secondary band / telemetry grid backdrop |
| **Surface (Card / Panel)** | `--bg-surface` | `#12161A` | Feature bento cards, workbench panels, sidebar |
| **Surface (Elevated Console)** | `--bg-console` | `#181A1D` | `FIG. 1` Web Console window, active inspector panes, dropdowns |
| **Surface (Inset Terminal)** | `--bg-inset` | `#06090B` | CLI/code/JSON blocks, policy verbatim text box, table headers |
| **Text (Primary)** | `--text-primary` | `#DEDEDE` | Display headings, active telemetry values, primary labels |
| **Text (Secondary)** | `--text-secondary` | `#9D9E9F` | Body copy, descriptions, secondary spec text |
| **Text (Muted)** | `--text-muted` | `#6C6E70` | Inactive nav items, captions, figure labels, timestamps |
| **Border (Hairline)** | `--border-subtle` | `#1F2124` | Structural 1px grid lines, card edges, dividers |
| **Border (Interactive)** | `--border-strong` | `#2E3134` | Focused inputs, hovered cards, console window frame |
| **Accent (Phosphor Emerald)** | `--accent` | `#00D892` | Wordmark, active status indicators, verified checks, telemetry bars |
| **Accent (Emerald Surface)** | `--accent-surface` | `#002923` | Signature primary CTA fill, active status pill background |
| **Accent (Emerald Hover)** | `--accent-surface-hover` | `#003E32` | Primary CTA hover fill, selected console row highlight |
| **Accent (Emerald Border)** | `--accent-border` | `#057351` | Primary CTA border, verified badge stroke, active clause ring |
| **Success** | `--status-success` | `#00D892` | `CERTIFIED_SAFE`, `Z3 VERIFIED`, `PASS`, `AGREES` |
| **Danger** | `--status-danger` | `#D95B7A` | `UNSAFE`, `CONTRADICTION`, `INVARIANT BREACH`, `PRUNE`, error text (surface `#291219`, border `#632537`) |
| **Warning** | `--status-warning` | `#E2A84B` | `COVERAGE GAP`, `SHADOWED RULE`, `RETRY`, `MODIFY`, `429 RATE LIMITED` (surface `#241C0E`, border `#59421B`) |

*(All primary text `#DEDEDE` on `#0A0E11` = `14.5:1` contrast; `#00D892` on `#002923` CTA = `8.1:1` contrast; `#9D9E9F` on `#0A0E11` = `7.1:1` contrast — all exceed WCAG AA.)*

---

## Spacing, Density, Radius, Borders & Shadows

- **Max Container Width:** `1280px` (`max-w-[1280px] mx-auto px-5 md:px-8`) on `/`; full-bleed `1440px` cap (`max-w-[1440px] mx-auto`) on `/app` console.
- **Section Vertical Rhythm (`/`):** `72px`–`96px` vertical padding per landing band, always anchored by `1px solid #1F2124` full-bleed or container horizontal hairlines.
- **Workbench Density (`/app`):** Compact engineering telemetry density — `16px` (`1rem`) grid gaps, `16px`–`20px` panel padding, `36px`–`40px` tabular row height, zero wasted marketing whitespace.
- **Corner Radius (Shape Consistency Lock):** Crisp architectural corners everywhere — `2px` (`--radius-sm`) on buttons, badges, pills, inputs; `4px` (`--radius-md`) on cards, panels, terminal frames, console windows. Zero pill-rounded `9999px` buttons (only tiny `6px` status indicator dots are circular).
- **Borders:** Structural `1px solid #1F2124` hairlines define hierarchy instead of blurry drop shadows.
- **Shadows:** Flat, crisp hardware-console discipline — zero heavy blurred drop shadows; only the elevated `FIG. 1` console showcase and active modal/drawer use a subtle dark edge `0 0 0 1px #2E3134, 0 12px 32px rgba(0, 0, 0, 0.45)`.

---

## Motion

- **Philosophy:** Crisp, restrained systems-engineering responsiveness (`150ms cubic-bezier(0.2, 0, 0, 1)`). No bouncy springs, no floating blobs, no scroll-hijack animations.
- **Hover Transitions:** Buttons transition background `#002923 -> #003E32` and border `#057351 -> #00D892` in `150ms`; interactive cards shift border `#1F2124 -> #2E3134`; defect rows highlight `#181A1D`.
- **Active Tactile Push:** Buttons apply `transform: translateY(1px)` on `:active`.
- **Streaming Telemetry Pulse:** Single subtle `1.8s` opacity pulse (`0.4 -> 1 -> 0.4`) exclusively on the `6px` live SSE status dot while `uiState === 'streaming' || uiState === 'repairing'`, disabled under `@media (prefers-reduced-motion: reduce)`.
- **Tab / Panel Switching:** Instantaneous DOM state swap with a crisp `150ms` border-color transition; zero layout shift.

---

## Signature Details (5 Distinctive Moves to Reproduce)

1. **Dark-Emerald Bordered Mono CTAs (`#002923` fill + `#00D892` uppercase mono text + `1px solid #057351` border):** Oxide's unmistakable CTA button signature — high contrast (`8.1:1`), unmistakably systems-engineered, zero neon glow slop.
2. **Two-Tone Editorial Lead Statements (`#DEDEDE` + `#8A9096` inline contrast):** Key architectural statements lead in crisp off-white, transition to muted slate for context, and land back in bright off-white for the core guarantee.
3. **Uppercase Tracked Monospace Figure & Index Labels (`FIG. 1 · ...`, `01 CONTRADICTIONS ->`):** Every technical showcase, telemetry pillar, and console panel carries a compact `11px` uppercase `IBM Plex Mono` index tag with `0.1em` tracking.
4. **Hairline-Structured Obsidian Grid (`#0A0E11` canvas + `1px solid #1F2124` dividers + `2px/4px` razor corners):** Hierarchy comes from razor-thin borders, subtle surface steps (`#06090B` → `#0A0E11` → `#12161A` → `#181A1D`), and tabular numeric alignment rather than soft shadows or thick rounded cards.
5. **Phosphor-Emerald Telemetry Matrix & Status Pills:** Compact `2px`-radius tinted badges (`#002923` / `#00D892` for `CERTIFIED_SAFE`, `#291219` / `#D95B7A` for `UNSAFE`, `#241C0E` / `#E2A84B` for `GAP / RETRY / 429`) paired with fine emerald-bar telemetry graphics across both landing proof pillars and the live `/app` console.

---

## Contract Mapping (`## Frontend contract` → Reference Borrowings)

| Contract Route / Capability | Borrowed Reference Element (Oxide Computer Company) | Consumed `frontend-data` Exports |
|---|---|---|
| `/` — Landing Page (value prop, architecture, 3 one-click preset launches to `/app?preset=<key>`, zero login wall) | Full Oxide landing structure: Sticky 64px top bar → Asymmetric CLI + display headline hero → Two-tone editorial statement → 4-column telemetry proof pillars → 2-column Raw-LLM vs Z3 comparison → 2×2 feature bento → `FIG. 1` Web Console preview → 3-column preset launcher → Bottom matrix CTA + compact footer | `createApiClient`, `PolicyPreset` (for live preset metadata / static fallback links) |
| `/app` — Workbench Shell & `?preset=` Query Param Handling | Oxide `FIG. 1 · WEB CONSOLE` shell: 56px top telemetry bar + 260px left index rail + fluid dark console panels | `createApiClient`, `usePolicyWorkspace` (`presets`, `selectPreset`, `uiState`) |
| Area 1 — Policy Intake, Presets, Fault Toggles & Memory-Only BYOK | Console intake sidebar + collapsible inline dark credential bar (`#06090B` inset inputs, `#002923` primary `AUDIT POLICY` CTA, amber `429` banner) | `usePolicyWorkspace` (`presets`, `selectedPresetKey`, `title`, `policyText`, `forceFresh`, `injectFormalizerFault`, `injectPrimaryTimeout`, `selectPreset`, `setTitle`, `setPolicyText`, `setForceFresh`, `setInjectFormalizerFault`, `setInjectPrimaryTimeout`, `runAudit`, `errorMessage`, `retryAfterSeconds`), `useByokCredentials` (`credentials`, `hasKey`, `setApiKey`, `setProvider`, `clear`) |
| Area 2 — Live Multi-Agent Execution Trace & Cache Provenance | Oxide horizontal telemetry bar + tabular console event rows (`ClauseExtractor`, `Formalizer`, `AdversarialVerifier`, `PolicyMediator`, attempt, provider, latency, tokens) + top amber/emerald provenance bar | `usePolicyWorkspace` (`activeRun`, `stream`, `cacheHit`, `originalRunId`, `originalCreatedAt`, `runAudit`), `RunCheckpoint`, `RunStreamEvent` |
| Area 3 — Verification Scorecard & Clause Evidence Inspector | Oxide 4-pillar telemetry metric tiles + 2-column console table/inspector split (defect rows left, verbatim `#06090B` source viewer with emerald/crimson highlighted clause spans + counterexample JSON right) | `usePolicyWorkspace` (`activeVersion`), `buildHighlightedSegments`, `VerificationReport`, `ContradictionDefect`, `CoverageGapDefect`, `ShadowedRuleDefect`, `InvariantBreachDefect` |
| Area 4 — Autonomous Mediation, Redline Diff & Formal Certificate | Oxide action header (`AUTO-REPAIR & PROVE`, `DOWNLOAD PROOF CERTIFICATE`) + before/after metric delta strip + tabular redline diff rows (`MODIFY` / `ADD` / `PRUNE` badges) | `usePolicyWorkspace` (`auditVersion`, `activeVersion`, `runRepair`, `fetchCertificate`), `summarizeScorecardDelta`, `ClauseRedlineDiff`, `FormalProofCertificate` |
| Area 5a — Proof-Carrying Decision API Playground (`/decide`) | Oxide interactive console form + split terminal `curl` & JSON witness inspector (`#06090B` code block with copy button + `#002923` verified proof card) | `useDecisionPlayground` (`payload`, `result`, `loading`, `error`, `curlCommand`, `setFieldValue`, `loadCounterexample`, `evaluate`), `DomainField`, `DecisionResult` |
| Area 5b — Parallel Raw-LLM vs. Z3 Ablation Bench (`/ablate`) | Oxide 2-column comparison matrix & tabular benchmark readout (per-case Raw-LLM vs Z3 cells, agreement pill, `speedup_ratio`, aggregate summary tiles) | `useAblationBench` (`ablation`, `loading`, `error`, `retryAfterSeconds`, `runAblation`), `AblationResponse`, `AblationCaseResult` |
| All 8 Required UI States (`idle`, `streaming`, `cached_replay`, `unsafe_audited`, `repairing`, `certified_safe`, `rate_limited`, `error`) | Top console status pill + contextual hairline banners (`#002923` emerald, `#241C0E` amber, `#291219` crimson) without layout shift | `usePolicyWorkspace().uiState`, `retryAfterSeconds`, `errorMessage`, `cacheHit` |
