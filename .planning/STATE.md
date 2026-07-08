---
gsd_state_version: 1.0
milestone: v1.0
milestone_name: milestone
status: verifying
stopped_at: Completed 02-04-PLAN.md
last_updated: "2026-07-08T10:48:46.583Z"
last_activity: 2026-07-08
progress:
  total_phases: 6
  completed_phases: 2
  total_plans: 7
  completed_plans: 7
  percent: 0
---

# Project State

## Project Reference

See: .planning/PROJECT.md (updated 2026-07-03)

**Core value:** Establish — analytically first, quantitatively second — when agreement between cyclical-adjustment methods corroborates the truth versus when they agree because they share a bias, and whether that contamination is large enough on real data to reorder the productivity-slowdown ranking.
**Current focus:** Phase 02 — theory-algebra-note-executable-equations

## Current Position

Phase: 02 (theory-algebra-note-executable-equations) — EXECUTING
Plan: 4 of 4
Status: Phase complete — ready for verification
Last activity: 2026-07-08

Progress: [░░░░░░░░░░] 0%

## Performance Metrics

**Velocity:**

- Total plans completed: 0
- Average duration: - min
- Total execution time: 0 hours

**By Phase:**

| Phase | Plans | Total | Avg/Plan |
|-------|-------|-------|----------|
| - | - | - | - |

**Recent Trend:**

- Last 5 plans: -
- Trend: -

*Updated after each plan completion*
| Phase 01 P01 | 3 | 2 tasks | 24 files |
| Phase 01 P02 | 5 | 3 tasks | 10 files |
| Phase 01 P03 | 55 | 4 tasks | 16 files |
| Phase 02 P01 | 285 min | 3 tasks | 8 files |
| Phase 02 P02 | 27 min | 3 tasks | 5 files |
| Phase 02 P03 | 3min | 2 tasks | 3 files |
| Phase 02 P04 | 14min | 3 tasks | 6 files |

## Accumulated Context

### Decisions

Decisions are logged in PROJECT.md Key Decisions table.
Recent decisions affecting current work:

- Roadmap: 6 phases derived directly from requirement categories, respecting two hard gates (algebra-before-simulation; Deliverable-0-before-grid). Full grid explicitly excluded from v1 roadmap.
- Roadmap: Phase 3 (real-data gates 0a/0b) has no code dependency on Phase 4/5 (DGP/estimators/harness) and may run in parallel once Phase 2 (theory) clears.
- [Phase 01]: Pinned Python 3.13 (>=3.12,<3.14) and pandas>=2.2,<3.0 (resolved 2.3.3); uv application-mode project with hash-verified uv.lock keeps the stack off the unvalidated pandas 3.0 line
- [Phase 01]: REPRO spine locked: single get_rng(name) via blake2b + reorder-safe SeedSequence([name_hash, master_seed]); frozen YAML Config; per-run provenance sidecar; python -m repro.entry. Enforced by a source-tree choke-point test.
- [Phase 01]: DATA: NLD staged from the CQST-bundled Dec-2021 EU KLEMS .dta (NL is in the bundle); all six EU KLEMS countries share one vintage — no drift
- [Phase 01]: DATA: added pyreadstat (bundle .dta are Stata v110, unreadable by pandas.read_stata); OECD PDB via current DSD_PDB@DF_PDB v2.0 flow (legacy DF_PDB_ISIC4_I4 archived)
- [Phase 02]: dCU convention resolved: dCU_t = beta_CU*C_u,t + nu_t (design-doc simulation approximation) so the Phase-4 identity test is exact; CQST eq. 18 cited as motivation
- [Phase 02]: Lemma-1 sign corrected: the design doc's own definitions imply measured_MFP = dZ + U + HALL - CONTAMINATION (minus); CONTAMINATION definition and (L1.6) closed form kept verbatim, boxed remark documents the fix
- [Phase 02]: First-order cancellation flagged for Plan 02-02: HALL_t - CONTAM_t = [mu_bar/(1+mu_bar)]*B_t + O(gamma^2) - the IV-plim lemma must state which adjusted residual it analyses
- [Phase 02]: Lemma 2 analyses the profit-level-adjusted residual y = dZ + U - CONTAM; Phase-4/5 pipeline MUST include the profit-level (Hall-wedge) step or the harness null test breaks
- [Phase 02]: rho exclusion channel is identically zero under i.i.d. dZ with the lag-1 instrument; phi_dz AR(1) generalisation added (default 0) so the D-07 term is rho*phi_dz*sigma_dz^2/(1-phi_dz^2)/D
- [Phase 02]: E_tornqvist scope gate NOT triggered on the algebra: mean/cumulated contamination survives Tornqvist (F >= 0.6, difference-loaded bracket); cyclical signature damped by (1-phi)/2; trigger requires near-pure level-loaded bracket - observable in Phase-3 data
- [Phase 02]: HARN-05 contract pinned: assert the MEAN contamination ratio at interior kappa=0.5; at the kappa=0 corner both means vanish and the margin-projection ratio (1-phi_mu)/2 is the measurable object
- [Phase 02]: Lemma 4 (SSM pseudo-true bias) generalises the design doc's schematic H=[1,1,0] to H=[1,lambda_U,-lambda_U], reconstructing U_t's difference-loading on C_u,t exactly via the AR(2) companion lag; proves E[B^SSM]=E[B^IV] exactly via a unit-DC-gain filter identity
- [Phase 02]: SSM null-limit test corrected: only the MEAN bias nulls exactly at gamma=kappa=rho=delta=0 (unit-DC-gain identity); cyclical bias retains a small, structurally-inevitable trend-vs-cycle leakage residual, paralleling Lemma 2's own finding for the IV estimator
- [Phase 02]: Region proposition's sign_product is defined on the mean bias (identical between IV/SSM per Lemma 4a); it never returns -1 for this model class -- collusion in the mean/cumulation object is structural, not parametric (Proposition 1a).
- [Phase 02]: dominance_ratio composes iv_bias/ssm_pseudo_true_bias/iv_asymptotic_variance on the mean object; reduces to 1+AVar_IV/(T*mean_bias^2) -- IV cannot show MSE-dominance on this partial (SSM-variance-deferred) metric (Proposition 1c, D-04).

### Pending Todos

None yet.

### Blockers/Concerns

- Data sourcing (Phase 1) has genuine access uncertainty: EU KLEMS is split across conflated products/vintages, OECD MFP database underwent a 2025 GDP→GVA revamp, and CQST's actual replication package is on Zenodo (record 14011869), not the stale wordpress URL in the design doc. Resolve vintage/DOI before Phase 1 completes.
- Phase 3's Spearman-rho gate (rho > 0.3, sig. 5%) is vulnerable to HP-filter endpoint bias on ~28 annual observations — sensitivity grid is a success criterion, not optional polish.
- `statsmodels.tsa.UnobservedComponents` cannot express correlated trend-cycle innovations (source-verified); v1's Phase 5 SSM estimator must stay orthogonal-only — the correlated-UC `MLEModel` subclass is explicitly v2.

## Session Continuity

Last session: 2026-07-08T10:48:46.579Z
Stopped at: Completed 02-04-PLAN.md
Resume file: None
