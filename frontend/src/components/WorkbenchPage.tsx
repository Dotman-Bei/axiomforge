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
