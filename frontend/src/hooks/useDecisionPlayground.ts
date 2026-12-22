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
