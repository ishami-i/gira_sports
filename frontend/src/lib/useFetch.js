import { useCallback, useEffect, useMemo, useState } from "react";
import { api } from "./api";

/** Load `path` on mount / when it changes. Returns { data, error, loading, reload }. */
export function useFetch(path, { enabled = true } = {}) {
  const [tick, setTick] = useState(0);
  const key = `${path}#${tick}`;
  const [result, setResult] = useState({ key: null, data: null, error: null });

  useEffect(() => {
    if (!enabled) return;
    let cancelled = false;
    api(path)
      .then((data) => !cancelled && setResult({ key, data, error: null }))
      .catch((error) => !cancelled && setResult({ key, data: null, error }));
    return () => { cancelled = true; };
  }, [path, key, enabled]);

  const reload = useCallback(() => setTick((t) => t + 1), []);
  const ready = result.key === key;
  return {
    data: ready ? result.data : null,
    error: ready ? result.error : null,
    loading: enabled && !ready,
    reload,
  };
}

/** Paginated list with "load more". `path` must already include any query string. */
export function usePaged(path) {
  const [tick, setTick] = useState(0);
  const key = `${path}#${tick}`;
  const [page, setPage] = useState({ key: null, items: [], next: null, error: null });
  const [extra, setExtra] = useState({ key: null, items: [], next: undefined, busy: false, error: null });

  useEffect(() => {
    let cancelled = false;
    api(path)
      .then((d) => !cancelled && setPage({ key, items: d.results, next: d.next, error: null }))
      .catch((error) => !cancelled && setPage({ key, items: [], next: null, error }));
    return () => { cancelled = true; };
  }, [path, key]);

  const ready = page.key === key;
  const more_ = useMemo(
    () => (extra.key === key ? extra : { items: [], next: undefined, busy: false, error: null }),
    [extra, key],
  );
  const next = more_.next !== undefined ? more_.next : page.next;

  const more = useCallback(async () => {
    if (!next) return;
    setExtra({ ...more_, key, busy: true });
    try {
      const url = new URL(next, window.location.origin);
      const d = await api(url.pathname.replace(/^\/api\/v1/, "") + url.search);
      setExtra({ key, items: [...more_.items, ...d.results], next: d.next, busy: false, error: null });
    } catch (error) {
      setExtra({ ...more_, key, busy: false, error });
    }
  }, [next, key, more_]);

  return {
    items: ready ? [...page.items, ...more_.items] : [],
    next: ready ? next : null,
    loading: !ready,
    busy: more_.busy,
    error: ready ? page.error || more_.error : null,
    more,
    reload: () => setTick((t) => t + 1),
  };
}
