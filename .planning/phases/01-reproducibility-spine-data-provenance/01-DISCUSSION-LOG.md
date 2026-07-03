# Phase 1: Reproducibility Spine + Data Provenance - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-07-03
**Phase:** 01-reproducibility-spine-data-provenance
**Areas discussed:** Data acquisition & git policy, Vintage/DOI pinning + access fallback, Seed & RNG architecture, Config & run-provenance format

---

## Area selection

| Option | Description | Selected |
|--------|-------------|----------|
| Data acquisition & git policy | sdmx1 vs manual; commit vs gitignore raw | ✓ |
| Vintage/DOI pinning + access fallback | which EU KLEMS/OECD vintage; blocked-source handling | ✓ |
| Seed & RNG architecture | string-keyed vs positional; RNG contract | ✓ |
| Config & run-provenance format | YAML/JSON, dataclass/pydantic; sidecar contents | ✓ |

**User's choice:** All four areas.

---

## Data acquisition

| Option | Description | Selected |
|--------|-------------|----------|
| Manual export + fetch script for the rest | Manual for awkward sources, script only OECD SDMX | |
| Full sdmx1 programmatic pipeline | Scripted OECD/Eurostat/Zenodo; only EU KLEMS manual | ✓ |
| Fully manual, document-only | Everything by hand + SOURCING.md runbook | |

**User's choice:** Full sdmx1 programmatic pipeline (EU KLEMS Excel remains manual by necessity — no API).

## Git policy

| Option | Description | Selected |
|--------|-------------|----------|
| Gitignore raw, commit manifest + derived | raw/ ignored (licensing/size); manifest+scripts+derived committed | ✓ |
| Commit everything including raw | vendor all source files | |
| Gitignore all data, commit only manifest | no data in git at all | |

**User's choice:** Gitignore raw; commit manifest + fetch scripts + derived panels.
**Notes:** Reproducibility = manifest + scripts re-fetch raw; derived panels are the committed analysis inputs.

---

## Vintage/DOI pinning (EU KLEMS)

| Option | Description | Selected |
|--------|-------------|----------|
| Pin latest release now, record fully | commit to a specific release matching CQST Table A.1, record in manifest | ✓ |
| Stage two vintages, decide in Phase 3 | pull CQST's + latest, defer choice | |
| I'll specify the exact release | user names the release | |

**User's choice:** Pin the latest release now, matching CQST's sector set, fully recorded.
**Notes:** Resolves the STATE.md EU KLEMS-vintage blocker before any series feeds a deliverable.

## Access fallback

| Option | Description | Selected |
|--------|-------------|----------|
| Manifest entry as gate; stub + flag | required series get entries; unreachable → status: BLOCKED + reason; phase done only at zero unresolved | ✓ |
| Hard-block Phase 1 until all fetched | not done until every series physically staged | |
| Best-effort, note gaps in runbook | stage what's reachable, list gaps, proceed | |

**User's choice:** Manifest-entry-as-gate with BLOCKED flagging.

---

## Seed keying

| Option | Description | Selected |
|--------|-------------|----------|
| String-keyed via spawn_key | stable string names hashed to spawn_key; reorder-safe | ✓ |
| Positional spawn registry | ordered spawn(n) by index | |
| Hybrid: positional top, string within | fixed top domains positional, string within | |

**User's choice:** String-keyed via spawn_key.

## RNG contract

| Option | Description | Selected |
|--------|-------------|----------|
| Central factory: get_rng(name) | one rng module, logs name→seed, single choke point | ✓ |
| Pass Generator explicitly everywhere | thread Generators through signatures | |

**User's choice:** Central get_rng(name) factory logging every resolved seed.

---

## Config format

| Option | Description | Selected |
|--------|-------------|----------|
| YAML + typed dataclass loader | config.yaml → frozen dataclass; inline comments | ✓ |
| YAML + pydantic model | same YAML, pydantic range validation | |
| JSON + dataclass | JSON, stdlib parse, no comments | |

**User's choice:** YAML + frozen typed dataclass. (pydantic validation deferred.)

## Run provenance sidecar

| Option | Description | Selected |
|--------|-------------|----------|
| Full: seed + versions + git + config hash | JSON sidecar per output with all four | ✓ |
| Minimal: seed + versions + git hash | drops config-content hash | |
| Stdout log only | print block, no persisted file | |

**User's choice:** Full per-run JSON sidecar (resolved seeds + package versions + git hash/dirty + config hash).

---

## Claude's Discretion

- Package internals beyond the design-doc layout; `data/` tree structure; rng/provenance utility location.
- Manifest file format and exact fields beyond source/vintage/DOI/download-date.
- Entry-point exposure (`uv run` console script vs `python -m`).
- Derived-panel on-disk format (parquet preferred).

## Deferred Ideas

- pydantic config range-validation — not v1-required.
- All estimation/simulation/analysis work — Phases 2–6.
