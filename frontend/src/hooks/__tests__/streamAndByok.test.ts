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
