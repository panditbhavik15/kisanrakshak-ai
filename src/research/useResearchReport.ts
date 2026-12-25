import { useCallback, useEffect, useState } from "react";
import { fetchResearchReport } from "@/research/api";
import type { ResearchReport } from "@/research/types";

export function useResearchReport() {
  const [report, setReport] = useState<ResearchReport | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      setReport(await fetchResearchReport());
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Could not load the research report.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void load();
  }, [load]);

  return { report, loading, error, reload: load };
}
