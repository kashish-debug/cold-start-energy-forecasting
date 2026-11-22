# STRICTLY READ-ONLY EMPIRICAL AUDIT: MODEL A SEASONAL DONOR ELIGIBILITY

**Project:** Cold-Start Energy Forecasting for New Buildings  
**Audit Type:** Empirical Read-Only Verification of Model A Donor Eligibility ($\mathcal{D}_A(T_0)$)  
**Protocol Reference:** [consolidated_experimental_protocol_v1.7.md](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/documentation/consolidated_experimental_protocol_v1.7.md#L146-L158) (Sections 3.1–3.4, 4.1–4.2, 5.1)  
**Supporting Audits:** [02_dataset_audit_1.txt](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/partner_review_package/02_dataset_audit_1.txt), [03_dataset_audit_2.txt](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/partner_review_package/03_dataset_audit_2.txt), [04_dataset_audit_3.txt](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/partner_review_package/04_dataset_audit_3.txt)  
**Execution Mode:** **STRICTLY READ-ONLY** — No files created or modified, no model profiles or predictions generated, no evaluation metrics computed, no Git operations executed, Protocol V1.7 unmodified.

---

## 1. Data File Path & Inventory Provenance Check

> [!IMPORTANT]
> **Source File Path Transparency:**  
> The path `data/electricity_cleaned.csv` does **not** exist inside the project workspace (`c:\Users\Hp\OneDrive\Desktop\cold-start-energy-forecasting\data\` is not present).  
> The exact verified BDG2 source files cited in Protocol V1.7 ([Lines 35–36](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/documentation/consolidated_experimental_protocol_v1.7.md#L35-L36)) and audited in Audits 1–3 reside in the session scratch directory and were inspected read-only:
> - `C:\Users\Hp\.gemini\antigravity\brain\392ec4f3-77ee-4425-9a60-5091ef024548\scratch\electricity_cleaned.csv` (**174,977,911 bytes**, 17,544 hourly rows $\times$ 1,578 building columns)
> - `C:\Users\Hp\.gemini\antigravity\brain\392ec4f3-77ee-4425-9a60-5091ef024548\scratch\metadata.csv` (**272,024 bytes**, 1,636 building records)

### Initial Donor Pool Verification
- **Filter Rule:** `(~metadata['site_id'].isin(['Bull', 'Panther', 'Robin', 'Bobcat'])) & (metadata['electricity'] == 'Yes')`
- **Verified Initial Pool:** Exactly **1,263 electricity buildings** across **15 donor sites** (`Bear`, `Cockatoo`, `Crow`, `Eagle`, `Fox`, `Gator`, `Hog`, `Lamb`, `Moose`, `Mouse`, `Peacock`, `Rat`, `Shrew`, `Swan`, `Wolf`), including **19 `Swan` buildings**.
- **Cross-File Column Identity:** Bidirectional set match against `electricity_cleaned.csv` columns = **1,263 / 1,263** (0 missing columns, 0 target-site columns).

---

## 2. Donor Window Integrity & Forecast-Leakage Verification

Each seasonal donor window is strictly half-open: $W_{\text{donor}} = [T_0 - 672\text{h}, T_0)$.

| Season | Forecast Origin ($T_0$) | Donor Window $[T_0 - 672\text{h}, T_0)$ | Observed Row Count | Exact 672h Grid Match | 28 Obs/Hr for All 24 Hours (0–23) | Forecast-Period Readings Included ($t \ge T_0$) |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| **Summer 2016** | `2016-07-18 00:00:00` | `2016-06-20 00:00:00` to `2016-07-17 23:00:00` | **672** | **TRUE** | **TRUE** | **0** ($\max t = \text{2016-07-17 23:00} < T_0$) |
| **Autumn 2016** | `2016-10-17 00:00:00` | `2016-09-19 00:00:00` to `2016-10-16 23:00:00` | **672** | **TRUE** | **TRUE** | **0** ($\max t = \text{2016-10-16 23:00} < T_0$) |
| **Winter 2017** | `2017-01-16 00:00:00` | `2016-12-19 00:00:00` to `2017-01-15 23:00:00` | **672** | **TRUE** | **TRUE** | **0** ($\max t = \text{2017-01-15 23:00} < T_0$) |
| **Spring 2017** | `2017-04-17 00:00:00` | `2017-03-20 00:00:00` to `2017-04-16 23:00:00` | **672** | **TRUE** | **TRUE** | **0** ($\max t = \text{2017-04-16 23:00} < T_0$) |

**Verification Result:** **`PASS`** — All four donor windows contain exactly **672** expected hourly timestamps (`pd.date_range(T_0 - 672h, periods=672, freq='h')`), exactly 28 timestamps for every hour-of-day $h \in \{0, \dots, 23\}$, and **zero** forecast-period readings ($t \ge T_0$).

---

## 3. Validity Definition & Non-Negative vs. Strictly Positive Ambiguity Audit

### Protocol V1.7 Specification Analysis
- **Reading Validity Predicate:** Protocol V1.7 **Section 4.2** ([Lines 99, 101](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/documentation/consolidated_experimental_protocol_v1.7.md#L99-L101)) defines valid readings as `non-null, non-negative, finite` (`np.isfinite(y) & (y >= 0.0)`). **Section 5.1** ([Lines 150–158](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/documentation/consolidated_experimental_protocol_v1.7.md#L150-L158)) applies `valid readings` to Gate 1 ($\ge 605/672$) and Gate 2 ($\|K_{d,h}\| \ge 1$) without repeating the predicate, while Gate 3 requires a **finite, strictly positive** diurnal profile mean $\mu_d = \frac{1}{24}\sum_{h=0}^{23} \bar{p}_d[h] > 0$.
- **Conceptual Specification Ambiguity:** On a general meter dataset containing exact `0.0` readings, `non-negative (>= 0)` and `strictly positive (> 0)` diverge:
  1. Under `>= 0.0`, exact zeros count as valid toward Gate 1 ($\ge 605/672$) and Gate 2 (all 24 hours covered); an all-zero donor would pass Gates 1–2 and be excluded only at Gate 3 ($\mu_d = 0 \le 0$).
  2. Under `> 0.0`, exact zeros would be rejected as invalid, changing both Gate 1/Gate 2 pass counts and hourly profile means $\bar{p}_d[h]$ for any donor containing partial zeros.

### Empirical Cell-Level Audit Across All Four 672-Hour Donor Windows ($672 \times 1,263 = 848,736$ Cells/Season)

| Season | Total Donor Cells | Missing (`NaN`) | Non-Finite ($\pm\infty$) | Negative ($< 0.0$) | Exact Zero ($= 0.0$) | Strictly Positive ($> 0.0$) | Cell-Level Difference (`>= 0` vs. `> 0`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Summer 2016** | 848,736 | 63,212 | 0 | 0 | **0** | 785,524 | **0 cells** |
| **Autumn 2016** | 848,736 | 68,663 | 0 | 0 | **0** | 780,073 | **0 cells** |
| **Winter 2017** | 848,736 | 53,597 | 0 | 0 | **0** | 795,139 | **0 cells** |
| **Spring 2017** | 848,736 | 62,280 | 0 | 0 | **0** | 786,456 | **0 cells** |

- **Empirical Finding:** Consistent with Audit 2 ([Lines 89–92](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/partner_review_package/03_dataset_audit_2.txt#L89-L92)) and Audit 3 ([Lines 39–42](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/partner_review_package/04_dataset_audit_3.txt#L39-L42)), **zero negative values and zero exact-zero values exist** in any of the four donor windows. Therefore, applying Protocol V1.7's `finite & >= 0.0` rule produces **0 cell-level differences and 100% identical donor eligibility counts** compared to `finite & > 0.0` on `electricity_cleaned.csv`.

---

## 4. Seasonal Model A Donor Eligibility Results & Reconciliation

### Calculation Methodology (Protocol V1.7 Section 5.1)
For each donor $d \in \{1, \dots, 1263\}$ in $W_{\text{donor}} = [T_0 - 672\text{h}, T_0)$:
- **Valid reading mask:** `valid = np.isfinite(y) & (y >= 0.0)`
- **Gate 1 (Completeness):** `valid.sum() >= 605` (out of 672; $90.0298\% \approx 90.03\%$)
- **Gate 2 (Diurnal Hourly Coverage):** `|K_{d,h}| >= 1` for every $h \in \{0, 1, \dots, 23\}$ (all 24 hours covered)
- **Gate 3 (Finite Positive Diurnal Mean):** Given Gate 2 passes, $\bar{p}_d[h] = \frac{1}{|K_{d,h}|}\sum_{t \in K_{d,h}} y_d[t]$ and $\mu_d = \frac{1}{24}\sum_{h=0}^{23} \bar{p}_d[h]$ must satisfy `np.isfinite(mu_d) & (mu_d > 0.0)`
- **Final Eligible Set $\mathcal{D}_A(T_0)$:** `Gate 1 & Gate 2 & Gate 3`

### Master Seasonal Eligibility & Exclusion Reconciliation Table (Denominator: 1,263 Donors)

| Metric / Criterion | Summer 2016 (`2016-07-18`) | Autumn 2016 (`2016-10-17`) | Winter 2017 (`2017-01-16`) | Spring 2017 (`2017-04-17`) |
| :--- | :---: | :---: | :---: | :---: |
| **1. Initial Donor Pool** | **1,263** | **1,263** | **1,263** | **1,263** |
| **2. Pass Gate 1 ($\ge 605 / 672$ valid)** | **1,146** (90.74%) | **1,138** (90.10%) | **1,160** (91.84%) | **1,161** (91.92%) |
| — Fail Gate 1 ($< 605 / 672$) | 117 | 125 | 103 | 102 |
| **3. Pass Gate 2 (all 24 hours $\ge 1$ valid obs)** | **1,191** (94.30%) | **1,192** (94.38%) | **1,207** (95.57%) | **1,191** (94.30%) |
| — Fail Gate 2 ($< 24$ hours covered) | 72 | 71 | 56 | 72 |
| **Gate 3 Pass ($\mu_d$ finite and $> 0$)** | **1,191** (94.30%) | **1,192** (94.38%) | **1,207** (95.57%) | **1,191** (94.30%) |
| — Fail / Undefined Gate 3 *(all due to Gate 2 failure)* | 72 | 71 | 56 | 72 |
| **4. FINAL ELIGIBLE MODEL A DONORS ($\|\mathcal{D}_A\|$)** | **1,146** (90.74%) | **1,138** (90.10%) | **1,160** (91.84%) | **1,161** (91.92%) |
| **Total Excluded Donors ($1,263 - \|\mathcal{D}_A\|$)** | **117** (9.26%) | **125** (9.90%) | **103** (8.16%) | **102** (8.08%) |
| *Disjoint Excl. A:* Fail Gate 1 ONLY ($< 605$, all 24h ok) | 45 | 54 | 47 | 30 |
| *Disjoint Excl. B:* Fail Gate 2 ONLY ($\ge 605$, $< 24$h) | **0** | **0** | **0** | **0** |
| *Disjoint Excl. C:* Fail BOTH Gate 1 & Gate 2 | 72 | 71 | 56 | 72 |
| *Disjoint Excl. D:* Pass Gate 1 & Gate 2, Fail Gate 3 | **0** | **0** | **0** | **0** |
| **Reconciliation Check** ($\|\mathcal{D}_A\| + A + B + C + D$) | **1,263** *(Exact)* | **1,263** *(Exact)* | **1,263** *(Exact)* | **1,263** *(Exact)* |

**Key Structural Finding:** Across all four seasonal origins, **0 donors** fail Gate 2 alone after passing Gate 1, and **0 donors** fail Gate 3 after passing Gates 1 & 2. Consequently, Gate 1 ($\ge 605 / 672$) is empirically the sole binding criterion in every season (`Final Eligible == Gate 1 Pass`), and $\|\mathcal{D}_A(T_0)\| \ge 1,138 > 0$ in all four seasons.

---

## 5. `Swan` Donor Site Detailed Gate Audit ($N = 19$ Buildings)

Because `Swan`'s 19 electricity buildings lack `primaryspaceusage` metadata, they are retained in Model A's initial pool (1,263) and excluded from Model B's initial pool (1,244). Their seasonal gate survival is:

| `Swan` Metric ($N = 19$) | Summer 2016 (`2016-07-18`) | Autumn 2016 (`2016-10-17`) | Winter 2017 (`2017-01-16`) | Spring 2017 (`2017-04-17`) |
| :--- | :---: | :---: | :---: | :---: |
| **Gate 1 Pass / Fail ($\ge 605 / 672$)** | **0** pass / **19** fail | **0** pass / **19** fail | **0** pass / **19** fail | **19** pass / **0** fail |
| **Gate 2 Pass / Fail (all 24h $\ge 1$ obs)** | **0** pass / **19** fail | **0** pass / **19** fail | **19** pass / **0** fail | **19** pass / **0** fail |
| **Gate 3 Pass / Fail ($\mu_d > 0$)** | **0** pass / **19** fail | **0** pass / **19** fail | **19** pass / **0** fail | **19** pass / **0** fail |
| **Final Eligible / Excluded** | **0** eligible / **19** excl. | **0** eligible / **19** excl. | **0** eligible / **19** excl. | **19** eligible / **0** excl. |
| **Disjoint Exclusion Cause** | 19 fail **Gate 1 & Gate 2** (0/672 readings; 0/24 hours) | 19 fail **Gate 1 & Gate 2** (0/672 readings; 0/24 hours) | 19 fail **Gate 1 ONLY** (302–359/672 readings; 24/24 hours) | **None** (all 19 pass all gates) |

### Empirical Cause of `Swan` Seasonal Pattern
- **Summer 2016 & Autumn 2016:** All 19 `Swan` electricity buildings have **0 valid readings** out of 672 (campus unmetered prior to 2017), failing both Gate 1 and Gate 2.
- **Winter 2017 (`2016-12-19` to `2017-01-15`):** All 19 `Swan` buildings begin reporting partway through the 4-week donor window, covering all **24/24 hours** (passing Gate 2 and Gate 3), but accumulating only **302–359 valid readings** out of 672 — failing Gate 1 only:
  - `359/672` (24/24h): `Swan_unknown_Andres` (1 building)
  - `304/672` (24/24h): `Swan_unknown_Bette`, `Douglas`, `Esteban`, `Ike`, `Isaiah`, `Jerold`, `Rocco`, `Rudy`, `Wendy` (9 buildings)
  - `303/672` (24/24h): `Swan_unknown_Allison`, `Fabian`, `Noelia`, `Raquel`, `Reyna`, `Tom` (6 buildings)
  - `302/672` (24/24h): `Swan_unknown_Christoper`, `Jan`, `Valeria` (3 buildings)
- **Spring 2017:** All **19 / 19 `Swan` buildings pass every gate** and enter $\mathcal{D}_A$. Thus, **Spring 2017 is the only season in which `Swan` buildings actually contribute to Model A's global diurnal profile**.

---

## 6. Per-Site Donor Reconciliation Across All 15 Donor Sites

| Donor Site | Initial Pool | Summer 2016 (Eligible / Excl.) | Autumn 2016 (Eligible / Excl.) | Winter 2017 (Eligible / Excl.) | Spring 2017 (Eligible / Excl.) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `Bear` | 92 | 81 / 11 | 88 / 4 | 88 / 4 | 90 / 2 |
| `Cockatoo` | 117 | 111 / 6 | 112 / 5 | 113 / 4 | 113 / 4 |
| `Crow` | 5 | 5 / 0 | 5 / 0 | 5 / 0 | 5 / 0 |
| `Eagle` | 106 | 100 / 6 | 70 / 36 | 100 / 6 | 101 / 5 |
| `Fox` | 137 | 132 / 5 | 133 / 4 | 132 / 5 | 134 / 3 |
| `Gator` | 74 | 63 / 11 | 68 / 6 | 68 / 6 | 57 / 17 |
| `Hog` | 152 | 133 / 19 | 142 / 10 | 142 / 10 | 143 / 9 |
| `Lamb` | 146 | 133 / 13 | 136 / 10 | 139 / 7 | 134 / 12 |
| `Moose` | 13 | 10 / 3 | 12 / 1 | 11 / 2 | 11 / 2 |
| `Mouse` | 7 | 7 / 0 | 5 / 2 | 5 / 2 | 5 / 2 |
| `Peacock` | 45 | 36 / 9 | 36 / 9 | 36 / 9 | 44 / 1 |
| `Rat` | 305 | 290 / 15 | 286 / 19 | 276 / 29 | 269 / 36 |
| `Shrew` | 9 | 9 / 0 | 9 / 0 | 9 / 0 | 0 / 9 |
| `Swan` | 19 | 0 / 19 | 0 / 19 | 0 / 19 | 19 / 0 |
| `Wolf` | 36 | 36 / 0 | 36 / 0 | 36 / 0 | 36 / 0 |
| **Total (15 Sites)** | **1,263** | **1,146 / 117** | **1,138 / 125** | **1,160 / 103** | **1,161 / 102** |

*(Every column sums identically to the verified 1,263 initial donor pool: $1,146+117 = 1,138+125 = 1,160+103 = 1,161+102 = 1,263$.)*

---

## 7. Compliance Confirmation
- **Read-Only Execution:** Verified directly from source CSVs via in-memory inspection only.
- **Zero Side Effects:** No files created or modified, no Git commands run, no Protocol V1.7 edits made.
- **Implementation Halt Enforced:** No Model A profiles, Model B rankings, forecasts, or evaluation metrics were computed.