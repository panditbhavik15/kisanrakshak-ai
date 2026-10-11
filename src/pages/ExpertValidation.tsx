import { AlertTriangle, FlaskConical, ShieldCheck, Stethoscope } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { PageHeader, SectionHeader } from "@/components/shared/Headers";
import { StatusBadge } from "@/components/shared/Badges";
import { useI18n } from "@/i18n/LanguageContext";
import { expertValidations } from "@/data/mock";

export default function ExpertValidation() {
  const { t } = useI18n();
  const lowConfidenceCases = expertValidations.filter((v) => v.aiConfidence < 60);

  return (
    <div>
      <PageHeader title={t("nav.expert")} subtitle={t("page.expert.sub")} />

      {lowConfidenceCases.length > 0 && (
        <div
          role="status"
          className="mb-6 flex items-start gap-3 rounded-lg border border-amber-200 bg-amber-wash p-4"
        >
          <AlertTriangle className="mt-0.5 h-4.5 w-4.5 shrink-0 text-amber-subtle" />
          <div>
            <p className="text-sm font-medium text-amber-subtle">{t("detect.lowConfidence")}</p>
            <p className="mt-1 text-xs text-ink-muted">
              {lowConfidenceCases.length} case{lowConfidenceCases.length > 1 ? "s" : ""} below the
              60% confidence threshold — AI predictions are never presented as guaranteed facts.
            </p>
          </div>
        </div>
      )}

      <SectionHeader
        title="Verification history"
        description="Every AI prediction reviewed by a plant pathologist, extension officer or laboratory"
      />

      <div className="mt-4 grid gap-4 lg:grid-cols-2">
        {expertValidations.map((v) => (
          <Card key={v.id} className="transition-shadow hover:shadow-[0_2px_8px_rgba(35,39,31,0.07)]">
            <CardHeader>
              <div className="flex items-start justify-between gap-3">
                <div className="min-w-0">
                  <CardTitle className="truncate">{v.aiPrediction}</CardTitle>
                  <p className="mt-0.5 text-xs text-ink-muted">
                    {v.crop} · Scan {v.scanId} · {v.timestamp}
                  </p>
                </div>
                <StatusBadge status={v.status} />
              </div>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <div className="flex items-center justify-between text-xs">
                  <span className="text-ink-muted">AI confidence</span>
                  <span className={`font-semibold ${v.aiConfidence < 60 ? "text-red-subtle" : "text-ink"}`}>
                    {v.aiConfidence}%
                  </span>
                </div>
                <Progress
                  value={v.aiConfidence}
                  className="mt-1 h-1.5"
                  indicatorClassName={v.aiConfidence < 60 ? "bg-red-subtle" : v.aiConfidence < 80 ? "bg-amber-subtle" : "bg-leaf-600"}
                  aria-label={`AI confidence ${v.aiConfidence}%`}
                />
              </div>

              <div className="flex items-start gap-3 rounded-md border border-line bg-leaf-50/40 p-3">
                <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-surface text-leaf-700">
                  <Stethoscope className="h-4 w-4" aria-hidden="true" />
                </span>
                <div className="min-w-0">
                  <p className="text-xs font-semibold text-ink">{v.expertName}</p>
                  <p className="text-[11px] text-ink-muted">{v.expertRole}</p>
                  <p className="mt-1.5 text-xs leading-relaxed text-ink-muted">{v.comment}</p>
                </div>
              </div>

              {v.correctedDiagnosis && (
                <div className="flex items-center gap-2 rounded-md border border-amber-200 bg-amber-wash px-3 py-2 text-xs">
                  <ShieldCheck className="h-3.5 w-3.5 shrink-0 text-amber-subtle" />
                  <span className="text-amber-subtle">
                    Corrected diagnosis: <strong>{v.correctedDiagnosis}</strong>
                  </span>
                </div>
              )}

              {v.labReferral && (
                <div className="flex items-center gap-2 rounded-md border border-red-200 bg-red-wash px-3 py-2 text-xs">
                  <FlaskConical className="h-3.5 w-3.5 shrink-0 text-red-subtle" />
                  <span className="text-red-subtle">
                    Laboratory referral: <strong>{v.labReferral}</strong>
                  </span>
                </div>
              )}
            </CardContent>
          </Card>
        ))}
      </div>

      <section className="mt-10 pb-8">
        <SectionHeader title="How validation works" />
        <ol className="mt-4 grid gap-4 sm:grid-cols-3">
          {[
            {
              title: "AI scans and scores",
              body: "Every detection carries a confidence score. Scores at or above 80% are shown as high-confidence results.",
            },
            {
              title: "Humans review the uncertain",
              body: "Results between 60–80% go to an extension officer; below 60% goes to a plant pathologist or laboratory.",
            },
            {
              title: "Corrections feed the record",
              body: "Expert corrections are stored in farm history, so future scans for the same farm start from verified knowledge.",
            },
          ].map((s, i) => (
            <li key={s.title} className="rounded-lg border border-line bg-surface p-4">
              <p className="font-display text-2xl font-semibold text-leaf-200">{String(i + 1).padStart(2, "0")}</p>
              <h3 className="mt-1.5 text-sm font-semibold text-ink">{s.title}</h3>
              <p className="mt-1 text-xs leading-relaxed text-ink-muted">{s.body}</p>
            </li>
          ))}
        </ol>
      </section>
    </div>
  );
}
