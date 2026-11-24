# DECISION RECORD: CONTROLLED LOCAL COMPLETION (MEMBER 2 UNRESPONSIVE)

**Document Reference:** DEC-REC-20261124-01  
**Date:** 24 November 2026, 20:30 IST  
**Author:** Member 1 (Lead Author & Integrator)  
**Authority:** Project Lead / Evaluator Authorization (Option A — Controlled Local Completion)  
**Status:** **RATIFIED FOR LOCAL COMPLETION — MEMBER 2 APPROVAL PENDING**

---

## 1. Executive Summary & Context

On 24 November 2026 (the final project deadline), Member 2 remained unreachable via established communication channels to execute joint ratification of Protocol Version 1.8. An audit of remote repository `origin/main` revealed that Member 2 had independently pushed commits (`d588237`..`e6976aa`) containing an uncoordinated pipeline run evaluated across 348 metadata candidates rather than the 315 electricity target cohort, omitting building-level metrics and utilizing legacy schemas.

To meet the project deadline without compromising scientific integrity or violating collaboration boundaries, the Project Lead formally authorized **Option A — Controlled Local Completion**:
1. Member 1 independently aligned the evaluator and pipeline implementation on the local integration branch (`integrate-remote-implementation`).
2. Member 2's pending sign-off on Protocol V1.8 is formally recorded; **no claim of joint ratification is made**.
3. All existing Member 2 remote contributions and branches were strictly preserved without overwriting, force-pushing, or resetting.
4. Canonical Protocol Version 1.7 remains strictly invariant (bit-for-bit preserved).

---

## 2. Governance Status & Attribution

- **Joint Ratification Status:** **NOT RATIFIED JOINTLY**. Protocol Version 1.8 represents an authoritative specification draft reconciled by Member 1 and executed under emergency deadline authorization.
- **Member 2 Status:** Formal written sign-off on Protocol V1.8 remains pending (`project_handover/05_project_status/pending_member_2_signoff.md`).
- **Attribution & Provenance:**
  - Member 2 is credited with the initial pipeline architecture, forecasting models, and foundational testing suite.
  - Member 1 is credited with protocol reconciliation, dataset auditing, electricity meter pre-filtering, 4-tier status hierarchy implementation, 12-column building-level metrics export, 18-column statistical tests schema, Wilcoxon $W$ preservation, paired timestamp-mask recalculation, and Section 8.6 validation suite execution.

---

## 3. Mandatory Safeguards & Compliance Audit

| Safeguard | Requirement | Audit Verification Result |
| :--- | :--- | :--- |
| **Branch Safety** | Do not push, force-push, or reset branches | **VERIFIED.** Zero remote push commands issued; `origin/main` remains at `e6976aa`. |
| **Backup Preservation** | Create working tree backup before modification | **VERIFIED.** Stored at `cold-start-backup-pre-execution_20261124_202337`. |
| **Protocol V1.7 Invariance** | Preserve V1.7 bit-for-bit | **VERIFIED.** SHA-256 `62b5e03f...` (CRLF) / `1e3c23ed...` (LF), 51,132 bytes. |
| **No Fabricated Data** | Run real experiment on verified BDG2 files | **VERIFIED.** Real BDG2 data ingested (SHA-256 `b6ffc9b4...`). 1,237,824 real predictions generated. |
| **Validation Assertions** | Run full Section 8.6 programmatic suite | **VERIFIED.** 100% of assertions passed with zero failures (`validate_v18_outputs.py`). |

---

## 4. Technical Deliverables Summary

1. **Building Eligibility Roster (`artifacts/eligibility/building_eligibility_roster.csv`):**
   - 1,260 rows $\times$ 18 columns. Admitted target cohort: exactly 921 instances.
   - SHA-256: `c7973e676281901304b6156071e085ce05ec750c1626940781faff1aa535d1ec`
2. **Hourly Predictions (`outputs/predictions/predictions.csv`):**
   - 1,237,824 rows $\times$ 9 columns. Exactly 168 rows per slice. Retained-NaN policy enforced.
   - SHA-256: `aa1cee65931cd7260b44e672a20cf85cdf3a4918a1a5800933d72c9d831e13d4`
3. **Building-Level Metrics (`outputs/metrics/metrics.csv`):**
   - 7,368 rows $\times$ 12 columns. Four-tier diagnostic status precedence enforced.
   - SHA-256: `8cdc26866874685152d49fd6f782e2f7a8bde62f8c0e62d5056ec44d7c7fad47`
4. **Condition Statistical Tests (`outputs/metrics/statistical_tests.csv`):**
   - 16 rows $\times$ 18 columns. Wilcoxon statistic $W$ preserved; common mask recalculation verified; macro nMAE denominator cohort harmonized.
   - SHA-256: `22372ccf7a38008a1d3b42fc5f3f230e58db91bbc82ecc33c5cd5b7859c7b5f5`

---

## 5. Sign-Off Statement

This record confirms that the controlled execution was performed strictly within documented bounds, preserving external collaborator contributions while achieving full methodological compliance with the highest standards of reproducible scientific research.
