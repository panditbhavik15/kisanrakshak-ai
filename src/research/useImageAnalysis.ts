import { useCallback, useEffect, useRef, useState } from "react";
import { getThreshold, predictImage, setThreshold as saveThreshold } from "@/research/api";
import type { PredictionResponse } from "@/research/types";

export function useImageAnalysis() {
  const [file, setFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [result, setResult] = useState<PredictionResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [threshold, setThresholdState] = useState(() => getThreshold());
  const previewRef = useRef<string | null>(null);

  useEffect(() => {
    return () => {
      if (previewRef.current) URL.revokeObjectURL(previewRef.current);
    };
  }, []);

  const releasePreview = () => {
    if (previewRef.current) URL.revokeObjectURL(previewRef.current);
    previewRef.current = null;
  };

  const onImageSelected = useCallback((nextFile: File, url: string) => {
    releasePreview();
    previewRef.current = url;
    setFile(nextFile);
    setPreviewUrl(url);
    setResult(null);
    setError(null);
  }, []);

  const clear = useCallback(() => {
    releasePreview();
    setFile(null);
    setPreviewUrl(null);
    setResult(null);
    setError(null);
  }, []);

  const setThreshold = useCallback((value: number) => {
    const next = Math.min(1, Math.max(0.05, value));
    setThresholdState(next);
    saveThreshold(next);
  }, []);

  const loadSample = useCallback(async () => {
    setError(null);
    try {
      const response = await fetch("/images/diseased-leaf.png");
      if (!response.ok) throw new Error("Could not load the sample image.");
      const blob = await response.blob();
      const sampleFile = new File([blob], "sample-leaf.png", { type: blob.type || "image/png" });
      onImageSelected(sampleFile, URL.createObjectURL(sampleFile));
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Could not load the sample image.");
    }
  }, [onImageSelected]);

  const analyze = useCallback(
    async (explain: boolean) => {
      if (!file) {
        setError("Upload or select a leaf image first.");
        return;
      }
      setLoading(true);
      setError(null);
      setResult(null);
      try {
        const response = await predictImage(file, { threshold, explain });
        setResult(response);
      } catch (caught) {
        setError(caught instanceof Error ? caught.message : "Prediction failed.");
      } finally {
        setLoading(false);
      }
    },
    [file, threshold]
  );

  return {
    file,
    previewUrl,
    result,
    error,
    loading,
    threshold,
    setThreshold,
    onImageSelected,
    clear,
    loadSample,
    analyze,
  };
}
