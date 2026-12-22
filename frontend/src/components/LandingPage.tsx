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
