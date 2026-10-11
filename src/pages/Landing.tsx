import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { AnimatePresence, motion } from "framer-motion";
import {
  ArrowRight,
  Bell,
  Bug,
  FlaskConical,
  Leaf,
  Map,
  ScanSearch,
  ShieldCheck,
  Sprout,
  Sun,
  TrendingUp,
  Users,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { useI18n } from "@/i18n/LanguageContext";
import { LANGUAGES } from "@/i18n/translations";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { rotatingTips } from "@/data/mock";
import type { Language } from "@/types";

const navLinks = [
  { href: "#problem", label: "Problem" },
  { href: "#how", label: "How it works" },
  { href: "#capabilities", label: "Capabilities" },
  { href: "#benefits", label: "Benefits" },
];

const capabilities = [
  {
    icon: ScanSearch,
    title: "Leaf image analysis",
    body: "Photograph a symptomatic leaf and get a disease diagnosis with confidence, severity and symptoms explained in plain language.",
  },
  {
    icon: Bug,
    title: "Pest-trap monitoring",
    body: "Upload sticky-trap photos to identify pests, estimate counts and compare against your historical baseline and outbreak thresholds.",
  },
  {
    icon: TrendingUp,
    title: "Risk prediction",
    body: "3-day and 7-day disease risk plus pest outbreak probability, driven by weather, crop stage, location and regional history.",
  },
  {
    icon: Map,
    title: "Geospatial hotspots",
    body: "A live regional map of disease and pest clusters so you know when an outbreak is approaching your farm — not after it arrives.",
  },
  {
    icon: ShieldCheck,
    title: "Expert validation",
    body: "Low-confidence AI results are routed to plant pathologists and extension officers, with laboratory referral when needed.",
  },
  {
    icon: Bell,
    title: "Advisories & follow-up",
    body: "Actionable guidance with due dates, follow-up re-scan reminders and outcomes tracked in your complete farm history.",
  },
];

const steps = [
  { key: "landing.step1.title", bodyKey: "landing.step1.body", image: "/images/farmer-phone.png", icon: Sun },
  { key: "landing.step2.title", bodyKey: "landing.step2.body", image: "/images/diseased-leaf.png", icon: ScanSearch },
  { key: "landing.step3.title", bodyKey: "landing.step3.body", image: "/images/pest-trap.png", icon: FlaskConical },
  { key: "landing.step4.title", bodyKey: "landing.step4.body", image: "/images/hero-field.png", icon: Sprout },
];

const benefits = [
  {
    icon: Leaf,
    title: "Save the harvest",
    body: "Catching infection days earlier is often the difference between a treatable patch and a lost season.",
  },
  {
    icon: Users,
    title: "Works for the whole chain",
    body: "Farmers get advice, extension workers get regional surveillance, experts get structured cases to validate.",
  },
  {
    icon: FlaskConical,
    title: "Honest about uncertainty",
    body: "When AI confidence is low, the platform says so and routes the case to a human expert or laboratory.",
  },
];

function LandingNav() {
  const { t, lang, setLang } = useI18n();
  return (
    <header className="sticky top-0 z-40 border-b border-line bg-base/85 backdrop-blur">
      <div className="mx-auto flex h-16 max-w-6xl items-center gap-6 px-4 sm:px-6">
        <Link to="/" className="flex items-center gap-2.5">
          <span className="flex h-8 w-8 items-center justify-center rounded-md bg-leaf-800 text-leaf-100">
            <Leaf className="h-4.5 w-4.5" aria-hidden="true" />
          </span>
          <span className="font-display text-base font-semibold tracking-tight">KisanRakshak AI</span>
        </Link>
        <nav aria-label="Landing navigation" className="hidden items-center gap-5 md:flex">
          {navLinks.map((l) => (
            <a
              key={l.href}
              href={l.href}
              className="text-sm text-ink-muted transition-colors hover:text-ink"
            >
              {l.label}
            </a>
          ))}
        </nav>
        <div className="ml-auto flex items-center gap-3">
          <div className="hidden items-center gap-1.5 sm:flex">
            <span className="sr-only">{t("common.language")}</span>
            <Select value={lang} onValueChange={(v) => setLang(v as Language)}>
              <SelectTrigger className="h-8 w-28 border-transparent bg-transparent text-xs shadow-none" aria-label={t("common.language")}>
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
          <Button asChild size="sm" className="hidden sm:inline-flex">
            <Link to="/dashboard">{t("common.viewDashboard")}</Link>
          </Button>
          <Button asChild variant="outline" size="sm">
            <Link to="/detect">{t("common.checkCropHealth")}</Link>
          </Button>
        </div>
      </div>
    </header>
  );
}

function Hero() {
  const { t } = useI18n();
  return (
    <section className="grain relative overflow-hidden border-b border-line">
      <div className="mx-auto grid max-w-6xl items-center gap-10 px-4 py-16 sm:px-6 lg:grid-cols-[1.1fr_1fr] lg:py-24">
        <motion.div initial={{ opacity: 0, y: 14 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.5 }}>
          <p className="flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.14em] text-leaf-600">
            <span className="relative flex h-2 w-2">
              <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-leaf-400 opacity-60" />
              <span className="relative inline-flex h-2 w-2 rounded-full bg-leaf-600" />
            </span>
            Smart India Hackathon · Problem 26131
          </p>
          <h1 className="mt-4 font-display text-4xl font-semibold leading-[1.1] tracking-tight text-ink sm:text-5xl lg:text-[3.4rem]">
            {t("hero.title")}
          </h1>
          <p className="mt-5 max-w-xl text-base leading-relaxed text-ink-muted">{t("hero.subtitle")}</p>
          <div className="mt-8 flex flex-wrap gap-3">
            <Button asChild size="lg">
              <Link to="/detect">
                {t("common.checkCropHealth")} <ArrowRight className="h-4 w-4" />
              </Link>
            </Button>
            <Button asChild variant="outline" size="lg">
              <Link to="/dashboard">{t("common.viewDashboard")}</Link>
            </Button>
          </div>
          <p className="mt-6 text-xs text-ink-muted">{t("app.tagline")}</p>
        </motion.div>
        <motion.div
          initial={{ opacity: 0, scale: 0.97 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.6, delay: 0.15 }}
          className="relative"
        >
          <img
            src="/images/hero-field.png"
            alt="Healthy green crop field at golden hour with a farmer inspecting plants"
            className="aspect-[16/11] w-full rounded-xl border border-line object-cover shadow-[0_16px_40px_-16px_rgba(29,58,37,0.35)]"
            width={1792}
            height={1024}
          />
          <Card className="absolute -bottom-5 left-4 flex items-center gap-3 p-3 sm:left-6">
            <span className="flex h-9 w-9 items-center justify-center rounded-md bg-green-wash text-green-subtle">
              <ShieldCheck className="h-4.5 w-4.5" />
            </span>
            <div className="pr-2">
              <p className="text-xs text-ink-muted">Tomato · East plot</p>
              <p className="text-sm font-semibold text-ink">Early Blight detected · 92%</p>
            </div>
          </Card>
        </motion.div>
      </div>
    </section>
  );
}

function ProblemSolution() {
  const { t } = useI18n();
  return (
    <section id="problem" className="border-b border-line bg-surface">
      <div className="mx-auto grid max-w-6xl gap-8 px-4 py-16 sm:px-6 lg:grid-cols-2">
        {[
          { title: t("landing.problem.title"), body: t("landing.problem.body"), accent: "text-red-subtle" },
          { title: t("landing.solution.title"), body: t("landing.solution.body"), accent: "text-leaf-700" },
        ].map((block) => (
          <motion.div
            key={block.title}
            initial={{ opacity: 0, y: 12 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, margin: "-60px" }}
            transition={{ duration: 0.45 }}
            className="border-l-2 border-line pl-6"
          >
            <p className={`text-xs font-semibold uppercase tracking-[0.14em] ${block.accent}`}>
              {block.title}
            </p>
            <p className="mt-3 font-display text-xl font-medium leading-relaxed text-ink sm:text-2xl">
              {block.body}
            </p>
          </motion.div>
        ))}
      </div>
    </section>
  );
}

function HowItWorks() {
  const { t } = useI18n();
  return (
    <section id="how" className="border-b border-line">
      <div className="mx-auto max-w-6xl px-4 py-16 sm:px-6">
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.4 }}
        >
          <p className="text-xs font-semibold uppercase tracking-[0.14em] text-leaf-600">Process</p>
          <h2 className="mt-2 font-display text-3xl font-semibold tracking-tight text-ink">
            {t("landing.how.title")}
          </h2>
        </motion.div>
        <div className="mt-10 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {steps.map((step, i) => (
            <motion.div
              key={step.key}
              initial={{ opacity: 0, y: 14 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, margin: "-40px" }}
              transition={{ duration: 0.4, delay: i * 0.08 }}
            >
              <Card className="overflow-hidden transition-shadow hover:shadow-[0_4px_16px_rgba(35,39,31,0.08)]">
                <img
                  src={step.image}
                  alt={t(step.key)}
                  className="aspect-[4/3] w-full object-cover"
                  loading="lazy"
                  width={1280}
                  height={960}
                />
                <div className="p-4">
                  <div className="flex items-center gap-2">
                    <span className="flex h-7 w-7 items-center justify-center rounded-md bg-leaf-100 text-leaf-700">
                      <step.icon className="h-3.5 w-3.5" aria-hidden="true" />
                    </span>
                    <p className="text-xs font-semibold uppercase tracking-wide text-ink-muted">
                      Step {i + 1}
                    </p>
                  </div>
                  <h3 className="mt-2.5 text-base font-semibold text-ink">{t(step.key)}</h3>
                  <p className="mt-1 text-sm leading-relaxed text-ink-muted">{t(step.bodyKey)}</p>
                </div>
              </Card>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
}

function Capabilities() {
  const { t } = useI18n();
  return (
    <section id="capabilities" className="border-b border-line bg-surface">
      <div className="mx-auto max-w-6xl px-4 py-16 sm:px-6">
        <p className="text-xs font-semibold uppercase tracking-[0.14em] text-leaf-600">Platform</p>
        <h2 className="mt-2 font-display text-3xl font-semibold tracking-tight text-ink">
          {t("landing.cap.title")}
        </h2>
        <div className="mt-10 grid gap-px overflow-hidden rounded-lg border border-line bg-line sm:grid-cols-2 lg:grid-cols-3">
          {capabilities.map((cap, i) => (
            <motion.div
              key={cap.title}
              initial={{ opacity: 0, y: 10 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, margin: "-40px" }}
              transition={{ duration: 0.4, delay: (i % 3) * 0.06 }}
              className="group bg-surface p-6 transition-colors hover:bg-leaf-50/50"
            >
              <span className="flex h-9 w-9 items-center justify-center rounded-md bg-leaf-50 text-leaf-700 transition-colors group-hover:bg-leaf-100">
                <cap.icon className="h-4.5 w-4.5" aria-hidden="true" />
              </span>
              <h3 className="mt-4 text-sm font-semibold text-ink">{cap.title}</h3>
              <p className="mt-1.5 text-sm leading-relaxed text-ink-muted">{cap.body}</p>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
}

function Benefits() {
  return (
    <section id="benefits" className="border-b border-line">
      <div className="mx-auto grid max-w-6xl items-center gap-10 px-4 py-16 sm:px-6 lg:grid-cols-[1fr_1.1fr]">
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.14em] text-leaf-600">Why it matters</p>
          <h2 className="mt-2 font-display text-3xl font-semibold tracking-tight text-ink">
            Built for real farms, not demos
          </h2>
          <div className="mt-8 space-y-6">
            {benefits.map((b) => (
              <motion.div
                key={b.title}
                className="flex gap-4"
                initial={{ opacity: 0, x: -10 }}
                whileInView={{ opacity: 1, x: 0 }}
                viewport={{ once: true }}
                transition={{ duration: 0.4 }}
              >
                <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-md bg-leaf-100 text-leaf-700">
                  <b.icon className="h-4.5 w-4.5" aria-hidden="true" />
                </span>
                <div>
                  <h3 className="text-sm font-semibold text-ink">{b.title}</h3>
                  <p className="mt-1 text-sm leading-relaxed text-ink-muted">{b.body}</p>
                </div>
              </motion.div>
            ))}
          </div>
        </div>
        <div className="relative overflow-hidden rounded-xl border border-line">
          <img
            src="/images/farmer-phone.png"
            alt="Farmer scanning a leaf with a smartphone in the field"
            className="aspect-[5/4] w-full object-cover"
            loading="lazy"
            width={1280}
            height={1024}
          />
        </div>
      </div>
    </section>
  );
}

function TipsTicker() {
  const [index, setIndex] = useState(0);

  useEffect(() => {
    const timer = setInterval(() => setIndex((i) => (i + 1) % rotatingTips.length), 4200);
    return () => clearInterval(timer);
  }, []);

  return (
    <section className="border-b border-line bg-leaf-900 text-leaf-100" aria-label="Agricultural tips">
      <div className="mx-auto flex min-h-16 max-w-6xl items-center gap-4 px-4 py-5 sm:px-6">
        <Sprout className="h-5 w-5 shrink-0 text-leaf-300" aria-hidden="true" />
        <div className="relative h-6 flex-1 overflow-hidden">
          <AnimatePresence mode="wait">
            <motion.p
              key={index}
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -12 }}
              transition={{ duration: 0.4 }}
              className="absolute inset-0 text-sm text-leaf-100"
            >
              {rotatingTips[index]}
            </motion.p>
          </AnimatePresence>
        </div>
        <span className="hidden shrink-0 text-xs text-leaf-300 sm:block">Field tip</span>
      </div>
    </section>
  );
}

function CtaSection() {
  const { t } = useI18n();
  return (
    <section className="border-b border-line">
      <div className="mx-auto max-w-6xl px-4 py-20 text-center sm:px-6">
        <motion.div
          initial={{ opacity: 0, y: 12 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.5 }}
        >
          <h2 className="mx-auto max-w-2xl font-display text-3xl font-semibold tracking-tight text-ink sm:text-4xl">
            Your next harvest is one scan away from being safer.
          </h2>
          <p className="mx-auto mt-4 max-w-xl text-sm leading-relaxed text-ink-muted">
            Register your farm, photograph a leaf, and get a diagnosis, risk forecast and action
            plan in minutes — with expert backup when it matters.
          </p>
          <div className="mt-8 flex flex-wrap justify-center gap-3">
            <Button asChild size="lg">
              <Link to="/detect">
                {t("common.checkCropHealth")} <ArrowRight className="h-4 w-4" />
              </Link>
            </Button>
            <Button asChild variant="outline" size="lg">
              <Link to="/register">Register your farm</Link>
            </Button>
          </div>
        </motion.div>
      </div>
    </section>
  );
}

function Footer() {
  return (
    <footer className="bg-surface">
      <div className="mx-auto flex max-w-6xl flex-col gap-6 px-4 py-10 sm:flex-row sm:items-center sm:justify-between sm:px-6">
        <div className="flex items-center gap-2.5">
          <span className="flex h-7 w-7 items-center justify-center rounded-md bg-leaf-800 text-leaf-100">
            <Leaf className="h-4 w-4" aria-hidden="true" />
          </span>
          <div>
            <p className="text-sm font-semibold text-ink">KisanRakshak AI</p>
            <p className="text-xs text-ink-muted">Detect Early. Act Smart. Save Crops.</p>
          </div>
        </div>
        <nav aria-label="Footer" className="flex flex-wrap gap-x-6 gap-y-2">
          {navLinks.map((l) => (
            <a key={l.href} href={l.href} className="text-xs text-ink-muted hover:text-ink">
              {l.label}
            </a>
          ))}
          <Link to="/dashboard" className="text-xs text-ink-muted hover:text-ink">
            Dashboard
          </Link>
        </nav>
        <p className="text-xs text-ink-muted">
          Built for Smart India Hackathon · Problem Statement 26131
        </p>
      </div>
    </footer>
  );
}

export default function Landing() {
  return (
    <div className="min-h-screen bg-base">
      <LandingNav />
      <Hero />
      <ProblemSolution />
      <HowItWorks />
      <Capabilities />
      <Benefits />
      <TipsTicker />
      <CtaSection />
      <Footer />
    </div>
  );
}
