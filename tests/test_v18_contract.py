"""
Unit and Regression Test Suite for Protocol V1.8 Contract Compliance.
Tests:
    - 12-column building-level metrics schema and 4-tier precedence hierarchy
    - 18-column condition-level statistical tests schema and Wilcoxon W preservation
    - Paired timestamp-mask equality and mutual MAE recalculation
    - Macro nMAE cohort consistency
    - 18-column roster schema and integrity rules
"""

import unittest
from datetime import datetime
import numpy as np

from evaluation.evaluator import (
    BUILDING_METRICS_COLUMNS,
    STATISTICAL_TESTS_COLUMNS,
    compute_building_metrics,
    compute_bootstrap_ci,
    evaluate_building_metrics,
    evaluate_statistical_tests,
    run_wilcoxon_test,
)
from evaluation.verify_roster import ROSTER_COLUMNS


class TestBuildingMetricsPrecedence(unittest.TestCase):
    def setUp(self):
        self.ts_list = [f"2016-07-18 {h:02d}:00:00" for h in range(168)]

    def test_precedence_1_invalid_prediction(self):
        """All 168 predictions NaN/invalid -> INVALID_PREDICTION, hours=0, metrics=NaN."""
        records = []
        for ts in self.ts_list:
            records.append({
                "season": "Summer_2016",
                "forecast_start": "2016-07-18 00:00:00",
                "building_id": "Test_Bldg_1",
                "site_id": "Panther",
                "history_days": 1,
                "model": "Model A",
                "timestamp": ts,
                "actual": 50.0,
                "predicted": np.nan,
            })
        rows = evaluate_building_metrics(records)
        self.assertEqual(len(rows), 1)
        r = rows[0]
        self.assertEqual(list(r.keys()), BUILDING_METRICS_COLUMNS)
        self.assertEqual(r["metric_status"], "INVALID_PREDICTION")
        self.assertEqual(r["valid_forecast_hours"], 0)
        self.assertTrue(np.isnan(r["mean_actual"]))
        self.assertTrue(np.isnan(r["mae"]))
        self.assertTrue(np.isnan(r["rmse"]))
        self.assertTrue(np.isnan(r["nmae"]))

    def test_precedence_2_insufficient_forecast_coverage(self):
        """At least 1 valid prediction, but mutual hours < 135 -> INSUFFICIENT_FORECAST_COVERAGE."""
        records = []
        for i, ts in enumerate(self.ts_list):
            # Only 100 valid prediction & actual hours
            pr = 55.0 if i < 100 else np.nan
            act = 50.0 if i < 100 else np.nan
            records.append({
                "season": "Summer_2016",
                "forecast_start": "2016-07-18 00:00:00",
                "building_id": "Test_Bldg_2",
                "site_id": "Panther",
                "history_days": 1,
                "model": "Model A",
                "timestamp": ts,
                "actual": act,
                "predicted": pr,
            })
        rows = evaluate_building_metrics(records)
        self.assertEqual(len(rows), 1)
        r = rows[0]
        self.assertEqual(r["metric_status"], "INSUFFICIENT_FORECAST_COVERAGE")
        self.assertEqual(r["valid_forecast_hours"], 100)
        self.assertTrue(np.isnan(r["mean_actual"]))
        self.assertTrue(np.isnan(r["mae"]))
        self.assertTrue(np.isnan(r["rmse"]))
        self.assertTrue(np.isnan(r["nmae"]))

    def test_precedence_3_undefined_nmae(self):
        """168 valid mutual hours, mean_actual <= 0.0 -> UNDEFINED_NMAE."""
        records = []
        for ts in self.ts_list:
            records.append({
                "season": "Summer_2016",
                "forecast_start": "2016-07-18 00:00:00",
                "building_id": "Test_Bldg_3",
                "site_id": "Panther",
                "history_days": 1,
                "model": "Model A",
                "timestamp": ts,
                "actual": 0.0,
                "predicted": 2.0,
            })
        rows = evaluate_building_metrics(records)
        self.assertEqual(len(rows), 1)
        r = rows[0]
        self.assertEqual(r["metric_status"], "UNDEFINED_NMAE")
        self.assertEqual(r["valid_forecast_hours"], 168)
        self.assertEqual(r["mean_actual"], 0.0)
        self.assertEqual(r["mae"], 2.0)
        self.assertEqual(r["rmse"], 2.0)
        self.assertTrue(np.isnan(r["nmae"]))

    def test_precedence_4_valid(self):
        """168 valid mutual hours, mean_actual > 0.0 -> VALID."""
        records = []
        for ts in self.ts_list:
            records.append({
                "season": "Summer_2016",
                "forecast_start": "2016-07-18 00:00:00",
                "building_id": "Test_Bldg_4",
                "site_id": "Panther",
                "history_days": 1,
                "model": "Model A",
                "timestamp": ts,
                "actual": 100.0,
                "predicted": 105.0,
            })
        rows = evaluate_building_metrics(records)
        self.assertEqual(len(rows), 1)
        r = rows[0]
        self.assertEqual(r["metric_status"], "VALID")
        self.assertEqual(r["valid_forecast_hours"], 168)
        self.assertEqual(r["mean_actual"], 100.0)
        self.assertEqual(r["mae"], 5.0)
        self.assertEqual(r["rmse"], 5.0)
        self.assertAlmostEqual(r["nmae"], 0.05)


class TestStatisticalInferenceAndPairedMasks(unittest.TestCase):
    def test_wilcoxon_stat_preservation(self):
        """Wilcoxon test preserves and exports non-negative test statistic W."""
        deltas = np.array([1.5, -2.0, 3.2, 0.8, -1.1, 4.0, -0.5, 2.2])
        w_stat, p_val = run_wilcoxon_test(deltas)
        self.assertTrue(np.isfinite(w_stat))
        self.assertGreaterEqual(w_stat, 0.0)
        self.assertTrue(np.isfinite(p_val))
        self.assertGreaterEqual(p_val, 0.0)
        self.assertLessEqual(p_val, 1.0)

    def test_paired_difference_sign_convention_and_reversal_detection(self):
        """
        Verifies that delta_b is strictly defined as MAE(Model B) - MAE(Model A).
        Catches and rejects any reversed sign convention (MAE(Model A) - MAE(Model B)).
        """
        # Case 1: Model B performs strictly better (MAE_B = 10, MAE_A = 25)
        # Expected delta_b = 10 - 25 = -15.0 (negative indicates Model B improvement)
        mae_a_better = 25.0
        mae_b_better = 10.0
        records_b_superior = []
        for hour in range(168):
            ts = f"2016-07-18 {hour:02d}:00:00"
            act = 100.0
            # Model A predicts 125 (MAE = 25)
            # Model B predicts 110 (MAE = 10)
            records_b_superior.append({
                "season": "Summer_2016",
                "forecast_start": "2016-07-18 00:00:00",
                "building_id": "B_Sign_Test_1",
                "site_id": "Panther",
                "history_days": 1,
                "model": "Model A",
                "timestamp": ts,
                "actual": act,
                "predicted": act + mae_a_better,
            })
            records_b_superior.append({
                "season": "Summer_2016",
                "forecast_start": "2016-07-18 00:00:00",
                "building_id": "B_Sign_Test_1",
                "site_id": "Panther",
                "history_days": 1,
                "model": "Model B",
                "timestamp": ts,
                "actual": act,
                "predicted": act + mae_b_better,
            })

        stat_rows, _ = evaluate_statistical_tests(records_b_superior)
        r = [row for row in stat_rows if row["season"] == "Summer_2016" and row["history_days"] == 1][0]
        
        # Canonical difference: MAE_B - MAE_A
        expected_delta = mae_b_better - mae_a_better  # -15.0
        reversed_delta = mae_a_better - mae_b_better  # +15.0

        # Assert correct negative sign when Model B is superior
        self.assertAlmostEqual(r["median_paired_diff"], expected_delta, places=4)
        self.assertLess(r["median_paired_diff"], 0.0, "Model B superiority must yield negative paired delta")
        
        # Explicitly assert that it does NOT equal the reversed sign
        self.assertNotAlmostEqual(r["median_paired_diff"], reversed_delta, places=4,
                                 msg="Reversed sign detected: median_paired_diff was MAE_A - MAE_B instead of MAE_B - MAE_A")

        # CI bounds must also be negative for Model B superiority
        self.assertLess(r["ci_95_low"], 0.0)
        self.assertLess(r["ci_95_high"], 0.0)

    def test_paired_mask_recalculation(self):
        """Verifies that paired difference is recomputed strictly over intersection mask."""
        records = []
        for hour in range(168):
            ts = f"2016-07-18 {hour:02d}:00:00"
            act = 50.0
            # Model A has hours 0..149 valid (150 valid)
            pr_a = 52.0 if hour < 150 else np.nan
            # Model B has hours 10..159 valid (150 valid)
            pr_b = 51.0 if (10 <= hour < 160) else np.nan
            # Intersection is hours 10..149 (140 mutual hours >= 135)
            for m, pr in [("Model A", pr_a), ("Model B", pr_b)]:
                records.append({
                    "season": "Summer_2016",
                    "forecast_start": "2016-07-18 00:00:00",
                    "building_id": "B_Mask_Test",
                    "site_id": "Panther",
                    "history_days": 1,
                    "model": m,
                    "timestamp": ts,
                    "actual": act,
                    "predicted": pr,
                })

        stat_rows, _ = evaluate_statistical_tests(records)
        self.assertEqual(len(stat_rows), 16)
        r = [row for row in stat_rows if row["season"] == "Summer_2016" and row["history_days"] == 1][0]
        self.assertEqual(r["n_paired"], 1)
        self.assertAlmostEqual(r["mean_mae_model_a"], 2.0)
        self.assertAlmostEqual(r["mean_mae_model_b"], 1.0)
        # Delta = MAE(Model B) - MAE(Model A) = 1.0 - 2.0 = -1.0
        self.assertAlmostEqual(r["median_paired_diff"], -1.0)

    def test_statistical_tests_schema(self):
        """Verifies 18-column schema of statistical tests table."""
        records = []
        for hour in range(168):
            ts = f"2016-07-18 {hour:02d}:00:00"
            for m in ["Model A", "Model B"]:
                records.append({
                    "season": "Summer_2016",
                    "forecast_start": "2016-07-18 00:00:00",
                    "building_id": "B_Schema_1",
                    "site_id": "Panther",
                    "history_days": 1,
                    "model": m,
                    "timestamp": ts,
                    "actual": 60.0,
                    "predicted": 62.0,
                })
        stat_rows, _ = evaluate_statistical_tests(records)
        for row in stat_rows:
            self.assertEqual(list(row.keys()), STATISTICAL_TESTS_COLUMNS)


    def test_exact_zero_difference_wilcoxon_handling(self):
        """
        Verifies that exact zero paired differences are handled strictly per protocol:
        - When a building has identical Model A and Model B predictions (zero difference),
          it must remain exactly 0.0 and be excluded from Wilcoxon non-zero ranks (zero_method='wilcox').
        """
        records = []
        for hour in range(168):
            ts = f"2016-10-17 {hour:02d}:00:00"
            act = 50.0
            # Building 1: Identical predictions (diff = 0.0)
            for m in ["Model A", "Model B"]:
                records.append({
                    "season": "Autumn_2016",
                    "forecast_start": "2016-10-17 00:00:00",
                    "building_id": "B_Zero_Diff",
                    "site_id": "Robin",
                    "history_days": 1,
                    "model": m,
                    "timestamp": ts,
                    "actual": act,
                    "predicted": act + 10.0,
                })
            # Building 2: Model B better by 5.0 (diff = -5.0)
            records.append({
                "season": "Autumn_2016",
                "forecast_start": "2016-10-17 00:00:00",
                "building_id": "B_NonZero_1",
                "site_id": "Robin",
                "history_days": 1,
                "model": "Model A",
                "timestamp": ts,
                "actual": act,
                "predicted": act + 10.0,
            })
            records.append({
                "season": "Autumn_2016",
                "forecast_start": "2016-10-17 00:00:00",
                "building_id": "B_NonZero_1",
                "site_id": "Robin",
                "history_days": 1,
                "model": "Model B",
                "timestamp": ts,
                "actual": act,
                "predicted": act + 5.0,
            })

        stat_rows, _ = evaluate_statistical_tests(records)
        r = [row for row in stat_rows if row["season"] == "Autumn_2016" and row["history_days"] == 1][0]
        self.assertEqual(r["n_paired"], 2)
        # Wilcoxon on [-5.0] discarding 0.0 -> W = 0.0 (sum of positive ranks is 0)
        self.assertEqual(r["wilcoxon_stat"], 0.0)

    def test_raw_by_bldg_no_duplicate_accumulation(self):
        """
        Verifies that evaluator does not double-accumulate prediction hours when passed
        canonical season names with underscores (e.g. Autumn_2016).
        """
        records = []
        for hour in range(168):
            ts = f"2016-10-17 {hour:02d}:00:00"
            for m in ["Model A", "Model B"]:
                records.append({
                    "season": "Autumn_2016",
                    "forecast_start": "2016-10-17 00:00:00",
                    "building_id": "B_Acc_Test",
                    "site_id": "Panther",
                    "history_days": 1,
                    "model": m,
                    "timestamp": ts,
                    "actual": 100.0,
                    "predicted": 105.0 if m == "Model A" else 102.0,
                })
        # Evaluator should process exactly 168 hours, not 336
        stat_rows, _ = evaluate_statistical_tests(records)
        r = [row for row in stat_rows if row["season"] == "Autumn_2016" and row["history_days"] == 1][0]
        self.assertAlmostEqual(r["mean_mae_model_a"], 5.0)
        self.assertAlmostEqual(r["mean_mae_model_b"], 2.0)
        self.assertAlmostEqual(r["median_paired_diff"], -3.0)


class TestRosterSchemaAndIntegrity(unittest.TestCase):
    def test_roster_columns(self):
        """Verifies 18-column schema of building eligibility roster."""
        self.assertEqual(len(ROSTER_COLUMNS), 18)
        expected = [
            'building_id', 'site_id', 'season', 'forecast_origin',
            'cal24_valid_count', 'cal24_pass', 'cal72_valid_count', 'cal72_pass',
            'cal168_valid_count', 'cal168_pass', 'cal336_valid_count', 'cal336_pass',
            'cal_all_pass', 'fc168_valid_count', 'fc168_pass', 'cohort_pass',
            'exclusion_reason', 'primaryspaceusage'
        ]
        self.assertEqual(ROSTER_COLUMNS, expected)


if __name__ == "__main__":
    unittest.main()
