import { useState, useCallback, useRef } from 'react';
import type { AnalyzeResponse, PlanTier } from '../types';

interface RouterState {
  result: AnalyzeResponse | null;
  loading: boolean;
  error: string | null;
}

export function useModelRouter(planTier: PlanTier, tokensUsed: number) {
  const [state, setState] = useState<RouterState>({ result: null, loading: false, error: null });
  const debounceRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const abortRef = useRef<AbortController | null>(null);

  const analyze = useCallback((prompt: string) => {
    if (debounceRef.current) clearTimeout(debounceRef.current);

    if (!prompt.trim() || prompt.trim().length < 3) {
      setState({ result: null, loading: false, error: null });
      return;
    }

    setState(s => ({ ...s, loading: true, error: null }));

    debounceRef.current = setTimeout(async () => {
      if (abortRef.current) abortRef.current.abort();
      abortRef.current = new AbortController();

      try {
        const res = await fetch('/api/analyze', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            prompt,
            plan_tier: planTier,
            tokens_used_this_month: tokensUsed,
          }),
          signal: abortRef.current.signal,
        });

        if (!res.ok) throw new Error(`API error ${res.status}`);
        const data: AnalyzeResponse = await res.json();
        setState({ result: data, loading: false, error: null });
      } catch (err: unknown) {
        if (err instanceof Error && err.name === 'AbortError') return;
        setState({ result: null, loading: false, error: 'Could not reach TokenWise API. Is the backend running?' });
      }
    }, 400);
  }, [planTier, tokensUsed]);

  return { ...state, analyze };
}
