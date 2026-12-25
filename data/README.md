# Public leaf-image sample

This folder contains a small, real subset of two public datasets. It exists so the evaluation CLI and tests can run offline. It is **not** a benchmark and must not be used for broad performance claims.

## Sources (pinned commits)

| Folder | Source | Upstream commit | License / attribution |
|---|---|---|---|
| `plantvillage_tomato/` | [spMohanty/PlantVillage-Dataset](https://github.com/spMohanty/PlantVillage-Dataset) `raw/color` | `7f7ecc7e1eaca78107e3affe7cb5abd9427e139a` | Open-access dataset from Mohanty, Hughes & Salathé (2016), *Frontiers in Plant Science*. Check upstream terms before reuse. |
| `plantdoc_tomato/` | [pratikkayal/PlantDoc-Dataset](https://github.com/pratikkayal/PlantDoc-Dataset) `test` | `5467f6012d78d1c446145d5f582da6096f852ae8` | CC BY 4.0. Singh et al. (2020), *PlantDoc: A Dataset for Visual Plant Disease Detection*, CoDS-COMAD. |

PlantVillage is a controlled-background (lab-like) dataset. PlantDoc images come from field/web sources and have a different visual domain. The cross-dataset check uses PlantVillage for training and both PlantVillage test and PlantDoc test for evaluation.

## Subset contents

- PlantVillage train: 30 images per class, 5 classes (`early_blight`, `late_blight`, `septoria_leaf_spot`, `bacterial_spot`, `healthy`).
- PlantVillage test: 12 images per class, same 5 classes.
- PlantDoc test: 9 `early_blight` and 8 `late_blight` images. The other three classes are intentionally missing, so the pipeline reports missing classes and does not score them on PlantDoc.

Class folders use canonical names. File names are shortened SHA-1 prefixes for portability. Running `scripts/fetch_public_samples.py` writes `sample_manifest.json` with upstream names and SHA-256 hashes when the download completes.

## Known limitations

- The subset is very small.
- The PlantVillage split is deterministic by filename, not leaf-group verified. Near-duplicate leaves may exist across splits.
- PlantDoc has only two classes and 17 images in this subset.
- Results from this sample only verify that the pipeline computes metrics from real files. They do not support scientific or field-performance claims.
