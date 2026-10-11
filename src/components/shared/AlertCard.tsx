import { AlertTriangle, BellRing, CloudRain, FlaskConical, ClipboardCheck, UserCheck, Footprints } from "lucide-react";
import { Card } from "@/components/ui/card";
import { RiskBadge } from "./Badges";
import type { AlertItem } from "@/types";
import { cn } from "@/lib/utils";

const typeIcons = {
  disease: AlertTriangle,
  pest: BugIcon,
  weather: CloudRain,
  inspection: ClipboardCheck,
  "follow-up": Footprints,
  expert: UserCheck,
  lab: FlaskConical,
} as const;

function BugIcon({ className }: { className?: string }) {
  return (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={className} aria-hidden="true">
      <path d="m8 2 1.88 1.88M14.12 3.88 16 2M9 7.13v-1a3.003 3.003 0 1 1 6 0v1" />
      <path d="M12 20c-3.3 0-6-2.7-6-6v-3a4 4 0 0 1 4-4h4a4 4 0 0 1 4 4v3c0 3.3-2.7 6-6 6" />
      <path d="M12 20v-9M6.53 9C4.6 8.8 3 7.1 3 5M6 13H2M6 17H3M18 13h4M21 17h-3M17.47 9c1.93-.2 3.53-1.9 3.53-4" />
    </svg>
  );
}

export function AlertCard({ alert, onOpen }: { alert: AlertItem; onOpen?: () => void }) {
  const Icon = typeIcons[alert.type] ?? BellRing;
  return (
    <Card
      className={cn(
        "flex gap-3 p-4 transition-colors hover:bg-leaf-50/40",
        !alert.read && "border-l-2 border-l-leaf-600"
      )}
      role="article"
      aria-label={alert.title}
      onClick={onOpen}
    >
      <span
        className={cn(
          "mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-md",
          alert.severity === "critical" || alert.severity === "high"
            ? "bg-red-wash text-red-subtle"
            : alert.severity === "medium"
              ? "bg-amber-wash text-amber-subtle"
              : "bg-leaf-50 text-leaf-700"
        )}
      >
        <Icon className="h-4 w-4" />
      </span>
      <div className="min-w-0 flex-1">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <p className="text-sm font-medium text-ink">{alert.title}</p>
          <div className="flex items-center gap-2">
            <time className="text-xs text-ink-muted">{alert.date}</time>
            <RiskBadge level={alert.severity} />
          </div>
        </div>
        <p className="mt-1 text-sm leading-relaxed text-ink-muted">{alert.message}</p>
      </div>
    </Card>
  );
}
