# PROJECT HANDOVER & ONBOARDING GUIDE

**Project Title:** Cold-Start Energy Forecasting for New Buildings  
**Academic Context:** B.Tech Computer Science & Engineering (AI / ML) CA1  
**Current Governance State:** Consolidated Experimental Protocol Version 1.7  
**Implementation State:** **STRICTLY HALTED** (Protocol Specification & Audit Consolidation Only)  
**Latest Git Commit:** `b3c29716db894ae0603781fe8798235c27fd5b22` (Branch: `main`)  
**Repository Working Path:** `c:\Users\Hp\OneDrive\Desktop\cold-start-energy-forecasting`

---

## 1. CRITICAL NOTICE FOR INCOMING DEVELOPERS / AI AGENTS

> [!IMPORTANT]
> **CODE IMPLEMENTATION IS STRICTLY HALTED.**
> 
> - **DO NOT** train models, execute forecasting loops, generate predictions, or compute evaluation metrics.
> - **DO NOT** edit `documentation/consolidated_experimental_protocol_v1.7.md`.
> - **DO NOT** create or ratify Protocol Version 1.8 autonomously.
> - **DO NOT** commit or push any changes to Git.
> - **DO NOT** calculate Model B seasonal donor counts or export the 315-row building eligibility roster until formal written authorization is granted.
> - **GOVERNANCE RULE:** No code implementation or methodology changes are authorized until **BOTH Member 1 and Member 2 have provided explicit written sign-off** on the same final protocol version.

---

## 2. Project Handover Package Directory Structure

All historical evidence, audits, correction registers, and status documents are organized in `project_handover/`:

```text
project_handover/
├── 01_protocol/
│   └── consolidated_experimental_protocol_v1.7.md      # Full unabridged text of Protocol Version 1.7
├── 02_dataset_audits/
│   ├── dataset_audit_1.md                              # BDG2 Dataset Inventory & Site Reconciliation
│   ├── dataset_audit_2.md                              # Target Usage, Reading Validity, Timestamps, Cohorts
│   └── dataset_audit_3.md                              # Raw Numeric Parsing & Zero-Value Provenance
├── 03_additional_audits/
│   ├── model_a_seasonal_eligibility_audit.md           # Model A Seasonal Donor Eligibility Verification
│   └── source_file_provenance_verification.md          # SHA-256 Hashes & Upstream Git-LFS Provenance
├── 04_correction_register/
│   └── protocol_v1.8_correction_register.md            # Comprehensive itemized correction register for V1.8
└── 05_project_status/
    ├── project_status_and_decisions.md                 # Complete methodology, architecture, and status log
    ├── pending_member_2_signoff.md                     # Checklist of 11 items awaiting Member 2 approval
    └── README_HANDOVER.md                              # Master onboarding document (this file)
```

---

## 3. Description of Handover Documents

1. **`01_protocol/consolidated_experimental_protocol_v1.7.md`:**  
   The authoritative, unedited text of Consolidated Experimental Protocol Version 1.7 (50,639 bytes, SHA-256: `1e3c23ed...`). Contains the ratified mid-season Monday origins, 95% calibration completeness thresholds, Model A/B mathematical specifications, Wilcoxon/bootstrap configurations, and 16-test multiple-testing corrections.
2. **`02_dataset_audits/dataset_audit_1.md`:**  
   Reconciliation of the 1,578 electricity buildings (315 target, 1,263 donor). Resolves the Section 3.1 drafting error (975 vs 1,263). Identifies 1,244 donors with valid space usage and confirms 19 Swan unassigned donors.
3. **`02_dataset_audits/dataset_audit_2.md`:**  
   Comprehensive audit of all 315 target buildings (100% valid usage, 100% positive floor area), reading matrix validity (25.2M positive readings, 2.47M empty fields, 0 zeros, 0 negative), continuous hourly timestamps (17,544 rows, 0 DST shifts), and independent verification of the Common Target Cohorts (Summer: 180, Autumn: 182, Winter: 274, Spring: 285).
4. **`02_dataset_audits/dataset_audit_3.md`:**  
   Strict token validation and zero-value provenance. Confirms empty fields represent unavailable observations without quality flags. Establishes raw-to-clean zero conversion across 1,038,324 audited cell pairs while formally bounding evidence against overclaiming complete upstream pipeline reverse-engineering.
5. **`03_additional_audits/model_a_seasonal_eligibility_audit.md`:**  
   Empirical calculation of seasonal Model A donor pool counts ($1,146; 1,138; 1,160; 1,161$), proving Gate 1 ($\ge 605/672$) is the sole binding constraint and showing that Swan buildings contribute only in Spring 2017.
6. **`03_additional_audits/source_file_provenance_verification.md`:**  
   Cryptographic SHA-256 verification of the BDG2 scratch files against upstream GitHub Git-LFS pointers. Transparently notes that historical byte identity across earlier audits is unproven because Audits 1–3 did not record checksums.
7. **`04_correction_register/protocol_v1.8_correction_register.md`:**  
   Itemized correction register mapping current V1.7 text, audit evidence, required corrections, and impact classifications (documentation-only vs model behavior). Includes all mandatory qualifications (missing-value semantics, Model A counts, Model B unresolved status, target eligibility, provenance).
8. **`05_project_status/project_status_and_decisions.md`:**  
   Deep technical overview of project objectives, dataset dimensions, site definitions, model formulations, evaluation metrics, statistical assumptions, and current project status.
9. **`05_project_status/pending_member_2_signoff.md`:**  
   The formal 11-item review and approval checklist submitted to Member 2 for written confirmation.

---

## 4. Current Project State & Accomplishments

- **Completed:**
  - Full dataset inventory and 19-site building count reconciliation.
  - Complete reading validity, missingness, and timestamp continuity audit across all 27.68M observation cells.
  - Empirical verification of the 4 seasonal Common Target Cohorts under restored origins and 95% calibration criteria.
  - Empirical verification of seasonal Model A donor pool counts across all 4 origins.
  - Cryptographic SHA-256 provenance verification against official BDG2 Git-LFS repositories.
  - Identification and cataloging of all typographical, rounding, and reference omissions in Protocol V1.7.
- **Unresolved / Pending:**
  - **Model B Seasonal Eligible Donor Counts:** Exact donor counts surviving all template and vector overlap gates across the 16 experimental conditions have not yet been audited.
  - **Dedicated 315-Row Building Eligibility Roster CSV:** The building-level boolean flag CSV has not been exported to disk.
  - **Member 2 Written Sign-Off:** Formal written approval of Protocol Version 1.7 / Version 1.8 has not yet been executed by Member 2.

---

## 5. Source Data File Paths & Hashes

The primary datasets reside in the local session scratch directory:
- **`electricity_cleaned.csv`:**
  - Path: `C:\Users\Hp\.gemini\antigravity\brain\392ec4f3-77ee-4425-9a60-5091ef024548\scratch\electricity_cleaned.csv`
  - Size: `174,977,911` bytes
  - SHA-256: `b6ffc9b4dfcefe5c753594730a08ae822b0d50fec6815abb8f185591e6c630a3`
- **`metadata.csv`:**
  - Path: `C:\Users\Hp\.gemini\antigravity\brain\392ec4f3-77ee-4425-9a60-5091ef024548\scratch\metadata.csv`
  - Size: `272,024` bytes
  - SHA-256: `992d0b29f24f96ad4332bc4dbb534b7bdd7dd2689aad093f94e93068ecddca02`

*(Note: The workspace folder `data/` does not currently contain these files. Any script accessing them should reference the verified scratch paths above.)*

---

## 6. Git Status & Repository Information

- **Working Directory:** `c:\Users\Hp\OneDrive\Desktop\cold-start-energy-forecasting`
- **Current Branch:** `main`
- **Latest Commit:** `b3c29716db894ae0603781fe8798235c27fd5b22`
- **Commit Author:** `kashish <kashishjain16263@gmail.com>`
- **Commit Date:** `Mon Nov 2 09:30:45 2026 +0530`
- **Commit Subject:** `Initial project documentation and configuration`
- **Git State:** Clean working tree with remote origin/main. Untracked folders: `documentation/`, `partner_review_package/`, and `project_handover/`. Zero files staged, committed, or pushed.

---

## 7. Immediate Next Steps for the Project

1. Present `project_handover/` to Member 2.
2. Review `pending_member_2_signoff.md` and secure written approval on the 11 sign-off items.
3. Once Member 2 confirms, draft Consolidated Experimental Protocol Version 1.8 following `protocol_v1.8_correction_register.md`.
4. After formal dual ratification of Version 1.8, lift the implementation halt and authorize Stage 1 code development.
