import { useState } from "react";
import { CheckCircle2, Loader2, RotateCcw, Save, Server, Settings as SettingsIcon } from "lucide-react";
import { PageHeader } from "@/components/shared/Headers";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import { fetchHealth, getApiBase, getThreshold, setApiBase, setThreshold } from "@/research/api";
import { formatPercent } from "@/research/format";
import type { HealthResponse } from "@/research/types";

const DEFAULT_BASE = "http://127.0.0.1:8765";

export default function Settings() {
  const [base, setBase] = useState(() => getApiBase());
  const [threshold, setThresholdState] = useState(() => getThreshold());
  const [saved, setSaved] = useState(false);
  const [testing, setTesting] = useState(false);
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleSave = () => {
    setApiBase(base);
    setThreshold(threshold);
    setSaved(true);
    setError(null);
  };

  const handleTest = async () => {
    setTesting(true);
    setError(null);
    setHealth(null);
    try {
      setHealth(await fetchHealth(base));
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Could not reach the research API.");
    } finally {
      setTesting(false);
    }
  };

  const handleReset = () => {
    setBase(DEFAULT_BASE);
    setThresholdState(0.6);
    setApiBase(DEFAULT_BASE);
    setThreshold(0.6);
    setSaved(true);
    setError(null);
    setHealth(null);
  };

  return (
    <div>
      <PageHeader title="Settings" subtitle="Configure the local research API and the default abstention threshold. Settings stay in this browser." />

      <div className="mx-auto grid max-w-5xl gap-5 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <SettingsIcon className="h-4 w-4 text-leaf-600" aria-hidden="true" /> Local research API
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-5">
            <div className="space-y-1.5">
              <Label htmlFor="api-base">API base URL</Label>
              <Input
                id="api-base"
                value={base}
                onChange={(event) => {
                  setBase(event.target.value);
                  setSaved(false);
                }}
                placeholder={DEFAULT_BASE}
                spellCheck={false}
                autoComplete="off"
              />
              <p className="text-xs text-ink-muted">
                Used by Disease Prediction and Explainability. Start the API with <code>python -m kisanrakshak.server</code>.
              </p>
            </div>

            <div className="space-y-1.5">
              <div className="flex items-center justify-between">
                <Label htmlFor="default-threshold">Default abstention threshold</Label>
                <span className="text-xs font-semibold text-ink-muted">{formatPercent(threshold, 0)}</span>
              </div>
              <input
                id="default-threshold"
                type="range"
                min={0.3}
                max={0.95}
                step={0.05}
                value={threshold}
                onChange={(event) => {
                  setThresholdState(Number(event.target.value));
                  setSaved(false);
                }}
                className="w-full accent-[#326a3f]"
              />
              <p className="text-xs text-ink-muted">
                Predictions below this calibrated confidence are withheld with: "Unable to provide a reliable disease prediction. Please consult an agricultural
                expert." A threshold of 100% means never accept.
              </p>
            </div>

            {saved && (
              <p role="status" className="flex items-center gap-1.5 rounded-md border border-leaf-200 bg-green-wash px-3 py-2 text-xs text-green-subtle">
                <CheckCircle2 className="h-3.5 w-3.5" aria-hidden="true" /> Settings saved in this browser.
              </p>
            )}
            {error && (
              <p role="alert" className="rounded-md border border-red-200 bg-red-wash px-3 py-2 text-xs text-red-subtle">
                {error}
              </p>
            )}

            <div className="flex flex-wrap gap-2">
              <Button onClick={handleSave}>
                <Save className="h-4 w-4" /> Save settings
              </Button>
              <Button variant="outline" onClick={() => void handleTest()} disabled={testing}>
                {testing ? <Loader2 className="h-4 w-4 animate-spin" /> : <Server className="h-4 w-4" />}
                {testing ? "Testing…" : "Test connection"}
              </Button>
              <Button variant="ghost" onClick={handleReset}>
                <RotateCcw className="h-4 w-4" /> Reset defaults
              </Button>
            </div>
          </CardContent>
        </Card>

        <div className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Connection status</CardTitle>
            </CardHeader>
            <CardContent>
              {!health && !testing && (
                <p className="text-xs leading-relaxed text-ink-muted">
                  No connection test yet. The static research pages work without the API by reading <code>/research/report.json</code>. Live prediction and
                  explanation need the local server.
                </p>
              )}
              {testing && (
                <p role="status" className="flex items-center gap-2 text-xs text-ink-muted">
                  <Loader2 className="h-4 w-4 animate-spin text-leaf-600" /> Checking {base}/health…
                </p>
              )}
              {health && (
                <div className="space-y-3">
                  <div className="flex items-center gap-2">
                    <Badge variant="low">{health.status}</Badge>
                    <span className="text-xs text-ink-muted">Engine {health.engine_version}</span>
                  </div>
                  <dl className="space-y-2 text-xs">
                    <div className="flex justify-between gap-4 border-b border-line pb-2">
                      <dt className="text-ink-muted">Model</dt>
                      <dd className="font-medium text-ink">{health.model}</dd>
                    </div>
                    <div className="flex justify-between gap-4 border-b border-line pb-2">
                      <dt className="text-ink-muted">Temperature</dt>
                      <dd className="font-medium text-ink">{health.temperature.toFixed(3)}</dd>
                    </div>
                    <div className="flex justify-between gap-4 border-b border-line pb-2">
                      <dt className="text-ink-muted">Server default threshold</dt>
                      <dd className="font-medium text-ink">{formatPercent(health.default_threshold, 0)}</dd>
                    </div>
                    <div className="flex justify-between gap-4 border-b border-line pb-2">
                      <dt className="text-ink-muted">Report available</dt>
                      <dd className="font-medium text-ink">{health.report_available ? "yes" : "no"}</dd>
                    </div>
                  </dl>
                  <div>
                    <p className="text-xs text-ink-muted">Model classes</p>
                    <div className="mt-1.5 flex flex-wrap gap-1.5">
                      {health.classes.map((label) => (
                        <Badge key={label} variant="outline">
                          {label}
                        </Badge>
                      ))}
                    </div>
                  </div>
                </div>
              )}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Commands</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3 text-xs">
              <div>
                <p className="font-medium text-ink">Run evaluation and generate reports</p>
                <code className="mt-1 block overflow-x-auto rounded-md border border-line bg-base p-2 text-ink-muted">
                  python -m kisanrakshak.evaluate --config configs/evaluation.yaml
                </code>
              </div>
              <div>
                <p className="font-medium text-ink">Start the local API</p>
                <code className="mt-1 block overflow-x-auto rounded-md border border-line bg-base p-2 text-ink-muted">
                  python -m kisanrakshak.server --model eval/outputs/phase9/models/softmax_linear.json
                </code>
              </div>
              <div>
                <p className="font-medium text-ink">Run tests</p>
                <code className="mt-1 block overflow-x-auto rounded-md border border-line bg-base p-2 text-ink-muted">python -m pytest -q</code>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
