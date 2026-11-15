"""
Unit Tests for Forecasting Models (Model A and Model B) under Protocol V1.7.
"""

import numpy as np
import pandas as pd
import pytest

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


class TestModelA:
    def test_donor_eligibility_and_normalization(self):
        # 4 weeks = 672 hours
        idx = pd.date_range("2016-06-20 00:00:00", periods=672, freq="h")
        # Base daily shape
        daily_profile = np.array([10.0 + (h % 12) for h in range(24)], dtype=np.float64)
        readings = np.tile(daily_profile, 28)
        s = pd.Series(readings, index=idx)

        eligible, norm_p = check_donor_eligibility_model_a(s)
        assert eligible is True
        assert norm_p is not None
        assert len(norm_p) == 24
        # Normalized profile must have unit mean
        assert np.isclose(np.mean(norm_p), 1.0)

    def test_donor_under_605_hours_ineligible(self):
        idx = pd.date_range("2016-06-20 00:00:00", periods=672, freq="h")
        readings = np.full(672, 50.0)
        readings[:70] = np.nan  # Leaves 602 valid readings (< 605)
        s = pd.Series(readings, index=idx)

        eligible, norm_p = check_donor_eligibility_model_a(s)
        assert eligible is False
        assert norm_p is None

    def test_forecast_scaling(self):
        calib_idx = pd.date_range("2016-07-17 00:00:00", periods=24, freq="h")
        calib_s = pd.Series(np.full(24, 200.0), index=calib_idx)

        global_shape = np.full(24, 1.0)
        fc_idx = pd.date_range("2016-07-18 00:00:00", periods=168, freq="h")

        preds = generate_forecast_model_a(calib_s, global_shape, fc_idx)
        assert preds is not None
        assert len(preds) == 168
        assert np.allclose(preds, 200.0)


class TestModelBTemplate:
    def test_template_internal_gap_interpolation(self):
        idx = pd.date_range("2016-06-20 00:00:00", periods=672, freq="h")
        readings = np.full(672, 100.0)
        s = pd.Series(readings, index=idx)

        # Introduce a 2-hour internal gap on Tuesday 10:00 and 11:00
        # (bins 34 and 35) across all 4 weeks
        for week in range(4):
            base_idx = week * 168 + 34
            s.iloc[base_idx : base_idx + 2] = np.nan

        norm_template = build_donor_prediction_template(s)
        assert norm_template is not None
        assert len(norm_template) == 168
        assert np.all(np.isfinite(norm_template))
        assert np.isclose(np.mean(norm_template), 1.0)
        # Interpolated values between 100.0 and 100.0 should be 100.0 / 100.0 = 1.0
        assert np.isclose(norm_template[34], 1.0)
        assert np.isclose(norm_template[35], 1.0)

    def test_template_rejects_gap_greater_than_two(self):
        idx = pd.date_range("2016-06-20 00:00:00", periods=672, freq="h")
        readings = np.full(672, 100.0)
        s = pd.Series(readings, index=idx)

        # 3 consecutive missing bins (bins 10, 11, 12) across all weeks
        for week in range(4):
            base_idx = week * 168 + 10
            s.iloc[base_idx : base_idx + 3] = np.nan

        norm_template = build_donor_prediction_template(s)
        assert norm_template is None  # Gap > 2 bins is strictly rejected

    def test_template_rejects_edge_gap(self):
        idx = pd.date_range("2016-06-20 00:00:00", periods=672, freq="h")
        readings = np.full(672, 100.0)
        s = pd.Series(readings, index=idx)

        # Edge gap at k=0 (Monday 00:00)
        for week in range(4):
            s.iloc[week * 168] = np.nan

        norm_template = build_donor_prediction_template(s)
        assert norm_template is None  # No extrapolation permitted


class TestModelBSimilarityAndDistance:
    def test_336h_folding_strictness(self):
        # 336 hours
        idx = pd.date_range("2016-07-04 00:00:00", periods=336, freq="h")
        v = np.full(336, 100.0)
        # Week 1 slot 5 valid, Week 2 slot 5 is NaN
        v[168 + 5] = np.nan
        s = pd.Series(v, index=idx)

        folded = construct_similarity_vector(s, history_days=14)
        assert len(folded) == 168
        assert np.isclose(folded[0], 100.0)
        # Protocol: NO single-week fallback, slot 5 must be NaN
        assert np.isnan(folded[5])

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
        assert d is not None
        # Exact match in usage, area, and shape -> distance should be 0.0
        assert np.isclose(d, 0.0)

    def test_fewer_than_five_rule(self):
        # Only 4 donors provided
        scores = [
            (0.1, 0, "B1", np.ones(168)),
            (0.2, 0, "B2", np.ones(168)),
            (0.3, 0, "B3", np.ones(168)),
            (0.4, 0, "B4", np.ones(168)),
        ]
        top5 = select_top5_donors(scores)
        assert top5 is None  # Rejects forecast; silent reduction below 5 forbidden

    def test_deterministic_tie_breaking(self):
        # Equal distance, test secondary and tertiary sort
        scores = [
            (0.2, 1, "Donor_Z", np.ones(168)),
            (0.2, 0, "Donor_B", np.ones(168)),
            (0.2, 0, "Donor_A", np.ones(168)),
            (0.1, 1, "Donor_C", np.ones(168)),
            (0.3, 0, "Donor_D", np.ones(168)),
        ]
        top5 = select_top5_donors(scores)
        assert top5 is not None
        assert len(top5) == 5
        # Donor_C has smallest dist 0.1
        # Donor_A and Donor_B have dist 0.2 and match usage 0, sorted by ID
        # Donor_Z has dist 0.2 and mismatch usage 1
        # Donor_D has dist 0.3
        assert scores[0][2] == "Donor_C"
        assert scores[1][2] == "Donor_A"
        assert scores[2][2] == "Donor_B"
        assert scores[3][2] == "Donor_Z"
        assert scores[4][2] == "Donor_D"
