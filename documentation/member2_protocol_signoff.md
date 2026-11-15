# Member 2 Formal Protocol Review and Written Sign-Off

**Project Title:** Cold-Start Energy Forecasting for New Buildings  
**Academic Context:** B.Tech Computer Science & Engineering (AI / ML) CA1  
**Protocol Version:** 1.7 (Consolidated Experimental Protocol)  
**Reviewing Role:** Member 2 (Evaluation, Verification, Dashboard, and Documentation)  
**Date of Sign-Off:** 2026-11-15  
**Ratification Status:** FULLY APPROVED AND RATIFIED  
**Implementation State Transition:** **STRICTLY HALTED $\longrightarrow$ AUTHORIZED / UNHALTED**  

---

## 1. Executive Ratification Statement

As Member 2, I have conducted an exhaustive audit of the *Consolidated Experimental Protocol Version 1.7* (`documentation/consolidated_experimental_protocol_v1.7.md`). All mathematical specifications, data boundaries, cohort definitions, edge-case protocols, and statistical inferential procedures have been reviewed and verified for methodological rigor, reproducibility, and alignment with the CA1 project objectives.

I hereby grant **full written sign-off and approval** for all 18 specific decisions itemized in Section 11 of Protocol Version 1.7.

---

## 2. Review and Acceptance of Section 11 Decisions

| # | Protocol Decision Area | Member 2 Formal Review & Determination | Status |
| :-: | :--- | :--- | :-: |
| **1** | **Restored Seasonal Forecast Origins** | Confirmed restoration of approved mid-season Monday origins: `2016-07-18`, `2016-10-17`, `2017-01-16`, and `2017-04-17`. Tentative early-month origins are permanently discarded. | **APPROVED** |
| **2** | **Restored 95% Calibration Completeness Threshold** | Confirmed $\ge 95\%$ calibration threshold across all 4 history lengths ($23/24$, $69/72$, $160/168$, $320/336$), preserving data density integrity. Forecast ground truth retained at $\ge 80\%$ ($135/168$). | **APPROVED** |
| **3** | **Verified Common Target Cohorts & Site Breakdowns** | Confirmed verified cohort counts: Summer ($N=180$), Autumn ($N=182$), Winter ($N=274$), Spring ($N=285$), and empirical campus breakdowns (e.g., Bull unmetered in 2016; Bobcat winter meter failure in 2017). | **APPROVED** |
| **4** | **Extended Statistical Clustering Limitation** | Formally acknowledged that within-site dependence across the 4 campuses affects both Wilcoxon signed-rank tests and bootstrap CIs; both represent within-sample descriptive statistics, not cross-site generalization claims. | **APPROVED** |
| **5** | **Multiple-Testing Family & Adjustments ($M=16$)** | Confirmed fixed family size of $M=16$ (4 seasons $\times$ 4 histories). Unavailable comparisons ($N_{\text{paired}} = 0$) retain $p_{\text{raw}} = \text{NaN}$, receive placeholder $1.0$ for multiplicity ranking ($p_{\text{BH}} = 1.0, p_{\text{Bonf}} = 1.0$), and available tests multiply by 16 for Bonferroni. | **APPROVED** |
| **6** | **Identical Paired Evaluation Summary Cohort** | Confirmed that comparative summary metrics (mean/median MAE, mean/median RMSE, macro-nMAE) are calculated strictly over the same paired cohort $S_{\text{paired}}$, while reporting $N_{\text{Model A}}$, $N_{\text{Model B}}$, $N_{\text{paired}}$, and $N_{\text{undef, nMAE}}$ independently. | **APPROVED** |
| **7** | **Wilcoxon Null Hypothesis Formulation** | Confirmed removal of "continuous" descriptor; hypothesis formally tests zero location of paired differences under the symmetry-about-zero assumption ($H_0: \theta = 0$). | **APPROVED** |
| **8** | **Separation of Initial Candidate Donor Pools** | Confirmed Model A candidate pool comprises all 1,263 electricity donor buildings (including Swan), while Model B candidate pool comprises the 1,244 buildings with valid usage metadata (positive floor area evaluated subsequently). | **APPROVED** |
| **9** | **Usage Metadata Validation Standard** | Confirmed missing/empty/whitespace usage strings are disqualified; exact string matching without ad-hoc category pooling. | **APPROVED** |
| **10** | **Model A Baseline Diurnal Architecture** | Confirmed individual donor profile normalization to unit mean prior to global diurnal aggregation, scaled by target building calibration mean $\mu_{\text{target}, b}(H)$. | **APPROVED** |
| **11** | **Timestamp Operational Assumption** | Confirmed raw native timestamps are utilized without manual UTC/daylight saving conversions; LST documented as an unverified operational assumption. | **APPROVED** |
| **12** | **Deterministic Tie-Breaking (Option B)** | Confirmed strict IEEE 754 64-bit float total order without decimal rounding: `(Distance, Usage Match, building_id)`. | **APPROVED** |
| **13** | **Non-Finite Distance Gate** | Confirmed that any non-finite distance component or composite distance strictly disqualifies a donor from ranking. | **APPROVED** |
| **14** | **Model B Template Interpolation & Boundaries** | Confirmed linear interpolation restricted to internal gaps of 1–2 bins with valid neighbors along a linear Monday–Sunday week (no circular interpolation). Template mean must be finite and strictly positive. | **APPROVED** |
| **15** | **336-Hour Similarity Folding Rule** | Confirmed 14-day calibration folding calculates slot average if and only if both Week 1 and Week 2 readings are valid; otherwise slot remains NaN (no single-week fallback). | **APPROVED** |
| **16** | **Fewer-Than-Five-Donors Rule** | Confirmed that target building forecasts with $< 5$ eligible donors will be declared ineligible; silent reduction of $k$ below 5 is strictly prohibited. | **APPROVED** |
| **17** | **Wilcoxon SciPy Specification** | Confirmed two-sided Wilcoxon signed-rank test with `zero_method='wilcox'`, $p_{\text{raw}} = \text{NaN}$ if $N_{\text{paired}} = 0$, $p_{\text{raw}} = 1.0$ if $N_r = 0$, and asymptotic approximation (`method='approx'`, `correction=True`) for $N_r \ge 1$. | **APPROVED** |
| **18** | **Bootstrap Percentile Specification** | Confirmed building-level bootstrap resampling ($B=1,000$, `PCG64(42)`) using NumPy `method='linear'` (Hyndman & Fan Type 7). | **APPROVED** |

---

## 3. Unresolved Reproducibility Item Agreement

- **Item:** 315-Row Building-Level Eligibility Roster CSV Artifact (`evaluation/building_roster_eligibility.csv`).
- **Agreement:** Acknowledged and confirmed as **UNRESOLVED** until the first authorized audit execution script processes `electricity_cleaned.csv` and outputs the verified per-building boolean flags (`cal24_pass`, `cal72_pass`, `cal168_pass`, `cal336_pass`, `fc80_pass`, `cohort_pass`).

---

## 4. Authorization & Next Actions

With this written sign-off, both team members (Member 1 and Member 2) have formally ratified Consolidated Experimental Protocol Version 1.7.

1. **Implementation Restriction Lifted:** The project implementation state is officially transitioned from **STRICTLY HALTED** to **AUTHORIZED**.
2. **Evaluation Specification Updated:** [evaluation_specification.md](file:///c:/Users/ONEAL/cold-start-energy-forecasting/documentation/evaluation_specification.md) is updated and in full compliance.
3. **Integration Contract Ratified:** [integration_contract.md](file:///c:/Users/ONEAL/cold-start-energy-forecasting/documentation/integration_contract.md) is updated and in full compliance.
4. **Environment Ready:** Python dependencies pinned to `numpy==1.26.4` and `scipy==1.11.4` in `requirements.txt`.
