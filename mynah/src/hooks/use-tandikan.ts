"use client";

import { useEffect, useState } from "react";

interface UseTandikanState<T> {
  data: T | null;
  error: unknown;
  loading: boolean;
}

/**
 * Fetches data from the Tandikan API and tracks loading/error state.
 * `fetcher` should be a stable callback (wrap in useCallback if it closes over props).
 * Pass `deps` to re-fetch when inputs change, mirroring useEffect's dependency array.
 */
export function useTandikan<T>(fetcher: () => Promise<T>, deps: unknown[] = []): UseTandikanState<T> & { refetch: () => void } {
  const [state, setState] = useState<UseTandikanState<T>>({ data: null, error: null, loading: true });
  const [tick, setTick] = useState(0);

  useEffect(() => {
    let cancelled = false;
    setState((prev) => ({ ...prev, loading: true, error: null }));

    fetcher()
      .then((data) => {
        if (!cancelled) setState({ data, error: null, loading: false });
      })
      .catch((error) => {
        if (!cancelled) setState({ data: null, error, loading: false });
      });

    return () => {
      cancelled = true;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [...deps, tick]);

  return { ...state, refetch: () => setTick((t) => t + 1) };
}
