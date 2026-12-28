import { useEffect, useState } from "react";
import { adminApi } from "./adminSession";

const refreshInterval = 15_000;

export default function useAdminQuery(endpoint, { live = false, refreshKey } = {}) {
  const [result, setResult] = useState(null);
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    if (!endpoint) return;
    const controller = new AbortController();
    let pending = false;

    async function load() {
      if (pending || controller.signal.aborted) return;
      pending = true;
      try {
        const { data } = await adminApi.get(endpoint, { signal: controller.signal });
        if (!controller.signal.aborted) setResult({ endpoint, attempt, data });
      } catch (error) {
        const status = error.response?.status;
        const transient = !status || status === 429 || status >= 500;
        if (!controller.signal.aborted) {
          setResult((previous) => live && transient && previous?.endpoint === endpoint && previous.data !== undefined
            ? previous
            : { endpoint, attempt, error });
        }
      } finally {
        pending = false;
      }
    }

    load();
    if (!live) return () => controller.abort();

    function refreshVisible() {
      if (document.visibilityState === "visible") load();
    }

    const timer = window.setInterval(refreshVisible, refreshInterval);
    document.addEventListener("visibilitychange", refreshVisible);
    window.addEventListener("focus", refreshVisible);
    return () => {
      controller.abort();
      window.clearInterval(timer);
      document.removeEventListener("visibilitychange", refreshVisible);
      window.removeEventListener("focus", refreshVisible);
    };
  }, [endpoint, attempt, live, refreshKey]);

  const current = result && result.endpoint === endpoint && (live || result.attempt === attempt) ? result : null;
  return {
    data: current?.data,
    error: current?.error,
    loading: Boolean(endpoint && !current),
    reload: () => setAttempt((previous) => previous + 1),
  };
}
