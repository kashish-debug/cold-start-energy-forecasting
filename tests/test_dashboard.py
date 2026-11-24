import unittest

import numpy as np
import pandas as pd

from dashboard.app import (
    extract_building_metrics_summary,
    prepare_profile_comparison,
    resolve_existing_path,
)


class TestDashboardHelpers(unittest.TestCase):
    def _make_pred_slice(self, n_hours: int = 168, include_nan: bool = False) -> pd.DataFrame:
        rows = []
        for h in range(n_hours):
            ts = pd.Timestamp("2016-07-18 00:00:00") + pd.Timedelta(hours=h)
            act = np.nan if (include_nan and h < 5) else 100.0 + (h % 24)
            rows.append({
                "season": "Summer_2016",
                "forecast_start": "2016-07-18 00:00:00",
                "building_id": "Panther_test_1",
                "site_id": "Panther",
                "history_days": 1,
                "model": "Model A",
                "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
                "actual": act,
                "predicted": 95.0 + (h % 24),
            })
            rows.append({
                "season": "Summer_2016",
                "forecast_start": "2016-07-18 00:00:00",
                "building_id": "Panther_test_1",
                "site_id": "Panther",
                "history_days": 1,
                "model": "Model B",
                "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
                "actual": act,
                "predicted": 98.0 + (h % 24),
            })
        return pd.DataFrame(rows)

    def test_prepare_profile_comparison_168_hours(self):
        df_slice = self._make_pred_slice(168, include_nan=True)
        prof = prepare_profile_comparison(df_slice)
        self.assertEqual(len(prof), 168)
        self.assertEqual(list(prof.columns), ["Actual (kWh)", "Model A (kWh)", "Model B (kWh)"])
        self.assertTrue(pd.isna(prof["Actual (kWh)"].iloc[0]))
        self.assertAlmostEqual(prof["Model A (kWh)"].iloc[0], 95.0)
        self.assertAlmostEqual(prof["Model B (kWh)"].iloc[0], 98.0)

    def test_prepare_profile_comparison_empty(self):
        prof = prepare_profile_comparison(pd.DataFrame())
        self.assertTrue(prof.empty)
        self.assertEqual(list(prof.columns), ["Actual (kWh)", "Model A (kWh)", "Model B (kWh)"])

    def test_extract_building_metrics_from_canonical_table(self):
        df_slice = self._make_pred_slice(168)
        bldg_metrics = pd.DataFrame([
            {
                "season": "Summer_2016",
                "history_days": 1,
                "building_id": "Panther_test_1",
                "model": "Model A",
                "metric_status": "VALID",
                "valid_forecast_hours": 168,
                "mean_actual": 111.5,
                "mae": 5.0,
                "rmse": 5.0,
                "nmae": 5.0 / 111.5,
            },
            {
                "season": "Summer_2016",
                "history_days": 1,
                "building_id": "Panther_test_1",
                "model": "Model B",
                "metric_status": "VALID",
                "valid_forecast_hours": 168,
                "mean_actual": 111.5,
                "mae": 2.0,
                "rmse": 2.0,
                "nmae": 2.0 / 111.5,
            },
        ])
        res = extract_building_metrics_summary(bldg_metrics, df_slice, "Summer 2016", 1, "Panther_test_1")
        self.assertEqual(len(res), 2)
        self.assertAlmostEqual(res.loc[res["model"] == "Model A", "mae"].iloc[0], 5.0)
        self.assertAlmostEqual(res.loc[res["model"] == "Model B", "mae"].iloc[0], 2.0)

    def test_extract_building_metrics_insufficient_hours_no_fabrication(self):
        df_slice = self._make_pred_slice(100)  # < 135 valid hours
        res = extract_building_metrics_summary(None, df_slice, "Summer_2016", 1, "Panther_test_1")
        self.assertEqual(len(res), 2)
        self.assertTrue(all(res["metric_status"] == "INSUFFICIENT_FORECAST_COVERAGE"))
        self.assertTrue(res["mae"].isna().all())

    def test_resolve_existing_path_missing(self):
        self.assertIsNone(resolve_existing_path("nonexistent_a.csv", "nonexistent_b.csv"))


if __name__ == "__main__":
    unittest.main()
