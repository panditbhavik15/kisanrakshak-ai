import { AlertTriangle, Database } from "lucide-react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { PageHeader } from "@/components/shared/Headers";
import { ChartCard } from "@/components/shared/ChartCard";
import { EmptyState, ErrorState, LoadingState } from "@/components/shared/States";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { useResearchReport } from "@/research/useResearchReport";
import { formatNumber, formatPercent, prettyLabel } from "@/research/format";
import { useState } from "react";

const chartTooltipStyle = {
  borderRadius: 8,
  border: "1px solid #e4e1d6",
  background: "#fff",
  fontSize: 12,
  boxShadow: "0 4px 12px rgba(0,0,0,0.06)",
};

export default function DatasetEvaluation() {
  const { report, loading, error, reload } = useResearchReport();
  const [datasetName, setDatasetName] = useState("");
  const [evaluationKey, setEvaluationKey] = useState("");

  if (loading) {
    return (
      <div>
        <PageHeader title="Dataset Evaluation" subtitle="Cross-dataset metrics, provenance and data-quality checks." />
        <LoadingState rows={5} />
      </div>
    );
  }
  if (error) {
    return (
      <div>
        <PageHeader title="Dataset Evaluation" subtitle="Cross-dataset metrics, provenance and data-quality checks." />
        <ErrorState title="Research report unavailable" message={error} onRetry={reload} />
      </div>
    );
  }
  if (!report) {
    return (
      <div>
        <PageHeader title="Dataset Evaluation" subtitle="Cross-dataset metrics, provenance and data-quality checks." />
        <EmptyState icon={Database} title="No generated report" description="Run the evaluation CLI to compute dataset metrics." />
      </div>
    );
  }

  const datasets = report.datasets.evaluation;
  const activeDataset = datasets.find((item) => item.name === datasetName) ?? datasets[0];
  const selections = report.evaluations;
  const activeEvaluation = selections.find((item) => `${item.model}::${item.dataset}` === evaluationKey) ?? selections[0];

  const supportData = Object.entries(activeDataset.class_counts).map(([label, count]) => ({
    name: prettyLabel(label),
    count,
  }));
  const maxCell = Math.max(1, ...activeEvaluation.confusion_matrix.flat());

  return (
    <div className="space-y-6">
      <PageHeader title="Dataset Evaluation" subtitle="Metrics are computed from actual predictions on the bundled public sample." />

      <div role="note" className="flex items-start gap-3 rounded-lg border border-amber-200 bg-amber-wash p-4">
        <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-amber-subtle" aria-hidden="true" />
        <p className="text-xs leading-relaxed text-amber-subtle">{report.summary.headline_disclaimer}</p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Datasets and provenance</CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Dataset</TableHead>
                <TableHead>Role</TableHead>
                <TableHead>Domain</TableHead>
                <TableHead>Images</TableHead>
                <TableHead>Classes</TableHead>
                <TableHead>Imbalance ratio</TableHead>
                <TableHead>Missing classes</TableHead>
                <TableHead>Source / license</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {datasets.map((item) => (
                <TableRow key={item.name}>
                  <TableCell className="font-medium text-ink">{item.name}</TableCell>
                  <TableCell>
                    <Badge variant={item.role === "in_domain" ? "low" : "medium"}>{prettyLabel(item.role)}</Badge>
                  </TableCell>
                  <TableCell>{item.domain}</TableCell>
                  <TableCell>{item.images}</TableCell>
                  <TableCell>{item.class_count}</TableCell>
                  <TableCell>
                    {formatNumber(item.imbalance_ratio, 2)} {item.imbalanced ? <Badge variant="high">Imbalanced</Badge> : null}
                  </TableCell>
                  <TableCell>{item.missing_classes.length ? item.missing_classes.map(prettyLabel).join(", ") : "None"}</TableCell>
                  <TableCell className="max-w-xs text-xs text-ink-muted">
                    <p>{item.source}</p>
                    <p className="mt-1">License: {item.license}</p>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
          <p className="mt-3 text-xs text-ink-muted">
            Training split: {report.datasets.train.name} · {report.datasets.train.fit.images} fit images and {report.datasets.train.calibration.images}{" "}
            calibration images. Leakage rule: {report.leakage.rule} Removed files: {report.leakage.exact_duplicate_files_removed}.
          </p>
        </CardContent>
      </Card>

      <section className="grid gap-4 lg:grid-cols-3">
        <ChartCard title="Class support" description="Actual image count per class in the selected evaluation dataset.">
          <div className="mb-3">
            <Select value={activeDataset.name} onValueChange={setDatasetName}>
              <SelectTrigger aria-label="Select evaluation dataset">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                {datasets.map((item) => (
                  <SelectItem key={item.name} value={item.name}>
                    {item.name}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
          <div className="h-64" role="img" aria-label="Bar chart of class support in the selected dataset">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={supportData} margin={{ top: 8, right: 8, bottom: 34, left: -18 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e4e1d6" vertical={false} />
                <XAxis dataKey="name" tick={{ fontSize: 10, fill: "#6b7264" }} axisLine={false} tickLine={false} angle={-18} textAnchor="end" interval={0} height={46} />
                <YAxis allowDecimals={false} tick={{ fontSize: 11, fill: "#6b7264" }} axisLine={false} tickLine={false} />
                <Tooltip contentStyle={chartTooltipStyle} />
                <Bar dataKey="count" name="Images" fill="#438651" radius={[3, 3, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
          <dl className="mt-2 grid grid-cols-2 gap-2 text-xs">
            <div className="rounded-md border border-line p-2.5">
              <dt className="text-ink-muted">Images</dt>
              <dd className="mt-0.5 font-semibold text-ink">{activeDataset.images}</dd>
            </div>
            <div className="rounded-md border border-line p-2.5">
              <dt className="text-ink-muted">Classes present</dt>
              <dd className="mt-0.5 font-semibold text-ink">{activeDataset.class_count}</dd>
            </div>
            <div className="rounded-md border border-line p-2.5">
              <dt className="text-ink-muted">Smallest / largest class</dt>
              <dd className="mt-0.5 font-semibold text-ink">{activeDataset.smallest_class} / {activeDataset.largest_class}</dd>
            </div>
            <div className="rounded-md border border-line p-2.5">
              <dt className="text-ink-muted">Duplicates / leakage removed</dt>
              <dd className="mt-0.5 font-semibold text-ink">{activeDataset.duplicates_removed} / {activeDataset.leakage_removed}</dd>
            </div>
          </dl>
          {activeDataset.missing_classes.length > 0 && (
            <p className="mt-3 rounded-md border border-amber-200 bg-amber-wash px-3 py-2 text-xs text-amber-subtle">
              Missing in this dataset (present in training): {activeDataset.missing_classes.map(prettyLabel).join(", ")}. These classes are excluded from
              macro averages and predictions outside present labels lower accuracy.
            </p>
          )}
        </ChartCard>

        <ChartCard title="Selected model on selected dataset" description="Choose a model and dataset pair. Metrics come from the report." className="lg:col-span-2">
          <div className="mb-3 max-w-md">
            <Select
              value={`${activeEvaluation.model}::${activeEvaluation.dataset}`}
              onValueChange={setEvaluationKey}
            >
              <SelectTrigger aria-label="Select model and dataset evaluation">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                {selections.map((item) => (
                  <SelectItem key={`${item.model}::${item.dataset}`} value={`${item.model}::${item.dataset}`}>
                    {item.model} on {item.dataset}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
          <dl className="grid grid-cols-2 gap-3 sm:grid-cols-4">
            {[
              ["Samples", String(activeEvaluation.samples)],
              ["Accuracy", formatNumber(activeEvaluation.metrics.accuracy)],
              ["Macro-F1", formatNumber(activeEvaluation.metrics.macro_f1)],
              ["ECE after", formatNumber(activeEvaluation.calibration_after.ece)],
              ["ECE before", formatNumber(activeEvaluation.calibration_before.ece)],
              ["NLL after", formatNumber(activeEvaluation.calibration_after.nll)],
              ["Abstention rate", formatPercent(activeEvaluation.abstention.abstention_rate)],
              ["Coverage", formatPercent(activeEvaluation.abstention.coverage)],
            ].map(([label, value]) => (
              <div key={label} className="rounded-md border border-line p-3">
                <dt className="text-xs text-ink-muted">{label}</dt>
                <dd className="mt-1 font-display text-lg font-semibold text-ink">{value}</dd>
              </div>
            ))}
          </dl>
          <p className="mt-3 text-xs text-ink-muted">
            Threshold {formatPercent(activeEvaluation.abstention.threshold, 0)} · Temperature {activeEvaluation.temperature.toFixed(3)} · Selective accuracy{" "}
            {activeEvaluation.abstention.selective_accuracy === null ? "n/a" : formatPercent(activeEvaluation.abstention.selective_accuracy)} ·
            Inference {activeEvaluation.inference_ms_per_image.toFixed(2)} ms/image.
            {activeEvaluation.predicted_missing_classes.length > 0
              ? ` Predictions outside present labels: ${activeEvaluation.predicted_missing_classes.map(prettyLabel).join(", ")}.`
              : ""}
          </p>
        </ChartCard>
      </section>

      <section className="grid gap-4 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Confusion matrix — {activeEvaluation.model} on {activeEvaluation.dataset}</CardTitle>
          </CardHeader>
          <CardContent>
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>True \ predicted</TableHead>
                  {activeEvaluation.confusion_matrix_labels.map((label) => (
                    <TableHead key={label}>{prettyLabel(label)}</TableHead>
                  ))}
                </TableRow>
              </TableHeader>
              <TableBody>
                {activeEvaluation.confusion_matrix.map((row, rowIndex) => (
                  <TableRow key={activeEvaluation.confusion_matrix_labels[rowIndex]}>
                    <TableCell className="font-medium text-ink">{prettyLabel(activeEvaluation.confusion_matrix_labels[rowIndex])}</TableCell>
                    {row.map((value, colIndex) => (
                      <TableCell
                        key={colIndex}
                        style={{
                          backgroundColor: value > 0 ? `rgba(67, 134, 81, ${0.08 + 0.42 * (value / maxCell)})` : undefined,
                        }}
                      >
                        {value}
                      </TableCell>
                    ))}
                  </TableRow>
                ))}
              </TableBody>
            </Table>
            <p className="mt-2 text-xs text-ink-muted">Rows are true labels; columns are predicted labels. Darker cells are larger counts.</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Per-class metrics — {activeEvaluation.model} on {activeEvaluation.dataset}</CardTitle>
          </CardHeader>
          <CardContent>
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Class</TableHead>
                  <TableHead>Support</TableHead>
                  <TableHead>Precision</TableHead>
                  <TableHead>Recall</TableHead>
                  <TableHead>F1</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {activeEvaluation.metrics.per_class.map((item) => (
                  <TableRow key={item.label}>
                    <TableCell className="font-medium text-ink">{prettyLabel(item.label)}</TableCell>
                    <TableCell>{item.support}</TableCell>
                    <TableCell>{formatNumber(item.precision)}</TableCell>
                    <TableCell>{formatNumber(item.recall)}</TableCell>
                    <TableCell>{formatNumber(item.f1)}</TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
            <p className="mt-2 text-xs text-ink-muted">
              Macro average is over the {activeEvaluation.metrics.labels.length} classes present in this split. Missing classes are reported above.
            </p>
          </CardContent>
        </Card>
      </section>
    </div>
  );
}
