"""Download a small, real subset of PlantVillage and PlantDoc for demo evaluation.

Sources are pinned to upstream commit SHAs. Run from the repository root:

    python scripts/fetch_public_samples.py

The subset is intentionally small. It is for reproducible pipeline verification,
not for benchmark claims. See data/README.md for provenance and licenses.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

PLANTVILLAGE = {
    "repo": "spMohanty/PlantVillage-Dataset",
    "ref": "7f7ecc7e1eaca78107e3affe7cb5abd9427e139a",
    "base": "raw/color",
    "classes": {
        "Tomato___Early_blight": "early_blight",
        "Tomato___Late_blight": "late_blight",
        "Tomato___Septoria_leaf_spot": "septoria_leaf_spot",
        "Tomato___Bacterial_spot": "bacterial_spot",
        "Tomato___healthy": "healthy",
    },
    "train_per_class": 30,
    "test_per_class": 12,
}

PLANTDOC = {
    "repo": "pratikkayal/PlantDoc-Dataset",
    "ref": "5467f6012d78d1c446145d5f582da6096f852ae8",
    "base": "test",
    # PlantDoc test images downloaded for the two classes used in the demo OOD check.
    "classes": {
        "Tomato Early blight leaf": "early_blight",
        "Tomato leaf late blight": "late_blight",
    },
    "train_per_class": 0,
    "test_per_class": 999,
}

IGNORE_SUFFIXES = (".md", ".txt", ".json", ".yaml", ".yml")


def api_list(repo: str, ref: str, path: str) -> list[dict]:
    url = f"https://api.github.com/repos/{repo}/contents/{urllib.parse.quote(path)}?ref={ref}"
    request = urllib.request.Request(url, headers={"User-Agent": "kisanrakshak-research"})
    with urllib.request.urlopen(request, timeout=60) as response:
        data = json.load(response)
    if not isinstance(data, list):
        raise RuntimeError(f"Unexpected API response for {path}: {data}")
    return [item for item in data if item.get("type") == "file"]


def download(url: str, target: Path) -> int | None:
    if target.exists() and target.stat().st_size > 0:
        return target.stat().st_size
    request = urllib.request.Request(url, headers={"User-Agent": "kisanrakshak-research"})
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            payload = response.read()
    except (urllib.error.HTTPError, urllib.error.URLError) as exc:
        print(f"skip {url}: {exc}", flush=True)
        return None
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(payload)
    return len(payload)


def fetch_dataset(spec: dict, out_root: Path, seed: int) -> dict:
    repo, ref = spec["repo"], spec["ref"]
    counts = {"downloads": 0, "bytes": 0, "files": [], "skipped": []}
    for upstream_name, canonical in spec["classes"].items():
        folder = f"{spec['base']}/{upstream_name}"
        items = [x for x in api_list(repo, ref, folder) if not x["name"].lower().endswith(IGNORE_SUFFIXES)]
        items.sort(key=lambda x: x["name"])
        random.Random(seed).shuffle(items)

        train_n = spec["train_per_class"]
        test_n = spec["test_per_class"]
        if train_n + test_n > len(items):
            test_n = max(0, len(items) - train_n)
        splits = {"train": items[:train_n], "test": items[train_n : train_n + test_n]}
        for split, chosen in splits.items():
            for item in chosen:
                # Keep a short deterministic filename to avoid shell/path issues.
                digest = hashlib.sha1(item["name"].encode("utf-8")).hexdigest()[:12]
                suffix = Path(item["name"]).suffix.lower()
                target = out_root / split / canonical / f"{digest}{suffix}"
                size = download(item["download_url"], target)
                if size is None:
                    counts["skipped"].append(item["name"])
                    continue
                counts["downloads"] += 1
                counts["bytes"] += size
                counts["files"].append(
                    {
                        "path": target.relative_to(out_root).as_posix(),
                        "upstream_name": item["name"],
                        "sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
                        "bytes": size,
                    }
                )
        print(f"{canonical}: train={len(splits['train'])} test={len(splits['test'])}", flush=True)
    return counts


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default="data", help="Output directory (default: data)")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    out = Path(args.out)
    data = {
        "plantvillage_tomato": fetch_dataset(PLANTVILLAGE, out / "plantvillage_tomato", args.seed),
        "plantdoc_tomato": fetch_dataset(PLANTDOC, out / "plantdoc_tomato", args.seed),
    }
    manifest = out / "sample_manifest.json"
    manifest.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    total = sum(x["bytes"] for x in data.values())
    print(f"Downloaded {sum(x['downloads'] for x in data.values())} files, {total / 1024:.1f} KiB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
