"""CSV, HTML and PDF report export from computed evaluation data."""

from __future__ import annotations

import csv
import html
import textwrap
from pathlib import Path


def _fmt(value, digits: int = 3) -> str:
    if value is None:
        return "n/a"
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, float):
        return f"{value:.{digits}f}"
    return str(value)


def write_csv_exports(report: dict, out_dir: str | Path) -> None:
    target = Path(out_dir)
    target.mkdir(parents=True, exist_ok=True)

    metrics_fields = [
        "model",
        "dataset",
        "role",
        "domain",
        "samples",
        "accuracy",
        "macro_precision",
        "macro_recall",
        "macro_f1",
        "ece_before",
        "ece_after",
        "nll_before",
        "nll_after",
        "brier_before",
        "brier_after",
        "temperature",
        "threshold",
        "abstention_rate",
        "coverage",
        "selective_accuracy",
        "inference_ms_per_image",
        "fit_seconds",
        "model_size_bytes",
        "calibration_fit_peak_memory_bytes",
    ]
    with (target / "metrics.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=metrics_fields)
        writer.writeheader()
        for row in report["evaluations"]:
            writer.writerow(
                {
                    "model": row["model"],
                    "dataset": row["dataset"],
                    "role": row["role"],
                    "domain": row["domain"],
                    "samples": row["samples"],
                    "accuracy": row["metrics"]["accuracy"],
                    "macro_precision": row["metrics"]["macro_precision"],
                    "macro_recall": row["metrics"]["macro_recall"],
                    "macro_f1": row["metrics"]["macro_f1"],
                    "ece_before": row["calibration_before"]["ece"],
                    "ece_after": row["calibration_after"]["ece"],
                    "nll_before": row["calibration_before"]["nll"],
                    "nll_after": row["calibration_after"]["nll"],
                    "brier_before": row["calibration_before"]["brier"],
                    "brier_after": row["calibration_after"]["brier"],
                    "temperature": row["temperature"],
                    "threshold": row["abstention"]["threshold"],
                    "abstention_rate": row["abstention"]["abstention_rate"],
                    "coverage": row["abstention"]["coverage"],
                    "selective_accuracy": row["abstention"]["selective_accuracy"],
                    "inference_ms_per_image": row["inference_ms_per_image"],
                    "fit_seconds": row["fit_seconds"],
                    "model_size_bytes": row["model_size_bytes"],
                    "calibration_fit_peak_memory_bytes": row["calibration_fit_peak_memory_bytes"],
                }
            )

    with (target / "per_class_metrics.csv").open("w", newline="", encoding="utf-8") as handle:
        fields = ["model", "dataset", "label", "support", "precision", "recall", "f1"]
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for row in report["evaluations"]:
            for item in row["metrics"]["per_class"]:
                writer.writerow(
                    {
                        "model": row["model"],
                        "dataset": row["dataset"],
                        "label": item["label"],
                        "support": item["support"],
                        "precision": item["precision"],
                        "recall": item["recall"],
                        "f1": item["f1"],
                    }
                )

    with (target / "calibration.csv").open("w", newline="", encoding="utf-8") as handle:
        fields = ["model", "dataset", "bin", "lower", "upper", "count", "mean_confidence", "accuracy", "gap"]
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for row in report["evaluations"]:
            for item in row["calibration_after"]["reliability"]:
                writer.writerow(
                    {
                        "model": row["model"],
                        "dataset": row["dataset"],
                        "bin": item["bin"],
                        "lower": item["lower"],
                        "upper": item["upper"],
                        "count": item["count"],
                        "mean_confidence": item["mean_confidence"],
                        "accuracy": item["accuracy"],
                        "gap": item["gap"],
                    }
                )


def _table(headers: list[str], rows: list[list[object]]) -> str:
    head = "".join(f"<th>{html.escape(str(h))}</th>" for h in headers)
    body = []
    for row in rows:
        cells = "".join(f"<td>{html.escape(_fmt(cell))}</td>" for cell in row)
        body.append(f"<tr>{cells}</tr>")
    return f"<div class='table-wrap'><table><thead><tr>{head}</tr></thead><tbody>{''.join(body)}</tbody></table></div>"


def _bars(items: list[tuple[str, float]], max_value: float = 1.0) -> str:
    rows = []
    for label, value in items:
        width = max(0.0, min(100.0, (value / max_value) * 100.0)) if max_value > 0 else 0.0
        rows.append(
            "<div class='bar-row'>"
            f"<span class='bar-label'>{html.escape(label)}</span>"
            f"<span class='bar-track'><span class='bar-fill' style='width:{width:.1f}%'></span></span>"
            f"<span class='bar-value'>{html.escape(_fmt(value))}</span>"
            "</div>"
        )
    return "<div class='bars'>" + "".join(rows) + "</div>"


def render_html(report: dict) -> str:
    summary = report["summary"]
    comparison = report["model_comparison"]
    datasets = report["datasets"]

    summary_rows = [
        ["Run label", report["run_label"]],
        ["Generated (UTC)", report["generated_at_utc"]],
        ["Models", summary["models"]],
        ["Evaluation datasets", summary["evaluation_datasets"]],
        ["Training images (fit / calibration)", f"{summary['training_images']} / {summary['calibration_images']}"],
        ["Evaluation images", summary["evaluation_images"]],
        ["Classes in training split", ", ".join(summary["classes"])],
        ["Model with highest sample mean macro-F1", summary["best_model_by_sample_mean_macro_f1"]],
    ]

    dataset_rows = []
    for item in datasets["evaluation"]:
        dataset_rows.append(
            [
                item["name"],
                item["role"],
                item["domain"],
                item["images"],
                item["class_count"],
                item["imbalance_ratio"],
                "yes" if item["imbalanced"] else "no",
                ", ".join(item.get("missing_classes", [])) or "none",
                item["source"],
                item["license"],
            ]
        )

    comparison_rows = [
        [
            row["rank_by_mean_macro_f1"],
            row["model"],
            row["mean_macro_f1"],
            row["mean_accuracy"],
            row["mean_ece_before"],
            row["mean_ece_after"],
            row["mean_inference_ms_per_image"],
            row["model_size_bytes"],
            row["calibration_fit_peak_memory_bytes"],
        ]
        for row in comparison
    ]

    evaluation_rows = []
    for row in report["evaluations"]:
        abst = row["abstention"]
        evaluation_rows.append(
            [
                row["model"],
                row["dataset"],
                row["role"],
                row["samples"],
                row["metrics"]["accuracy"],
                row["metrics"]["macro_f1"],
                row["calibration_before"]["ece"],
                row["calibration_after"]["ece"],
                row["calibration_after"]["nll"],
                row["temperature"],
                abst["abstention_rate"],
                abst["coverage"],
                abst["selective_accuracy"],
                row["inference_ms_per_image"],
                ", ".join(row["missing_classes"]) or "none",
            ]
        )

    per_class_rows = []
    for row in report["evaluations"]:
        for item in row["metrics"]["per_class"]:
            per_class_rows.append(
                [row["model"], row["dataset"], item["label"], item["support"], item["precision"], item["recall"], item["f1"]]
            )

    confusion_sections = []
    for row in report["evaluations"]:
        confusion_sections.append(
            f"<h3>{html.escape(row['model'])} on {html.escape(row['dataset'])}</h3>"
            + _table(
                ["true \\ predicted"] + row["confusion_matrix_labels"],
                [
                    [row["confusion_matrix_labels"][i]] + values
                    for i, values in enumerate(row["confusion_matrix"])
                ],
            )
        )

    bar_items = [
        (f"{row['model']} / {row['dataset']} (macro-F1)", row["metrics"]["macro_f1"])
        for row in report["evaluations"]
    ]
    ece_items = [
        (f"{row['model']} / {row['dataset']} ECE before", row["calibration_before"]["ece"])
        for row in report["evaluations"]
    ] + [
        (f"{row['model']} / {row['dataset']} ECE after", row["calibration_after"]["ece"])
        for row in report["evaluations"]
    ]
    explanation = report.get("explanation_example", {})

    limitations = "".join(f"<li>{html.escape(item)}</li>" for item in report["limitations"])
    methodology = "".join(f"<li>{html.escape(item)}</li>" for item in report["methodology"])
    repro = report["reproducibility"]
    git_info = repro.get("git", {})
    versions = ", ".join(f"{k} {v}" for k, v in repro.get("versions", {}).items())
    leakage_items = report["leakage"]["items"]
    leakage_html = (
        _table(
            ["dataset", "path", "label", "reason", "where"],
            [[x.get("dataset"), x.get("path"), x.get("label"), x.get("reason"), x.get("where")] for x in leakage_items],
        )
        if leakage_items
        else "<p>No exact duplicate files were found across splits.</p>"
    )

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>KisanRakshak Research Report — {html.escape(report['run_label'])}</title>
<style>
  :root {{ --ink:#23271f; --muted:#6b7264; --line:#e4e1d6; --bg:#faf8f3; --leaf:#22442b; --leaf-soft:#f0f6f0; --amber:#b4791c; --amber-bg:#fbf1dc; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; padding:32px; background:var(--bg); color:var(--ink); font:14px/1.55 Inter,system-ui,sans-serif; }}
  main {{ max-width:1180px; margin:0 auto; }}
  h1 {{ font:600 30px/1.2 Georgia,serif; margin:0 0 8px; }}
  h2 {{ font:600 20px/1.25 Georgia,serif; margin:34px 0 10px; }}
  h3 {{ font-size:14px; margin:18px 0 8px; }}
  p {{ margin:8px 0; }}
  .muted {{ color:var(--muted); }}
  .notice {{ background:var(--amber-bg); border:1px solid #efd9ad; color:#7a5414; border-radius:8px; padding:12px 14px; margin:16px 0; }}
  .table-wrap {{ overflow-x:auto; margin:8px 0 16px; }}
  table {{ border-collapse:collapse; width:100%; background:#fff; border:1px solid var(--line); }}
  th, td {{ border-bottom:1px solid var(--line); padding:7px 9px; text-align:left; vertical-align:top; font-size:12px; }}
  th {{ background:var(--leaf-soft); color:#295434; font-size:11px; text-transform:uppercase; letter-spacing:.04em; }}
  tr:last-child td {{ border-bottom:0; }}
  code {{ background:#fff; border:1px solid var(--line); border-radius:4px; padding:1px 5px; }}
  .bars {{ display:grid; gap:5px; margin:8px 0 16px; }}
  .bar-row {{ display:grid; grid-template-columns:minmax(180px, 1.5fr) 2fr 64px; gap:8px; align-items:center; font-size:12px; }}
  .bar-label {{ color:var(--muted); }}
  .bar-track {{ background:#eef0e9; height:12px; border-radius:3px; overflow:hidden; }}
  .bar-fill {{ display:block; height:100%; background:#438651; }}
  .bar-value {{ text-align:right; font-variant-numeric:tabular-nums; }}
  figure {{ margin:12px 0; }}
  figure img {{ max-width:420px; width:100%; border:1px solid var(--line); border-radius:6px; background:#fff; }}
  figcaption {{ color:var(--muted); font-size:12px; margin-top:6px; }}
  ul {{ margin:8px 0; padding-left:22px; }}
  a {{ color:#295434; }}
  @media print {{ body {{ padding:0; background:#fff; }} }}
</style>
</head>
<body>
<main>
  <h1>KisanRakshak Research Report</h1>
  <p class="muted">Run <code>{html.escape(report['run_label'])}</code> · schema {html.escape(report['schema_version'])} · engine {html.escape(report['engine_version'])}</p>
  <div class="notice">{html.escape(summary['headline_disclaimer'])}</div>

  <h2>Run summary</h2>
  {_table(['Field', 'Value'], summary_rows)}

  <h2>Datasets and provenance</h2>
  {_table(['Dataset', 'Role', 'Domain', 'Images', 'Classes', 'Imbalance ratio', 'Imbalanced', 'Missing classes', 'Source', 'License'], dataset_rows)}
  <p class="muted">Training dataset {html.escape(datasets['train']['name'])}: {datasets['train']['images_available']} available images; fit {datasets['train']['fit']['images']}, calibration {datasets['train']['calibration']['images']}. Source: {html.escape(str(datasets['train']['source']))}.</p>
  <h3>Leakage and duplicate checks</h3>
  <p>{html.escape(report['leakage']['rule'])} Removed: {report['leakage']['exact_duplicate_files_removed']}.</p>
  {leakage_html}

  <h2>Model comparison</h2>
  {_table(['Rank', 'Model', 'Mean macro-F1', 'Mean accuracy', 'Mean ECE before', 'Mean ECE after', 'Inference ms/image', 'Model bytes', 'Peak fit memory bytes'], comparison_rows)}
  <p class="muted">Ranking is by mean macro-F1 across the evaluation datasets in this sample. It is a sample ranking only.</p>

  <h2>Per-dataset evaluation</h2>
  {_table(['Model', 'Dataset', 'Role', 'Samples', 'Accuracy', 'Macro-F1', 'ECE before', 'ECE after', 'NLL after', 'Temperature', 'Abstention rate', 'Coverage', 'Selective accuracy', 'Inference ms/image', 'Missing classes'], evaluation_rows)}

  <h2>Charts (computed values)</h2>
  <h3>Macro-F1 by model and dataset</h3>
  {_bars(bar_items, 1.0)}
  <h3>Calibration error before and after temperature scaling</h3>
  {_bars(ece_items, max([value for _, value in ece_items] + [0.01]))}

  <h2>Per-class metrics</h2>
  {_table(['Model', 'Dataset', 'Class', 'Support', 'Precision', 'Recall', 'F1'], per_class_rows)}

  <h2>Confusion matrices</h2>
  {''.join(confusion_sections)}

  <h2>Explanation example (model attribution)</h2>
  <p><strong>{html.escape(explanation.get('method', 'n/a'))}</strong> — model {html.escape(str(explanation.get('model', 'n/a')))}, target class {html.escape(str(explanation.get('target_class', 'n/a')))}, sample <code>{html.escape(str(explanation.get('sample_path', 'n/a')))}</code> (label {html.escape(str(explanation.get('sample_label', 'n/a')))}).</p>
  <p class="notice">{html.escape(explanation.get('attribution_note', ''))}</p>
  <figure><img src="explanation_overlay.png" alt="Occlusion attribution overlay on the example leaf image" /><figcaption>Overlay from occlusion sensitivity. It is model attribution, not proof of biological causation.</figcaption></figure>
  {_table(['Region', 'Probability drop', 'Share of total drop'], [[r['region'], r['probability_drop'], r['share']] for r in explanation.get('top_regions', [])])}

  <h2>Methodology</h2>
  <ul>{methodology}</ul>

  <h2>Limitations</h2>
  <ul>{limitations}</ul>

  <h2>Reproducibility metadata</h2>
  {_table(['Field', 'Value'], [
    ['Command', repro['command']],
    ['Seed', repro['seed']],
    ['Config SHA-256', repro['config_sha256']],
    ['Git commit', git_info.get('commit') or 'not available'],
    ['Git working tree dirty', git_info.get('dirty')],
    ['Versions', versions],
    ['Feature version', repro['feature_version']],
    ['Note', repro['note']],
  ])}

  <h2>Downloads</h2>
  <p><a href="report.json">JSON report</a> · <a href="metrics.csv">metrics.csv</a> · <a href="per_class_metrics.csv">per_class_metrics.csv</a> · <a href="calibration.csv">calibration.csv</a> · <a href="report.pdf">PDF report</a></p>
</main>
</body>
</html>
"""


def _text_page(pdf, title: str, lines: list[str], font_size: float = 8.5) -> None:
    import matplotlib.pyplot as plt

    fig = plt.figure(figsize=(8.27, 11.69))
    fig.text(0.07, 0.95, title, fontsize=15, fontweight="bold", va="top", family="serif")
    y = 0.91
    wrapped: list[str] = []
    for line in lines:
        if not line:
            wrapped.append("")
        else:
            wrapped.extend(textwrap.wrap(str(line), width=112) or [""])
    for line in wrapped:
        fig.text(0.07, y, line, fontsize=font_size, va="top", family="monospace")
        y -= 0.017
        if y < 0.06:
            pdf.savefig(fig)
            plt.close(fig)
            fig = plt.figure(figsize=(8.27, 11.69))
            fig.text(0.07, 0.95, title + " (continued)", fontsize=15, fontweight="bold", va="top", family="serif")
            y = 0.91
    pdf.savefig(fig)
    plt.close(fig)


def render_pdf(report: dict, path: str | Path) -> Path:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages

    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    summary = report["summary"]
    with PdfPages(target) as pdf:
        lines = [
            "KisanRakshak Research Intelligence Engine",
            f"Run label: {report['run_label']}",
            f"Generated (UTC): {report['generated_at_utc']}",
            f"Schema: {report['schema_version']} | Engine: {report['engine_version']}",
            "",
            "DISCLAIMER",
            summary["headline_disclaimer"],
            "",
            "RUN SUMMARY",
            f"Models: {summary['models']} | Evaluation datasets: {summary['evaluation_datasets']}",
            f"Training images (fit / calibration): {summary['training_images']} / {summary['calibration_images']}",
            f"Evaluation images: {summary['evaluation_images']}",
            f"Classes: {', '.join(summary['classes'])}",
            f"Highest sample mean macro-F1 model: {summary['best_model_by_sample_mean_macro_f1']}",
            "",
            "DATASETS",
        ]
        train = report["datasets"]["train"]
        lines.append(
            f"Train: {train['name']} | domain={train['domain']} | images={train['images_available']} | "
            f"fit={train['fit']['images']} | calibration={train['calibration']['images']}"
        )
        lines.append(f"Source: {train['source']}")
        lines.append(f"License: {train['license']}")
        for item in report["datasets"]["evaluation"]:
            lines.append(
                f"Eval: {item['name']} | role={item['role']} | domain={item['domain']} | images={item['images']} | "
                f"classes={item['class_count']} | imbalance_ratio={item['imbalance_ratio']} | "
                f"missing={', '.join(item.get('missing_classes', [])) or 'none'}"
            )
            lines.append(f"  source: {item['source']}")
            lines.append(f"  license: {item['license']}")
        lines.append("")
        lines.append(
            f"Leakage rule: {report['leakage']['rule']} Removed: {report['leakage']['exact_duplicate_files_removed']}."
        )
        _text_page(pdf, "Research report — summary and datasets", lines)

        lines = [
            "MODEL COMPARISON (sample ranking by mean macro-F1)",
            "model | mean_macro_f1 | mean_acc | ece_before | ece_after | inf_ms | bytes | fit_peak_bytes",
        ]
        for row in report["model_comparison"]:
            lines.append(
                f"{row['model']} | {row['mean_macro_f1']:.4f} | {row['mean_accuracy']:.4f} | "
                f"{row['mean_ece_before']:.4f} | {row['mean_ece_after']:.4f} | "
                f"{row['mean_inference_ms_per_image']:.3f} | {row['model_size_bytes']} | "
                f"{row['calibration_fit_peak_memory_bytes']}"
            )
        lines.append("")
        lines.append("PER-DATASET EVALUATION")
        lines.append(
            "model | dataset | n | acc | macro_f1 | ece_before | ece_after | nll_after | temp | abstain | coverage | sel_acc"
        )
        for row in report["evaluations"]:
            abst = row["abstention"]
            lines.append(
                f"{row['model']} | {row['dataset']} | {row['samples']} | {row['metrics']['accuracy']:.4f} | "
                f"{row['metrics']['macro_f1']:.4f} | {row['calibration_before']['ece']:.4f} | "
                f"{row['calibration_after']['ece']:.4f} | {row['calibration_after']['nll']:.4f} | "
                f"{row['temperature']:.3f} | {abst['abstention_rate']:.3f} | {abst['coverage']:.3f} | "
                f"{_fmt(abst['selective_accuracy'])}"
            )
        lines.append("")
        lines.append("PER-CLASS METRICS")
        lines.append("model | dataset | class | support | precision | recall | f1")
        for row in report["evaluations"]:
            for item in row["metrics"]["per_class"]:
                lines.append(
                    f"{row['model']} | {row['dataset']} | {item['label']} | {item['support']} | "
                    f"{item['precision']:.4f} | {item['recall']:.4f} | {item['f1']:.4f}"
                )
        _text_page(pdf, "Model comparison and metrics", lines)

        lines = ["CONFUSION MATRICES (rows: true; columns: predicted)"]
        for row in report["evaluations"]:
            lines.append("")
            lines.append(f"{row['model']} on {row['dataset']}")
            lines.append("labels: " + ", ".join(row["confusion_matrix_labels"]))
            for label, values in zip(row["confusion_matrix_labels"], row["confusion_matrix"]):
                lines.append(f"{label}: " + " ".join(f"{v:4d}" for v in values))
        lines.append("")
        lines.append("METHODOLOGY")
        lines.extend("- " + item for item in report["methodology"])
        _text_page(pdf, "Confusion matrices and methodology", lines)

        # Charts page
        fig, axes = plt.subplots(2, 1, figsize=(8.27, 11.69))
        labels = [f"{r['model']}\n{r['dataset']}" for r in report["evaluations"]]
        f1_values = [r["metrics"]["macro_f1"] for r in report["evaluations"]]
        axes[0].bar(range(len(labels)), f1_values, color="#438651")
        axes[0].set_ylim(0, 1)
        axes[0].set_ylabel("Macro-F1")
        axes[0].set_title("Macro-F1 by model and evaluation dataset")
        axes[0].set_xticks(range(len(labels)), labels, fontsize=7, rotation=20, ha="right")
        axes[0].grid(axis="y", alpha=0.25)
        x = range(len(report["evaluations"]))
        before = [r["calibration_before"]["ece"] for r in report["evaluations"]]
        after = [r["calibration_after"]["ece"] for r in report["evaluations"]]
        width = 0.38
        axes[1].bar([i - width / 2 for i in x], before, width=width, label="Before", color="#b4791c")
        axes[1].bar([i + width / 2 for i in x], after, width=width, label="After", color="#326a3f")
        axes[1].set_ylabel("ECE (lower is better)")
        axes[1].set_title("Calibration error before and after temperature scaling")
        axes[1].set_xticks(list(x), labels, fontsize=7, rotation=20, ha="right")
        axes[1].legend()
        axes[1].grid(axis="y", alpha=0.25)
        fig.tight_layout()
        pdf.savefig(fig)
        plt.close(fig)

        explanation = report.get("explanation_example", {})
        overlay_path = target.parent / explanation.get("overlay_path", "explanation_overlay.png")
        fig = plt.figure(figsize=(8.27, 11.69))
        fig.text(0.07, 0.95, "Explanation example — model attribution", fontsize=15, fontweight="bold", va="top", family="serif")
        fig.text(
            0.07,
            0.90,
            f"{explanation.get('method', 'n/a')} | model={explanation.get('model', 'n/a')} | "
            f"target={explanation.get('target_class', 'n/a')}",
            fontsize=9,
            va="top",
            family="monospace",
        )
        if overlay_path.is_file():
            image = plt.imread(overlay_path)
            ax = fig.add_axes([0.12, 0.43, 0.76, 0.40])
            ax.imshow(image)
            ax.axis("off")
        fig.text(
            0.07,
            0.37,
            textwrap.fill(explanation.get("attribution_note", ""), width=96),
            fontsize=9,
            va="top",
            family="monospace",
        )
        y = 0.31
        fig.text(0.07, y, "Top attributed regions:", fontsize=10, fontweight="bold", va="top")
        y -= 0.025
        for region in explanation.get("top_regions", []):
            fig.text(
                0.09,
                y,
                f"{region['region']}: drop={region['probability_drop']:.4f}, share={region['share']:.3f}",
                fontsize=9,
                family="monospace",
                va="top",
            )
            y -= 0.022
        y -= 0.02
        fig.text(0.07, y, "Limitations:", fontsize=10, fontweight="bold", va="top")
        y -= 0.025
        for item in report["limitations"]:
            for line in textwrap.wrap("- " + item, width=104):
                if y < 0.05:
                    break
                fig.text(0.07, y, line, fontsize=8, family="monospace", va="top")
                y -= 0.018
        pdf.savefig(fig)
        plt.close(fig)

        # Reproducibility page
        repro = report["reproducibility"]
        lines = [
            "REPRODUCIBILITY",
            f"Command: {repro['command']}",
            f"Seed: {repro['seed']}",
            f"Config SHA-256: {repro['config_sha256']}",
            f"Feature version: {repro['feature_version']}",
            f"Git commit: {repro.get('git', {}).get('commit')}",
            f"Git dirty: {repro.get('git', {}).get('dirty')}",
            f"Versions: {', '.join(f'{k} {v}' for k, v in repro.get('versions', {}).items())}",
            f"Note: {repro['note']}",
            "",
            "LIMITATIONS",
        ]
        lines.extend("- " + item for item in report["limitations"])
        _text_page(pdf, "Reproducibility and limitations", lines)

    return target
