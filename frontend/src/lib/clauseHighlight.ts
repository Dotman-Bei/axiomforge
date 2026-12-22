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
