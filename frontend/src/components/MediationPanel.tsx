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
