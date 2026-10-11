import { useMemo, useState } from "react";
import { MapContainer, TileLayer, CircleMarker, Popup, Tooltip as LeafletTooltip } from "react-leaflet";
import { motion } from "framer-motion";
import { Layers, MapPin, TriangleAlert } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { PageHeader } from "@/components/shared/Headers";
import { RiskBadge } from "@/components/shared/Badges";
import { EmptyState } from "@/components/shared/States";
import { useI18n } from "@/i18n/LanguageContext";
import { currentFarm, hotspots } from "@/data/mock";
import type { Hotspot, RiskLevel } from "@/types";

const riskColor: Record<RiskLevel, string> = {
  low: "#438651",
  medium: "#b4791c",
  high: "#c2611f",
  critical: "#a93c30",
};

const kindLabels: Record<Hotspot["kind"], string> = {
  farm: "Registered farm",
  disease: "Disease hotspot",
  pest: "Pest hotspot",
  region: "Risk region",
};

export default function HotspotMap() {
  const { t } = useI18n();
  const [kindFilter, setKindFilter] = useState<string>("all");
  const [riskFilter, setRiskFilter] = useState<string>("all");
  const [cropFilter, setCropFilter] = useState<string>("all");
  const [dateFilter, setDateFilter] = useState<string>("all");

  const crops = useMemo(
    () => Array.from(new Set(hotspots.filter((h) => h.kind !== "farm").map((h) => h.crop))),
    []
  );

  const filtered = useMemo(
    () =>
      hotspots.filter((h) => {
        if (kindFilter !== "all" && h.kind !== kindFilter) return false;
        if (riskFilter !== "all" && h.risk !== riskFilter) return false;
        if (cropFilter !== "all" && h.crop !== cropFilter) return false;
        if (dateFilter !== "all") {
          const cutoff = new Date();
          cutoff.setDate(cutoff.getDate() - Number(dateFilter));
          if (new Date(h.reportedDate) < cutoff) return false;
        }
        return true;
      }),
    [kindFilter, riskFilter, cropFilter, dateFilter]
  );

  const filters = [
    {
      value: kindFilter,
      onChange: setKindFilter,
      label: "Type",
      options: [
        { v: "all", l: "All types" },
        ...(Object.keys(kindLabels) as Hotspot["kind"][]).map((k) => ({ v: k, l: kindLabels[k] })),
      ],
    },
    {
      value: riskFilter,
      onChange: setRiskFilter,
      label: "Risk",
      options: [
        { v: "all", l: "All risk levels" },
        ...(["low", "medium", "high", "critical"] as RiskLevel[]).map((r) => ({ v: r, l: t(`common.${r}`) })),
      ],
    },
    {
      value: cropFilter,
      onChange: setCropFilter,
      label: "Crop",
      options: [{ v: "all", l: "All crops" }, ...crops.map((c) => ({ v: c, l: c }))],
    },
    {
      value: dateFilter,
      onChange: setDateFilter,
      label: "Reported",
      options: [
        { v: "all", l: "Any date" },
        { v: "7", l: "Last 7 days" },
        { v: "30", l: "Last 30 days" },
      ],
    },
  ];

  return (
    <div>
      <PageHeader title={t("nav.map")} subtitle={t("page.map.sub")} />

      <Card className="mb-4">
        <CardContent className="flex flex-wrap items-center gap-3 p-4">
          <span className="flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wide text-ink-muted">
            <Layers className="h-3.5 w-3.5" /> {t("common.filters")}
          </span>
          {filters.map((f) => (
            <Select key={f.label} value={f.value} onValueChange={f.onChange}>
              <SelectTrigger className="h-8 w-auto min-w-32 gap-2 text-xs" aria-label={f.label}>
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                {f.options.map((o) => (
                  <SelectItem key={o.v} value={o.v} className="text-xs">
                    {o.l}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          ))}
          <span className="ml-auto text-xs text-ink-muted">
            {filtered.length} of {hotspots.length} markers
          </span>
        </CardContent>
      </Card>

      <div className="grid gap-4 lg:grid-cols-[1fr_320px]">
        <div className="overflow-hidden rounded-lg border border-line">
          <MapContainer
            center={currentFarm.position}
            zoom={10}
            scrollWheelZoom={false}
            className="h-[420px] w-full sm:h-[540px]"
            aria-label="Regional hotspot map"
          >
            <TileLayer
              attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
              url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            />
            {filtered.map((h) => (
              <CircleMarker
                key={h.id}
                center={h.position}
                radius={h.kind === "farm" ? 7 : Math.min(10 + h.farmsAffected * 1.4, 26)}
                pathOptions={{
                  color: riskColor[h.risk],
                  fillColor: riskColor[h.risk],
                  fillOpacity: h.kind === "farm" ? 0.9 : 0.28,
                  weight: h.kind === "farm" ? 2 : 2,
                }}
              >
                <LeafletTooltip direction="top" opacity={1}>
                  <span className="text-xs font-medium">{h.name}</span>
                </LeafletTooltip>
                <Popup>
                  <div className="min-w-44">
                    <p className="text-xs font-semibold text-ink">{h.name}</p>
                    <p className="mt-0.5 text-[11px] text-ink-muted">
                      {kindLabels[h.kind]} · {h.crop}
                    </p>
                    <p className="mt-1 text-[11px] text-ink">{h.issue}</p>
                    <div className="mt-1.5 flex items-center gap-2 text-[11px] text-ink-muted">
                      <span className="capitalize">{t(`common.${h.risk}`)} risk</span>
                      {h.kind !== "farm" && <span>· {h.farmsAffected} farms affected</span>}
                    </div>
                    <p className="mt-0.5 text-[11px] text-ink-muted">Reported {h.reportedDate}</p>
                  </div>
                </Popup>
              </CircleMarker>
            ))}
            <CircleMarker
              center={currentFarm.position}
              radius={9}
              pathOptions={{ color: "#1d4a32", fillColor: "#ffffff", fillOpacity: 1, weight: 3 }}
            >
              <Popup>
                <p className="text-xs font-semibold text-ink">Your farm</p>
                <p className="text-[11px] text-ink-muted">
                  {currentFarm.farmerName} · {currentFarm.crop} ({currentFarm.variety})
                </p>
              </Popup>
            </CircleMarker>
          </MapContainer>
        </div>

        <div className="space-y-4">
          <Card>
            <CardContent className="p-4">
              <p className="text-xs font-semibold uppercase tracking-wide text-ink-muted">Legend</p>
              <ul className="mt-3 space-y-2">
                {(Object.keys(riskColor) as RiskLevel[]).map((r) => (
                  <li key={r} className="flex items-center gap-2 text-xs text-ink">
                    <span
                      className="h-3 w-3 rounded-full"
                      style={{ background: riskColor[r] }}
                      aria-hidden="true"
                    />
                    <span className="capitalize">{t(`common.${r}`)}</span>
                  </li>
                ))}
                <li className="flex items-center gap-2 text-xs text-ink">
                  <span className="h-3 w-3 rounded-full border-2 border-leaf-900 bg-white" aria-hidden="true" />
                  <span>Your farm</span>
                </li>
              </ul>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="p-4">
              <p className="text-xs font-semibold uppercase tracking-wide text-ink-muted">
                Active hotspots
              </p>
              {filtered.filter((h) => h.kind !== "farm").length === 0 ? (
                <div className="mt-3">
                  <EmptyState icon={MapPin} title="No hotspots match filters" />
                </div>
              ) : (
                <ul className="mt-3 space-y-3">
                  {filtered
                    .filter((h) => h.kind !== "farm")
                    .map((h) => (
                      <motion.li
                        key={h.id}
                        className="flex items-start justify-between gap-2"
                        initial={{ opacity: 0, x: 6 }}
                        animate={{ opacity: 1, x: 0 }}
                        transition={{ duration: 0.25 }}
                      >
                        <div className="min-w-0">
                          <p className="flex items-center gap-1.5 truncate text-xs font-medium text-ink">
                            {h.risk === "critical" && (
                              <motion.span
                                animate={{ opacity: [1, 0.35, 1] }}
                                transition={{ duration: 1.6, repeat: Infinity }}
                                className="text-red-subtle"
                              >
                                <TriangleAlert className="h-3.5 w-3.5" />
                              </motion.span>
                            )}
                            {h.name}
                          </p>
                          <p className="mt-0.5 truncate text-[11px] text-ink-muted">
                            {h.issue} · {h.farmsAffected} farms
                          </p>
                        </div>
                        <RiskBadge level={h.risk} />
                      </motion.li>
                    ))}
                </ul>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
