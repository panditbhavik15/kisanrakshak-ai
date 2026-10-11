import { useState } from "react";
import { Link, Outlet, useLocation, useNavigate } from "react-router-dom";
import { AnimatePresence, motion } from "framer-motion";
import { Bell, Globe, Menu, X } from "lucide-react";
import { Button } from "@/components/ui/button";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { SidebarBrand, SidebarNav } from "./Sidebar";
import { LANGUAGES } from "@/i18n/translations";
import { useI18n } from "@/i18n/LanguageContext";
import { useRole } from "@/lib/role";
import { alerts, currentFarm } from "@/data/mock";
import type { Language, Role } from "@/types";

const roleOptions: { value: Role; labelKey: string }[] = [
  { value: "farmer", labelKey: "role.farmer" },
  { value: "extension", labelKey: "role.extension" },
  { value: "expert", labelKey: "role.expert" },
  { value: "admin", labelKey: "role.admin" },
];

function LanguageSelect() {
  const { lang, setLang, t } = useI18n();
  return (
    <div className="flex items-center gap-1.5">
      <Globe className="h-4 w-4 text-ink-muted" aria-hidden="true" />
      <span className="sr-only">{t("common.language")}</span>
      <Select value={lang} onValueChange={(v) => setLang(v as Language)}>
        <SelectTrigger className="h-8 w-[7.5rem] text-xs" aria-label={t("common.language")}>
          <SelectValue />
        </SelectTrigger>
        <SelectContent>
          {LANGUAGES.map((l) => (
            <SelectItem key={l.code} value={l.code} className="text-xs">
              {l.native}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
    </div>
  );
}

export function DashboardLayout() {
  const [mobileOpen, setMobileOpen] = useState(false);
  const { t } = useI18n();
  const { role, setRole } = useRole();
  const navigate = useNavigate();
  const location = useLocation();
  const unread = alerts.filter((a) => !a.read).length;
  const sidebarRole: "farmer" | "admin" = role === "farmer" ? "farmer" : "admin";

  return (
    <div className="flex min-h-screen bg-base">
      {/* Desktop sidebar */}
      <aside className="sticky top-0 hidden h-screen w-60 shrink-0 flex-col border-r border-line bg-surface lg:flex">
        <Link to="/" className="border-b border-line">
          <SidebarBrand />
        </Link>
        <div className="flex-1 overflow-y-auto p-3">
          <SidebarNav role={sidebarRole} />
        </div>
        <div className="border-t border-line p-4">
          <p className="text-xs font-medium text-ink">{currentFarm.farmerName}</p>
          <p className="mt-0.5 text-xs text-ink-muted">
            {currentFarm.village}, {currentFarm.district}
          </p>
          <p className="mt-0.5 text-xs text-ink-muted">
            {currentFarm.farmSizeAcres} acres · {currentFarm.crop}
          </p>
        </div>
      </aside>

      {/* Mobile drawer */}
      <AnimatePresence>
        {mobileOpen && (
          <>
            <motion.div
              className="fixed inset-0 z-40 bg-leaf-950/40 lg:hidden"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={() => setMobileOpen(false)}
            />
            <motion.aside
              className="fixed inset-y-0 left-0 z-50 flex w-64 flex-col border-r border-line bg-surface lg:hidden"
              initial={{ x: "-100%" }}
              animate={{ x: 0 }}
              exit={{ x: "-100%" }}
              transition={{ type: "tween", duration: 0.22 }}
            >
              <div className="flex items-center justify-between border-b border-line pr-3">
                <SidebarBrand />
                <Button variant="ghost" size="icon" onClick={() => setMobileOpen(false)} aria-label="Close menu">
                  <X className="h-4 w-4" />
                </Button>
              </div>
              <div className="flex-1 overflow-y-auto p-3">
                <SidebarNav role={sidebarRole} onNavigate={() => setMobileOpen(false)} />
              </div>
            </motion.aside>
          </>
        )}
      </AnimatePresence>

      {/* Main */}
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-30 flex h-14 items-center gap-3 border-b border-line bg-base/90 px-4 backdrop-blur sm:px-6">
          <Button
            variant="ghost"
            size="icon"
            className="lg:hidden"
            onClick={() => setMobileOpen(true)}
            aria-label="Open menu"
          >
            <Menu className="h-5 w-5" />
          </Button>

          <div className="ml-auto flex items-center gap-3">
            <div className="hidden sm:block">
              <Select value={role} onValueChange={(v) => {
                const next = v as Role;
                setRole(next);
                if (next !== "farmer" && location.pathname.startsWith("/dashboard")) {
                  navigate("/admin");
                }
              }}>
                <SelectTrigger className="h-8 w-44 text-xs" aria-label="Role">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {roleOptions.map((r) => (
                    <SelectItem key={r.value} value={r.value} className="text-xs">
                      {t(r.labelKey)}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            <Link to="/alerts" className="relative" aria-label={`${t("nav.alerts")} — ${unread} unread`}>
              <span className="flex h-8 w-8 items-center justify-center rounded-md text-ink-muted transition-colors hover:bg-leaf-50 hover:text-ink">
                <Bell className="h-4.5 w-4.5" />
              </span>
              {unread > 0 && (
                <motion.span
                  className="absolute -right-0.5 -top-0.5 flex h-4 min-w-4 items-center justify-center rounded-full bg-red-subtle px-1 text-[10px] font-semibold text-white"
                  animate={{ scale: [1, 1.15, 1] }}
                  transition={{ duration: 2, repeat: Infinity, ease: "easeInOut" }}
                >
                  {unread}
                </motion.span>
              )}
            </Link>

            <LanguageSelect />
          </div>
        </header>

        <main className="flex-1 px-4 py-6 sm:px-6 lg:px-8">
          <motion.div
            key={location.pathname}
            initial={{ opacity: 0, y: 6 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.25 }}
            className="mx-auto max-w-7xl"
          >
            <Outlet />
          </motion.div>
        </main>
      </div>
    </div>
  );
}
