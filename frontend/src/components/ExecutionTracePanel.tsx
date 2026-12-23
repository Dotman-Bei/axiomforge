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
        <h2 className="wb-panel__title">
          <span className="wb-panel__idx">02</span> · Multi-Agent Execution Trace (SSE)
        </h2>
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
          <div className="wb-empty-state">
            <p className="wb-empty-state__copy">
              No execution checkpoints yet. Click &ldquo;Audit Policy&rdquo; to stream
              ClauseExtractor -&gt; Formalizer -&gt; AdversarialVerifier checkpoints live.
            </p>
            <div className="wb-readiness-grid wb-readiness-grid--4">
              <div className="wb-readiness-card">
                <div className="wb-readiness-card__top">
                  <span className="wb-readiness-card__idx">NODE 01</span>
                  <span className="wb-readiness-card__tag wb-readiness-card__tag--standby">STANDBY</span>
                </div>
                <span className="wb-readiness-card__title">ClauseExtractor</span>
                <span className="wb-readiness-card__meta">Verbatim spans + typed fields</span>
              </div>
              <div className="wb-readiness-card">
                <div className="wb-readiness-card__top">
                  <span className="wb-readiness-card__idx">NODE 02</span>
                  <span className="wb-readiness-card__tag wb-readiness-card__tag--standby">STANDBY</span>
                </div>
                <span className="wb-readiness-card__title">Formalizer</span>
                <span className="wb-readiness-card__meta">PolicyIR AST + bounded self-heal</span>
              </div>
              <div className="wb-readiness-card">
                <div className="wb-readiness-card__top">
                  <span className="wb-readiness-card__idx">NODE 03</span>
                  <span className="wb-readiness-card__tag">Z3 ARMED</span>
                </div>
                <span className="wb-readiness-card__title">AdversarialVerifier</span>
                <span className="wb-readiness-card__meta">4 SMT proofs + UNSAT cores</span>
              </div>
              <div className="wb-readiness-card">
                <div className="wb-readiness-card__top">
                  <span className="wb-readiness-card__idx">NODE 04</span>
                  <span className="wb-readiness-card__tag wb-readiness-card__tag--standby">ON UNSAFE</span>
                </div>
                <span className="wb-readiness-card__title">PolicyMediator</span>
                <span className="wb-readiness-card__meta">Z3-gated clause redline loop</span>
              </div>
            </div>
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
