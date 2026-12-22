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
