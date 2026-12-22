// frontend/src/App.tsx
import { useCallback, useEffect, useMemo, useState } from 'react';
import { createApiClient, type ApiClient } from './lib/apiClient';
import type { PolicyPreset } from './types/api';
import { LandingPage } from './components/LandingPage';
import { WorkbenchPage } from './components/WorkbenchPage';

export interface AppProps {
  client?: ApiClient;
}

interface RouteState {
  pathname: string;
  presetKey: string | null;
}

function readLocation(): RouteState {
  if (typeof window === 'undefined') {
    return { pathname: '/', presetKey: null };
  }
  const params = new URLSearchParams(window.location.search);
  return {
    pathname: window.location.pathname,
    presetKey: params.get('preset'),
  };
}

export function App({ client }: AppProps) {
  const apiClient = useMemo(() => client ?? createApiClient(''), [client]);
  const [route, setRoute] = useState<RouteState>(() => readLocation());
  const [landingPresets, setLandingPresets] = useState<PolicyPreset[]>([]);

  useEffect(() => {
    const onPopState = () => setRoute(readLocation());
    window.addEventListener('popstate', onPopState);
    return () => window.removeEventListener('popstate', onPopState);
  }, []);

  useEffect(() => {
    if (route.pathname.startsWith('/app')) return;
    let cancelled = false;
    void apiClient
      .listPresets()
      .then((items) => {
        if (!cancelled) setLandingPresets(items);
      })
      .catch(() => {
        // LandingPage falls back cleanly to static preset metadata
      });
    return () => {
      cancelled = true;
    };
  }, [apiClient, route.pathname]);

  const navigate = useCallback((targetPath: string) => {
    if (typeof window !== 'undefined') {
      window.history.pushState({}, '', targetPath);
      if (typeof window.scrollTo === 'function') {
        try {
          window.scrollTo(0, 0);
        } catch {
          // jsdom does not implement scrollTo
        }
      }
      setRoute(readLocation());
    }
  }, []);

  if (route.pathname.startsWith('/app')) {
    return (
      <WorkbenchPage
        client={apiClient}
        initialPresetKey={route.presetKey}
        onNavigate={navigate}
      />
    );
  }

  return <LandingPage presets={landingPresets} onNavigate={navigate} />;
}
