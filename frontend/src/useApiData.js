import { useEffect, useState } from "react";
import api from "./api";

export default function useApiData(endpoint) {
  const [result, setResult] = useState(null);
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    const controller = new AbortController();

    api.get(endpoint, { signal: controller.signal })
      .then(({ data }) => setResult({ data }))
      .catch((error) => {
        if (!controller.signal.aborted) {
          setResult({ error });
        }
      });

    return () => controller.abort();
  }, [endpoint, attempt]);

  function retry() {
    setResult(null);
    setAttempt((previous) => previous + 1);
  }

  return { data: result?.data, error: result?.error, loading: result === null, retry };
}
