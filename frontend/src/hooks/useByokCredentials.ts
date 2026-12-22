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
