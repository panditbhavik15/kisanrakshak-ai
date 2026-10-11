import { Badge } from "@/components/ui/badge";
import { useI18n } from "@/i18n/LanguageContext";
import type { ExpertStatus, RiskLevel, Severity } from "@/types";

const riskVariant: Record<RiskLevel, "low" | "medium" | "high" | "critical"> = {
  low: "low",
  medium: "medium",
  high: "high",
  critical: "critical",
};

export function RiskBadge({ level, className }: { level: RiskLevel | Severity; className?: string }) {
  const { t } = useI18n();
  return (
    <Badge variant={riskVariant[level as RiskLevel]} className={className}>
      {level === "severe" ? t("common.critical") : t(`common.${level}`)}
    </Badge>
  );
}

const statusConfig: Record<ExpertStatus, { labelKey: string; className: string }> = {
  pending: { labelKey: "common.pending", className: "border-line-strong bg-leaf-50 text-ink-muted" },
  verified: { labelKey: "common.verified", className: "border-leaf-200 bg-green-wash text-green-subtle" },
  corrected: { labelKey: "common.corrected", className: "border-amber-200 bg-amber-wash text-amber-subtle" },
  "lab-referred": { labelKey: "common.labReferred", className: "border-red-200 bg-red-wash text-red-subtle" },
};

export function StatusBadge({ status }: { status: ExpertStatus }) {
  const { t } = useI18n();
  const cfg = statusConfig[status];
  return <Badge className={cfg.className}>{t(cfg.labelKey)}</Badge>;
}
