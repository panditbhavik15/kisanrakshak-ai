import { Link } from "react-router-dom";
import {
  AlertTriangle,
  BarChart3,
  Database,
  Eye,
  FileText,
  FlaskConical,
  Images,
  LayoutDashboard,
  ScanSearch,
  Settings,
  Tags,
} from "lucide-react";
import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { PageHeader } from "@/components/shared/Headers";
import { MetricCard } from "@/components/shared/MetricCard";
import { ChartCard } from "@/components/shared/ChartCard";
import { EmptyState, ErrorState, LoadingState } from "@/components/shared/States";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { useResearchReport } from "@/research/useResearchReport";
import { formatNumber, formatPercent, prettyLabel, toPercent } from "@/research/format";

const quickLinks = [
  { to: "/research/predict", title: "Disease Prediction", description: "Upload a leaf image and get a calibrated prediction with abstention.", icon: ScanSearch },
  { to: "/research/explain", title: "Explainability", description: "See which image regions changed the model output. Download the overlay.", icon: Eye },
  { to: "/research/datasets", title: "Dataset Evaluation", description: "Inspect dataset provenance, missing classes, metrics and confusion matrices.", icon: Database },
  { to: "/research/models", title: "Model Comparison", description: "Compare models, calibration, inference time, size and memory.", icon: BarChart3 },
  { to: "/research/reports", title: "Research Reports", description: "Download JSON, CSV, HTML and PDF reports generated from actual results.", icon: FileText },
  { to: "/research/settings", title: "Settings", description: "Set the local API address and default abstention threshold.", icon: Settings },
];

const chartTooltipStyle = {
  borderRadius: 8,
  border: "1px solid #e4e1d6",
  background: "#fff",
  fontSize: 12,
  boxShadow: "0 4px 12px rgba(0,0,0,0.06)",
};

export default function ResearchOverview() {
  const { report, loading, error, reload } = useResearchReport();

  if (loading) {
    return (
      <div>
        <PageHeader title="Research Overview" subtitle="Model reliability and explainability engine." />
        <LoadingState rows={5} />
      </div>
    );
  }

  if (error) {
    return (
      <div>
        <PageHeader title="Research Overview" subtitle="Model reliability and explainability engine." />
        <ErrorState
          title="Research report unavailable"
          message={`${error} Run: python -m kisanrakshak.evaluate --config configs/evaluation.yaml`}
          onRetry={reload}
        />
      </div>
    );
  }

  if (!report) {
    return (
      <div>
        <PageHeader title="Research Overview" subtitle="Model reliability and explainability engine." />
        <EmptyState icon={FlaskConical} title="No generated report" description="Run the evaluation CLI to create a report from actual results." />
      </div>
    );
  }

  const chartData = report.evaluations.map((row) => ({
    name: `${prettyLabel(row.model)} / ${row.dataset}`,
    accuracy: toPercent(row.metrics.accuracy),
    macroF1: toPercent(row.metrics.macro_f1),
  }));

  const inDomain = report.evaluations.filter((row) => row.role === "in_domain");
  const crossDomain = report.evaluations.filter((row) => row.role !== "in_domain");
  const mean = (values: number[]) => (values.length ? values.reduce((a, b) => a + b, 0) / values.length : 0);
  const inDomainF1 = mean(inDomain.map((row) => row.metrics.macro_f1));
  const crossDomainF1 = mean(crossDomain.map((row) => row.metrics.macro_f1));
  const best = report.model_comparison.find((row) => row.model === report.summary.best_model_by_sample_mean_macro_f1);

  return (
    <div className="space-y-7">
      <PageHeader title="Research Overview" subtitle="Reliability, calibration and cross-dataset evaluation from computed results.">
        <Badge variant="outline">{report.run_label}</Badge>
      </PageHeader>

      <div role="note" className="flex items-start gap-3 rounded-lg border border-amber-200 bg-amber-wash p-4">
        <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-amber-subtle" aria-hidden="true" />
        <div className="text-xs leading-relaxed text-amber-subtle">
          <p className="font-semibold">Sample-level evidence only</p>
          <p className="mt-0.5">{report.summary.headline_disclaimer}</p>
        </div>
      </div>

      <section aria-label="Key metrics" className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <MetricCard title="Models evaluated" value={String(report.summary.models)} icon={FlaskConical} sub={`Run ${report.summary.evaluation_datasets} evaluation datasets`} />
        <MetricCard title="Evaluation images" value={String(report.summary.evaluation_images)} icon={Images} sub={`${report.summary.training_images} fit / ${report.summary.calibration_images} calibration`} />
        <MetricCard title="Classes in training" value={String(report.summary.classes.length)} icon={Tags} sub="Macro metrics average over present classes" />
        <MetricCard
          title="Highest sample mean macro-F1"
          value={prettyLabel(report.summary.best_model_by_sample_mean_macro_f1)}
          icon={LayoutDashboard}
          tone="good"
          sub={best ? `Macro-F1 ${formatNumber(best.mean_macro_f1)} · rank 1 on this sample` : undefined}
        />
      </section>

      <section className="grid gap-4 lg:grid-cols-3">
        <ChartCard title="Computed metrics by model and dataset" description="Accuracy and macro-F1 from actual predictions. Higher is better." className="lg:col-span-2">
          <div className="h-72" role="img" aria-label="Bar chart of accuracy and macro F1 by model and dataset">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData} margin={{ top: 8, right: 8, bottom: 42, left: -12 }}>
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

        <Card>
          <CardContent className="space-y-4 p-5">
            <div>
              <p className="text-xs font-semibold uppercase tracking-wide text-ink-muted">Domain gap on this sample</p>
              <p className="mt-1 text-xs text-ink-muted">Mean macro-F1 across models and datasets.</p>
            </div>
            <div className="rounded-md border border-line bg-leaf-50/50 p-3">
              <p className="text-xs text-ink-muted">In-domain</p>
              <p className="mt-0.5 font-display text-2xl font-semibold text-ink">{formatPercent(inDomainF1)}</p>
            </div>
            <div className="rounded-md border border-line bg-amber-wash/60 p-3">
              <p className="text-xs text-ink-muted">Cross-domain</p>
              <p className="mt-0.5 font-display text-2xl font-semibold text-ink">{formatPercent(crossDomainF1)}</p>
            </div>
            <p className="text-xs leading-relaxed text-ink-muted">
              This gap is computed from {report.datasets.evaluation.length} evaluation datasets. It describes this small sample only and does not establish general robustness.
            </p>
            <Button asChild variant="outline" size="sm">
              <Link to="/research/datasets">Inspect datasets</Link>
            </Button>
          </CardContent>
        </Card>
      </section>

      <section>
        <h2 className="font-display text-lg font-semibold tracking-tight text-ink">Explore the engine</h2>
        <div className="mt-3 grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
          {quickLinks.map((item) => (
            <Link key={item.to} to={item.to} className="group">
              <Card className="h-full p-4 transition-shadow hover:shadow-[0_2px_8px_rgba(35,39,31,0.08)]">
                <div className="flex items-start gap-3">
                  <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-md bg-leaf-50 text-leaf-700">
                    <item.icon className="h-4 w-4" aria-hidden="true" />
                  </span>
                  <div>
                    <p className="text-sm font-semibold text-ink group-hover:text-leaf-700">{item.title}</p>
                    <p className="mt-1 text-xs leading-relaxed text-ink-muted">{item.description}</p>
                  </div>
                </div>
              </Card>
            </Link>
          ))}
        </div>
      </section>

      <p className="text-xs text-ink-muted">
        Generated {new Date(report.generated_at_utc).toLocaleString()} · Engine {report.engine_version} · Report schema {report.schema_version}
      </p>
    </div>
  );
}
