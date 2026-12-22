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
