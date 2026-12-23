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
        <h2 className="wb-panel__title">
          <span className="wb-panel__idx">01</span> · Policy Intake &amp; Controls
        </h2>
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
