import { motion } from "framer-motion";
import { Scan, Megaphone, Stethoscope, CircleCheck, Repeat, Bell } from "lucide-react";
import type { HistoryEvent } from "@/types";
import { cn } from "@/lib/utils";

const kindIcons = {
  scan: Scan,
  advisory: Megaphone,
  expert: Stethoscope,
  action: CircleCheck,
  "follow-up": Repeat,
  alert: Bell,
} as const;

const kindColors = {
  scan: "bg-leaf-100 text-leaf-700",
  advisory: "bg-amber-wash text-amber-subtle",
  expert: "bg-earth-100 text-earth-500",
  action: "bg-green-wash text-green-subtle",
  "follow-up": "bg-leaf-50 text-leaf-600",
  alert: "bg-red-wash text-red-subtle",
} as const;

export function Timeline({ events }: { events: HistoryEvent[] }) {
  return (
    <ol className="relative space-y-0">
      {events.map((event, i) => {
        const Icon = kindIcons[event.kind];
        return (
          <motion.li
            key={event.id}
            className="relative flex gap-4 pb-6 last:pb-0"
            initial={{ opacity: 0, x: -8 }}
            whileInView={{ opacity: 1, x: 0 }}
            viewport={{ once: true, margin: "-40px" }}
            transition={{ duration: 0.3, delay: Math.min(i * 0.05, 0.3) }}
          >
            {i < events.length - 1 && (
              <span className="absolute left-[17px] top-9 h-[calc(100%-22px)] w-px bg-line" aria-hidden="true" />
            )}
            <span
              className={cn(
                "relative z-10 flex h-9 w-9 shrink-0 items-center justify-center rounded-full border border-line",
                kindColors[event.kind]
              )}
            >
              <Icon className="h-4 w-4" aria-hidden="true" />
            </span>
            <div className="min-w-0 pt-1">
              <div className="flex flex-wrap items-baseline gap-x-2">
                <p className="text-sm font-medium text-ink">{event.title}</p>
                <time className="text-xs text-ink-muted">{event.date}</time>
              </div>
              <p className="mt-0.5 text-sm text-ink-muted">{event.detail}</p>
              {event.outcome && (
                <p className="mt-1 inline-block rounded bg-green-wash px-2 py-0.5 text-xs font-medium text-green-subtle">
                  {event.outcome}
                </p>
              )}
            </div>
          </motion.li>
        );
      })}
    </ol>
  );
}
