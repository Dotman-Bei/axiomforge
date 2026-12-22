# Frontend Data Layer Implementation Plan

**Goal:** Build AxiomForge's headless, strictly typed TypeScript/React data layer — exact API/SSE TypeScript interfaces, fetch client with memory-only BYOK headers and `429 Retry-After` handling, pure `curl`/clause-highlight/scorecard helpers, SSE live stream hook, and workspace/decision/ablation hooks — ready for Step 1.5 (`frontend-taste`) to consume verbatim.
**Architecture:** A zero-styling headless data package under `frontend/src/{types,lib,hooks}/` built with TypeScript 5.8 (`strict: true`, zero `as any`), React 19 hooks, Vite 6, and Vitest + jsdom. All visual layout, palette, typography, CSS frameworks, and UI components are intentionally excluded from this plan and owned exclusively by Step 1.5 (`/frontend-taste`).
**Tech Stack:** Node 22+, npm 10+, React ^19.0.0, TypeScript ^5.8.2, Vite ^6.2.0, @vitejs/plugin-react ^4.3.4, Vitest ^3.0.9, @testing-library/react ^16.2.0, jsdom ^26.0.0
**Source spec:** docs/build/specs/2026-12-22-axiomforge-design.md

---

### Task 1: Scaffold headless Vite, React, TypeScript and Vitest frontend workspace

**Files:**
- Create: `frontend/package.json`
- Create: `frontend/tsconfig.json`
- Create: `frontend/vite.config.ts`
- Create: `frontend/vitest.config.ts`
- Test: `frontend/src/__tests__/setup.test.ts`

**Effort:** low
**Model tier:** fast
**Provides:** `frontend/package.json`

- [ ] **Step 1: Write the failing test**
      ```ts
      // frontend/src/__tests__/setup.test.ts
      import { describe, expect, it } from 'vitest';

      describe('frontend-data workspace scaffold', () => {
        it('runs TypeScript strict tests in jsdom', () => {
          expect(typeof window).toBe('object');
          expect(typeof document).toBe('object');
        });
      });
      ```
- [ ] **Step 2: Run to confirm it fails**
      Run: `npm --prefix frontend run test -- --run src/__tests__/setup.test.ts`
      Expected: FAIL — missing `frontend/package.json` or vitest not installed
- [ ] **Step 3: Minimal implementation**
      Create the four workspace config files below, then install dependencies via `npm --prefix frontend install`.
      `frontend/package.json`:
      ```json
      {
        "name": "axiomforge-frontend",
        "version": "0.1.0",
        "private": true,
        "type": "module",
        "scripts": {
          "dev": "vite",
          "build": "tsc --noEmit && vite build",
          "typecheck": "tsc --noEmit",
          "test": "vitest",
          "verify": "tsc --noEmit && vitest run"
        },
        "dependencies": {
          "react": "^19.0.0",
          "react-dom": "^19.0.0"
        },
        "devDependencies": {
          "@testing-library/react": "^16.2.0",
          "@types/react": "^19.0.8",
          "@types/react-dom": "^19.0.3",
          "@vitejs/plugin-react": "^4.3.4",
          "jsdom": "^26.0.0",
          "typescript": "^5.8.2",
          "vite": "^6.2.0",
          "vitest": "^3.0.9"
        }
      }
      ```
      `frontend/tsconfig.json`:
      ```json
      {
        "compilerOptions": {
          "target": "ES2022",
          "lib": ["ES2022", "DOM", "DOM.Iterable"],
          "module": "ESNext",
          "moduleResolution": "bundler",
          "jsx": "react-jsx",
          "strict": true,
          "noUnusedLocals": true,
          "noUnusedParameters": true,
          "noFallthroughCasesInSwitch": true,
          "skipLibCheck": true,
          "noEmit": true,
          "isolatedModules": true
        },
        "include": ["src", "vite.config.ts", "vitest.config.ts"]
      }
      ```
      ```ts
      // frontend/vite.config.ts
      import { defineConfig } from 'vite';
      import react from '@vitejs/plugin-react';

      export default defineConfig({
        plugins: [react()],
        server: {
          port: 5173,
          proxy: {
            '/api': 'http://127.0.0.1:8000',
            '/health': 'http://127.0.0.1:8000',
          },
        },
      });
      ```
      ```ts
      // frontend/vitest.config.ts
      import { defineConfig } from 'vitest/config';
      import react from '@vitejs/plugin-react';

      export default defineConfig({
        plugins: [react()],
        test: {
          environment: 'jsdom',
          globals: false,
        },
      });
      ```
- [ ] **Step 4: Run to confirm it passes**
      Run: `npm --prefix frontend run test -- --run src/__tests__/setup.test.ts`
      Expected: passed
- [ ] **Step 5: Commit (orchestrator-performed — executor skips this)**
      The orchestrator re-runs the gate, scope-checks the worktree against `Files:`, reviews the diff, and commits exactly those declared paths with the message below. Executors never touch git write commands. This message is the single authored source for `manifest.json`'s `commit` field — the two must match byte-for-byte.
      Message: `chore(frontend-data): scaffold headless Vite, React, TypeScript and Vitest workspace`

---

### Task 2: Define exact TypeScript API and SSE contract types

**Files:**
- Create: `frontend/src/types/api.ts`
- Test: `frontend/src/types/__tests__/api.test.ts`

**Depends on:** Task 1
**Effort:** medium
**Provides:** `ByokProvider`, `ProvidersStatus`, `PresetsResponse`, `RunStreamEventType`, `HealthResponse`, `PolicyPreset`, `AdversarialCase`, `AuditRunRequest`, `RepairRunRequest`, `RunStartResponse`, `RunCheckpoint`, `RunStreamEvent`, `RunDetail`, `DomainField`, `AtomicClause`, `PolicyRule`, `SafetyInvariant`, `PolicyIR`, `ContradictionDefect`, `CoverageGapDefect`, `ShadowedRuleDefect`, `InvariantBreachDefect`, `VerificationReport`, `ClauseRedlineDiff`, `FormalProofCertificate`, `PolicyVersionDetail`, `DecisionRequest`, `DecisionResult`, `AblationCaseInput`, `AblationCaseResult`, `AblationResponse`, `ByokCredentials`
**Requires:** `frontend/package.json`

- [ ] **Step 1: Write the failing test**
      ```ts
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
      ```
- [ ] **Step 2: Run to confirm it fails**
      Run: `npm --prefix frontend run test -- --run src/types/__tests__/api.test.ts`
      Expected: FAIL — cannot resolve `../api`
- [ ] **Step 3: Minimal implementation**
      ```ts
      // frontend/src/types/api.ts
      export type ByokProvider = 'gemini' | 'groq';

      export interface ByokCredentials {
        apiKey: string;
        provider: ByokProvider;
      }

      export interface ProvidersStatus {
        gemini_configured: boolean;
        groq_configured: boolean;
      }

      export interface HealthResponse {
        status: 'ok';
        z3_version: string;
        db_ready: boolean;
        providers: ProvidersStatus;
        cache_entries: number;
      }

      export interface AdversarialCase {
        label: string;
        description: string;
        payload: Record<string, unknown>;
      }

      export interface PolicyPreset {
        preset_key: string;
        title: string;
        domain_summary: string;
        clause_count: number;
        policy_text: string;
        adversarial_cases: AdversarialCase[];
      }

      export interface PresetsResponse {
        presets: PolicyPreset[];
      }

      export interface AuditRunRequest {
        preset_key?: string | null;
        title?: string | null;
        policy_text?: string | null;
        force_fresh?: boolean;
        inject_formalizer_fault?: boolean;
        inject_primary_timeout?: boolean;
      }

      export interface RepairRunRequest {
        policy_version_id: string;
        inject_primary_timeout?: boolean;
      }

      export type RunStatus = 'running' | 'completed' | 'failed';
      export type RunMode = 'audit' | 'repair';

      export interface RunStartResponse {
        run_id: string;
        policy_id: string;
        status: RunStatus;
        cache_hit: boolean;
        original_run_id: string | null;
        original_created_at: string | null;
      }

      export interface RunCheckpoint {
        id: string;
        node_name: string;
        attempt: number;
        status: string;
        input_data: Record<string, unknown>;
        output_data: Record<string, unknown>;
        provider: string | null;
        model: string | null;
        latency_ms: number;
        prompt_tokens: number;
        completion_tokens: number;
        error_detail: string | null;
        created_at: string;
      }

      export type RunStreamEventType =
        | 'node_started'
        | 'node_retry'
        | 'provider_fallback'
        | 'node_completed'
        | 'verification_complete'
        | 'run_completed'
        | 'run_failed';

      export interface RunStreamEvent {
        seq: number;
        event_type: RunStreamEventType;
        payload: Record<string, unknown>;
      }

      export interface DomainField {
        name: string;
        field_type: 'int' | 'real' | 'bool' | 'enum';
        description: string;
        min_value: number | null;
        max_value: number | null;
        enum_values: string[] | null;
      }

      export interface AtomicClause {
        clause_id: string;
        text: string;
        start_char: number;
        end_char: number;
        category: 'rule' | 'invariant' | 'definition' | 'exception';
      }

      export type Expr =
        | { kind: 'all_of'; items: Expr[] }
        | { kind: 'any_of'; items: Expr[] }
        | { kind: 'not'; item: Expr }
        | {
            kind: 'compare';
            field: string;
            op: '==' | '!=' | '<' | '<=' | '>' | '>=';
            value: number | boolean | string;
          }
        | { kind: 'in_set'; field: string; values: Array<number | string> };

      export interface PolicyRule {
        rule_id: string;
        name: string;
        source_clause_id: string;
        priority: number;
        condition: Expr;
        outcome: string;
        rationale: string;
      }

      export interface SafetyInvariant {
        invariant_id: string;
        name: string;
        description: string;
        source_clause_id: string | null;
        when: Expr;
        forbidden_outcomes: string[];
      }

      export interface PolicyIR {
        policy_name: string;
        outcomes: string[];
        fields: DomainField[];
        clauses: AtomicClause[];
        rules: PolicyRule[];
        invariants: SafetyInvariant[];
      }

      export interface ContradictionDefect {
        defect_id: string;
        rule_ids: string[];
        outcomes: string[];
        priority: number;
        unsat_core_rule_ids: string[];
        unsat_core_clause_ids: string[];
        counterexample: Record<string, unknown>;
        summary: string;
      }

      export interface CoverageGapDefect {
        defect_id: string;
        counterexample: Record<string, unknown>;
        summary: string;
      }

      export interface ShadowedRuleDefect {
        defect_id: string;
        rule_id: string;
        clause_id: string;
        reason: 'unsatisfiable_condition' | 'masked_by_higher_priority';
        masked_by_rule_ids: string[];
        summary: string;
      }

      export interface InvariantBreachDefect {
        defect_id: string;
        invariant_id: string;
        invariant_name: string;
        rule_id: string;
        clause_id: string;
        outcome: string;
        counterexample: Record<string, unknown>;
        summary: string;
      }

      export interface VerificationReport {
        status: 'CERTIFIED_SAFE' | 'UNSAFE';
        is_certified_safe: boolean;
        contradictions: ContradictionDefect[];
        coverage_gaps: CoverageGapDefect[];
        shadowed_rules: ShadowedRuleDefect[];
        invariant_breaches: InvariantBreachDefect[];
        total_defects: number;
        solver_version: string;
        solver_latency_ms: number;
      }

      export interface ClauseRedlineDiff {
        clause_id: string;
        action: 'modify' | 'add' | 'prune';
        original_text: string;
        proposed_text: string;
        rationale: string;
        resolved_defect_ids: string[];
      }

      export interface FormalProofCertificate {
        certificate_id: string;
        policy_id: string;
        policy_version_id: string;
        certified_at: string;
        ir_sha256: string;
        solver_version: string;
        before_summary: Record<string, number>;
        after_summary: Record<string, number>;
        z3_proof_summary: string;
        redline_diffs: ClauseRedlineDiff[];
      }

      export interface PolicyVersionDetail {
        id: string;
        policy_id: string;
        version_num: number;
        status: 'CERTIFIED_SAFE' | 'UNSAFE';
        raw_text: string;
        clauses: AtomicClause[];
        ir: PolicyIR;
        verification: VerificationReport;
        redline_diffs: ClauseRedlineDiff[];
        certificate: FormalProofCertificate | null;
        created_at: string;
      }

      export interface RunDetail {
        id: string;
        policy_id: string;
        policy_version_id: string | null;
        mode: RunMode;
        status: RunStatus;
        cache_hit: boolean;
        original_run_id: string | null;
        original_created_at: string | null;
        total_latency_ms: number;
        total_tokens: number;
        error_detail: string | null;
        started_at: string;
        finished_at: string | null;
        checkpoints: RunCheckpoint[];
        policy_version: PolicyVersionDetail | null;
      }

      export interface DecisionRequest {
        version_id?: string | null;
        payload: Record<string, unknown>;
      }

      export interface DecisionResult {
        decision: string;
        status: 'DECIDED' | 'UNDECIDABLE_GAP' | 'CONFLICT';
        winning_rule_id: string | null;
        matched_rule_ids: string[];
        source_clause_ids: string[];
        source_clauses: AtomicClause[];
        invariants_verified: string[];
        z3_verified: boolean;
        proof_hash: string;
        latency_ms: number;
      }

      export interface AblationCaseInput {
        label: string;
        payload: Record<string, unknown>;
      }

      export interface RawLlmOutcome {
        decision: string | null;
        reasoning: string;
        latency_ms: number;
        provider: string | null;
        model: string | null;
        error: string | null;
      }

      export interface AblationCaseResult {
        label: string;
        payload: Record<string, unknown>;
        raw_llm: RawLlmOutcome;
        z3_engine: DecisionResult;
        agrees: boolean;
        speedup_ratio: number | null;
      }

      export interface AblationSummary {
        total_cases: number;
        agreement_count: number;
        raw_llm_errors: number;
        avg_raw_latency_ms: number;
        avg_z3_latency_ms: number;
        avg_speedup_ratio: number | null;
      }

      export interface AblationResponse {
        policy_id: string;
        policy_version_id: string;
        results: AblationCaseResult[];
        summary: AblationSummary;
      }
      ```
- [ ] **Step 4: Run to confirm it passes**
      Run: `npm --prefix frontend run test -- --run src/types/__tests__/api.test.ts`
      Expected: passed
- [ ] **Step 5: Commit (orchestrator-performed — executor skips this)**
      The orchestrator re-runs the gate, scope-checks the worktree against `Files:`, reviews the diff, and commits exactly those declared paths with the message below. Executors never touch git write commands. This message is the single authored source for `manifest.json`'s `commit` field — the two must match byte-for-byte.
      Message: `feat(frontend-data): define strict TypeScript API and SSE contract types`

---

### Task 3: Implement typed API client, BYOK headers, curl generator and clause highlight helpers

**Files:**
- Create: `frontend/src/lib/apiClient.ts`
- Create: `frontend/src/lib/curlGenerator.ts`
- Create: `frontend/src/lib/clauseHighlight.ts`
- Test: `frontend/src/lib/__tests__/lib.test.ts`

**Depends on:** Task 2
**Effort:** medium
**Provides:** `ApiClient`, `ApiError`, `createApiClient(baseUrl?: string): ApiClient`, `buildDecideCurl(origin: string, policyId: string, payload: Record<string, unknown>, versionId?: string): string`, `TextSegment`, `ScorecardDelta`, `buildHighlightedSegments(rawText: string, clauses: AtomicClause[], activeClauseIds: string[]): TextSegment[]`, `summarizeScorecardDelta(before: VerificationReport, after: VerificationReport): ScorecardDelta`
**Requires:** `PresetsResponse`, `HealthResponse`, `PolicyPreset`, `AuditRunRequest`, `RepairRunRequest`, `RunStartResponse`, `RunDetail`, `PolicyVersionDetail`, `FormalProofCertificate`, `DecisionRequest`, `DecisionResult`, `AblationCaseInput`, `AblationResponse`, `ByokCredentials`, `AtomicClause`, `VerificationReport`

- [ ] **Step 1: Write the failing test**
      ```ts
      // frontend/src/lib/__tests__/lib.test.ts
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
      ```
- [ ] **Step 2: Run to confirm it fails**
      Run: `npm --prefix frontend run test -- --run src/lib/__tests__/lib.test.ts`
      Expected: FAIL — cannot resolve `../apiClient`
- [ ] **Step 3: Minimal implementation**
      ```ts
      // frontend/src/lib/apiClient.ts
      import type {
        AblationCaseInput,
        AblationResponse,
        AuditRunRequest,
        ByokCredentials,
        DecisionRequest,
        DecisionResult,
        FormalProofCertificate,
        HealthResponse,
        PolicyPreset,
        PolicyVersionDetail,
        PresetsResponse,
        RepairRunRequest,
        RunDetail,
        RunStartResponse,
      } from '../types/api';

      export class ApiError extends Error {
        readonly status: number;
        readonly retryAfterSeconds: number | null;

        constructor(status: number, message: string, retryAfterSeconds: number | null = null) {
          super(message);
          this.name = 'ApiError';
          this.status = status;
          this.retryAfterSeconds = retryAfterSeconds;
        }
      }

      export interface ApiClient {
        readonly baseUrl: string;
        getHealth(): Promise<HealthResponse>;
        listPresets(): Promise<PolicyPreset[]>;
        startAudit(req: AuditRunRequest, byok?: ByokCredentials | null): Promise<RunStartResponse>;
        startRepair(req: RepairRunRequest, byok?: ByokCredentials | null): Promise<RunStartResponse>;
        getRun(runId: string): Promise<RunDetail>;
        getPolicyVersion(policyId: string, versionId: string): Promise<PolicyVersionDetail>;
        getCertificate(policyId: string, versionId: string): Promise<FormalProofCertificate>;
        decide(policyId: string, req: DecisionRequest): Promise<DecisionResult>;
        ablate(
          policyId: string,
          req: { version_id?: string | null; cases?: AblationCaseInput[] | null },
          byok?: ByokCredentials | null,
        ): Promise<AblationResponse>;
      }

      function normalizeBaseUrl(baseUrl: string): string {
        return baseUrl.replace(/\/+$/, '');
      }

      function buildHeaders(byok?: ByokCredentials | null, hasBody = false): Record<string, string> {
        const headers: Record<string, string> = {};
        if (hasBody) {
          headers['Content-Type'] = 'application/json';
        }
        const trimmedKey = byok?.apiKey.trim() ?? '';
        if (trimmedKey.length > 0) {
          headers['X-LLM-API-Key'] = trimmedKey;
          headers['X-LLM-Provider'] = byok?.provider ?? 'gemini';
        }
        return headers;
      }

      async function parseError(resp: Response): Promise<ApiError> {
        const retryHeader = resp.headers.get('Retry-After');
        const parsedRetry = retryHeader ? Number.parseInt(retryHeader, 10) : Number.NaN;
        const retryAfter = Number.isFinite(parsedRetry) && parsedRetry > 0 ? parsedRetry : null;
        let message = `Request failed with HTTP ${resp.status}`;
        try {
          const data: unknown = await resp.json();
          if (typeof data === 'object' && data !== null && 'detail' in data) {
            const detail = (data as { detail: unknown }).detail;
            if (typeof detail === 'string') {
              message = detail;
            } else if (Array.isArray(detail)) {
              message = detail
                .map((item) =>
                  typeof item === 'object' && item !== null && 'msg' in item
                    ? String((item as { msg: unknown }).msg)
                    : String(item),
                )
                .join('; ');
            }
          }
        } catch {
          // Keep fallback status message when response body is not JSON
        }
        return new ApiError(resp.status, message, retryAfter);
      }

      export function createApiClient(
        baseUrl = '',
        fetchImpl: typeof fetch = (...args) => fetch(...args),
      ): ApiClient {
        const root = normalizeBaseUrl(baseUrl);

        async function requestJson<T>(
          path: string,
          init: RequestInit = {},
        ): Promise<T> {
          const resp = await fetchImpl(`${root}${path}`, init);
          if (!resp.ok) {
            throw await parseError(resp);
          }
          return (await resp.json()) as T;
        }

        return {
          baseUrl: root,
          getHealth: () => requestJson<HealthResponse>('/health'),
          listPresets: async () => {
            const data = await requestJson<PresetsResponse>('/api/v1/presets');
            return data.presets;
          },
          startAudit: (req, byok) =>
            requestJson<RunStartResponse>('/api/v1/runs/audit', {
              method: 'POST',
              headers: buildHeaders(byok, true),
              body: JSON.stringify(req),
            }),
          startRepair: (req, byok) =>
            requestJson<RunStartResponse>('/api/v1/runs/repair', {
              method: 'POST',
              headers: buildHeaders(byok, true),
              body: JSON.stringify(req),
            }),
          getRun: (runId) => requestJson<RunDetail>(`/api/v1/runs/${encodeURIComponent(runId)}`),
          getPolicyVersion: (policyId, versionId) =>
            requestJson<PolicyVersionDetail>(
              `/api/v1/policies/${encodeURIComponent(policyId)}/versions/${encodeURIComponent(versionId)}`,
            ),
          getCertificate: (policyId, versionId) =>
            requestJson<FormalProofCertificate>(
              `/api/v1/policies/${encodeURIComponent(policyId)}/versions/${encodeURIComponent(versionId)}/certificate`,
            ),
          decide: (policyId, req) =>
            requestJson<DecisionResult>(`/api/v1/policies/${encodeURIComponent(policyId)}/decide`, {
              method: 'POST',
              headers: buildHeaders(null, true),
              body: JSON.stringify(req),
            }),
          ablate: (policyId, req, byok) =>
            requestJson<AblationResponse>(`/api/v1/policies/${encodeURIComponent(policyId)}/ablate`, {
              method: 'POST',
              headers: buildHeaders(byok, true),
              body: JSON.stringify(req),
            }),
        };
      }
      ```
      ```ts
      // frontend/src/lib/curlGenerator.ts
      export function buildDecideCurl(
        origin: string,
        policyId: string,
        payload: Record<string, unknown>,
        versionId?: string,
      ): string {
        const cleanOrigin = origin.replace(/\/+$/, '');
        const body: Record<string, unknown> = versionId
          ? { version_id: versionId, payload }
          : { payload };
        const escapedJson = JSON.stringify(body).replace(/'/g, "'\\''");
        return `curl -sS -X POST '${cleanOrigin}/api/v1/policies/${encodeURIComponent(policyId)}/decide' -H 'Content-Type: application/json' -d '${escapedJson}'`;
      }
      ```
      ```ts
      // frontend/src/lib/clauseHighlight.ts
      import type { AtomicClause, VerificationReport } from '../types/api';

      export interface TextSegment {
        text: string;
        highlighted: boolean;
        clauseId: string | null;
      }

      export interface ScorecardDelta {
        beforeTotal: number;
        afterTotal: number;
        resolvedContradictions: number;
        resolvedCoverageGaps: number;
        resolvedShadowedRules: number;
        resolvedInvariantBreaches: number;
        certifiedSafe: boolean;
      }

      export function buildHighlightedSegments(
        rawText: string,
        clauses: AtomicClause[],
        activeClauseIds: string[],
      ): TextSegment[] {
        if (!rawText) {
          return [];
        }
        const activeSet = new Set(activeClauseIds);
        const spans = clauses
          .filter(
            (c) =>
              activeSet.has(c.clause_id) &&
              c.start_char >= 0 &&
              c.end_char > c.start_char &&
              c.end_char <= rawText.length,
          )
          .sort((a, b) => a.start_char - b.start_char);

        if (spans.length === 0) {
          return [{ text: rawText, highlighted: false, clauseId: null }];
        }

        const segments: TextSegment[] = [];
        let cursor = 0;
        for (const span of spans) {
          if (span.start_char < cursor) {
            continue;
          }
          if (span.start_char > cursor) {
            segments.push({
              text: rawText.slice(cursor, span.start_char),
              highlighted: false,
              clauseId: null,
            });
          }
          segments.push({
            text: rawText.slice(span.start_char, span.end_char),
            highlighted: true,
            clauseId: span.clause_id,
          });
          cursor = span.end_char;
        }
        if (cursor < rawText.length) {
          segments.push({
            text: rawText.slice(cursor),
            highlighted: false,
            clauseId: null,
          });
        }
        return segments;
      }

      export function summarizeScorecardDelta(
        before: VerificationReport,
        after: VerificationReport,
      ): ScorecardDelta {
        return {
          beforeTotal: before.total_defects,
          afterTotal: after.total_defects,
          resolvedContradictions: Math.max(0, before.contradictions.length - after.contradictions.length),
          resolvedCoverageGaps: Math.max(0, before.coverage_gaps.length - after.coverage_gaps.length),
          resolvedShadowedRules: Math.max(0, before.shadowed_rules.length - after.shadowed_rules.length),
          resolvedInvariantBreaches: Math.max(
            0,
            before.invariant_breaches.length - after.invariant_breaches.length,
          ),
          certifiedSafe: after.is_certified_safe,
        };
      }
      ```
- [ ] **Step 4: Run to confirm it passes**
      Run: `npm --prefix frontend run test -- --run src/lib/__tests__/lib.test.ts`
      Expected: passed
- [ ] **Step 5: Commit (orchestrator-performed — executor skips this)**
      The orchestrator re-runs the gate, scope-checks the worktree against `Files:`, reviews the diff, and commits exactly those declared paths with the message below. Executors never touch git write commands. This message is the single authored source for `manifest.json`'s `commit` field — the two must match byte-for-byte.
      Message: `feat(frontend-data): implement API client, curl generator and clause highlight helpers`

---

### Task 4: Implement memory-only BYOK and live SSE stream hooks

**Files:**
- Create: `frontend/src/hooks/useByokCredentials.ts`
- Create: `frontend/src/hooks/useRunStream.ts`
- Test: `frontend/src/hooks/__tests__/streamAndByok.test.ts`

**Depends on:** Task 2
**Effort:** high
**Provides:** `UseByokCredentialsResult`, `useByokCredentials(): UseByokCredentialsResult`, `UseRunStreamResult`, `useRunStream(runId: string | null, baseUrl?: string): UseRunStreamResult`
**Requires:** `ByokProvider`, `ByokCredentials`, `RunStreamEvent`, `RunStreamEventType`

- [ ] **Step 1: Write the failing test**
      ```ts
      // frontend/src/hooks/__tests__/streamAndByok.test.ts
      import { act, renderHook } from '@testing-library/react';
      import { afterEach, describe, expect, it, vi } from 'vitest';
      import { useByokCredentials } from '../useByokCredentials';
      import { useRunStream } from '../useRunStream';

      class FakeEventSource {
        static instances: FakeEventSource[] = [];
        readonly url: string;
        closed = false;
        private listeners = new Map<string, Array<(ev: MessageEvent<string>) => void>>();
        onerror: ((ev: Event) => void) | null = null;

        constructor(url: string) {
          this.url = url;
          FakeEventSource.instances.push(this);
        }

        addEventListener(type: string, cb: (ev: MessageEvent<string>) => void): void {
          const list = this.listeners.get(type) ?? [];
          list.push(cb);
          this.listeners.set(type, list);
        }

        emit(type: string, data: Record<string, unknown>, lastEventId = '1'): void {
          const event = new MessageEvent<string>(type, {
            data: JSON.stringify(data),
            lastEventId,
          });
          for (const cb of this.listeners.get(type) ?? []) {
            cb(event);
          }
        }

        close(): void {
          this.closed = true;
        }
      }

      describe('useByokCredentials and useRunStream', () => {
        afterEach(() => {
          FakeEventSource.instances = [];
          vi.unstubAllGlobals();
        });

        it('keeps BYOK credentials strictly in React memory without touching web storage', () => {
          const lsSpy = vi.spyOn(Storage.prototype, 'setItem');
          const { result } = renderHook(() => useByokCredentials());
          expect(result.current.hasKey).toBe(false);

          act(() => {
            result.current.setApiKey('secret_memory_only');
            result.current.setProvider('groq');
          });
          expect(result.current.hasKey).toBe(true);
          expect(result.current.credentials).toEqual({
            apiKey: 'secret_memory_only',
            provider: 'groq',
          });
          expect(lsSpy).not.toHaveBeenCalled();

          act(() => {
            result.current.clear();
          });
          expect(result.current.hasKey).toBe(false);
          lsSpy.mockRestore();
        });

        it('reduces SSE run events, captures cache provenance, and closes on terminal event', () => {
          vi.stubGlobal('EventSource', FakeEventSource as unknown as typeof EventSource);
          const { result } = renderHook(() => useRunStream('run_42', 'https://api.example'));
          expect(FakeEventSource.instances).toHaveLength(1);
          expect(FakeEventSource.instances[0]?.url).toBe('https://api.example/api/v1/runs/run_42/stream');

          act(() => {
            FakeEventSource.instances[0]?.emit('node_started', { node: 'ClauseExtractor', attempt: 1 }, '1');
            FakeEventSource.instances[0]?.emit(
              'run_completed',
              {
                run_id: 'run_42',
                cache_hit: true,
                original_run_id: 'run_01',
                original_created_at: '2026-12-22T18:00:00+00:00',
              },
              '2',
            );
          });

          expect(result.current.events).toHaveLength(2);
          expect(result.current.streamStatus).toBe('completed');
          expect(result.current.cacheHit).toBe(true);
          expect(result.current.originalRunId).toBe('run_01');
          expect(FakeEventSource.instances[0]?.closed).toBe(true);
        });
      });
      ```
- [ ] **Step 2: Run to confirm it fails**
      Run: `npm --prefix frontend run test -- --run src/hooks/__tests__/streamAndByok.test.ts`
      Expected: FAIL — cannot resolve `../useByokCredentials`
- [ ] **Step 3: Minimal implementation**
      ```ts
      // frontend/src/hooks/useByokCredentials.ts
      import { useCallback, useMemo, useState } from 'react';
      import type { ByokCredentials, ByokProvider } from '../types/api';

      export interface UseByokCredentialsResult {
        credentials: ByokCredentials;
        hasKey: boolean;
        setApiKey: (apiKey: string) => void;
        setProvider: (provider: ByokProvider) => void;
        clear: () => void;
      }

      export function useByokCredentials(): UseByokCredentialsResult {
        const [apiKey, setApiKeyState] = useState<string>('');
        const [provider, setProviderState] = useState<ByokProvider>('gemini');

        const setApiKey = useCallback((next: string) => {
          setApiKeyState(next);
        }, []);

        const setProvider = useCallback((next: ByokProvider) => {
          setProviderState(next);
        }, []);

        const clear = useCallback(() => {
          setApiKeyState('');
          setProviderState('gemini');
        }, []);

        const credentials = useMemo<ByokCredentials>(
          () => ({ apiKey, provider }),
          [apiKey, provider],
        );

        return {
          credentials,
          hasKey: apiKey.trim().length > 0,
          setApiKey,
          setProvider,
          clear,
        };
      }
      ```
      ```ts
      // frontend/src/hooks/useRunStream.ts
      import { useEffect, useState } from 'react';
      import type { RunStreamEvent, RunStreamEventType } from '../types/api';

      export type StreamLifecycleStatus = 'idle' | 'streaming' | 'completed' | 'failed';

      export interface UseRunStreamResult {
        events: RunStreamEvent[];
        streamStatus: StreamLifecycleStatus;
        cacheHit: boolean;
        originalRunId: string | null;
        originalCreatedAt: string | null;
        terminalError: string | null;
      }

      const NAMED_EVENTS: readonly RunStreamEventType[] = [
        'node_started',
        'node_retry',
        'provider_fallback',
        'node_completed',
        'verification_complete',
        'run_completed',
        'run_failed',
      ];

      export function useRunStream(runId: string | null, baseUrl = ''): UseRunStreamResult {
        const [events, setEvents] = useState<RunStreamEvent[]>([]);
        const [streamStatus, setStreamStatus] = useState<StreamLifecycleStatus>('idle');
        const [cacheHit, setCacheHit] = useState<boolean>(false);
        const [originalRunId, setOriginalRunId] = useState<string | null>(null);
        const [originalCreatedAt, setOriginalCreatedAt] = useState<string | null>(null);
        const [terminalError, setTerminalError] = useState<string | null>(null);

        useEffect(() => {
          if (!runId) {
            setEvents([]);
            setStreamStatus('idle');
            setCacheHit(false);
            setOriginalRunId(null);
            setOriginalCreatedAt(null);
            setTerminalError(null);
            return;
          }

          setEvents([]);
          setStreamStatus('streaming');
          setCacheHit(false);
          setOriginalRunId(null);
          setOriginalCreatedAt(null);
          setTerminalError(null);

          const root = baseUrl.replace(/\/+$/, '');
          const es = new EventSource(`${root}/api/v1/runs/${encodeURIComponent(runId)}/stream`);
          let terminated = false;

          for (const eventType of NAMED_EVENTS) {
            es.addEventListener(eventType, (rawEvent) => {
              const msg = rawEvent as MessageEvent<string>;
              let parsed: Record<string, unknown> = {};
              try {
                const candidate: unknown = JSON.parse(msg.data);
                if (typeof candidate === 'object' && candidate !== null) {
                  parsed = candidate as Record<string, unknown>;
                }
              } catch {
                parsed = { raw: msg.data };
              }
              const parsedSeq = Number.parseInt(msg.lastEventId, 10);
              const seq = Number.isFinite(parsedSeq) ? parsedSeq : 0;

              setEvents((prev) => [...prev, { seq, event_type: eventType, payload: parsed }]);

              if (eventType === 'run_completed') {
                terminated = true;
                setStreamStatus('completed');
                setCacheHit(Boolean(parsed.cache_hit));
                setOriginalRunId(typeof parsed.original_run_id === 'string' ? parsed.original_run_id : null);
                setOriginalCreatedAt(
                  typeof parsed.original_created_at === 'string' ? parsed.original_created_at : null,
                );
                es.close();
              } else if (eventType === 'run_failed') {
                terminated = true;
                setStreamStatus('failed');
                setTerminalError(
                  typeof parsed.error_detail === 'string' ? parsed.error_detail : 'Run failed',
                );
                es.close();
              }
            });
          }

          es.onerror = () => {
            if (!terminated) {
              setStreamStatus('failed');
              setTerminalError('Live stream disconnected before run completion.');
              es.close();
            }
          };

          return () => {
            terminated = true;
            es.close();
          };
        }, [runId, baseUrl]);

        return {
          events,
          streamStatus,
          cacheHit,
          originalRunId,
          originalCreatedAt,
          terminalError,
        };
      }
      ```
- [ ] **Step 4: Run to confirm it passes**
      Run: `npm --prefix frontend run test -- --run src/hooks/__tests__/streamAndByok.test.ts`
      Expected: passed
- [ ] **Step 5: Commit (orchestrator-performed — executor skips this)**
      The orchestrator re-runs the gate, scope-checks the worktree against `Files:`, reviews the diff, and commits exactly those declared paths with the message below. Executors never touch git write commands. This message is the single authored source for `manifest.json`'s `commit` field — the two must match byte-for-byte.
      Message: `feat(frontend-data): implement memory-only BYOK and live SSE stream hooks`

---

### Task 5: Implement policy workspace, decision playground and ablation bench hooks

**Files:**
- Create: `frontend/src/hooks/usePolicyWorkspace.ts`
- Create: `frontend/src/hooks/useDecisionPlayground.ts`
- Create: `frontend/src/hooks/useAblationBench.ts`
- Test: `frontend/src/hooks/__tests__/workspaceHooks.test.ts`

**Depends on:** Task 3, Task 4
**Effort:** high
**Provides:** `UsePolicyWorkspaceResult`, `usePolicyWorkspace(client: ApiClient): UsePolicyWorkspaceResult`, `UseDecisionPlaygroundResult`, `useDecisionPlayground(client: ApiClient, policyId: string | null, activeVersion: PolicyVersionDetail | null): UseDecisionPlaygroundResult`, `UseAblationBenchResult`, `useAblationBench(client: ApiClient, policyId: string | null, activeVersion: PolicyVersionDetail | null): UseAblationBenchResult`
**Requires:** `ApiClient`, `ApiError`, `buildDecideCurl(origin: string, policyId: string, payload: Record<string, unknown>, versionId?: string): string`, `UseRunStreamResult`, `useRunStream(runId: string | null, baseUrl?: string): UseRunStreamResult`, `DomainField`, `PolicyPreset`, `RunDetail`, `PolicyVersionDetail`, `FormalProofCertificate`, `DecisionResult`, `AblationResponse`, `AblationCaseInput`, `ByokCredentials`

- [ ] **Step 1: Write the failing test**
      ```ts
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
      ```
- [ ] **Step 2: Run to confirm it fails**
      Run: `npm --prefix frontend run test -- --run src/hooks/__tests__/workspaceHooks.test.ts`
      Expected: FAIL — cannot resolve `../usePolicyWorkspace`
- [ ] **Step 3: Minimal implementation**
      ```ts
      // frontend/src/hooks/usePolicyWorkspace.ts
      import { useCallback, useEffect, useMemo, useState } from 'react';
      import { ApiError } from '../lib/apiClient';
      import type { ApiClient } from '../lib/apiClient';
      import type {
        ByokCredentials,
        FormalProofCertificate,
        PolicyPreset,
        PolicyVersionDetail,
        RunDetail,
      } from '../types/api';
      import { useRunStream } from './useRunStream';
      import type { UseRunStreamResult } from './useRunStream';

      export type WorkspaceUiState =
        | 'idle'
        | 'streaming'
        | 'cached_replay'
        | 'unsafe_audited'
        | 'repairing'
        | 'certified_safe'
        | 'rate_limited'
        | 'error';

      export interface UsePolicyWorkspaceResult {
        uiState: WorkspaceUiState;
        presets: PolicyPreset[];
        selectedPresetKey: string | null;
        title: string;
        policyText: string;
        forceFresh: boolean;
        injectFormalizerFault: boolean;
        injectPrimaryTimeout: boolean;
        activePolicyId: string | null;
        activeRunId: string | null;
        activeRun: RunDetail | null;
        auditVersion: PolicyVersionDetail | null;
        activeVersion: PolicyVersionDetail | null;
        stream: UseRunStreamResult;
        cacheHit: boolean;
        originalRunId: string | null;
        originalCreatedAt: string | null;
        errorMessage: string | null;
        retryAfterSeconds: number | null;
        selectPreset: (presetKey: string) => void;
        setTitle: (title: string) => void;
        setPolicyText: (text: string) => void;
        setForceFresh: (val: boolean) => void;
        setInjectFormalizerFault: (val: boolean) => void;
        setInjectPrimaryTimeout: (val: boolean) => void;
        runAudit: (opts?: { forceFreshOverride?: boolean; byok?: ByokCredentials | null }) => Promise<void>;
        runRepair: (byok?: ByokCredentials | null) => Promise<void>;
        fetchCertificate: () => Promise<FormalProofCertificate | null>;
      }

      export function usePolicyWorkspace(client: ApiClient): UsePolicyWorkspaceResult {
        const [presets, setPresets] = useState<PolicyPreset[]>([]);
        const [selectedPresetKey, setSelectedPresetKey] = useState<string | null>(null);
        const [title, setTitle] = useState<string>('');
        const [policyText, setPolicyText] = useState<string>('');
        const [forceFresh, setForceFresh] = useState<boolean>(false);
        const [injectFormalizerFault, setInjectFormalizerFault] = useState<boolean>(false);
        const [injectPrimaryTimeout, setInjectPrimaryTimeout] = useState<boolean>(false);

        const [activePolicyId, setActivePolicyId] = useState<string | null>(null);
        const [activeRunId, setActiveRunId] = useState<string | null>(null);
        const [activeMode, setActiveMode] = useState<'audit' | 'repair' | null>(null);
        const [activeRun, setActiveRun] = useState<RunDetail | null>(null);
        const [auditVersion, setAuditVersion] = useState<PolicyVersionDetail | null>(null);
        const [activeVersion, setActiveVersion] = useState<PolicyVersionDetail | null>(null);
        const [cacheHit, setCacheHit] = useState<boolean>(false);
        const [originalRunId, setOriginalRunId] = useState<string | null>(null);
        const [originalCreatedAt, setOriginalCreatedAt] = useState<string | null>(null);
        const [errorMessage, setErrorMessage] = useState<string | null>(null);
        const [retryAfterSeconds, setRetryAfterSeconds] = useState<number | null>(null);

        const stream = useRunStream(activeRunId, client.baseUrl);

        useEffect(() => {
          let cancelled = false;
          void client
            .listPresets()
            .then((items) => {
              if (cancelled) return;
              setPresets(items);
              if (items.length > 0 && !selectedPresetKey && !policyText) {
                const first = items[0];
                setSelectedPresetKey(first.preset_key);
                setTitle(first.title);
                setPolicyText(first.policy_text);
              }
            })
            .catch((err: unknown) => {
              if (!cancelled) {
                setErrorMessage(err instanceof Error ? err.message : 'Failed to load policy presets');
              }
            });
          return () => {
            cancelled = true;
          };
        }, [client]);

        useEffect(() => {
          if (!activeRunId) return;
          if (stream.streamStatus !== 'completed' && stream.streamStatus !== 'failed') return;

          let cancelled = false;
          void client
            .getRun(activeRunId)
            .then((detail) => {
              if (cancelled) return;
              setActiveRun(detail);
              setCacheHit(detail.cache_hit);
              setOriginalRunId(detail.original_run_id);
              setOriginalCreatedAt(detail.original_created_at);
              if (detail.policy_version) {
                setActiveVersion(detail.policy_version);
                if (detail.mode === 'audit') {
                  setAuditVersion(detail.policy_version);
                }
              }
              if (detail.status === 'failed') {
                setErrorMessage(detail.error_detail ?? stream.terminalError ?? 'Run failed');
              }
            })
            .catch((err: unknown) => {
              if (!cancelled) {
                setErrorMessage(err instanceof Error ? err.message : 'Failed to fetch completed run');
              }
            });
          return () => {
            cancelled = true;
          };
        }, [activeRunId, stream.streamStatus, stream.terminalError, client]);

        const selectPreset = useCallback(
          (presetKey: string) => {
            const match = presets.find((p) => p.preset_key === presetKey);
            if (!match) return;
            setSelectedPresetKey(match.preset_key);
            setTitle(match.title);
            setPolicyText(match.policy_text);
            setErrorMessage(null);
            setRetryAfterSeconds(null);
          },
          [presets],
        );

        const handleApiFailure = useCallback((err: unknown) => {
          if (err instanceof ApiError && err.status === 429) {
            setRetryAfterSeconds(err.retryAfterSeconds ?? 10);
            setErrorMessage(err.message);
            return;
          }
          setRetryAfterSeconds(null);
          setErrorMessage(err instanceof Error ? err.message : 'Unexpected API error');
        }, []);

        const runAudit = useCallback(
          async (opts?: { forceFreshOverride?: boolean; byok?: ByokCredentials | null }) => {
            setErrorMessage(null);
            setRetryAfterSeconds(null);
            setActiveMode('audit');
            try {
              const res = await client.startAudit(
                {
                  preset_key: selectedPresetKey,
                  title,
                  policy_text: policyText,
                  force_fresh: opts?.forceFreshOverride ?? forceFresh,
                  inject_formalizer_fault: injectFormalizerFault,
                  inject_primary_timeout: injectPrimaryTimeout,
                },
                opts?.byok,
              );
              setActivePolicyId(res.policy_id);
              setActiveRunId(res.run_id);
              setCacheHit(res.cache_hit);
              setOriginalRunId(res.original_run_id);
              setOriginalCreatedAt(res.original_created_at);
            } catch (err: unknown) {
              handleApiFailure(err);
            }
          },
          [
            client,
            selectedPresetKey,
            title,
            policyText,
            forceFresh,
            injectFormalizerFault,
            injectPrimaryTimeout,
            handleApiFailure,
          ],
        );

        const runRepair = useCallback(
          async (byok?: ByokCredentials | null) => {
            if (!activeVersion) return;
            setErrorMessage(null);
            setRetryAfterSeconds(null);
            setActiveMode('repair');
            try {
              const res = await client.startRepair(
                {
                  policy_version_id: activeVersion.id,
                  inject_primary_timeout: injectPrimaryTimeout,
                },
                byok,
              );
              setActivePolicyId(res.policy_id);
              setActiveRunId(res.run_id);
              setCacheHit(false);
              setOriginalRunId(null);
              setOriginalCreatedAt(null);
            } catch (err: unknown) {
              handleApiFailure(err);
            }
          },
          [client, activeVersion, injectPrimaryTimeout, handleApiFailure],
        );

        const fetchCertificate = useCallback(async (): Promise<FormalProofCertificate | null> => {
          if (!activePolicyId || !activeVersion || activeVersion.status !== 'CERTIFIED_SAFE') {
            return null;
          }
          return client.getCertificate(activePolicyId, activeVersion.id);
        }, [client, activePolicyId, activeVersion]);

        const uiState = useMemo<WorkspaceUiState>(() => {
          if (retryAfterSeconds !== null) return 'rate_limited';
          if (errorMessage) return 'error';
          if (stream.streamStatus === 'streaming') {
            return activeMode === 'repair' ? 'repairing' : 'streaming';
          }
          if (activeVersion) {
            if (activeVersion.status === 'CERTIFIED_SAFE') return 'certified_safe';
            if (cacheHit) return 'cached_replay';
            return 'unsafe_audited';
          }
          return 'idle';
        }, [retryAfterSeconds, errorMessage, stream.streamStatus, activeMode, activeVersion, cacheHit]);

        return {
          uiState,
          presets,
          selectedPresetKey,
          title,
          policyText,
          forceFresh,
          injectFormalizerFault,
          injectPrimaryTimeout,
          activePolicyId,
          activeRunId,
          activeRun,
          auditVersion,
          activeVersion,
          stream,
          cacheHit,
          originalRunId,
          originalCreatedAt,
          errorMessage,
          retryAfterSeconds,
          selectPreset,
          setTitle,
          setPolicyText,
          setForceFresh,
          setInjectFormalizerFault,
          setInjectPrimaryTimeout,
          runAudit,
          runRepair,
          fetchCertificate,
        };
      }
      ```
      ```ts
      // frontend/src/hooks/useDecisionPlayground.ts
      import { useCallback, useEffect, useMemo, useState } from 'react';
      import type { ApiClient } from '../lib/apiClient';
      import { buildDecideCurl } from '../lib/curlGenerator';
      import type { DecisionResult, DomainField, PolicyVersionDetail } from '../types/api';

      export interface UseDecisionPlaygroundResult {
        payload: Record<string, unknown>;
        result: DecisionResult | null;
        loading: boolean;
        error: string | null;
        curlCommand: string;
        setFieldValue: (fieldName: string, value: unknown) => void;
        loadCounterexample: (counterexample: Record<string, unknown>) => void;
        evaluate: () => Promise<void>;
      }

      function defaultValueForField(field: DomainField): unknown {
        if (field.field_type === 'bool') return false;
        if (field.field_type === 'enum') return field.enum_values?.[0] ?? '';
        const lo = field.min_value ?? 0;
        const hi = field.max_value ?? lo;
        const mid = (lo + hi) / 2;
        return field.field_type === 'int' ? Math.round(mid) : Number(mid.toFixed(2));
      }

      export function useDecisionPlayground(
        client: ApiClient,
        policyId: string | null,
        activeVersion: PolicyVersionDetail | null,
      ): UseDecisionPlaygroundResult {
        const [payload, setPayload] = useState<Record<string, unknown>>({});
        const [result, setResult] = useState<DecisionResult | null>(null);
        const [loading, setLoading] = useState<boolean>(false);
        const [error, setError] = useState<string | null>(null);

        useEffect(() => {
          if (!activeVersion) {
            setPayload({});
            setResult(null);
            return;
          }
          const defaults: Record<string, unknown> = {};
          for (const field of activeVersion.ir.fields) {
            defaults[field.name] = defaultValueForField(field);
          }
          setPayload(defaults);
          setResult(null);
          setError(null);
        }, [activeVersion?.id]);

        const setFieldValue = useCallback((fieldName: string, value: unknown) => {
          setPayload((prev) => ({ ...prev, [fieldName]: value }));
        }, []);

        const loadCounterexample = useCallback((counterexample: Record<string, unknown>) => {
          setPayload({ ...counterexample });
          setError(null);
        }, []);

        const evaluate = useCallback(async () => {
          if (!policyId) return;
          setLoading(true);
          setError(null);
          try {
            const res = await client.decide(policyId, {
              version_id: activeVersion?.id ?? null,
              payload,
            });
            setResult(res);
          } catch (err: unknown) {
            setError(err instanceof Error ? err.message : 'Decision evaluation failed');
          } finally {
            setLoading(false);
          }
        }, [client, policyId, activeVersion?.id, payload]);

        const curlCommand = useMemo(() => {
          if (!policyId) return '';
          const origin =
            client.baseUrl || (typeof window !== 'undefined' ? window.location.origin : 'http://localhost:8000');
          return buildDecideCurl(origin, policyId, payload, activeVersion?.id);
        }, [client.baseUrl, policyId, payload, activeVersion?.id]);

        return {
          payload,
          result,
          loading,
          error,
          curlCommand,
          setFieldValue,
          loadCounterexample,
          evaluate,
        };
      }
      ```
      ```ts
      // frontend/src/hooks/useAblationBench.ts
      import { useCallback, useState } from 'react';
      import { ApiError } from '../lib/apiClient';
      import type { ApiClient } from '../lib/apiClient';
      import type {
        AblationCaseInput,
        AblationResponse,
        ByokCredentials,
        PolicyVersionDetail,
      } from '../types/api';

      export interface UseAblationBenchResult {
        ablation: AblationResponse | null;
        loading: boolean;
        error: string | null;
        retryAfterSeconds: number | null;
        runAblation: (opts?: {
          cases?: AblationCaseInput[];
          byok?: ByokCredentials | null;
        }) => Promise<void>;
      }

      export function useAblationBench(
        client: ApiClient,
        policyId: string | null,
        activeVersion: PolicyVersionDetail | null,
      ): UseAblationBenchResult {
        const [ablation, setAblation] = useState<AblationResponse | null>(null);
        const [loading, setLoading] = useState<boolean>(false);
        const [error, setError] = useState<string | null>(null);
        const [retryAfterSeconds, setRetryAfterSeconds] = useState<number | null>(null);

        const runAblation = useCallback(
          async (opts?: { cases?: AblationCaseInput[]; byok?: ByokCredentials | null }) => {
            if (!policyId) return;
            setLoading(true);
            setError(null);
            setRetryAfterSeconds(null);
            try {
              const res = await client.ablate(
                policyId,
                {
                  version_id: activeVersion?.id ?? null,
                  cases: opts?.cases ?? null,
                },
                opts?.byok,
              );
              setAblation(res);
            } catch (err: unknown) {
              if (err instanceof ApiError && err.status === 429) {
                setRetryAfterSeconds(err.retryAfterSeconds ?? 10);
                setError(err.message);
              } else {
                setError(err instanceof Error ? err.message : 'Ablation comparison failed');
              }
            } finally {
              setLoading(false);
            }
          },
          [client, policyId, activeVersion?.id],
        );

        return {
          ablation,
          loading,
          error,
          retryAfterSeconds,
          runAblation,
        };
      }
      ```
- [ ] **Step 4: Run to confirm it passes**
      Run: `npm --prefix frontend run verify`
      Expected: passed
- [ ] **Step 5: Commit (orchestrator-performed — executor skips this)**
      The orchestrator re-runs the gate, scope-checks the worktree against `Files:`, reviews the diff, and commits exactly those declared paths with the message below. Executors never touch git write commands. This message is the single authored source for `manifest.json`'s `commit` field — the two must match byte-for-byte.
      Message: `feat(frontend-data): implement policy workspace, decision playground and ablation hooks`
