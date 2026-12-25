import { AlertTriangle, CheckCircle2, ImagePlus, Loader2, RefreshCw, Search } from "lucide-react";
import { PageHeader } from "@/components/shared/Headers";
import { UploadZone } from "@/components/shared/UploadZone";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { useImageAnalysis } from "@/research/useImageAnalysis";
import { formatPercent, prettyLabel } from "@/research/format";

export default function DiseasePrediction() {
  const {
    previewUrl,
    result,
    error,
    loading,
    threshold,
    setThreshold,
    onImageSelected,
    clear,
    loadSample,
    analyze,
  } = useImageAnalysis();

  return (
    <div>
      <PageHeader
        title="Disease Prediction"
        subtitle="Local baseline model with calibrated confidence, uncertainty score and abstention. This is a decision-support output, not a confirmed diagnosis."
      />

      <div className="mx-auto grid max-w-6xl gap-5 lg:grid-cols-[1.05fr_1fr]">
        <div className="space-y-4">
          <Card>
            <CardContent className="p-5">
              <UploadZone
                previewUrl={previewUrl}
                onClear={clear}
                onImageSelected={onImageSelected}
                hint="PNG, JPEG or WebP, up to 12 MB. A single leaf filling the frame works best."
              />
              <div className="mt-4">
                <div className="flex items-center justify-between text-sm">
                  <label htmlFor="abstain-threshold" className="font-medium text-ink">
                    Abstention threshold
                  </label>
                  <span className="text-xs font-semibold text-ink-muted">{Math.round(threshold * 100)}%</span>
                </div>
                <input
                  id="abstain-threshold"
                  type="range"
                  min={0.3}
                  max={0.95}
                  step={0.05}
                  value={threshold}
                  onChange={(event) => setThreshold(Number(event.target.value))}
                  className="mt-2 w-full accent-[#326a3f]"
                />
                <p className="mt-1 text-xs text-ink-muted">
                  Predictions below this calibrated confidence are withheld with an expert-consultation message.
                </p>
              </div>
              {error && (
                <p role="alert" className="mt-3 rounded-md border border-red-200 bg-red-wash px-3 py-2 text-xs text-red-subtle">
                  {error}
                </p>
              )}
              <div className="mt-4 flex flex-wrap gap-2">
                <Button onClick={() => void analyze(false)} disabled={!previewUrl || loading}>
                  {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Search className="h-4 w-4" />}
                  {loading ? "Analysing…" : "Analyse image"}
                </Button>
                <Button variant="outline" onClick={() => void loadSample()} disabled={loading}>
                  <ImagePlus className="h-4 w-4" /> Use sample leaf
                </Button>
                {previewUrl && (
                  <Button variant="ghost" onClick={clear} disabled={loading}>
                    <RefreshCw className="h-4 w-4" /> Clear
                  </Button>
                )}
              </div>
            </CardContent>
          </Card>

          <Card className="border-l-2 border-l-leaf-600">
            <CardContent className="p-5 text-xs leading-relaxed text-ink-muted">
              <p className="font-semibold text-ink">How to read this result</p>
              <p className="mt-1">
                The calibrated confidence comes from temperature scaling on held-out calibration images from a small public sample. It is not a
                guarantee that the prediction is correct. Raw softmax confidence is shown only for comparison.
              </p>
            </CardContent>
          </Card>
        </div>

        <div className="space-y-4">
          {!result && !loading && (
            <Card className="flex min-h-64 flex-col items-center justify-center p-8 text-center">
              <span className="flex h-12 w-12 items-center justify-center rounded-full bg-leaf-50 text-leaf-600">
                <Search className="h-5 w-5" aria-hidden="true" />
              </span>
              <p className="mt-3 text-sm font-medium text-ink">No prediction yet</p>
              <p className="mt-1 max-w-xs text-xs text-ink-muted">
                Upload a leaf image or use the sample leaf. Start the local research API first: <code>python -m kisanrakshak.server</code>.
              </p>
            </Card>
          )}

          {loading && (
            <Card className="p-6" role="status" aria-live="polite">
              <div className="flex items-center gap-2 text-sm font-medium text-ink">
                <Loader2 className="h-4 w-4 animate-spin text-leaf-600" /> Running local model and calibration…
              </div>
            </Card>
          )}

          {result && (
            <>
              <Card>
                <CardContent className="p-5">
                  <p className="text-xs font-semibold uppercase tracking-[0.14em] text-leaf-600">Model output</p>
                  <h2 className="mt-1 font-display text-2xl font-semibold text-ink">{prettyLabel(result.prediction)}</h2>
                  <div className="mt-3 flex flex-wrap gap-2 text-xs text-ink-muted">
                    <span className="rounded-md border border-line bg-leaf-50 px-2 py-1">Model: {result.model}</span>
                    <span className="rounded-md border border-line bg-leaf-50 px-2 py-1">Threshold: {formatPercent(result.threshold, 0)}</span>
                    <span className="rounded-md border border-line bg-leaf-50 px-2 py-1">Temperature: {result.temperature.toFixed(3)}</span>
                  </div>
                  <div className="mt-4">
                    <div className="flex items-center justify-between text-xs text-ink-muted">
                      <span>Calibrated confidence</span>
                      <span className="font-semibold text-ink">{formatPercent(result.calibrated_confidence)}</span>
                    </div>
                    <Progress
                      value={result.calibrated_confidence * 100}
                      className="mt-1.5 h-1.5"
                      indicatorClassName={result.abstained ? "bg-amber-subtle" : "bg-leaf-600"}
                      aria-label={`Calibrated confidence ${formatPercent(result.calibrated_confidence)}`}
                    />
                  </div>
                  <dl className="mt-4 grid grid-cols-2 gap-3 text-xs sm:grid-cols-4">
                    <div className="rounded-md border border-line p-2.5">
                      <dt className="text-ink-muted">Uncertainty score</dt>
                      <dd className="mt-1 text-base font-semibold text-ink">{formatPercent(result.uncertainty_score)}</dd>
                    </div>
                    <div className="rounded-md border border-line p-2.5">
                      <dt className="text-ink-muted">Raw softmax</dt>
                      <dd className="mt-1 text-base font-semibold text-ink">{formatPercent(result.raw_confidence)}</dd>
                    </div>
                    <div className="rounded-md border border-line p-2.5">
                      <dt className="text-ink-muted">Normalized entropy</dt>
                      <dd className="mt-1 text-base font-semibold text-ink">{formatPercent(result.entropy)}</dd>
                    </div>
                    <div className="rounded-md border border-line p-2.5">
                      <dt className="text-ink-muted">Tier</dt>
                      <dd className="mt-1 flex items-center gap-1 text-base font-semibold text-ink">
                        {result.abstained ? "Withheld" : "Accepted"}
                      </dd>
                    </div>
                  </dl>
                </CardContent>
              </Card>

              {result.abstained && result.abstain_message && (
                <div role="alert" className="flex items-start gap-3 rounded-lg border border-amber-200 bg-amber-wash p-4">
                  <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-amber-subtle" aria-hidden="true" />
                  <div>
                    <p className="text-sm font-semibold text-amber-subtle">Prediction withheld</p>
                    <p className="mt-1 text-sm text-amber-subtle">{result.abstain_message}</p>
                  </div>
                </div>
              )}

              {!result.abstained && (
                <div className="flex items-start gap-3 rounded-lg border border-leaf-200 bg-green-wash p-4">
                  <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-green-subtle" aria-hidden="true" />
                  <p className="text-xs leading-relaxed text-green-subtle">
                    The calibrated confidence is above the configured threshold. This is still decision-support information, not a confirmed diagnosis.
                  </p>
                </div>
              )}

              <Card>
                <CardHeader>
                  <CardTitle>Candidate classes</CardTitle>
                </CardHeader>
                <CardContent>
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead>Class</TableHead>
                        <TableHead>Calibrated</TableHead>
                        <TableHead>Raw</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      {result.top_k.map((item) => (
                        <TableRow key={item.label}>
                          <TableCell className="font-medium text-ink">{prettyLabel(item.label)}</TableCell>
                          <TableCell>{formatPercent(item.probability)}</TableCell>
                          <TableCell className="text-ink-muted">{formatPercent(item.raw_probability)}</TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                  <p className="mt-3 text-xs text-ink-muted">{result.calibration_note}</p>
                </CardContent>
              </Card>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
