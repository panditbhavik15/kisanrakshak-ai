import { useMemo, useState } from "react";
import { BellOff } from "lucide-react";
import { Tabs, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { PageHeader } from "@/components/shared/Headers";
import { AlertCard } from "@/components/shared/AlertCard";
import { EmptyState } from "@/components/shared/States";
import { useI18n } from "@/i18n/LanguageContext";
import { alerts, advisories } from "@/data/mock";
import type { AlertItem } from "@/types";

const typeFilters = [
  { value: "all", label: "All" },
  { value: "disease", label: "Disease" },
  { value: "pest", label: "Pest" },
  { value: "weather", label: "Weather" },
  { value: "inspection", label: "Inspection" },
  { value: "follow-up", label: "Follow-up" },
  { value: "expert", label: "Expert" },
  { value: "lab", label: "Laboratory" },
] as const;

export default function Alerts() {
  const { t } = useI18n();
  const [filter, setFilter] = useState<AlertItem["type"] | "all">("all");

  const filtered = useMemo(
    () =>
      alerts.filter((a) => filter === "all" || a.type === filter),
    [filter]
  );

  const unread = alerts.filter((a) => !a.read).length;

  return (
    <div>
      <PageHeader title={t("nav.alerts")} subtitle={t("page.alerts.sub")}>
        <p className="text-sm text-ink-muted">
          {unread} unread · {alerts.length} total
        </p>
      </PageHeader>

      <Tabs value={filter} onValueChange={(v) => setFilter(v as AlertItem["type"] | "all")}>
        <TabsList className="max-w-full flex-wrap">
          {typeFilters.map((f) => (
            <TabsTrigger key={f.value} value={f.value} className="text-xs">
              {f.label}
            </TabsTrigger>
          ))}
        </TabsList>
      </Tabs>

      <div className="mt-5 space-y-3">
        {filtered.length === 0 ? (
          <EmptyState
            icon={BellOff}
            title="No alerts of this type"
            description="When a matching disease, pest or weather alert arrives it will appear here."
          />
        ) : (
          filtered.map((alert) => <AlertCard key={alert.id} alert={alert} />)
        )}
      </div>

      <section className="mt-10 pb-8">
        <h2 className="font-display text-lg font-semibold tracking-tight text-ink">
          {t("dash.recommended")}
        </h2>
        <div className="mt-4 grid gap-4 sm:grid-cols-2">
          {advisories.map((adv) => (
            <div
              key={adv.id}
              className={`rounded-lg border p-4 ${adv.done ? "border-line bg-leaf-50/40" : "border-line bg-surface"}`}
            >
              <div className="flex items-center justify-between gap-2">
                <p className="text-xs font-semibold uppercase tracking-wide text-leaf-600">
                  {adv.category}
                </p>
                <span className={`text-xs ${adv.done ? "text-ink-muted" : "font-medium text-amber-subtle"}`}>
                  {adv.done ? "Completed" : `Due ${adv.due}`}
                </span>
              </div>
              <h3 className={`mt-1.5 text-sm font-semibold ${adv.done ? "text-ink-muted line-through" : "text-ink"}`}>
                {adv.title}
              </h3>
              <p className="mt-1 text-xs leading-relaxed text-ink-muted">{adv.detail}</p>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
