import { motion } from "framer-motion";
import type { LucideIcon } from "lucide-react";
import { Card } from "@/components/ui/card";
import { cn } from "@/lib/utils";

interface MetricCardProps {
  title: string;
  value: string;
  unit?: string;
  sub?: string;
  icon: LucideIcon;
  tone?: "default" | "warn" | "danger" | "good";
  pulse?: boolean;
}

const toneStyles = {
  default: "bg-leaf-50 text-leaf-700",
  good: "bg-green-wash text-green-subtle",
  warn: "bg-amber-wash text-amber-subtle",
  danger: "bg-red-wash text-red-subtle",
};

export function MetricCard({ title, value, unit, sub, icon: Icon, tone = "default", pulse }: MetricCardProps) {
  return (
    <Card className="p-4 transition-shadow hover:shadow-[0_2px_8px_rgba(35,39,31,0.07)]">
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <p className="text-xs font-medium uppercase tracking-wide text-ink-muted">{title}</p>
          <p className="mt-1.5 font-display text-2xl font-semibold text-ink truncate">
            {value}
            {unit && <span className="ml-1 text-sm font-normal text-ink-muted">{unit}</span>}
          </p>
          {sub && <p className="mt-1 text-xs text-ink-muted truncate">{sub}</p>}
        </div>
        <span className={cn("relative flex h-9 w-9 shrink-0 items-center justify-center rounded-md", toneStyles[tone])}>
          {pulse && (
            <motion.span
              className="absolute inset-0 rounded-md"
              style={{ border: "1px solid currentColor" }}
              animate={{ opacity: [0.6, 0, 0.6], scale: [1, 1.25, 1] }}
              transition={{ duration: 2.4, repeat: Infinity, ease: "easeInOut" }}
            />
          )}
          <Icon className="h-4.5 w-4.5" aria-hidden="true" />
        </span>
      </div>
    </Card>
  );
}
