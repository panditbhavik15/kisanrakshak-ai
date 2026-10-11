import { useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { MapContainer, TileLayer, CircleMarker, Tooltip as LeafletTooltip } from "react-leaflet";
import {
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
import {
  AlertTriangle,
  Bug,
  ClipboardCheck,
  MapPinned,
  Radar,
  Timer,
  Users,
  Wheat,
} from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Progress } from "@/components/ui/progress";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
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
import { RiskBadge } from "@/components/shared/Badges";
import { EmptyState } from "@/components/shared/States";
import { useI18n } from "@/i18n/LanguageContext";
import {
  adminStats,
  alerts,
  diseaseDistribution,
  hotspots,
  monitoredFarmRows,
  regionalOutbreakTrend,
} from "@/data/mock";
import type { RiskLevel } from "@/types";

const riskColor: Record<RiskLevel, string> = {
  low: "#438651",
  medium: "#b4791c",
  high: "#c2611f",
  critical: "#a93c30",
};

const tooltipStyle = {
  borderRadius: 8,
  border: "1px solid #e4e1d6",
  background: "#fff",
  fontSize: 12,
  boxShadow: "0 4px 12px rgba(0,0,0,0.06)",
};

export default function AdminDashboard() {
  const { t } = useI18n();
  const [search, setSearch] = useState("");
  const [cropFilter, setCropFilter] = useState("all");
  const [riskFilter, setRiskFilter] = useState("all");

  const crops = useMemo(
    () => Array.from(new Set(monitoredFarmRows.map((f) => f.crop))),
    []
  );

  const rows = useMemo(
    () =>
      monitoredFarmRows.filter((f) => {
        const q = search.trim().toLowerCase();
        if (q && !`${f.farmer} ${f.village} ${f.crop}`.toLowerCase().includes(q)) return false;
        if (cropFilter !== "all" && f.crop !== cropFilter) return false;
        if (riskFilter !== "all" && f.diseaseRisk !== riskFilter && f.pestRisk !== riskFilter)
          return false;
        return true;
      }),
    [search, cropFilter, riskFilter]
  );

  const metrics = [
    { title: "Monitored farms", value: String(adminStats.totalFarms), sub: `+${adminStats.farmsThisWeek} this week`, icon: Users, tone: "default" as const },
    { title: "Disease cases", value: String(adminStats.diseaseCases), sub: "Last 30 days", icon: Wheat, tone: "warn" as const },
    { title: "Pest cases", value: String(adminStats.pestCases), sub: "Last 30 days", icon: Bug, tone: "warn" as const },
    { title: "Active hotspots", value: String(adminStats.activeHotspots), sub: "Across Nashik & Tapi", icon: MapPinned, tone: "danger" as const, pulse: true },
    { title: "Pending validations", value: String(adminStats.pendingValidations), sub: "Avg response 9.5 h", icon: ClipboardCheck, tone: "default" as const },
    { title: "Surveillance coverage", value: `${adminStats.surveillanceCoverage}%`, sub: "Of registered farmland", icon: Radar, tone: "good" as const },
  ];

  return (
    <div>
      <PageHeader title={t("nav.admin")} subtitle={t("page.admin.sub")} />

      <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3" aria-label="Regional statistics">
        {metrics.map((m) => (
          <MetricCard key={m.title} {...m} />
        ))}
      </section>

      <section className="mt-8 grid gap-4 lg:grid-cols-2">
        <ChartCard
          title="Regional outbreak trend"
          description="Confirmed cases per crop, June–September"
        >
          <div className="h-60" role="img" aria-label="Regional outbreak trend chart">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={regionalOutbreakTrend} margin={{ top: 8, right: 8, bottom: 0, left: -20 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e4e1d6" vertical={false} />
                <XAxis dataKey="label" tick={{ fontSize: 11, fill: "#6b7264" }} axisLine={false} tickLine={false} />
                <YAxis tick={{ fontSize: 11, fill: "#6b7264" }} axisLine={false} tickLine={false} />
                <Tooltip contentStyle={tooltipStyle} />
                <Legend wrapperStyle={{ fontSize: 12 }} />
                <Line type="monotone" dataKey="tomato" name="Tomato" stroke="#a93c30" strokeWidth={2} dot={false} />
                <Line type="monotone" dataKey="onion" name="Onion" stroke="#b4791c" strokeWidth={2} dot={false} />
                <Line type="monotone" dataKey="cotton" name="Cotton" stroke="#438651" strokeWidth={2} dot={false} />
                <Line type="monotone" dataKey="grapes" name="Grapes" stroke="#6b7264" strokeWidth={2} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </ChartCard>

        <ChartCard title="Disease distribution" description="Cases by disease, current month">
          <div className="h-60" role="img" aria-label="Disease distribution chart">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={diseaseDistribution} layout="vertical" margin={{ top: 4, right: 16, bottom: 0, left: 8 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e4e1d6" horizontal={false} />
                <XAxis type="number" tick={{ fontSize: 11, fill: "#6b7264" }} axisLine={false} tickLine={false} />
                <YAxis type="category" dataKey="name" width={110} tick={{ fontSize: 11, fill: "#6b7264" }} axisLine={false} tickLine={false} />
                <Tooltip contentStyle={tooltipStyle} cursor={{ fill: "rgba(67,134,81,0.06)" }} />
                <Bar dataKey="cases" name="Cases" fill="#295434" radius={[0, 4, 4, 0]} barSize={18} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </ChartCard>
      </section>

      <section className="mt-8 grid gap-4 lg:grid-cols-[1fr_360px]">
        <Card>
          <CardHeader>
            <div className="flex flex-wrap items-end justify-between gap-3">
              <div>
                <CardTitle>Monitored farms</CardTitle>
                <p className="mt-0.5 text-xs text-ink-muted">
                  {rows.length} of {monitoredFarmRows.length} farms match the filters
                </p>
              </div>
              <div className="flex flex-wrap items-center gap-2">
                <Input
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  placeholder="Search farmer, village…"
                  className="h-8 w-44 text-xs"
                  aria-label="Search farms"
                />
                <Select value={cropFilter} onValueChange={setCropFilter}>
                  <SelectTrigger className="h-8 w-28 text-xs" aria-label="Filter by crop">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="all" className="text-xs">All crops</SelectItem>
                    {crops.map((c) => (
                      <SelectItem key={c} value={c} className="text-xs">{c}</SelectItem>
                    ))}
                  </SelectContent>
                </Select>
                <Select value={riskFilter} onValueChange={setRiskFilter}>
                  <SelectTrigger className="h-8 w-28 text-xs" aria-label="Filter by risk">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="all" className="text-xs">All risk</SelectItem>
                    {(["low", "medium", "high", "critical"] as RiskLevel[]).map((r) => (
                      <SelectItem key={r} value={r} className="text-xs">{t(`common.${r}`)}</SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
            </div>
          </CardHeader>
          <CardContent>
            {rows.length === 0 ? (
              <EmptyState icon={Users} title="No farms match your filters" />
            ) : (
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Farmer</TableHead>
                    <TableHead>Village</TableHead>
                    <TableHead className="hidden md:table-cell">Crop</TableHead>
                    <TableHead>Health</TableHead>
                    <TableHead>Disease risk</TableHead>
                    <TableHead className="hidden sm:table-cell">Pest risk</TableHead>
                    <TableHead className="hidden lg:table-cell">Last scan</TableHead>
                    <TableHead className="text-right">Alerts</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {rows.map((f) => (
                    <TableRow key={f.id}>
                      <TableCell className="font-medium text-ink">{f.farmer}</TableCell>
                      <TableCell className="text-ink-muted">{f.village}</TableCell>
                      <TableCell className="hidden md:table-cell text-ink-muted">{f.crop}</TableCell>
                      <TableCell>
                        <div className="flex items-center gap-2">
                          <Progress
                            value={f.healthScore}
                            className="h-1.5 w-14"
                            indicatorClassName={f.healthScore < 65 ? "bg-red-subtle" : f.healthScore < 80 ? "bg-amber-subtle" : "bg-leaf-600"}
                            aria-label={`${f.farmer} health ${f.healthScore}`}
                          />
                          <span className="text-xs font-medium text-ink">{f.healthScore}</span>
                        </div>
                      </TableCell>
                      <TableCell><RiskBadge level={f.diseaseRisk} /></TableCell>
                      <TableCell className="hidden sm:table-cell"><RiskBadge level={f.pestRisk} /></TableCell>
                      <TableCell className="hidden lg:table-cell text-xs text-ink-muted">{f.lastScan}</TableCell>
                      <TableCell className="text-right">
                        <span
                          className={`inline-flex h-6 min-w-6 items-center justify-center rounded-full px-1.5 text-xs font-semibold ${
                            f.openAlerts > 2
                              ? "bg-red-wash text-red-subtle"
                              : f.openAlerts > 0
                                ? "bg-amber-wash text-amber-subtle"
                                : "bg-leaf-50 text-ink-muted"
                          }`}
                        >
                          {f.openAlerts}
                        </span>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            )}
          </CardContent>
        </Card>

        <div className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center justify-between">
                Regional map
                <Link to="/map" className="text-xs font-medium text-leaf-700 hover:underline">
                  Open full map →
                </Link>
              </CardTitle>
            </CardHeader>
            <CardContent className="p-3">
              <div className="overflow-hidden rounded-md border border-line">
                <MapContainer
                  center={[20.0, 73.85]}
                  zoom={9}
                  scrollWheelZoom={false}
                  dragging={false}
                  className="h-56 w-full"
                  aria-label="Regional hotspot overview map"
                >
                  <TileLayer
                    attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
                    url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                  />
                  {hotspots
                    .filter((h) => h.kind !== "farm")
                    .map((h) => (
                      <CircleMarker
                        key={h.id}
                        center={h.position}
                        radius={Math.min(8 + h.farmsAffected, 20)}
                        pathOptions={{ color: riskColor[h.risk], fillColor: riskColor[h.risk], fillOpacity: 0.3 }}
                      >
                        <LeafletTooltip direction="top" opacity={1}>
                          <span className="text-xs">{h.name}</span>
                        </LeafletTooltip>
                      </CircleMarker>
                    ))}
                </MapContainer>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Recent regional alerts</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              {alerts.slice(0, 4).map((a) => (
                <div key={a.id} className="flex items-start gap-2.5">
                  <span
                    className={`mt-0.5 flex h-6 w-6 shrink-0 items-center justify-center rounded ${
                      a.severity === "critical" || a.severity === "high"
                        ? "bg-red-wash text-red-subtle"
                        : a.severity === "medium"
                          ? "bg-amber-wash text-amber-subtle"
                          : "bg-leaf-50 text-leaf-700"
                    }`}
                  >
                    <AlertTriangle className="h-3.5 w-3.5" />
                  </span>
                  <div className="min-w-0">
                    <p className="truncate text-xs font-medium text-ink">{a.title}</p>
                    <p className="mt-0.5 line-clamp-2 text-[11px] leading-relaxed text-ink-muted">
                      {a.message}
                    </p>
                  </div>
                </div>
              ))}
              <Link to="/alerts" className="inline-block text-xs font-medium text-leaf-700 hover:underline">
                {t("common.viewAll")} →
              </Link>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Response activity</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              <div className="flex items-center justify-between text-sm">
                <span className="flex items-center gap-2 text-ink-muted">
                  <Timer className="h-4 w-4" /> Avg expert response
                </span>
                <span className="font-medium text-ink">{adminStats.avgResponseHours} h</span>
              </div>
              <div>
                <div className="flex items-center justify-between text-xs text-ink-muted">
                  <span>Surveillance coverage</span>
                  <span className="font-medium">{adminStats.surveillanceCoverage}%</span>
                </div>
                <Progress value={adminStats.surveillanceCoverage} className="mt-1.5" aria-label="Surveillance coverage" />
              </div>
              <div>
                <div className="flex items-center justify-between text-xs text-ink-muted">
                  <span>Validations cleared this week</span>
                  <span className="font-medium">14 / 20</span>
                </div>
                <Progress value={70} className="mt-1.5" indicatorClassName="bg-earth-500" aria-label="Validations cleared" />
              </div>
            </CardContent>
          </Card>
        </div>
      </section>

      <div className="mt-10">
        <SectionHeader
          title="Coverage by district"
          description="Registered farms vs. scanned in the last 14 days"
        />
        <div className="mt-4 grid gap-4 sm:grid-cols-3">
          {[
            { district: "Nashik", farms: 96, scanned: 71 },
            { district: "Tapi", farms: 31, scanned: 18 },
            { district: "Ahmednagar", farms: 21, scanned: 16 },
          ].map((d) => (
            <Card key={d.district} className="p-4">
              <p className="text-sm font-semibold text-ink">{d.district}</p>
              <p className="mt-0.5 text-xs text-ink-muted">
                {d.farms} registered · {d.scanned} scanned
              </p>
              <Progress
                value={(d.scanned / d.farms) * 100}
                className="mt-3 h-1.5"
                aria-label={`${d.district} scan coverage`}
              />
              <p className="mt-1.5 text-xs font-medium text-leaf-700">
                {Math.round((d.scanned / d.farms) * 100)}% scanned
              </p>
            </Card>
          ))}
        </div>
      </div>
      <div className="h-8" />
    </div>
  );
}
