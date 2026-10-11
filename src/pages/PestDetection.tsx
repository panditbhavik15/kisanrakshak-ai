import { useRef, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import {
  BarChart,
  Bar,
  CartesianGrid,
  Cell,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Bug, Loader2, Search } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { PageHeader, SectionHeader } from "@/components/shared/Headers";
import { ChartCard } from "@/components/shared/ChartCard";
import { RiskBadge } from "@/components/shared/Badges";
import { UploadZone } from "@/components/shared/UploadZone";
import { useI18n } from "@/i18n/LanguageContext";
import { pestDetections, simulatedPestResult } from "@/data/mock";

export default function PestDetection() {
  const { t } = useI18n();
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [done, setDone] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const previewRef = useRef<string | null>(null);
  const timer = useRef<number | null>(null);
  const result = simulatedPestResult;

  const analyze = () => {
    if (!previewRef.current) {
      setError("Upload or capture a pest trap image first.");
      return;
    }
    setError(null);
    setAnalyzing(true);
    timer.current = window.setTimeout(() => {
      setAnalyzing(false);
      setDone(true);
    }, 2600);
  };

  const reset = () => {
    if (timer.current) clearTimeout(timer.current);
    if (previewRef.current) URL.revokeObjectURL(previewRef.current);
    previewRef.current = null;
    setPreviewUrl(null);
    setDone(false);
    setAnalyzing(false);
    setError(null);
  };

  return (
    <div>
      <PageHeader title={t("nav.pest")} subtitle={t("page.pest.sub")} />

      <div className="grid gap-6 lg:grid-cols-2">
        <div>
          {done && !analyzing ? (
            <Button variant="ghost" size="sm" onClick={reset} className="mb-3 -ml-2">
              ← Scan another trap
            </Button>
          ) : null}
          <UploadZone
            previewUrl={previewUrl}
            onClear={reset}
            hint="Photograph the full sticky trap card straight-on, in daylight"
            onImageSelected={(_file, url) => {
              if (previewRef.current) URL.revokeObjectURL(previewRef.current);
              previewRef.current = url;
              setPreviewUrl(url);
              setDone(false);
              setError(null);
            }}
          />
          {error && (
            <p role="alert" className="mt-2 text-sm text-red-subtle">
              {error}
            </p>
          )}
          <div className="mt-4 flex justify-end">
            <Button size="lg" onClick={analyze} disabled={analyzing || done || !previewUrl}>
              {analyzing ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <Search className="h-4 w-4" />
              )}
              {analyzing ? "Counting pests…" : "Analyze Trap"}
            </Button>
          </div>

          {analyzing && previewUrl && (
            <div className="relative mt-4 overflow-hidden rounded-lg border border-line">
              <img src={previewUrl} alt="Pest trap being analysed" className="h-48 w-full object-cover" />
              <div className="absolute inset-0 bg-leaf-950/20" />
              <motion.div
                className="scan-line absolute inset-x-0 h-0.5 bg-leaf-300 shadow-[0_0_12px_2px_rgba(143,206,159,0.8)]"
                aria-hidden="true"
              />
            </div>
          )}
        </div>

        <div>
          <AnimatePresence mode="wait">
            {!done ? (
              <motion.div
                key="hint"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                className="flex h-full min-h-64 flex-col items-center justify-center rounded-lg border border-dashed border-line-strong p-8 text-center"
              >
                <span className="flex h-11 w-11 items-center justify-center rounded-full bg-leaf-50 text-leaf-600">
                  <Bug className="h-5 w-5" />
                </span>
                <p className="mt-3 text-sm font-medium text-ink">Trap analysis will appear here</p>
                <p className="mt-1 max-w-xs text-xs text-ink-muted">
                  Identification, estimated count, outbreak risk and how this week compares with
                  your trap history.
                </p>
              </motion.div>
            ) : (
              <motion.div
                key="result"
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0 }}
                className="space-y-4"
              >
                <Card>
                  <CardContent className="p-5">
                    <p className="text-xs font-semibold uppercase tracking-[0.14em] text-leaf-600">
                      Identification
                    </p>
                    <h2 className="mt-1 font-display text-xl font-semibold text-ink">{result.pest}</h2>
                    <div className="mt-3 grid grid-cols-2 gap-3 sm:grid-cols-4">
                      {[
                        { label: "Est. count", value: String(result.count) },
                        { label: t("common.confidence"), value: `${result.confidence}%` },
                      ].map((m) => (
                        <div key={m.label}>
                          <p className="text-xs text-ink-muted">{m.label}</p>
                          <p className="font-display text-lg font-semibold text-ink">{m.value}</p>
                        </div>
                      ))}
                      <div>
                        <p className="text-xs text-ink-muted">{t("common.severity")}</p>
                        <RiskBadge level={result.severity} className="mt-1" />
                      </div>
                      <div>
                        <p className="text-xs text-ink-muted">Outbreak risk</p>
                        <RiskBadge level={result.outbreakRisk} className="mt-1" />
                      </div>
                    </div>
                    <Progress value={result.confidence} className="mt-4 h-1.5" aria-label={`Confidence ${result.confidence}%`} />
                  </CardContent>
                </Card>

                <Card className="border-l-2 border-l-leaf-600">
                  <CardContent className="p-5">
                    <h3 className="text-sm font-semibold text-ink">Recommended action</h3>
                    <p className="mt-1.5 text-sm leading-relaxed text-ink-muted">{result.recommendation}</p>
                  </CardContent>
                </Card>

                <ChartCard
                  title="Historical comparison"
                  description="Trap counts this month vs. your 3-week average (18)"
                >
                  <div className="h-44" role="img" aria-label="Weekly pest count chart">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={result.weeklyCounts} margin={{ top: 4, right: 4, bottom: 0, left: -22 }}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#e4e1d6" vertical={false} />
                        <XAxis dataKey="week" tick={{ fontSize: 11, fill: "#6b7264" }} axisLine={false} tickLine={false} />
                        <YAxis tick={{ fontSize: 11, fill: "#6b7264" }} axisLine={false} tickLine={false} />
                        <Tooltip
                          contentStyle={{
                            borderRadius: 8,
                            border: "1px solid #e4e1d6",
                            background: "#fff",
                            fontSize: 12,
                          }}
                          cursor={{ fill: "rgba(67,134,81,0.06)" }}
                        />
                        <ReferenceLine y={18} stroke="#b4791c" strokeDasharray="4 4" label={{ value: "avg 18", fontSize: 10, fill: "#b4791c", position: "right" }} />
                        <Bar dataKey="count" name="Trap count" radius={[4, 4, 0, 0]}>
                          {result.weeklyCounts.map((w) => (
                            <Cell key={w.week} fill={w.count > 30 ? "#a93c30" : w.count > 18 ? "#b4791c" : "#438651"} />
                          ))}
                        </Bar>
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </ChartCard>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </div>

      <section className="mt-10">
        <SectionHeader title="Trap history" description="Past pest detections on this farm" />
        <div className="mt-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {pestDetections.map((p) => (
            <Card key={p.id} className="p-4 transition-shadow hover:shadow-[0_2px_8px_rgba(35,39,31,0.07)]">
              <div className="flex items-start justify-between gap-2">
                <div className="min-w-0">
                  <p className="truncate text-sm font-semibold text-ink">{p.pest}</p>
                  <p className="mt-0.5 text-xs text-ink-muted">
                    {p.crop} · {p.date}
                  </p>
                </div>
                <RiskBadge level={p.outbreakRisk} />
              </div>
              <div className="mt-3 flex items-baseline gap-4 text-xs text-ink-muted">
                <span>
                  Count: <strong className="text-sm text-ink">{p.count}</strong>
                </span>
                <span>
                  Avg: <strong className="text-sm text-ink">{p.historicalAvgCount}</strong>
                </span>
                <span>
                  {t("common.confidence")}: <strong className="text-sm text-ink">{p.confidence}%</strong>
                </span>
              </div>
              <p className="mt-3 line-clamp-2 text-xs leading-relaxed text-ink-muted">{p.recommendation}</p>
            </Card>
          ))}
        </div>
      </section>
    </div>
  );
}
