// frontend/src/hooks/__tests__/workspaceHooks.test.ts
import { act, renderHook, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { ApiError } from '../../lib/apiClient';
import type { ApiClient } from '../../lib/apiClient';
import type {
  AblationResponse,
  DecisionResult,
  PolicyPreset,
  PolicyVersionDetail,
  RunDetail,
} from '../../types/api';
import { useAblationBench } from '../useAblationBench';
import { useDecisionPlayground } from '../useDecisionPlayground';
import { usePolicyWorkspace } from '../usePolicyWorkspace';

class InstantCompleteEventSource {
  readonly url: string;
  private listeners = new Map<string, Array<(ev: MessageEvent<string>) => void>>();
  onerror: ((ev: Event) => void) | null = null;

  constructor(url: string) {
    this.url = url;
    queueMicrotask(() => {
      const ev = new MessageEvent<string>('run_completed', {
        data: JSON.stringify({
          run_id: 'run_1',
          cache_hit: true,
          original_run_id: 'run_0',
          original_created_at: '2026-12-22T18:00:00+00:00',
        }),
        lastEventId: '2',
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

const PRESET: PolicyPreset = {
  preset_key: 'deal-desk',
  title: 'Deal Desk',
  domain_summary: 'Margin & discounting',
  clause_count: 18,
  policy_text: 'Margin < 60 rejects.',
  adversarial_cases: [{ label: 'Low Margin', description: '54%', payload: { margin: 54 } }],
};

const VERSION: PolicyVersionDetail = {
  id: 'ver_1',
  policy_id: 'pol_1',
  version_num: 1,
  status: 'CERTIFIED_SAFE',
  raw_text: 'Margin < 60 rejects.',
  clauses: [{ clause_id: 'C1', text: 'Margin < 60 rejects.', start_char: 0, end_char: 20, category: 'rule' }],
  ir: {
    policy_name: 'Deal Desk',
    outcomes: ['HARD_REJECT'],
    fields: [{ name: 'margin', field_type: 'real', description: 'Margin %', min_value: 0, max_value: 100, enum_values: null }],
    clauses: [{ clause_id: 'C1', text: 'Margin < 60 rejects.', start_char: 0, end_char: 20, category: 'rule' }],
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
    solver_latency_ms: 2.1,
  },
  redline_diffs: [],
  certificate: null,
  created_at: '2026-12-22T18:00:00+00:00',
};

const RUN_DETAIL: RunDetail = {
  id: 'run_1',
  policy_id: 'pol_1',
  policy_version_id: 'ver_1',
  mode: 'audit',
  status: 'completed',
  cache_hit: true,
  original_run_id: 'run_0',
  original_created_at: '2026-12-22T18:00:00+00:00',
  total_latency_ms: 14.0,
  total_tokens: 200,
  error_detail: null,
  started_at: '2026-12-22T18:05:00+00:00',
  finished_at: '2026-12-22T18:05:01+00:00',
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
  invariants_verified: [],
  z3_verified: true,
  proof_hash: 'f'.repeat(64),
  latency_ms: 1.8,
};

const ABLATION: AblationResponse = {
  policy_id: 'pol_1',
  policy_version_id: 'ver_1',
  results: [
    {
      label: 'Low Margin',
      payload: { margin: 54 },
      raw_llm: { decision: 'HARD_REJECT', reasoning: 'Below 60', latency_ms: 420, provider: 'gemini', model: 'gemini-2.5-flash', error: null },
      z3_engine: DECISION,
      agrees: true,
      speedup_ratio: 233.33,
    },
  ],
  summary: {
    total_cases: 1,
    agreement_count: 1,
    raw_llm_errors: 0,
    avg_raw_latency_ms: 420,
    avg_z3_latency_ms: 1.8,
    avg_speedup_ratio: 233.33,
  },
};

function makeMockClient(): ApiClient {
  return {
    baseUrl: 'https://axiomforge.example',
    getHealth: vi.fn(),
    listPresets: vi.fn().mockResolvedValue([PRESET]),
    startAudit: vi.fn().mockResolvedValue({
      run_id: 'run_1',
      policy_id: 'pol_1',
      status: 'completed',
      cache_hit: true,
      original_run_id: 'run_0',
      original_created_at: '2026-12-22T18:00:00+00:00',
    }),
    startRepair: vi.fn().mockRejectedValue(new ApiError(429, 'Rate limited', 12)),
    getRun: vi.fn().mockResolvedValue(RUN_DETAIL),
    getPolicyVersion: vi.fn().mockResolvedValue(VERSION),
    getCertificate: vi.fn(),
    decide: vi.fn().mockResolvedValue(DECISION),
    ablate: vi.fn().mockResolvedValue(ABLATION),
  };
}

describe('workspace, decision playground, and ablation hooks', () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it('loads presets, executes audit, surfaces cached provenance, and tracks 429 state', async () => {
    vi.stubGlobal('EventSource', InstantCompleteEventSource as unknown as typeof EventSource);
    const client = makeMockClient();
    const { result } = renderHook(() => usePolicyWorkspace(client));

    await waitFor(() => expect(result.current.presets).toHaveLength(1));

    await act(async () => {
      await result.current.runAudit();
    });
    await waitFor(() => expect(result.current.activeVersion?.id).toBe('ver_1'));
    expect(result.current.cacheHit).toBe(true);
    expect(result.current.originalRunId).toBe('run_0');

    await act(async () => {
      await result.current.runRepair();
    });
    expect(result.current.uiState).toBe('rate_limited');
    expect(result.current.retryAfterSeconds).toBe(12);
  });

  it('runs /decide with counterexample prefill and generates curl command', async () => {
    const client = makeMockClient();
    const { result } = renderHook(() => useDecisionPlayground(client, 'pol_1', VERSION));

    act(() => {
      result.current.loadCounterexample({ margin: 54 });
    });
    expect(result.current.curlCommand).toContain('"margin":54');

    await act(async () => {
      await result.current.evaluate();
    });
    expect(result.current.result?.decision).toBe('HARD_REJECT');
    expect(result.current.result?.z3_verified).toBe(true);
  });

  it('runs parallel ablation and stores aggregate results', async () => {
    const client = makeMockClient();
    const { result } = renderHook(() => useAblationBench(client, 'pol_1', VERSION));
    await act(async () => {
      await result.current.runAblation();
    });
    expect(result.current.ablation?.summary.agreement_count).toBe(1);
  });
});
