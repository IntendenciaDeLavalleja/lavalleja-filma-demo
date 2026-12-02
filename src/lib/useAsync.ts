/**
 * Generic React hook to fetch data from a function with caching,
 * loading/error state, and a manual refetch trigger.
 *
 * The hook is intentionally minimal: it does not introduce a new library
 * (TanStack Query would be overkill for the small number of public reads
 * the static site performs). Components keep their existing render shape
 * and just replace the hardcoded constants with the result of this hook.
 */
import { useCallback, useEffect, useRef, useState } from "react";

export interface AsyncState<T> {
  data: T | null;
  loading: boolean;
  error: string | null;
  refetch: () => void;
}

export function useAsync<T>(
  fetcher: () => Promise<T>,
  deps: ReadonlyArray<unknown> = []
): AsyncState<T> {
  const [data, setData] = useState<T | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const [tick, setTick] = useState(0);
  const cancelledRef = useRef(false);

  const refetch = useCallback(() => {
    setTick((t) => t + 1);
  }, []);

  useEffect(() => {
    cancelledRef.current = false;
    setLoading(true);
    setError(null);
    fetcher()
      .then((value) => {
        if (cancelledRef.current) return;
        setData(value);
      })
      .catch((err) => {
        if (cancelledRef.current) return;
        setError(err instanceof Error ? err.message : String(err));
        setData(null);
      })
      .finally(() => {
        if (cancelledRef.current) return;
        setLoading(false);
      });
    return () => {
      cancelledRef.current = true;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [...deps, tick]);

  return { data, loading, error, refetch };
}
