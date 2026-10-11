import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { CloudRain, Droplets, Sprout, ThermometerSun, TrendingUp } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { PageHeader, SectionHeader } from "@/components/shared/Headers";
import { ChartCard } from "@/components/shared/ChartCard";
import { RiskBadge } from "@/components/shared/Badges";
import { useI18n } from "@/i18n/LanguageContext";
import { currentFarm, riskTrend, weather } from "@/data/mock";
import type { RiskLevel } from "@/types";

const tooltipStyle = {
  borderRadius: 8,
  border: "1px solid #e4e1d6",
  background: "#fff",
  fontSize: 12,
  boxShadow: "0 4px 12px rgba(0,0,0,0.06)",
};

const riskFactors = [
  {
    icon: Droplets,
    factor: "Sustained humidity above 70%",
    contribution: 32,
    detail: "Leaf wetness duration is the strongest early-blight driver at the fruiting stage.",
  },
  {
    icon: CloudRain,
    factor: "Rain expected within 48 hours",
    contribution: 24,
    detail: "Splash dispersal moves spores between lower leaves and neighbouring plants.",
  },
  {
    icon: Sprout,
    factor: "Fruiting stage susceptibility",
    contribution: 18,
    detail: "Canopy is dense; airflow is reduced and the plant directs energy to fruit.",
  },
  {
    icon: TrendingUp,
    factor: "Regional outbreak 6 km away",
    contribution: 16,
    detail: "Pimpalgaon cluster has 11 affected tomato farms reported since 22 Sep.",
  },
  {
    icon: ThermometerSun,
    factor: "Warm nights (22–23 °C)",
    contribution: 10,
    detail: "Within the optimal temperature band for Alternaria spore germination.",
  },
];

export default function RiskPrediction() {
  const { t } = useI18n();

  const metrics: { title: string; value: string; level: RiskLevel; sub: string }[] = [
    { title: t("risk.3day"), value: "54%", level: "medium", sub: "Early blight spread in east plot" },
    { title: t("risk.7day"), value: "68%", level: "high", sub: "Rises to high if rain confirms" },
    { title: t("risk.outbreak"), value: "31%", level: "medium", sub: "Whitefly counts trending up" },
  ];

  return (
    <div>
      <PageHeader
        title={t("nav.risk")}
        subtitle={`${t("page.risk.sub")} · ${currentFarm.crop}, ${currentFarm.cropStage}`}
      />

      <section className="grid gap-4 sm:grid-cols-3" aria-label="Risk summary">
        {metrics.map((m) => (
          <Card key={m.title} className="p-5">
            <p className="text-xs font-medium uppercase tracking-wide text-ink-muted">{m.title}</p>
            <div className="mt-2 flex items-baseline gap-3">
              <p className="font-display text-3xl font-semibold text-ink">{m.value}</p>
              <RiskBadge level={m.level} />
            </div>
            <p className="mt-2 text-xs text-ink-muted">{m.sub}</p>
            <p className="mt-3 text-[11px] text-ink-muted">
              Model confidence: 78% · updated 06:00 today
            </p>
          </Card>
        ))}
      </section>

      <section className="mt-8 grid gap-4 lg:grid-cols-2">
        <ChartCard
          title={t("risk.historical")}
          description="Disease and pest risk index over the last month"
        >
          <div className="h-60" role="img" aria-label="Historical risk trend chart">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={riskTrend} margin={{ top: 8, right: 8, bottom: 0, left: -18 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e4e1d6" vertical={false} />
                <XAxis dataKey="label" tick={{ fontSize: 11, fill: "#6b7264" }} axisLine={false} tickLine={false} />
                <YAxis tick={{ fontSize: 11, fill: "#6b7264" }} axisLine={false} tickLine={false} />
                <Tooltip contentStyle={tooltipStyle} />
                <Legend wrapperStyle={{ fontSize: 12 }} />
                <Line type="monotone" dataKey="diseaseRisk" name="Disease risk" stroke="#a93c30" strokeWidth={2} dot={false} />
                <Line type="monotone" dataKey="pestRisk" name="Pest risk" stroke="#b4791c" strokeWidth={2} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </ChartCard>

        <ChartCard
          title={t("risk.weatherInfluence")}
          description="Rain probability drives the 3-day and 7-day forecast"
        >
          <div className="h-60" role="img" aria-label="Weather influence chart">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={weather.forecast} margin={{ top: 8, right: 8, bottom: 0, left: -18 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e4e1d6" vertical={false} />
                <XAxis dataKey="day" tick={{ fontSize: 11, fill: "#6b7264" }} axisLine={false} tickLine={false} />
                <YAxis tick={{ fontSize: 11, fill: "#6b7264" }} axisLine={false} tickLine={false} unit="%" />
                <Tooltip contentStyle={tooltipStyle} cursor={{ fill: "rgba(67,134,81,0.06)" }} />
                <Bar dataKey="rainChance" name="Rain chance" fill="#438651" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </ChartCard>
      </section>

      <section className="mt-8 grid gap-4 lg:grid-cols-[1.2fr_1fr]">
        <Card>
          <CardContent className="p-5">
            <SectionHeader
              title={t("risk.factors")}
              description="Ranked contribution to the 7-day disease risk"
            />
            <div className="mt-4 space-y-4">
              {riskFactors.map((f) => (
                <div key={f.factor}>
                  <div className="flex items-center justify-between gap-3">
                    <p className="flex items-center gap-2 text-sm font-medium text-ink">
                      <f.icon className="h-4 w-4 shrink-0 text-leaf-600" aria-hidden="true" />
                      {f.factor}
                    </p>
                    <span className="text-xs font-semibold text-ink-muted">{f.contribution}%</span>
                  </div>
                  <Progress
                    value={f.contribution}
                    className="mt-1.5 h-1.5"
                    indicatorClassName={f.contribution >= 30 ? "bg-red-subtle" : f.contribution >= 20 ? "bg-amber-subtle" : "bg-leaf-500"}
                    aria-label={`${f.factor} contribution ${f.contribution}%`}
                  />
                  <p className="mt-1 text-xs text-ink-muted">{f.detail}</p>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        <ChartCard
          title={t("risk.cropStageInfluence")}
          description="Susceptibility by growth stage — you are at fruiting"
        >
          <div className="h-64" role="img" aria-label="Crop stage susceptibility chart">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart
                data={[
                  { stage: "Seedling", susceptibility: 30 },
                  { stage: "Vegetative", susceptibility: 45 },
                  { stage: "Flowering", susceptibility: 65 },
                  { stage: "Fruiting", susceptibility: 85 },
                  { stage: "Maturation", susceptibility: 55 },
                ]}
                margin={{ top: 8, right: 8, bottom: 0, left: -18 }}
              >
                <defs>
                  <linearGradient id="stageFill" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#b4791c" stopOpacity={0.25} />
                    <stop offset="100%" stopColor="#b4791c" stopOpacity={0.03} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#e4e1d6" vertical={false} />
                <XAxis dataKey="stage" tick={{ fontSize: 10, fill: "#6b7264" }} axisLine={false} tickLine={false} />
                <YAxis tick={{ fontSize: 11, fill: "#6b7264" }} axisLine={false} tickLine={false} />
                <Tooltip contentStyle={tooltipStyle} />
                <Area type="monotone" dataKey="susceptibility" name="Susceptibility" stroke="#b4791c" strokeWidth={2} fill="url(#stageFill)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
          <p className="mt-3 rounded-md bg-amber-wash px-3 py-2 text-xs leading-relaxed text-amber-subtle">
            Your crop is at its most susceptible stage. Keep border-row inspections twice weekly
            until harvest.
          </p>
        </ChartCard>
      </section>

      <section className="mt-8" aria-label="Risk level legend">
        <div className="flex flex-wrap items-center gap-3 rounded-lg border border-line bg-surface p-4">
          <span className="text-xs font-semibold uppercase tracking-wide text-ink-muted">Risk scale</span>
          {(["low", "medium", "high", "critical"] as RiskLevel[]).map((lvl) => (
            <RiskBadge key={lvl} level={lvl} />
          ))}
          <span className="text-xs text-ink-muted">
            Labels are always shown alongside colour so status never depends on colour alone.
          </span>
        </div>
      </section>

      <p className="mt-6 pb-8 text-xs text-ink-muted">
        Risk forecasts are decision-support guidance, not guarantees — combine them with field
        scouting and expert advice.
      </p>
    </div>
  );
}
