# Member 2 Integration Decisions & Recommendations

| File / Component | Decision | Technical Reason |
| :--- | :---: | :--- |
| **`src/models/model_a.py`**, **`model_b.py`**, **`__init__.py`**, **`src/data/__init__.py`** | **RETAIN EXISTING** | Byte-for-byte identical between Member 2 handover and integration repo. |
| **`src/data/loader.py`** | **SELECTIVE MERGE RECOMMENDED (Deferred)** | Retain integration repo's `get_electricity_building_ids()` (required for 315-building electricity filtering). Member 2's strict CSV validation (UTF-8-SIG, duplicate `building_id`/timestamp/header rejection, infinity rejection) is valuable and can be safely merged in a post-submission patch without changing canonical outputs. |
| **`evaluation/verify_roster.py`** | **EXCLUDE OVERWRITE (Retain Integration Repo)** | Member 2's copy lacks `import sys`, electricity-only filtering, and the 18-column roster schema. |
| **`evaluation/evaluator.py`** | **EXCLUDE OVERWRITE (Retain Integration Repo)** | Integration repo copy produces both the 23-col V1.7 table and 18-col/12-col V1.8 tables, and includes the verified single-accumulation exact-zero fix (`W=6358.0`). |
| **`member2_source_transfer.zip`** | **BLOCKED (Verify if Provided)** | Archive not found on local disk; SHA-256 `E2DEA0244500218F67AF162420309F01A476968701455F987E92155821465B63` remains unverified until the `.zip` file is placed locally. |
