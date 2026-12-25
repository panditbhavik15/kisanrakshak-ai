import { NavLink } from "react-router-dom";
import {
  Activity,
  BarChart3,
  Bell,
  Bug,
  ClipboardCheck,
  Database,
  Eye,
  FileText,
  FlaskConical,
  History,
  LayoutDashboard,
  Leaf,
  Map,
  ScanSearch,
  Settings,
  ShieldCheck,
  Sprout,
  TrendingUp,
  Users,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { useI18n } from "@/i18n/LanguageContext";
import type { Role } from "@/types";

const farmerLinks = [
  { to: "/dashboard", key: "nav.dashboard", icon: Activity },
  { to: "/register", key: "nav.register", icon: Sprout },
  { to: "/detect", key: "nav.detect", icon: ScanSearch },
  { to: "/pest", key: "nav.pest", icon: Bug },
  { to: "/risk", key: "nav.risk", icon: TrendingUp },
  { to: "/map", key: "nav.map", icon: Map },
  { to: "/expert", key: "nav.expert", icon: ShieldCheck },
  { to: "/alerts", key: "nav.alerts", icon: Bell },
  { to: "/history", key: "nav.history", icon: History },
];

const adminLinks = [
  { to: "/admin", key: "nav.admin", icon: Users },
  { to: "/map", key: "nav.map", icon: Map },
  { to: "/expert", key: "nav.expert", icon: ClipboardCheck },
  { to: "/alerts", key: "nav.alerts", icon: Bell },
];

const researchLinks = [
  { to: "/research", label: "Overview", icon: LayoutDashboard },
  { to: "/research/predict", label: "Disease Prediction", icon: ScanSearch },
  { to: "/research/explain", label: "Explainability", icon: Eye },
  { to: "/research/datasets", label: "Dataset Evaluation", icon: Database },
  { to: "/research/models", label: "Model Comparison", icon: BarChart3 },
  { to: "/research/reports", label: "Research Reports", icon: FileText },
  { to: "/research/settings", label: "Settings", icon: Settings },
];

export const sidebarLinks = { farmer: farmerLinks, admin: adminLinks } as const;

export function SidebarNav({ role, onNavigate }: { role: Role; onNavigate?: () => void }) {
  const { t } = useI18n();
  const links = role === "farmer" ? farmerLinks : adminLinks;

  return (
    <div>
      <nav aria-label="Main navigation" className="flex flex-col gap-0.5">
        {links.map((link) => (
          <NavLink
            key={link.to + link.key}
            to={link.to}
            onClick={onNavigate}
            className={({ isActive }) =>
              cn(
                "group flex items-center gap-2.5 rounded-md px-3 py-2 text-sm font-medium transition-colors",
                isActive
                  ? "bg-leaf-800 text-leaf-50"
                  : "text-ink-muted hover:bg-leaf-50 hover:text-ink"
              )
            }
          >
            <link.icon className="h-4 w-4 shrink-0" aria-hidden="true" />
            <span className="truncate">{t(link.key)}</span>
          </NavLink>
        ))}
      </nav>

      <div className="mt-4 border-t border-line pt-3">
        <p className="flex items-center gap-1.5 px-3 pb-1.5 text-[10px] font-semibold uppercase tracking-[0.14em] text-ink-muted">
          <FlaskConical className="h-3.5 w-3.5" aria-hidden="true" /> Research
        </p>
        <div className="flex flex-col gap-0.5">
          {researchLinks.map((link) => (
            <NavLink
              key={link.to}
              to={link.to}
              end={link.to === "/research"}
              onClick={onNavigate}
              className={({ isActive }) =>
                cn(
                  "group flex items-center gap-2.5 rounded-md px-3 py-2 text-sm font-medium transition-colors",
                  isActive
                    ? "bg-leaf-800 text-leaf-50"
                    : "text-ink-muted hover:bg-leaf-50 hover:text-ink"
                )
              }
            >
              <link.icon className="h-4 w-4 shrink-0" aria-hidden="true" />
              <span className="truncate">{link.label}</span>
            </NavLink>
          ))}
        </div>
      </div>
    </div>
  );
}

export function SidebarBrand() {
  return (
    <div className="flex items-center gap-2.5 px-3 py-4">
      <span className="flex h-8 w-8 items-center justify-center rounded-md bg-leaf-800 text-leaf-100">
        <Leaf className="h-4.5 w-4.5" aria-hidden="true" />
      </span>
      <div className="leading-tight">
        <p className="font-display text-sm font-semibold text-ink">KisanRakshak AI</p>
      </div>
    </div>
  );
}
