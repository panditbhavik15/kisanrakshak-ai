import { AlertTriangle, BarChart3, Download } from "lucide-react";
import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { PageHeader } from "@/components/shared/Headers";
import { ChartCard } from "@/components/shared/ChartCard";
import { EmptyState, ErrorState, LoadingState } from "@/components/shared/States";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { useResearchReport } from "@/research/useResearchReport";
import { formatBytes, formatNumber, prettyLabel, toPercent } from "@/research/format";

const chartTooltipStyle = {
  borderRadius: 8,
  border: "1px solid #e4e1d6",
  background: "#fff",
  fontSize: 12,
  boxShadow: "0 4px 12px rgba(0,0,0,0.06)",
};

export default function ModelComparison() {
  const { report, loading, error, reload } = useResearchReport();

  if (loading) {
    return (
      <div>
        <PageHeader title="Model Comparison" subtitle="Compare models on metrics, calibration, speed, size and memory." />
        <LoadingState rows={5} />
      </div>
    );
  }
  if (error) {
    return (
      <div>
        <PageHeader title="Model Comparison" subtitle="Compare models on metrics, calibration, speed, size and memory." />
        <ErrorState title="Research report unavailable" message={error} onRetry={reload} />
      </div>
    );
  }
  if (!report) {
    return (
      <div>
        <PageHeader title="Model Comparison" subtitle="Compare models on metrics, calibration, speed, size and memory." />
        <EmptyState icon={BarChart3} title="No generated report" description="Run the evaluation CLI to compare models." />
      </div>
    );
  }

  const f1Data = report.evaluations.map((row) => ({
    name: `${prettyLabel(row.model)} / ${row.dataset}`,
    accuracy: toPercent(row.metrics.accuracy),
    macroF1: toPercent(row.metrics.macro_f1),
  }));
  const calibrationData = report.model_comparison.map((row) => ({
    name: prettyLabel(row.model),
    eceBefore: Number((row.mean_ece_before * 100).toFixed(2)),
    eceAfter: Number((row.mean_ece_after * 100).toFixed(2)),
  }));
  const resourceData = report.model_comparison.map((row) => ({
    name: prettyLabel(row.model),
    inferenceMs: row.mean_inference_ms_per_image,
    sizeKB: Number((row.model_size_bytes / 1024).toFixed(2)),
  }));

  return (
    <div className="space-y-6">
      <PageHeader title="Model Comparison" subtitle="All values are computed on this small public sample. Ranking is a sample ranking only.">
        <div className="flex flex-wrap gap-2">
          <Button asChild variant="outline" size="sm">
            <a href="/research/metrics.csv" download>
              <Download className="h-4 w-4" /> Export CSV
            </a>
          </Button>
          <Button asChild variant="outline" size="sm">
            <a href="/research/report.json" download>
              <Download className="h-4 w-4" /> Export JSON
            </a>
          </Button>
        </div>
      </PageHeader>

      <div role="note" className="flex items-start gap-3 rounded-lg border border-amber-200 bg-amber-wash p-4">
        <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-amber-subtle" aria-hidden="true" />
        <p className="text-xs leading-relaxed text-amber-subtle">{report.summary.headline_disclaimer}</p>
      </div>

      <Card>
        <CardContent className="p-0">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Rank</TableHead>
                <TableHead>Model</TableHead>
                <TableHead>Mean macro-F1</TableHead>
                <TableHead>Mean accuracy</TableHead>
                <TableHead>ECE before</TableHead>
                <TableHead>ECE after</TableHead>
                <TableHead>NLL before → after</TableHead>
                <TableHead>Inference ms/image</TableHead>
                <TableHead>Model size</TableHead>
                <TableHead>Peak fit memory</TableHead>
                <TableHead>Temperature</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {report.model_comparison.map((row) => (
                <TableRow key={row.model}>
                  <TableCell>
                    <span className="inline-flex h-6 min-w-6 items-center justify-center rounded-full bg-leaf-800 px-1.5 text-[11px] font-semibold text-leaf-50">
                      {row.rank_by_mean_macro_f1}
                    </span>
                  </TableCell>
                  <TableCell className="font-medium text-ink">{row.model}</TableCell>
                  <TableCell className="font-semibold text-ink">{formatNumber(row.mean_macro_f1)}</TableCell>
                  <TableCell>{formatNumber(row.mean_accuracy)}</TableCell>
                  <TableCell>{formatNumber(row.mean_ece_before)}</TableCell>
                  <TableCell>{formatNumber(row.mean_ece_after)}</TableCell>
                  <TableCell>{formatNumber(row.mean_nll_before)} → {formatNumber(row.mean_nll_after)}</TableCell>
                  <TableCell>{row.mean_inference_ms_per_image.toFixed(2)}</TableCell>
                  <TableCell>{formatBytes(row.model_size_bytes)}</TableCell>
                  <TableCell>{formatBytes(row.calibration_fit_peak_memory_bytes)}</TableCell>
                  <TableCell>{row.temperature.toFixed(3)}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
      <p className="text-xs text-ink-muted">
        Rank is by mean macro-F1 across the evaluation datasets in this sample. Inference timing includes image feature extraction on one CPU and varies by
        machine and load. Peak fit memory is measured with Python tracemalloc during model fitting, not full process memory.
      </p>

      <section className="grid gap-4 lg:grid-cols-2">
        <ChartCard title="Accuracy and macro-F1 by model and dataset" description="Computed from actual predictions." className="lg:col-span-2">
          <div className="h-72" role="img" aria-label="Bar chart comparing accuracy and macro F1 for each model and dataset">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={f1Data} margin={{ top: 8, right: 8, bottom: 42, left: -12 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e4e1d6" vertical={false} />
                <XAxis dataKey="name" tick={{ fontSize: 10, fill: "#6b7264" }} axisLine={false} tickLine={false} angle={-18} textAnchor="end" interval={0} height={54} />
                <YAxis domain={[0, 100]} tick={{ fontSize: 11, fill: "#6b7264" }} axisLine={false} tickLine={false} />
                <Tooltip contentStyle={chartTooltipStyle} />
                <Legend wrapperStyle={{ fontSize: 12 }} />
                <Bar dataKey="accuracy" name="Accuracy (%)" fill="#8fbe96" radius={[3, 3, 0, 0]} />
                <Bar dataKey="macroF1" name="Macro-F1 (%)" fill="#326a3f" radius={[3, 3, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </ChartCard>

        <ChartCard title="Calibration error before and after" description="Mean ECE across evaluation datasets. Lower is better.">
          <div className="h-64" role="img" aria-label="Bar chart of calibration error before and after temperature scaling">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={calibrationData} margin={{ top: 8, right: 8, bottom: 12, left: -12 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e4e1d6" vertical={false} />
                <XAxis dataKey="name" tick={{ fontSize: 11, fill: "#6b7264" }} axisLine={false} tickLine={false} />
                <YAxis tick={{ fontSize: 11, fill: "#6b7264" }} axisLine={false} tickLine={false} />
                <Tooltip contentStyle={chartTooltipStyle} />
                <Legend wrapperStyle={{ fontSize: 12 }} />
                <Bar dataKey="eceBefore" name="ECE before (%)" fill="#b4791c" radius={[3, 3, 0, 0]} />
                <Bar dataKey="eceAfter" name="ECE after (%)" fill="#326a3f" radius={[3, 3, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </ChartCard>

        <ChartCard title="Inference time and model size" description="Mean inference includes feature extraction; size is the saved JSON artifact.">
          <div className="h-64" role="img" aria-label="Bar chart of inference time and model size per model">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={resourceData} margin={{ top: 8, right: 8, bottom: 12, left: -12 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e4e1d6" vertical={false} />
                <XAxis dataKey="name" tick={{ fontSize: 11, fill: "#6b7264" }} axisLine={false} tickLine={false} />
                <YAxis yAxisId="left" tick={{ fontSize: 11, fill: "#6b7264" }} axisLine={false} tickLine={false} />
                <YAxis yAxisId="right" orientation="right" tick={{ fontSize: 11, fill: "#6b7264" }} axisLine={false} tickLine={false} />
                <Tooltip contentStyle={chartTooltipStyle} />
                <Legend wrapperStyle={{ fontSize: 12 }} />
                <Bar yAxisId="left" dataKey="inferenceMs" name="Inference ms/image" fill="#438651" radius={[3, 3, 0, 0]} />
                <Bar yAxisId="right" dataKey="sizeKB" name="Model size (KB)" fill="#a98b4f" radius={[3, 3, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </ChartCard>
      </section>

      <Card>
        <CardContent className="p-5 text-xs leading-relaxed text-ink-muted">
          <p className="font-semibold text-ink">What this comparison does not show</p>
          <p className="mt-1">
            Both models are lightweight handcrafted-feature baselines. These numbers do not establish that either model is safe for field use. A model with
            higher calibrated confidence can still be wrong, and a model with higher macro-F1 on this sample can fail on another dataset.
            {report.summary.evaluation_images ? ` Evaluation images: ${report.summary.evaluation_images}.` : ""}
          </p>
        </CardContent>
      </Card>
    </div>
  );
}
