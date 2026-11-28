# Building Data Genome Project 2 (BDG2) Dataset

This directory contains the two unmodified benchmark input files used by the Cold-Start Energy Forecasting pipeline:

1. **`electricity_cleaned.csv`** (`174,977,911` bytes, `17,544` hourly rows $\times$ `1,579` columns, `2016-01-01 00:00:00` to `2017-12-31 23:00:00`, stored via Git LFS)
   - **SHA-256:** `b6ffc9b4dfcefe5c753594730a08ae822b0d50fec6815abb8f185591e6c630a3`
2. **`metadata.csv`** (`272,024` bytes, `1,636` building rows $\times$ `32` columns, stored as a standard Git file)
   - **SHA-256:** `992d0b29f24f96ad4332bc4dbb534b7bdd7dd2689aad093f94e93068ecddca02`

Both files are **byte-for-byte unmodified copies** retrieved from the official upstream BUDS Lab GitHub repository.

---

## Upstream Source & Citation

- **Upstream GitHub Repository:** https://github.com/buds-lab/building-data-genome-project-2 (`master` branch)
- **Zenodo v1.0 Archive DOI:** `10.5281/zenodo.3887306` (https://zenodo.org/records/3887306)
- **Required Attribution:**  
  Miller, C., Kathirgamanathan, A., Picchetti, B., et al. (2020). *The Building Data Genome Project 2, energy meter data from the ASHRAE Great Energy Predictor III competition.* Scientific Data, 7, 368. https://doi.org/10.1038/s41597-020-00712-x

---

## License Notice

- **Upstream GitHub Repository License (`CC BY-SA 4.0`):** Because `electricity_cleaned.csv` and `metadata.csv` were obtained directly from the upstream GitHub `master` branch governed by its `LICENSE` file, these files are redistributed under the **Creative Commons Attribution-ShareAlike 4.0 International (`CC BY-SA 4.0`)** license (https://creativecommons.org/licenses/by-sa/4.0/).
- **Zenodo v1.0 Metadata Note:** The Zenodo v1.0 record (`10.5281/zenodo.3887306`) lists `CC BY 4.0` in its record-level metadata. The stricter `CC BY-SA 4.0` notice from the upstream GitHub repository is retained here.

---

## Retrieving the LFS File After Cloning

```powershell
git lfs install
git lfs pull
```
