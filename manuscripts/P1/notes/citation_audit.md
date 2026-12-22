# Citation audit for Paper P1

Summary line: Citations: 44 total, 40 from seed bib, 4 TODO placeholders (9.1% of citation occurrences); 11 unique citation keys, of which 8 are seed-bib keys and 3 are TODO placeholder keys (27.3% of unique keys).

## Method

- Extracted every `\cite{...}` key from `manuscripts/P1/sections/*.tex`, `manuscripts/P1/tables/*.tex`, and `manuscripts/P1/main.tex`.
- Checked every key against `manuscripts/P1/references.bib` or the prefix `TODO_`.
- Counted citation occurrences and distinct keys. Both the occurrence share (9.1%) and the distinct-key share (27.3%) are at or below the 30% threshold.

## Seed bibliography citations used

All eight curated seed entries are cited:

- `fao2017future`
- `ferentinos2018deep`
- `hughes2015open`
- `kamilaris2018deep`
- `liakos2018machine`
- `liu2021plant`
- `mohanty2016using`
- `too2019comparative`

No other bibliography entries were added to `references.bib`.

## TODO placeholders

| Placeholder key | Section where it appears | What kind of source is needed | Suggested search terms |
|---|---|---|---|
| `TODO_multimodal_crop_health_fusion` | Section 2.2 (Multimodal crop-health monitoring); cited once | A peer-reviewed study on multimodal or multi-source fusion for crop disease and pest risk assessment, preferably post-2020, with explicit handling of heterogeneous inputs or missing modalities | `multimodal fusion crop disease risk`, `multi-source fusion plant disease weather`, `missing modality fusion agriculture` |
| `TODO_expert_escalation_agriculture` | Section 2.3 (Human-in-the-loop and expert-validation systems); cited once | A peer-reviewed reference on human-in-the-loop or expert-escalation workflows in agricultural decision support, including review workload or escalation criteria | `human-in-the-loop crop disease diagnosis`, `expert escalation agricultural decision support`, `expert review workflow plant health` |
| `TODO_geospatial_surveillance_agriculture` | Section 2.5 (Geospatial surveillance and federated aggregation); Section 7; cited twice | A peer-reviewed source on geospatial surveillance, hotspot aggregation, or privacy-preserving/federated decision aggregation for crop-health or agricultural decision support | `geospatial surveillance crop disease`, `hotspot aggregation plant disease`, `federated learning agriculture privacy`, `privacy-preserving agricultural data aggregation` |

## Notes

- The placeholder keys are visibly rendered in the compiled PDF as undefined citation markers (`[?]`) and are listed in `notes/placeholder_register.md`.
- No author, year, title, journal, DOI, or arXiv number was invented for any placeholder.
- When the authors supply verified references, replace the `\cite{TODO_...}` keys with real keys, add the entries to `references.bib`, rerun the citation audit, and update this file and the placeholder register.
