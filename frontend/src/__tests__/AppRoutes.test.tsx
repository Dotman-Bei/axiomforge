// frontend/src/__tests__/AppRoutes.test.tsx
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { App } from '../App';
import type { ApiClient } from '../lib/apiClient';
import type {
  AblationResponse,
  DecisionResult,
  PolicyPreset,
  PolicyVersionDetail,
  RunDetail,
} from '../types/api';

class InstantEventSource {
  readonly url: string;
  private listeners = new Map<string, Array<(ev: MessageEvent<string>) => void>>();
  onerror: ((ev: Event) => void) | null = null;

  constructor(url: string) {
    this.url = url;
    queueMicrotask(() => {
      const ev = new MessageEvent<string>('run_completed', {
        data: JSON.stringify({
          run_id: 'run_10',
          cache_hit: false,
          original_run_id: null,
          original_created_at: null,
        }),
        lastEventId: '1',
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

const PRESETS: PolicyPreset[] = [
  {
    preset_key: 'deal-desk',
    title: 'Enterprise SaaS Deal-Desk',
    domain_summary: 'Gross margin governance',
    clause_count: 18,
    policy_text: 'Margin below 60 rejects.',
    adversarial_cases: [],
  },
  {
    preset_key: 'credit-underwriting',
    title: 'Commercial Credit Underwriting',
    domain_summary: 'Sanctions and FICO checks',
    clause_count: 15,
    policy_text: 'Sanctioned jurisdictions decline.',
    adversarial_cases: [],
  },
];

const VERSION: PolicyVersionDetail = {
  id: 'ver_10',
  policy_id: 'pol_10',
  version_num: 1,
  status: 'CERTIFIED_SAFE',
  raw_text: 'Margin below 60 rejects.',
  clauses: [{ clause_id: 'C1', text: 'Margin below 60 rejects.', start_char: 0, end_char: 24, category: 'rule' }],
  ir: {
    policy_name: 'Deal Desk',
    outcomes: ['HARD_REJECT', 'AUTO_APPROVE'],
    fields: [
      { name: 'gross_margin_pct', field_type: 'real', description: 'Gross margin %', min_value: 0, max_value: 100, enum_values: null },
      { name: 'vp_approved', field_type: 'bool', description: 'VP signoff', min_value: null, max_value: null, enum_values: null },
    ],
    clauses: [{ clause_id: 'C1', text: 'Margin below 60 rejects.', start_char: 0, end_char: 24, category: 'rule' }],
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
    solver_latency_ms: 2.0,
  },
  redline_diffs: [],
  certificate: null,
  created_at: '2026-12-22T18:00:00+00:00',
};

const RUN_DETAIL: RunDetail = {
  id: 'run_10',
  policy_id: 'pol_10',
  policy_version_id: 'ver_10',
  mode: 'audit',
  status: 'completed',
  cache_hit: false,
  original_run_id: null,
  original_created_at: null,
  total_latency_ms: 310,
  total_tokens: 450,
  error_detail: null,
  started_at: '2026-12-22T18:00:00+00:00',
  finished_at: '2026-12-22T18:00:01+00:00',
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
  invariants_verified: ['INV1'],
  z3_verified: true,
  proof_hash: 'e'.repeat(64),
  latency_ms: 1.9,
};

const ABLATION: AblationResponse = {
  policy_id: 'pol_10',
  policy_version_id: 'ver_10',
  results: [
    {
      label: 'Margin 59.99',
      payload: { gross_margin_pct: 59.99, vp_approved: false },
      raw_llm: {
        decision: 'AUTO_APPROVE',
        reasoning: 'Close to 60',
        latency_ms: 610,
        provider: 'gemini',
        model: 'gemini-2.5-flash',
        error: null,
      },
      z3_engine: DECISION,
      agrees: false,
      speedup_ratio: 321.05,
    },
  ],
  summary: {
    total_cases: 1,
    agreement_count: 0,
    raw_llm_errors: 0,
    avg_raw_latency_ms: 610,
    avg_z3_latency_ms: 1.9,
    avg_speedup_ratio: 321.05,
  },
};

function makeMockClient(): ApiClient {
  return {
    baseUrl: 'https://axiomforge.example',
    getHealth: vi.fn(),
    listPresets: vi.fn().mockResolvedValue(PRESETS),
    startAudit: vi.fn().mockResolvedValue({
      run_id: 'run_10',
      policy_id: 'pol_10',
      status: 'completed',
      cache_hit: false,
      original_run_id: null,
      original_created_at: null,
    }),
    startRepair: vi.fn(),
    getRun: vi.fn().mockResolvedValue(RUN_DETAIL),
    getPolicyVersion: vi.fn().mockResolvedValue(VERSION),
    getCertificate: vi.fn(),
    decide: vi.fn().mockResolvedValue(DECISION),
    ablate: vi.fn().mockResolvedValue(ABLATION),
  };
}

describe('App SPA routes (/ and /app) and full workbench wiring', () => {
  afterEach(() => {
    cleanup();
    vi.unstubAllGlobals();
    window.history.replaceState({}, '', '/');
  });

  it('navigates from / preset link to /app?preset=credit-underwriting, runs audit, /decide and /ablate', async () => {
    vi.stubGlobal('EventSource', InstantEventSource as unknown as typeof EventSource);
    const client = makeMockClient();
    window.history.replaceState({}, '', '/');

    render(<App client={client} />);
    expect(screen.getByRole('heading', { level: 1 }).textContent).toBe(
      'Enterprise policies that prove themselves safe.',
    );

    await waitFor(() =>
      expect(
        screen.getByRole('link', { name: /Commercial Credit Underwriting/i }),
      ).toBeTruthy(),
    );
    fireEvent.click(screen.getByRole('link', { name: /Commercial Credit Underwriting/i }));

    await waitFor(() => expect(window.location.pathname).toBe('/app'));
    await waitFor(() =>
      expect((screen.getByLabelText(/Policy Title/i) as HTMLInputElement).value).toBe(
        'Commercial Credit Underwriting',
      ),
    );

    fireEvent.click(screen.getByRole('button', { name: /^Audit Policy$/i }));
    await waitFor(() => expect(screen.getByLabelText(/gross_margin_pct/i)).toBeTruthy());

    fireEvent.click(screen.getByRole('button', { name: /Evaluate \(\/decide\)/i }));
    await waitFor(() => expect(screen.getByText(/HARD_REJECT/)).toBeTruthy());

    fireEvent.click(screen.getByRole('tab', { name: /Raw-LLM vs\. Z3 Ablation/i }));
    fireEvent.click(
      screen.getByRole('button', { name: /Run Raw-LLM vs\. Z3 Ablation/i }),
    );
    await waitFor(() => expect(screen.getAllByText(/321\.05x/)).toHaveLength(2));
  });
});
