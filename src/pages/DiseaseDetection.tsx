import { useRef, useState } from "react";
import { Link } from "react-router-dom";
import { AnimatePresence, motion } from "framer-motion";
import {
  AlertTriangle,
  CheckCircle2,
  ClipboardCheck,
  Loader2,
  Repeat,
  Search,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import { PageHeader } from "@/components/shared/Headers";
import { RiskBadge } from "@/components/shared/Badges";
import { UploadZone } from "@/components/shared/UploadZone";
import { useI18n } from "@/i18n/LanguageContext";
import { simulatedDetection } from "@/data/mock";
import type { DetectionResult } from "@/types";

type Phase = "upload" | "analyzing" | "result";

const analysisSteps = [
  "Pre-processing image…",
  "Matching lesion patterns against disease library…",
  "Combining weather, crop stage and farm history…",
  "Estimating confidence and severity…",
];

export default function DiseaseDetection() {
  const { t } = useI18n();
  const [phase, setPhase] = useState<Phase>("upload");
  const [progress, setProgress] = useState(0);
  const [result, setResult] = useState<DetectionResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const previewUrlRef = useRef<string | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const timers = useRef<number[]>([]);

  const startAnalysis = () => {
    if (!previewUrlRef.current) {
      setError("Upload or capture a leaf image first.");
      return;
    }
    setError(null);
    setPhase("analyzing");
    setProgress(0);
    timers.current.forEach(clearTimeout);
    timers.current = analysisSteps.map((_, i) =>
      window.setTimeout(() => setProgress(((i + 1) / analysisSteps.length) * 100), 650 * (i + 1))
    );
    timers.current.push(
      window.setTimeout(() => {
        setResult(simulatedDetection);
        setPhase("result");
      }, 3100)
    );
  };

  const reset = () => {
    timers.current.forEach(clearTimeout);
    if (previewUrlRef.current) URL.revokeObjectURL(previewUrlRef.current);
    previewUrlRef.current = null;
    setPreviewUrl(null);
    setResult(null);
    setPhase("upload");
    setProgress(0);
    setError(null);
  };

  const lowConfidence = (result?.confidence ?? 100) < 60;

  return (
    <div>
      <PageHeader title={t("nav.detect")} subtitle={t("page.detect.sub")} />

      <div className="mx-auto max-w-4xl">
        {/* step indicator */}
        <ol className="mb-6 flex items-center gap-2 text-xs" aria-label="Detection progress">
          {(["upload", "analyzing", "result"] as Phase[]).map((p, i) => {
            const idx = (["upload", "analyzing", "result"] as Phase[]).indexOf(phase);
            const active = i <= idx;
            return (
              <li key={p} className="flex flex-1 items-center gap-2">
                <span
                  className={`flex h-6 w-6 shrink-0 items-center justify-center rounded-full border text-[11px] font-semibold ${
                    active ? "border-leaf-700 bg-leaf-800 text-leaf-50" : "border-line-strong text-ink-muted"
                  }`}
                  aria-current={p === phase ? "step" : undefined}
                >
                  {i + 1}
                </span>
                <span className={active ? "font-medium capitalize text-ink" : "capitalize text-ink-muted"}>
                  {p === "upload" ? "Upload" : p === "analyzing" ? "Analyse" : "Result"}
                </span>
                {i < 2 && <span className={`h-px flex-1 ${active ? "bg-leaf-400" : "bg-line"}`} aria-hidden="true" />}
              </li>
            );
          })}
        </ol>

        <AnimatePresence mode="wait">
          {phase === "upload" && (
            <motion.div key="upload" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
              <UploadZone
                previewUrl={previewUrl}
                onClear={reset}
                onImageSelected={(_file, url) => {
                  if (previewUrlRef.current) URL.revokeObjectURL(previewUrlRef.current);
                  previewUrlRef.current = url;
                  setPreviewUrl(url);
                  setError(null);
                }}
                hint="Best results: a single leaf filling the frame, in daylight"
              />
              {error && (
                <p role="alert" className="mt-2 text-sm text-red-subtle">
                  {error}
                </p>
              )}
              <div className="mt-5 flex justify-end gap-3">
                <Button size="lg" onClick={startAnalysis} disabled={!previewUrl}>
                  <Search className="h-4 w-4" /> {t("detect.analyze")}
                </Button>
              </div>
            </motion.div>
          )}

          {phase === "analyzing" && previewUrl && (
            <motion.div
              key="analyzing"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="mx-auto max-w-md"
            >
              <div className="relative overflow-hidden rounded-lg border border-line">
                <img src={previewUrl} alt="Leaf being analysed" className="h-72 w-full object-cover" />
                <div className="absolute inset-0 bg-leaf-950/20" />
                <motion.div
                  className="scan-line absolute inset-x-0 h-0.5 bg-leaf-300 shadow-[0_0_12px_2px_rgba(143,206,159,0.8)]"
                  aria-hidden="true"
                />
                <motion.div
                  className="absolute inset-0 border-2 border-leaf-300/60"
                  animate={{ opacity: [0.4, 0.9, 0.4] }}
                  transition={{ duration: 2, repeat: Infinity, ease: "easeInOut" }}
                  aria-hidden="true"
                />
              </div>
              <div className="mt-5">
                <div className="flex items-center justify-between text-sm">
                  <p className="flex items-center gap-2 font-medium text-ink">
                    <Loader2 className="h-4 w-4 animate-spin text-leaf-600" />
                    {t("detect.analyzing")}
                  </p>
                  <span className="text-xs text-ink-muted">{Math.round(progress)}%</span>
                </div>
                <Progress value={progress} className="mt-2" />
                <AnimatePresence mode="wait">
                  <motion.p
                    key={Math.min(Math.floor(progress / 25), analysisSteps.length - 1)}
                    initial={{ opacity: 0, y: 4 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, y: -4 }}
                    className="mt-2 text-xs text-ink-muted"
                  >
                    {analysisSteps[Math.min(Math.floor(progress / 25), analysisSteps.length - 1)]}
                  </motion.p>
                </AnimatePresence>
              </div>
            </motion.div>
          )}

          {phase === "result" && result && (
            <motion.div
              key="result"
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0 }}
              className="space-y-5"
            >
              <Card>
                <CardContent className="grid gap-6 p-6 md:grid-cols-[auto_1fr]">
                  {previewUrl && (
                    <img
                      src={previewUrl}
                      alt="Analysed leaf"
                      className="h-40 w-full rounded-md border border-line object-cover md:w-52"
                    />
                  )}
                  <div>
                    <p className="text-xs font-semibold uppercase tracking-[0.14em] text-leaf-600">
                      {t("detect.result")}
                    </p>
                    <h2 className="mt-1 font-display text-2xl font-semibold text-ink">{result.disease}</h2>
                    <div className="mt-3 flex flex-wrap items-center gap-2 text-sm">
                      <span className="rounded-md border border-line bg-leaf-50 px-2.5 py-1 text-xs font-medium text-leaf-800">
                        {t("common.confidence")}: {result.confidence}%
                      </span>
                      <span className="flex items-center gap-1.5 text-xs text-ink-muted">
                        {t("common.severity")}: <RiskBadge level={result.severity} />
                      </span>
                      <span className="flex items-center gap-1.5 text-xs text-ink-muted">
                        {t("common.risk")}: <RiskBadge level={result.risk} />
                      </span>
                    </div>
                    <Progress
                      value={result.confidence}
                      className="mt-3 h-1.5 max-w-xs"
                      indicatorClassName={result.confidence < 60 ? "bg-red-subtle" : "bg-leaf-600"}
                      aria-label={`${t("common.confidence")} ${result.confidence}%`}
                    />
                    <p className="mt-3 flex items-center gap-1.5 text-xs text-ink-muted">
                      <CheckCircle2 className="h-3.5 w-3.5 text-leaf-600" />
                      Tomato · Arka Rakshak · Fruiting stage · Pimpalgaon Baswant
                    </p>
                  </div>
                </CardContent>
              </Card>

              {lowConfidence && (
                <div
                  role="alert"
                  className="flex items-start gap-3 rounded-lg border border-amber-200 bg-amber-wash p-4"
                >
                  <AlertTriangle className="mt-0.5 h-4.5 w-4.5 shrink-0 text-amber-subtle" />
                  <div>
                    <p className="text-sm font-medium text-amber-subtle">{t("detect.lowConfidence")}</p>
                    <Button asChild variant="outline" size="sm" className="mt-2 border-amber-200 bg-surface text-amber-subtle">
                      <Link to="/expert">
                        <ClipboardCheck className="h-3.5 w-3.5" /> Request expert validation
                      </Link>
                    </Button>
                  </div>
                </div>
              )}

              <div className="grid gap-4 md:grid-cols-2">
                <Card>
                  <CardContent className="p-5">
                    <h3 className="text-sm font-semibold text-ink">{t("detect.symptoms")}</h3>
                    <ul className="mt-3 space-y-2">
                      {result.symptoms.map((s) => (
                        <li key={s} className="flex gap-2 text-sm text-ink-muted">
                          <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-leaf-500" aria-hidden="true" />
                          {s}
                        </li>
                      ))}
                    </ul>
                  </CardContent>
                </Card>
                <Card>
                  <CardContent className="p-5">
                    <h3 className="text-sm font-semibold text-ink">{t("detect.recommendation")}</h3>
                    <p className="mt-2 text-sm leading-relaxed text-ink-muted">{result.recommendation}</p>
                    <p className="mt-3 rounded-md bg-leaf-50 px-3 py-2 text-xs text-ink-muted">
                      Decision-support information — always follow approved local agricultural guidance.
                    </p>
                  </CardContent>
                </Card>
              </div>

              <Card className="border-l-2 border-l-leaf-600">
                <CardContent className="p-5">
                  <h3 className="text-sm font-semibold text-ink">{t("detect.followUp")}</h3>
                  <p className="mt-1.5 text-sm text-ink-muted">{result.followUp}</p>
                </CardContent>
              </Card>

              <div className="flex flex-wrap justify-between gap-3 pb-8">
                <div className="flex flex-wrap gap-3">
                  <Dialog>
                    <DialogTrigger asChild>
                      <Button variant="outline">{t("detect.viewFull")}</Button>
                    </DialogTrigger>
                    <DialogContent>
                      <DialogHeader>
                        <DialogTitle>Full analysis — {result.disease}</DialogTitle>
                        <DialogDescription>
                          Model output combined with farm and weather context.
                        </DialogDescription>
                      </DialogHeader>
                      <dl className="space-y-3 text-sm">
                        {[
                          ["Model confidence", `${result.confidence}%`],
                          ["Severity", result.severity],
                          ["Spread risk (7-day)", result.risk],
                          ["Weather factor", "Humidity 72%, rain expected in 48 h"],
                          ["Crop stage factor", "Fruiting stage — higher susceptibility"],
                          ["Regional context", "Early blight cluster 6 km away"],
                        ].map(([k, v]) => (
                          <div key={k} className="flex justify-between gap-4 border-b border-line pb-2 last:border-0">
                            <dt className="text-ink-muted">{k}</dt>
                            <dd className="text-right font-medium capitalize text-ink">{v}</dd>
                          </div>
                        ))}
                      </dl>
                      <div>
                        <p className="text-xs font-semibold uppercase tracking-wide text-ink-muted">
                          Other possibilities
                        </p>
                        <div className="mt-2 space-y-1.5">
                          {result.alternatives.map((alt) => (
                            <div key={alt.name} className="flex items-center gap-3 text-sm">
                              <span className="w-40 shrink-0 text-ink-muted">{alt.name}</span>
                              <Progress value={alt.confidence} className="h-1.5 flex-1" />
                              <span className="w-8 text-right text-xs text-ink-muted">{alt.confidence}%</span>
                            </div>
                          ))}
                        </div>
                      </div>
                    </DialogContent>
                  </Dialog>
                  <Button variant="outline" onClick={reset}>
                    <Repeat className="h-4 w-4" /> {t("detect.scanAnother")}
                  </Button>
                </div>
                <Button asChild variant="secondary">
                  <Link to="/expert">
                    <ClipboardCheck className="h-4 w-4" /> {t("detect.askExpert")}
                  </Link>
                </Button>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </div>
  );
}
