"""
Unit Tests for Evaluation Pipeline Module (Protocol V1.7).
Verifies mathematical formulas, edge cases, paired filtering, and multiplicity corrections.
Zero pandas dependency; uses pure Python standard library + NumPy + SciPy.
"""

import unittest
import numpy as np

from evaluation.evaluator import (
    COMMON_TARGET_COUNTS,
    METRICS_COLUMNS,
    SEASONS,
    HISTORY_DAYS,
    TOTAL_COMPARISONS_FAMILY,
    apply_multiplicity_corrections,
    compute_bootstrap_ci,
    compute_building_metrics,
    evaluate_records,
    run_wilcoxon_signed_rank,
)


class TestBuildingMetrics(unittest.TestCase):
    def test_normal_consumption(self):
        actuals = np.full(168, 100.0)
        preds = np.full(168, 110.0)
        mae, rmse, mean_act, nmae = compute_building_metrics(actuals, preds)
        self.assertTrue(np.isclose(mae, 10.0))
        self.assertTrue(np.isclose(rmse, 10.0))
        self.assertTrue(np.isclose(mean_act, 100.0))
        self.assertTrue(np.isclose(nmae, 0.10))

    def test_under_135_hours_returns_nan(self):
        # 134 valid hours, 34 NaNs
        actuals = np.full(168, 100.0)
        actuals[134:] = np.nan
        preds = np.full(168, 110.0)
        mae, rmse, mean_act, nmae = compute_building_metrics(actuals, preds)
        self.assertTrue(np.isnan(mae))
        self.assertTrue(np.isnan(rmse))
        self.assertTrue(np.isnan(mean_act))
        self.assertTrue(np.isnan(nmae))

    def test_exactly_135_hours_is_valid(self):
        # Exactly 135 valid hours
        actuals = np.full(168, 100.0)
        actuals[135:] = np.nan
        preds = np.full(168, 110.0)
        mae, rmse, mean_act, nmae = compute_building_metrics(actuals, preds)
        self.assertTrue(np.isclose(mae, 10.0))
        self.assertTrue(np.isclose(rmse, 10.0))
        self.assertTrue(np.isclose(mean_act, 100.0))
        self.assertTrue(np.isclose(nmae, 0.10))

    def test_zero_or_negative_actual_mean_nmae_nan(self):
        # Actuals are all 0.0 -> mean_act == 0.0
        actuals = np.zeros(168)
        preds = np.full(168, 5.0)
        mae, rmse, mean_act, nmae = compute_building_metrics(actuals, preds)
        self.assertTrue(np.isclose(mae, 5.0))
        self.assertTrue(np.isclose(rmse, 5.0))
        self.assertTrue(np.isclose(mean_act, 0.0))
        self.assertTrue(np.isnan(nmae))  # Protocol V1.7: nMAE is mathematically undefined


class TestWilcoxonSignedRank(unittest.TestCase):
    def test_empty_paired_cohort(self):
        deltas = np.array([], dtype=np.float64)
        p_val = run_wilcoxon_signed_rank(deltas)
        self.assertTrue(np.isnan(p_val))

    def test_all_zero_differences(self):
        deltas = np.zeros(50, dtype=np.float64)
        p_val = run_wilcoxon_signed_rank(deltas)
        self.assertEqual(p_val, 1.0)

    def test_significant_differences(self):
        deltas = np.array([2.5, 3.1, 1.8, 4.0, 2.9, 3.5, 2.0, 1.5, 3.8, 2.2] * 5)
        p_val = run_wilcoxon_signed_rank(deltas)
        self.assertTrue(0.0 <= p_val < 0.001)


class TestBootstrapCI(unittest.TestCase):
    def test_empty_array(self):
        ci_lower, ci_upper = compute_bootstrap_ci(np.array([]))
        self.assertTrue(np.isnan(ci_lower))
        self.assertTrue(np.isnan(ci_upper))

    def test_all_zeros(self):
        deltas = np.zeros(20)
        ci_lower, ci_upper = compute_bootstrap_ci(deltas)
        self.assertEqual(ci_lower, 0.0)
        self.assertEqual(ci_upper, 0.0)

    def test_reproducible_interval(self):
        deltas = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0])
        ci_lower_1, ci_upper_1 = compute_bootstrap_ci(deltas, seed=42)
        ci_lower_2, ci_upper_2 = compute_bootstrap_ci(deltas, seed=42)
        self.assertEqual(ci_lower_1, ci_lower_2)
        self.assertEqual(ci_upper_1, ci_upper_2)
        self.assertLess(ci_lower_1, ci_upper_1)


class TestMultiplicityCorrections(unittest.TestCase):
    def test_sixteen_family_adjustments(self):
        raw_pvals = {}
        for s in SEASONS:
            for h in HISTORY_DAYS:
                raw_pvals[(s, h)] = 0.01  # Constant raw p-value

        bonf, bh = apply_multiplicity_corrections(raw_pvals)

        self.assertEqual(len(bonf), 16)
        self.assertEqual(len(bh), 16)
        # Bonferroni: min(p * M, 1.0) = min(0.01 * 16, 1.0) = 0.16
        for key in bonf:
            self.assertTrue(np.isclose(bonf[key], 0.16))
        # BH step-up: when all M p-values are equal (p_i = p for all i),
        # each rank r satisfies p_r = p, threshold = r/M * alpha.
        # The adjusted BH p = p * M / rank. For tied values, the largest
        # rank r=M gives adjusted = p * M / M = p = 0.01.
        # All lower ranks get min(adj, next_adj) = 0.01 by isotonic step.
        for key in bh:
            self.assertTrue(np.isclose(bh[key], 0.01))

    def test_unavailable_test_placeholder(self):
        raw_pvals = {}
        for s in SEASONS:
            for h in HISTORY_DAYS:
                raw_pvals[(s, h)] = 0.001
        raw_pvals[("Summer 2016", 1)] = np.nan

        bonf, bh = apply_multiplicity_corrections(raw_pvals)
        self.assertEqual(bonf[("Summer 2016", 1)], 1.0)
        self.assertEqual(bh[("Summer 2016", 1)], 1.0)


class TestEvaluatePredictionsEndToEnd(unittest.TestCase):
    def test_full_pipeline_output_format(self):
        records = []
        b_ids = [f"Panther_office_B{i}" for i in range(5)]

        for s in SEASONS:
            f_start = "2016-07-18 00:00:00"
            for h in HISTORY_DAYS:
                for b_id in b_ids:
                    for model in ["Model A", "Model B"]:
                        for hour in range(168):
                            ts = f"2016-07-18 {hour:02d}:00:00"
                            act = 50.0 + (hour % 24)
                            pred = act + (2.0 if model == "Model B" else 3.0)
                            records.append({
                                "season": s,
                                "forecast_start": f_start,
                                "building_id": b_id,
                                "site_id": "Panther",
                                "history_days": h,
                                "model": model,
                                "timestamp": ts,
                                "actual": act,
                                "predicted": pred,
                            })

        results = evaluate_records(records)

        self.assertEqual(len(results), TOTAL_COMPARISONS_FAMILY)  # 16 rows
        for row in results:
            self.assertEqual(list(row.keys()), METRICS_COLUMNS)
            self.assertEqual(row["paired_count"], 5)
            self.assertEqual(row["undef_nmae_count"], 0)
            self.assertLess(row["model_b_mean_mae"], row["model_a_mean_mae"])


if __name__ == "__main__":
    unittest.main()
