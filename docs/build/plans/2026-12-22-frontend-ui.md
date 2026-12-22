# Frontend UI Implementation Plan

**Goal:** Build AxiomForge's complete user interface — both the systems-engineering landing page (`/`) and the dedicated verification workbench (`/app`) — strictly faithful to the Oxide Computer Company visual reference recorded in `docs/design/frontend-reference.md`, wiring all `frontend-data` hooks verbatim and concluding with a Playwright visual screenshot gate.
**Architecture:** Pure semantic CSS design tokens (`frontend/src/styles/{tokens,landing,workbench}.css`) paired with strictly typed React 19 + TypeScript 5.8 components (`LandingPage`, `PolicyIntakePanel`, `ExecutionTracePanel`, `VerificationInspector`, `MediationPanel`, `DecisionAndAblationPanel`, `WorkbenchPage`, `App`, `main`) compiled via Vite 6 into single-origin `frontend/dist/` with zero additional runtime UI dependencies. History API routing serves `/` and `/app?preset=<key>` with zero login wall.
**Tech Stack:** React ^19.0.0, TypeScript ^5.8.2 (`strict: true`), Vite ^6.2.0, Vitest ^3.0.9, @testing-library/react ^16.2.0, jsdom ^26.0.0, Google Fonts (`IBM Plex Sans`, `IBM Plex Mono`), Playwright CLI (`npx playwright screenshot`)
**Source spec:** docs/build/specs/2026-12-22-axiomforge-design.md

---

### Task 1: Define Oxide-reference design tokens, typography and HTML shell

Visual source: docs/design/frontend-reference.md. Build to it exactly; do not restyle.

**Files:**
- Create: `frontend/index.html`
- Create: `frontend/src/styles/tokens.css`
- Modify: `frontend/vitest.config.ts`
- Test: `frontend/src/styles/__tests__/tokens.test.ts`

**Depends on:** frontend-data:1
**Effort:** low
**Model tier:** fast
**Provides:** `frontend/index.html`, `frontend/src/styles/tokens.css`
**Requires:** `frontend/package.json`

- [ ] **Step 1: Write the failing test**
      ```ts
      // frontend/src/styles/__tests__/tokens.test.ts
      /// <reference types="vite/client" />
      import { describe, expect, it } from 'vitest';
      import indexHtml from '../../../index.html?raw';
      import tokensCss from '../tokens.css?raw';

      describe('Oxide-reference design tokens and HTML shell', () => {
        it('loads IBM Plex Sans and IBM Plex Mono in index.html with obsidian canvas root', () => {
          expect(indexHtml).toContain('IBM+Plex+Sans');
          expect(indexHtml).toContain('IBM+Plex+Mono');
          expect(indexHtml).toContain('id="root"');
          expect(indexHtml).toContain('/src/main.tsx');
        });

        it('defines all recorded Oxide hex color roles, fonts, radii and reduced-motion rules', () => {
          const requiredTokens = [
            '--bg-canvas: #0A0E11;',
            '--bg-canvas-alt: #0B0E12;',
            '--bg-surface: #12161A;',
            '--bg-console: #181A1D;',
            '--bg-inset: #06090B;',
            '--text-primary: #DEDEDE;',
            '--text-secondary: #9D9E9F;',
            '--text-muted: #6C6E70;',
            '--border-subtle: #1F2124;',
            '--border-strong: #2E3134;',
            '--accent: #00D892;',
            '--accent-surface: #002923;',
            '--accent-surface-hover: #003E32;',
            '--accent-border: #057351;',
            '--status-success: #00D892;',
            '--status-danger: #D95B7A;',
            '--status-warning: #E2A84B;',
            '--radius-sm: 2px;',
            '--radius-md: 4px;',
          ];
          for (const token of requiredTokens) {
            expect(tokensCss).toContain(token);
          }
          expect(tokensCss).toContain("'IBM Plex Sans'");
          expect(tokensCss).toContain("'IBM Plex Mono'");
          expect(tokensCss).toContain('prefers-reduced-motion');
        });
      });
      ```
- [ ] **Step 2: Run to confirm it fails**
      Run: `npm --prefix frontend run test -- --run src/styles/__tests__/tokens.test.ts`
      Expected: FAIL — ENOENT missing `frontend/index.html` and `frontend/src/styles/tokens.css`
- [ ] **Step 3: Minimal implementation**
      Modify `frontend/vitest.config.ts` to add `css: true` inside `test` (keeping `environment: 'jsdom'` and `globals: false`) so Vitest 3.x does not stub `.css?raw` imports to `""`:
      ```ts
      // frontend/vitest.config.ts
      import { defineConfig } from 'vitest/config';
      import react from '@vitejs/plugin-react';

      export default defineConfig({
        plugins: [react()],
        test: {
          environment: 'jsdom',
          globals: false,
          css: true,
        },
      });
      ```
      Create `frontend/index.html`:
      ```html
      <!doctype html>
      <html lang="en">
        <head>
          <meta charset="UTF-8" />
          <meta name="viewport" content="width=device-width, initial-scale=1.0" />
          <title>AxiomForge — Neuro-Symbolic Policy Compiler &amp; Z3 Verifier</title>
          <link rel="preconnect" href="https://fonts.googleapis.com" />
          <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
          <link
            href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans:wght@400;500;600&display=swap"
            rel="stylesheet"
          />
        </head>
        <body>
          <div id="root"></div>
          <script type="module" src="/src/main.tsx"></script>
        </body>
      </html>
      ```
      Create `frontend/src/styles/tokens.css`:
      ```css
      /* Visual source: docs/design/frontend-reference.md (Oxide Computer Company reference) */
      :root {
        /* Color roles — observed directly from oxide-desktop.png / oxide-mobile.png */
        --bg-canvas: #0A0E11;
        --bg-canvas-alt: #0B0E12;
        --bg-surface: #12161A;
        --bg-console: #181A1D;
        --bg-inset: #06090B;

        --text-primary: #DEDEDE;
        --text-secondary: #9D9E9F;
        --text-muted: #6C6E70;

        --border-subtle: #1F2124;
        --border-strong: #2E3134;

        --accent: #00D892;
        --accent-surface: #002923;
        --accent-surface-hover: #003E32;
        --accent-border: #057351;

        --status-success: #00D892;
        --status-danger: #D95B7A;
        --status-danger-surface: #291219;
        --status-danger-border: #632537;
        --status-warning: #E2A84B;
        --status-warning-surface: #241C0E;
        --status-warning-border: #59421B;

        /* Typography — closest free Google Fonts to Suisse International + GT America Mono */
        --font-sans: 'IBM Plex Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        --font-mono: 'IBM Plex Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;

        /* Shape consistency lock: razor-crisp architectural corners */
        --radius-sm: 2px;
        --radius-md: 4px;

        /* Spacing & container rhythm */
        --container-max: 1280px;
        --console-max: 1440px;
        --space-1: 4px;
        --space-2: 8px;
        --space-3: 12px;
        --space-4: 16px;
        --space-5: 20px;
        --space-6: 24px;
        --space-8: 32px;
        --space-12: 48px;
        --space-16: 64px;
        --space-20: 80px;

        /* Motion */
        --ease-tech: cubic-bezier(0.2, 0, 0, 1);
        --dur-fast: 150ms;
      }

      *,
      *::before,
      *::after {
        box-sizing: border-box;
      }

      html,
      body {
        margin: 0;
        padding: 0;
        background-color: var(--bg-canvas);
        color: var(--text-primary);
        font-family: var(--font-sans);
        font-size: 15px;
        line-height: 1.6;
        -webkit-font-smoothing: antialiased;
        text-rendering: optimizeLegibility;
      }

      a {
        color: inherit;
        text-decoration: none;
      }

      button,
      input,
      select,
      textarea {
        font-family: inherit;
        color: inherit;
      }

      button:focus-visible,
      a:focus-visible,
      input:focus-visible,
      select:focus-visible,
      textarea:focus-visible {
        outline: 1px solid var(--accent);
        outline-offset: 2px;
      }

      /* Shared brand mark (used in both / and /app top bars) */
      .af-brand {
        display: inline-flex;
        align-items: center;
        gap: 10px;
        font-family: var(--font-mono);
        font-size: 13px;
        font-weight: 600;
        letter-spacing: 0.14em;
        text-transform: uppercase;
        color: var(--accent);
        white-space: nowrap;
      }

      .af-brand__mark {
        width: 16px;
        height: 16px;
        border: 1px solid var(--accent);
        border-radius: var(--radius-sm);
        display: grid;
        place-items: center;
        font-size: 10px;
        line-height: 1;
        background-color: var(--accent-surface);
      }

      /* Shared typography utilities */
      .mono-label {
        font-family: var(--font-mono);
        font-size: 11px;
        font-weight: 500;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        color: var(--text-muted);
      }

      .mono-data {
        font-family: var(--font-mono);
        font-size: 13px;
        line-height: 1.55;
        font-variant-numeric: tabular-nums;
      }

      /* Signature Oxide dark-emerald bordered CTA */
      .btn-primary {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 8px;
        padding: 9px 16px;
        background-color: var(--accent-surface);
        color: var(--accent);
        border: 1px solid var(--accent-border);
        border-radius: var(--radius-sm);
        font-family: var(--font-mono);
        font-size: 11px;
        font-weight: 500;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        white-space: nowrap;
        cursor: pointer;
        transition:
          background-color var(--dur-fast) var(--ease-tech),
          border-color var(--dur-fast) var(--ease-tech),
          transform var(--dur-fast) var(--ease-tech);
      }

      .btn-primary:hover:not(:disabled) {
        background-color: var(--accent-surface-hover);
        border-color: var(--accent);
      }

      .btn-primary:active:not(:disabled) {
        transform: translateY(1px);
      }

      .btn-primary:disabled {
        opacity: 0.45;
        cursor: not-allowed;
      }

      .btn-secondary {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 8px;
        padding: 9px 16px;
        background-color: transparent;
        color: var(--text-primary);
        border: 1px solid var(--border-strong);
        border-radius: var(--radius-sm);
        font-family: var(--font-mono);
        font-size: 11px;
        font-weight: 500;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        white-space: nowrap;
        cursor: pointer;
        transition:
          background-color var(--dur-fast) var(--ease-tech),
          border-color var(--dur-fast) var(--ease-tech),
          transform var(--dur-fast) var(--ease-tech);
      }

      .btn-secondary:hover:not(:disabled) {
        background-color: var(--bg-surface);
        border-color: var(--text-muted);
      }

      .btn-secondary:active:not(:disabled) {
        transform: translateY(1px);
      }

      .btn-secondary:disabled {
        opacity: 0.45;
        cursor: not-allowed;
      }

      /* Tinted technical status pills */
      .status-pill {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 3px 8px;
        border-radius: var(--radius-sm);
        font-family: var(--font-mono);
        font-size: 11px;
        font-weight: 500;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        white-space: nowrap;
        border: 1px solid var(--border-strong);
        background-color: var(--bg-surface);
        color: var(--text-secondary);
      }

      .status-pill--success {
        background-color: var(--accent-surface);
        border-color: var(--accent-border);
        color: var(--status-success);
      }

      .status-pill--danger {
        background-color: var(--status-danger-surface);
        border-color: var(--status-danger-border);
        color: var(--status-danger);
      }

      .status-pill--warning {
        background-color: var(--status-warning-surface);
        border-color: var(--status-warning-border);
        color: var(--status-warning);
      }

      .status-dot {
        width: 6px;
        height: 6px;
        border-radius: 50%;
        background-color: currentColor;
        flex-shrink: 0;
      }

      .status-dot--pulse {
        animation: af-pulse 1.8s var(--ease-tech) infinite;
      }

      @keyframes af-pulse {
        0%,
        100% {
          opacity: 1;
        }
        50% {
          opacity: 0.35;
        }
      }

      @media (prefers-reduced-motion: reduce) {
        *,
        *::before,
        *::after {
          animation-duration: 0.01ms !important;
          animation-iteration-count: 1 !important;
          transition-duration: 0.01ms !important;
          scroll-behavior: auto !important;
        }
      }
      ```
- [ ] **Step 4: Run to confirm it passes**
      Run: `npm --prefix frontend run test -- --run src/styles/__tests__/tokens.test.ts`
      Expected: passed
- [ ] **Step 5: Commit (orchestrator-performed — executor skips this)**
      The orchestrator re-runs the gate, scope-checks the worktree against `Files:`, reviews the diff, and commits exactly those declared paths with the message below. Executors never touch git write commands. This message is the single authored source for `manifest.json`'s `commit` field — the two must match byte-for-byte.
      Message: `feat(frontend-ui): add Oxide-reference design tokens, fonts and HTML shell`

---

### Task 2: Build the Oxide-structured AxiomForge landing page (`/`)

Visual source: docs/design/frontend-reference.md. Build to it exactly; do not restyle.

**Files:**
- Create: `frontend/src/styles/landing.css`
- Create: `frontend/src/components/LandingPage.tsx`
- Test: `frontend/src/components/__tests__/LandingPage.test.tsx`

**Depends on:** Task 1, frontend-data:2
**Effort:** high
**Provides:** `LandingPageProps`, `LandingPage`
**Requires:** `frontend/src/styles/tokens.css`, `PolicyPreset`

- [ ] **Step 1: Write the failing test**
      ```tsx
      // frontend/src/components/__tests__/LandingPage.test.tsx
      import { afterEach, describe, expect, it, vi } from 'vitest';
      import { cleanup, fireEvent, render, screen } from '@testing-library/react';
      import { LandingPage } from '../LandingPage';
      import type { PolicyPreset } from '../../types/api';

      const SAMPLE_PRESETS: PolicyPreset[] = [
        {
          preset_key: 'deal-desk',
          title: 'Enterprise SaaS Deal-Desk & Margin Governance',
          domain_summary: 'Gross margin floor (<60%), discounting, and VP escalation rules.',
          clause_count: 18,
          policy_text: 'Clause 1...',
          adversarial_cases: [],
        },
        {
          preset_key: 'credit-underwriting',
          title: 'Commercial Credit Underwriting & Sanctions',
          domain_summary: 'FICO, DTI, collateral ratio, and hard sanctions prohibition.',
          clause_count: 15,
          policy_text: 'Clause 1...',
          adversarial_cases: [],
        },
        {
          preset_key: 'data-access',
          title: 'Regulated Healthcare & Financial Data-Access',
          domain_summary: 'PHI classification, MFA mandate, BAA verification, and bulk export controls.',
          clause_count: 14,
          policy_text: 'Clause 1...',
          adversarial_cases: [],
        },
      ];

      describe('LandingPage (Oxide-reference landing architecture)', () => {
        afterEach(() => {
          cleanup();
        });

        it('renders all key sections, interactive terminal tabs, and zero-login preset links', () => {
          const onNavigate = vi.fn();
          render(<LandingPage presets={SAMPLE_PRESETS} onNavigate={onNavigate} />);

          expect(screen.getByRole('heading', { level: 1 }).textContent).toBe(
            'Enterprise policies that prove themselves safe.',
          );
          expect(screen.getByText('FIG. 1 · AXIOMFORGE VERIFICATION WORKBENCH')).toBeTruthy();
          expect(screen.getByText('01 CONTRADICTIONS')).toBeTruthy();
          expect(screen.getByText('02 COVERAGE GAPS')).toBeTruthy();
          expect(screen.getByText('03 SHADOWED RULES')).toBeTruthy();
          expect(screen.getByText('04 SAFETY INVARIANTS')).toBeTruthy();

          // Switch hero terminal tab
          fireEvent.click(screen.getByRole('tab', { name: 'DECIDE API' }));
          expect(screen.getByText(/pol_dd01\/decide/)).toBeTruthy();

          // Click preset launch card routes directly to /app?preset=deal-desk
          const dealDeskLink = screen.getByRole('link', {
            name: /Enterprise SaaS Deal-Desk & Margin Governance/i,
          });
          expect(dealDeskLink.getAttribute('href')).toBe('/app?preset=deal-desk');
          fireEvent.click(dealDeskLink);
          expect(onNavigate).toHaveBeenCalledWith('/app?preset=deal-desk');
        });

        it('renders fallback preset links even before live presets load', () => {
          const onNavigate = vi.fn();
          render(<LandingPage presets={[]} onNavigate={onNavigate} />);
          const creditLink = screen.getByRole('link', {
            name: /Commercial Credit Underwriting/i,
          });
          expect(creditLink.getAttribute('href')).toBe('/app?preset=credit-underwriting');
          fireEvent.click(creditLink);
          expect(onNavigate).toHaveBeenCalledWith('/app?preset=credit-underwriting');
        });
      });
      ```
- [ ] **Step 2: Run to confirm it fails**
      Run: `npm --prefix frontend run test -- --run src/components/__tests__/LandingPage.test.tsx`
      Expected: FAIL — cannot resolve `../LandingPage`
- [ ] **Step 3: Minimal implementation**
      Create `frontend/src/styles/landing.css`:
      ```css
      /* Visual source: docs/design/frontend-reference.md */
      .af-landing {
        min-height: 100dvh;
        background-color: var(--bg-canvas);
        color: var(--text-primary);
      }

      .af-container {
        width: 100%;
        max-width: var(--container-max);
        margin: 0 auto;
        padding: 0 20px;
      }

      @media (min-width: 768px) {
        .af-container {
          padding: 0 32px;
        }
      }

      /* 1. Sticky 64px top nav */
      .af-nav {
        position: sticky;
        top: 0;
        z-index: 40;
        height: 64px;
        background-color: rgba(10, 14, 17, 0.94);
        backdrop-filter: blur(8px);
        border-bottom: 1px solid var(--border-subtle);
      }

      .af-nav__inner {
        height: 100%;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 16px;
      }

      .af-brand {
        display: inline-flex;
        align-items: center;
        gap: 10px;
        font-family: var(--font-mono);
        font-size: 13px;
        font-weight: 600;
        letter-spacing: 0.14em;
        text-transform: uppercase;
        color: var(--accent);
        white-space: nowrap;
      }

      .af-brand__mark {
        width: 16px;
        height: 16px;
        border: 1px solid var(--accent);
        border-radius: var(--radius-sm);
        display: grid;
        place-items: center;
        font-size: 10px;
        line-height: 1;
        background-color: var(--accent-surface);
      }

      .af-nav__links {
        display: none;
        align-items: center;
        gap: 28px;
      }

      .af-nav__link {
        font-family: var(--font-mono);
        font-size: 11px;
        font-weight: 500;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        color: var(--text-muted);
        white-space: nowrap;
        transition: color var(--dur-fast) var(--ease-tech);
      }

      .af-nav__link:hover {
        color: var(--text-primary);
      }

      .af-nav__actions {
        display: flex;
        align-items: center;
        gap: 14px;
      }

      .af-nav__ghost {
        display: none;
      }

      .af-nav__menu-btn {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        padding: 7px 10px;
        background: transparent;
        border: 1px solid var(--border-strong);
        border-radius: var(--radius-sm);
        font-family: var(--font-mono);
        font-size: 11px;
        color: var(--text-secondary);
        cursor: pointer;
      }

      .af-nav__mobile-drawer {
        border-top: 1px solid var(--border-subtle);
        background-color: var(--bg-canvas);
        padding: 12px 20px 16px;
        display: flex;
        flex-direction: column;
        gap: 10px;
      }

      @media (min-width: 960px) {
        .af-nav__links {
          display: flex;
        }
        .af-nav__ghost {
          display: inline-flex;
        }
        .af-nav__menu-btn,
        .af-nav__mobile-drawer {
          display: none;
        }
      }

      /* 2. Asymmetric Hero */
      .af-hero {
        border-bottom: 1px solid var(--border-subtle);
        padding: 40px 0 0;
      }

      @media (min-width: 1024px) {
        .af-hero {
          padding: 56px 0 0;
        }
      }

      .af-hero__grid {
        display: grid;
        grid-template-columns: 1fr;
        gap: 32px;
        align-items: stretch;
        padding-bottom: 48px;
      }

      @media (min-width: 1024px) {
        .af-hero__grid {
          grid-template-columns: minmax(0, 1.05fr) minmax(0, 0.95fr);
          gap: 48px;
          padding-bottom: 56px;
        }
      }

      .af-hero__left {
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        gap: 28px;
      }

      .af-terminal {
        background-color: var(--bg-inset);
        border: 1px solid var(--border-subtle);
        border-radius: var(--radius-md);
        overflow: hidden;
      }

      .af-terminal__bar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 8px 12px;
        border-bottom: 1px solid var(--border-subtle);
        background-color: var(--bg-surface);
      }

      .af-terminal__tabs {
        display: flex;
        gap: 6px;
      }

      .af-terminal__tab {
        padding: 3px 8px;
        border: 1px solid transparent;
        border-radius: var(--radius-sm);
        background: transparent;
        font-family: var(--font-mono);
        font-size: 11px;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: var(--text-muted);
        cursor: pointer;
        transition:
          color var(--dur-fast) var(--ease-tech),
          border-color var(--dur-fast) var(--ease-tech),
          background-color var(--dur-fast) var(--ease-tech);
      }

      .af-terminal__tab[aria-selected='true'] {
        color: var(--accent);
        background-color: var(--accent-surface);
        border-color: var(--accent-border);
      }

      .af-terminal__body {
        margin: 0;
        padding: 14px 16px;
        font-family: var(--font-mono);
        font-size: 12px;
        line-height: 1.6;
        color: var(--text-secondary);
        overflow-x: auto;
      }

      .af-terminal__accent {
        color: var(--accent);
      }

      .af-hero__copy {
        display: flex;
        flex-direction: column;
        gap: 16px;
      }

      .af-hero__h1 {
        margin: 0;
        font-size: clamp(2.25rem, 4.4vw, 3.35rem);
        font-weight: 400;
        line-height: 1.08;
        letter-spacing: -0.03em;
        color: var(--text-primary);
      }

      .af-hero__sub {
        margin: 0;
        max-width: 54ch;
        font-size: 16px;
        line-height: 1.55;
        color: var(--text-secondary);
      }

      .af-hero__cta-row {
        display: flex;
        flex-wrap: wrap;
        gap: 12px;
        padding-top: 4px;
      }

      /* Right hero architectural DAG schematic */
      .af-hero-schematic {
        background-color: var(--bg-canvas-alt);
        border: 1px solid var(--border-subtle);
        border-radius: var(--radius-md);
        padding: 20px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        gap: 20px;
      }

      .af-hero-schematic__head {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding-bottom: 12px;
        border-bottom: 1px solid var(--border-subtle);
      }

      .af-dag-flow {
        display: grid;
        grid-template-columns: 1fr;
        gap: 10px;
      }

      .af-dag-node {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
        padding: 12px 14px;
        background-color: var(--bg-surface);
        border: 1px solid var(--border-subtle);
        border-radius: var(--radius-sm);
      }

      .af-dag-node--verified {
        border-color: var(--accent-border);
        background-color: rgba(0, 41, 35, 0.36);
      }

      .af-dag-node__title {
        font-family: var(--font-mono);
        font-size: 12px;
        font-weight: 500;
        color: var(--text-primary);
      }

      .af-dag-node__meta {
        font-family: var(--font-mono);
        font-size: 11px;
        color: var(--text-muted);
      }

      .af-hero-schematic__matrix {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 8px;
        padding-top: 12px;
        border-top: 1px solid var(--border-subtle);
      }

      .af-metric-cell {
        background-color: var(--bg-inset);
        border: 1px solid var(--border-subtle);
        border-radius: var(--radius-sm);
        padding: 10px;
      }

      .af-metric-cell__val {
        display: block;
        font-family: var(--font-mono);
        font-size: 18px;
        font-weight: 500;
        color: var(--accent);
        font-variant-numeric: tabular-nums;
      }

      .af-metric-cell__key {
        display: block;
        margin-top: 2px;
        font-family: var(--font-mono);
        font-size: 10px;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: var(--text-muted);
      }

      /* Hero bottom invariant strip */
      .af-invariant-strip {
        border-top: 1px solid var(--border-subtle);
        display: grid;
        grid-template-columns: repeat(2, 1fr);
      }

      @media (min-width: 768px) {
        .af-invariant-strip {
          grid-template-columns: repeat(4, 1fr);
        }
      }

      .af-invariant-strip__item {
        padding: 14px 16px;
        border-right: 1px solid var(--border-subtle);
        border-bottom: 1px solid var(--border-subtle);
        display: flex;
        flex-direction: column;
        gap: 2px;
      }

      @media (min-width: 768px) {
        .af-invariant-strip__item {
          border-bottom: 0;
        }
        .af-invariant-strip__item:last-child {
          border-right: 0;
        }
      }

      .af-invariant-strip__item strong {
        font-family: var(--font-mono);
        font-size: 12px;
        font-weight: 500;
        color: var(--text-primary);
      }

      .af-invariant-strip__item span {
        font-size: 12px;
        color: var(--text-muted);
      }

      /* Sections */
      .af-section {
        padding: 72px 0;
        border-bottom: 1px solid var(--border-subtle);
      }

      .af-section--alt {
        background-color: var(--bg-canvas-alt);
      }

      /* 3. Two-tone editorial statement + asymmetric showcase */
      .af-statement {
        margin: 0 0 36px;
        max-width: 38ch;
        font-size: clamp(1.5rem, 2.8vw, 2.15rem);
        font-weight: 400;
        line-height: 1.28;
        letter-spacing: -0.02em;
        color: var(--text-primary);
      }

      .af-statement__muted {
        color: var(--text-muted);
      }

      .af-asymmetric-band {
        display: grid;
        grid-template-columns: 1fr;
        gap: 16px;
      }

      @media (min-width: 960px) {
        .af-asymmetric-band {
          grid-template-columns: 4fr 8fr;
        }
      }

      .af-surface-card {
        background-color: var(--bg-surface);
        border: 1px solid var(--border-subtle);
        border-radius: var(--radius-md);
        padding: 20px;
      }

      /* 4. 4-Column Telemetry Proof Pillars */
      .af-section-title {
        margin: 0 0 28px;
        font-size: clamp(1.75rem, 3vw, 2.4rem);
        font-weight: 400;
        line-height: 1.15;
        letter-spacing: -0.025em;
        color: var(--text-primary);
      }

      .af-pillars {
        display: grid;
        grid-template-columns: 1fr;
        border: 1px solid var(--border-subtle);
        border-radius: var(--radius-md);
        overflow: hidden;
      }

      @media (min-width: 640px) {
        .af-pillars {
          grid-template-columns: repeat(2, 1fr);
        }
      }

      @media (min-width: 1024px) {
        .af-pillars {
          grid-template-columns: repeat(4, 1fr);
        }
      }

      .af-pillar {
        padding: 20px;
        background-color: var(--bg-surface);
        border-bottom: 1px solid var(--border-subtle);
        display: flex;
        flex-direction: column;
        gap: 14px;
      }

      @media (min-width: 640px) {
        .af-pillar {
          border-right: 1px solid var(--border-subtle);
        }
      }

      .af-pillar__head {
        display: flex;
        align-items: center;
        justify-content: space-between;
        font-family: var(--font-mono);
        font-size: 11px;
        font-weight: 500;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        color: var(--text-primary);
      }

      .af-pillar__viz {
        background-color: var(--bg-inset);
        border: 1px solid var(--border-subtle);
        border-radius: var(--radius-sm);
        padding: 12px;
        display: flex;
        flex-direction: column;
        gap: 7px;
      }

      .af-bar-row {
        display: grid;
        grid-template-columns: 56px 1fr;
        align-items: center;
        gap: 8px;
        font-family: var(--font-mono);
        font-size: 10px;
        color: var(--text-muted);
      }

      .af-bar-track {
        height: 6px;
        background-color: var(--border-subtle);
        border-radius: 1px;
        overflow: hidden;
      }

      .af-bar-fill {
        height: 100%;
        background-color: var(--accent);
      }

      .af-bar-fill--danger {
        background-color: var(--status-danger);
      }

      .af-bar-fill--warning {
        background-color: var(--status-warning);
      }

      .af-spec-list {
        margin: 0;
        padding: 0;
        list-style: none;
        display: flex;
        flex-direction: column;
        gap: 6px;
        font-size: 13px;
        color: var(--text-secondary);
      }

      .af-spec-list strong {
        color: var(--text-primary);
        font-weight: 500;
      }

      /* 5. 2-Column Comparison */
      .af-compare-grid {
        display: grid;
        grid-template-columns: 1fr;
        gap: 24px;
      }

      @media (min-width: 768px) {
        .af-compare-grid {
          grid-template-columns: repeat(2, 1fr);
        }
      }

      .af-compare-col {
        border-top: 1px solid var(--border-strong);
        border-left: 1px solid var(--border-subtle);
        padding: 20px 0 0 20px;
        display: flex;
        flex-direction: column;
        gap: 14px;
      }

      .af-compare-col--accent {
        border-top-color: var(--accent);
      }

      .af-compare-col h3 {
        margin: 0;
        font-size: 18px;
        font-weight: 500;
        color: var(--text-primary);
      }

      /* 6. 2x2 Feature Bento */
      .af-bento {
        display: grid;
        grid-template-columns: 1fr;
        gap: 16px;
      }

      @media (min-width: 768px) {
        .af-bento {
          grid-template-columns: repeat(2, 1fr);
        }
      }

      .af-bento-card {
        background-color: var(--bg-surface);
        border: 1px solid var(--border-subtle);
        border-radius: var(--radius-md);
        padding: 24px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        gap: 18px;
      }

      .af-bento-card h3 {
        margin: 0 0 6px;
        font-size: 19px;
        font-weight: 500;
        color: var(--text-primary);
      }

      .af-bento-card p {
        margin: 0;
        font-size: 14px;
        color: var(--text-secondary);
      }

      .af-mini-console {
        background-color: var(--bg-inset);
        border: 1px solid var(--border-subtle);
        border-radius: var(--radius-sm);
        padding: 12px 14px;
        font-family: var(--font-mono);
        font-size: 12px;
        color: var(--text-secondary);
      }

      /* 7. FIG. 1 Full-Width Console Showcase */
      .af-fig-frame {
        background-color: var(--bg-console);
        border: 1px solid var(--border-strong);
        border-radius: var(--radius-md);
        box-shadow:
          0 0 0 1px var(--border-strong),
          0 12px 32px rgba(0, 0, 0, 0.45);
        overflow: hidden;
      }

      .af-fig-frame__top {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 10px 16px;
        background-color: var(--bg-surface);
        border-bottom: 1px solid var(--border-subtle);
      }

      .af-fig-frame__body {
        display: grid;
        grid-template-columns: 1fr;
      }

      @media (min-width: 860px) {
        .af-fig-frame__body {
          grid-template-columns: 220px 1fr;
        }
      }

      .af-fig-sidebar {
        padding: 14px;
        border-bottom: 1px solid var(--border-subtle);
        background-color: var(--bg-canvas);
        display: flex;
        flex-direction: column;
        gap: 6px;
      }

      @media (min-width: 860px) {
        .af-fig-sidebar {
          border-bottom: 0;
          border-right: 1px solid var(--border-subtle);
        }
      }

      .af-fig-nav-item {
        padding: 6px 10px;
        border-radius: var(--radius-sm);
        font-family: var(--font-mono);
        font-size: 11px;
        color: var(--text-muted);
      }

      .af-fig-nav-item--active {
        background-color: var(--accent-surface);
        color: var(--accent);
        border: 1px solid var(--accent-border);
      }

      .af-fig-table-wrap {
        padding: 16px;
        overflow-x: auto;
      }

      .af-fig-table {
        width: 100%;
        border-collapse: collapse;
        font-family: var(--font-mono);
        font-size: 12px;
      }

      .af-fig-table th,
      .af-fig-table td {
        padding: 9px 10px;
        text-align: left;
        border-bottom: 1px solid var(--border-subtle);
      }

      .af-fig-table th {
        font-size: 10px;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        color: var(--text-muted);
      }

      /* 8. 3-Column Presets Launcher */
      .af-presets-grid {
        display: grid;
        grid-template-columns: 1fr;
        gap: 16px;
      }

      @media (min-width: 768px) {
        .af-presets-grid {
          grid-template-columns: repeat(3, 1fr);
        }
      }

      .af-preset-card {
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        gap: 16px;
        padding: 22px;
        background-color: var(--bg-surface);
        border: 1px solid var(--border-subtle);
        border-radius: var(--radius-md);
        transition:
          border-color var(--dur-fast) var(--ease-tech),
          background-color var(--dur-fast) var(--ease-tech);
      }

      .af-preset-card:hover {
        border-color: var(--accent-border);
        background-color: var(--bg-console);
      }

      .af-preset-card h3 {
        margin: 8px 0 6px;
        font-size: 17px;
        font-weight: 500;
        color: var(--text-primary);
      }

      .af-preset-card p {
        margin: 0;
        font-size: 14px;
        color: var(--text-secondary);
      }

      /* 9. Bottom Callout + Matrix Graphic + Footer */
      .af-bottom-cta {
        display: grid;
        grid-template-columns: 1fr;
        gap: 24px;
        align-items: center;
      }

      @media (min-width: 860px) {
        .af-bottom-cta {
          grid-template-columns: 1.2fr 0.8fr;
        }
      }

      .af-matrix-bars {
        display: grid;
        grid-template-columns: repeat(12, 1fr);
        gap: 6px;
        padding: 16px;
        background-color: var(--bg-inset);
        border: 1px solid var(--border-subtle);
        border-radius: var(--radius-sm);
      }

      .af-matrix-bars__col {
        display: flex;
        flex-direction: column;
        gap: 4px;
      }

      .af-matrix-bars__cell {
        height: 10px;
        border-radius: 1px;
        background-color: var(--border-subtle);
      }

      .af-matrix-bars__cell--on {
        background-color: var(--accent);
      }

      .af-matrix-bars__cell--dim {
        background-color: var(--accent-surface-hover);
      }

      .af-footer {
        padding: 40px 0 48px;
        background-color: var(--bg-canvas);
      }

      .af-footer__grid {
        display: grid;
        grid-template-columns: 1fr;
        gap: 28px;
      }

      @media (min-width: 768px) {
        .af-footer__grid {
          grid-template-columns: 1.5fr 1fr 1fr 1fr;
        }
      }

      .af-footer__col h4 {
        margin: 0 0 10px;
        font-family: var(--font-mono);
        font-size: 11px;
        font-weight: 500;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        color: var(--text-muted);
      }

      .af-footer__col ul {
        margin: 0;
        padding: 0;
        list-style: none;
        display: flex;
        flex-direction: column;
        gap: 7px;
        font-size: 13px;
        color: var(--text-secondary);
      }

      .af-footer__col a:hover {
        color: var(--accent);
      }
      ```
      Create `frontend/src/components/LandingPage.tsx`:
      ```tsx
      // frontend/src/components/LandingPage.tsx
      import { useState, type MouseEvent } from 'react';
      import type { PolicyPreset } from '../types/api';
      import '../styles/landing.css';

      export interface LandingPageProps {
        presets: PolicyPreset[];
        onNavigate: (path: string) => void;
      }

      interface FallbackPreset {
        preset_key: string;
        title: string;
        domain_summary: string;
        clause_count: number;
      }

      const FALLBACK_PRESETS: readonly FallbackPreset[] = [
        {
          preset_key: 'deal-desk',
          title: 'Enterprise SaaS Deal-Desk & Margin Governance',
          domain_summary: 'Gross margin floor (<60%), discounting tiers, and VP escalation bounds.',
          clause_count: 18,
        },
        {
          preset_key: 'credit-underwriting',
          title: 'Commercial Credit Underwriting & Sanctions',
          domain_summary: 'FICO, DTI, collateral thresholds, and hard sanctions prohibitions.',
          clause_count: 15,
        },
        {
          preset_key: 'data-access',
          title: 'Regulated Healthcare & Financial Data-Access',
          domain_summary: 'PHI classification, MFA mandate, BAA checks, and bulk export guards.',
          clause_count: 14,
        },
      ];

      type TerminalTab = 'z3' | 'decide' | 'dag';

      const TERMINAL_SNIPPETS: Record<TerminalTab, string> = {
        z3: `$ axiomforge verify --policy deal-desk.txt --solver z3
[01] ClauseExtractor   18 verbatim spans aligned          112ms
[02] Formalizer        PolicyIR validated (0 errors)      248ms
[03] Z3 Verifier       2 contradictions · 1 gap · 1 breach  4.1ms
[04] PolicyMediator    4 redlines -> CERTIFIED_SAFE (0/0)   3.2ms`,
        decide: `$ curl -X POST /api/v1/policies/pol_dd01/decide \\
  -d '{"payload":{"arr_usd":250000,"gross_margin_pct":59.99}}'
{
  "decision": "HARD_REJECT",
  "z3_verified": true,
  "latency_ms": 2.14,
  "proof_hash": "9f82c1e4...a71b"
}`,
        dag: `DAG CHECKPOINT LOG (SQLite WAL · Zero exec/eval)
seq=01  node_started          ClauseExtractor       attempt=1
seq=02  node_completed        ClauseExtractor       gemini-2.5-flash
seq=03  node_retry            Formalizer            diagnostic=unknown_field
seq=04  verification_complete AdversarialVerifier   CERTIFIED_SAFE`,
      };

      const MATRIX_PATTERN: readonly (readonly number[])[] = [
        [0, 1, 2, 1, 0],
        [1, 2, 2, 0, 1],
        [0, 0, 2, 2, 1],
        [2, 1, 0, 2, 0],
        [1, 2, 1, 2, 2],
        [0, 2, 2, 1, 0],
        [2, 2, 1, 0, 1],
        [1, 0, 2, 2, 2],
        [0, 2, 1, 2, 0],
        [2, 1, 2, 0, 1],
        [1, 2, 0, 1, 2],
        [0, 1, 2, 2, 1],
      ];

      export function LandingPage({ presets, onNavigate }: LandingPageProps) {
        const [activeTab, setActiveTab] = useState<TerminalTab>('z3');
        const [mobileMenuOpen, setMobileMenuOpen] = useState<boolean>(false);

        const displayedPresets: readonly FallbackPreset[] =
          presets.length > 0 ? presets : FALLBACK_PRESETS;

        const handleSpaLink = (path: string) => (ev: MouseEvent<HTMLAnchorElement>) => {
          if (ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey || ev.button !== 0) {
            return;
          }
          ev.preventDefault();
          onNavigate(path);
        };

        return (
          <div className="af-landing">
            {/* 1. Sticky 64px top nav */}
            <header className="af-nav">
              <div className="af-container af-nav__inner">
                <a href="/" className="af-brand" onClick={handleSpaLink('/')}>
                  <span className="af-brand__mark" aria-hidden="true">
                    A
                  </span>
                  AXIOMFORGE
                </a>

                <nav className="af-nav__links" aria-label="Primary">
                  <a href="#architecture" className="af-nav__link">
                    Architecture
                  </a>
                  <a href="#proofs" className="af-nav__link">
                    Proofs
                  </a>
                  <a href="#console" className="af-nav__link">
                    Console
                  </a>
                  <a href="#presets" className="af-nav__link">
                    Presets
                  </a>
                </nav>

                <div className="af-nav__actions">
                  <a
                    href="/app"
                    className="af-nav__link af-nav__ghost"
                    onClick={handleSpaLink('/app')}
                  >
                    Open Workbench
                  </a>
                  <a
                    href="/app?preset=deal-desk"
                    className="btn-primary"
                    onClick={handleSpaLink('/app?preset=deal-desk')}
                  >
                    Audit Policy
                  </a>
                  <button
                    type="button"
                    className="af-nav__menu-btn"
                    aria-expanded={mobileMenuOpen}
                    aria-label="Toggle navigation menu"
                    onClick={() => setMobileMenuOpen((prev) => !prev)}
                  >
                    {mobileMenuOpen ? 'CLOSE' : 'MENU'}
                  </button>
                </div>
              </div>

              {mobileMenuOpen && (
                <div className="af-nav__mobile-drawer">
                  <a href="#architecture" className="af-nav__link" onClick={() => setMobileMenuOpen(false)}>
                    Architecture
                  </a>
                  <a href="#proofs" className="af-nav__link" onClick={() => setMobileMenuOpen(false)}>
                    Proofs
                  </a>
                  <a href="#console" className="af-nav__link" onClick={() => setMobileMenuOpen(false)}>
                    Console
                  </a>
                  <a href="#presets" className="af-nav__link" onClick={() => setMobileMenuOpen(false)}>
                    Presets
                  </a>
                  <a href="/app" className="af-nav__link" onClick={handleSpaLink('/app')}>
                    Open Workbench
                  </a>
                </div>
              )}
            </header>

            <main>
              {/* 2. Asymmetric Hero */}
              <section className="af-hero">
                <div className="af-container">
                  <div className="af-hero__grid">
                    <div className="af-hero__left">
                      <div className="af-terminal">
                        <div className="af-terminal__bar">
                          <div className="af-terminal__tabs" role="tablist" aria-label="Telemetry views">
                            <button
                              type="button"
                              role="tab"
                              aria-selected={activeTab === 'z3'}
                              className="af-terminal__tab"
                              onClick={() => setActiveTab('z3')}
                            >
                              Z3 SMT
                            </button>
                            <button
                              type="button"
                              role="tab"
                              aria-selected={activeTab === 'decide'}
                              className="af-terminal__tab"
                              onClick={() => setActiveTab('decide')}
                            >
                              DECIDE API
                            </button>
                            <button
                              type="button"
                              role="tab"
                              aria-selected={activeTab === 'dag'}
                              className="af-terminal__tab"
                              onClick={() => setActiveTab('dag')}
                            >
                              DAG
                            </button>
                          </div>
                          <span className="mono-label">ZERO EXEC / EVAL</span>
                        </div>
                        <pre className="af-terminal__body">
                          <code>{TERMINAL_SNIPPETS[activeTab]}</code>
                        </pre>
                      </div>

                      <div className="af-hero__copy">
                        <h1 className="af-hero__h1">Enterprise policies that prove themselves safe.</h1>
                        <p className="af-hero__sub">
                          Compile plain-English governance into Z3 SMT proofs, repair conflicts
                          automatically, and serve sub-10ms verified decisions.
                        </p>
                        <div className="af-hero__cta-row">
                          <a
                            href="/app"
                            className="btn-primary"
                            onClick={handleSpaLink('/app')}
                          >
                            Launch Workbench
                          </a>
                          <a
                            href="/app?preset=deal-desk"
                            className="btn-secondary"
                            onClick={handleSpaLink('/app?preset=deal-desk')}
                          >
                            Try Deal-Desk Preset
                          </a>
                        </div>
                      </div>
                    </div>

                    <div className="af-hero-schematic" aria-label="Neuro-symbolic verification pipeline">
                      <div className="af-hero-schematic__head">
                        <span className="mono-label">SYSTEM PIPELINE · NEURO-SYMBOLIC DAG</span>
                        <span className="status-pill status-pill--success">
                          <span className="status-dot" />
                          CERTIFIED_SAFE
                        </span>
                      </div>

                      <div className="af-dag-flow">
                        <div className="af-dag-node">
                          <div>
                            <div className="af-dag-node__title">01 · ClauseExtractor</div>
                            <div className="af-dag-node__meta">Verbatim char spans + typed domain fields</div>
                          </div>
                          <span className="status-pill">JSON IR</span>
                        </div>
                        <div className="af-dag-node">
                          <div>
                            <div className="af-dag-node__title">02 · Formalizer (Self-Heal)</div>
                            <div className="af-dag-node__meta">AST compilation + compiler diagnostic loop</div>
                          </div>
                          <span className="status-pill">REALVAL</span>
                        </div>
                        <div className="af-dag-node">
                          <div>
                            <div className="af-dag-node__title">03 · AdversarialVerifier</div>
                            <div className="af-dag-node__meta">4 formal Z3 proofs + minimal UNSAT cores</div>
                          </div>
                          <span className="status-pill status-pill--warning">Z3 SMT</span>
                        </div>
                        <div className="af-dag-node af-dag-node--verified">
                          <div>
                            <div className="af-dag-node__title">04 · PolicyMediator &amp; /decide</div>
                            <div className="af-dag-node__meta">Z3-gated clause redlines + proof-carrying API</div>
                          </div>
                          <span className="status-pill status-pill--success">&lt; 10MS</span>
                        </div>
                      </div>

                      <div className="af-hero-schematic__matrix">
                        <div className="af-metric-cell">
                          <span className="af-metric-cell__val">0</span>
                          <span className="af-metric-cell__key">Conflicts</span>
                        </div>
                        <div className="af-metric-cell">
                          <span className="af-metric-cell__val">0</span>
                          <span className="af-metric-cell__key">Gaps</span>
                        </div>
                        <div className="af-metric-cell">
                          <span className="af-metric-cell__val">0</span>
                          <span className="af-metric-cell__key">Shadowed</span>
                        </div>
                        <div className="af-metric-cell">
                          <span className="af-metric-cell__val">0</span>
                          <span className="af-metric-cell__key">Breaches</span>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>

                <div className="af-container">
                  <div className="af-invariant-strip">
                    <div className="af-invariant-strip__item">
                      <strong>Z3 SMT 4-CLASS PROOFS</strong>
                      <span>Contradictions, gaps, dead rules, invariants</span>
                    </div>
                    <div className="af-invariant-strip__item">
                      <strong>EXACT DECIMAL PARITY</strong>
                      <span>Decimal runtime matches z3.RealVal</span>
                    </div>
                    <div className="af-invariant-strip__item">
                      <strong>ZERO ARBITRARY EXEC</strong>
                      <span>Declarative Pydantic v2 AST compiler</span>
                    </div>
                    <div className="af-invariant-strip__item">
                      <strong>NO LOGIN WALL</strong>
                      <span>Instant live workbench &amp; BYOK support</span>
                    </div>
                  </div>
                </div>
              </section>

              {/* 3. Two-Tone Editorial Statement + Asymmetric Showcase */}
              <section id="architecture" className="af-section">
                <div className="af-container">
                  <p className="af-statement">
                    One deterministic compiler.{' '}
                    <span className="af-statement__muted">
                      Plain-English enterprise policies enter, typed Policy IR compiles straight to
                      Z3 SMT logic without exec or eval.
                    </span>{' '}
                    Every runtime decision carries a SHA-256 proof witness.
                  </p>

                  <div className="af-asymmetric-band">
                    <div className="af-surface-card">
                      <span className="mono-label">CERTIFICATION PREDICATE</span>
                      <div className="af-mini-console" style={{ marginTop: 12 }}>
                        <div>contradictions == 0</div>
                        <div>coverage_gaps  == 0</div>
                        <div>shadowed_rules == 0</div>
                        <div>inv_breaches   == 0</div>
                        <div className="af-terminal__accent" style={{ marginTop: 8 }}>
                          =&gt; status = CERTIFIED_SAFE
                        </div>
                      </div>
                    </div>

                    <div className="af-surface-card">
                      <span className="mono-label">SQLITE WAL EVENT-SOURCED EXECUTION</span>
                      <p style={{ color: 'var(--text-secondary)', marginTop: 10, marginBottom: 14 }}>
                        Every agent transition commits a durable checkpoint before streaming SSE
                        events. Cache replays expose full provenance with one-click fresh bypass.
                      </p>
                      <div className="af-mini-console">
                        <code>
                          policies -&gt; policy_versions -&gt; runs -&gt; run_checkpoints -&gt;
                          run_events (SSE) -&gt; decision_audit_log
                        </code>
                      </div>
                    </div>
                  </div>
                </div>
              </section>

              {/* 4. 4-Column Telemetry Proof Pillars */}
              <section id="proofs" className="af-section af-section--alt">
                <div className="af-container">
                  <h2 className="af-section-title">
                    Four formal Z3 proofs over every policy version.
                  </h2>

                  <div className="af-pillars">
                    <article className="af-pillar">
                      <div className="af-pillar__head">
                        <span>01 CONTRADICTIONS</span>
                        <span>-&gt;</span>
                      </div>
                      <div className="af-pillar__viz">
                        <div className="af-bar-row">
                          <span>TIER 50</span>
                          <div className="af-bar-track">
                            <div className="af-bar-fill af-bar-fill--danger" style={{ width: '82%' }} />
                          </div>
                        </div>
                        <div className="af-bar-row">
                          <span>CORE</span>
                          <div className="af-bar-track">
                            <div className="af-bar-fill" style={{ width: '100%' }} />
                          </div>
                        </div>
                      </div>
                      <ul className="af-spec-list">
                        <li>
                          <strong>Same-tier collisions</strong> detected across rule pairs
                        </li>
                        <li>
                          <strong>Tracked UNSAT core</strong> isolates conflicting clauses
                        </li>
                        <li>
                          <strong>Concrete payload</strong> extracted as counterexample
                        </li>
                      </ul>
                    </article>

                    <article className="af-pillar">
                      <div className="af-pillar__head">
                        <span>02 COVERAGE GAPS</span>
                        <span>-&gt;</span>
                      </div>
                      <div className="af-pillar__viz">
                        <div className="af-bar-row">
                          <span>DOMAIN</span>
                          <div className="af-bar-track">
                            <div className="af-bar-fill" style={{ width: '74%' }} />
                          </div>
                        </div>
                        <div className="af-bar-row">
                          <span>UNMATCH</span>
                          <div className="af-bar-track">
                            <div className="af-bar-fill af-bar-fill--warning" style={{ width: '26%' }} />
                          </div>
                        </div>
                      </div>
                      <ul className="af-spec-list">
                        <li>
                          <strong>Exhaustive scan</strong> checks negation of all rules
                        </li>
                        <li>
                          <strong>Blocking clauses</strong> surface up to 3 distinct gaps
                        </li>
                        <li>
                          <strong>Zero silent holes</strong> in production traffic
                        </li>
                      </ul>
                    </article>

                    <article className="af-pillar">
                      <div className="af-pillar__head">
                        <span>03 SHADOWED RULES</span>
                        <span>-&gt;</span>
                      </div>
                      <div className="af-pillar__viz">
                        <div className="af-bar-row">
                          <span>PRIO 90</span>
                          <div className="af-bar-track">
                            <div className="af-bar-fill" style={{ width: '90%' }} />
                          </div>
                        </div>
                        <div className="af-bar-row">
                          <span>DEAD</span>
                          <div className="af-bar-track">
                            <div className="af-bar-fill af-bar-fill--warning" style={{ width: '38%' }} />
                          </div>
                        </div>
                      </div>
                      <ul className="af-spec-list">
                        <li>
                          <strong>Unreachable rules</strong> proven unsatisfiable or masked
                        </li>
                        <li>
                          <strong>Masking trace</strong> cites superseding rule IDs
                        </li>
                        <li>
                          <strong>Mediator pruning</strong> removes dead clauses cleanly
                        </li>
                      </ul>
                    </article>

                    <article className="af-pillar">
                      <div className="af-pillar__head">
                        <span>04 SAFETY INVARIANTS</span>
                        <span>-&gt;</span>
                      </div>
                      <div className="af-pillar__viz">
                        <div className="af-bar-row">
                          <span>INV1</span>
                          <div className="af-bar-track">
                            <div className="af-bar-fill af-bar-fill--danger" style={{ width: '64%' }} />
                          </div>
                        </div>
                        <div className="af-bar-row">
                          <span>GUARD</span>
                          <div className="af-bar-track">
                            <div className="af-bar-fill" style={{ width: '100%' }} />
                          </div>
                        </div>
                      </div>
                      <ul className="af-spec-list">
                        <li>
                          <strong>Hard invariants</strong> forbid unsafe outcomes globally
                        </li>
                        <li>
                          <strong>Exact Decimal</strong> catches 59.99 vs 60.00 edges
                        </li>
                        <li>
                          <strong>Signed certificate</strong> only after 0 breaches
                        </li>
                      </ul>
                    </article>
                  </div>
                </div>
              </section>

              {/* 5. 2-Column Comparison */}
              <section className="af-section">
                <div className="af-container">
                  <h2 className="af-section-title">
                    Two ways to enforce enterprise policy.
                  </h2>

                  <div className="af-compare-grid">
                    <div className="af-compare-col">
                      <span className="mono-label">BASELINE · PROBABILISTIC</span>
                      <h3>Raw LLM policy guessing</h3>
                      <ul className="af-spec-list">
                        <li>
                          <strong>Probabilistic drift:</strong> identical inputs can flip verdicts
                          under temperature or context changes.
                        </li>
                        <li>
                          <strong>Hidden loopholes:</strong> prompts rarely spot overlapping
                          priority tiers or boundary gaps.
                        </li>
                        <li>
                          <strong>High tail latency:</strong> 400ms to 2000ms per policy decision
                          plus ongoing token spend.
                        </li>
                        <li>
                          <strong>No formal audit trail:</strong> free-text rationale cannot prove
                          safety invariants hold globally.
                        </li>
                      </ul>
                    </div>

                    <div className="af-compare-col af-compare-col--accent">
                      <span className="mono-label">AXIOMFORGE · NEURO-SYMBOLIC</span>
                      <h3>Z3-certified policy compilation</h3>
                      <ul className="af-spec-list">
                        <li>
                          <strong>Deterministic AST compiler:</strong> LLMs author structured IR
                          once; Z3 verifies every state in the domain.
                        </li>
                        <li>
                          <strong>Autonomous mediation:</strong> Z3-gated repair loop produces
                          clause-level redline diffs until 0 defects remain.
                        </li>
                        <li>
                          <strong>Sub-10ms decision API:</strong> zero-LLM runtime evaluator with
                          in-process Z3 point-model verification.
                        </li>
                        <li>
                          <strong>Cryptographic proof hash:</strong> every verdict cites verbatim
                          clauses and verifiable SHA-256 digest.
                        </li>
                      </ul>
                    </div>
                  </div>
                </div>
              </section>

              {/* 6. 2x2 Feature Bento Grid */}
              <section className="af-section af-section--alt">
                <div className="af-container">
                  <h2 className="af-section-title">
                    LLM velocity meets mathematical certification.
                  </h2>

                  <div className="af-bento">
                    <div className="af-bento-card">
                      <div>
                        <h3>Bounded self-healing formalizer</h3>
                        <p>
                          Compiler diagnostics catch type, bound, and clause mismatches and feed
                          structured fixes back into bounded retry attempts.
                        </p>
                      </div>
                      <div className="af-mini-console">
                        <div>Attempt 1 -&gt; E_UNKNOWN_FIELD (retrying)</div>
                        <div className="af-terminal__accent">
                          Attempt 2 -&gt; 0 diagnostics · PolicyIR valid
                        </div>
                      </div>
                    </div>

                    <div className="af-bento-card">
                      <div>
                        <h3>Sub-10ms proof-carrying /decide API</h3>
                        <p>
                          Execute exact Decimal runtime evaluation with an in-process Z3 point
                          witness and copyable curl commands.
                        </p>
                      </div>
                      <div className="af-mini-console">
                        <div>POST /api/v1/policies/:id/decide</div>
                        <div className="af-terminal__accent">
                          DECIDED · z3_verified=true · 2.1ms
                        </div>
                      </div>
                    </div>

                    <div className="af-bento-card">
                      <div>
                        <h3>Autonomous clause-level mediation</h3>
                        <p>
                          PolicyMediator repairs contradictions, closes gaps, prunes shadowed
                          rules, and mints a downloadable FormalProofCertificate JSON.
                        </p>
                      </div>
                      <div className="af-mini-console">
                        <div>[MODIFY C4]  align tier priority 50 -&gt; 80</div>
                        <div className="af-terminal__accent">
                          [PRUNE  C11] dead rule removed · 4 -&gt; 0 defects
                        </div>
                      </div>
                    </div>

                    <div className="af-bento-card">
                      <div>
                        <h3>Parallel Raw-LLM vs. Z3 ablation bench</h3>
                        <p>
                          Benchmark live Raw-LLM verdicts concurrently against AxiomForge&apos;s Z3
                          engine on adversarial edge cases in a single round-trip.
                        </p>
                      </div>
                      <div className="af-mini-console">
                        <div>Raw LLM avg: 840ms · Z3 Engine avg: 2.3ms</div>
                        <div className="af-terminal__accent">
                          Measured speedup: 365x · exact invariant parity
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </section>

              {/* 7. FIG. 1 Full-Width Web Console Showcase */}
              <section id="console" className="af-section">
                <div className="af-container">
                  <div
                    style={{
                      display: 'flex',
                      flexWrap: 'wrap',
                      alignItems: 'baseline',
                      justifyContent: 'space-between',
                      gap: 12,
                      marginBottom: 16,
                    }}
                  >
                    <span className="mono-label">FIG. 1 · AXIOMFORGE VERIFICATION WORKBENCH</span>
                    <a href="/app" className="btn-primary" onClick={handleSpaLink('/app')}>
                      Open Live Console
                    </a>
                  </div>

                  <div className="af-fig-frame">
                    <div className="af-fig-frame__top">
                      <span className="mono-label">AXIOMFORGE / WORKBENCH / DEAL-DESK</span>
                      <span className="status-pill status-pill--success">
                        <span className="status-dot" />
                        CERTIFIED_SAFE · v2
                      </span>
                    </div>
                    <div className="af-fig-frame__body">
                      <div className="af-fig-sidebar">
                        <div className="af-fig-nav-item af-fig-nav-item--active">01 POLICY INTAKE</div>
                        <div className="af-fig-nav-item">02 EXECUTION TRACE</div>
                        <div className="af-fig-nav-item">03 VERIFICATION</div>
                        <div className="af-fig-nav-item">04 MEDIATION</div>
                        <div className="af-fig-nav-item">05 DECIDE &amp; ABLATE</div>
                      </div>
                      <div className="af-fig-table-wrap">
                        <table className="af-fig-table">
                          <thead>
                            <tr>
                              <th>Proof Class</th>
                              <th>Before (v1)</th>
                              <th>After (v2)</th>
                              <th>Status</th>
                            </tr>
                          </thead>
                          <tbody>
                            <tr>
                              <td>Contradictions (UNSAT Core)</td>
                              <td>2</td>
                              <td>0</td>
                              <td>
                                <span className="status-pill status-pill--success">VERIFIED</span>
                              </td>
                            </tr>
                            <tr>
                              <td>Coverage Gaps</td>
                              <td>1</td>
                              <td>0</td>
                              <td>
                                <span className="status-pill status-pill--success">VERIFIED</span>
                              </td>
                            </tr>
                            <tr>
                              <td>Shadowed / Dead Rules</td>
                              <td>1</td>
                              <td>0</td>
                              <td>
                                <span className="status-pill status-pill--success">PRUNED</span>
                              </td>
                            </tr>
                            <tr>
                              <td>Hard Safety Invariants</td>
                              <td>1</td>
                              <td>0</td>
                              <td>
                                <span className="status-pill status-pill--success">PROVEN</span>
                              </td>
                            </tr>
                          </tbody>
                        </table>
                      </div>
                    </div>
                  </div>
                </div>
              </section>

              {/* 8. 3-Column One-Click Presets Launcher */}
              <section id="presets" className="af-section af-section--alt">
                <div className="af-container">
                  <h2 className="af-section-title">
                    Launch an enterprise preset in one click.
                  </h2>

                  <div className="af-presets-grid">
                    {displayedPresets.map((preset) => {
                      const target = `/app?preset=${encodeURIComponent(preset.preset_key)}`;
                      return (
                        <a
                          key={preset.preset_key}
                          href={target}
                          className="af-preset-card"
                          onClick={handleSpaLink(target)}
                        >
                          <div>
                            <span className="mono-label">
                              PRESET · {preset.clause_count} CLAUSES
                            </span>
                            <h3>{preset.title}</h3>
                            <p>{preset.domain_summary}</p>
                          </div>
                          <div
                            style={{
                              display: 'flex',
                              alignItems: 'center',
                              justifyContent: 'space-between',
                              paddingTop: 12,
                              borderTop: '1px solid var(--border-subtle)',
                            }}
                          >
                            <span className="mono-label" style={{ color: 'var(--accent)' }}>
                              LOAD IN WORKBENCH
                            </span>
                            <span className="mono-label" style={{ color: 'var(--accent)' }}>
                              -&gt;
                            </span>
                          </div>
                        </a>
                      );
                    })}
                  </div>
                </div>
              </section>

              {/* 9. Bottom Callout + Matrix Graphic */}
              <section className="af-section">
                <div className="af-container af-bottom-cta">
                  <div>
                    <h2 className="af-section-title" style={{ marginBottom: 10 }}>
                      Verify your enterprise policy.
                    </h2>
                    <p style={{ color: 'var(--text-secondary)', marginTop: 0, marginBottom: 20 }}>
                      Zero login wall. Paste plain-English rules or run a preset with live Z3
                      proofs and optional memory-only BYOK keys.
                    </p>
                    <div className="af-hero__cta-row">
                      <a href="/app" className="btn-primary" onClick={handleSpaLink('/app')}>
                        Launch Workbench
                      </a>
                      <a
                        href="/app?preset=data-access"
                        className="btn-secondary"
                        onClick={handleSpaLink('/app?preset=data-access')}
                      >
                        Try PHI Data-Access
                      </a>
                    </div>
                  </div>

                  <div className="af-matrix-bars" aria-hidden="true">
                    {MATRIX_PATTERN.map((col, colIdx) => (
                      <div key={colIdx} className="af-matrix-bars__col">
                        {col.map((cell, rowIdx) => (
                          <span
                            key={rowIdx}
                            className={`af-matrix-bars__cell ${
                              cell === 2
                                ? 'af-matrix-bars__cell--on'
                                : cell === 1
                                  ? 'af-matrix-bars__cell--dim'
                                  : ''
                            }`}
                          />
                        ))}
                      </div>
                    ))}
                  </div>
                </div>
              </section>
            </main>

            <footer className="af-footer">
              <div className="af-container af-footer__grid">
                <div>
                  <a href="/" className="af-brand" onClick={handleSpaLink('/')}>
                    <span className="af-brand__mark" aria-hidden="true">
                      A
                    </span>
                    AXIOMFORGE
                  </a>
                  <p style={{ color: 'var(--text-muted)', fontSize: 13, maxWidth: '34ch' }}>
                    Neuro-symbolic multi-agent policy compiler, Z3 formal verifier, autonomous
                    mediator, and proof-carrying decision API.
                  </p>
                </div>

                <div className="af-footer__col">
                  <h4>Workbench</h4>
                  <ul>
                    <li>
                      <a href="/app" onClick={handleSpaLink('/app')}>
                        Policy Intake &amp; Audit
                      </a>
                    </li>
                    <li>
                      <a href="/app" onClick={handleSpaLink('/app')}>
                        Decision API Playground
                      </a>
                    </li>
                    <li>
                      <a href="/app" onClick={handleSpaLink('/app')}>
                        Raw-LLM vs. Z3 Ablation
                      </a>
                    </li>
                  </ul>
                </div>

                <div className="af-footer__col">
                  <h4>Presets</h4>
                  <ul>
                    {displayedPresets.map((preset) => {
                      const target = `/app?preset=${encodeURIComponent(preset.preset_key)}`;
                      return (
                        <li key={preset.preset_key}>
                          <a href={target} onClick={handleSpaLink(target)}>
                            {preset.preset_key}
                          </a>
                        </li>
                      );
                    })}
                  </ul>
                </div>

                <div className="af-footer__col">
                  <h4>Architecture</h4>
                  <ul>
                    <li>
                      <a href="#proofs">4 Formal Z3 Proofs</a>
                    </li>
                    <li>
                      <a href="#console">Verification Console</a>
                    </li>
                    <li>
                      <span style={{ color: 'var(--text-muted)' }}>
                        Zyrelyx Global AI Hackathon 2026
                      </span>
                    </li>
                  </ul>
                </div>
              </div>
            </footer>
          </div>
        );
      }
      ```
- [ ] **Step 4: Run to confirm it passes**
      Run: `npm --prefix frontend run test -- --run src/components/__tests__/LandingPage.test.tsx`
      Expected: passed
- [ ] **Step 5: Commit (orchestrator-performed — executor skips this)**
      The orchestrator re-runs the gate, scope-checks the worktree against `Files:`, reviews the diff, and commits exactly those declared paths with the message below. Executors never touch git write commands. This message is the single authored source for `manifest.json`'s `commit` field — the two must match byte-for-byte.
      Message: `feat(frontend-ui): build Oxide-structured AxiomForge landing page`

---

### Task 3: Build workbench stylesheet, Policy Intake + BYOK drawer, and Live SSE Execution Trace panels

Visual source: docs/design/frontend-reference.md. Build to it exactly; do not restyle.

**Files:**
- Create: `frontend/src/styles/workbench.css`
- Create: `frontend/src/components/PolicyIntakePanel.tsx`
- Create: `frontend/src/components/ExecutionTracePanel.tsx`
- Test: `frontend/src/components/__tests__/IntakeAndTrace.test.tsx`

**Depends on:** Task 1, frontend-data:2, frontend-data:4, frontend-data:5
**Effort:** high
**Provides:** `frontend/src/styles/workbench.css`, `PolicyIntakePanelProps`, `PolicyIntakePanel`, `ExecutionTracePanelProps`, `ExecutionTracePanel`
**Requires:** `frontend/src/styles/tokens.css`, `ByokProvider`, `PolicyPreset`, `RunDetail`, `RunCheckpoint`, `RunStreamEvent`, `UseByokCredentialsResult`, `UseRunStreamResult`, `UsePolicyWorkspaceResult`

- [ ] **Step 1: Write the failing test**
      ```tsx
      // frontend/src/components/__tests__/IntakeAndTrace.test.tsx
      import { afterEach, describe, expect, it, vi } from 'vitest';
      import { cleanup, fireEvent, render, screen } from '@testing-library/react';
      import { PolicyIntakePanel } from '../PolicyIntakePanel';
      import { ExecutionTracePanel } from '../ExecutionTracePanel';
      import type { PolicyPreset, RunDetail } from '../../types/api';
      import type { UseByokCredentialsResult } from '../../hooks/useByokCredentials';
      import type { UseRunStreamResult } from '../../hooks/useRunStream';
      import type { UsePolicyWorkspaceResult } from '../../hooks/usePolicyWorkspace';

      const PRESETS: PolicyPreset[] = [
        {
          preset_key: 'deal-desk',
          title: 'Deal Desk',
          domain_summary: 'Margin governance',
          clause_count: 18,
          policy_text: 'Margin < 60 rejects.',
          adversarial_cases: [],
        },
      ];

      function makeByok(overrides: Partial<UseByokCredentialsResult> = {}): UseByokCredentialsResult {
        return {
          credentials: { apiKey: '', provider: 'gemini' },
          hasKey: false,
          setApiKey: vi.fn(),
          setProvider: vi.fn(),
          clear: vi.fn(),
          ...overrides,
        };
      }

      function makeStream(overrides: Partial<UseRunStreamResult> = {}): UseRunStreamResult {
        return {
          events: [
            { seq: 1, event_type: 'node_started', payload: { node: 'ClauseExtractor', attempt: 1 } },
            { seq: 2, event_type: 'provider_fallback', payload: { from: 'gemini', to: 'groq' } },
          ],
          streamStatus: 'completed',
          cacheHit: true,
          originalRunId: 'run_orig_99',
          originalCreatedAt: '2026-12-22T18:00:00+00:00',
          terminalError: null,
          ...overrides,
        };
      }

      function makeWorkspace(overrides: Partial<UsePolicyWorkspaceResult> = {}): UsePolicyWorkspaceResult {
        const activeRun: RunDetail = {
          id: 'run_2',
          policy_id: 'pol_1',
          policy_version_id: 'ver_1',
          mode: 'audit',
          status: 'completed',
          cache_hit: true,
          original_run_id: 'run_orig_99',
          original_created_at: '2026-12-22T18:00:00+00:00',
          total_latency_ms: 42.5,
          total_tokens: 512,
          error_detail: null,
          started_at: '2026-12-22T19:00:00+00:00',
          finished_at: '2026-12-22T19:00:01+00:00',
          checkpoints: [
            {
              id: 'cp_1',
              node_name: 'ClauseExtractor',
              attempt: 1,
              status: 'completed',
              input_data: {},
              output_data: {},
              provider: 'gemini',
              model: 'gemini-2.5-flash',
              latency_ms: 110.2,
              prompt_tokens: 200,
              completion_tokens: 150,
              error_detail: null,
              created_at: '2026-12-22T19:00:00+00:00',
            },
            {
              id: 'cp_2',
              node_name: 'Formalizer',
              attempt: 2,
              status: 'retrying',
              input_data: {},
              output_data: {},
              provider: 'groq',
              model: 'llama-3.3-70b-versatile',
              latency_ms: 195.4,
              prompt_tokens: 120,
              completion_tokens: 42,
              error_detail: 'Unknown field foo_bar',
              created_at: '2026-12-22T19:00:01+00:00',
            },
          ],
          policy_version: null,
        };

        return {
          uiState: 'rate_limited',
          presets: PRESETS,
          selectedPresetKey: 'deal-desk',
          title: 'Deal Desk',
          policyText: 'Margin < 60 rejects.',
          forceFresh: false,
          injectFormalizerFault: false,
          injectPrimaryTimeout: false,
          activePolicyId: 'pol_1',
          activeRunId: 'run_2',
          activeRun,
          auditVersion: null,
          activeVersion: null,
          stream: makeStream(),
          cacheHit: true,
          originalRunId: 'run_orig_99',
          originalCreatedAt: '2026-12-22T18:00:00+00:00',
          errorMessage: 'Rate limit exceeded',
          retryAfterSeconds: 14,
          selectPreset: vi.fn(),
          setTitle: vi.fn(),
          setPolicyText: vi.fn(),
          setForceFresh: vi.fn(),
          setInjectFormalizerFault: vi.fn(),
          setInjectPrimaryTimeout: vi.fn(),
          runAudit: vi.fn().mockResolvedValue(undefined),
          runRepair: vi.fn().mockResolvedValue(undefined),
          fetchCertificate: vi.fn().mockResolvedValue(null),
          ...overrides,
        };
      }

      describe('PolicyIntakePanel and ExecutionTracePanel', () => {
        afterEach(() => {
          cleanup();
        });

        it('renders 429 Retry-After banner, memory-only BYOK drawer, and triggers audit', () => {
          const workspace = makeWorkspace();
          const byok = makeByok();
          render(
            <PolicyIntakePanel
              workspace={workspace}
              byok={byok}
              byokOpen={true}
              onToggleByok={vi.fn()}
            />,
          );

          expect(screen.getByText(/Retry-After: 14s/)).toBeTruthy();
          expect(screen.getByLabelText(/BYOK API Key/i)).toBeTruthy();
          fireEvent.change(screen.getByLabelText(/BYOK API Key/i), {
            target: { value: 'mem_key_123' },
          });
          expect(byok.setApiKey).toHaveBeenCalledWith('mem_key_123');

          fireEvent.click(screen.getByRole('button', { name: /Audit Policy/i }));
          expect(workspace.runAudit).toHaveBeenCalledTimes(1);
        });

        it('renders cache provenance banner with Re-run Fresh action and checkpoint rows', () => {
          const workspace = makeWorkspace({ uiState: 'cached_replay', retryAfterSeconds: null, errorMessage: null });
          const byok = makeByok();
          render(<ExecutionTracePanel workspace={workspace} byok={byok} />);

          expect(screen.getByText(/run_orig_99/)).toBeTruthy();
          expect(screen.getByText(/Unknown field foo_bar/)).toBeTruthy();
          expect(screen.getByText(/provider_fallback/)).toBeTruthy();

          fireEvent.click(screen.getByRole('button', { name: /Re-run Fresh \(Bypass Cache\)/i }));
          expect(workspace.runAudit).toHaveBeenCalledWith({
            forceFreshOverride: true,
            byok: null,
          });
        });
      });
      ```
- [ ] **Step 2: Run to confirm it fails**
      Run: `npm --prefix frontend run test -- --run src/components/__tests__/IntakeAndTrace.test.tsx`
      Expected: FAIL — cannot resolve `../PolicyIntakePanel`
- [ ] **Step 3: Minimal implementation**
      Create `frontend/src/styles/workbench.css`:
      ```css
      /* Visual source: docs/design/frontend-reference.md (Oxide FIG. 1 Web Console shell) */
      .wb-shell {
        min-height: 100dvh;
        background-color: var(--bg-canvas);
        color: var(--text-primary);
        display: flex;
        flex-direction: column;
      }

      /* Sticky 56px top console bar */
      .wb-topbar {
        position: sticky;
        top: 0;
        z-index: 40;
        min-height: 56px;
        background-color: rgba(10, 14, 17, 0.96);
        backdrop-filter: blur(8px);
        border-bottom: 1px solid var(--border-subtle);
        padding: 8px 16px;
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
      }

      .wb-topbar__left,
      .wb-topbar__right {
        display: flex;
        align-items: center;
        gap: 12px;
        flex-wrap: wrap;
      }

      .wb-breadcrumb {
        font-family: var(--font-mono);
        font-size: 11px;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        color: var(--text-muted);
      }

      /* Two-column console layout (260px left rail on desktop, stacked on mobile) */
      .wb-body {
        width: 100%;
        max-width: var(--console-max);
        margin: 0 auto;
        flex: 1;
        display: grid;
        grid-template-columns: 1fr;
      }

      @media (min-width: 1024px) {
        .wb-body {
          grid-template-columns: 260px minmax(0, 1fr);
        }
      }

      .wb-rail {
        border-bottom: 1px solid var(--border-subtle);
        background-color: var(--bg-canvas-alt);
        padding: 14px 16px;
        display: flex;
        flex-direction: column;
        gap: 16px;
      }

      @media (min-width: 1024px) {
        .wb-rail {
          border-bottom: 0;
          border-right: 1px solid var(--border-subtle);
          position: sticky;
          top: 56px;
          height: calc(100dvh - 56px);
          overflow-y: auto;
        }
      }

      .wb-rail__nav {
        display: flex;
        flex-direction: row;
        overflow-x: auto;
        gap: 6px;
        padding-bottom: 4px;
      }

      @media (min-width: 1024px) {
        .wb-rail__nav {
          flex-direction: column;
          overflow-x: visible;
          padding-bottom: 0;
        }
      }

      .wb-rail__link {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        padding: 7px 10px;
        border: 1px solid var(--border-subtle);
        border-radius: var(--radius-sm);
        background-color: var(--bg-surface);
        font-family: var(--font-mono);
        font-size: 11px;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        color: var(--text-secondary);
        white-space: nowrap;
        transition:
          border-color var(--dur-fast) var(--ease-tech),
          color var(--dur-fast) var(--ease-tech);
      }

      .wb-rail__link:hover {
        border-color: var(--accent-border);
        color: var(--accent);
      }

      .wb-rail__section {
        display: flex;
        flex-direction: column;
        gap: 8px;
        padding-top: 12px;
        border-top: 1px solid var(--border-subtle);
      }

      .wb-main {
        padding: 16px;
        display: flex;
        flex-direction: column;
        gap: 16px;
        min-width: 0;
      }

      @media (min-width: 1024px) {
        .wb-main {
          padding: 20px 24px 48px;
        }
      }

      /* Console panels */
      .wb-panel {
        background-color: var(--bg-surface);
        border: 1px solid var(--border-subtle);
        border-radius: var(--radius-md);
        overflow: hidden;
      }

      .wb-panel__header {
        padding: 12px 16px;
        background-color: var(--bg-console);
        border-bottom: 1px solid var(--border-subtle);
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
      }

      .wb-panel__title {
        margin: 0;
        font-family: var(--font-mono);
        font-size: 12px;
        font-weight: 500;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: var(--text-primary);
      }

      .wb-panel__body {
        padding: 16px;
        display: flex;
        flex-direction: column;
        gap: 14px;
      }

      /* Forms & inputs */
      .wb-field {
        display: flex;
        flex-direction: column;
        gap: 6px;
      }

      .wb-label {
        font-family: var(--font-mono);
        font-size: 11px;
        font-weight: 500;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: var(--text-secondary);
      }

      .wb-input,
      .wb-select,
      .wb-textarea {
        width: 100%;
        padding: 9px 12px;
        background-color: var(--bg-inset);
        border: 1px solid var(--border-strong);
        border-radius: var(--radius-sm);
        color: var(--text-primary);
        font-size: 13px;
        transition: border-color var(--dur-fast) var(--ease-tech);
      }

      .wb-textarea {
        font-family: var(--font-mono);
        line-height: 1.55;
        resize: vertical;
        min-height: 160px;
      }

      .wb-input:focus,
      .wb-select:focus,
      .wb-textarea:focus {
        border-color: var(--accent);
        outline: none;
      }

      .wb-preset-bar {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
      }

      .wb-preset-btn {
        padding: 7px 11px;
        background-color: var(--bg-inset);
        border: 1px solid var(--border-strong);
        border-radius: var(--radius-sm);
        font-family: var(--font-mono);
        font-size: 11px;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        color: var(--text-secondary);
        cursor: pointer;
        transition:
          border-color var(--dur-fast) var(--ease-tech),
          background-color var(--dur-fast) var(--ease-tech),
          color var(--dur-fast) var(--ease-tech);
      }

      .wb-preset-btn--active {
        background-color: var(--accent-surface);
        border-color: var(--accent-border);
        color: var(--accent);
      }

      .wb-toggles {
        display: flex;
        flex-wrap: wrap;
        gap: 14px;
      }

      .wb-toggle {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        font-family: var(--font-mono);
        font-size: 11px;
        color: var(--text-secondary);
        cursor: pointer;
      }

      .wb-toggle input {
        accent-color: var(--accent);
      }

      /* Contextual banners */
      .wb-banner {
        padding: 10px 14px;
        border-radius: var(--radius-sm);
        border: 1px solid var(--border-strong);
        background-color: var(--bg-inset);
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
        font-size: 13px;
      }

      .wb-banner--warning {
        background-color: var(--status-warning-surface);
        border-color: var(--status-warning-border);
        color: var(--status-warning);
      }

      .wb-banner--danger {
        background-color: var(--status-danger-surface);
        border-color: var(--status-danger-border);
        color: var(--status-danger);
      }

      .wb-banner--success {
        background-color: var(--accent-surface);
        border-color: var(--accent-border);
        color: var(--accent);
      }

      /* BYOK drawer */
      .wb-byok-box {
        padding: 12px 14px;
        background-color: var(--bg-inset);
        border: 1px solid var(--border-strong);
        border-radius: var(--radius-sm);
        display: grid;
        grid-template-columns: 1fr;
        gap: 10px;
      }

      @media (min-width: 768px) {
        .wb-byok-box {
          grid-template-columns: 160px 1fr auto;
          align-items: end;
        }
      }

      /* Tables & telemetry tiles */
      .wb-score-grid {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 10px;
      }

      @media (min-width: 768px) {
        .wb-score-grid {
          grid-template-columns: repeat(4, 1fr);
        }
      }

      .wb-score-tile {
        background-color: var(--bg-inset);
        border: 1px solid var(--border-subtle);
        border-radius: var(--radius-sm);
        padding: 12px;
      }

      .wb-score-tile__val {
        display: block;
        font-family: var(--font-mono);
        font-size: 24px;
        font-weight: 500;
        font-variant-numeric: tabular-nums;
      }

      .wb-score-tile__val--ok {
        color: var(--accent);
      }

      .wb-score-tile__val--danger {
        color: var(--status-danger);
      }

      .wb-score-tile__val--warn {
        color: var(--status-warning);
      }

      .wb-table-wrap {
        width: 100%;
        overflow-x: auto;
      }

      .wb-table {
        width: 100%;
        border-collapse: collapse;
        font-family: var(--font-mono);
        font-size: 12px;
      }

      .wb-table th,
      .wb-table td {
        padding: 9px 10px;
        text-align: left;
        border-bottom: 1px solid var(--border-subtle);
        vertical-align: top;
      }

      .wb-table th {
        background-color: var(--bg-inset);
        font-size: 10px;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        color: var(--text-muted);
      }

      /* Split defect & clause inspector */
      .wb-split {
        display: grid;
        grid-template-columns: 1fr;
        gap: 14px;
      }

      @media (min-width: 960px) {
        .wb-split {
          grid-template-columns: 5fr 7fr;
        }
      }

      .wb-defect-list {
        display: flex;
        flex-direction: column;
        gap: 8px;
      }

      .wb-defect-item {
        width: 100%;
        text-align: left;
        padding: 10px 12px;
        background-color: var(--bg-inset);
        border: 1px solid var(--border-subtle);
        border-radius: var(--radius-sm);
        cursor: pointer;
        display: flex;
        flex-direction: column;
        gap: 6px;
        transition:
          border-color var(--dur-fast) var(--ease-tech),
          background-color var(--dur-fast) var(--ease-tech);
      }

      .wb-defect-item--selected {
        background-color: var(--bg-console);
        border-color: var(--accent);
      }

      .wb-clause-box {
        background-color: var(--bg-inset);
        border: 1px solid var(--border-subtle);
        border-radius: var(--radius-sm);
        padding: 14px;
        font-family: var(--font-mono);
        font-size: 12px;
        line-height: 1.65;
        white-space: pre-wrap;
        color: var(--text-secondary);
        max-height: 300px;
        overflow-y: auto;
      }

      .wb-clause-mark {
        background-color: var(--status-danger-surface);
        color: var(--text-primary);
        border-bottom: 1px solid var(--status-danger);
        padding: 1px 2px;
      }

      .wb-code-block {
        margin: 0;
        padding: 12px 14px;
        background-color: var(--bg-inset);
        border: 1px solid var(--border-subtle);
        border-radius: var(--radius-sm);
        font-family: var(--font-mono);
        font-size: 12px;
        line-height: 1.55;
        color: var(--text-secondary);
        overflow-x: auto;
      }

      /* Redline cards */
      .wb-redline-list {
        display: flex;
        flex-direction: column;
        gap: 10px;
      }

      .wb-redline-card {
        background-color: var(--bg-inset);
        border: 1px solid var(--border-subtle);
        border-radius: var(--radius-sm);
        padding: 12px 14px;
        display: flex;
        flex-direction: column;
        gap: 8px;
      }

      .wb-redline-del {
        padding: 6px 8px;
        background-color: var(--status-danger-surface);
        border-left: 2px solid var(--status-danger);
        font-family: var(--font-mono);
        font-size: 12px;
        color: var(--text-secondary);
      }

      .wb-redline-add {
        padding: 6px 8px;
        background-color: var(--accent-surface);
        border-left: 2px solid var(--accent);
        font-family: var(--font-mono);
        font-size: 12px;
        color: var(--text-primary);
      }

      /* Decision & Ablation tabs */
      .wb-tab-bar {
        display: flex;
        gap: 6px;
        flex-wrap: wrap;
      }

      .wb-tab-btn {
        padding: 6px 12px;
        border: 1px solid var(--border-strong);
        border-radius: var(--radius-sm);
        background-color: var(--bg-inset);
        font-family: var(--font-mono);
        font-size: 11px;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: var(--text-secondary);
        cursor: pointer;
      }

      .wb-tab-btn[aria-selected='true'] {
        background-color: var(--accent-surface);
        border-color: var(--accent-border);
        color: var(--accent);
      }

      .wb-form-grid {
        display: grid;
        grid-template-columns: 1fr;
        gap: 12px;
      }

      @media (min-width: 640px) {
        .wb-form-grid {
          grid-template-columns: repeat(2, 1fr);
        }
      }

      @media (min-width: 1024px) {
        .wb-form-grid {
          grid-template-columns: repeat(3, 1fr);
        }
      }
      ```
      Create `frontend/src/components/PolicyIntakePanel.tsx`:
      ```tsx
      // frontend/src/components/PolicyIntakePanel.tsx
      import type { ByokProvider } from '../types/api';
      import type { UseByokCredentialsResult } from '../hooks/useByokCredentials';
      import type { UsePolicyWorkspaceResult } from '../hooks/usePolicyWorkspace';

      export interface PolicyIntakePanelProps {
        workspace: UsePolicyWorkspaceResult;
        byok: UseByokCredentialsResult;
        byokOpen: boolean;
        onToggleByok: () => void;
      }

      export function PolicyIntakePanel({
        workspace,
        byok,
        byokOpen,
        onToggleByok,
      }: PolicyIntakePanelProps) {
        const isBusy = workspace.uiState === 'streaming' || workspace.uiState === 'repairing';

        const handleAudit = () => {
          void workspace.runAudit({ byok: byok.hasKey ? byok.credentials : null });
        };

        return (
          <section id="panel-intake" className="wb-panel" aria-label="Policy Intake and Controls">
            <div className="wb-panel__header">
              <h2 className="wb-panel__title">01 · Policy Intake &amp; Controls</h2>
              <div style={{ display: 'flex', alignItems: 'center', gap: 8, flexWrap: 'wrap' }}>
                <button
                  type="button"
                  className="btn-secondary"
                  onClick={onToggleByok}
                  aria-expanded={byokOpen}
                >
                  {byok.hasKey ? `BYOK: ${byok.credentials.provider}` : 'BYOK Credentials'}
                </button>
                <button
                  type="button"
                  className="btn-primary"
                  disabled={isBusy || workspace.policyText.trim().length === 0}
                  onClick={handleAudit}
                >
                  {workspace.uiState === 'streaming' ? 'Auditing...' : 'Audit Policy'}
                </button>
              </div>
            </div>

            <div className="wb-panel__body">
              {workspace.uiState === 'rate_limited' && (
                <div className="wb-banner wb-banner--warning" role="alert">
                  <span>
                    Server LLM quota reached (HTTP 429 · Retry-After:{' '}
                    {workspace.retryAfterSeconds ?? 10}s). Wait or supply a memory-only BYOK key
                    for the 120 RPM bucket.
                  </span>
                  {!byokOpen && (
                    <button type="button" className="btn-secondary" onClick={onToggleByok}>
                      Open BYOK
                    </button>
                  )}
                </div>
              )}

              {workspace.uiState === 'error' && workspace.errorMessage && (
                <div className="wb-banner wb-banner--danger" role="alert">
                  <span>{workspace.errorMessage}</span>
                  <button type="button" className="btn-secondary" onClick={handleAudit}>
                    Retry Audit
                  </button>
                </div>
              )}

              {byokOpen && (
                <div className="wb-byok-box">
                  <div className="wb-field">
                    <label htmlFor="byok-provider" className="wb-label">
                      BYOK Provider
                    </label>
                    <select
                      id="byok-provider"
                      className="wb-select"
                      value={byok.credentials.provider}
                      onChange={(ev) => byok.setProvider(ev.target.value as ByokProvider)}
                    >
                      <option value="gemini">gemini</option>
                      <option value="groq">groq</option>
                    </select>
                  </div>

                  <div className="wb-field">
                    <label htmlFor="byok-api-key" className="wb-label">
                      BYOK API Key (Memory-only · Never stored)
                    </label>
                    <input
                      id="byok-api-key"
                      type="password"
                      autoComplete="off"
                      className="wb-input mono-data"
                      placeholder="Paste ephemeral Gemini or Groq API key"
                      value={byok.credentials.apiKey}
                      onChange={(ev) => byok.setApiKey(ev.target.value)}
                    />
                  </div>

                  <button
                    type="button"
                    className="btn-secondary"
                    disabled={!byok.hasKey}
                    onClick={byok.clear}
                  >
                    Clear Key
                  </button>
                </div>
              )}

              <div className="wb-field">
                <span className="wb-label">Enterprise Presets</span>
                <div className="wb-preset-bar">
                  {workspace.presets.map((preset) => {
                    const active = workspace.selectedPresetKey === preset.preset_key;
                    return (
                      <button
                        key={preset.preset_key}
                        type="button"
                        className={`wb-preset-btn ${active ? 'wb-preset-btn--active' : ''}`}
                        onClick={() => workspace.selectPreset(preset.preset_key)}
                      >
                        {preset.preset_key} ({preset.clause_count})
                      </button>
                    );
                  })}
                </div>
              </div>

              <div className="wb-field">
                <label htmlFor="policy-title" className="wb-label">
                  Policy Title
                </label>
                <input
                  id="policy-title"
                  type="text"
                  className="wb-input"
                  value={workspace.title}
                  onChange={(ev) => workspace.setTitle(ev.target.value)}
                  placeholder="Enter enterprise policy title"
                />
              </div>

              <div className="wb-field">
                <label htmlFor="policy-text" className="wb-label">
                  Plain-English Policy Specification
                </label>
                <textarea
                  id="policy-text"
                  className="wb-textarea"
                  value={workspace.policyText}
                  onChange={(ev) => workspace.setPolicyText(ev.target.value)}
                  placeholder="Paste plain-English governance rules and hard safety invariants..."
                />
              </div>

              <div className="wb-toggles">
                <label className="wb-toggle">
                  <input
                    type="checkbox"
                    checked={workspace.forceFresh}
                    onChange={(ev) => workspace.setForceFresh(ev.target.checked)}
                  />
                  force_fresh (bypass audit cache)
                </label>
                <label className="wb-toggle">
                  <input
                    type="checkbox"
                    checked={workspace.injectFormalizerFault}
                    onChange={(ev) => workspace.setInjectFormalizerFault(ev.target.checked)}
                  />
                  inject_formalizer_fault (test compiler self-heal)
                </label>
                <label className="wb-toggle">
                  <input
                    type="checkbox"
                    checked={workspace.injectPrimaryTimeout}
                    onChange={(ev) => workspace.setInjectPrimaryTimeout(ev.target.checked)}
                  />
                  inject_primary_timeout (test provider failover)
                </label>
              </div>
            </div>
          </section>
        );
      }
      ```
      Create `frontend/src/components/ExecutionTracePanel.tsx`:
      ```tsx
      // frontend/src/components/ExecutionTracePanel.tsx
      import type { RunCheckpoint, RunStreamEvent } from '../types/api';
      import type { UseByokCredentialsResult } from '../hooks/useByokCredentials';
      import type { UsePolicyWorkspaceResult } from '../hooks/usePolicyWorkspace';

      export interface ExecutionTracePanelProps {
        workspace: UsePolicyWorkspaceResult;
        byok: UseByokCredentialsResult;
      }

      function statusPillClass(status: string): string {
        if (status === 'completed' || status === 'certified') return 'status-pill status-pill--success';
        if (status === 'retrying' || status === 'running') return 'status-pill status-pill--warning';
        if (status === 'failed') return 'status-pill status-pill--danger';
        return 'status-pill';
      }

      export function ExecutionTracePanel({ workspace, byok }: ExecutionTracePanelProps) {
        const checkpoints: RunCheckpoint[] = workspace.activeRun?.checkpoints ?? [];
        const events: RunStreamEvent[] = workspace.stream.events;
        const isStreaming =
          workspace.stream.streamStatus === 'streaming' ||
          workspace.uiState === 'streaming' ||
          workspace.uiState === 'repairing';

        const handleFreshRerun = () => {
          void workspace.runAudit({
            forceFreshOverride: true,
            byok: byok.hasKey ? byok.credentials : null,
          });
        };

        return (
          <section id="panel-trace" className="wb-panel" aria-label="Live Multi-Agent Execution Trace">
            <div className="wb-panel__header">
              <h2 className="wb-panel__title">02 · Multi-Agent Execution Trace (SSE)</h2>
              <div style={{ display: 'flex', alignItems: 'center', gap: 10, flexWrap: 'wrap' }}>
                {workspace.activeRun && (
                  <span className="mono-label">
                    {workspace.activeRun.total_latency_ms.toFixed(1)}ms ·{' '}
                    {workspace.activeRun.total_tokens} tok
                  </span>
                )}
                <span
                  className={`status-pill ${
                    isStreaming
                      ? 'status-pill--warning'
                      : workspace.stream.streamStatus === 'completed'
                        ? 'status-pill--success'
                        : workspace.stream.streamStatus === 'failed'
                          ? 'status-pill--danger'
                          : ''
                  }`}
                >
                  <span className={`status-dot ${isStreaming ? 'status-dot--pulse' : ''}`} />
                  {workspace.stream.streamStatus}
                </span>
              </div>
            </div>

            <div className="wb-panel__body">
              {workspace.cacheHit && (
                <div className="wb-banner wb-banner--warning">
                  <span className="mono-data">
                    CACHED REPLAY · original_run_id={workspace.originalRunId ?? 'n/a'} ·
                    original_created_at={workspace.originalCreatedAt ?? 'n/a'}
                  </span>
                  <button type="button" className="btn-secondary" onClick={handleFreshRerun}>
                    Re-run Fresh (Bypass Cache)
                  </button>
                </div>
              )}

              {checkpoints.length === 0 && events.length === 0 ? (
                <div className="mono-data" style={{ color: 'var(--text-muted)' }}>
                  No execution checkpoints yet. Click &ldquo;Audit Policy&rdquo; to stream
                  ClauseExtractor -&gt; Formalizer -&gt; AdversarialVerifier checkpoints live.
                </div>
              ) : (
                <>
                  {checkpoints.length > 0 && (
                    <div className="wb-table-wrap">
                      <table className="wb-table">
                        <thead>
                          <tr>
                            <th>Node</th>
                            <th>Attempt</th>
                            <th>Status</th>
                            <th>Provider / Model</th>
                            <th>Latency</th>
                            <th>Tokens</th>
                            <th>Diagnostics</th>
                          </tr>
                        </thead>
                        <tbody>
                          {checkpoints.map((cp) => (
                            <tr key={cp.id}>
                              <td style={{ color: 'var(--text-primary)' }}>{cp.node_name}</td>
                              <td>#{cp.attempt}</td>
                              <td>
                                <span className={statusPillClass(cp.status)}>{cp.status}</span>
                              </td>
                              <td>
                                {cp.provider ? `${cp.provider} / ${cp.model ?? ''}` : 'z3-local'}
                              </td>
                              <td>{cp.latency_ms.toFixed(1)}ms</td>
                              <td>{cp.prompt_tokens + cp.completion_tokens}</td>
                              <td style={{ color: cp.error_detail ? 'var(--status-warning)' : 'var(--text-muted)' }}>
                                {cp.error_detail ?? '—'}
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  )}

                  {events.length > 0 && (
                    <div>
                      <span className="mono-label">LIVE SSE STREAM LOG ({events.length})</span>
                      <pre className="wb-code-block" style={{ marginTop: 6, maxHeight: 170 }}>
                        {events
                          .map(
                            (ev) =>
                              `[seq=${ev.seq}] ${ev.event_type} ${JSON.stringify(ev.payload)}`,
                          )
                          .join('\n')}
                      </pre>
                    </div>
                  )}
                </>
              )}
            </div>
          </section>
        );
      }
      ```
- [ ] **Step 4: Run to confirm it passes**
      Run: `npm --prefix frontend run test -- --run src/components/__tests__/IntakeAndTrace.test.tsx`
      Expected: passed
- [ ] **Step 5: Commit (orchestrator-performed — executor skips this)**
      The orchestrator re-runs the gate, scope-checks the worktree against `Files:`, reviews the diff, and commits exactly those declared paths with the message below. Executors never touch git write commands. This message is the single authored source for `manifest.json`'s `commit` field — the two must match byte-for-byte.
      Message: `feat(frontend-ui): add workbench stylesheet, policy intake BYOK panel and live SSE trace`


---

### Task 4: Build Verification Scorecard, Verbatim Clause Inspector and Autonomous Mediation panels

Visual source: docs/design/frontend-reference.md. Build to it exactly; do not restyle.

**Files:**
- Create: `frontend/src/components/VerificationInspector.tsx`
- Create: `frontend/src/components/MediationPanel.tsx`
- Test: `frontend/src/components/__tests__/VerificationAndMediation.test.tsx`

**Depends on:** Task 3, frontend-data:3, frontend-data:5
**Effort:** high
**Provides:** `VerificationInspectorProps`, `VerificationInspector`, `MediationPanelProps`, `MediationPanel`
**Requires:** `frontend/src/styles/workbench.css`, `TextSegment`, `ScorecardDelta`, `buildHighlightedSegments(rawText: string, clauses: AtomicClause[], activeClauseIds: string[]): TextSegment[]`, `summarizeScorecardDelta(before: VerificationReport, after: VerificationReport): ScorecardDelta`, `VerificationReport`, `ContradictionDefect`, `CoverageGapDefect`, `ShadowedRuleDefect`, `InvariantBreachDefect`, `ClauseRedlineDiff`, `FormalProofCertificate`, `PolicyVersionDetail`, `UseByokCredentialsResult`, `UsePolicyWorkspaceResult`

- [ ] **Step 1: Write the failing test**
      ```tsx
      // frontend/src/components/__tests__/VerificationAndMediation.test.tsx
      import { afterEach, describe, expect, it, vi } from 'vitest';
      import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
      import { VerificationInspector } from '../VerificationInspector';
      import { MediationPanel } from '../MediationPanel';
      import type {
        FormalProofCertificate,
        PolicyVersionDetail,
        VerificationReport,
      } from '../../types/api';
      import type { UseByokCredentialsResult } from '../../hooks/useByokCredentials';
      import type { UsePolicyWorkspaceResult } from '../../hooks/usePolicyWorkspace';

      const UNSAFE_REPORT: VerificationReport = {
        status: 'UNSAFE',
        is_certified_safe: false,
        contradictions: [
          {
            defect_id: 'CONTRA-1',
            rule_ids: ['R1', 'R2'],
            outcomes: ['AUTO_APPROVE', 'HARD_REJECT'],
            priority: 50,
            unsat_core_rule_ids: ['R1', 'R2'],
            unsat_core_clause_ids: ['C1', 'C2'],
            counterexample: { gross_margin_pct: 58.5, arr_usd: 250000 },
            summary: 'R1 and R2 collide at tier 50',
          },
        ],
        coverage_gaps: [
          {
            defect_id: 'GAP-1',
            counterexample: { gross_margin_pct: 61, arr_usd: 10000 },
            summary: 'No rule matches mid-tier margin',
          },
        ],
        shadowed_rules: [],
        invariant_breaches: [],
        total_defects: 2,
        solver_version: '4.13.4',
        solver_latency_ms: 4.1,
      };

      const CERTIFIED_REPORT: VerificationReport = {
        ...UNSAFE_REPORT,
        status: 'CERTIFIED_SAFE',
        is_certified_safe: true,
        contradictions: [],
        coverage_gaps: [],
        total_defects: 0,
      };

      const RAW_POLICY = 'Clause 1 approves high ARR. Clause 2 rejects margin under 60.';

      const UNSAFE_VERSION: PolicyVersionDetail = {
        id: 'ver_1',
        policy_id: 'pol_1',
        version_num: 1,
        status: 'UNSAFE',
        raw_text: RAW_POLICY,
        clauses: [
          { clause_id: 'C1', text: 'Clause 1 approves high ARR.', start_char: 0, end_char: 27, category: 'rule' },
          { clause_id: 'C2', text: 'Clause 2 rejects margin under 60.', start_char: 28, end_char: 61, category: 'invariant' },
        ],
        ir: {
          policy_name: 'Deal Desk',
          outcomes: ['AUTO_APPROVE', 'HARD_REJECT'],
          fields: [],
          clauses: [],
          rules: [],
          invariants: [],
        },
        verification: UNSAFE_REPORT,
        redline_diffs: [],
        certificate: null,
        created_at: '2026-12-22T18:00:00+00:00',
      };

      const CERT: FormalProofCertificate = {
        certificate_id: 'cert_1',
        policy_id: 'pol_1',
        policy_version_id: 'ver_2',
        certified_at: '2026-12-22T18:05:00+00:00',
        ir_sha256: 'a'.repeat(64),
        solver_version: '4.13.4',
        before_summary: { total_defects: 2 },
        after_summary: { total_defects: 0 },
        z3_proof_summary: '0 defects across all 4 proof classes',
        redline_diffs: [],
      };

      const CERTIFIED_VERSION: PolicyVersionDetail = {
        ...UNSAFE_VERSION,
        id: 'ver_2',
        version_num: 2,
        status: 'CERTIFIED_SAFE',
        verification: CERTIFIED_REPORT,
        redline_diffs: [
          {
            clause_id: 'C2',
            action: 'modify',
            original_text: 'Clause 2 rejects margin under 60.',
            proposed_text: 'Priority 100: margin under 60 always rejects.',
            rationale: 'Elevates hard margin floor above tier 50',
            resolved_defect_ids: ['CONTRA-1'],
          },
        ],
        certificate: CERT,
      };

      function makeByok(): UseByokCredentialsResult {
        return {
          credentials: { apiKey: '', provider: 'gemini' },
          hasKey: false,
          setApiKey: vi.fn(),
          setProvider: vi.fn(),
          clear: vi.fn(),
        };
      }

      function makeWorkspace(overrides: Partial<UsePolicyWorkspaceResult> = {}): UsePolicyWorkspaceResult {
        return {
          uiState: 'unsafe_audited',
          presets: [],
          selectedPresetKey: 'deal-desk',
          title: 'Deal Desk',
          policyText: RAW_POLICY,
          forceFresh: false,
          injectFormalizerFault: false,
          injectPrimaryTimeout: false,
          activePolicyId: 'pol_1',
          activeRunId: 'run_1',
          activeRun: null,
          auditVersion: UNSAFE_VERSION,
          activeVersion: UNSAFE_VERSION,
          stream: {
            events: [],
            streamStatus: 'completed',
            cacheHit: false,
            originalRunId: null,
            originalCreatedAt: null,
            terminalError: null,
          },
          cacheHit: false,
          originalRunId: null,
          originalCreatedAt: null,
          errorMessage: null,
          retryAfterSeconds: null,
          selectPreset: vi.fn(),
          setTitle: vi.fn(),
          setPolicyText: vi.fn(),
          setForceFresh: vi.fn(),
          setInjectFormalizerFault: vi.fn(),
          setInjectPrimaryTimeout: vi.fn(),
          runAudit: vi.fn().mockResolvedValue(undefined),
          runRepair: vi.fn().mockResolvedValue(undefined),
          fetchCertificate: vi.fn().mockResolvedValue(CERT),
          ...overrides,
        };
      }

      describe('VerificationInspector and MediationPanel', () => {
        afterEach(() => {
          cleanup();
        });

        it('highlights verbatim source clauses and sends selected counterexample to Decision API', () => {
          const onSend = vi.fn();
          render(
            <VerificationInspector
              activeVersion={UNSAFE_VERSION}
              onSendCounterexample={onSend}
            />,
          );

          expect(screen.getByText('CONTRA-1')).toBeTruthy();
          expect(screen.getByText('Clause 1 approves high ARR.')).toBeTruthy();
          fireEvent.click(screen.getByRole('button', { name: /Send to Decision API/i }));
          expect(onSend).toHaveBeenCalledWith({ gross_margin_pct: 58.5, arr_usd: 250000 });
        });

        it('enables Auto-Repair when UNSAFE and downloads FormalProofCertificate when CERTIFIED_SAFE', async () => {
          const unsafeWs = makeWorkspace();
          const byok = makeByok();
          const { rerender } = render(<MediationPanel workspace={unsafeWs} byok={byok} />);

          const repairBtn = screen.getByRole('button', { name: /Auto-Repair & Prove/i });
          expect((repairBtn as HTMLButtonElement).disabled).toBe(false);
          fireEvent.click(repairBtn);
          expect(unsafeWs.runRepair).toHaveBeenCalledTimes(1);

          const certifiedWs = makeWorkspace({
            uiState: 'certified_safe',
            auditVersion: UNSAFE_VERSION,
            activeVersion: CERTIFIED_VERSION,
          });
          rerender(<MediationPanel workspace={certifiedWs} byok={byok} />);

          expect(screen.getByText(/Priority 100: margin under 60 always rejects./)).toBeTruthy();
          const downloadBtn = screen.getByRole('button', {
            name: /Download Proof Certificate \(\.json\)/i,
          });
          expect((downloadBtn as HTMLButtonElement).disabled).toBe(false);
          fireEvent.click(downloadBtn);
          await waitFor(() => expect(certifiedWs.fetchCertificate).toHaveBeenCalledTimes(1));
        });
      });
      ```
- [ ] **Step 2: Run to confirm it fails**
      Run: `npm --prefix frontend run test -- --run src/components/__tests__/VerificationAndMediation.test.tsx`
      Expected: FAIL — cannot resolve `../VerificationInspector`
- [ ] **Step 3: Minimal implementation**
      Create `frontend/src/components/VerificationInspector.tsx`:
      ```tsx
      // frontend/src/components/VerificationInspector.tsx
      import { useEffect, useMemo, useState } from 'react';
      import { buildHighlightedSegments, type TextSegment } from '../lib/clauseHighlight';
      import type {
        ContradictionDefect,
        CoverageGapDefect,
        InvariantBreachDefect,
        PolicyVersionDetail,
        ShadowedRuleDefect,
      } from '../types/api';

      export interface VerificationInspectorProps {
        activeVersion: PolicyVersionDetail | null;
        onSendCounterexample: (counterexample: Record<string, unknown>) => void;
      }

      interface NormalizedDefect {
        id: string;
        category: 'CONTRADICTION' | 'COVERAGE GAP' | 'SHADOWED RULE' | 'INVARIANT BREACH';
        pillClass: string;
        summary: string;
        clauseIds: string[];
        meta: string;
        counterexample: Record<string, unknown> | null;
      }

      function normalizeDefects(version: PolicyVersionDetail): NormalizedDefect[] {
        const report = version.verification;
        const out: NormalizedDefect[] = [];

        report.contradictions.forEach((d: ContradictionDefect) => {
          out.push({
            id: d.defect_id,
            category: 'CONTRADICTION',
            pillClass: 'status-pill status-pill--danger',
            summary: d.summary,
            clauseIds: d.unsat_core_clause_ids,
            meta: `Tier ${d.priority} · Rules: ${d.unsat_core_rule_ids.join(', ')} · Outcomes: ${d.outcomes.join(' vs ')}`,
            counterexample: d.counterexample,
          });
        });

        report.invariant_breaches.forEach((d: InvariantBreachDefect) => {
          out.push({
            id: d.defect_id,
            category: 'INVARIANT BREACH',
            pillClass: 'status-pill status-pill--danger',
            summary: d.summary,
            clauseIds: [d.clause_id],
            meta: `${d.invariant_id} (${d.invariant_name}) · Rule ${d.rule_id} -> ${d.outcome}`,
            counterexample: d.counterexample,
          });
        });

        report.coverage_gaps.forEach((d: CoverageGapDefect) => {
          out.push({
            id: d.defect_id,
            category: 'COVERAGE GAP',
            pillClass: 'status-pill status-pill--warning',
            summary: d.summary,
            clauseIds: [],
            meta: 'Uncovered domain witness',
            counterexample: d.counterexample,
          });
        });

        report.shadowed_rules.forEach((d: ShadowedRuleDefect) => {
          out.push({
            id: d.defect_id,
            category: 'SHADOWED RULE',
            pillClass: 'status-pill status-pill--warning',
            summary: d.summary,
            clauseIds: [d.clause_id],
            meta: `Rule ${d.rule_id} · ${d.reason}${
              d.masked_by_rule_ids.length > 0
                ? ` · Masked by: ${d.masked_by_rule_ids.join(', ')}`
                : ''
            }`,
            counterexample: null,
          });
        });

        return out;
      }

      export function VerificationInspector({
        activeVersion,
        onSendCounterexample,
      }: VerificationInspectorProps) {
        const defects = useMemo(
          () => (activeVersion ? normalizeDefects(activeVersion) : []),
          [activeVersion],
        );
        const [selectedDefectId, setSelectedDefectId] = useState<string | null>(null);

        useEffect(() => {
          setSelectedDefectId(defects[0]?.id ?? null);
        }, [activeVersion?.id, defects]);

        const selectedDefect =
          defects.find((d) => d.id === selectedDefectId) ?? defects[0] ?? null;

        const segments: TextSegment[] = useMemo(() => {
          if (!activeVersion) return [];
          return buildHighlightedSegments(
            activeVersion.raw_text,
            activeVersion.clauses,
            selectedDefect?.clauseIds ?? [],
          );
        }, [activeVersion, selectedDefect]);

        if (!activeVersion) {
          return (
            <section id="panel-verification" className="wb-panel" aria-label="Verification Scorecard">
              <div className="wb-panel__header">
                <h2 className="wb-panel__title">03 · Verification Scorecard &amp; Clause Evidence</h2>
                <span className="status-pill">AWAITING AUDIT</span>
              </div>
              <div className="wb-panel__body">
                <div className="mono-data" style={{ color: 'var(--text-muted)' }}>
                  Run an audit to execute all four Z3 SMT proofs and inspect verbatim clause evidence.
                </div>
              </div>
            </section>
          );
        }

        const report = activeVersion.verification;

        return (
          <section id="panel-verification" className="wb-panel" aria-label="Verification Scorecard">
            <div className="wb-panel__header">
              <h2 className="wb-panel__title">
                03 · Verification Scorecard &amp; Clause Evidence (v{activeVersion.version_num})
              </h2>
              <div style={{ display: 'flex', alignItems: 'center', gap: 10, flexWrap: 'wrap' }}>
                <span className="mono-label">
                  Z3 {report.solver_version} · {report.solver_latency_ms.toFixed(1)}ms
                </span>
                <span
                  className={`status-pill ${
                    report.is_certified_safe ? 'status-pill--success' : 'status-pill--danger'
                  }`}
                >
                  <span className="status-dot" />
                  {report.status}
                </span>
              </div>
            </div>

            <div className="wb-panel__body">
              <div className="wb-score-grid">
                <div className="wb-score-tile">
                  <span className="mono-label">Contradictions</span>
                  <span
                    className={`wb-score-tile__val ${
                      report.contradictions.length === 0
                        ? 'wb-score-tile__val--ok'
                        : 'wb-score-tile__val--danger'
                    }`}
                  >
                    {report.contradictions.length}
                  </span>
                </div>
                <div className="wb-score-tile">
                  <span className="mono-label">Coverage Gaps</span>
                  <span
                    className={`wb-score-tile__val ${
                      report.coverage_gaps.length === 0
                        ? 'wb-score-tile__val--ok'
                        : 'wb-score-tile__val--warn'
                    }`}
                  >
                    {report.coverage_gaps.length}
                  </span>
                </div>
                <div className="wb-score-tile">
                  <span className="mono-label">Shadowed Rules</span>
                  <span
                    className={`wb-score-tile__val ${
                      report.shadowed_rules.length === 0
                        ? 'wb-score-tile__val--ok'
                        : 'wb-score-tile__val--warn'
                    }`}
                  >
                    {report.shadowed_rules.length}
                  </span>
                </div>
                <div className="wb-score-tile">
                  <span className="mono-label">Invariant Breaches</span>
                  <span
                    className={`wb-score-tile__val ${
                      report.invariant_breaches.length === 0
                        ? 'wb-score-tile__val--ok'
                        : 'wb-score-tile__val--danger'
                    }`}
                  >
                    {report.invariant_breaches.length}
                  </span>
                </div>
              </div>

              <div className="wb-split">
                <div className="wb-defect-list">
                  <span className="mono-label">FORMAL FINDINGS ({defects.length})</span>
                  {defects.length === 0 ? (
                    <div className="wb-banner wb-banner--success">
                      <span>Zero defects proven across all 4 formal proof classes.</span>
                    </div>
                  ) : (
                    defects.map((defect) => (
                      <button
                        key={defect.id}
                        type="button"
                        className={`wb-defect-item ${
                          selectedDefect?.id === defect.id ? 'wb-defect-item--selected' : ''
                        }`}
                        onClick={() => setSelectedDefectId(defect.id)}
                      >
                        <div
                          style={{
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'space-between',
                            gap: 8,
                            width: '100%',
                          }}
                        >
                          <strong className="mono-data" style={{ color: 'var(--text-primary)' }}>
                            {defect.id}
                          </strong>
                          <span className={defect.pillClass}>{defect.category}</span>
                        </div>
                        <span style={{ fontSize: 13, color: 'var(--text-secondary)' }}>
                          {defect.summary}
                        </span>
                        <span className="mono-label">{defect.meta}</span>
                      </button>
                    ))
                  )}
                </div>

                <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
                  <div>
                    <span className="mono-label">
                      VERBATIM SOURCE CLAUSES{' '}
                      {selectedDefect && selectedDefect.clauseIds.length > 0
                        ? `· HIGHLIGHTING ${selectedDefect.clauseIds.join(', ')}`
                        : ''}
                    </span>
                    <div className="wb-clause-box" style={{ marginTop: 6 }}>
                      {segments.map((seg, idx) =>
                        seg.highlighted ? (
                          <mark
                            key={`${seg.clauseId ?? 'hl'}-${idx}`}
                            className="wb-clause-mark"
                            data-clause-id={seg.clauseId ?? undefined}
                          >
                            {seg.text}
                          </mark>
                        ) : (
                          <span key={`txt-${idx}`}>{seg.text}</span>
                        ),
                      )}
                    </div>
                  </div>

                  {selectedDefect?.counterexample && (
                    <div>
                      <div
                        style={{
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'space-between',
                          gap: 8,
                          marginBottom: 6,
                        }}
                      >
                        <span className="mono-label">Z3 COUNTEREXAMPLE PAYLOAD</span>
                        <button
                          type="button"
                          className="btn-primary"
                          onClick={() => {
                            if (selectedDefect.counterexample) {
                              onSendCounterexample(selectedDefect.counterexample);
                            }
                          }}
                        >
                          Send to Decision API
                        </button>
                      </div>
                      <pre className="wb-code-block">
                        {JSON.stringify(selectedDefect.counterexample, null, 2)}
                      </pre>
                    </div>
                  )}
                </div>
              </div>
            </div>
          </section>
        );
      }
      ```
      Create `frontend/src/components/MediationPanel.tsx`:
      ```tsx
      // frontend/src/components/MediationPanel.tsx
      import { useState } from 'react';
      import { summarizeScorecardDelta, type ScorecardDelta } from '../lib/clauseHighlight';
      import type { ClauseRedlineDiff, FormalProofCertificate } from '../types/api';
      import type { UseByokCredentialsResult } from '../hooks/useByokCredentials';
      import type { UsePolicyWorkspaceResult } from '../hooks/usePolicyWorkspace';

      export interface MediationPanelProps {
        workspace: UsePolicyWorkspaceResult;
        byok: UseByokCredentialsResult;
      }

      function actionBadgeClass(action: ClauseRedlineDiff['action']): string {
        if (action === 'add') return 'status-pill status-pill--success';
        if (action === 'prune') return 'status-pill status-pill--danger';
        return 'status-pill status-pill--warning';
      }

      function triggerJsonDownload(cert: FormalProofCertificate): void {
        const blob = new Blob([JSON.stringify(cert, null, 2)], { type: 'application/json' });
        if (typeof URL.createObjectURL !== 'function') {
          return;
        }
        const url = URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = `axiomforge-certificate-${cert.policy_version_id}.json`;
        document.body.appendChild(link);
        link.click();
        link.remove();
        URL.revokeObjectURL(url);
      }

      export function MediationPanel({ workspace, byok }: MediationPanelProps) {
        const [downloadError, setDownloadError] = useState<string | null>(null);
        const [downloading, setDownloading] = useState<boolean>(false);

        const activeVersion = workspace.activeVersion;
        const auditVersion = workspace.auditVersion;
        const canRepair =
          activeVersion !== null &&
          activeVersion.status === 'UNSAFE' &&
          workspace.uiState !== 'repairing' &&
          workspace.uiState !== 'streaming';
        const canDownload =
          activeVersion !== null && activeVersion.status === 'CERTIFIED_SAFE';

        const delta: ScorecardDelta | null =
          auditVersion && activeVersion
            ? summarizeScorecardDelta(auditVersion.verification, activeVersion.verification)
            : null;

        const redlines: ClauseRedlineDiff[] = activeVersion?.redline_diffs ?? [];

        const handleRepair = () => {
          void workspace.runRepair(byok.hasKey ? byok.credentials : null);
        };

        const handleDownloadCertificate = async () => {
          setDownloadError(null);
          setDownloading(true);
          try {
            const cert = await workspace.fetchCertificate();
            if (cert) {
              triggerJsonDownload(cert);
            }
          } catch (err: unknown) {
            setDownloadError(
              err instanceof Error ? err.message : 'Failed to download proof certificate',
            );
          } finally {
            setDownloading(false);
          }
        };

        return (
          <section
            id="panel-mediation"
            className="wb-panel"
            aria-label="Autonomous Mediation, Redline Diff and Formal Certificate"
          >
            <div className="wb-panel__header">
              <h2 className="wb-panel__title">
                04 · Autonomous Mediation, Redline Diff &amp; Formal Certificate
              </h2>
              <div style={{ display: 'flex', alignItems: 'center', gap: 8, flexWrap: 'wrap' }}>
                <button
                  type="button"
                  className="btn-primary"
                  disabled={!canRepair}
                  onClick={handleRepair}
                >
                  {workspace.uiState === 'repairing' ? 'Repairing...' : 'Auto-Repair & Prove'}
                </button>
                <button
                  type="button"
                  className="btn-secondary"
                  disabled={!canDownload || downloading}
                  onClick={() => void handleDownloadCertificate()}
                >
                  {downloading ? 'Fetching JSON...' : 'Download Proof Certificate (.json)'}
                </button>
              </div>
            </div>

            <div className="wb-panel__body">
              {downloadError && (
                <div className="wb-banner wb-banner--danger" role="alert">
                  <span>{downloadError}</span>
                </div>
              )}

              {delta && (
                <div className="wb-score-grid">
                  <div className="wb-score-tile">
                    <span className="mono-label">Defects (Before -&gt; After)</span>
                    <span
                      className={`wb-score-tile__val ${
                        delta.afterTotal === 0
                          ? 'wb-score-tile__val--ok'
                          : 'wb-score-tile__val--danger'
                      }`}
                    >
                      {delta.beforeTotal} -&gt; {delta.afterTotal}
                    </span>
                  </div>
                  <div className="wb-score-tile">
                    <span className="mono-label">Resolved Conflicts / Breaches</span>
                    <span className="wb-score-tile__val wb-score-tile__val--ok">
                      {delta.resolvedContradictions} / {delta.resolvedInvariantBreaches}
                    </span>
                  </div>
                  <div className="wb-score-tile">
                    <span className="mono-label">Resolved Gaps / Dead</span>
                    <span className="wb-score-tile__val wb-score-tile__val--ok">
                      {delta.resolvedCoverageGaps + delta.resolvedShadowedRules}
                    </span>
                  </div>
                  <div className="wb-score-tile">
                    <span className="mono-label">Certification</span>
                    <span
                      className={`wb-score-tile__val ${
                        delta.certifiedSafe
                          ? 'wb-score-tile__val--ok'
                          : 'wb-score-tile__val--warn'
                      }`}
                    >
                      {delta.certifiedSafe ? 'SAFE' : 'UNSAFE'}
                    </span>
                  </div>
                </div>
              )}

              {redlines.length === 0 ? (
                <div className="mono-data" style={{ color: 'var(--text-muted)' }}>
                  {activeVersion?.status === 'CERTIFIED_SAFE'
                    ? 'Policy certified safe with zero clause edits required.'
                    : 'Trigger "Auto-Repair & Prove" on an UNSAFE policy to generate Z3-verified clause redlines.'}
                </div>
              ) : (
                <div className="wb-redline-list">
                  <span className="mono-label">CLAUSE REDLINE DIFFS ({redlines.length})</span>
                  {redlines.map((diff, idx) => (
                    <article key={`${diff.clause_id}-${idx}`} className="wb-redline-card">
                      <div
                        style={{
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'space-between',
                          gap: 8,
                          flexWrap: 'wrap',
                        }}
                      >
                        <strong className="mono-data">{diff.clause_id}</strong>
                        <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap' }}>
                          <span className={actionBadgeClass(diff.action)}>{diff.action}</span>
                          {diff.resolved_defect_ids.map((id) => (
                            <span key={id} className="status-pill">
                              {id}
                            </span>
                          ))}
                        </div>
                      </div>
                      {diff.original_text && (
                        <div className="wb-redline-del">- {diff.original_text}</div>
                      )}
                      {diff.proposed_text && (
                        <div className="wb-redline-add">+ {diff.proposed_text}</div>
                      )}
                      <div style={{ fontSize: 13, color: 'var(--text-secondary)' }}>
                        {diff.rationale}
                      </div>
                    </article>
                  ))}
                </div>
              )}
            </div>
          </section>
        );
      }
      ```
- [ ] **Step 4: Run to confirm it passes**
      Run: `npm --prefix frontend run test -- --run src/components/__tests__/VerificationAndMediation.test.tsx`
      Expected: passed
- [ ] **Step 5: Commit (orchestrator-performed — executor skips this)**
      The orchestrator re-runs the gate, scope-checks the worktree against `Files:`, reviews the diff, and commits exactly those declared paths with the message below. Executors never touch git write commands. This message is the single authored source for `manifest.json`'s `commit` field — the two must match byte-for-byte.
      Message: `feat(frontend-ui): add VerificationInspector and MediationPanel components`

---

### Task 5: Build Decision Playground, Parallel Ablation Bench, Workbench Shell (`/app`) and SPA Router

Visual source: docs/design/frontend-reference.md. Build to it exactly; do not restyle.

**Files:**
- Create: `frontend/src/components/DecisionAndAblationPanel.tsx`
- Create: `frontend/src/components/WorkbenchPage.tsx`
- Create: `frontend/src/App.tsx`
- Create: `frontend/src/main.tsx`
- Test: `frontend/src/__tests__/AppRoutes.test.tsx`

**Depends on:** Task 2, Task 3, Task 4, frontend-data:3, frontend-data:4, frontend-data:5
**Effort:** xhigh
**Model tier:** top
**Provides:** `DecisionAndAblationPanelProps`, `DecisionAndAblationPanel`, `WorkbenchPageProps`, `WorkbenchPage`, `App`
**Requires:** `frontend/index.html`, `frontend/src/styles/tokens.css`, `frontend/src/styles/workbench.css`, `LandingPage`, `PolicyIntakePanel`, `ExecutionTracePanel`, `VerificationInspector`, `MediationPanel`, `ApiClient`, `createApiClient(baseUrl?: string): ApiClient`, `UseByokCredentialsResult`, `useByokCredentials(): UseByokCredentialsResult`, `usePolicyWorkspace(client: ApiClient): UsePolicyWorkspaceResult`, `UseDecisionPlaygroundResult`, `useDecisionPlayground(client: ApiClient, policyId: string | null, activeVersion: PolicyVersionDetail | null): UseDecisionPlaygroundResult`, `UseAblationBenchResult`, `useAblationBench(client: ApiClient, policyId: string | null, activeVersion: PolicyVersionDetail | null): UseAblationBenchResult`, `DomainField`, `DecisionResult`, `AblationCaseResult`, `AblationResponse`, `PolicyPreset`, `PolicyVersionDetail`, `RunDetail`

- [ ] **Step 1: Write the failing test**
      ```tsx
      // frontend/src/__tests__/AppRoutes.test.tsx
      import { afterEach, describe, expect, it, vi } from 'vitest';
      import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
      import { App } from '../App';
      import type { ApiClient } from '../lib/apiClient';
      import type {
        AblationResponse,
        DecisionResult,
        PolicyPreset,
        PolicyVersionDetail,
        RunDetail,
      } from '../types/api';

      class InstantEventSource {
        readonly url: string;
        private listeners = new Map<string, Array<(ev: MessageEvent<string>) => void>>();
        onerror: ((ev: Event) => void) | null = null;

        constructor(url: string) {
          this.url = url;
          queueMicrotask(() => {
            const ev = new MessageEvent<string>('run_completed', {
              data: JSON.stringify({
                run_id: 'run_10',
                cache_hit: false,
                original_run_id: null,
                original_created_at: null,
              }),
              lastEventId: '1',
            });
            for (const cb of this.listeners.get('run_completed') ?? []) {
              cb(ev);
            }
          });
        }

        addEventListener(type: string, cb: (ev: MessageEvent<string>) => void): void {
          const list = this.listeners.get(type) ?? [];
          list.push(cb);
          this.listeners.set(type, list);
        }

        close(): void {}
      }

      const PRESETS: PolicyPreset[] = [
        {
          preset_key: 'deal-desk',
          title: 'Enterprise SaaS Deal-Desk',
          domain_summary: 'Gross margin governance',
          clause_count: 18,
          policy_text: 'Margin below 60 rejects.',
          adversarial_cases: [],
        },
        {
          preset_key: 'credit-underwriting',
          title: 'Commercial Credit Underwriting',
          domain_summary: 'Sanctions and FICO checks',
          clause_count: 15,
          policy_text: 'Sanctioned jurisdictions decline.',
          adversarial_cases: [],
        },
      ];

      const VERSION: PolicyVersionDetail = {
        id: 'ver_10',
        policy_id: 'pol_10',
        version_num: 1,
        status: 'CERTIFIED_SAFE',
        raw_text: 'Margin below 60 rejects.',
        clauses: [{ clause_id: 'C1', text: 'Margin below 60 rejects.', start_char: 0, end_char: 24, category: 'rule' }],
        ir: {
          policy_name: 'Deal Desk',
          outcomes: ['HARD_REJECT', 'AUTO_APPROVE'],
          fields: [
            { name: 'gross_margin_pct', field_type: 'real', description: 'Gross margin %', min_value: 0, max_value: 100, enum_values: null },
            { name: 'vp_approved', field_type: 'bool', description: 'VP signoff', min_value: null, max_value: null, enum_values: null },
          ],
          clauses: [{ clause_id: 'C1', text: 'Margin below 60 rejects.', start_char: 0, end_char: 24, category: 'rule' }],
          rules: [],
          invariants: [],
        },
        verification: {
          status: 'CERTIFIED_SAFE',
          is_certified_safe: true,
          contradictions: [],
          coverage_gaps: [],
          shadowed_rules: [],
          invariant_breaches: [],
          total_defects: 0,
          solver_version: '4.13.4',
          solver_latency_ms: 2.0,
        },
        redline_diffs: [],
        certificate: null,
        created_at: '2026-12-22T18:00:00+00:00',
      };

      const RUN_DETAIL: RunDetail = {
        id: 'run_10',
        policy_id: 'pol_10',
        policy_version_id: 'ver_10',
        mode: 'audit',
        status: 'completed',
        cache_hit: false,
        original_run_id: null,
        original_created_at: null,
        total_latency_ms: 310,
        total_tokens: 450,
        error_detail: null,
        started_at: '2026-12-22T18:00:00+00:00',
        finished_at: '2026-12-22T18:00:01+00:00',
        checkpoints: [],
        policy_version: VERSION,
      };

      const DECISION: DecisionResult = {
        decision: 'HARD_REJECT',
        status: 'DECIDED',
        winning_rule_id: 'R1',
        matched_rule_ids: ['R1'],
        source_clause_ids: ['C1'],
        source_clauses: VERSION.clauses,
        invariants_verified: ['INV1'],
        z3_verified: true,
        proof_hash: 'e'.repeat(64),
        latency_ms: 1.9,
      };

      const ABLATION: AblationResponse = {
        policy_id: 'pol_10',
        policy_version_id: 'ver_10',
        results: [
          {
            label: 'Margin 59.99',
            payload: { gross_margin_pct: 59.99, vp_approved: false },
            raw_llm: {
              decision: 'AUTO_APPROVE',
              reasoning: 'Close to 60',
              latency_ms: 610,
              provider: 'gemini',
              model: 'gemini-2.5-flash',
              error: null,
            },
            z3_engine: DECISION,
            agrees: false,
            speedup_ratio: 321.05,
          },
        ],
        summary: {
          total_cases: 1,
          agreement_count: 0,
          raw_llm_errors: 0,
          avg_raw_latency_ms: 610,
          avg_z3_latency_ms: 1.9,
          avg_speedup_ratio: 321.05,
        },
      };

      function makeMockClient(): ApiClient {
        return {
          baseUrl: 'https://axiomforge.example',
          getHealth: vi.fn(),
          listPresets: vi.fn().mockResolvedValue(PRESETS),
          startAudit: vi.fn().mockResolvedValue({
            run_id: 'run_10',
            policy_id: 'pol_10',
            status: 'completed',
            cache_hit: false,
            original_run_id: null,
            original_created_at: null,
          }),
          startRepair: vi.fn(),
          getRun: vi.fn().mockResolvedValue(RUN_DETAIL),
          getPolicyVersion: vi.fn().mockResolvedValue(VERSION),
          getCertificate: vi.fn(),
          decide: vi.fn().mockResolvedValue(DECISION),
          ablate: vi.fn().mockResolvedValue(ABLATION),
        };
      }

      describe('App SPA routes (/ and /app) and full workbench wiring', () => {
        afterEach(() => {
          cleanup();
          vi.unstubAllGlobals();
          window.history.replaceState({}, '', '/');
        });

        it('navigates from / preset link to /app?preset=credit-underwriting, runs audit, /decide and /ablate', async () => {
          vi.stubGlobal('EventSource', InstantEventSource as unknown as typeof EventSource);
          const client = makeMockClient();
          window.history.replaceState({}, '', '/');

          render(<App client={client} />);
          expect(screen.getByRole('heading', { level: 1 }).textContent).toBe(
            'Enterprise policies that prove themselves safe.',
          );

          await waitFor(() =>
            expect(
              screen.getByRole('link', { name: /Commercial Credit Underwriting/i }),
            ).toBeTruthy(),
          );
          fireEvent.click(screen.getByRole('link', { name: /Commercial Credit Underwriting/i }));

          await waitFor(() => expect(window.location.pathname).toBe('/app'));
          await waitFor(() =>
            expect((screen.getByLabelText(/Policy Title/i) as HTMLInputElement).value).toBe(
              'Commercial Credit Underwriting',
            ),
          );

          fireEvent.click(screen.getByRole('button', { name: /^Audit Policy$/i }));
          await waitFor(() => expect(screen.getByLabelText(/gross_margin_pct/i)).toBeTruthy());

          fireEvent.click(screen.getByRole('button', { name: /Evaluate \(\/decide\)/i }));
          await waitFor(() => expect(screen.getByText(/HARD_REJECT/)).toBeTruthy());

          fireEvent.click(screen.getByRole('tab', { name: /Raw-LLM vs\. Z3 Ablation/i }));
          fireEvent.click(
            screen.getByRole('button', { name: /Run Raw-LLM vs\. Z3 Ablation/i }),
          );
          await waitFor(() => expect(screen.getAllByText(/321\.05x/)).toHaveLength(2));
        });
      });
      ```
- [ ] **Step 2: Run to confirm it fails**
      Run: `npm --prefix frontend run test -- --run src/__tests__/AppRoutes.test.tsx`
      Expected: FAIL — cannot resolve `../App`
- [ ] **Step 3: Minimal implementation**
      Create `frontend/src/components/DecisionAndAblationPanel.tsx`:
      ```tsx
      // frontend/src/components/DecisionAndAblationPanel.tsx
      import { useState } from 'react';
      import type {
        AblationCaseResult,
        DomainField,
        PolicyVersionDetail,
      } from '../types/api';
      import type { UseAblationBenchResult } from '../hooks/useAblationBench';
      import type { UseByokCredentialsResult } from '../hooks/useByokCredentials';
      import type { UseDecisionPlaygroundResult } from '../hooks/useDecisionPlayground';

      export interface DecisionAndAblationPanelProps {
        activeVersion: PolicyVersionDetail | null;
        decision: UseDecisionPlaygroundResult;
        ablation: UseAblationBenchResult;
        byok: UseByokCredentialsResult;
        activeTab: 'decide' | 'ablate';
        onTabChange: (tab: 'decide' | 'ablate') => void;
      }

      function renderFieldControl(
        field: DomainField,
        value: unknown,
        onChange: (next: unknown) => void,
      ) {
        const inputId = `decide-field-${field.name}`;

        if (field.field_type === 'bool') {
          return (
            <label key={field.name} htmlFor={inputId} className="wb-toggle" style={{ paddingTop: 22 }}>
              <input
                id={inputId}
                type="checkbox"
                checked={Boolean(value)}
                onChange={(ev) => onChange(ev.target.checked)}
              />
              {field.name} ({field.description})
            </label>
          );
        }

        if (field.field_type === 'enum') {
          return (
            <div key={field.name} className="wb-field">
              <label htmlFor={inputId} className="wb-label">
                {field.name}
              </label>
              <select
                id={inputId}
                className="wb-select"
                value={typeof value === 'string' ? value : ''}
                onChange={(ev) => onChange(ev.target.value)}
              >
                {(field.enum_values ?? []).map((opt) => (
                  <option key={opt} value={opt}>
                    {opt}
                  </option>
                ))}
              </select>
            </div>
          );
        }

        const numericVal = typeof value === 'number' || typeof value === 'string' ? String(value) : '';
        return (
          <div key={field.name} className="wb-field">
            <label htmlFor={inputId} className="wb-label">
              {field.name}{' '}
              {field.min_value !== null && field.max_value !== null
                ? `[${field.min_value}..${field.max_value}]`
                : ''}
            </label>
            <input
              id={inputId}
              type="number"
              step={field.field_type === 'int' ? '1' : 'any'}
              className="wb-input mono-data"
              value={numericVal}
              onChange={(ev) => {
                const raw = ev.target.value;
                if (raw === '') {
                  onChange(0);
                  return;
                }
                const parsed = field.field_type === 'int' ? Number.parseInt(raw, 10) : Number(raw);
                onChange(Number.isFinite(parsed) ? parsed : raw);
              }}
            />
          </div>
        );
      }

      export function DecisionAndAblationPanel({
        activeVersion,
        decision,
        ablation,
        byok,
        activeTab,
        onTabChange,
      }: DecisionAndAblationPanelProps) {
        const [copied, setCopied] = useState<boolean>(false);

        const handleCopyCurl = async () => {
          if (!decision.curlCommand) return;
          if (typeof navigator !== 'undefined' && navigator.clipboard?.writeText) {
            await navigator.clipboard.writeText(decision.curlCommand);
            setCopied(true);
            setTimeout(() => setCopied(false), 1500);
          }
        };

        return (
          <section
            id="panel-decide"
            className="wb-panel"
            aria-label="Decision API Playground and Ablation Bench"
          >
            <div className="wb-panel__header">
              <h2 className="wb-panel__title">
                05 · Proof-Carrying Decision API &amp; Parallel Ablation Bench
              </h2>
              <div className="wb-tab-bar" role="tablist" aria-label="Evaluation tools">
                <button
                  type="button"
                  role="tab"
                  aria-selected={activeTab === 'decide'}
                  className="wb-tab-btn"
                  onClick={() => onTabChange('decide')}
                >
                  Decision Playground (/decide)
                </button>
                <button
                  type="button"
                  role="tab"
                  aria-selected={activeTab === 'ablate'}
                  className="wb-tab-btn"
                  onClick={() => onTabChange('ablate')}
                >
                  Raw-LLM vs. Z3 Ablation (/ablate)
                </button>
              </div>
            </div>

            <div className="wb-panel__body">
              {!activeVersion ? (
                <div className="mono-data" style={{ color: 'var(--text-muted)' }}>
                  Complete an audit first to unlock schema-driven /decide testing and parallel
                  Raw-LLM vs. Z3 ablation.
                </div>
              ) : activeTab === 'decide' ? (
                <>
                  <div className="wb-form-grid">
                    {activeVersion.ir.fields.map((field) =>
                      renderFieldControl(field, decision.payload[field.name], (next) =>
                        decision.setFieldValue(field.name, next),
                      ),
                    )}
                  </div>

                  <div style={{ display: 'flex', alignItems: 'center', gap: 10, flexWrap: 'wrap' }}>
                    <button
                      type="button"
                      className="btn-primary"
                      disabled={decision.loading}
                      onClick={() => void decision.evaluate()}
                    >
                      {decision.loading ? 'Evaluating...' : 'Evaluate (/decide)'}
                    </button>
                    {decision.curlCommand && (
                      <button
                        type="button"
                        className="btn-secondary"
                        onClick={() => void handleCopyCurl()}
                      >
                        {copied ? 'Copied curl' : 'Copy curl'}
                      </button>
                    )}
                  </div>

                  {decision.error && (
                    <div className="wb-banner wb-banner--danger" role="alert">
                      <span>{decision.error}</span>
                    </div>
                  )}

                  {decision.result && (
                    <div className="wb-redline-card">
                      <div
                        style={{
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'space-between',
                          gap: 8,
                          flexWrap: 'wrap',
                        }}
                      >
                        <strong className="mono-data" style={{ fontSize: 16, color: 'var(--accent)' }}>
                          {decision.result.decision}
                        </strong>
                        <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap' }}>
                          <span
                            className={`status-pill ${
                              decision.result.z3_verified
                                ? 'status-pill--success'
                                : 'status-pill--danger'
                            }`}
                          >
                            {decision.result.z3_verified ? 'Z3 VERIFIED' : decision.result.status}
                          </span>
                          <span className="status-pill">
                            {decision.result.latency_ms.toFixed(2)}ms
                          </span>
                          {decision.result.winning_rule_id && (
                            <span className="status-pill">
                              RULE {decision.result.winning_rule_id}
                            </span>
                          )}
                        </div>
                      </div>
                      <div className="mono-data" style={{ color: 'var(--text-secondary)' }}>
                        proof_hash: {decision.result.proof_hash}
                      </div>
                      {decision.result.source_clauses.length > 0 && (
                        <div className="mono-data" style={{ color: 'var(--text-muted)' }}>
                          Cited clauses:{' '}
                          {decision.result.source_clauses
                            .map((c) => `${c.clause_id}: "${c.text}"`)
                            .join(' | ')}
                        </div>
                      )}
                    </div>
                  )}

                  {decision.curlCommand && (
                    <div>
                      <span className="mono-label">COPYABLE CURL SNIPPET</span>
                      <pre className="wb-code-block" style={{ marginTop: 6 }}>
                        <code>{decision.curlCommand}</code>
                      </pre>
                    </div>
                  )}
                </>
              ) : (
                <>
                  <div style={{ display: 'flex', alignItems: 'center', gap: 10, flexWrap: 'wrap' }}>
                    <button
                      type="button"
                      className="btn-primary"
                      disabled={ablation.loading}
                      onClick={() =>
                        void ablation.runAblation({
                          byok: byok.hasKey ? byok.credentials : null,
                        })
                      }
                    >
                      {ablation.loading
                        ? 'Running Parallel Ablation...'
                        : 'Run Raw-LLM vs. Z3 Ablation'}
                    </button>
                    <span className="mono-label">
                      Concurrent Raw-LLM vs. Deterministic Z3 Engine
                    </span>
                  </div>

                  {ablation.retryAfterSeconds !== null && (
                    <div className="wb-banner wb-banner--warning" role="alert">
                      <span>
                        Ablation rate limited (HTTP 429 · Retry-After:{' '}
                        {ablation.retryAfterSeconds}s). Supply a BYOK key or retry shortly.
                      </span>
                    </div>
                  )}

                  {ablation.error && ablation.retryAfterSeconds === null && (
                    <div className="wb-banner wb-banner--danger" role="alert">
                      <span>{ablation.error}</span>
                    </div>
                  )}

                  {ablation.ablation && (
                    <>
                      <div className="wb-score-grid">
                        <div className="wb-score-tile">
                          <span className="mono-label">Agreement</span>
                          <span className="wb-score-tile__val wb-score-tile__val--ok">
                            {ablation.ablation.summary.agreement_count}/
                            {ablation.ablation.summary.total_cases}
                          </span>
                        </div>
                        <div className="wb-score-tile">
                          <span className="mono-label">Avg Raw-LLM</span>
                          <span className="wb-score-tile__val wb-score-tile__val--warn">
                            {ablation.ablation.summary.avg_raw_latency_ms.toFixed(0)}ms
                          </span>
                        </div>
                        <div className="wb-score-tile">
                          <span className="mono-label">Avg Z3 Engine</span>
                          <span className="wb-score-tile__val wb-score-tile__val--ok">
                            {ablation.ablation.summary.avg_z3_latency_ms.toFixed(2)}ms
                          </span>
                        </div>
                        <div className="wb-score-tile">
                          <span className="mono-label">Avg Speedup</span>
                          <span className="wb-score-tile__val wb-score-tile__val--ok">
                            {ablation.ablation.summary.avg_speedup_ratio !== null
                              ? `${ablation.ablation.summary.avg_speedup_ratio}x`
                              : '—'}
                          </span>
                        </div>
                      </div>

                      <div className="wb-table-wrap">
                        <table className="wb-table">
                          <thead>
                            <tr>
                              <th>Case</th>
                              <th>Raw LLM</th>
                              <th>Z3 Engine</th>
                              <th>Agreement</th>
                              <th>Speedup</th>
                            </tr>
                          </thead>
                          <tbody>
                            {ablation.ablation.results.map((row: AblationCaseResult, idx: number) => (
                              <tr key={`${row.label}-${idx}`}>
                                <td style={{ color: 'var(--text-primary)' }}>{row.label}</td>
                                <td>
                                  {row.raw_llm.error ? (
                                    <span style={{ color: 'var(--status-danger)' }}>
                                      ERR: {row.raw_llm.error}
                                    </span>
                                  ) : (
                                    <div>
                                      <div>
                                        <strong>{row.raw_llm.decision ?? '—'}</strong> ·{' '}
                                        {row.raw_llm.latency_ms.toFixed(0)}ms
                                      </div>
                                      <div style={{ color: 'var(--text-muted)', fontSize: 11 }}>
                                        {row.raw_llm.provider ?? ''} {row.raw_llm.model ?? ''}
                                      </div>
                                      <div style={{ color: 'var(--text-secondary)', fontSize: 11 }}>
                                        {row.raw_llm.reasoning}
                                      </div>
                                    </div>
                                  )}
                                </td>
                                <td>
                                  <div>
                                    <strong style={{ color: 'var(--accent)' }}>
                                      {row.z3_engine.decision}
                                    </strong>{' '}
                                    · {row.z3_engine.latency_ms.toFixed(2)}ms
                                  </div>
                                  <div style={{ color: 'var(--text-muted)', fontSize: 11 }}>
                                    z3_verified={String(row.z3_engine.z3_verified)}
                                  </div>
                                </td>
                                <td>
                                  <span
                                    className={`status-pill ${
                                      row.agrees ? 'status-pill--success' : 'status-pill--danger'
                                    }`}
                                  >
                                    {row.agrees ? 'AGREES' : 'DIVERGES'}
                                  </span>
                                </td>
                                <td>
                                  {row.speedup_ratio !== null ? `${row.speedup_ratio}x` : '—'}
                                </td>
                              </tr>
                            ))}
                          </tbody>
                        </table>
                      </div>
                    </>
                  )}
                </>
              )}
            </div>
          </section>
        );
      }
      ```
      Create `frontend/src/components/WorkbenchPage.tsx`:
      ```tsx
      // frontend/src/components/WorkbenchPage.tsx
      import { useEffect, useRef, useState, type MouseEvent } from 'react';
      import type { ApiClient } from '../lib/apiClient';
      import { useAblationBench } from '../hooks/useAblationBench';
      import { useByokCredentials } from '../hooks/useByokCredentials';
      import { useDecisionPlayground } from '../hooks/useDecisionPlayground';
      import { usePolicyWorkspace } from '../hooks/usePolicyWorkspace';
      import { DecisionAndAblationPanel } from './DecisionAndAblationPanel';
      import { ExecutionTracePanel } from './ExecutionTracePanel';
      import { MediationPanel } from './MediationPanel';
      import { PolicyIntakePanel } from './PolicyIntakePanel';
      import { VerificationInspector } from './VerificationInspector';
      import '../styles/workbench.css';

      export interface WorkbenchPageProps {
        client: ApiClient;
        initialPresetKey: string | null;
        onNavigate: (path: string) => void;
      }

      const UI_STATE_META: Record<string, { label: string; pill: string; pulse?: boolean }> = {
        idle: { label: 'IDLE', pill: 'status-pill' },
        streaming: { label: 'STREAMING SSE', pill: 'status-pill status-pill--warning', pulse: true },
        cached_replay: { label: 'CACHED REPLAY', pill: 'status-pill status-pill--warning' },
        unsafe_audited: { label: 'UNSAFE AUDITED', pill: 'status-pill status-pill--danger' },
        repairing: { label: 'REPAIRING', pill: 'status-pill status-pill--warning', pulse: true },
        certified_safe: { label: 'CERTIFIED SAFE', pill: 'status-pill status-pill--success' },
        rate_limited: { label: 'RATE LIMITED 429', pill: 'status-pill status-pill--warning' },
        error: { label: 'ERROR', pill: 'status-pill status-pill--danger' },
      };

      export function WorkbenchPage({
        client,
        initialPresetKey,
        onNavigate,
      }: WorkbenchPageProps) {
        const workspace = usePolicyWorkspace(client);
        const byok = useByokCredentials();
        const decision = useDecisionPlayground(
          client,
          workspace.activePolicyId,
          workspace.activeVersion,
        );
        const ablation = useAblationBench(
          client,
          workspace.activePolicyId,
          workspace.activeVersion,
        );

        const [byokOpen, setByokOpen] = useState<boolean>(false);
        const [activeEvalTab, setActiveEvalTab] = useState<'decide' | 'ablate'>('decide');
        const appliedInitialRef = useRef<string | null>(null);

        useEffect(() => {
          if (!initialPresetKey || workspace.presets.length === 0) return;
          if (appliedInitialRef.current === initialPresetKey) return;
          const match = workspace.presets.find((p) => p.preset_key === initialPresetKey);
          if (match) {
            workspace.selectPreset(match.preset_key);
            appliedInitialRef.current = initialPresetKey;
          }
        }, [initialPresetKey, workspace.presets, workspace.selectPreset]);

        const stateBadge = UI_STATE_META[workspace.uiState] ?? UI_STATE_META.idle;
        const defectCount = workspace.activeVersion?.verification.total_defects ?? null;

        const handleBrandClick = (ev: MouseEvent<HTMLAnchorElement>) => {
          if (ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey || ev.button !== 0) {
            return;
          }
          ev.preventDefault();
          onNavigate('/');
        };

        const handleSendCounterexample = (counterexample: Record<string, unknown>) => {
          decision.loadCounterexample(counterexample);
          setActiveEvalTab('decide');
          const el = document.getElementById('panel-decide');
          if (el && typeof el.scrollIntoView === 'function') {
            el.scrollIntoView({ behavior: 'smooth', block: 'start' });
          }
        };

        return (
          <div className="wb-shell">
            <header className="wb-topbar">
              <div className="wb-topbar__left">
                <a href="/" className="af-brand" onClick={handleBrandClick}>
                  <span className="af-brand__mark" aria-hidden="true">
                    A
                  </span>
                  AXIOMFORGE
                </a>
                <span className="wb-breadcrumb">/ WORKBENCH</span>
                {workspace.activeVersion && (
                  <span
                    className={`status-pill ${
                      workspace.activeVersion.status === 'CERTIFIED_SAFE'
                        ? 'status-pill--success'
                        : 'status-pill--danger'
                    }`}
                  >
                    v{workspace.activeVersion.version_num} · {workspace.activeVersion.status}
                  </span>
                )}
              </div>

              <div className="wb-topbar__right">
                <span className={stateBadge.pill}>
                  <span className={`status-dot ${stateBadge.pulse ? 'status-dot--pulse' : ''}`} />
                  {stateBadge.label}
                </span>
                <button
                  type="button"
                  className="btn-secondary"
                  onClick={() => setByokOpen((prev) => !prev)}
                >
                  {byok.hasKey ? `BYOK (${byok.credentials.provider})` : 'SERVER QUOTA'}
                </button>
              </div>
            </header>

            <div className="wb-body">
              <aside className="wb-rail" aria-label="Workbench navigation">
                <nav className="wb-rail__nav">
                  <a href="#panel-intake" className="wb-rail__link">
                    <span>01 Intake</span>
                    <span>{workspace.presets.length}</span>
                  </a>
                  <a href="#panel-trace" className="wb-rail__link">
                    <span>02 Trace</span>
                    <span>{workspace.activeRun?.checkpoints.length ?? 0}</span>
                  </a>
                  <a href="#panel-verification" className="wb-rail__link">
                    <span>03 Proofs</span>
                    <span>{defectCount !== null ? defectCount : '—'}</span>
                  </a>
                  <a href="#panel-mediation" className="wb-rail__link">
                    <span>04 Mediation</span>
                    <span>{workspace.activeVersion?.redline_diffs.length ?? 0}</span>
                  </a>
                  <a href="#panel-decide" className="wb-rail__link">
                    <span>05 Decide &amp; Ablate</span>
                    <span>{decision.result ? 'OK' : '—'}</span>
                  </a>
                </nav>

                <div className="wb-rail__section">
                  <span className="mono-label">QUICK PRESETS</span>
                  {workspace.presets.map((preset) => (
                    <button
                      key={preset.preset_key}
                      type="button"
                      className={`wb-preset-btn ${
                        workspace.selectedPresetKey === preset.preset_key
                          ? 'wb-preset-btn--active'
                          : ''
                      }`}
                      style={{ textAlign: 'left' }}
                      onClick={() => workspace.selectPreset(preset.preset_key)}
                    >
                      {preset.preset_key}
                    </button>
                  ))}
                </div>
              </aside>

              <main className="wb-main">
                <PolicyIntakePanel
                  workspace={workspace}
                  byok={byok}
                  byokOpen={byokOpen}
                  onToggleByok={() => setByokOpen((prev) => !prev)}
                />
                <ExecutionTracePanel workspace={workspace} byok={byok} />
                <VerificationInspector
                  activeVersion={workspace.activeVersion}
                  onSendCounterexample={handleSendCounterexample}
                />
                <MediationPanel workspace={workspace} byok={byok} />
                <DecisionAndAblationPanel
                  activeVersion={workspace.activeVersion}
                  decision={decision}
                  ablation={ablation}
                  byok={byok}
                  activeTab={activeEvalTab}
                  onTabChange={setActiveEvalTab}
                />
              </main>
            </div>
          </div>
        );
      }
      ```
      Create `frontend/src/App.tsx`:
      ```tsx
      // frontend/src/App.tsx
      import { useCallback, useEffect, useMemo, useState } from 'react';
      import { createApiClient, type ApiClient } from './lib/apiClient';
      import type { PolicyPreset } from './types/api';
      import { LandingPage } from './components/LandingPage';
      import { WorkbenchPage } from './components/WorkbenchPage';

      export interface AppProps {
        client?: ApiClient;
      }

      interface RouteState {
        pathname: string;
        presetKey: string | null;
      }

      function readLocation(): RouteState {
        if (typeof window === 'undefined') {
          return { pathname: '/', presetKey: null };
        }
        const params = new URLSearchParams(window.location.search);
        return {
          pathname: window.location.pathname,
          presetKey: params.get('preset'),
        };
      }

      export function App({ client }: AppProps) {
        const apiClient = useMemo(() => client ?? createApiClient(''), [client]);
        const [route, setRoute] = useState<RouteState>(() => readLocation());
        const [landingPresets, setLandingPresets] = useState<PolicyPreset[]>([]);

        useEffect(() => {
          const onPopState = () => setRoute(readLocation());
          window.addEventListener('popstate', onPopState);
          return () => window.removeEventListener('popstate', onPopState);
        }, []);

        useEffect(() => {
          if (route.pathname.startsWith('/app')) return;
          let cancelled = false;
          void apiClient
            .listPresets()
            .then((items) => {
              if (!cancelled) setLandingPresets(items);
            })
            .catch(() => {
              // LandingPage falls back cleanly to static preset metadata
            });
          return () => {
            cancelled = true;
          };
        }, [apiClient, route.pathname]);

        const navigate = useCallback((targetPath: string) => {
          if (typeof window !== 'undefined') {
            window.history.pushState({}, '', targetPath);
            if (typeof window.scrollTo === 'function') {
              try {
                window.scrollTo(0, 0);
              } catch {
                // jsdom does not implement scrollTo
              }
            }
            setRoute(readLocation());
          }
        }, []);

        if (route.pathname.startsWith('/app')) {
          return (
            <WorkbenchPage
              client={apiClient}
              initialPresetKey={route.presetKey}
              onNavigate={navigate}
            />
          );
        }

        return <LandingPage presets={landingPresets} onNavigate={navigate} />;
      }
      ```
      Create `frontend/src/main.tsx`:
      ```tsx
      // frontend/src/main.tsx
      import { StrictMode } from 'react';
      import { createRoot } from 'react-dom/client';
      import './styles/tokens.css';
      import { App } from './App';

      const container = document.getElementById('root');
      if (container) {
        createRoot(container).render(
          <StrictMode>
            <App />
          </StrictMode>,
        );
      }
      ```
- [ ] **Step 4: Run to confirm it passes**
      Run: `npm --prefix frontend run verify`
      Expected: passed
- [ ] **Step 5: Commit (orchestrator-performed — executor skips this)**
      The orchestrator re-runs the gate, scope-checks the worktree against `Files:`, reviews the diff, and commits exactly those declared paths with the message below. Executors never touch git write commands. This message is the single authored source for `manifest.json`'s `commit` field — the two must match byte-for-byte.
      Message: `feat(frontend-ui): wire Decision Playground, Ablation Bench, WorkbenchPage and SPA router`

---

### Task 6: Capture desktop and mobile visual verification screenshots into `docs/design/build/`

Visual source: docs/design/frontend-reference.md. Build to it exactly; do not restyle.

**Files:**
- Create: `frontend/scripts/capture_visuals.mjs`
- Create: `docs/design/build/landing-desktop.png`
- Create: `docs/design/build/landing-mobile.png`
- Create: `docs/design/build/app-desktop.png`
- Create: `docs/design/build/app-mobile.png`
- Test: `frontend/scripts/visual_gate.test.mjs`

**Depends on:** Task 5
**Effort:** medium
**Provides:** `frontend/scripts/capture_visuals.mjs`, `docs/design/build/landing-desktop.png`, `docs/design/build/landing-mobile.png`, `docs/design/build/app-desktop.png`, `docs/design/build/app-mobile.png`
**Requires:** `App`

- [ ] **Step 1: Write the failing test**
      ```mjs
      // frontend/scripts/visual_gate.test.mjs
      import assert from 'node:assert/strict';
      import fs from 'node:fs';
      import path from 'node:path';
      import test from 'node:test';
      import { fileURLToPath } from 'node:url';

      const __filename = fileURLToPath(import.meta.url);
      const __dirname = path.dirname(__filename);
      const BUILD_SHOTS_DIR = path.resolve(__dirname, '..', '..', 'docs', 'design', 'build');
      const EXPECTED_FILES = [
        'landing-desktop.png',
        'landing-mobile.png',
        'app-desktop.png',
        'app-mobile.png',
      ];
      const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47]);

      test('has all four valid desktop and mobile PNG captures in docs/design/build/', () => {
        for (const filename of EXPECTED_FILES) {
          const fullPath = path.join(BUILD_SHOTS_DIR, filename);
          assert.equal(fs.existsSync(fullPath), true, `Missing ${fullPath}`);
          const buf = fs.readFileSync(fullPath);
          assert.ok(buf.byteLength > 10_000, `${filename} unexpectedly small (${buf.byteLength} bytes)`);
          assert.equal(buf.subarray(0, 4).equals(PNG_MAGIC), true, `${filename} invalid PNG header`);
        }
      });
      ```
- [ ] **Step 2: Run to confirm it fails**
      Run: `node --test frontend/scripts/visual_gate.test.mjs`
      Expected: FAIL — missing PNG screenshots in `docs/design/build/`
- [ ] **Step 3: Minimal implementation**
      Create `frontend/scripts/capture_visuals.mjs`:
      ```mjs
      // frontend/scripts/capture_visuals.mjs
      import { execFileSync } from 'node:child_process';
      import fs from 'node:fs';
      import http from 'node:http';
      import path from 'node:path';
      import { fileURLToPath } from 'node:url';

      const __filename = fileURLToPath(import.meta.url);
      const __dirname = path.dirname(__filename);
      const REPO_ROOT = path.resolve(__dirname, '..', '..');
      const DIST_DIR = path.join(REPO_ROOT, 'frontend', 'dist');
      const OUT_DIR = path.join(REPO_ROOT, 'docs', 'design', 'build');

      const MIME_TYPES = {
        '.html': 'text/html; charset=utf-8',
        '.js': 'application/javascript; charset=utf-8',
        '.css': 'text/css; charset=utf-8',
        '.svg': 'image/svg+xml',
        '.png': 'image/png',
        '.json': 'application/json; charset=utf-8',
      };

      const MOCK_PRESETS_RESPONSE = {
        presets: [
          {
            preset_key: 'deal-desk',
            title: 'Enterprise SaaS Deal-Desk & Margin Governance',
            domain_summary: 'Gross margin floor (<60%), discounting tiers, and VP escalation bounds.',
            clause_count: 18,
            policy_text:
              'Clause 1: Deals with ARR >= $100,000 and discount <= 20% are AUTO_APPROVE.\n' +
              'Clause 2: Hard Safety Invariant — Any deal with gross_margin_pct < 60 MUST NEVER be AUTO_APPROVE.\n' +
              'Clause 3: Deals with payment_terms_days > 60 require FINANCE_REVIEW.',
            adversarial_cases: [],
          },
          {
            preset_key: 'credit-underwriting',
            title: 'Commercial Credit Underwriting & Sanctions',
            domain_summary: 'FICO, DTI, collateral thresholds, and hard sanctions prohibitions.',
            clause_count: 15,
            policy_text:
              'Clause 1: Applications from sanctioned jurisdictions MUST ALWAYS be DECLINE.',
            adversarial_cases: [],
          },
          {
            preset_key: 'data-access',
            title: 'Regulated Healthcare & Financial Data-Access',
            domain_summary: 'PHI classification, MFA mandate, BAA checks, and bulk export guards.',
            clause_count: 14,
            policy_text:
              'Clause 1: PHI access without MFA MUST NEVER be GRANT or GRANT_MASKED.',
            adversarial_cases: [],
          },
        ],
      };

      function startStaticServer() {
        const server = http.createServer((req, res) => {
          const reqUrl = new URL(req.url || '/', 'http://127.0.0.1');
          if (reqUrl.pathname === '/api/v1/presets') {
            res.writeHead(200, { 'Content-Type': 'application/json' });
            res.end(JSON.stringify(MOCK_PRESETS_RESPONSE));
            return;
          }
          if (reqUrl.pathname === '/health') {
            res.writeHead(200, { 'Content-Type': 'application/json' });
            res.end(
              JSON.stringify({
                status: 'ok',
                z3_version: '4.13.4',
                db_ready: true,
                providers: { gemini_configured: true, groq_configured: false },
                cache_entries: 0,
              }),
            );
            return;
          }

          const relPath = reqUrl.pathname === '/' ? 'index.html' : reqUrl.pathname.replace(/^\/+/, '');
          let filePath = path.join(DIST_DIR, relPath);
          if (!fs.existsSync(filePath) || fs.statSync(filePath).isDirectory()) {
            filePath = path.join(DIST_DIR, 'index.html');
          }
          const ext = path.extname(filePath).toLowerCase();
          res.writeHead(200, { 'Content-Type': MIME_TYPES[ext] || 'application/octet-stream' });
          fs.createReadStream(filePath).pipe(res);
        });

        return new Promise((resolve) => {
          server.listen(0, '127.0.0.1', () => {
            const addr = server.address();
            resolve({ server, port: addr.port });
          });
        });
      }

      async function main() {
        execFileSync('npm', ['--prefix', 'frontend', 'run', 'build'], {
          cwd: REPO_ROOT,
          shell: true,
          stdio: 'inherit',
        });

        fs.mkdirSync(OUT_DIR, { recursive: true });
        const { server, port } = await startStaticServer();
        const base = `http://127.0.0.1:${port}`;

        const captures = [
          { route: '/', viewport: '1440,900', out: 'landing-desktop.png' },
          { route: '/', viewport: '390,844', out: 'landing-mobile.png' },
          { route: '/app?preset=deal-desk', viewport: '1440,900', out: 'app-desktop.png' },
          { route: '/app?preset=deal-desk', viewport: '390,844', out: 'app-mobile.png' },
        ];

        try {
          for (const item of captures) {
            const relOutPath = path.join('docs', 'design', 'build', item.out);
            execFileSync(
              'npx',
              [
                'playwright',
                'screenshot',
                '--full-page',
                `--viewport-size=${item.viewport}`,
                '--wait-for-timeout=1500',
                `${base}${item.route}`,
                relOutPath,
              ],
              { cwd: REPO_ROOT, shell: true, stdio: 'inherit' },
            );
          }
        } finally {
          server.close();
        }

        execFileSync(
          'node',
          ['--test', 'frontend/scripts/visual_gate.test.mjs'],
          { cwd: REPO_ROOT, stdio: 'inherit' },
        );

        console.log('VISUAL_GATE_PASS');
      }

      main().catch((err) => {
        console.error(err);
        process.exit(1);
      });
      ```
- [ ] **Step 4: Run to confirm it passes**
      Run: `node frontend/scripts/capture_visuals.mjs`
      Expected: VISUAL_GATE_PASS
- [ ] **Step 5: Commit (orchestrator-performed — executor skips this)**
      The orchestrator re-runs the gate, scope-checks the worktree against `Files:`, reviews the diff, and commits exactly those declared paths with the message below. Executors never touch git write commands. This message is the single authored source for `manifest.json`'s `commit` field — the two must match byte-for-byte.
      Message: `test(frontend-ui): add Playwright desktop and mobile visual verification gate`
