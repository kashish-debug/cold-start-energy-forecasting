"""
Unit Tests for Forecasting Models (Model A and Model B) under Protocol V1.7.
Zero pandas dependency; uses pure Python standard library + NumPy.
"""

import unittest
from datetime import datetime, timedelta
import numpy as np

from src.models.model_a import (
    build_global_diurnal_shape,
    check_donor_eligibility_model_a,
    generate_forecast_model_a,
)
from src.models.model_b import (
    build_donor_prediction_template,
    compute_pairwise_distance,
    construct_similarity_vector,
    generate_forecast_model_b,
    select_top5_donors,
)


class TestModelA(unittest.TestCase):
    def test_donor_eligibility_and_normalization(self):
        start_dt = datetime(2016, 6, 20, 0, 0, 0)
        timestamps = [start_dt + timedelta(hours=i) for i in range(672)]
        daily_profile = np.array([10.0 + (h % 12) for h in range(24)], dtype=np.float64)
        readings = np.tile(daily_profile, 28)

        eligible, norm_p = check_donor_eligibility_model_a(timestamps, readings)
        self.assertTrue(eligible)
        self.assertIsNotNone(norm_p)
        self.assertEqual(len(norm_p), 24)
        self.assertTrue(np.isclose(np.mean(norm_p), 1.0))

    def test_donor_under_605_hours_ineligible(self):
        start_dt = datetime(2016, 6, 20, 0, 0, 0)
        timestamps = [start_dt + timedelta(hours=i) for i in range(672)]
        readings = np.full(672, 50.0)
        readings[:70] = np.nan  # Leaves 602 valid readings (< 605)

        eligible, norm_p = check_donor_eligibility_model_a(timestamps, readings)
        self.assertFalse(eligible)
        self.assertIsNone(norm_p)

    def test_forecast_scaling(self):
        calib_vals = np.full(24, 200.0)
        global_shape = np.full(24, 1.0)
        start_dt = datetime(2016, 7, 18, 0, 0, 0)
        fc_timestamps = [start_dt + timedelta(hours=i) for i in range(168)]

        preds = generate_forecast_model_a(calib_vals, global_shape, fc_timestamps)
        self.assertIsNotNone(preds)
        self.assertEqual(len(preds), 168)
        self.assertTrue(np.allclose(preds, 200.0))


class TestModelBTemplate(unittest.TestCase):
    def test_template_internal_gap_interpolation(self):
        start_dt = datetime(2016, 6, 20, 0, 0, 0)  # Monday
        timestamps = [start_dt + timedelta(hours=i) for i in range(672)]
        readings = np.full(672, 100.0)

        # Introduce a 2-hour internal gap on Tuesday 10:00 and 11:00 (bins 34, 35)
        for week in range(4):
            base_idx = week * 168 + 34
            readings[base_idx : base_idx + 2] = np.nan

        norm_template = build_donor_prediction_template(timestamps, readings)
        self.assertIsNotNone(norm_template)
        self.assertEqual(len(norm_template), 168)
        self.assertTrue(np.all(np.isfinite(norm_template)))
        self.assertTrue(np.isclose(np.mean(norm_template), 1.0))
        self.assertTrue(np.isclose(norm_template[34], 1.0))
        self.assertTrue(np.isclose(norm_template[35], 1.0))

    def test_template_rejects_gap_greater_than_two(self):
        start_dt = datetime(2016, 6, 20, 0, 0, 0)
        timestamps = [start_dt + timedelta(hours=i) for i in range(672)]
        readings = np.full(672, 100.0)

        for week in range(4):
            base_idx = week * 168 + 10
            readings[base_idx : base_idx + 3] = np.nan

        norm_template = build_donor_prediction_template(timestamps, readings)
        self.assertIsNone(norm_template)

    def test_template_rejects_edge_gap(self):
        start_dt = datetime(2016, 6, 20, 0, 0, 0)
        timestamps = [start_dt + timedelta(hours=i) for i in range(672)]
        readings = np.full(672, 100.0)

        for week in range(4):
            readings[week * 168] = np.nan

        norm_template = build_donor_prediction_template(timestamps, readings)
        self.assertIsNone(norm_template)


class TestModelBSimilarityAndDistance(unittest.TestCase):
    def test_336h_folding_strictness(self):
        v = np.full(336, 100.0)
        v[168 + 5] = np.nan  # Week 2 slot 5 is NaN

        folded = construct_similarity_vector(v, history_days=14)
        self.assertEqual(len(folded), 168)
        self.assertTrue(np.isclose(folded[0], 100.0))
        self.assertTrue(np.isnan(folded[5]))

    def test_distance_exact_usage_match(self):
        v1 = np.full(168, 50.0) + np.sin(np.linspace(0, 10, 168))
        v2 = v1.copy()

        d = compute_pairwise_distance(
            v_target=v1,
            target_usage="Education",
            target_sqm=1000.0,
            v_donor=v2,
            donor_usage="Education",
            donor_sqm=1000.0,
        )
        self.assertIsNotNone(d)
        self.assertTrue(np.isclose(d, 0.0))

    def test_fewer_than_five_rule(self):
        scores = [
            (0.1, 0, "B1", np.ones(168)),
            (0.2, 0, "B2", np.ones(168)),
            (0.3, 0, "B3", np.ones(168)),
            (0.4, 0, "B4", np.ones(168)),
        ]
        top5 = select_top5_donors(scores)
        self.assertIsNone(top5)

    def test_deterministic_tie_breaking(self):
        scores = [
            (0.2, 1, "Donor_Z", np.ones(168)),
            (0.2, 0, "Donor_B", np.ones(168)),
            (0.2, 0, "Donor_A", np.ones(168)),
            (0.1, 1, "Donor_C", np.ones(168)),
            (0.3, 0, "Donor_D", np.ones(168)),
        ]
        top5 = select_top5_donors(scores)
        self.assertIsNotNone(top5)
        self.assertEqual(len(top5), 5)
        self.assertEqual(scores[0][2], "Donor_C")
        self.assertEqual(scores[1][2], "Donor_A")
        self.assertEqual(scores[2][2], "Donor_B")
        self.assertEqual(scores[3][2], "Donor_Z")
        self.assertEqual(scores[4][2], "Donor_D")


if __name__ == "__main__":
    unittest.main()
