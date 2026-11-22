### READ-ONLY AUDIT REPORT: BDG2 DATASET INVENTORY & SITE RECONCILIATION

**Audit Execution Date:** 2026-11-13  
**Status:** Complete  
**Scope:** Dataset inventory verification across `metadata.csv` and `electricity_cleaned.csv`.  
**Implementation Constraint:** **STRICTLY HALTED**. No model code, forecasts, metrics, or file edits were executed; no Git commands were run.

---

### Executive Reconciliation Summary

The total counts stated in Consolidated Experimental Protocol Version 1.7 (**1,578 electricity buildings**, **315 target buildings**, and **1,263 donor buildings**) are **100% mathematically and empirically exact**. 

However, the parenthetical site-by-site breakdown printed in Section 3.1 contained four drafting errors:
1. **`Cockatoo`** was mistakenly printed as $N = 5$; its actual electricity count is **$N = 117$** (the figure 5 was mistakenly duplicated from `Crow`).
2. **`Rat`** was mistakenly printed as $N = 24$; its actual electricity count is **$N = 305$**.
3. **`Mouse`** ($N = 7$ electricity buildings) was **entirely omitted** from the donor site list.
4. **`Tiger`** ($N = 112$) was erroneously listed as a donor campus; **no site named "Tiger" exists in the BDG2 dataset**. (The difference between Cockatoo's actual count 117 and Crow's count 5 is $117 - 5 = 112$, which was mislabeled as a phantom site "Tiger").

When the 15 true donor sites are summed using their actual empirical electricity counts ($92 + 117 + 5 + 106 + 137 + 74 + 152 + 146 + 13 + 7 + 45 + 305 + 9 + 19 + 36$), the total is **exactly 1,263 donor buildings**. Combined with the **315 target buildings**, the total is **exactly 1,578 electricity buildings**.

---

### Item-by-Item Audit Findings

#### 1. Exact Number of Unique Buildings in Metadata
- **Count:** **1,636 buildings**
- **Source File:** `metadata.csv` (272,024 bytes)
- **Column Names:** `building_id`
- **Filtering Rules:** None (all records evaluated).
- **Calculation Method:** `df_meta['building_id'].nunique()` = `1,636` rows with 0 duplicates (`df_meta['building_id'].duplicated().sum() == 0`).

---

#### 2. Exact Number of Unique Buildings with Electricity Meter Data (`meter == 0`)
- **Count:** **1,578 buildings**
- **Source Files & Cross-Validation:**
  - **Source A (`metadata.csv`):** Column `electricity == 'Yes'` yields exactly **1,578 buildings** (the remaining 58 buildings have `electricity` as `NaN` and only possess non-electric meters such as gas, steam, water, or solar).
  - **Source B (`electricity_cleaned.csv`):** 174,977,911 bytes; column header parsing reveals exactly 1 `timestamp` column and **1,578 building columns**.
- **Filtering Rules:** `df_meta['electricity'] == 'Yes'`; columns in `electricity_cleaned.csv` excluding `timestamp`.
- **Calculation Method:** `(df_meta['electricity'] == 'Yes').sum()` = 1,578; `len(header) - 1` = 1,578. Bidirectional set difference `set(elec_meta['building_id']) ^ set(header[1:])` is empty (`0` mismatched IDs).

---

#### 3. Exact Number of Electricity Buildings at Each of the 19 Sites

- **Source File:** `metadata.csv` cross-referenced with `electricity_cleaned.csv`
- **Column Names:** `site_id`, `building_id`, `electricity`
- **Filtering Rules:** `df_meta['electricity'] == 'Yes'` (verified identical to column presence in `electricity_cleaned.csv`).
- **Calculation Method:** `df_meta[df_meta['electricity'] == 'Yes'].groupby('site_id')['building_id'].count()`

| # | Site ID | Total Buildings in Metadata | Non-Electric Buildings (`electricity == NaN`) | **Actual Electricity Buildings** (`in electricity_cleaned.csv`) | Section 3.1 Printed Count | Reconciliation Note |
| :-: | :--- | :---: | :---: | :---: | :---: | :--- |
| 1 | **Bear** | 92 | 0 | **92** | 92 | Exact match. |
| 2 | **Bobcat** *(Target)* | 36 | 1 | **35** | 35 | Exact match (`Bobcat_education_Russell` has no electric meter). |
| 3 | **Bull** *(Target)* | 124 | 1 | **123** | 123 | Exact match (`Bull_education_Norma` has no electric meter). |
| 4 | **Cockatoo** | 124 | 7 | **117** | 5 | **Error in Section 3.1** (printed 5; actual is 117). |
| 5 | **Crow** | 5 | 0 | **5** | 5 | Exact match. |
| 6 | **Eagle** | 106 | 0 | **106** | 106 | Exact match. |
| 7 | **Fox** | 137 | 0 | **137** | 137 | Exact match. |
| 8 | **Gator** | 74 | 0 | **74** | 74 | Exact match. |
| 9 | **Hog** | 163 | 11 | **152** | 152 | Exact match (11 non-electric buildings). |
| 10 | **Lamb** | 147 | 1 | **146** | 146 | Exact match (1 non-electric building). |
| 11 | **Moose** | 15 | 2 | **13** | 13 | Exact match (2 non-electric buildings). |
| 12 | **Mouse** | 7 | 0 | **7** | *Omitted* | **Error in Section 3.1** (Mouse was omitted). |
| 13 | **Panther** *(Target)* | 136 | 31 | **105** | 105 | Exact match (31 non-electric buildings). |
| 14 | **Peacock** | 47 | 2 | **45** | 45 | Exact match (2 non-electric buildings). |
| 15 | **Rat** | 305 | 0 | **305** | 24 | **Error in Section 3.1** (printed 24; actual is 305). |
| 16 | **Robin** *(Target)* | 52 | 0 | **52** | 52 | Exact match. |
| 17 | **Shrew** | 9 | 0 | **9** | 9 | Exact match. |
| 18 | **Swan** | 21 | 2 | **19** | 19 | Exact match (2 non-electric buildings). |
| 19 | **Wolf** | 36 | 0 | **36** | 36 | Exact match. |
| — | *Tiger* | 0 | 0 | **0** | 112 | **Error in Section 3.1** (Phantom site; does not exist in BDG2). |
| **Total** | **19 Sites** | **1,636** | **58** | **1,578** | — | — |

---

#### 4. Exact Target-Site Total for Bull, Panther, Robin, and Bobcat
- **Count:** **315 electricity buildings**
- **Source File:** `metadata.csv` / `electricity_cleaned.csv`
- **Column Names:** `site_id`, `electricity`
- **Filtering Rules:** `site_id.isin(['Bull', 'Panther', 'Robin', 'Bobcat']) & (electricity == 'Yes')`
- **Calculation Method:**  
  $$\text{Bull (123)} + \text{Panther (105)} + \text{Robin (52)} + \text{Bobcat (35)} = 315$$
- **Verification Status:** Exactly matches Section 3.1 and Section 4.3.

---

#### 5. Exact Donor-Site Total for the Remaining 15 Sites
- **Count:** **1,263 electricity buildings**
- **Source File:** `metadata.csv` / `electricity_cleaned.csv`
- **Column Names:** `site_id`, `electricity`
- **Filtering Rules:** `(~site_id.isin(['Bull', 'Panther', 'Robin', 'Bobcat'])) & (electricity == 'Yes')`
- **Calculation Method:**  
  Sum across the 15 donor sites:
  $$\begin{aligned}
  \text{Donor Total} &= 92 (\text{Bear}) + 117 (\text{Cockatoo}) + 5 (\text{Crow}) + 106 (\text{Eagle}) + 137 (\text{Fox}) \\
  &\quad + 74 (\text{Gator}) + 152 (\text{Hog}) + 146 (\text{Lamb}) + 13 (\text{Moose}) + 7 (\text{Mouse}) \\
  &\quad + 45 (\text{Peacock}) + 305 (\text{Rat}) + 9 (\text{Shrew}) + 19 (\text{Swan}) + 36 (\text{Wolf}) \\
  &= 1,263
  \end{aligned}$$
- **Verification Status:** Exactly matches the claimed donor denominator of 1,263.

---

#### 6. Number of Donor Buildings with Valid `primaryspaceusage`
- **Count:** **1,244 buildings**
- **Source File:** `metadata.csv`
- **Column Names:** `primaryspaceusage`, `site_id`, `electricity`, `sqm`
- **Filtering Rules:**
  - Donor electricity subset ($N = 1,263$).
  - Valid usage criteria: `primaryspaceusage.notna() & (primaryspaceusage.str.strip() != '')`.
- **Calculation Method:**  
  $$\text{Valid Usage Donors} = 1,263 - 19 (\text{invalid}) = 1,244$$
- **Subsequent Area Check:** All 1,244 donor buildings with valid `primaryspaceusage` also possess strictly positive, finite floor area (`sqm > 0`; 0 nulls, 0 non-positive).
- **Verification Status:** Exactly matches the Model B initial candidate pool denominator ($N = 1,244$) specified in Section 3.2 and Section 6.1.

---

#### 7. Swan Electricity Buildings and Missing `primaryspaceusage`
- **Total Swan Buildings in Metadata:** **21 buildings**
- **Swan Electricity Buildings:** **19 buildings** (`Swan_education_Sabrina` and `Swan_education_Sharon` do not have electric meters).
- **Missing / Empty / Whitespace-Only `primaryspaceusage`:** Exactly **19 out of 19 electricity buildings (100.0%)** have `primaryspaceusage` as `NaN`.
- **Source File:** `metadata.csv`
- **Column Names:** `site_id`, `electricity`, `primaryspaceusage`
- **Filtering Rules:** `(site_id == 'Swan') & (electricity == 'Yes')`
- **Calculation Method:** `swan_elec['primaryspaceusage'].isna().sum()` = 19; `swan_elec['primaryspaceusage'].value_counts(dropna=False)` contains exclusively `NaN: 19`.
- **Verification Status:** Confirms why all 19 Swan electricity buildings are included in Model A's initial donor pool (1,263) but excluded from Model B's initial pool (1,244).

---

#### 8. Data Integrity: Duplicates, Missing Site IDs, and Cross-File Matching
- **Duplicate Building IDs in `metadata.csv`:** **0** (`df_meta['building_id'].duplicated().sum() == 0`).
- **Missing or Empty Site IDs in `metadata.csv`:** **0** (`df_meta['site_id'].isna().sum() == 0` and no whitespace-only strings).
- **Duplicate Building Columns in `electricity_cleaned.csv`:** **0** (`len(header[1:]) == len(set(header[1:]))`).
- **Unmatched Buildings:**
  - Buildings in `electricity_cleaned.csv` header not present in `metadata.csv`: **0** (`set(header[1:]) - set(df_meta['building_id']) == set()`).
  - Buildings with `electricity == 'Yes'` in `metadata.csv` not present in `electricity_cleaned.csv`: **0** (`set(elec_meta['building_id']) - set(header[1:]) == set()`).
- **Cross-File Match Rate:** **100.0% (1,578 out of 1,578 meters match bidirectionally).**

---

### Audit Verdict and Recommended Correction for Section 3.1

The underlying dataset and the protocol's high-level denominators ($1,578$ total, $315$ target, $1,263$ donor, and $1,244$ Model B donor pool) are **completely verified and mathematically sound**.

To eliminate the contradiction identified in the prompt, Section 3.1's donor site enumeration should be corrected in the protocol document (when editing is next authorized) to reflect the true dataset inventory:
> **Corrected Section 3.1 Donor Sites (15 Campuses, 1,263 Electricity Buildings Total):**  
> `Bear` ($N = 92$), `Cockatoo` ($N = 117$), `Crow` ($N = 5$), `Eagle` ($N = 106$), `Fox` ($N = 137$), `Gator` ($N = 74$), `Hog` ($N = 152$), `Lamb` ($N = 146$), `Moose` ($N = 13$), `Mouse` ($N = 7$), `Peacock` ($N = 45$), `Rat` ($N = 305$), `Shrew` ($N = 9$), `Swan` ($N = 19$), `Wolf` ($N = 36$).

*Note: In accordance with your instructions, no project files or protocol documents were edited during this read-only audit, and the implementation halt remains strictly in force.*