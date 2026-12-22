// frontend/src/types/__tests__/api.test.ts
import { describe, expect, it } from 'vitest';
import type {
  AblationResponse,
  AuditRunRequest,
  ByokCredentials,
  DecisionResult,
  HealthResponse,
  PolicyPreset,
  PolicyVersionDetail,
  RunDetail,
  RunStartResponse,
  RunStreamEvent,
  VerificationReport,
} from '../api';

describe('API TypeScript contract mirrors backend DTOs', () => {
  it('supports cache provenance fields and strict 4-proof verification reports', () => {
    const start: RunStartResponse = {
      run_id: 'run_123',
      policy_id: 'pol_123',
      status: 'completed',
      cache_hit: true,
      original_run_id: 'run_001',
      original_created_at: '2026-12-22T18:00:00+00:00',
    };
    const report: VerificationReport = {
      status: 'CERTIFIED_SAFE',
      is_certified_safe: true,
      contradictions: [],
      coverage_gaps: [],
      shadowed_rules: [],
      invariant_breaches: [],
      total_defects: 0,
      solver_version: '4.13.4',
      solver_latency_ms: 4.2,
    };
    const byok: ByokCredentials = { apiKey: '', provider: 'gemini' };
    const req: AuditRunRequest = { preset_key: 'deal-desk', force_fresh: true };
    const ev: RunStreamEvent = {
      seq: 1,
      event_type: 'run_completed',
      payload: { run_id: 'run_123', cache_hit: true },
    };
    const health: HealthResponse = {
      status: 'ok',
      z3_version: '4.13.4',
      db_ready: true,
      providers: { gemini_configured: true, groq_configured: false },
      cache_entries: 1,
    };
    const preset: PolicyPreset = {
      preset_key: 'deal-desk',
      title: 'Deal Desk',
      domain_summary: 'Summary',
      clause_count: 18,
      policy_text: 'Clause 1',
      adversarial_cases: [{ label: 'Case 1', description: 'Desc', payload: { margin: 54 } }],
    };
    const decision: DecisionResult = {
      decision: 'HARD_REJECT',
      status: 'DECIDED',
      winning_rule_id: 'R1',
      matched_rule_ids: ['R1'],
      source_clause_ids: ['C1'],
      source_clauses: [],
      invariants_verified: ['INV1'],
      z3_verified: true,
      proof_hash: 'a'.repeat(64),
      latency_ms: 2.1,
    };
    const detail: Pick<RunDetail, 'cache_hit' | 'original_run_id'> = {
      cache_hit: start.cache_hit,
      original_run_id: start.original_run_id,
    };
    const ver: Pick<PolicyVersionDetail, 'status'> = { status: 'CERTIFIED_SAFE' };
    const abl: Pick<AblationResponse, 'policy_id'> = { policy_id: 'pol_123' };

    expect(report.total_defects).toBe(0);
    expect(byok.provider).toBe('gemini');
    expect(req.force_fresh).toBe(true);
    expect(ev.seq).toBe(1);
    expect(health.db_ready).toBe(true);
    expect(preset.clause_count).toBe(18);
    expect(decision.z3_verified).toBe(true);
    expect(detail.cache_hit).toBe(true);
    expect(ver.status).toBe('CERTIFIED_SAFE');
    expect(abl.policy_id).toBe('pol_123');
  });
});
