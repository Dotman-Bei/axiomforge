import { describe, expect, it, vi } from 'vitest';
import { ApiError, createApiClient } from '../apiClient';
import { buildDecideCurl } from '../curlGenerator';
import { buildHighlightedSegments, summarizeScorecardDelta } from '../clauseHighlight';
import type { AtomicClause, VerificationReport } from '../../types/api';

describe('apiClient, curlGenerator, and clauseHighlight helpers', () => {
  it('sends BYOK headers only when key is non-empty and parses 429 Retry-After', async () => {
    const mockFetch = vi.fn<typeof fetch>();
    mockFetch.mockResolvedValueOnce(
      new Response(
        JSON.stringify({
          run_id: 'run_1',
          policy_id: 'pol_1',
          status: 'running',
          cache_hit: false,
          original_run_id: null,
          original_created_at: null,
        }),
        { status: 200, headers: { 'Content-Type': 'application/json' } },
      ),
    );
    mockFetch.mockResolvedValueOnce(
      new Response(JSON.stringify({ detail: 'Rate limit exceeded' }), {
        status: 429,
        headers: { 'Content-Type': 'application/json', 'Retry-After': '17' },
      }),
    );

    const client = createApiClient('https://axiomforge.example', mockFetch);
    const started = await client.startAudit(
      { preset_key: 'deal-desk' },
      { apiKey: 'byok_token_abc', provider: 'groq' },
    );
    expect(started.run_id).toBe('run_1');
    const firstInit = mockFetch.mock.calls[0]?.[1];
    const headers = new Headers(firstInit?.headers);
    expect(headers.get('X-LLM-API-Key')).toBe('byok_token_abc');
    expect(headers.get('X-LLM-Provider')).toBe('groq');

    await expect(client.startAudit({ preset_key: 'deal-desk' })).rejects.toMatchObject({
      name: 'ApiError',
      status: 429,
      retryAfterSeconds: 17,
    });
    expect(new ApiError(429, 'limit', 5).retryAfterSeconds).toBe(5);
  });

  it('generates clean copyable curl snippets', () => {
    const cmd = buildDecideCurl(
      'https://axiomforge.example/',
      'pol_42',
      { arr_usd: 250000, gross_margin_pct: 59.99 },
      'ver_2',
    );
    expect(cmd).toContain('https://axiomforge.example/api/v1/policies/pol_42/decide');
    expect(cmd).toContain('"version_id":"ver_2"');
    expect(cmd).toContain('"gross_margin_pct":59.99');
  });

  it('slices non-overlapping clause highlights and computes 4-class scorecard delta', () => {
    const raw = 'Intro. Clause A collides. Middle. Clause B rejects.';
    const clauses: AtomicClause[] = [
      { clause_id: 'C1', text: 'Clause A collides.', start_char: 7, end_char: 25, category: 'rule' },
      { clause_id: 'C2', text: 'Clause B rejects.', start_char: 34, end_char: 51, category: 'rule' },
    ];
    const segs = buildHighlightedSegments(raw, clauses, ['C2']);
    expect(segs.map((s) => s.text).join('')).toBe(raw);
    const active = segs.filter((s) => s.highlighted);
    expect(active).toHaveLength(1);
    expect(active[0]?.clauseId).toBe('C2');

    const before: VerificationReport = {
      status: 'UNSAFE',
      is_certified_safe: false,
      contradictions: [
        {
          defect_id: 'CONTRA-1',
          rule_ids: ['R1', 'R2'],
          outcomes: ['A', 'B'],
          priority: 50,
          unsat_core_rule_ids: ['R1', 'R2'],
          unsat_core_clause_ids: ['C1', 'C2'],
          counterexample: {},
          summary: 'Conflict',
        },
      ],
      coverage_gaps: [],
      shadowed_rules: [],
      invariant_breaches: [],
      total_defects: 1,
      solver_version: '4.13',
      solver_latency_ms: 3.1,
    };
    const after: VerificationReport = {
      ...before,
      status: 'CERTIFIED_SAFE',
      is_certified_safe: true,
      contradictions: [],
      total_defects: 0,
    };
    const delta = summarizeScorecardDelta(before, after);
    expect(delta.beforeTotal).toBe(1);
    expect(delta.afterTotal).toBe(0);
    expect(delta.resolvedContradictions).toBe(1);
    expect(delta.certifiedSafe).toBe(true);
  });
});
