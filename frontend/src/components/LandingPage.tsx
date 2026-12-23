// frontend/src/components/LandingPage.tsx
import { useState, type MouseEvent } from 'react';
import type { PolicyPreset } from '../types/api';
import {
  AblationBarsSchematic,
  ContradictionSchematic,
  CoverageGapSchematic,
  DeterministicLatticeSchematic,
  MediationDiffSchematic,
  ProbabilisticDriftSchematic,
  ProofTreeSchematic,
  SafetyInvariantSchematic,
  SelfHealSchematic,
  ShadowedRuleSchematic,
} from './TechnicalSchematics';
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
seq=02  node_completed        ClauseExtractor       gemini-3.5-flash-lite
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

const WAL_STAGES: readonly { idx: string; table: string }[] = [
  { idx: '01', table: 'policies' },
  { idx: '02', table: 'policy_versions' },
  { idx: '03', table: 'runs' },
  { idx: '04', table: 'run_checkpoints' },
  { idx: '05', table: 'run_events (SSE)' },
  { idx: '06', table: 'decision_audit_log' },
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

              {/* Oxide-grade focal hardware monolith stage + crisp telemetry chips */}
              <div className="af-hero-stage" aria-label="Neuro-symbolic verification pipeline">
                <div className="af-hero-stage__backdrop" aria-hidden="true" />

                <div className="af-hero-stage__head">
                  <span className="mono-label">SYSTEM PIPELINE · NEURO-SYMBOLIC DAG</span>
                  <span className="status-pill status-pill--success">
                    <span className="status-dot" />
                    CERTIFIED_SAFE
                  </span>
                </div>

                <div className="af-hero-stage__media">
                  <img
                    src="/hero-monolith.png"
                    alt="AxiomForge anodized obsidian Z3 formal-verification monolith"
                    className="af-hero-stage__img"
                    width={1152}
                    height={864}
                  />
                </div>

                <div className="af-hero-stage__overlay">
                  <div className="af-dag-strip" aria-label="Four-stage neuro-symbolic pipeline">
                    <div className="af-dag-chip">
                      <span className="af-dag-chip__idx">01 · EXTRACT</span>
                      <span className="af-dag-chip__name">ClauseExtractor</span>
                    </div>
                    <div className="af-dag-chip">
                      <span className="af-dag-chip__idx">02 · COMPILE</span>
                      <span className="af-dag-chip__name">Formalizer</span>
                    </div>
                    <div className="af-dag-chip">
                      <span className="af-dag-chip__idx">03 · PROVE</span>
                      <span className="af-dag-chip__name">Z3 Verifier</span>
                    </div>
                    <div className="af-dag-chip af-dag-chip--active">
                      <span className="af-dag-chip__idx">04 · DECIDE</span>
                      <span className="af-dag-chip__name">Mediator &lt;10ms</span>
                    </div>
                  </div>

                  <div className="af-hero-stage__matrix">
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
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 8 }}>
                  <span className="mono-label">CERTIFICATION PREDICATE</span>
                  <span className="status-pill status-pill--success">UNSAT GATE</span>
                </div>
                <div className="af-predicate-rows">
                  <div className="af-predicate-row">
                    <span>contradictions == 0</span>
                    <span className="af-terminal__accent">PASS</span>
                  </div>
                  <div className="af-predicate-row">
                    <span>coverage_gaps == 0</span>
                    <span className="af-terminal__accent">PASS</span>
                  </div>
                  <div className="af-predicate-row">
                    <span>shadowed_rules == 0</span>
                    <span className="af-terminal__accent">PASS</span>
                  </div>
                  <div className="af-predicate-row">
                    <span>inv_breaches == 0</span>
                    <span className="af-terminal__accent">PASS</span>
                  </div>
                  <div className="af-predicate-row af-predicate-row--pass">
                    <span>=&gt; status = CERTIFIED_SAFE</span>
                    <span>SIGNED</span>
                  </div>
                </div>
              </div>

              <div className="af-surface-card af-surface-card--grid">
                <div>
                  <span className="mono-label">SQLITE WAL EVENT-SOURCED EXECUTION</span>
                  <p style={{ color: 'var(--text-secondary)', marginTop: 10, marginBottom: 0, maxWidth: '58ch' }}>
                    Every agent transition commits a durable checkpoint before streaming SSE
                    events. Cache replays expose full provenance with one-click fresh bypass.
                  </p>
                </div>
                <div className="af-wal-chain">
                  {WAL_STAGES.map((stage) => (
                    <div key={stage.idx} className="af-wal-node">
                      <span>STAGE {stage.idx}</span>
                      {stage.table}
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* 4. 4-Column Telemetry Proof Pillars */}
        <section id="proofs" className="af-section af-section--grid">
          <div className="af-container">
            <h2 className="af-section-title">
              Four formal Z3 proofs over every policy version.
            </h2>

            <div className="af-pillars">
              <article className="af-pillar">
                <div className="af-pillar__head">
                  <span>01 CONTRADICTIONS</span>
                  <span className="af-pillar__arrow">-&gt;</span>
                </div>
                <div className="af-pillar__viz">
                  <ContradictionSchematic />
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
                  <span className="af-pillar__arrow">-&gt;</span>
                </div>
                <div className="af-pillar__viz">
                  <CoverageGapSchematic />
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
                  <span className="af-pillar__arrow">-&gt;</span>
                </div>
                <div className="af-pillar__viz">
                  <ShadowedRuleSchematic />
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
                  <span className="af-pillar__arrow">-&gt;</span>
                </div>
                <div className="af-pillar__viz">
                  <SafetyInvariantSchematic />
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
                <div className="af-compare-viz">
                  <ProbabilisticDriftSchematic />
                </div>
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
                <div className="af-compare-viz">
                  <DeterministicLatticeSchematic />
                </div>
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
                  <span className="af-bento-card__index">01 · COMPILER SELF-HEAL</span>
                  <h3>Bounded self-healing formalizer</h3>
                  <p>
                    Compiler diagnostics catch type, bound, and clause mismatches and feed
                    structured fixes back into bounded retry attempts.
                  </p>
                </div>
                <div className="af-bento__viz">
                  <SelfHealSchematic />
                </div>
              </div>

              <div className="af-bento-card af-bento-card--emerald">
                <div>
                  <span className="af-bento-card__index">02 · PROOF-CARRYING RUNTIME</span>
                  <h3>Sub-10ms proof-carrying /decide API</h3>
                  <p>
                    Execute exact Decimal runtime evaluation with an in-process Z3 point
                    witness and copyable curl commands.
                  </p>
                </div>
                <div className="af-bento__viz">
                  <ProofTreeSchematic />
                </div>
              </div>

              <div className="af-bento-card">
                <div>
                  <span className="af-bento-card__index">03 · CLAUSE REDLINE MEDIATOR</span>
                  <h3>Autonomous clause-level mediation</h3>
                  <p>
                    PolicyMediator repairs contradictions, closes gaps, prunes shadowed
                    rules, and mints a downloadable FormalProofCertificate JSON.
                  </p>
                </div>
                <div className="af-bento__viz">
                  <MediationDiffSchematic />
                </div>
              </div>

              <div className="af-bento-card af-bento-card--emerald">
                <div>
                  <span className="af-bento-card__index">04 · LIVE BENCHMARK HARNESS</span>
                  <h3>Parallel Raw-LLM vs. Z3 ablation bench</h3>
                  <p>
                    Benchmark live Raw-LLM verdicts concurrently against AxiomForge&apos;s Z3
                    engine on adversarial edge cases in a single round-trip.
                  </p>
                </div>
                <div className="af-bento__viz">
                  <AblationBarsSchematic />
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* 7. FIG. 1 Layered Overlapping Web Console Showcase */}
        <section id="console" className="af-section">
          <div className="af-container">
            <div
              style={{
                display: 'flex',
                flexWrap: 'wrap',
                alignItems: 'baseline',
                justifyContent: 'space-between',
                gap: 12,
                marginBottom: 18,
              }}
            >
              <span className="mono-label">FIG. 1 · AXIOMFORGE VERIFICATION WORKBENCH</span>
              <a href="/app" className="btn-primary" onClick={handleSpaLink('/app')}>
                Open Live Console
              </a>
            </div>

            <div className="af-fig-stage">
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
                    <div className="af-fig-nav-item">01 POLICY INTAKE</div>
                    <div className="af-fig-nav-item">02 EXECUTION TRACE</div>
                    <div className="af-fig-nav-item af-fig-nav-item--active">03 VERIFICATION</div>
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
                          <td style={{ color: 'var(--status-danger)' }}>2</td>
                          <td style={{ color: 'var(--accent)' }}>0</td>
                          <td>
                            <span className="status-pill status-pill--success">VERIFIED</span>
                          </td>
                        </tr>
                        <tr>
                          <td>Coverage Gaps</td>
                          <td style={{ color: 'var(--status-warning)' }}>1</td>
                          <td style={{ color: 'var(--accent)' }}>0</td>
                          <td>
                            <span className="status-pill status-pill--success">VERIFIED</span>
                          </td>
                        </tr>
                        <tr>
                          <td>Shadowed / Dead Rules</td>
                          <td style={{ color: 'var(--status-warning)' }}>1</td>
                          <td style={{ color: 'var(--accent)' }}>0</td>
                          <td>
                            <span className="status-pill status-pill--success">PRUNED</span>
                          </td>
                        </tr>
                        <tr>
                          <td>Hard Safety Invariants</td>
                          <td style={{ color: 'var(--status-danger)' }}>1</td>
                          <td style={{ color: 'var(--accent)' }}>0</td>
                          <td>
                            <span className="status-pill status-pill--success">PROVEN</span>
                          </td>
                        </tr>
                      </tbody>
                    </table>
                  </div>
                </div>
              </div>

              {/* Floating overlapping secondary UNSAT-Core Inspector drawer */}
              <aside className="af-fig-drawer" aria-label="UNSAT-Core Inspector preview">
                <div className="af-fig-drawer__head">
                  <span className="mono-label" style={{ color: 'var(--text-primary)' }}>
                    UNSAT-CORE INSPECTOR · CONTRA-1
                  </span>
                  <span className="status-pill status-pill--success">RESOLVED v2</span>
                </div>
                <div className="af-fig-drawer__body">
                  <div className="af-fig-drawer__pills">
                    <span className="status-pill status-pill--danger">CONTRADICTION</span>
                    <span className="status-pill status-pill--warning">TIER 50 · R1 ⊥ R2</span>
                    <span className="status-pill">CLAUSES C1, C2</span>
                  </div>
                  <pre className="af-fig-drawer__code">
                    <code>{`witness: { arr_usd: 250000, gross_margin_pct: 59.99 }
redline: [MODIFY C2] elevate margin floor -> priority 100`}</code>
                  </pre>
                </div>
              </aside>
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
                        paddingTop: 14,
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
              <h2 className="af-section-title" style={{ marginBottom: 12 }}>
                Verify your enterprise policy.
              </h2>
              <p style={{ color: 'var(--text-secondary)', marginTop: 0, marginBottom: 22 }}>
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
