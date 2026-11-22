# GITHUB SUBMISSION READINESS CHECKLIST & REPOSITORY AUDIT
**Project Title:** Cold-Start Energy Forecasting for New Buildings  
**Academic Context:** B.Tech Computer Science & Engineering (AI / ML) — Continuous Assessment 1 (CA1)  
**Audit Timestamp:** 2026-11-22  
**Report Destination:** `project_handover/06_viva_preparation/final_submission_readiness.md`  
**Current Governance State:** Consolidated Experimental Protocol Version 1.7 (Active Benchmark) & Protocol Version 1.8 (Proposed Draft / Partner Review)  
**Implementation State:** Strictly Halted (Pre-Registration Specification & Empirical Audit Phase)

---

## 1. Executive Summary

This checklist provides a final, read-only technical audit of the repository to prepare for the upcoming GitHub submission deadline tomorrow morning. 

The audit evaluates:
1. The status and cryptographic integrity of all **19 intended academic handover files**.
2. Identification of **duplicate and redundant documents** that must be excluded to prevent repository bloat and evaluative confusion.
3. Verification of **`README.md` alignment** against the true empirical state of the project.
4. Inspection of **`.gitignore` rules**, identifying a critical loophole regarding root-level ZIP backups.
5. Verification of **Python runtime dependencies** extracted strictly from verified protocol specifications (without inventing extraneous libraries).
6. Comprehensive catalog of **inconsistencies between project documentation and the physical repository**.

---

## 2. All 19 Intended Academic Handover Files & Their Current Status

All 19 core academic artifacts reside under `project_handover/` across 6 structured subdirectories. Every file has been verified on disk, and its exact size, SHA-256 hash, and governance role are cataloged below:

| # | Relative Subdirectory & Filename | Size (Bytes) | SHA-256 Checksum (First 16 chars) | Governance & Submission Status |
| :---: | :--- | :---: | :---: | :--- |
| **1** | `01_protocol/consolidated_experimental_protocol_v1.7.md` | 50,639 | `1e3c23ed1a2ef87d...` | **RATIFIED BENCHMARK PROTOCOL.** Active official benchmark. Ready for submission. |
| **2** | `01_protocol/consolidated_experimental_protocol_v1.8_DRAFT.md` | 60,331 | `dcfb341adea5db26...` | **PROPOSED PROTOCOL DRAFT.** Reconciled V1.8 addendum; clearly marked `DRAFT — PENDING JOINT APPROVAL`. Ready for submission. |
| **3** | `02_dataset_audits/dataset_audit_1.md` | 10,398 | `ae909b3736b5544a...` | **FINAL EMPIRICAL AUDIT.** Census of 19 BDG2 sites, 1,263 donors, 315 targets, phantom `Tiger` expulsion. Ready for submission. |
| **4** | `02_dataset_audits/dataset_audit_2.md` | 13,614 | `0daec3f626d6f9f0...` | **FINAL EMPIRICAL AUDIT.** Target metadata completeness, 27.68M matrix cells, 921 passing cohort count. Ready for submission. |
| **5** | `02_dataset_audits/dataset_audit_3.md` | 11,547 | `6960768887d26478...` | **FINAL EMPIRICAL AUDIT.** Zero-value provenance (58,001 zeros converted upstream) and Level C boundary. Ready for submission. |
| **6** | `03_additional_audits/model_a_seasonal_eligibility_audit.md` | 13,851 | `53ebcff84362a0c4...` | **FINAL EMPIRICAL AUDIT.** Model A seasonal donor pool counts (1,146; 1,138; 1,160; 1,161). Ready for submission. |
| **7** | `03_additional_audits/source_file_provenance_verification.md` | 5,631 | `6a9169c6ed48bd3c...` | **FINAL PROVENANCE AUDIT.** Upstream Git-LFS SHA-256 verification of BDG2 meter and metadata CSVs. Ready for submission. |
| **8** | `04_correction_register/protocol_v1.8_correction_register.md` | 21,512 | `2d9e3c9c54748004...` | **FINAL TECHNICAL REGISTER.** Itemized changelog detailing V1.7 to V1.8 amendments. Ready for submission. |
| **9** | `05_project_status/README_HANDOVER.md` | 8,602 | `e26c5d6371f23487...` | **MASTER GOVERNANCE NOTICE.** Onboarding guide documenting strict implementation halt. Ready for submission. |
| **10** | `05_project_status/member_2_v1.8_decision_record.md` | 17,457 | `e80841aec3950402...` | **FORMAL DECISION RECORD.** Member 2 review documenting DEC-01 to DEC-05 status. Ready for submission. |
| **11** | `05_project_status/pending_member_2_signoff.md` | 7,511 | `291f64cbdd76ac15...` | **HISTORICAL CHECKLIST.** Initial 11-item review checklist submitted to Member 2. Ready for submission. |
| **12** | `05_project_status/project_status_and_decisions.md` | 15,656 | `918143469064323e...` | **TECHNICAL STATUS LOG.** Architecture, mathematical definitions, and milestone log. Ready for submission. |
| **13** | `05_project_status/v1.8_clarification_audit.md` | 27,428 | `0674f6b37949efa9...` | **TECHNICAL ADDENDUM.** Clarifications on 9-column predictions and 18-column roster schemas. Ready for submission. |
| **14** | `05_project_status/v1.8_final_reconciliation_audit.md` | 34,087 | `d8fb6f1ea214ab79...` | **RECONCILIATION AUDIT.** Rigorous resolution of null semantics, populations, and edge cases. Ready for submission. |
| **15** | `05_project_status/v1.8_interface_consistency_audit.md` | 43,061 | `e4ee5cb16a19eecc...` | **CONSISTENCY AUDIT.** 10-point audit enforcing Wilcoxon, bootstrap, and BH monotonicity. Ready for submission. |
| **16** | `05_project_status/v1.8_interface_specification_addendum.md` | 26,883 | `5f44161b50889946...` | **SPECIFICATION ADDENDUM.** Output CSV schemas and 4-tier metric hierarchy. Ready for submission. |
| **17** | `06_viva_preparation/github_submission_audit.md` | 20,723 | `fb445f58f91282fb...` | **SUBMISSION AUDIT.** Repository census, exclusion analysis, and upload staging plan. Ready for submission. |
| **18** | `06_viva_preparation/project_viva_guide.md` | 56,628 | `b8ee6ccfe4213743...` | **CORRECTED VIVA GUIDE.** 50-question oral defense guide with audited corrections applied. Ready for submission. |
| **19** | `06_viva_preparation/viva_guide_accuracy_audit.md` | 25,534 | `ec65486c515930f7...` | **ACCURACY AUDIT REPORT.** Itemized technical audit of viva guide against baseline protocols. Ready for submission. |

---

## 3. Duplicate Documents That Should Be Excluded

The working directory contains multiple redundant duplicates created during previous review cycles and partner handovers. Committing duplicate files causes confusion regarding which document is authoritative and increases maintenance burden.

### Inventory of Redundant Files to Exclude:

1. **`project_handover_backup.zip` (60,769 bytes):**
   - *Location:* Project root.
   - *Nature:* Binary zip archive backing up `project_handover/`.
   - *Recommendation:* **DO NOT UPLOAD.** Binary archives violate Git repository best practices, bloat history, and duplicate tracked Markdown files.
2. **`V1.8_PARTNER_REVIEW.md` (60,331 bytes, SHA-256: `dcfb341a...`):**
   - *Location:* Project root.
   - *Nature:* Byte-for-byte duplicate of `project_handover/01_protocol/consolidated_experimental_protocol_v1.8_DRAFT.md`.
   - *Recommendation:* **EXCLUDE FROM STAGING.** Created solely for external partner sharing. Protocol V1.8 Draft belongs properly inside `project_handover/01_protocol/`.
3. **`documentation/consolidated_experimental_protocol_v1.7.md` (50,639 bytes, SHA-256: `1e3c23ed...`):**
   - *Location:* `documentation/`
   - *Nature:* Byte-for-byte duplicate mirror of `project_handover/01_protocol/consolidated_experimental_protocol_v1.7.md`.
   - *Recommendation:* **EXCLUDE FROM STAGING.** Consolidate all protocol versions under `project_handover/01_protocol/`.
4. **`partner_review_package/` (4 files, 86,198 bytes total):**
   - `01_experimental_protocol_v1.7.md` (50,639 bytes) — Duplicate of Protocol V1.7.
   - `02_dataset_audit_1.txt` (10,398 bytes) — Plain-text duplicate of `dataset_audit_1.md`.
   - `03_dataset_audit_2.txt` (13,614 bytes) — Plain-text duplicate of `dataset_audit_2.md`.
   - `04_dataset_audit_3.txt` (11,547 bytes) — Plain-text duplicate of `dataset_audit_3.md`.
   - *Recommendation:* **EXCLUDE FROM STAGING.** These were plain-text packaging files generated for external partner handoff. The canonical Markdown files in `project_handover/` supersede them completely.

---

## 4. Evaluation of Root `README.md` Accuracy

An audit of the tracked root [`README.md`](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/README.md) (commit `b3c2971`) demonstrates that it is **significantly outdated and misaligned** with the current accomplishments of the repository:

### Detailed Discrepancies in `README.md`:

| `README.md` Section | Current Text in File | Actual State in Repository | Verdict |
| :--- | :--- | :--- | :---: |
| **Section 1: Problem Statement** | Accurately explains cold-start forecasting challenges in newly metered buildings. | Aligns with Protocol §1.1. Missing explicit mention of the 168h forecast horizon and 4 calibration horizons ($24, 72, 168, 336\text{h}$). | **Partially Accurate** |
| **Section 2: Planned Methodology** | High-level summary of Model A and Model B. | Omits exact mathematical formulations, diurnal normalization, 3-component composite distance ($0.50/0.25/0.25$), Pearson shape correlation, and unweighted Top-5 ensemble. | **Under-specified** |
| **Section 3: Evaluation Strategy** | Mentions MAE and RMSE across multiple history lengths. | Omits nMAE, two-sided Wilcoxon signed-rank test (`zero_method='wilcox'`), building-level block bootstrap ($B=1,000$), and Benjamini-Hochberg FDR control across 16 conditions. | **Incomplete** |
| **Section 4: Dataset Source & Status** | *"BDG2 is currently under evaluation as a candidate dataset. Its public availability, completeness, licensing terms, and suitability... are still being verified."* | **CRITICALLY OUTDATED.** BDG2 has been completely audited across 3 dataset audits, verified against upstream Git-LFS SHA-256 hashes, and partitioned into 4 target sites (315 meters) and 15 donor sites (1,263 meters). | **INACCURATE** |
| **Section 5: Project Structure** | Shows planned `src/` directory and `requirements.txt [Pending]`. | Fails to document the completed `project_handover/` directory holding the 19 core academic artifacts. | **Outdated** |
| **Section 6 & 7: Setup & Execution** | Outlines generic virtual environment commands citing `requirements.txt`. | `requirements.txt` is missing; code execution commands are listed as pending without explaining the pre-registration hold. | **Incomplete** |

---

## 5. Inspection of `.gitignore` Rules: The ZIP Backup Vulnerability

A forensic inspection of the tracked [`.gitignore`](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/.gitignore) reveals a critical configuration gap:

### Current `.gitignore` Line 55:
```gitignore
data/*.zip
```

### The Vulnerability:
- `.gitignore` specifically restricts ZIP exclusion to the path pattern `data/*.zip`.
- **Root-level ZIP files are NOT excluded.**
- As a consequence, `project_handover_backup.zip` is currently reported by Git as an untracked file (`?? project_handover_backup.zip`).
- If a developer or student executes `git add .` or `git add -A`, **this 60.7 KB binary archive will be staged and permanently committed into the Git repository history**.

### Required Action:
Update `.gitignore` to add global archive patterns:
```gitignore
# Archive & backup files
*.zip
*.tar.gz
project_handover_backup.zip
```

---

## 6. Dependency Documentation Prepared from Verified Source Files

In accordance with strict audit instructions, dependencies must be derived **exclusively from explicit imports and function namespaces verified across the protocol and audit documentation**, without inventing external or unverified packages (such as PyTorch, TensorFlow, Scikit-Learn, or Statsmodels, none of which are utilized in the core protocol).

### Verified Dependencies Across Source Documents:

1. **`numpy`:**
   - *Verified Invocations:*
     - `np.random.Generator(np.random.PCG64(42 + condition_index))` (Protocol V1.8 Draft §8.5, DEC-04).
     - `np.isfinite()`, `np.all()`, `np.nan` (Protocol V1.8 Draft §8.6).
   - *Recommended Version:* `numpy>=1.24.0` (required for modern `Generator` and `PCG64` bit-generator interfaces).
2. **`pandas`:**
   - *Verified Invocations:*
     - `pd.date_range(start=t0, periods=168, freq='1h')` (Protocol V1.8 Draft §8.6).
     - `pd.to_datetime()`, `df.groupby()`, `df.sort_values()`, `df.duplicated()` (Protocol V1.8 Draft §8.6).
     - Nullable dtypes and CSV RFC 4180 parsing (Dataset Audit 3).
   - *Recommended Version:* `pandas>=2.0.0` (required for modern nullable float/boolean handling).
3. **`scipy`:**
   - *Verified Invocations:*
     - `scipy.stats.wilcoxon(deltas, alternative='two-sided', zero_method='wilcox', correction=True, method='approx')` (Protocol V1.7 §7.4, V1.8 Draft §7.4).
   - *Recommended Version:* `scipy>=1.10.0` (required for robust asymptotic approximation parameterization).
4. **`pytest`:**
   - *Verified Invocations:*
     - Automated test runner for Phase 1 verification assertions (`VAL-PRED-1..7`, `VAL-METR-1..3`, `STAT-1..3`) specified in Protocol V1.8 Draft §8.6.
   - *Recommended Version:* `pytest>=7.3.0`.

### Proposed `requirements.txt` (Directly Derived from Documentation):
```text
# Cold-Start Energy Forecasting - Verified Core Dependencies
# Derived strictly from Protocol V1.7, Protocol V1.8 Draft, and Dataset Audits
numpy>=1.24.0
pandas>=2.0.0
scipy>=1.10.0
pytest>=7.3.0
```

---

## 7. Inconsistencies Between Documentation & Current Repository State

The audit identified six specific technical and structural inconsistencies between the written documentation and the physical state of the repository:

| # | Topic | Documentation Statement | Physical Repository State | Inconsistency Classification | Impact & Recommended Resolution |
| :---: | :--- | :--- | :--- | :---: | :--- |
| **1** | **Dataset Candidate Status** | `README.md` states BDG2 is *"currently under evaluation as a candidate dataset"* and completeness is *"still being verified"*. | Dataset Audits 1, 2, and 3 have completely verified BDG2, proven 1,578 building meters, 27.68M matrix cells, zero negative readings, and SHA-256 hashes. | **Major Inconsistency** | Update `README.md` to reflect completed dataset verification. |
| **2** | **Source Code & Test Harness** | `README.md` displays a planned `src/` directory; early status notes reference evaluation scripts. | Physical check confirms **neither `src/` nor `tests/` exists**. Implementation is strictly halted per `README_HANDOVER.md`. | **Governance Inconsistency** | Update `README.md` to clarify that CA1 is a **Pre-Registration Specification & Audit Milestone**, with code execution halted. |
| **3** | **ZIP Archive Exclusion** | `.gitignore` intends to exclude binary data files. | `.gitignore` specifies `data/*.zip`, leaving root-level `project_handover_backup.zip` exposed and untracked. | **Configuration Defect** | Add `*.zip` to `.gitignore` before staging. |
| **4** | **Redundant Root Files** | Root directory should ideally contain only master repository entry points. | `V1.8_PARTNER_REVIEW.md` and `project_handover_backup.zip` sit directly in the root directory. | **Structural Inconsistency** | Leave `V1.8_PARTNER_REVIEW.md` unstaged; exclude backup zip. |
| **5** | **Documentation Duplication** | `project_handover/` contains the full unabridged academic documentation. | `documentation/` and `partner_review_package/` contain duplicate copies of Protocol V1.7 and plain-text audits. | **Redundancy Inconsistency** | Exclude `documentation/` and `partner_review_package/` from Git staging to avoid public repository clutter. |
| **6** | **Missing Dependency Manifest** | `README.md` instructs users to run `pip install -r requirements.txt`. | `requirements.txt` does not exist in the working directory. | **File Absence** | Create `requirements.txt` containing the 4 verified packages before submission. |

---

## 8. Final Submission Action Plan (Pre-Upload Checklist)

Before executing Git commands for tomorrow morning's submission, complete the following sequence:

- [ ] **Step 1: Update `.gitignore`:** Add `*.zip`, `*.tar.gz`, and `project_handover_backup.zip` to `.gitignore`.
- [ ] **Step 2: Update `README.md`:** Harmonize root `README.md` with the completed audits, 921 passing cohort count, 19 handover artifacts, and implementation hold notice.
- [ ] **Step 3: Create `requirements.txt`:** Write the 4 verified dependencies (`numpy`, `pandas`, `scipy`, `pytest`).
- [ ] **Step 4: Create `LICENSE`:** Add standard MIT License for academic open-source transparency.
- [ ] **Step 5: Selective Staging:** Stage only:
  - `.gitignore`
  - `README.md`
  - `requirements.txt`
  - `LICENSE`
  - `project_handover/` (all 19 verified Markdown files)
- [ ] **Step 6: Verify Unstaged Exclusions:** Run `git status` and verify that `project_handover_backup.zip`, `V1.8_PARTNER_REVIEW.md`, `documentation/`, and `partner_review_package/` remain untracked / ignored.
- [ ] **Step 7: Final Pre-Commit Check:** Ensure zero claims of executed forecasting runs are present. Commit and push cleanly to `main`.
