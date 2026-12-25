import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import {
  Activity,
  AlertTriangle,
  BarChart3,
  CheckCircle2,
  FlaskConical,
  Gauge,
  Layers,
  ShieldAlert,
} from "lucide-react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { PageHeader, SectionHeader } from "@/components/shared/Headers";
import { ChartCard } from "@/components/shared/ChartCard";
import { MetricCard } from "@/components/shared/MetricCard";
import reportData from "@/data/robustnessReport.json";

const tooltipStyle = {
  borderRadius: 8,
  border: "1px solid #e4e1d6",
  background: "#fff",
  fontSize: 12,
  boxShadow: "0 4px 12px rgba(0,0,0,0.06)",
};

const pct = (v: number | null | undefined) =>
  typeof v === "number" ? `${(v * 100).toFixed(1)}%` : "—";

const fmt = (v: number | null | undefined, digits = 3) =>
  typeof v === "number" ? v.toFixed(digits) : "—";

export default function RobustnessDashboard() {
  const {
    data_origin,
    data_warning,
    primary_model,
    baseline_model,
    abstention_threshold,
    corruption_suite,
    domain_shift,
    calibration,
    failure_analysis,
    scorecard,
    statistics,
    experiments,
  } = reportData;

  const reliabilityPlotData = calibration.overall.reliability_bins
    .filter((b) => b.count > 0)
    .map((b) => ({
      bin: b.bin,
      confidence: Number((b.avg_confidence * 100).toFixed(1)),
      accuracy: Number((b.avg_accuracy * 100).toFixed(1)),
      ideal: Number((b.avg_confidence * 100).toFixed(1)),
      count: b.count,
    }));

  const mcnemar = statistics.paired_mcnemar_a_vs_b;
  const accDiff = statistics.paired_bootstrap_acc_diff_a_minus_b;

  return (
    <div className="space-y-6">
      <PageHeader
        title="Robustness & Research Validation"
        subtitle={`Offline evaluation engine · ${primary_model} vs ${baseline_model} · Abstention threshold ${abstention_threshold}`}
      />

      <Card className="border-amber-300 bg-amber-wash/60">
        <CardContent className="flex items-start gap-3 py-3.5 text-sm text-ink">
          <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-amber-subtle" aria-hidden="true" />
          <div>
            <p className="font-medium">
              Data Origin:{" "}
              <Badge variant="outline" className="ml-1 font-mono text-xs">
                {data_origin}
              </Badge>
            </p>
            <p className="mt-0.5 text-xs text-ink-muted">{data_warning}</p>
          </div>
        </CardContent>
      </Card>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <MetricCard
          title="Clean Accuracy"
          value={pct(corruption_suite.clean.accuracy)}
          sub={`Macro F1 ${fmt(corruption_suite.clean.macro_f1)} · n=${corruption_suite.clean.n}`}
          icon={CheckCircle2}
          tone="good"
        />
        <MetricCard
          title="Mean Corrupted Acc"
          value={pct(corruption_suite.summary.mean_corrupted_accuracy)}
          sub={`Retention ${pct(corruption_suite.summary.mean_relative_retention)} · Drop ${pct(corruption_suite.summary.mean_accuracy_drop)}`}
          icon={Activity}
          tone="warn"
        />
        <MetricCard
          title="Calibration (ECE / Brier)"
          value={fmt(calibration.overall.ece)}
          sub={`Brier ${fmt(calibration.overall.brier_score)} · MCE ${fmt(calibration.overall.mce)}`}
          icon={Gauge}
          tone="default"
        />
        <MetricCard
          title="Failures Logged"
          value={String(failure_analysis.total_failures)}
          sub={`${failure_analysis.high_confidence_errors} high-conf errors · Score ${fmt(scorecard.composite_score)}`}
          icon={ShieldAlert}
          tone={failure_analysis.high_confidence_errors > 0 ? "danger" : "good"}
        />
      </div>

      <Tabs defaultValue="overview" className="space-y-4">
        <TabsList className="flex h-auto flex-wrap gap-1">
          <TabsTrigger value="overview">Robustness Overview</TabsTrigger>
          <TabsTrigger value="domain">Domain Shift</TabsTrigger>
          <TabsTrigger value="calibration">Calibration</TabsTrigger>
          <TabsTrigger value="failures">Failure Analysis</TabsTrigger>
          <TabsTrigger value="scorecard">Scorecard</TabsTrigger>
          <TabsTrigger value="experiments">Experiments & Stats</TabsTrigger>
        </TabsList>

        <TabsContent value="overview" className="space-y-4">
          <ChartCard
            title="Image Corruption Robustness (Clean vs Perturbed)"
            description={`Evaluated across ${corruption_suite.summary.num_corruptions} perturbations on real image pixels. Worst: ${corruption_suite.summary.worst_corruption}`}
          >
            <div className="h-80 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={corruption_suite.corruptions} margin={{ bottom: 52, left: 4, right: 8 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e4e1d6" />
                  <XAxis dataKey="name" angle={-35} textAnchor="end" interval={0} tick={{ fontSize: 11 }} />
                  <YAxis domain={[0, 1]} tick={{ fontSize: 11 }} />
                  <Tooltip contentStyle={tooltipStyle} />
                  <Legend wrapperStyle={{ fontSize: 12 }} />
                  <ReferenceLine
                    y={corruption_suite.clean.accuracy}
                    stroke="#a93c30"
                    strokeDasharray="4 4"
                    label={{ value: `Clean (${fmt(corruption_suite.clean.accuracy, 2)})`, position: "insideTopRight", fontSize: 11 }}
                  />
                  <Bar dataKey="accuracy" name="Corrupted Accuracy" fill="#2e6f40" radius={[4, 4, 0, 0]} />
                  <Bar dataKey="macro_f1" name="Macro F1" fill="#b4791c" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </ChartCard>

          <Card>
            <CardHeader>
              <CardTitle>Degradation Table</CardTitle>
              <CardDescription>Exact clean-minus-corrupted metric deltas per perturbation</CardDescription>
            </CardHeader>
            <CardContent className="overflow-x-auto">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Corruption</TableHead>
                    <TableHead>Family</TableHead>
                    <TableHead className="text-right">Accuracy</TableHead>
                    <TableHead className="text-right">Macro F1</TableHead>
                    <TableHead className="text-right">Acc Drop</TableHead>
                    <TableHead className="text-right">Retention</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {corruption_suite.corruptions.map((c) => (
                    <TableRow key={c.name}>
                      <TableCell className="font-mono text-xs">{c.name}</TableCell>
                      <TableCell className="text-xs text-ink-muted">{c.family}</TableCell>
                      <TableCell className="text-right font-mono text-xs">{pct(c.accuracy)}</TableCell>
                      <TableCell className="text-right font-mono text-xs">{fmt(c.macro_f1)}</TableCell>
                      <TableCell className="text-right font-mono text-xs">{pct(c.accuracy_drop)}</TableCell>
                      <TableCell className="text-right font-mono text-xs">{pct(c.relative_retention)}</TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="domain" className="space-y-4">
          <div className="grid gap-4 lg:grid-cols-2">
            <ChartCard
              title="Domain-wise Performance"
              description={`Source domain: ${domain_shift.source_domain}`}
            >
              <div className="h-72 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={domain_shift.domains}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e4e1d6" />
                    <XAxis dataKey="domain" tick={{ fontSize: 11 }} />
                    <YAxis domain={[0, 1]} tick={{ fontSize: 11 }} />
                    <Tooltip contentStyle={tooltipStyle} />
                    <Legend wrapperStyle={{ fontSize: 12 }} />
                    <Bar dataKey="accuracy" name="Accuracy" fill="#2e6f40" radius={[4, 4, 0, 0]} />
                    <Bar dataKey="macro_f1" name="Macro F1" fill="#b4791c" radius={[4, 4, 0, 0]} />
                    <Bar dataKey="abstention_rate" name="Abstention Rate" fill="#7c877c" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </ChartCard>

            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Layers className="h-4 w-4 text-leaf-700" aria-hidden="true" />
                  Distribution Shift Distances
                </CardTitle>
                <CardDescription>Source-to-target Wasserstein-1, PSI, and generalization gap</CardDescription>
              </CardHeader>
              <CardContent className="overflow-x-auto">
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>Target</TableHead>
                      <TableHead className="text-right">Acc Gap</TableHead>
                      <TableHead className="text-right">Retention</TableHead>
                      <TableHead className="text-right">Wasserstein</TableHead>
                      <TableHead className="text-right">PSI</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {domain_shift.shifts.map((s) => (
                      <TableRow key={s.target}>
                        <TableCell className="font-mono text-xs">{s.target}</TableCell>
                        <TableCell className="text-right font-mono text-xs">{pct(s.accuracy_gap)}</TableCell>
                        <TableCell className="text-right font-mono text-xs">{pct(s.retention_ratio)}</TableCell>
                        <TableCell className="text-right font-mono text-xs">{fmt(s.mean_wasserstein)}</TableCell>
                        <TableCell className="text-right font-mono text-xs">{fmt(s.mean_psi)}</TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
                <div className="mt-4 space-y-1 text-xs text-ink-muted">
                  <p className="font-medium text-ink">Documented dataset limitations:</p>
                  <ul className="list-disc space-y-1 pl-4">
                    {domain_shift.limitations.map((lim) => (
                      <li key={lim}>{lim}</li>
                    ))}
                  </ul>
                </div>
              </CardContent>
            </Card>
          </div>
        </TabsContent>

        <TabsContent value="calibration" className="space-y-4">
          <div className="grid gap-4 lg:grid-cols-2">
            <ChartCard
              title="Reliability Diagram"
              description={`Pooled domains · ECE=${fmt(calibration.overall.ece)}, Brier=${fmt(calibration.overall.brier_score)}, MCE=${fmt(calibration.overall.mce)}`}
            >
              <div className="h-72 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={reliabilityPlotData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e4e1d6" />
                    <XAxis dataKey="bin" tick={{ fontSize: 11 }} />
                    <YAxis domain={[0, 100]} unit="%" tick={{ fontSize: 11 }} />
                    <Tooltip contentStyle={tooltipStyle} />
                    <Legend wrapperStyle={{ fontSize: 12 }} />
                    <Line type="monotone" dataKey="ideal" name="Perfect" stroke="#8a8f85" strokeDasharray="4 4" dot={false} />
                    <Line type="monotone" dataKey="accuracy" name="Empirical Accuracy %" stroke="#2e6f40" strokeWidth={2} />
                    <Line type="monotone" dataKey="confidence" name="Mean Confidence %" stroke="#b4791c" strokeWidth={2} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </ChartCard>

            <Card>
              <CardHeader>
                <CardTitle>Calibration Comparison</CardTitle>
                <CardDescription>Across models and domains (reuses uncertainty.calibration ECE)</CardDescription>
              </CardHeader>
              <CardContent className="overflow-x-auto">
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>Run</TableHead>
                      <TableHead className="text-right">Acc</TableHead>
                      <TableHead className="text-right">ECE</TableHead>
                      <TableHead className="text-right">Brier</TableHead>
                      <TableHead className="text-right">Post-TS ECE</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {calibration.comparison.map((row) => (
                      <TableRow key={row.name}>
                        <TableCell className="text-xs font-medium">{row.name}</TableCell>
                        <TableCell className="text-right font-mono text-xs">{pct(row.accuracy)}</TableCell>
                        <TableCell className="text-right font-mono text-xs">{fmt(row.ece)}</TableCell>
                        <TableCell className="text-right font-mono text-xs">{fmt(row.brier_score)}</TableCell>
                        <TableCell className="text-right font-mono text-xs">{fmt(row.ece_after_ts)}</TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </CardContent>
            </Card>
          </div>
        </TabsContent>

        <TabsContent value="failures" className="space-y-4">
          <div className="grid gap-4 lg:grid-cols-2">
            <Card>
              <CardHeader>
                <CardTitle>Error Breakdown by True Class</CardTitle>
                <CardDescription>{failure_analysis.methodology_note}</CardDescription>
              </CardHeader>
              <CardContent>
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>Class</TableHead>
                      <TableHead className="text-right">Total</TableHead>
                      <TableHead className="text-right">Errors</TableHead>
                      <TableHead className="text-right">Error Rate</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {failure_analysis.errors_by_class.map((e) => (
                      <TableRow key={e.class_name}>
                        <TableCell className="font-mono text-xs">{e.class_name}</TableCell>
                        <TableCell className="text-right font-mono text-xs">{e.total}</TableCell>
                        <TableCell className="text-right font-mono text-xs">{e.errors}</TableCell>
                        <TableCell className="text-right font-mono text-xs">{pct(e.error_rate)}</TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Top Confusion Pairs</CardTitle>
                <CardDescription>Most frequent true → predicted misclassifications</CardDescription>
              </CardHeader>
              <CardContent>
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>True</TableHead>
                      <TableHead>Predicted</TableHead>
                      <TableHead className="text-right">Count</TableHead>
                      <TableHead className="text-right">Mean Conf</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {failure_analysis.top_confusion_pairs.map((p) => (
                      <TableRow key={`${p.true_label}-${p.pred_label}`}>
                        <TableCell className="font-mono text-xs">{p.true_label}</TableCell>
                        <TableCell className="font-mono text-xs">{p.pred_label}</TableCell>
                        <TableCell className="text-right font-mono text-xs">{p.count}</TableCell>
                        <TableCell className="text-right font-mono text-xs">{fmt(p.mean_confidence)}</TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </CardContent>
            </Card>
          </div>

          <SectionHeader title="Failure Case Gallery" description="Observed prediction facts separated from unverified hypothesized causes" />
          <div className="grid gap-3 md:grid-cols-2 lg:grid-cols-3">
            {failure_analysis.gallery.slice(0, 9).map((item) => (
              <Card key={item.image_id} className="text-xs">
                <CardHeader className="pb-2">
                  <div className="flex items-center justify-between gap-2">
                    <CardTitle className="font-mono text-xs">{item.image_id}</CardTitle>
                    <Badge variant={item.high_confidence_error ? "critical" : "medium"}>
                      {item.high_confidence_error ? "High-conf error" : "Borderline"}
                    </Badge>
                  </div>
                  <CardDescription>{item.domain} · {item.corruption}</CardDescription>
                </CardHeader>
                <CardContent className="space-y-2">
                  <div>
                    <p className="font-medium text-ink">Observed:</p>
                    <p className="text-ink-muted">{item.observed.fact}</p>
                  </div>
                  <div>
                    <p className="font-medium text-amber-subtle">Hypothesized ({item.hypothesized_cause.status}):</p>
                    <ul className="list-disc space-y-0.5 pl-4 text-ink-muted">
                      {item.hypothesized_cause.possible_causes.map((c: string) => (
                        <li key={c}>{c}</li>
                      ))}
                    </ul>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        </TabsContent>

        <TabsContent value="scorecard" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <BarChart3 className="h-4 w-4 text-leaf-700" aria-hidden="true" />
                Transparent Robustness Scorecard — Weighted Composite: {fmt(scorecard.composite_score)}
              </CardTitle>
              <CardDescription>{scorecard.ranking_disclaimer}</CardDescription>
            </CardHeader>
            <CardContent className="overflow-x-auto">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Dimension</TableHead>
                    <TableHead>Formula</TableHead>
                    <TableHead className="text-right">Score</TableHead>
                    <TableHead className="text-right">Weight</TableHead>
                    <TableHead className="text-right">Contribution</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {scorecard.components.map((c) => (
                    <TableRow key={c.key}>
                      <TableCell className="font-medium text-xs">{c.label}</TableCell>
                      <TableCell className="font-mono text-xs text-ink-muted">{c.formula}</TableCell>
                      <TableCell className="text-right font-mono text-xs">{fmt(c.score)}</TableCell>
                      <TableCell className="text-right font-mono text-xs">{pct(c.weight)}</TableCell>
                      <TableCell className="text-right font-mono text-xs font-semibold">{fmt(c.weighted_contribution)}</TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
              <div className="mt-4 space-y-1 text-xs text-ink-muted">
                <p className="font-medium text-ink">Limitations:</p>
                <ul className="list-disc space-y-1 pl-4">
                  {scorecard.limitations.map((l) => (
                    <li key={l}>{l}</li>
                  ))}
                </ul>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="experiments" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <FlaskConical className="h-4 w-4 text-leaf-700" aria-hidden="true" />
                Experiment Comparison Registry
              </CardTitle>
              <CardDescription>Offline versioned runs exported to JSON & CSV</CardDescription>
            </CardHeader>
            <CardContent className="overflow-x-auto">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>ID</TableHead>
                    <TableHead>Model</TableHead>
                    <TableHead className="text-right">Clean Acc</TableHead>
                    <TableHead className="text-right">Corrupted Acc</TableHead>
                    <TableHead className="text-right">Domain Acc</TableHead>
                    <TableHead className="text-right">ECE</TableHead>
                    <TableHead className="text-right">Scorecard</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {experiments.map((e) => (
                    <TableRow key={e.experiment_id}>
                      <TableCell className="font-mono text-xs">{e.experiment_id}</TableCell>
                      <TableCell className="text-xs">{e.model_name} v{e.model_version}</TableCell>
                      <TableCell className="text-right font-mono text-xs">{pct(e.clean_accuracy)}</TableCell>
                      <TableCell className="text-right font-mono text-xs">{pct(e.mean_corrupted_accuracy)}</TableCell>
                      <TableCell className="text-right font-mono text-xs">{pct(e.domain_accuracy)}</TableCell>
                      <TableCell className="text-right font-mono text-xs">{fmt(e.ece)}</TableCell>
                      <TableCell className="text-right font-mono text-xs font-semibold">{fmt(e.scorecard_composite)}</TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Statistical Validation (Seed {statistics.seed})</CardTitle>
              <CardDescription>Bootstrap 95% confidence intervals and paired McNemar comparison</CardDescription>
            </CardHeader>
            <CardContent className="grid gap-4 text-xs md:grid-cols-2">
              <div className="space-y-1.5 rounded-md border p-3">
                <p className="font-semibold text-ink">Bootstrap 95% CIs (n={statistics.accuracy_ci_model_a.n})</p>
                <p>LogReg Accuracy: <span className="font-mono">{fmt(statistics.accuracy_ci_model_a.estimate)} [{fmt(statistics.accuracy_ci_model_a.ci_low)}, {fmt(statistics.accuracy_ci_model_a.ci_high)}]</span></p>
                <p>LogReg Macro F1: <span className="font-mono">{fmt(statistics.macro_f1_ci_model_a.estimate)} [{fmt(statistics.macro_f1_ci_model_a.ci_low)}, {fmt(statistics.macro_f1_ci_model_a.ci_high)}]</span></p>
                <p>Centroid Accuracy: <span className="font-mono">{fmt(statistics.accuracy_ci_model_b.estimate)} [{fmt(statistics.accuracy_ci_model_b.ci_low)}, {fmt(statistics.accuracy_ci_model_b.ci_high)}]</span></p>
                <p>Paired Diff (A−B): <span className="font-mono">{fmt(accDiff.diff)} [{fmt(accDiff.ci_low)}, {fmt(accDiff.ci_high)}]</span></p>
              </div>
              <div className="space-y-1.5 rounded-md border p-3">
                <p className="font-semibold text-ink">Paired McNemar Test ({mcnemar.test_used})</p>
                <p>Assumptions satisfied: <span className="font-mono">{String(mcnemar.assumptions_satisfied)}</span></p>
                <p>A-only / B-only correct: <span className="font-mono">{mcnemar.a_only_correct} / {mcnemar.b_only_correct}</span> (discordant={mcnemar.discordant_pairs})</p>
                <p>Statistic / p-value: <span className="font-mono">{fmt(mcnemar.statistic)} / {mcnemar.p_value}</span></p>
                <p className="text-ink-muted">{mcnemar.note}</p>
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
}
