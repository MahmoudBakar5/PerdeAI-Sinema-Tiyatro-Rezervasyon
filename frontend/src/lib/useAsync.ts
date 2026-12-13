import { useCallback, useEffect, useRef, useState } from "react";
import { errorMessage } from "./api";

/** Veri yükleme durumunu yönetir; geç gelen eski yanıtları yok sayar. */
export function useAsync<T>(loader: () => Promise<T>, deps: unknown[]) {
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<string | null>(null);
  const latest = useRef(0);

  const reload = useCallback(async () => {
    const id = ++latest.current;
    try {
      const result = await loader();
      if (id === latest.current) {
        setData(result);
        setError(null);
      }
    } catch (caught) {
      if (id === latest.current) setError(errorMessage(caught));
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps);

  useEffect(() => {
    void reload();
  }, [reload]);

  return { data, error, reload };
}
