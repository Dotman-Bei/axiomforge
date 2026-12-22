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
