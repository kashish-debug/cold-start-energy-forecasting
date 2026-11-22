# TECHNICAL ACCURACY AUDIT REPORT: PROJECT VIVA GUIDE
**Audited Document:** [`project_handover/06_viva_preparation/project_viva_guide.md`](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/project_handover/06_viva_preparation/project_viva_guide.md)  
**Audit Date:** 2026-11-22  
**Audit Scope:** Read-only verification of every technical claim, mathematical equation, cohort count, schema contract, and inferential procedure in the Viva Guide against authoritative project documentation.

---

## Authoritative Reference Baselines Audited Against:
1. **Protocol Baseline:** [`project_handover/01_protocol/consolidated_experimental_protocol_v1.7.md`](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/project_handover/01_protocol/consolidated_experimental_protocol_v1.7.md) (SHA-256: `1e3c23ed...`)
2. **Draft Protocol Baseline:** [`project_handover/01_protocol/consolidated_experimental_protocol_v1.8_DRAFT.md`](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/project_handover/01_protocol/consolidated_experimental_protocol_v1.8_DRAFT.md) (SHA-256: `dcfb341a...`)
3. **Formal Partner Decision Record:** [`project_handover/05_project_status/member_2_v1.8_decision_record.md`](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/project_handover/05_project_status/member_2_v1.8_decision_record.md)
4. **Empirical Dataset Audits:**
   - [`project_handover/02_dataset_audits/dataset_audit_1.md`](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/project_handover/02_dataset_audits/dataset_audit_1.md) (Site census & donor reconciliation)
   - [`project_handover/02_dataset_audits/dataset_audit_2.md`](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/project_handover/02_dataset_audits/dataset_audit_2.md) (Target usage, readings validity & seasonal cohorts)
   - [`project_handover/02_dataset_audits/dataset_audit_3.md`](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/project_handover/02_dataset_audits/dataset_audit_3.md) (Zero-value provenance & token parsing)
   - [`project_handover/03_additional_audits/model_a_seasonal_eligibility_audit.md`](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/project_handover/03_additional_audits/model_a_seasonal_eligibility_audit.md) (Model A seasonal donor counts)
5. **Implementation Workspace:** Inspected workspace root for `src/` and `evaluation/`. Verified that neither directory exists, confirming that implementation remains strictly halted.

---

## 1. Executive Summary of Audit Findings

The `project_viva_guide.md` is **overwhelmingly accurate, mathematically rigorous, and strictly aligned with the pre-registered protocol governance**. It successfully fulfills its core pedagogical and technical objectives without fabricating experimental findings, claiming completed forecasting loops, or confusing draft proposals with ratified baselines.

### Summary Scorecard
- **Total Technical Claims Evaluated:** 50 Viva Questions + 8 Architecture/Methodology Sections.
- **Classification Breakdown:**
  - **CORRECT:** 54 items (94.7%)
  - **INCORRECT:** 2 items (3.5%) — Minor typographical/arithmetic slips in historical explanations (Q11 arithmetic mismatch and Q47 edge-case identifier cross-reference).
  - **MISLEADING / INCOMPLETE:** 1 item (1.8%) — Operational nuance in Q42 regarding data blinding during 24h evaluation.
  - **UNVERIFIED / FABRICATED:** 0 items (0.0%) — Zero fabricated results or unsupported empirical claims.

---

## 2. Forensic Evaluation Across Required Audit Checkpoints

### Checkpoint 1: 95% Universal Calibration Eligibility Verification
- **Audit Target:** Section 3.5, Question 15, Question 42.
- **Specification Check:** Protocol V1.7 §4.2 ([Lines 126–138](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/project_handover/01_protocol/consolidated_experimental_protocol_v1.7.md#L126-L138)) and Protocol V1.8 Draft §4.2 & §8.1.
- **Verification Details:**
  - 24h: $\ge 23 / 24$ valid readings ($95.83\%$).
  - 72h: $\ge 69 / 72$ valid readings ($95.83\%$).
  - 168h: $\ge 160 / 168$ valid readings ($95.24\%$).
  - 336h: $\ge 320 / 336$ valid readings ($95.24\%$).
  - Forecast window: $\ge 135 / 168$ valid readings ($80.36\%$).
  - Formula: $\text{cal\_all\_pass} = \text{cal24\_pass} \land \text{cal72\_pass} \land \text{cal168\_pass} \land \text{cal336\_pass}$.
- **Finding:** **CORRECT**. The viva guide states the exact integer thresholds, percentages, and boolean conjunction rules.

### Checkpoint 2: 921 Building-Season Common Target Cohort & Seasonal Retention Breakdown
- **Audit Target:** Section 3.5, Question 9, Question 16, Section 8 table.
- **Specification Check:** Protocol V1.7 §4.3 ([Lines 140–158](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/project_handover/01_protocol/consolidated_experimental_protocol_v1.7.md#L140-L158)), Dataset Audit 2 §7.
- **Verification Details:**
  - Denominator: Exactly 315 buildings across 4 target campuses (`Bull` 123, `Panther` 105, `Robin` 52, `Bobcat` 35).
  - Summer 2016 (`2016-07-18`): **180** passing (Panther: 103, Robin: 52, Bobcat: 25, Bull: 0).
  - Autumn 2016 (`2016-10-17`): **182** passing (Panther: 104, Robin: 52, Bobcat: 26, Bull: 0).
  - Winter 2017 (`2017-01-16`): **274** passing (Bull: 119, Panther: 104, Robin: 51, Bobcat: 0).
  - Spring 2017 (`2017-04-17`): **285** passing (Bull: 117, Panther: 103, Robin: 49, Bobcat: 16).
  - Total Passing Instances: $180 + 182 + 274 + 285 = 921$. Failing: 339. Total building-seasons: 1,260.
- **Finding:** **CORRECT**. Numbers, seasonal dates, and operational outage causes (Bull unmetered in 2016, Bobcat winter outage in Jan 2017) match empirical audits bit-for-bit.

### Checkpoint 3: Model A & Model B Mathematical & Operational Specifications
- **Audit Target:** Section 3.6, Section 3.7, Questions 17–26, Section 8 table.
- **Specification Check:** Protocol V1.7 §5 & §6, Protocol V1.8 Draft §5 & §6.
- **Verification Details:**
  - **Model A:** 672h window completeness ($\ge 605/672$, $90.03\%$), diurnal coverage across 24 hours, positive diurnal mean ($\mu_d > 0$), individual normalization to unit mean, global profile average, scaling by target calibration mean $\mu_{\text{target}, b}^{(H)}$.
  - **Model B:** 168h weekly template from $[T_0 - 672\text{h}, T_0)$, internal gap interpolation max 2 hours, linear sequence without Sunday-Monday wrapping, 336h folding into 168h vector without single-week fallback, pairwise 50% overlap gate, composite distance ($0.50 \cdot d_{\text{usage}} + 0.25 \cdot d_{\text{area}} + 0.25 \cdot d_{\text{shape}}$) with Pearson correlation shape distance, deterministic Option B sort key $(D, \mathbb{I}(\text{usage}), \text{building\_id})$, fixed $K=5$, unweighted Top-5 average scaled by target calibration mean.
- **Finding:** **CORRECT**. No traces of previously hallucinated foundation models (e.g. Chronos-Bolt) or cosine similarity appear in the guide.

### Checkpoint 4: Separation of Donor Pools & Eligibility Counts (Model A vs. Model B)
- **Audit Target:** Section 3.3, Section 3.6, Section 3.7, Question 10, Section 5.
- **Specification Check:** Protocol V1.7 §3.2 & §6.1, Dataset Audit 1 §3–5, Model A Seasonal Eligibility Audit §6.
- **Verification Details:**
  - Total initial donor pool: Exactly 1,263 electricity buildings across 15 campuses.
  - Model A candidate pool: All 1,263 buildings (includes 19 `Swan` buildings with missing usage metadata, since Model A does not utilize metadata). Seasonal eligible donor pool $|\mathcal{D}_A|$: Summer: 1,146; Autumn: 1,138; Winter: 1,160; Spring: 1,161.
  - Model B candidate pool: Exactly 1,244 buildings (19 `Swan` buildings excluded due to missing usage metadata).
  - Model B seasonal eligible counts: Correctly designated as uncalculated/pending operational execution, adhering to the instruction in `README_HANDOVER.md`.
- **Finding:** **CORRECT**. The guide maintains strict mathematical and conceptual separation between Model A's pool and Model B's pool.

### Checkpoint 5: Error Metrics (MAE, RMSE, nMAE), Null Semantics & Four-Tier Status Precedence
- **Audit Target:** Section 3.8, Questions 27–33.
- **Specification Check:** Protocol V1.7 §7.1–7.2, Protocol V1.8 Draft §8.2–8.3, Member 2 Decision Record DEC-02 & DEC-03.
- **Verification Details:**
  - Metrics: Pointwise MAE, RMSE, and $\text{nMAE} = \text{MAE} / \bar{y}_b$.
  - Evaluation threshold: Requires valid mutual hours $|\mathcal{T}_{\text{eval}, b}| \ge 135$.
  - Division by zero: If $\bar{y}_b \le 0$, nMAE is assigned IEEE 754 `NaN`.
  - Four-tier hierarchy: `INVALID_PREDICTION` > `INSUFFICIENT_FORECAST_COVERAGE` > `UNDEFINED_NMAE` > `VALID`.
  - Derived dimensions: `predictions.csv` has exactly 1,237,824 rows ($921 \times 4 \times 2 \times 168$). `metrics.csv` has exactly 7,368 rows ($921 \times 4 \times 2$). Retained-`NaN` policy for unavailable predictions preserves row invariance.
  - Serialization: Missing ground-truth actuals as empty string `""`; invalid floats as `"NaN"`.
- **Finding:** **CORRECT**. Fully compliant with DEC-02 and DEC-03.

### Checkpoint 6: Inferential Framework (Wilcoxon, Bootstrap, PRNG Seeds, Multiplicity)
- **Audit Target:** Section 3.8, Questions 34–40, Question 50, Section 8 table.
- **Specification Check:** Protocol V1.7 §7.4, Consistency Audit DISC-01, DISC-02, DISC-03, Protocol V1.8 Draft §7.4, §8.4, §8.5, Member 2 Record DEC-04 & DEC-05.
- **Verification Details:**
  - Paired difference: $\Delta_b = \text{MAE}_{\text{Model B}, b} - \text{MAE}_{\text{Model A}, b}$. Direction: $\Delta_b < 0 \implies \text{Model B superior}$.
  - Wilcoxon parameterization: Two-sided, asymptotic continuity-corrected approximation (`correction=True`, `method='approx'`). Original Wilcoxon 1945 discard method (`zero_method='wilcox'`). Pratt method (`zero_method='pratt'`) strictly prohibited.
  - Bootstrap: $B=1,000$ iterations resampling whole buildings with replacement. 95% CI via empirical percentiles (2.5th and 97.5th percentiles via linear interpolation). BCa bootstrap rejected due to jackknife instability.
  - Seed schedule: Independent NumPy `PCG64` generator per condition $m \in \{0, \dots, 15\}$ initialized with $\text{seed}_m = 42 + m$.
  - Multiple testing: Benjamini-Hochberg FDR control across $M=16$ conditions at $\alpha=0.05$. Step-up cumulative minimum enforces monotonicity in rank-sorted order.
- **Finding:** **CORRECT**. All statistical formulations adhere to the ratified standards.

### Checkpoint 7: Governance Boundaries & Status Clarity
- **Audit Target:** Section 1, Section 5, Section 6 preface.
- **Specification Check:** `README_HANDOVER.md` §1 & §4, Member 2 Decision Record §4 & §5.2.
- **Verification Details:**
  - Distinguishes Protocol V1.7 (active benchmark) from Protocol V1.8 (proposed working draft).
  - Explicitly states that model execution, prediction loops, test harness execution, and roster CSV export are **strictly halted** pending joint partner sign-off.
  - Reaffirms pre-registration integrity and anti-p-hacking compliance.
- **Finding:** **CORRECT**.

### Checkpoint 8: Verification of Results Integrity
- **Audit Target:** Entire document.
- **Specification Check:** Absence of fabricated experimental findings, false benchmark tables, or claimed execution runs.
- **Verification Details:**
  - Scanned for claims of completed model execution.
  - Found zero claims of final model performance, zero fabricated MAE values, and zero premature declarations of hypothesis outcomes.
- **Finding:** **CORRECT**. Results integrity is 100% preserved.

### Checkpoint 9: Unsupported Claims & Technical Limitation Oversimplifications
- **Audit Target:** Questions 41–50.
- **Specification Check:** Protocol V1.7 §7.5, Dataset Audit 3 §5.
- **Verification Details:**
  - Q41 accurately explains that 4-campus clustering violates cross-site independence and bounds conclusions as descriptive within-sample comparisons.
  - Q44 accurately details Level C epistemic boundaries regarding raw zero readings.
  - Q48 accurately explains the trade-off between Bonferroni FWER and Benjamini-Hochberg FDR under correlated test conditions.
- **Finding:** **CORRECT** with one minor operational omission identified in Q42 (detailed below).

---

## 3. Itemized Audit Register of Issues

| Issue # | Guide Section & Question | Exact Statement Being Audited | Correct Source Requirement or Implementation Behavior | Classification | Recommended Correction |
| :---: | :--- | :--- | :--- | :---: | :--- |
| **ISSUE-01** | **Section 6, Question 11** | *"Correcting these gives $305 + 117 + 7 - 112 = 317$ additional buildings, resolving the true donor total to exactly 1,263."* | In early V1.7 §3.1, the donor list summed to 975. The true total is 1,263. The net difference is $1,263 - 975 = 288$ buildings, NOT 317.<br>The error in the guide's formula is using the absolute counts of Rat (305) and Cockatoo (117) instead of their net corrections relative to what was printed in V1.7 (Rat printed 24, diff $= +281$; Cockatoo printed 5, diff $= +112$).<br>Net arithmetic: $(305 - 24) + (117 - 5) + 7 - 112 = 281 + 112 + 7 - 112 = 288$. Adding $975 + 288 = 1,263$. Adding 317 to 975 would give 1,292. | **INCORRECT** | Replace the formula with:<br>*"Correcting these yields $(305 - 24) + (117 - 5) + 7 - 112 = 281 + 112 + 7 - 112 = 288$ net additional buildings ($975 + 288 = 1,263$), resolving the true donor total to exactly 1,263."* |
| **ISSUE-02** | **Section 7, Question 47** | *"This is our audited edge case `STAT-2`. If all differences are zero, there are no non-zero ranks. The Wilcoxon test statistic is set to $W = 0.0$, the raw $p$-value is defined as $1.0$, the bootstrap confidence interval collapses to $[0.0, 0.0]$, and the FDR-adjusted $p$-value is $1.0$."* | In Consistency Audit Check 10, Member 2 Decision Record DEC-05, and Protocol V1.8 Draft §8.6, `STAT-2` is formally designated as the **Unavailable Tests Policy Assertion** ($N_{\text{paired}} == 0$), where test statistics and CIs evaluate to `NaN`.<br>The All-Zero Differences case ($N_{\text{paired}} > 0, N_r == 0$) is a separate edge-case assertion (`# Edge Case Assertion: All-Zero Differences`). Cross-referencing it as `STAT-2` is an identifier mismatch. | **INCORRECT** | Update Q47 to state:<br>*"This is our audited statistical edge case for zero effective sample size ($N_{\text{paired}} > 0, N_r = 0$), distinct from assertion `STAT-2` (which handles $N_{\text{paired}} = 0$). If all paired differences are zero, there are no non-zero ranks..."* |
| **ISSUE-03** | **Section 7, Question 42** | *"No. Requiring 336h completeness ensures cohort invariance. If we allowed buildings with only 24h of data into the 24h test, the 24h cohort would have 303 buildings while the 336h cohort would have 180 buildings... By locking the cohort to the 180 buildings having all histories, any change in performance is purely attributable to calibration length."* | While the cohort invariance explanation is mathematically correct, the answer omits an essential operational principle: **experimental data blinding**. An examiner may ask: *"If the building has 336 hours of historical data, why don't you feed all 336 hours into the model during the 24h test?"*<br>The answer must clarify that when evaluating condition $H=24\text{h}$, the input window is strictly truncated to $[T_0 - 24\text{h}, T_0)$, blinding the model to the earlier 312 hours of observations to simulate an authentic 1-day cold start. | **MISLEADING**<br>*(Incomplete Operational Context)* | Amend the answer to include:<br>*"Furthermore, during the 24h evaluation, the model's calibration input window is strictly sliced to $[T_0 - 24\text{h}, T_0)$, blinding the model to the remaining 312 hours of historical meter readings. This simulates an authentic cold-start deployment while preserving cohort invariance across tests."* |
| **ISSUE-04** | **General Implementation Scope** | References to evaluation files or test harnesses under `src/` and `evaluation/`. | Verification of the workspace confirms that neither `src/` nor `evaluation/` exists on disk. Implementation is strictly halted per governance rules. The viva guide correctly avoided citing non-existent files under `src/` or `evaluation/`. | **CORRECT**<br>*(Verified)* | None. Maintain strict implementation halt. |

---

## 4. Question-by-Question Comprehensive Audit Index

| Question # | Topic / Concept Audited | Authoritative Source Document | Classification | Audit Finding Notes |
| :---: | :--- | :--- | :---: | :--- |
| **Q1** | Cold-start definition & importance | Protocol V1.7 §1.1 | **CORRECT** | Accurate domain definition. |
| **Q2** | Deep learning / Transformer failure in cold-start | Protocol V1.7 §1.1 | **CORRECT** | Correctly cites sample inefficiency & parameter overdetermination. |
| **Q3** | Forecast horizon (168 hours) | Protocol V1.7 §1.3 | **CORRECT** | Matches Monday 00:00 to Sunday 23:00 definition. |
| **Q4** | Four calibration lengths (24h, 72h, 168h, 336h) | Protocol V1.7 §1.3 | **CORRECT** | Correctly describes operational spectrum. |
| **Q5** | Core research hypothesis | Protocol V1.7 §1.2 | **CORRECT** | Accurately contrasts Model B against Model A. |
| **Q6** | Cross-site geographical holdout rationale | Protocol V1.7 §3.1 | **CORRECT** | Explains prevention of spatial weather & calendar leakage. |
| **Q7** | Building Data Genome Project 2 dataset | Protocol V1.7 §2.1 | **CORRECT** | 1,578 meters, 19 sites, 2-year window (2016–2017). |
| **Q8** | Four mid-season Monday origins | Protocol V1.7 §4.1 | **CORRECT** | Correct dates: `2016-07-18`, `2016-10-17`, `2017-01-16`, `2017-04-17`. |
| **Q9** | Target campus building counts (315 total) | Protocol V1.7 §3.1 | **CORRECT** | Bull (123), Panther (105), Robin (52), Bobcat (35). |
| **Q10** | Donor campus building counts (1,263 total; 1,244 valid usage) | Dataset Audit 1 §3–5 | **CORRECT** | Correctly distinguishes total donors from Model B candidates. |
| **Q11** | Tiger campus controversy & resolution | Dataset Audit 1 §3 | **INCORRECT** | Conceptual explanation is correct, but formula has arithmetic typo ($+317$ vs $+288$). *(See Issue-01)*. |
| **Q12** | Missing value encoding (empty fields `,,`) | Dataset Audit 3 §2 | **CORRECT** | Prohibits zero imputation for missing readings. |
| **Q13** | Raw-to-clean zero conversion & Level C boundary | Dataset Audit 3 §4–5 | **CORRECT** | Cites 58,001 converted raw zeros in 1.038M audited sample. |
| **Q14** | Timestamp continuity (17,544h, no DST, positive readings) | Dataset Audit 2 §3 | **CORRECT** | 100% positive populated readings, zero DST shifts. |
| **Q15** | Target eligibility dual gates (95% calib, 80% forecast) | Protocol V1.7 §4.2 | **CORRECT** | Exact thresholds: 23/24, 69/72, 160/168, 320/336; 135/168. |
| **Q16** | Campus Bull 2016 zero retention | Protocol V1.7 §4.3 | **CORRECT** | Commissioned in 2017; completely unmetered in 2016. |
| **Q17** | Model A mathematical steps | Protocol V1.7 §5.1–5.2 | **CORRECT** | Four-step formulation matches protocol exactly. |
| **Q18** | Model A physical meaning & limitations | Protocol V1.7 §5.3 | **CORRECT** | Explains unvarying diurnal shape assumption. |
| **Q19** | Model B composite distance formulation | Protocol V1.7 §6.4 | **CORRECT** | Weights: 0.50 usage, 0.25 area, 0.25 shape. |
| **Q20** | Space usage 50% weighting rationale | Protocol V1.7 §6.4 | **CORRECT** | Valid schedule mismatch justification. |
| **Q21** | Model B 168h weekly template construction | Protocol V1.7 §6.1 | **CORRECT** | Mean over 4 weeks $[T_0 - 672\text{h}, T_0)$, max 2h gap interpolation. |
| **Q22** | Linear sequence vs Sunday-Monday interpolation | Protocol V1.7 §6.1 | **CORRECT** | Operational weekend shutdown boundary explained. |
| **Q23** | 336h folding formula ($v = (y_1 + y_2)/2$) | Protocol V1.7 §6.2 | **CORRECT** | Correct weekday-hour folding; no single-week fallback. |
| **Q24** | Fewer-than-five-donors rule ($K=5$) | Protocol V1.7 §6.5 | **CORRECT** | Prohibits silent reduction of $K$. |
| **Q25** | Unweighted Top-5 average rationale | Protocol V1.7 §6.6 | **CORRECT** | Avoids overfitting to noisy short-calibration distance scores. |
| **Q26** | Target calibration mean $\le 0$ fallback | Protocol V1.7 §5.2 | **CORRECT** | Correctly triggers retained-NaN output under `INVALID_PREDICTION`. |
| **Q27** | nMAE formulation & undefined edge case | Protocol V1.7 §7.2 | **CORRECT** | $\text{nMAE} = \text{MAE}/\bar{y}_b$; IEEE 754 NaN when $\bar{y}_b \le 0$. |
| **Q28** | Four-tier `metric_status` precedence hierarchy | Member 2 DEC-03 | **CORRECT** | `INVALID_PREDICTION` > `INSUFFICIENT` > `UNDEFINED` > `VALID`. |
| **Q29** | Predictions CSV row count ($1,237,824$) | Member 2 DEC-02 | **CORRECT** | $921 \times 4 \times 2 \times 168 = 1,237,824$. |
| **Q30** | Metrics CSV row count ($7,368$) | Protocol V1.8 Draft §8.3 | **CORRECT** | $921 \times 4 \times 2 = 7,368$. |
| **Q31** | Retained-NaN policy for unavailable predictions | Member 2 DEC-02 | **CORRECT** | Preserves array dimension invariance. |
| **Q32** | Null CSV serialization (RFC 4180 empty vs `"NaN"`) | Final Reconciliation Audit §6 | **CORRECT** | Empty string `""` for actuals, `"NaN"` for predicted. |
| **Q33** | `mean_actual = NaN` under `INVALID_PREDICTION` | Final Reconciliation Audit §2 | **CORRECT** | Mathematical rationale: $\mathcal{T}_{\text{eval}, b} = \emptyset$. |
| **Q34** | Paired difference sign convention ($\Delta = \text{MAE}_B - \text{MAE}_A$) | Protocol V1.7 §7.4 Line 306 | **CORRECT** | $\Delta < 0 \implies \text{Model B superior}$. |
| **Q35** | Wilcoxon signed-rank vs Student's t-test | Protocol V1.7 §7.4 | **CORRECT** | Non-normality and heavy-tailed error justification. |
| **Q36** | Wilcoxon zero method (`wilcox` vs Pratt prohibition) | Protocol V1.7 §7.4 Line 315 | **CORRECT** | Discards zero differences; Pratt strictly prohibited. |
| **Q37** | Block bootstrap CI (1,000 iterations, whole buildings) | Protocol V1.7 §7.4 | **CORRECT** | Resamples entire buildings; linear percentiles. |
| **Q38** | BCa bootstrap rejection rationale | Protocol V1.7 §7.4 | **CORRECT** | Jackknife acceleration parameter instability. |
| **Q39** | PRNG seed schedule ($\text{seed}_m = 42 + m$, PCG64) | Member 2 DEC-04 | **CORRECT** | Independent generator per condition $m \in \{0, \dots, 15\}$. |
| **Q40** | Multiple testing correction (BH FDR across $M=16$) | Protocol V1.7 §7.4 | **CORRECT** | Controls FDR at $\alpha=0.05$; prevents FWER $\approx 56\%$ inflation. |
| **Q41** | Spatial campus clustering limitation | Protocol V1.7 §7.5 | **CORRECT** | Acknowledges within-site dependence; descriptive within-sample boundary. |
| **Q42** | Cohort locking vs short history evaluation | Protocol V1.7 §4.2 | **MISLEADING** | Omits data blinding explanation. *(See Issue-03)*. |
| **Q43** | Metadata gross floor area gate & completeness | Dataset Audit 2 §4 | **CORRECT** | 100% target floor area validity verified. |
| **Q44** | Level C epistemic boundary on raw 0.0 readings | Dataset Audit 3 §5 | **CORRECT** | Explains refusal to fabricate unflagged zero consumption. |
| **Q45** | Deterministic Option B tie-breaking | Protocol V1.7 §6.5 | **CORRECT** | Primary: distance; Secondary: usage match; Tertiary: building ID. |
| **Q46** | Division by zero in nMAE (why no arbitrary epsilon) | Protocol V1.7 §7.2 | **CORRECT** | Adheres to IEEE 754; avoids arbitrary scale distortions. |
| **Q47** | All-zero differences edge case ($N_{\text{paired}} > 0, N_r = 0$) | Protocol V1.8 Draft §8.6 | **INCORRECT** | Incorrectly labels edge case as `STAT-2`. *(See Issue-02)*. |
| **Q48** | Benjamini-Hochberg FDR vs Bonferroni | Protocol V1.7 §7.4 | **CORRECT** | Correlated condition structure; power vs conservative FWER. |
| **Q49** | Weather data exclusion rationale | Protocol V1.7 §1.3 | **CORRECT** | Deliberate cold-start load profile transfer boundary. |
| **Q50** | Monotonicity proof in Benjamini-Hochberg step-up | Protocol V1.8 Draft §8.6 | **CORRECT** | Cumulative minimum over rank-sorted $p$-values. |

---

## 5. Audit Conclusions & Recommendations

1. **Overall Quality & Fidelity:** The `project_viva_guide.md` is an exceptionally thorough, high-caliber technical defense asset. It accurately reflects Protocol V1.7 and Protocol V1.8 Draft specifications and maintains 100% results integrity (no phantom numbers or fabricated test runs).
2. **Actionable Recommendations for the Authors:**
   - **Fix Issue-01 (Q11 Arithmetic):** Update the net building count formula from $305+117+7-112=317$ to $(305-24)+(117-5)+7-112 = 288$ net additions ($975+288=1,263$).
   - **Fix Issue-02 (Q47 Identifier):** Clarify that the all-zero differences case ($N_{\text{paired}} > 0, N_r = 0$) is an audited statistical edge-case rule, distinct from assertion `STAT-2` (which specifically evaluates the unavailable tests condition $N_{\text{paired}} = 0$).
   - **Enhance Issue-03 (Q42 Operational Blinding):** Add explicit clarification that during 24h/72h/168h evaluations, the model is strictly blinded to earlier readings in $[T_0 - 336\text{h}, T_0 - H)$, ensuring students can defend the authenticity of the cold-start simulation.
3. **Execution State:** In accordance with strict instructions, no edits were made to `project_viva_guide.md` or any existing documentation during this read-only audit. Implementation remains strictly halted.
