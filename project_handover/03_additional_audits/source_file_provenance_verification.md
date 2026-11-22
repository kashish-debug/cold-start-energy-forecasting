# READ-ONLY SOURCE-FILE PROVENANCE VERIFICATION

**Scope:** Cryptographic and execution-record provenance audit for the Model A seasonal donor eligibility files.  
**Restrictions Enforced:** Strictly read-only — no files created, modified, copied, moved, or renamed; no protocol edits; no Git or model operations.

---

## 1. Provenance Verification Summary Table

| Filename | Seasonal-Audit File Path | Computed SHA-256 & Size | Previous Audits (1, 2, 3) Path & Recorded Hash | Upstream BDG2 Git-LFS Pointer (`oid sha256`) | Final Provenance Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`electricity_cleaned.csv`** | `C:\Users\Hp\.gemini\antigravity\brain\392ec4f3-77ee-4425-9a60-5091ef024548\scratch\electricity_cleaned.csv` | `b6ffc9b4dfcefe5c753594730a08ae822b0d50fec6815abb8f185591e6c630a3`<br>(`174,977,911` bytes; `mtime`: `2026-11-04T15:40:58`) | **Path:** Identical scratch path in Audit 1 (Steps 912, 918), Audit 2 (Steps 926–927), and Audit 3 (Steps 943–944).<br>**Recorded Hash:** **NONE (not recorded in Audits 1, 2, or 3).** | `b6ffc9b4dfcefe5c753594730a08ae822b0d50fec6815abb8f185591e6c630a3`<br>(`174,977,911` bytes; fetched `2026-11-02`, Step 173) | **Upstream BDG2 Match: VERIFIED (SHA-256 exact match).**<br>**Cross-Audit Byte-Identity: UNPROVEN BY HASH** *(no hash logged during Audits 1–3; same path & pre-audit `mtime` only).* |
| **`metadata.csv`** | `C:\Users\Hp\.gemini\antigravity\brain\392ec4f3-77ee-4425-9a60-5091ef024548\scratch\metadata.csv` | `992d0b29f24f96ad4332bc4dbb534b7bdd7dd2689aad093f94e93068ecddca02`<br>(`272,024` bytes; `mtime`: `2026-11-02T10:35:40`) | **Path:** Identical scratch path in Audit 1 (Steps 912, 918) and Audit 2 (Step 924); referenced in Audit 3.<br>**Recorded Hash:** **NONE (not recorded in Audits 1, 2, or 3).** | `992d0b29f24f96ad4332bc4dbb534b7bdd7dd2689aad093f94e93068ecddca02`<br>(`272,024` bytes; fetched `2026-11-02`, Step 131) | **Upstream BDG2 Match: VERIFIED (SHA-256 exact match).**<br>**Cross-Audit Byte-Identity: UNPROVEN BY HASH** *(no hash logged during Audits 1–3; same path & pre-audit `mtime` only).* |

---

## 2. Detailed Provenance Evidence & Epistemic Boundaries

### A. Previous Audit Hash Status (Audits 1, 2, and 3)
- **Explicit Finding:** Neither the saved audit reports ([02_dataset_audit_1.txt](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/partner_review_package/02_dataset_audit_1.txt), [03_dataset_audit_2.txt](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/partner_review_package/03_dataset_audit_2.txt), [04_dataset_audit_3.txt](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/partner_review_package/04_dataset_audit_3.txt)) nor the execution scripts logged in `transcript_full.jsonl` (Steps 912, 918, 924, 926–927, 943–944) computed or recorded SHA-256, SHA-1, or MD5 hashes of either CSV file.
- **No Unfounded Byte-Identity Claim:** Because no audit-time hashes were recorded during Audits 1, 2, or 3, cryptographic byte-identity *between the seasonal audit and the earlier audit runs* **cannot be established by hash comparison**.
- **Available Circumstantial Continuity Evidence (Non-Cryptographic):**
  - Every audit (`Audit 1`, `Audit 2`, `Audit 3`, and the `Model A Seasonal Audit`) targeted the exact same absolute paths in `...\scratch\`.
  - Filesystem `mtime` values (`2026-11-02T10:35:40` for `metadata.csv`; `2026-11-04T15:40:58` for `electricity_cleaned.csv`) predate Audits 1, 2, and 3 (`2026-11-13` / `2026-11-17`), indicating no subsequent file modification timestamp on disk.

### B. Verification Against Intended Official BDG2 Source Files (Protocol V1.7)
- **Cryptographic Upstream Verification:** Both scratch files are **cryptographically verified byte-identical** to the official `buds-lab/building-data-genome-project-2` (`master` branch) Git-LFS objects referenced by Protocol V1.7 ([Lines 34–36](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/documentation/consolidated_experimental_protocol_v1.7.md#L34-L36)):
  1. **`electricity_cleaned.csv`:**
     - Upstream Git-LFS pointer fetched live on `2026-11-02` (Transcript Step 173 / `steps/171/content.md`) from `https://raw.githubusercontent.com/buds-lab/building-data-genome-project-2/master/data/meters/cleaned/electricity_cleaned.csv`: `oid sha256:b6ffc9b4dfcefe5c753594730a08ae822b0d50fec6815abb8f185591e6c630a3`, `size 174977911`.
     - Downloaded via HTTPS (`verify=True`) from `https://media.githubusercontent.com/media/buds-lab/building-data-genome-project-2/master/data/meters/cleaned/electricity_cleaned.csv` (`download_electricity_cleaned.py` / `resume_download.py`).
     - Computed local SHA-256 matches the upstream Git-LFS `oid sha256` across all 64 hexadecimal characters.
  2. **`metadata.csv`:**
     - Upstream Git-LFS pointer fetched live on `2026-11-02` (Transcript Step 131 / `steps/129/content.md`) from `https://raw.githubusercontent.com/buds-lab/building-data-genome-project-2/master/data/metadata/metadata.csv`: `oid sha256:992d0b29f24f96ad4332bc4dbb534b7bdd7dd2689aad093f94e93068ecddca02`, `size 272024`.
     - Downloaded via HTTPS from `https://media.githubusercontent.com/media/buds-lab/building-data-genome-project-2/master/data/metadata/metadata.csv` (Step 188).
     - Computed local SHA-256 matches the upstream Git-LFS `oid sha256` across all 64 hexadecimal characters.
- **Repository Location Note:** Neither file currently exists under `data/` in the project workspace; both reside exclusively in the session scratch directory and are recorded with their SHA-256 hashes here as the baseline reference going forward.