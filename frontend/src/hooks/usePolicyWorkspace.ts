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
