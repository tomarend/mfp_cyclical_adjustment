# data/ — provenance and reproducibility model (D-03)

**Reproducibility model:** `data/manifest.yaml` + the fetch/prep scripts in
`data/fetch/` and `data/prep/` re-fetch and re-derive everything from source. The
**derived tidy panels** (`data/derived/*.parquet`) and **`data/manifest.yaml`**
are the committed, versioned analysis inputs. **`data/raw/` is gitignored**
(licensing + size) — it is regenerable from the manifest + scripts and never
committed.

## Seven-country set (D-11)

DEU, ESP, FRA, ITA, NLD, GBR (EU KLEMS) + USA (BEA-BLS). This supersedes the
design-doc "CQST five".

## What is staged

| Panel | File | Source |
|-------|------|--------|
| EU KLEMS inputs (gross-output capital cost share, profit share, input growth) | `derived/klems_panel.parquet` | CQST-bundled EU KLEMS Dec-2021 `.dta` (Zenodo 14011869) — includes NL |
| USA inputs, harmonised to the EU schema | `derived/us_panel.parquet` | BEA-BLS ILPA (NAICS) |
| Adjusted / measured TFP growth | `derived/measured_mfp.parquet` | EUROPROD-UA v1.1 (adjusted) + OECD PDB + KLEMS Solow residual |

## Adjusted-TFP sourcing

Utilization-**adjusted** TFP comes from **EUROPROD-UA v1.1** (Banco de España,
CQST 2025 JEEA successor, DOI 10.1093/jeea/jvaf003) for the five EU countries
(DEU/ESP/FRA/ITA/NLD) — this resolves the former AT_RISK blocker (the CQST Zenodo
`Derived Data/` ships empty). For **GBR/USA** there is no published utilization
adjustment, so the **OECD PDB** measured MFP + a self-built **KLEMS Solow
residual** serve as the fallback (a residual `AT_RISK` note on the
`gbr_usa_adjusted_tfp` manifest entry).

## Regenerating raw data

```bash
uv run python -m data.fetch.cqst_zenodo      # EU KLEMS .dta bundle (Zenodo)
uv run python -m data.fetch.bea_bls_ilpa     # USA ILPA workbooks (BEA)
uv run python -m data.fetch.europrod_ua      # EUROPROD-UA v1.1 adjusted TFP
uv run python -m data.fetch.oecd_pdb         # OECD PDB measured MFP (sdmx1)

uv run python -m data.prep.klems_panel       # -> derived/klems_panel.parquet
uv run python -m data.prep.us_panel          # -> derived/us_panel.parquet
uv run python -m data.prep.measured_mfp      # -> derived/measured_mfp.parquet
```

Each fetch is idempotent and prints checksums/sizes recorded in
`data/manifest.yaml`. The D-06 completeness gate is enforced by
`tests/test_manifest_complete.py` (zero required entries BLOCKED or unresolved).
