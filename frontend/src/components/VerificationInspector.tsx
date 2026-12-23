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
          <h2 className="wb-panel__title">
            <span className="wb-panel__idx">03</span> · Verification Scorecard &amp; Clause Evidence
          </h2>
          <span className="status-pill">AWAITING AUDIT</span>
        </div>
        <div className="wb-panel__body">
          <div className="wb-empty-state">
            <p className="wb-empty-state__copy">
              Run an audit to execute all four Z3 SMT proofs and inspect verbatim clause evidence.
            </p>
            <div className="wb-readiness-grid wb-readiness-grid--4">
              <div className="wb-readiness-card">
                <div className="wb-readiness-card__top">
                  <span className="wb-readiness-card__idx">PROOF 01</span>
                  <span className="wb-readiness-card__tag">ARMED</span>
                </div>
                <span className="wb-readiness-card__title">Contradictions</span>
                <span className="wb-readiness-card__meta">Same-tier collisions &amp; UNSAT cores</span>
              </div>
              <div className="wb-readiness-card">
                <div className="wb-readiness-card__top">
                  <span className="wb-readiness-card__idx">PROOF 02</span>
                  <span className="wb-readiness-card__tag">ARMED</span>
                </div>
                <span className="wb-readiness-card__title">Coverage Gaps</span>
                <span className="wb-readiness-card__meta">Exhaustive domain negation scan</span>
              </div>
              <div className="wb-readiness-card">
                <div className="wb-readiness-card__top">
                  <span className="wb-readiness-card__idx">PROOF 03</span>
                  <span className="wb-readiness-card__tag">ARMED</span>
                </div>
                <span className="wb-readiness-card__title">Shadowed Rules</span>
                <span className="wb-readiness-card__meta">Priority masking &amp; dead rules</span>
              </div>
              <div className="wb-readiness-card">
                <div className="wb-readiness-card__top">
                  <span className="wb-readiness-card__idx">PROOF 04</span>
                  <span className="wb-readiness-card__tag">ARMED</span>
                </div>
                <span className="wb-readiness-card__title">Safety Invariants</span>
                <span className="wb-readiness-card__meta">Exact Decimal ⇄ z3.RealVal guard</span>
              </div>
            </div>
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
          <span className="wb-panel__idx">03</span> · Verification Scorecard &amp; Clause Evidence (v
          {activeVersion.version_num})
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
