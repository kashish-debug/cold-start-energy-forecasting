# Member 2 File Comparison Against Integration Repository

**Comparison Baseline:** `C:\Users\Hp\OneDrive\Desktop\cold-start-energy-forecasting-integration` & frozen 42-file snapshot (`C:\Users\Hp\OneDrive\Desktop\member2_comparison_package`)

| File Path | Member 2 Handover Version | Integration Repo Status | Classification | Technical Details |
| :--- | :--- | :--- | :---: | :--- |
| `src/models/model_b.py` | Protocol V1.7 Section 6 ($k\text{NN}, k=5$) | Identical (`8,689` bytes) | **IDENTICAL** | Exact match on template interpolation, 336h folding, distance weights, and tie-breaking. |
| `src/models/model_a.py` | Protocol V1.7 Section 5 (Global diurnal) | Identical (`2,919` bytes) | **IDENTICAL** | Exact match on donor eligibility ($\ge 605/672$), unit-mean normalization, and scaling. |
| `src/models/__init__.py` | Package init | Identical (`85` bytes) | **IDENTICAL** | Exact match. |
| `src/data/__init__.py` | Package init | Identical (`49` bytes) | **IDENTICAL** | Exact match. |
| `src/data/loader.py` | V1.8 compatibility prep (`utf-8-sig`, strict CSV/NaN/infinity/duplicate checks) | Modified (`8,652` bytes in repo) | **MODIFIED (Divergent)** | Member 2's version adds strict CSV validation (duplicate IDs, malformed/infinite floats, duplicate timestamps/headers), **but omits `get_electricity_building_ids()`** needed by `verify_roster.py` and `pipeline.py`. |
| `evaluation/verify_roster.py` | Pre-V1.8 V1.7 version (9-col `ROSTER_COLUMNS`, `evaluation/building_roster_eligibility.csv`, missing `import sys`) | Superseded by V1.8-aligned `verify_roster.py` (`8,082` bytes) | **OBSOLETE / SUPERSEDED** | Integration repo adds 18-col roster schema, electricity-only filtering (`315` target buildings), and `import sys`. |
| `evaluation/evaluator.py` | Pre-V1.8 V1.7 version (23-col `METRICS_COLUMNS` only) | Superseded by corrected V1.8-aligned `evaluator.py` (`31,387` bytes) | **OBSOLETE / SUPERSEDED** | Integration repo outputs 23-col V1.7 `evaluation/metrics.csv` + 12-col `outputs/metrics/metrics.csv` + 18-col `outputs/metrics/statistical_tests.csv` (with `wilcoxon_stat`) and fixes the duplicate-accumulation bug. |
| `tests/`, `src/pipeline.py`, `dashboard/app.py` | Not in inline paste | Present in integration repo | **MISSING FROM INLINE SET** | Included in full integration repo and 42-file snapshot. |
