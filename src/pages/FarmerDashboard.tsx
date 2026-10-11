import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import {
  Activity,
  ArrowRight,
  Bug,
  CheckCircle2,
  CloudSun,
  Droplets,
  MapPin,
  ScanSearch,
  ShieldAlert,
  Wind,
} from "lucide-react";
import {
  Area,
  AreaChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Progress } from "@/components/ui/progress";
import { MetricCard } from "@/components/shared/MetricCard";
import { AlertCard } from "@/components/shared/AlertCard";
import { ChartCard } from "@/components/shared/ChartCard";
import { SectionHeader } from "@/components/shared/Headers";
import { RiskBadge } from "@/components/shared/Badges";
import { useI18n } from "@/i18n/LanguageContext";
import {
  advisories,
  alerts,
  currentFarm,
  diseaseScans,
  hotspots,
  recentActivity,
  riskTrend,
  weather,
} from "@/data/mock";

const chartTooltipStyle = {
  borderRadius: 8,
  border: "1px solid #e4e1d6",
  background: "#fff",
  fontSize: 12,
  boxShadow: "0 4px 12px rgba(0,0,0,0.06)",
};

export default function FarmerDashboard() {
  const { t } = useI18n();
  const topAlert = alerts.find((a) => !a.read && a.severity !== "low");
  const nearby = hotspots
    .filter((h) => h.kind !== "farm")
    .sort((a, b) => b.farmsAffected - a.farmsAffected)
    .slice(0, 4);
  const openTasks = advisories.filter((a) => !a.done);

  const metrics = [
    { title: t("dash.farmHealth"), value: "82", unit: "/100", icon: Activity, tone: "good" as const, sub: currentFarm.crop + " · " + currentFarm.cropStage },
    { title: t("dash.diseaseRisk"), value: t("common.medium"), icon: ShieldAlert, tone: "warn" as const, sub: t("risk.7day") + ": 68%" },
    { title: t("dash.pestRisk"), value: t("common.low"), icon: Bug, tone: "good" as const, sub: "Whitefly count rising" },
    {
      title: t("dash.weather"),
      value: `${weather.tempC}°C`,
      icon: CloudSun,
      tone: "default" as const,
      sub: `${weather.humidity}% humidity · ${weather.windKph} km/h wind`,
      pulse: true,
    },
  ];

  const weatherDetails = [
    { icon: Droplets, label: "Humidity", value: `${weather.humidity}%` },
    { icon: Wind, label: "Wind", value: `${weather.windKph} km/h` },
    { icon: CloudSun, label: "Rain (24h)", value: `${weather.rainfallMm} mm` },
  ];

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.14em] text-leaf-600">
            {t("nav.dashboard")}
          </p>
          <h1 className="mt-1 font-display text-2xl font-semibold tracking-tight text-ink sm:text-3xl">
            {t("dash.greeting", { name: currentFarm.farmerName.split(" ")[0] })}
          </h1>
          <p className="mt-1 text-sm text-ink-muted">
            {currentFarm.village}, {currentFarm.district} · {currentFarm.farmSizeAcres} acres ·{" "}
            {currentFarm.variety}
          </p>
        </div>
        <Button asChild>
          <Link to="/detect">
            <ScanSearch className="h-4 w-4" /> {t("common.checkCropHealth")}
          </Link>
        </Button>
      </div>

      {topAlert && (
        <motion.div
          initial={{ opacity: 0, y: -6 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.35 }}
        >
          <AlertCard alert={topAlert} />
        </motion.div>
      )}

      <section aria-label="Key metrics" className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {metrics.map((m) => (
          <MetricCard key={m.title} {...m} />
        ))}
      </section>

      <section className="grid gap-4 lg:grid-cols-3">
        <ChartCard
          title={t("dash.cropHealthOverview")}
          description="Crop health index over September"
          className="lg:col-span-2"
        >
          <div className="h-56" role="img" aria-label="Crop health trend chart">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={riskTrend} margin={{ top: 8, right: 8, bottom: 0, left: -18 }}>
                <defs>
                  <linearGradient id="healthFill" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#438651" stopOpacity={0.22} />
                    <stop offset="100%" stopColor="#438651" stopOpacity={0.02} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#e4e1d6" vertical={false} />
                <XAxis dataKey="label" tick={{ fontSize: 11, fill: "#6b7264" }} axisLine={false} tickLine={false} />
                <YAxis domain={[50, 100]} tick={{ fontSize: 11, fill: "#6b7264" }} axisLine={false} tickLine={false} />
                <Tooltip contentStyle={chartTooltipStyle} />
                <Area type="monotone" dataKey="cropHealth" name="Crop health" stroke="#295434" strokeWidth={2} fill="url(#healthFill)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </ChartCard>

        <Card>
          <CardHeader>
            <CardTitle>{t("dash.weather")}</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <p className="text-sm text-ink-muted">{weather.condition}</p>
            <div className="space-y-2.5">
              {weatherDetails.map((w) => (
                <div key={w.label} className="flex items-center justify-between text-sm">
                  <span className="flex items-center gap-2 text-ink-muted">
                    <w.icon className="h-4 w-4" aria-hidden="true" /> {w.label}
                  </span>
                  <span className="font-medium text-ink">{w.value}</span>
                </div>
              ))}
            </div>
            <div className="rounded-md border border-line bg-leaf-50/50 p-3">
              <p className="text-xs font-medium text-ink">5-day outlook</p>
              <div className="mt-2 flex justify-between">
                {weather.forecast.map((f) => (
                  <div key={f.day} className="text-center">
                    <p className="text-[11px] text-ink-muted">{f.day}</p>
                    <p className="text-xs font-semibold text-ink">{f.maxC}°</p>
                    <p className="text-[11px] text-leaf-600">{f.rainChance}%</p>
                  </div>
                ))}
              </div>
            </div>
          </CardContent>
        </Card>
      </section>

      <section className="grid gap-4 lg:grid-cols-3">
        <ChartCard
          title={t("dash.riskTrend")}
          description="Disease vs pest risk index"
          className="lg:col-span-2"
        >
          <div className="h-56" role="img" aria-label="Risk trend chart">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={riskTrend} margin={{ top: 8, right: 8, bottom: 0, left: -18 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e4e1d6" vertical={false} />
                <XAxis dataKey="label" tick={{ fontSize: 11, fill: "#6b7264" }} axisLine={false} tickLine={false} />
                <YAxis tick={{ fontSize: 11, fill: "#6b7264" }} axisLine={false} tickLine={false} />
                <Tooltip contentStyle={chartTooltipStyle} />
                <Line type="monotone" dataKey="diseaseRisk" name="Disease risk" stroke="#a93c30" strokeWidth={2} dot={false} />
                <Line type="monotone" dataKey="pestRisk" name="Pest risk" stroke="#b4791c" strokeWidth={2} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </ChartCard>

        <Card>
          <CardHeader>
            <CardTitle>{t("dash.nearbyHotspots")}</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            {nearby.map((h) => (
              <div key={h.id} className="flex items-start justify-between gap-2">
                <div className="min-w-0">
                  <p className="flex items-center gap-1.5 text-sm font-medium text-ink">
                    <MapPin className="h-3.5 w-3.5 shrink-0 text-ink-muted" aria-hidden="true" />
                    <span className="truncate">{h.name}</span>
                  </p>
                  <p className="mt-0.5 truncate pl-5 text-xs text-ink-muted">
                    {h.issue} · {h.crop}
                  </p>
                </div>
                <RiskBadge level={h.risk} />
              </div>
            ))}
            <Button asChild variant="link" size="sm" className="-ml-2 h-auto p-2 text-xs">
              <Link to="/map">
                {t("common.viewAll")} <ArrowRight className="h-3 w-3" />
              </Link>
            </Button>
          </CardContent>
        </Card>
      </section>

      <section className="grid gap-4 lg:grid-cols-3">
        <Card>
          <CardHeader>
            <div className="flex items-center justify-between">
              <CardTitle>{t("dash.recentScans")}</CardTitle>
              <Button asChild variant="link" size="sm" className="h-auto p-0 text-xs">
                <Link to="/detect">{t("common.viewAll")}</Link>
              </Button>
            </div>
          </CardHeader>
          <CardContent className="space-y-3">
            {diseaseScans.map((scan) => (
              <div key={scan.id} className="rounded-md border border-line p-3">
                <div className="flex items-start justify-between gap-2">
                  <div className="min-w-0">
                    <p className="truncate text-sm font-medium text-ink">
                      {scan.crop} — {scan.disease.split(" (")[0]}
                    </p>
                    <p className="mt-0.5 text-xs text-ink-muted">{scan.date}</p>
                  </div>
                  <RiskBadge level={scan.severity} />
                </div>
                <div className="mt-2 flex items-center gap-2">
                  <Progress value={scan.confidence} className="h-1.5 flex-1" indicatorClassName="bg-leaf-600" />
                  <span className="text-xs font-medium text-ink-muted">{scan.confidence}%</span>
                </div>
              </div>
            ))}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>{t("dash.followUp")}</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            {advisories.map((adv) => (
              <div key={adv.id} className="flex items-start gap-2.5">
                <CheckCircle2
                  className={adv.done ? "mt-0.5 h-4 w-4 shrink-0 text-leaf-600" : "mt-0.5 h-4 w-4 shrink-0 text-line-strong"}
                  aria-hidden="true"
                />
                <div className="min-w-0">
                  <p className={`text-sm font-medium ${adv.done ? "text-ink-muted line-through" : "text-ink"}`}>
                    {adv.title}
                  </p>
                  <p className="mt-0.5 text-xs text-ink-muted">Due {adv.due}</p>
                </div>
              </div>
            ))}
            {openTasks.length > 0 && (
              <p className="rounded-md bg-amber-wash px-3 py-2 text-xs font-medium text-amber-subtle">
                {openTasks.length} open tasks this week
              </p>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>{t("dash.recentActivity")}</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="relative h-64 overflow-hidden">
              <motion.div
                className="space-y-3.5"
                animate={{ y: [0, -120] }}
                transition={{ duration: 14, repeat: Infinity, repeatType: "mirror", ease: "linear" }}
              >
                {[...recentActivity, ...recentActivity].map((item, i) => (
                  <div key={`${item.id}-${i}`} className="flex gap-2.5">
                    <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-leaf-500" aria-hidden="true" />
                    <div className="min-w-0">
                      <p className="text-sm leading-snug text-ink">{item.text}</p>
                      <p className="mt-0.5 text-xs text-ink-muted">{item.time}</p>
                    </div>
                  </div>
                ))}
              </motion.div>
              <div className="pointer-events-none absolute inset-x-0 bottom-0 h-10 bg-gradient-to-t from-surface to-transparent" />
            </div>
          </CardContent>
        </Card>
      </section>

      <section>
        <SectionHeader title={t("dash.recommended")} description="Decision-support advisories for your farm" />
        <div className="mt-4 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
          {advisories.map((adv) => (
            <Card key={adv.id} className="flex flex-col p-4 transition-shadow hover:shadow-[0_2px_8px_rgba(35,39,31,0.07)]">
              <p className="text-xs font-semibold uppercase tracking-wide text-leaf-600">{adv.category}</p>
              <h3 className="mt-1.5 text-sm font-semibold text-ink">{adv.title}</h3>
              <p className="mt-1 flex-1 text-xs leading-relaxed text-ink-muted">{adv.detail}</p>
              <p className="mt-3 text-xs text-ink-muted">Due {adv.due}</p>
            </Card>
          ))}
        </div>
      </section>
    </div>
  );
}
