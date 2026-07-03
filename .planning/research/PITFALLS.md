# Pitfalls Research

**Domain:** Structural-DGP design-audit of cyclical MFP-adjustment estimators (IV vs. state-space), benchmarked against CQST (2024, JEEA), using real EU KLEMS / OECD / DLEU panel data
**Researched:** 2026-07-03
**Confidence:** MEDIUM-HIGH (methodological cluster verified against the project's own Constitution/design doc, which encodes hard-won discipline from the applied-macro/growth-accounting literature; data-sourcing cluster verified against current official sources — EU KLEMS release pages, OECD productivity-database documentation, the CQST replication package location, and DLEU's data construction — as of July 2026)

## Critical Pitfalls

### Pitfall 1: Tuned simulation with no prior analytic result

**What goes wrong:**
The team builds the Monte Carlo grid (or even just the DGP + estimator code) first, runs it, observes a bias pattern, and only afterward writes an "explanation." The explanation is reverse-engineered to match whatever the code produced — parameters get nudged until the simulation shows the intended story. This is exactly the failure mode the project's own Constitution names ("a simulation that finds bias without a prior analytic result is tuned code and is rejected by referees").

**Why it happens:**
Simulation is fast to iterate on; algebra is slow and requires committing to a specific stripped-down model before seeing any numbers. Under time pressure it's tempting to "just run it and see," especially because the full DGP has enough moving parts (two correlated factors, markup, utilisation, instrument) that an analytic result feels intimidating. There is also a subtle self-deception risk: once a plausible-looking bias shows up in a plot, it retroactively feels "predicted."

**How to avoid:**
Freeze the two-factor stripped-down model and derive `bias_IV`, `bias_SSM` as closed-form (or at worst asymptotic) expressions in `(kappa, gamma, delta, rho, capital intensity)` *before* writing a single line of `dgp/` or `estimators/` code. Commit the algebra note (`theory/algebra_note.md`) to version control with a timestamp/commit hash *before* the first Monte Carlo run exists in the repo history. The MC's only job is to confirm the closed-form prediction numerically in 2-3 seeded cells — if the MC and the algebra disagree, the algebra (or its transcription into code) is wrong, not the other way around.

**Warning signs:**
- Git history shows `dgp/` or `estimators/` commits predating `theory/algebra_note.md`.
- The algebra note is written or substantially revised *after* looking at simulation output.
- Parameter values in the harness tests (Constitution table) were chosen by trial-and-error to make a test pass, rather than derived from the proposition's stated regions.
- No closed-form bias expression exists anywhere in the repo — only simulated bias distributions.

**Phase to address:**
Deliverable 0c (algebra note + tiny MC) — this is the phase whose entire purpose is to prevent this pitfall. The harness rig (Phase: Harness) should refuse to run if `theory/algebra_note.md` does not exist or does not contain closed-form expressions referenced by the harness test docstrings.

---

### Pitfall 2: Single common cyclical factor lets a free coefficient absorb the margin (collinearity artefact)

**What goes wrong:**
If utilisation and the margin are driven by one common shock (or `kappa` is fixed at ~1 without ever varying it), a freely-estimated utilisation coefficient in the IV regression can absorb *all* of the margin-driven variation and still "recover" planted technology almost exactly. This looks like a clean, validating result ("look, the free-coefficient IV works!") but it is a collinearity artefact, not evidence that the estimator handles margin cyclicality correctly — it only handles the case where margin and utilisation are indistinguishable. The Constitution names this explicitly as Case (i) and flags it as a HARD requirement to test with a *variable* kappa, not just kappa=1.

**Why it happens:**
A single-factor DGP is simpler to build and debug, and it happens to produce a "success" result for the free-coefficient IV that looks reassuring — so there's a temptation to stop there and declare victory, especially if the harness test suite is thin. The bug is invisible unless you deliberately sweep kappa away from 1 and watch the free-coefficient result degrade.

**How to avoid:**
Implement the two correlated-but-distinct AR(1) factors (`C_u`, `C_mu`) with `corr(e_u, e_mu) = kappa` as a first-class DGP parameter from the start, never as an afterthought bolted onto a single-factor DGP. Run the Collinear Absorption harness test (kappa=0.99) *and* the Convention Bias harness test (kappa=0.0) side by side every time — a real result must show the free-coefficient IV degrading as kappa falls, not staying perfect. Never report a margin result without stating the kappa value(s) used.

**Warning signs:**
- The DGP code has one latent factor, or a "correlation" parameter that is only ever set to 1.0 or 0.99 in practice.
- Free-coefficient IV shows near-zero bias across *all* tested kappa values (should degrade as kappa decreases away from 1).
- No plot or table exists showing bias as a function of kappa swept over its full [0,1] range.

**Phase to address:**
Minimal structural DGP construction (v1, pre-harness) — the two-factor structure must be built in from the first DGP commit. Verified by the Harness rig's Collinear Absorption test (test 2) and Convention Bias test (test 3), which must both pass and show materially different bias patterns.

---

### Pitfall 3: Treating rho or delta as estimable rather than swept sensitivity ranges

**What goes wrong:**
Someone writes code that "estimates rho from the panel" (e.g., regressing the instrument residual on a proxy for `dZ_t`, or backing delta out of a first-stage regression) and reports a point estimate with a standard error, treating it as a genuine parameter estimate. This is not identified: `rho` (instrument-technology correlation) and `delta` (instrument-margin exposure) are both defined in terms of latent, unobserved objects (`dZ_t`, `C_mu,t`) that the researcher never observes. Any "estimate" is either circular (uses a proxy that is itself contaminated) or silently imposes an untested identifying assumption.

**Why it happens:**
Reviewers and readers like point estimates with standard errors far more than sensitivity ranges — there is social/publication pressure to "just estimate it." It's also easy to write code that *technically runs* a regression producing a rho-like coefficient without noticing that the regressor is a constructed proxy for an unobserved object, which quietly imports the very bias being studied.

**How to avoid:**
Never let `rho` or `delta` appear as the dependent parameter of any regression in the codebase — they exist only as sweep grid axes in `config/`. Any function or script that outputs a distribution over `rho`/`delta`, a standard error for `rho`/`delta`, or a phrase like "estimated rho" should be treated as a bug and rejected in review. Document explicitly in every results table/figure caption that rho and delta were swept over the stated calibration range (Constitution 6), not estimated.

**Warning signs:**
- Any occurrence of the string "estimated rho" or "estimated delta" in code comments, output, or the paper draft.
- A function whose return value or docstring implies a point estimate (rather than a sweep grid value) for rho or delta.
- A regression in `estimators/` or `theory/` that takes an observed series and produces something called `rho_hat` or `delta_hat`.

**Phase to address:**
Config/calibration setup (Deliverable 0c and the harness rig) — `config/` should define rho and delta only as sweep arrays, never as free parameters in any estimator's parameter vector. Verified by a grep-based check in the harness rig (or code review checklist) for "estimated rho/delta" language before every report.

---

### Pitfall 4: Contamination modeled as an additive noise term instead of derived structurally from the BGP-vs-true cost-share gap

**What goes wrong:**
The DGP or the analysis code adds a noise term (e.g., `measured_MFP = true_MFP + additive_shock`) to represent "contamination," rather than *constructing* `measured_MFP` from generated observables via the BGP-share convention and letting the contamination emerge as `sum_j (alpha_j_bar - alpha_j_t) * dX_j_t`. An additive shock is a strictly weaker and importantly different object: it is exogenous white noise (uncorrelated with the input-growth structure), whereas the real contamination term is *multiplicative in input growth* and correlated with the cycle through `alpha_j_t`'s dependence on `C_mu,t`. A model with additive contamination cannot produce the sign/ranking predictions the project needs (contamination scales with capital intensity and margin-cyclicality *exposure*, an additive shock does not).

**Why it happens:**
Additive noise is the default mental model for "measurement error" in most applied econometrics, and it's far easier to code (`+ np.random.normal(...)`) than deriving cost shares from a full cost-minimization problem under a time-varying markup. Under schedule pressure, "just add noise with the right variance to match the observed magnitude" looks like a shortcut that gets the same headline number.

**How to avoid:**
The DGP must generate `Y_t, K_t, H_t, N_t, M_t`, factor prices, and `mu_t` as structural objects; cost shares `alpha_j_t` must be *computed* from those factor prices/quantities under the time-varying markup, never assigned directly. `measured_MFP_t` must be *constructed* in the "researcher" code path exactly as CQST's eq. 21 (BGP-share Solow residual applied to structurally generated data), so contamination is a derived quantity, not an injected one. Add a unit test that verifies `contamination_t` computed this way matches `sum_j (alpha_bar_j - alpha_j_t) * dX_j_t` to numerical precision — if someone accidentally reduces the DGP to additive noise, this identity test breaks immediately.

**Warning signs:**
- Any line of code that adds a `np.random.normal(...)` or similar term directly to `measured_MFP` or `dZ_t` labeled as "contamination."
- Cost shares (`alpha_j_t`) appear as an input parameter to the DGP rather than an output computed from factor prices and quantities.
- The contamination term's magnitude does not scale with `dX_j_t` (input growth) — i.e., it doesn't vanish when input growth is zero.

**Phase to address:**
Minimal structural DGP construction (v1) — the production/cost-minimization block must be built before any estimator or contamination logic. Verified in Deliverable 0c's algebra note (the contamination formula must be derived, not assumed) and by a dedicated identity unit test in the harness rig.

---

### Pitfall 5: Per-cell MLE / fragile per-cell levels carrying the headline result

**What goes wrong:**
The state-space (UC/Kalman) estimator is fit separately per country-sector cell using MLE on ~28 annual observations, and the resulting per-cell corrected TFP *levels* (or per-cell trend/cycle decompositions) are reported as the paper's headline finding ("Germany's manufacturing TFP was actually X% higher after adjustment"). With ~28 obs and a 4+ parameter bivariate UC model (trend variance, cycle AR(2) coefficients, cycle variance, loading, possibly correlated innovations), per-cell MLE is numerically fragile: multimodal likelihoods, boundary solutions (cycle variance to zero, unit-root trend), and wide, often non-normal confidence sets are the norm, not the exception. A single per-cell estimate can flip sign or magnitude with a one-year change in the sample window.

**Why it happens:**
Per-cell numbers are intuitive and make for a compelling story ("look how much X-country's productivity slowdown shrinks once we adjust"), so there's a natural pull toward reporting them as the headline even when the project's own Constitution explicitly forbids exactly this ("per-cell state-space estimates are too fragile ... to carry a headline; macro results come from the proposition's sign/ranking/exposure regions"). Reviewers of a first draft may also ask "so what does this look like for Germany," creating pressure to produce and foreground a fragile point estimate. `statsmodels.tsa.UnobservedComponents` also treats trend and cycle innovations as independent by default (no built-in correlated-innovation support), pushing users toward a mis-specified benchmark model whose per-cell MLE output looks falsely precise.

**How to avoid:**
Design `E_macro` from the start to consume region/exposure/sign classifications from the analytic proposition plus the Deliverable 0b calibration — never raw per-cell corrected levels — as `ranking_exposure.py` is scoped to do. If per-cell UC estimates are computed at all (e.g., for the tiny MC's 2-3 confirmation cells), clearly label them as illustrative/diagnostic, report confidence bands or bootstrap the sampling uncertainty, and never let them appear in a "results table" without an explicit fragility caveat. Use pooled or calibrated hyperparameters for any SSM component that touches the real panel (Constitution: "pooled or calibrated hyperparameters, NOT per-cell MLE").

**Warning signs:**
- A table or figure reports country-sector-specific corrected TFP *levels* without confidence intervals or a "region" qualifier.
- SSM optimizer convergence warnings (boundary solutions, singular Hessian) are silently ignored rather than logged and inspected per cell.
- The paper draft's headline claim cites a specific cell's corrected number rather than a sign/ranking/exposure statement.

**Phase to address:**
Deliverable 0c's tiny MC (only 2-3 illustrative cells, clearly diagnostic) and the later `E_macro`/`ranking_exposure.py` design (v2, but scoped now) — must be architected from Deliverable 0 onward to never promote per-cell levels to headline status. Verified by a review checklist item: "does any reported number depend on a single cell's MLE fit?"

---

### Pitfall 6: Validating against smoothness or output-gap correlation instead of planted truth

**What goes wrong:**
An estimator is judged "better" because its output series looks smoother, tracks the business cycle more sensibly, or correlates well with an external output-gap measure — none of which is ground truth. This is a classic trap in the utilization-adjusted TFP literature generally (smoother-looking adjusted series are aesthetically appealing and easy to sell), but it is circular here: the whole point of the project is that an estimator can look smooth/sensible precisely *because* it has absorbed a spurious margin signal (Pitfall 2) or is contaminated in a way that happens to correlate with the cycle. A method that "agrees with the business cycle" might be agreeing for the wrong (biased) reason. The Constitution's Out-of-Scope list explicitly bans this: "Any validation checking smoothness or output-gap correlation — planted truth is the only ground truth."

**Why it happens:**
On real data there is no ground truth, so smoothness/correlation-with-known-cycle-facts is the natural fallback validation habit from applied macro (it's how CQST and much of the literature motivate their own adjusted series descriptively). It's tempting to reuse those same descriptive checks here as if they were validation, especially in Deliverable 0a/0b where only real data is used and no planted truth exists yet.

**How to avoid:**
Reserve any "is the estimator good" claim exclusively for the planted-truth Monte Carlo (Deliverable 0c and later E_taxonomy/E_sign/E_map). On real data (0a/0b), smoothness or cycle-correlation can be reported as *descriptive context* (e.g., "the CQST-adjusted series is smoother than raw Solow, as expected") but must never be used as a criterion for judging which estimator "wins" or is "more correct." Add an explicit sentence to every real-data section separating descriptive observation from validation claims.

**Warning signs:**
- A sentence anywhere in the paper draft or notebook of the form "estimator X is better because its series is smoother" or "correlates better with the output gap."
- Deliverable 0a/0b sections make claims about estimator *accuracy* rather than about *overlap/magnitude* (their actual, narrower purpose).

**Phase to address:**
Deliverable 0a/0b (real-data phases) — scope their write-ups explicitly to overlap/magnitude claims only, no accuracy claims. Enforced by the STOP-and-report gate: the written finding after Deliverable 0 must not contain any accuracy language not backed by planted-truth recovery.

---

### Pitfall 7: Mis-stating the estimand case (i/ii/iii)

**What goes wrong:**
A margin-related result is reported as "biased" or "IV recovers technology" without specifying which of the three named cases applies: (i) collinear/absorbed (kappa→1), (ii) convention bias (kappa<1, delta=0), or (iii) exclusion failure (delta≠0). Collapsing these into a single undifferentiated "the estimator is biased/unbiased" statement erases the entire point of the taxonomy — a reader (or the researchers themselves, months later) cannot tell whether a "biased" result reflects the instrument having a genuine exclusion-restriction problem (iii, a real threat to CQST's identification strategy) or the fixed-share convention leaving margin cyclicality in the residual despite a valid instrument (ii, a measurement-convention critique, much milder in tone). The Constitution explicitly forbids reporting (ii) or (iii) as "valid exclusion yet biased" without naming which.

**Why it happens:**
The three-case distinction is subtle and easy to blur once a bias number is in hand — "the estimator is biased by X" is a much shorter sentence than "in Case (ii), with kappa=0 and delta=0, the convention bias equals X." Time pressure while writing results tables encourages the shorter, ambiguous phrasing.

**How to avoid:**
Enforce a fixed reporting template everywhere a margin-related bias number appears: `[estimator] bias under Case ([i/ii/iii]): kappa=[value], delta=[value] → [bias]`. Build this into the results-table generation code (not just prose) so every automated table output carries the case label as a column, making it impossible to produce a table without it. Add this to the harness test docstrings too (each of tests 2-4 explicitly names which case it tests).

**Warning signs:**
- Any results table lacking a "case" column when reporting margin-related bias.
- Prose in the paper draft containing "biased" or "valid exclusion" without an adjacent case label.
- The word "biased" appears in a figure caption without kappa/delta values stated nearby.

**Phase to address:**
Harness rig (tests 2-4 map directly to cases i/ii/iii) and the later `region_map.py` design — the lookup table's schema should have "case" as a mandatory field from the first version. Verified by reviewing every table/figure caption against the fixed template before any report is finalized.

---

### Pitfall 8: EU KLEMS release/version mismatches and sector concordance breaks

**What goes wrong:**
"EU KLEMS" is not one stable dataset — there are multiple, non-interchangeable releases from different institutions with different vintages, sector coverage, and classification systems: the original Groningen/GGDC releases (pre-2019, NACE Rev.1.1), the 2019/2021 "EU KLEMS & INTANProd" releases, the 2023 "EUKLEMS & INTANProd" release now hosted by LUISS (`euklems-intanprod-llee.luiss.it`), and a *separately branded* "wiiw Growth and Productivity Database" (hosted at `euklems.eu`, produced by the Vienna Institute for International Economic Studies) which is a related-but-distinct product with different country/sector coverage. Mixing series across these releases silently breaks comparability: revisions to national accounts, NACE reclassification (Rev.1.1 → Rev.2 → Rev.2.1, the latter mandatory from 2025), and changed sector aggregation rules mean growth rates computed by splicing two vintages together do not represent a consistent series, even though the sector labels look identical.

**Why it happens:**
Google searches for "EU KLEMS" surface multiple domains and PDFs with overlapping branding, and it is easy to download whichever file comes up first without checking the release year/vintage against what CQST itself used (CQST's own vintage, stated in their paper/replication package, may itself predate the 2023 release). NACE code labels "look the same" across revisions even when sector boundaries have shifted, so a silent concordance break can pass a superficial sanity check.

**How to avoid:**
Before downloading anything, identify and record: (a) exactly which EU KLEMS release/vintage CQST used in their published paper (check their replication package's data appendix/README), (b) the release's NACE version, and (c) whether it is the LUISS-hosted "EUKLEMS & INTANProd" line or the wiiw "Growth and Productivity Database" — use the same institution/vintage as CQST wherever possible for the sectors in the CQST five (DEU, ESP, FRA, ITA, GBR). Where the exact CQST vintage is unavailable, pin down one explicit release and document it in the config/README; never mix sectors from two releases within a single cell/year. Build an explicit sector-concordance table (KLEMS industry code → CQST Table A.1 industry) as a versioned artifact, checked against CQST's own Table A.1, rather than assuming code-to-label correspondence.

**Warning signs:**
- Discontinuities/jumps in a sector's input-growth series at a year boundary that coincides with a release-vintage or classification-revision date, not an economic event.
- Sector labels that match CQST Table A.1 by name but produce implausibly different capital cost shares than CQST's own Table 2.
- Two different KLEMS files downloaded from two different domains without a recorded rationale for which one is authoritative.

**Phase to address:**
Real-data sourcing/staging (pre-Deliverable-0 phase). Verified during Deliverable 0a/0b by cross-checking computed capital cost shares and sector labels against CQST's published Table 2/Table A.1 before computing overlap or magnitude statistics.

---

### Pitfall 9: OECD MFP database access and vintage/definition mismatch

**What goes wrong:**
The OECD Multi-Factor Productivity database has been undergoing active restructuring (a "revamp of the OECD Productivity Database," documented in a June 2025 OECD technical report) that changes the underlying output concept — the newer database vintage measures labour productivity using gross value added (GVA) rather than the GDP-based measure used in older vintages. Pulling MFP series from the current live OECD database/API without checking which vintage/definition is in effect, and comparing them directly to EU KLEMS Solow residuals or to CQST's own (earlier-vintage) figures, risks comparing series built on different output concepts and revision histories — inflating or deflating the apparent post-2008 deceleration for reasons that are purely definitional, not economic.

**Why it happens:**
The OECD MFP database is accessed live via a stats portal/API that gets silently updated; there is no obvious "version pin" in the UI the way there is for a downloadable release file, so it is easy to assume "the OECD number" is a single stable object across the whole project timeline, especially across a multi-week research effort that might span a database update.

**How to avoid:**
Download a dated, archived snapshot of whatever OECD MFP series is used (record the download date, DOI `doi.org/10.1787/data-00686-en` or successor DOI, and API/database version if exposed) rather than re-querying live at each stage. Explicitly check whether the pulled vintage is GDP-based or GVA-based and use whichever concept CQST's benchmark series and EU KLEMS both use consistently — if they differ, document the mismatch rather than silently ignoring it. Treat EU KLEMS Solow residuals as the primary "raw" comparison series (since it is directly comparable to CQST's own methodology) and use OECD MFP as a secondary cross-check, not the primary input to Deliverable 0a/0b.

**Warning signs:**
- Deceleration or exposure numbers change meaningfully between two pulls of "the same" OECD series taken weeks apart.
- Country-sector coverage in the OECD MFP pull does not match the CQST five / KLEMS market-economy sector set without an explicit re-mapping step.
- No recorded download date, DOI, or vintage tag anywhere in the data-staging code for the OECD series.

**Phase to address:**
Real-data sourcing/staging (pre-Deliverable-0). Verified by the 0a overlap check's data-provenance section explicitly stating source, vintage, and download date for every series used, and by using EU KLEMS Solow residuals as the primary raw-MFP comparator (per the design doc's own preference ordering).

---

### Pitfall 10: Locating CQST's actual published adjusted series (stale/wrong URL)

**What goes wrong:**
The design doc names `tomgschmitz.wordpress.com` as the location of CQST's published adjusted series. As of the current research, the actual, citable replication package for "Revisiting Productivity Dynamics in Europe: A New Measure of Utilization-Adjusted TFP Growth" (Comin, Quintana, Schmitz & Trigari, JEEA 2024/2025) is hosted on Zenodo (record 14011869, deposited 30 October 2024, CC-BY 4.0), not the personal-website URL. A researcher who trusts the design doc literally and only checks the wordpress URL may conclude the adjusted series is unavailable, waste time trying to scrape a personal blog, or worse, pull an outdated/informal version of the series that doesn't match the final published JEEA numbers.

**Why it happens:**
Personal academic websites are a natural home for working-paper-era supplementary material and are commonly cited informally, but by the time a paper is JEEA-published, the canonical replication package typically migrates to a permanent archive (journal-mandated, in this case likely Zenodo via the JEEA/Oxford data policy). Design docs and project specs written from memory/training data can easily encode a stale reference from an earlier (NBER working paper / CEPR DP) stage of the same paper's life-cycle.

**How to avoid:**
Treat the wordpress URL as a lead, not a confirmed source. Verify current location via: (1) the published JEEA article's data-availability statement, (2) the paper's own reference to a replication package DOI, (3) Zenodo/OpenICPSR/journal-hosted archives as the first place to check for a 2024-published JEEA paper. Cross-check that Tom Schmitz's personal site is not simply a mirror/pointer to the same Zenodo package before assuming they're two different sources. Record the exact package version/DOI used, since replication packages can be updated after initial deposit.

**Warning signs:**
- 404s, stale content, or "moved" notices at the design-doc-specified URL.
- Data pulled from a personal-website version disagrees with numbers quoted in the published JEEA tables.
- No DOI or version number recorded for whichever CQST series file ends up in the repo.

**Phase to address:**
Real-data sourcing/staging (pre-Deliverable-0) — this is a concrete, immediate action item: locate and pin the Zenodo record (or successor) rather than the wordpress URL, before Deliverable 0a begins. Verified by recording the DOI/record ID in the data-provenance log.

---

### Pitfall 11: Aggregating DLEU (2020) firm-level markups to KLEMS sectors

**What goes wrong:**
De Loecker, Eeckhout & Unger (2020, QJE) construct markups from firm-level financial-statement data (Compustat for the U.S.; Worldscope/Orbis-type data for their international extension), covering primarily *publicly listed* firms. This is a fundamentally different sampling frame from EU KLEMS sector aggregates, which aim to cover the *whole* market economy (listed and unlisted firms, all size classes). Naively aggregating DLEU firm-level markups to KLEMS industry codes (via a SIC/NAICS-to-NACE concordance, sales- or employment-weighted) systematically overweights large, listed, often multinational firms and can badly misrepresent the margin cyclicality of KLEMS sectors dominated by unlisted SMEs (e.g., much of construction, many services). The margin-cyclicality input to Deliverable 0a/0b is exactly the quantity this bias would corrupt.

**Why it happens:**
DLEU markups are the most prominent, readily available firm-markup dataset in the literature, and their replication package is well-documented, making it the path of least resistance — but "available" is not the same as "representative of the KLEMS sector's true margin dynamics." The industry-classification concordance step (SIC/NAICS ↔ NACE) is also a well-known source of silent error independent of the coverage issue.

**How to avoid:**
Treat DLEU-derived margin cyclicality as a secondary/robustness cross-check, not the primary source — the design doc itself lists it as "if available," with the primary approach being sector-level profit share (`1 - TC/PY`) constructed directly from EU KLEMS, correlated with the HP-filtered output gap. When DLEU is used, explicitly flag the listed-firm-coverage caveat in any figure/table that uses it, weight by an economically meaningful measure (value-added or sales share) consistent with how KLEMS sector shares are defined, and sanity-check DLEU-implied sector margin cyclicality against the EU KLEMS profit-share-based measure for the same sector — large divergences are a signal of coverage bias, not necessarily of a real difference in markup cyclicality.

**Warning signs:**
- DLEU-implied margin cyclicality for a KLEMS sector diverges sharply in sign or magnitude from the KLEMS-profit-share-based measure for the same sector.
- No documented SIC/NAICS-to-NACE concordance step, or a concordance applied at too coarse a level (e.g., 1-digit) to match KLEMS's ~25-industry breakdown.
- A KLEMS sector with a large share of unlisted-firm activity (construction, many personal/business services) is assigned a DLEU-derived margin cyclicality despite having very few matched listed firms.

**Phase to address:**
Deliverable 0a (overlap check) — DLEU margin cyclicality is explicitly optional/supplementary there; use the KLEMS profit-share measure as primary and treat DLEU purely as robustness, documented with the coverage caveat.

---

### Pitfall 12: HP-filter endpoint bias on ~28 annual observations

**What goes wrong:**
The HP filter is used (per the design doc) to extract the cyclical component of the profit share / output gap for Deliverable 0a/0b, on a panel with only ~28 annual observations per cell (1995-2022). The HP filter is well documented to be unreliable near the endpoints of any series because it relies on a two-sided smoothing window that isn't available near the sample boundary — the filtered "cycle" near the start and (especially) the end of the sample collapses toward the raw data, understating true cyclical deviation exactly in the years (2008-2012, the post-GFC window this project cares most about) that sit closest to the middle-to-late part of a 28-year sample but are still close enough to the endpoints, and *2020-2022* (COVID + aftermath) sit directly at the endpoint where the bias is worst. With annual data and a short sample, Baxter-King's classic recommendation to trim 3 observations from each end removes over 20% of an already-short 28-year sample — a real and painful tradeoff, not a free fix.

**Why it happens:**
The HP filter is the default, almost reflexive choice for extracting a "cycle" in applied macro, and its endpoint problems are well known in principle but easy to underweight in practice, especially when the window of interest (2008-2012) feels "safely in the middle" of the sample — it is not, given how few observations follow it (2013-2022, only 10 years, itself none too many for reliable two-sided smoothing at 2012).

**How to avoid:**
Do not treat the HP-filtered cycle for 2008-2012 (and especially the most recent years, 2020-2022) as reliable without: (a) checking sensitivity to smoothing parameter lambda (standard 6.25 or 100 for annual data — both are conventions, report both), (b) checking sensitivity to sample-end truncation (re-run with the sample truncated at, e.g., 2019 vs. extended to 2022, and see if the 2008-2012 cyclical estimates move), and (c) considering a one-sided/real-time HP filter or an alternative endpoint-robust method (e.g., the Hamilton (2018) regression filter, or simply extending the sample past 2022 if additional recent KLEMS vintage data exists) as a robustness check, not necessarily the headline method. Given the "sensitivity ranges, not point estimates" discipline already required for `rho`/`delta`, apply the same discipline to the HP-filter lambda and end-treatment: report Deliverable 0a/0b results across a small grid of filter choices, not a single lambda.

**Warning signs:**
- The 2008-2012 or 2020-2022 cyclical-component estimates change materially when the sample is extended or truncated by a couple of years.
- Only one HP-filter lambda is used with no sensitivity check reported.
- The Spearman correlation (0a's pass/fail criterion) flips sign or crosses the 0.3/5% threshold depending on filter choice — this would silently determine whether the whole project proceeds past the gate.

**Phase to address:**
Deliverable 0a (overlap check) and 0b (magnitude estimate) — both directly consume the HP-filtered cycle. The STOP-and-report gate should explicitly require a filter-sensitivity robustness check before the pass/fail criterion (Spearman rho > 0.3, sig. at 5%) is treated as decisive.

---

### Pitfall 13: Capital cost-share construction errors

**What goes wrong:**
Capital cost share (needed both for capital-intensity exposure in 0a and as `alpha_K_bar` in 0b/0c) is deceptively easy to get wrong because EU KLEMS provides several related-but-different capital measures (capital *stock* by asset type, capital *services*/rental flows, nominal vs. real, and the compensation-of-capital residual implied by the income side of the accounts) and the "correct" cost share for a Solow-residual/CQST-style computation is the *rental-price-weighted, asset-composition-aware* capital compensation share of total cost — not simply "capital stock / total assets" or a naive gross-operating-surplus/value-added ratio, which conflates profits (margin) with the return to capital and double-counts the very markup-cyclicality effect the project is trying to isolate.

**Why it happens:**
Multiple plausible-looking "capital share" columns exist in KLEMS extensions (capital compensation, capital services growth, various asset-type stock series), and using gross-operating-surplus/value-added as a quick proxy for capital's cost share is common in reduced-form macro work — but it silently bakes in the profit/margin component (since GOS = capital income + pure profit under imperfect competition), which is exactly the quantity `mu_t` in this project's framework, and using it as `alpha_K_bar` would conflate the object being tested for contamination with the input used to test for it.

**How to avoid:**
Follow CQST's own construction exactly (their eq. 21 / Table 2 methodology): compute capital compensation as the rental-price-weighted sum across asset types under an assumed required rate of return net of the margin, not the raw GOS residual. Cross-check every constructed cell's capital cost share against CQST's own published Table 2 elasticities for the CQST five countries/sectors — any material divergence signals a construction error, not a genuine data difference, since Deliverable 0b explicitly instructs using "CQST Table 2 elasticities as alpha_j_bar" as the primary source rather than re-deriving them independently. Where independent construction from EU KLEMS is unavoidable (e.g., extending beyond CQST's country/sector set later), document the exact rental-price/depreciation/required-return assumptions used, since these are themselves a source of estimate variation across studies.

**Warning signs:**
- A cell's independently-constructed capital cost share differs from CQST's own Table 2 value for the same country-sector by more than a small rounding-level tolerance.
- Capital cost share is computed as gross operating surplus / value added without separating out the margin/profit component.
- The capital share series exhibits implausible high-frequency volatility (a sign that a flow/stock mismatch or a nominal/real mismatch has been introduced).

**Phase to address:**
Deliverable 0b (magnitude estimate), where the design doc already specifies using CQST Table 2 elasticities directly as the primary `alpha_j_bar` source specifically to avoid this reconstruction risk — verified by a direct numeric cross-check against Table 2 before the contamination-term computation proceeds.

---

## Technical Debt Patterns

| Shortcut | Immediate Benefit | Long-term Cost | When Acceptable |
|----------|-------------------|-----------------|------------------|
| Reusing a single-factor DGP "for now" and adding the second factor later | Faster first working simulation | Bakes in Pitfall 2 into every downstream harness test and estimator; expensive to retrofit once estimator code assumes one factor | Never — the two-factor structure is a HARD constitutional requirement from day one |
| Hardcoding one EU KLEMS release/vintage without a documented concordance table | Faster data staging | Silent Pitfall 8 breaks reproducibility and cross-checks against CQST Table 2 | Acceptable only for a throwaway exploratory pull, never for anything feeding Deliverable 0a/0b numbers that get reported |
| Using GOS/VA as a capital-share proxy instead of CQST's rental-price construction | Much faster to compute from raw KLEMS | Conflates margin with capital return (Pitfall 13), undermining the whole contamination decomposition | Never for headline numbers; only as a labeled sanity-check comparison |
| Skipping the HP-filter sensitivity grid and using only lambda=100 | Saves a few hours of robustness runs | The 0a pass/fail gate criterion could be an artifact of filter choice (Pitfall 12), and this would only be discovered after the STOP gate has already been (wrongly) cleared or failed | Acceptable only in a first-pass draft explicitly marked "pre-robustness," never at the STOP-and-report gate itself |
| Reporting per-cell SSM point estimates "just to have a number to show" in an early internal draft | Gives collaborators something concrete to react to | Risks the fragile number leaking into the paper draft's headline framing (Pitfall 5) once it exists in a slide deck | Acceptable only with an explicit, hard-to-miss "ILLUSTRATIVE, NOT A RESULT" label, and only pre-Deliverable-0c |

## Integration Gotchas

| Integration | Common Mistake | Correct Approach |
|-------------|-----------------|-------------------|
| EU KLEMS (LUISS 2023 release vs. wiiw `euklems.eu` vs. older Groningen releases) | Downloading whichever "EU KLEMS" file appears first in search results without checking institution/vintage | Identify CQST's own vintage first (from their replication package/paper appendix), pin one release, record it in a data-provenance log, verify NACE version |
| OECD MFP database (`doi.org/10.1787/data-00686-en` and successor "revamped" database) | Re-querying the live OECD portal at different points in the project and treating results as the same series | Download and archive a dated snapshot once; record DOI, vintage, and GDP-vs-GVA output concept explicitly |
| CQST published adjusted series | Trusting the design doc's `tomgschmitz.wordpress.com` reference literally and stopping if it 404s or looks stale | Check the JEEA article's data-availability statement first; use the Zenodo replication package (record 14011869 as of this research) as the authoritative, versioned source |
| DLEU (2020) firm-level markups | Aggregating listed-firm Compustat/Worldscope markups to KLEMS sectors via a coarse SIC/NAICS-to-NACE concordance and treating the result as representative of full-sector margin cyclicality | Use as secondary robustness only; cross-check against KLEMS-profit-share-based margin cyclicality; flag listed-firm coverage bias explicitly |
| `statsmodels.tsa.UnobservedComponents` | Assuming it supports correlated trend/cycle innovations out of the box for the correlated-UC robustness check | Confirmed (July 2026): default innovations are independent across components; budget a hand-rolled Kalman filter for the correlated-UC variant, as the design doc already flags — decide this during planning, not mid-implementation |

## Performance Traps

| Trap | Symptoms | Prevention | When It Breaks |
|------|----------|------------|-----------------|
| Per-cell MLE optimization run naively without convergence diagnostics across ~100+ country-sector cells | Silent convergence failures (boundary solutions, flat likelihoods) buried in a loop, producing plausible-looking but meaningless numbers | Log optimizer convergence flags, starting-value sensitivity, and Hessian condition number per cell; never treat a converged-but-flagged result as usable | Becomes visible only when someone finally inspects individual cell fits — often too late if a headline table was already built on top |
| Re-running the full HP-filter/contamination sweep (multiple gamma values × multiple filter lambdas × all cells) without caching intermediate KLEMS/OECD pulls | Long, repeated re-computation slows iteration and invites accidental use of stale vs. fresh data pulls mid-analysis | Cache staged/cleaned real-data panels as versioned intermediate artifacts (e.g., parquet with a data-provenance hash), separate from the sweep computation itself | Becomes painful once Deliverable 0b's gamma sweep is combined with filter-sensitivity checks (Pitfall 12), multiplying the run count |
| Symbolic algebra (SymPy) for the closed-form bias expressions attempted directly on the full multi-parameter model instead of the agreed stripped-down two-factor model | Symbolic solver hangs or produces unreadable, uninterpretable expressions | Keep the algebra note's closed-form derivation strictly to the stripped-down diagnostic model (Constitution point 2: "smallest world in which the two estimators can give different wrong answers"); use SymPy only to double-check hand algebra, not to derive the full model | Becomes a real time sink if attempted on the full DGP with all cross-terms |

## Security Mistakes

Not a conventional software-security domain, but the equivalent "domain-specific risk" issues for a data-driven empirical-economics project:

| Mistake | Risk | Prevention |
|---------|------|------------|
| Redistributing raw EU KLEMS, OECD, or DLEU microdata files in the project's public repo without checking each source's license/terms of use | License violation; possible takedown request; reproducibility package rejected by a journal's data policy review | Store only derived/aggregated intermediate outputs plus a documented, scripted download procedure for raw inputs; check each source's terms of use (EU KLEMS/LUISS, OECD, Zenodo CC-BY, DLEU Compustat-derived) before committing any raw file |
| Citing/using the CQST Zenodo package's data without attribution matching its CC-BY 4.0 license terms | Attribution/citation error in the eventual paper draft | Record the exact citation format required by the Zenodo record and the JEEA paper's own citation guidance |
| Using Compustat-derived DLEU output beyond what DLEU's own replication license/terms permit for redistribution | Possible violation of Compustat's underlying data-vendor terms if raw firm-level figures are redistributed rather than the published aggregates | Use only DLEU's published aggregated/derived series, never attempt to reconstruct or redistribute firm-level Compustat records |

## UX Pitfalls

Reframed for a research-artefact "audience" (readers of the paper draft, referees, and future users of the analysis package) rather than software end-users:

| Pitfall | Reader/User Impact | Better Approach |
|---------|---------------------|-------------------|
| Reporting a bias/ranking number without stating the swept parameter values it was computed at (rho, delta, gamma, kappa) | Reader cannot tell whether the number is a robust regional statement or a single fragile draw | Every reported number carries its full parameter context in the same table row or caption, never in a footnote alone |
| Presenting Deliverable 0a/0b results before the STOP-and-report gate has actually been passed, as if the grid work is already validated | Reader/collaborator believes the full research program is de-risked when only the gate check has run | Clearly timestamp and label the STOP-and-report finding as the gating artefact; do not present grid-stage figures alongside it in the same document without the gate's pass/fail status stated first |
| Burying the "this is a sensitivity sweep, not an estimate" caveat in methods-section prose far from the actual sweep results table | Casual readers (and future collaborators skimming the repo) misread rho/delta ranges as confidence intervals around a point estimate | Put the sweep-not-estimate caveat directly in the table/figure caption itself, not only in a methods paragraph |

## "Looks Done But Isn't" Checklist

- [ ] **Two-factor DGP:** Often "done" with a single factor renamed to look like two — verify `corr(e_u, e_mu)` is a genuine swept parameter that changes estimator bias in the harness tests, not a cosmetic label.
- [ ] **Algebra note:** Often "done" as a qualitative description of expected regions rather than actual closed-form bias expressions — verify the tiny MC numerically matches specific closed-form formulas, not just a directional story.
- [ ] **Data provenance:** Pulling EU KLEMS/OECD/CQST/DLEU data often "done" without recording exact release/vintage/DOI/download-date — verify every real-data file in the repo has a documented source-and-vintage entry before it feeds Deliverable 0a/0b.
- [ ] **Contamination term:** Often "done" via an additive noise injection that produces a plausible-looking magnitude — verify it is literally computed as `sum_j (alpha_bar_j - alpha_j_t) * dX_j_t` from structurally generated cost shares, with a passing identity unit test.
- [ ] **HP-filter robustness:** Often "done" with a single lambda and no endpoint check — verify a sensitivity grid (lambda choice, sample-end truncation) has been run and the 0a pass/fail conclusion is stable across it.
- [ ] **Case labeling:** Often "done" with bias numbers reported without the (i)/(ii)/(iii) case column — verify every margin-bias table/figure names its case explicitly.
- [ ] **Harness rig:** Often "done" as a set of scripts that were run once manually — verify it actually gates every experiment batch automatically (STOP on failure), per the Constitution's reproducibility requirement.

## Recovery Strategies

| Pitfall | Recovery Cost | Recovery Steps |
|---------|-----------------|------------------|
| Single-factor DGP discovered after estimator code is built (Pitfall 2) | MEDIUM | Add the second factor and kappa parameter to the DGP; re-run all harness tests from scratch (they should have been failing/uninformative before); no estimator code changes usually needed since estimators consume observables, not factors directly |
| Additive contamination discovered late (Pitfall 4) | HIGH | Rebuild the cost-share/production block of the DGP from a proper cost-minimization derivation; re-derive the algebra note against the corrected DGP; re-run the tiny MC — this touches the core of the project and should be caught at Deliverable 0c, not later |
| Wrong EU KLEMS vintage discovered after Deliverable 0a/0b numbers are computed (Pitfall 8) | MEDIUM | Re-pull the correct vintage, re-run the concordance mapping, and re-compute 0a/0b from the corrected panel; the analysis code itself typically does not need to change, only the input data and provenance log |
| CQST data pulled from a stale wordpress mirror instead of the Zenodo package (Pitfall 10) | LOW | Re-pull from the Zenodo record, diff against the previously used series, and re-run any Deliverable 0 step that used the CQST series as a comparator |
| Per-cell SSM point estimate already leaked into a draft/slide as a headline (Pitfall 5) | MEDIUM | Excise the specific-cell claim, replace with the region/exposure/sign statement from the proposition, and add a methods note explaining why per-cell levels are not reported as results |
| HP-filter endpoint sensitivity discovered after the STOP gate was already "passed" (Pitfall 12) | MEDIUM-HIGH | Re-run the 0a Spearman correlation and 0b magnitude sweep across the filter-sensitivity grid; if the gate's pass/fail flips under any reasonable filter choice, the STOP-and-report finding must be revised and re-issued before any grid work proceeds |

## Pitfall-to-Phase Mapping

| Pitfall | Prevention Phase | Verification |
|---------|-------------------|----------------|
| 1. Tuned simulation, no prior analytic result | Deliverable 0c (algebra note before MC) | Git history shows algebra note commit predates first MC run; harness rig refuses to run without a referenced closed-form expression |
| 2. Single common factor / collinearity artefact | Minimal structural DGP (pre-harness) | Harness tests 2 & 3 (collinear absorption, convention bias) both pass and show materially different bias-vs-kappa patterns |
| 3. rho/delta treated as estimable | Config/calibration setup (Deliverable 0c) | Grep-based check for "estimated rho/delta" language in code/output/report; config defines them only as sweep arrays |
| 4. Additive contamination vs. structural derivation | Minimal structural DGP (pre-harness) | Identity unit test: computed contamination equals `sum_j (alpha_bar_j - alpha_j_t) * dX_j_t` to numerical precision |
| 5. Per-cell MLE fragile levels as headline | Deliverable 0c tiny MC + later E_macro design | Review checklist: no reported number depends on a single cell's MLE fit without explicit fragility caveat |
| 6. Smoothness/output-gap validation instead of planted truth | Deliverable 0a/0b write-up | STOP-and-report finding contains no accuracy claim not backed by planted-truth recovery |
| 7. Mis-stated estimand case | Harness rig (tests 2-4) + region_map.py schema | Every margin-bias table/figure has a mandatory case column/label |
| 8. EU KLEMS release/version mismatch | Real-data sourcing/staging (pre-Deliverable-0) | Constructed capital cost shares/sector labels cross-checked against CQST Table 2/Table A.1 before 0a/0b computation |
| 9. OECD MFP access/vintage mismatch | Real-data sourcing/staging (pre-Deliverable-0) | Data-provenance log records source, vintage/DOI, download date, GDP-vs-GVA concept for every OECD series used |
| 10. CQST series location (stale URL) | Real-data sourcing/staging (pre-Deliverable-0) | Zenodo DOI/record ID recorded in provenance log; series cross-checked against published JEEA tables |
| 11. DLEU aggregation to KLEMS sectors | Deliverable 0a (overlap check, margin cyclicality) | DLEU-derived cyclicality compared against KLEMS-profit-share measure per sector; large divergence flagged, not silently used |
| 12. HP-filter endpoint bias on ~28 obs | Deliverable 0a/0b | Filter-sensitivity grid (lambda, sample-end truncation) run; STOP-gate pass/fail checked for stability across it |
| 13. Capital cost-share construction | Deliverable 0b (magnitude estimate) | Independently constructed capital shares cross-checked numerically against CQST Table 2 elasticities |

## Sources

- Project's own Constitution and Requirements documents (`.planning/PROJECT.md`, `mfp_cyclicality_design_doc.md`) — the primary source for the methodological cluster; these already encode named failure modes (tuned simulation, collinearity artefact, per-cell fragility, smoothness validation, estimand-case ambiguity) as hard constraints, which this research cross-checks and elaborates with mechanism, warning signs, and phase mapping.
- [EUKLEMS & INTANProd Release 2023 (LUISS)](https://euklems-intanprod-llee.luiss.it/) — current authoritative EU KLEMS hosting institution as of this research.
- [wiiw KLEMS release 2022 / Growth and Productivity Database](https://euklems.eu/) — distinct, commonly conflated product from a different institution (Vienna Institute, wiiw).
- [EU KLEMS Updates — Groningen Growth and Development Centre](https://www.rug.nl/ggdc/blog/eu-klems-updates?lang=en) — history of release/institution changes.
- [NACE Rev. 2.1 classification is now official — Eurostat](https://ec.europa.eu/eurostat/web/products-eurostat-news/w/wdn-20230210-1) — confirms NACE Rev.2.1 (Commission Delegated Regulation (EU) 2023/137), effective 2025, as the latest classification revision relevant to concordance work.
- [Replication package for "Revisiting Productivity Dynamics in Europe" — Zenodo record 14011869](https://zenodo.org/records/14011869) — the actual current location of CQST's replication package (deposited 30 Oct 2024, CC-BY 4.0), correcting the design doc's `tomgschmitz.wordpress.com` reference.
- [Revisiting Productivity Dynamics in Europe — JEEA (Oxford Academic)](https://academic.oup.com/jeea/article-abstract/23/4/1598/7958961) — published version confirming journal/venue and pagination.
- [The Revamp of the OECD Productivity Database — Technical Report, June 2025](https://www.oecd.org/content/dam/oecd/en/publications/reports/2025/06/the-revamp-of-the-oecd-productivity-database_3e568598/f07c55d4-en.pdf) — confirms the GDP-to-GVA output-concept change and general restructuring of the OECD productivity database relevant to vintage-mismatch risk.
- [The Rise of Market Power and the Macroeconomic Implications — De Loecker, Eeckhout & Unger (2020), QJE](https://academic.oup.com/qje/article/135/2/561/5714769) and its [Harvard Dataverse replication data](https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/5GH8XO) — confirms firm-level, primarily Compustat/listed-firm data construction underlying the coverage-bias concern for KLEMS-sector aggregation.
- [Bond Economics: Why You Should Never Use The Hodrick-Prescott Filter](http://www.bondeconomics.com/2015/04/why-you-should-never-use-hodrick.html) and general HP-filter literature (Baxter-King trimming recommendation, endpoint-bias discussion) — supports the HP-filter endpoint-bias pitfall on short annual samples.
- [statsmodels UnobservedComponents documentation](https://www.statsmodels.org/stable/generated/statsmodels.tsa.statespace.structural.UnobservedComponents.html) — confirms independent (uncorrelated) trend/cycle innovations as the default/only built-in structure, supporting the design doc's own flagged need for a hand-rolled Kalman filter for the correlated-UC robustness variant.

---
*Pitfalls research for: Structural-DGP design-audit of cyclical MFP-adjustment methods (IV vs. state-space) vs. CQST (2024, JEEA)*
*Researched: 2026-07-03*
