// frontend/src/components/__tests__/VerificationAndMediation.test.tsx
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { VerificationInspector } from '../VerificationInspector';
import { MediationPanel } from '../MediationPanel';
import type {
  FormalProofCertificate,
  PolicyVersionDetail,
  VerificationReport,
} from '../../types/api';
import type { UseByokCredentialsResult } from '../../hooks/useByokCredentials';
import type { UsePolicyWorkspaceResult } from '../../hooks/usePolicyWorkspace';

const UNSAFE_REPORT: VerificationReport = {
  status: 'UNSAFE',
  is_certified_safe: false,
  contradictions: [
    {
      defect_id: 'CONTRA-1',
      rule_ids: ['R1', 'R2'],
      outcomes: ['AUTO_APPROVE', 'HARD_REJECT'],
      priority: 50,
      unsat_core_rule_ids: ['R1', 'R2'],
      unsat_core_clause_ids: ['C1', 'C2'],
      counterexample: { gross_margin_pct: 58.5, arr_usd: 250000 },
      summary: 'R1 and R2 collide at tier 50',
    },
  ],
  coverage_gaps: [
    {
      defect_id: 'GAP-1',
      counterexample: { gross_margin_pct: 61, arr_usd: 10000 },
      summary: 'No rule matches mid-tier margin',
    },
  ],
  shadowed_rules: [],
  invariant_breaches: [],
  total_defects: 2,
  solver_version: '4.13.4',
  solver_latency_ms: 4.1,
};

const CERTIFIED_REPORT: VerificationReport = {
  ...UNSAFE_REPORT,
  status: 'CERTIFIED_SAFE',
  is_certified_safe: true,
  contradictions: [],
  coverage_gaps: [],
  total_defects: 0,
};

const RAW_POLICY = 'Clause 1 approves high ARR. Clause 2 rejects margin under 60.';

const UNSAFE_VERSION: PolicyVersionDetail = {
  id: 'ver_1',
  policy_id: 'pol_1',
  version_num: 1,
  status: 'UNSAFE',
  raw_text: RAW_POLICY,
  clauses: [
    { clause_id: 'C1', text: 'Clause 1 approves high ARR.', start_char: 0, end_char: 27, category: 'rule' },
    { clause_id: 'C2', text: 'Clause 2 rejects margin under 60.', start_char: 28, end_char: 61, category: 'invariant' },
  ],
  ir: {
    policy_name: 'Deal Desk',
    outcomes: ['AUTO_APPROVE', 'HARD_REJECT'],
    fields: [],
    clauses: [],
    rules: [],
    invariants: [],
  },
  verification: UNSAFE_REPORT,
  redline_diffs: [],
  certificate: null,
  created_at: '2026-12-22T18:00:00+00:00',
};

const CERT: FormalProofCertificate = {
  certificate_id: 'cert_1',
  policy_id: 'pol_1',
  policy_version_id: 'ver_2',
  certified_at: '2026-12-22T18:05:00+00:00',
  ir_sha256: 'a'.repeat(64),
  solver_version: '4.13.4',
  before_summary: { total_defects: 2 },
  after_summary: { total_defects: 0 },
  z3_proof_summary: '0 defects across all 4 proof classes',
  redline_diffs: [],
};

const CERTIFIED_VERSION: PolicyVersionDetail = {
  ...UNSAFE_VERSION,
  id: 'ver_2',
  version_num: 2,
  status: 'CERTIFIED_SAFE',
  verification: CERTIFIED_REPORT,
  redline_diffs: [
    {
      clause_id: 'C2',
      action: 'modify',
      original_text: 'Clause 2 rejects margin under 60.',
      proposed_text: 'Priority 100: margin under 60 always rejects.',
      rationale: 'Elevates hard margin floor above tier 50',
      resolved_defect_ids: ['CONTRA-1'],
    },
  ],
  certificate: CERT,
};

function makeByok(): UseByokCredentialsResult {
  return {
    credentials: { apiKey: '', provider: 'gemini' },
    hasKey: false,
    setApiKey: vi.fn(),
    setProvider: vi.fn(),
    clear: vi.fn(),
  };
}

function makeWorkspace(overrides: Partial<UsePolicyWorkspaceResult> = {}): UsePolicyWorkspaceResult {
  return {
    uiState: 'unsafe_audited',
    presets: [],
    selectedPresetKey: 'deal-desk',
    title: 'Deal Desk',
    policyText: RAW_POLICY,
    forceFresh: false,
    injectFormalizerFault: false,
    injectPrimaryTimeout: false,
    activePolicyId: 'pol_1',
    activeRunId: 'run_1',
    activeRun: null,
    auditVersion: UNSAFE_VERSION,
    activeVersion: UNSAFE_VERSION,
    stream: {
      events: [],
      streamStatus: 'completed',
      cacheHit: false,
      originalRunId: null,
      originalCreatedAt: null,
      terminalError: null,
    },
    cacheHit: false,
    originalRunId: null,
    originalCreatedAt: null,
    errorMessage: null,
    retryAfterSeconds: null,
    selectPreset: vi.fn(),
    setTitle: vi.fn(),
    setPolicyText: vi.fn(),
    setForceFresh: vi.fn(),
    setInjectFormalizerFault: vi.fn(),
    setInjectPrimaryTimeout: vi.fn(),
    runAudit: vi.fn().mockResolvedValue(undefined),
    runRepair: vi.fn().mockResolvedValue(undefined),
    fetchCertificate: vi.fn().mockResolvedValue(CERT),
    ...overrides,
  };
}

describe('VerificationInspector and MediationPanel', () => {
  afterEach(() => {
    cleanup();
  });

  it('highlights verbatim source clauses and sends selected counterexample to Decision API', () => {
    const onSend = vi.fn();
    render(
      <VerificationInspector
        activeVersion={UNSAFE_VERSION}
        onSendCounterexample={onSend}
      />,
    );

    expect(screen.getByText('CONTRA-1')).toBeTruthy();
    expect(screen.getByText('Clause 1 approves high ARR.')).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: /Send to Decision API/i }));
    expect(onSend).toHaveBeenCalledWith({ gross_margin_pct: 58.5, arr_usd: 250000 });
  });

  it('enables Auto-Repair when UNSAFE and downloads FormalProofCertificate when CERTIFIED_SAFE', async () => {
    const unsafeWs = makeWorkspace();
    const byok = makeByok();
    const { rerender } = render(<MediationPanel workspace={unsafeWs} byok={byok} />);

    const repairBtn = screen.getByRole('button', { name: /Auto-Repair & Prove/i });
    expect((repairBtn as HTMLButtonElement).disabled).toBe(false);
    fireEvent.click(repairBtn);
    expect(unsafeWs.runRepair).toHaveBeenCalledTimes(1);

    const certifiedWs = makeWorkspace({
      uiState: 'certified_safe',
      auditVersion: UNSAFE_VERSION,
      activeVersion: CERTIFIED_VERSION,
    });
    rerender(<MediationPanel workspace={certifiedWs} byok={byok} />);

    expect(screen.getByText(/Priority 100: margin under 60 always rejects./)).toBeTruthy();
    const downloadBtn = screen.getByRole('button', {
      name: /Download Proof Certificate \(\.json\)/i,
    });
    expect((downloadBtn as HTMLButtonElement).disabled).toBe(false);
    fireEvent.click(downloadBtn);
    await waitFor(() => expect(certifiedWs.fetchCertificate).toHaveBeenCalledTimes(1));
  });
});
