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
          <span className="wb-panel__idx">05</span> · Proof-Carrying Decision API &amp; Parallel Ablation Bench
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
          <div className="wb-empty-state">
            <p className="wb-empty-state__copy">
              Complete an audit first to unlock schema-driven /decide testing and parallel
              Raw-LLM vs. Z3 ablation.
            </p>
            <div className="wb-readiness-grid wb-readiness-grid--2">
              <div className="wb-readiness-card">
                <div className="wb-readiness-card__top">
                  <span className="wb-readiness-card__idx">POST /DECIDE</span>
                  <span className="wb-readiness-card__tag">ZERO-LLM READY</span>
                </div>
                <span className="wb-readiness-card__title">Deterministic Decision Engine</span>
                <span className="wb-readiness-card__meta">
                  Schema-typed inputs · exact Decimal ⇄ z3.RealVal · SHA-256 proof witness &amp; curl
                </span>
              </div>
              <div className="wb-readiness-card">
                <div className="wb-readiness-card__top">
                  <span className="wb-readiness-card__idx">POST /ABLATE</span>
                  <span className="wb-readiness-card__tag">BENCH READY</span>
                </div>
                <span className="wb-readiness-card__title">Raw-LLM vs. Z3 Ablation Harness</span>
                <span className="wb-readiness-card__meta">
                  Concurrent adversarial edge-case comparison measuring agreement &amp; latency speedup
                </span>
              </div>
            </div>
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
