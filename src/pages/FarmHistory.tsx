import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Card, CardContent } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { PageHeader, SectionHeader } from "@/components/shared/Headers";
import { ChartCard } from "@/components/shared/ChartCard";
import { RiskBadge } from "@/components/shared/Badges";
import { Timeline } from "@/components/shared/Timeline";
import { useI18n } from "@/i18n/LanguageContext";
import { diseaseScans, farmHistory, pestDetections, riskTrend } from "@/data/mock";

export default function FarmHistory() {
  const { t } = useI18n();

  return (
    <div>
      <PageHeader title={t("nav.history")} subtitle={t("page.history.sub")} />

      <section className="grid gap-4 lg:grid-cols-[1fr_360px]">
        <Card>
          <CardContent className="p-5">
            <SectionHeader title="Farm timeline" description="Scans, actions, advisories and outcomes" />
            <div className="mt-5">
              <Timeline events={farmHistory} />
            </div>
          </CardContent>
        </Card>

        <div className="space-y-4">
          <ChartCard title="Crop health history" description="Health index through September">
            <div className="h-44" role="img" aria-label="Crop health history chart">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={riskTrend} margin={{ top: 8, right: 8, bottom: 0, left: -22 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e4e1d6" vertical={false} />
                  <XAxis dataKey="label" tick={{ fontSize: 10, fill: "#6b7264" }} axisLine={false} tickLine={false} />
                  <YAxis domain={[50, 100]} tick={{ fontSize: 10, fill: "#6b7264" }} axisLine={false} tickLine={false} />
                  <Tooltip
                    contentStyle={{
                      borderRadius: 8,
                      border: "1px solid #e4e1d6",
                      background: "#fff",
                      fontSize: 12,
                    }}
                  />
                  <Line type="monotone" dataKey="cropHealth" name="Crop health" stroke="#295434" strokeWidth={2} dot={{ r: 2.5 }} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </ChartCard>

          <Card>
            <CardContent className="p-5">
              <p className="text-sm font-semibold text-ink">Season summary</p>
              <dl className="mt-3 space-y-2.5 text-sm">
                {[
                  ["Total scans", String(diseaseScans.length + pestDetections.length)],
                  ["Diseases detected", String(diseaseScans.length)],
                  ["Pest detections", String(pestDetections.length)],
                  ["Expert-verified", String(diseaseScans.filter((s) => s.expertStatus === "verified").length)],
                  ["Lab referrals", String(diseaseScans.filter((s) => s.expertStatus === "lab-referred").length)],
                ].map(([k, v]) => (
                  <div key={k} className="flex justify-between">
                    <dt className="text-ink-muted">{k}</dt>
                    <dd className="font-medium text-ink">{v}</dd>
                  </div>
                ))}
              </dl>
            </CardContent>
          </Card>
        </div>
      </section>

      <section className="mt-10">
        <SectionHeader title="Disease history" description="All scans recorded for this farm" />
        <div className="mt-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {diseaseScans.map((scan) => (
            <Card key={scan.id} className="p-4">
              <div className="flex items-start justify-between gap-2">
                <div className="min-w-0">
                  <p className="truncate text-sm font-semibold text-ink">{scan.disease.split(" (")[0]}</p>
                  <p className="mt-0.5 text-xs text-ink-muted">
                    {scan.crop} · {scan.date}
                  </p>
                </div>
                <RiskBadge level={scan.risk} />
              </div>
              <div className="mt-3">
                <div className="flex items-center justify-between text-xs text-ink-muted">
                  <span>{t("common.confidence")}</span>
                  <span className="font-medium text-ink">{scan.confidence}%</span>
                </div>
                <Progress
                  value={scan.confidence}
                  className="mt-1 h-1.5"
                  indicatorClassName={scan.confidence < 60 ? "bg-red-subtle" : "bg-leaf-600"}
                />
              </div>
              <p className="mt-3 line-clamp-2 text-xs leading-relaxed text-ink-muted">{scan.recommendation}</p>
              <p className="mt-2 text-[11px] font-medium uppercase tracking-wide text-leaf-600">
                Expert: {scan.expertStatus}
              </p>
            </Card>
          ))}
        </div>
      </section>

      <section className="mt-10 pb-8">
        <SectionHeader title="Pest history" description="Trap readings and outcomes" />
        <div className="mt-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {pestDetections.map((p) => (
            <Card key={p.id} className="p-4">
              <div className="flex items-start justify-between gap-2">
                <div className="min-w-0">
                  <p className="truncate text-sm font-semibold text-ink">{p.pest.split(" (")[0]}</p>
                  <p className="mt-0.5 text-xs text-ink-muted">
                    {p.crop} · {p.date}
                  </p>
                </div>
                <RiskBadge level={p.outbreakRisk} />
              </div>
              <div className="mt-3 flex items-baseline gap-4 text-xs text-ink-muted">
                <span>
                  Count <strong className="text-sm text-ink">{p.count}</strong>
                </span>
                <span>
                  Season avg <strong className="text-sm text-ink">{p.historicalAvgCount}</strong>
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
