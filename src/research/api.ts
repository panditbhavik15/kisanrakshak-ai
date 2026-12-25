import type { HealthResponse, PredictionResponse, ResearchReport } from "@/research/types";

const API_BASE_KEY = "kisanrakshak.research.apiBase";
const THRESHOLD_KEY = "kisanrakshak.research.threshold";
const DEFAULT_API_BASE = (import.meta.env.VITE_RESEARCH_API_URL || "http://127.0.0.1:8765").replace(/\/$/, "");
const MAX_IMAGE_BYTES = 12 * 1024 * 1024;

export class ResearchApiError extends Error {
  status?: number;
  constructor(message: string, status?: number) {
    super(message);
    this.name = "ResearchApiError";
    this.status = status;
  }
}

export function getApiBase(): string {
  const saved = localStorage.getItem(API_BASE_KEY);
  return (saved && saved.trim()) || DEFAULT_API_BASE;
}

export function setApiBase(value: string): void {
  localStorage.setItem(API_BASE_KEY, value.trim().replace(/\/$/, ""));
}

export function getThreshold(): number {
  const raw = Number(localStorage.getItem(THRESHOLD_KEY));
  if (!Number.isFinite(raw) || raw <= 0 || raw > 1) return 0.6;
  return raw;
}

export function setThreshold(value: number): void {
  localStorage.setItem(THRESHOLD_KEY, String(Math.min(1, Math.max(0.05, value))));
}

async function requestWithTimeout(url: string, init: RequestInit, timeoutMs: number): Promise<Response> {
  const controller = new AbortController();
  const timer = window.setTimeout(() => controller.abort(), timeoutMs);
  try {
    return await fetch(url, { ...init, signal: controller.signal });
  } catch (error) {
    if (error instanceof DOMException && error.name === "AbortError") {
      throw new ResearchApiError("The research API did not respond in time.");
    }
    throw new ResearchApiError(
      `Cannot reach the research API at ${getApiBase()}. Start it with: python -m kisanrakshak.server`
    );
  } finally {
    window.clearTimeout(timer);
  }
}

async function parseError(response: Response): Promise<string> {
  try {
    const data = (await response.json()) as { error?: string };
    return data.error || `Request failed with status ${response.status}.`;
  } catch {
    return `Request failed with status ${response.status}.`;
  }
}

export async function fetchResearchReport(): Promise<ResearchReport> {
  let response: Response;
  try {
    response = await fetch("/research/report.json", { cache: "no-store" });
  } catch {
    throw new ResearchApiError("Could not load the generated research report.");
  }
  if (!response.ok) {
    throw new ResearchApiError("No generated research report was found. Run the evaluation CLI first.", response.status);
  }
  return (await response.json()) as ResearchReport;
}

export async function fetchHealth(base = getApiBase()): Promise<HealthResponse> {
  const response = await requestWithTimeout(`${base.replace(/\/$/, "")}/health`, { method: "GET" }, 2500);
  if (!response.ok) {
    throw new ResearchApiError(await parseError(response), response.status);
  }
  return (await response.json()) as HealthResponse;
}

async function validateImageFile(file: File): Promise<void> {
  if (!file.type.startsWith("image/")) {
    throw new ResearchApiError("That file is not an image. Upload a PNG, JPEG or WebP leaf photo.");
  }
  if (file.size === 0) {
    throw new ResearchApiError("The image file is empty.");
  }
  if (file.size > MAX_IMAGE_BYTES) {
    throw new ResearchApiError("The image is larger than the 12 MB limit.");
  }
  await new Promise<void>((resolve, reject) => {
    const url = URL.createObjectURL(file);
    const image = new Image();
    image.onload = () => {
      URL.revokeObjectURL(url);
      if (image.naturalWidth < 2 || image.naturalHeight < 2) {
        reject(new ResearchApiError("The image dimensions are not valid."));
      } else {
        resolve();
      }
    };
    image.onerror = () => {
      URL.revokeObjectURL(url);
      reject(new ResearchApiError("The file is not a valid or readable image."));
    };
    image.src = url;
  });
}

function readFileAsDataUrl(file: File): Promise<string> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(String(reader.result));
    reader.onerror = () => reject(new ResearchApiError("Could not read the image file."));
    reader.readAsDataURL(file);
  });
}

export async function predictImage(
  file: File,
  options: { threshold?: number; explain?: boolean; grid?: number } = {}
): Promise<PredictionResponse> {
  await validateImageFile(file);
  const imageDataUrl = await readFileAsDataUrl(file);
  const base = getApiBase().replace(/\/$/, "");
  const response = await requestWithTimeout(
    `${base}/api/predict`,
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        image_data_url: imageDataUrl,
        threshold: options.threshold ?? getThreshold(),
        explain: Boolean(options.explain),
        grid: options.grid ?? 8,
      }),
    },
    30000
  );
  if (!response.ok) {
    throw new ResearchApiError(await parseError(response), response.status);
  }
  return (await response.json()) as PredictionResponse;
}
