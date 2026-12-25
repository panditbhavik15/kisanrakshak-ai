"""CLI: python -m kisanrakshak.evaluate --config configs/evaluation.yaml"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .datasets import DatasetError
from .features import InvalidImageError
from .pipeline import ConfigError, run_evaluation


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m kisanrakshak.evaluate",
        description="Run reproducible crop-disease model evaluation and generate reports.",
    )
    parser.add_argument(
        "--config",
        default="configs/evaluation.yaml",
        help="Path to the YAML evaluation config (default: configs/evaluation.yaml).",
    )
    parser.add_argument(
        "--out",
        default=None,
        help="Override the output directory from the config.",
    )
    parser.add_argument(
        "--no-public",
        action="store_true",
        help="Do not copy static report files into public/research/.",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Print only errors and the final output path.",
    )
    parser.add_argument("--version", action="version", version=f"kisanrakshak-research {__version__}")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        report = run_evaluation(args.config, out_dir=args.out, write_public=not args.no_public)
    except (ConfigError, DatasetError) as exc:
        print(f"Evaluation error: {exc}", file=sys.stderr)
        return 2
    except InvalidImageError as exc:
        print(f"Image validation error: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:  # keep CLI failure clear and non-zero
        print(f"Unexpected evaluation failure: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1

    out_dir = Path(args.out) if args.out else None
    if out_dir is None:
        from .pipeline import _resolve, load_config

        out_dir = Path(load_config(args.config)["output_path"])
    if not args.quiet:
        print("")
        print(f"Run: {report['run_label']}")
        print(
            f"Images: {report['summary']['training_images']} train/calibration, "
            f"{report['summary']['evaluation_images']} evaluation"
        )
        for row in report["evaluations"]:
            metrics = row["metrics"]
            print(
                f"  {row['model']} on {row['dataset']}: acc={metrics['accuracy']:.3f} "
                f"macro_f1={metrics['macro_f1']:.3f} ece_after={row['calibration_after']['ece']:.3f} "
                f"abstain={row['abstention']['abstention_rate']:.3f}"
            )
        print(f"Reports and artifacts: {out_dir}")
    else:
        print(str(out_dir))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
