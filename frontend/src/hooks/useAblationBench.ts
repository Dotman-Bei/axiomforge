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
