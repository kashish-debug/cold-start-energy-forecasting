"""
Unit Tests for Data Loader and Common Target Cohort Filtering (Protocol V1.7).
Verifies:
    - 15 donor campuses inventory (including Mouse, excluding Tiger)
    - Target campus inventory (Bull, Panther, Robin, Bobcat)
    - Usage metadata validation standards
    - Target cohort eligibility gates (cal24, cal72, cal168, cal336, fc80)
    - Clean CLI execution without NameError on missing datasets
"""

from __future__ import annotations

import unittest
from datetime import datetime, timedelta
import numpy as np

from src.data.loader import (
    DONOR_SITES,
    TARGET_SITES,
    check_target_cohort_eligibility,
    evaluate_target_eligibility_gates,
    is_valid_usage_string,
    partition_metadata_records,
)


class TestSiteInventories(unittest.TestCase):
    def test_donor_sites_inventory(self):
        """Protocol Section 2.1 & Dataset Audit 1: Exactly 15 donor campuses."""
        self.assertEqual(len(DONOR_SITES), 15)
        self.assertIn("Mouse", DONOR_SITES)
        self.assertNotIn("Tiger", DONOR_SITES)

        expected_donor_campuses = {
            "Bear", "Cockatoo", "Crow", "Eagle", "Fox", "Gator", "Hog",
            "Lamb", "Moose", "Mouse", "Peacock", "Rat", "Shrew", "Swan", "Wolf"
        }
        self.assertEqual(DONOR_SITES, expected_donor_campuses)

    def test_target_sites_inventory(self):
        """Protocol Section 2.1: Exactly 4 target campuses."""
        self.assertEqual(len(TARGET_SITES), 4)
        expected_target_campuses = {"Bull", "Panther", "Robin", "Bobcat"}
        self.assertEqual(TARGET_SITES, expected_target_campuses)
        self.assertTrue(TARGET_SITES.isdisjoint(DONOR_SITES))

    def test_usage_string_validation(self):
        """Protocol Section 3.3: Usage validation rules."""
        self.assertTrue(is_valid_usage_string("Education"))
        self.assertTrue(is_valid_usage_string("Office"))
        self.assertFalse(is_valid_usage_string(""))
        self.assertFalse(is_valid_usage_string("   "))
        self.assertFalse(is_valid_usage_string(None))
        self.assertFalse(is_valid_usage_string("NaN"))
        self.assertFalse(is_valid_usage_string("nan"))

    def test_metadata_partitioning(self):
        """Protocol Section 3.2: Decoupled candidate pool partitioning."""
        mock_meta = [
            {"building_id": "Bull_1", "site_id": "Bull", "primaryspaceusage": "Education", "sqm": 1000.0},
            {"building_id": "Bear_1", "site_id": "Bear", "primaryspaceusage": "Office", "sqm": 2000.0},
            {"building_id": "Swan_1", "site_id": "Swan", "primaryspaceusage": "", "sqm": 1500.0},      # Swan missing usage
            {"building_id": "Mouse_1", "site_id": "Mouse", "primaryspaceusage": "Lodging", "sqm": 800.0}, # Mouse included
            {"building_id": "Tiger_1", "site_id": "Tiger", "primaryspaceusage": "Office", "sqm": 500.0},  # Tiger ignored
        ]
        target_b, donor_all, donor_model_b = partition_metadata_records(mock_meta)

        self.assertEqual(len(target_b), 1)
        self.assertEqual(target_b[0]["building_id"], "Bull_1")

        # Model A donor pool includes Bear, Swan (even without usage), and Mouse
        self.assertEqual(len(donor_all), 3)
        self.assertEqual({r["building_id"] for r in donor_all}, {"Bear_1", "Swan_1", "Mouse_1"})

        # Model B donor pool excludes Swan_1 (missing usage string)
        self.assertEqual(len(donor_model_b), 2)
        self.assertEqual({r["building_id"] for r in donor_model_b}, {"Bear_1", "Mouse_1"})


class TestTargetCohortEligibility(unittest.TestCase):
    def setUp(self):
        self.origin_dt = datetime(2016, 7, 18, 0, 0, 0)
        # Create full continuous hourly series from [T0 - 336h, T0 + 168h) = 504 hours
        start_dt = self.origin_dt - timedelta(hours=336)
        end_dt = self.origin_dt + timedelta(hours=168)
        self.series: dict[datetime, float] = {}
        cur = start_dt
        while cur < end_dt:
            self.series[cur] = 50.0
            cur += timedelta(hours=1)

    def test_all_gates_pass(self):
        """All 4 calibration windows and forecast window 100% complete."""
        gates = evaluate_target_eligibility_gates(self.series, self.origin_dt)
        self.assertTrue(gates["cal24_pass"])
        self.assertTrue(gates["cal72_pass"])
        self.assertTrue(gates["cal168_pass"])
        self.assertTrue(gates["cal336_pass"])
        self.assertTrue(gates["fc80_pass"])
        self.assertTrue(gates["cohort_pass"])
        self.assertTrue(check_target_cohort_eligibility(self.series, self.origin_dt))

    def test_cal24_fails(self):
        """24h calibration window has 22 valid readings (needs >= 23)."""
        # [T0 - 24h, T0): set 2 hours to NaN (leaving 22 valid)
        for h in range(1, 3):
            self.series[self.origin_dt - timedelta(hours=h)] = np.nan
        gates = evaluate_target_eligibility_gates(self.series, self.origin_dt)
        self.assertFalse(gates["cal24_pass"])
        self.assertTrue(gates["cal72_pass"])
        self.assertTrue(gates["cal168_pass"])
        self.assertTrue(gates["cal336_pass"])
        self.assertTrue(gates["fc80_pass"])
        self.assertFalse(gates["cohort_pass"])

    def test_cal72_fails(self):
        """72h calibration window has 68 valid readings (needs >= 69)."""
        # [T0 - 72h, T0 - 24h): set 4 hours to NaN (leaves 24h intact at 24, 72h has 68 valid)
        for h in range(25, 29):
            self.series[self.origin_dt - timedelta(hours=h)] = np.nan
        gates = evaluate_target_eligibility_gates(self.series, self.origin_dt)
        self.assertTrue(gates["cal24_pass"])
        self.assertFalse(gates["cal72_pass"])
        self.assertFalse(gates["cohort_pass"])

    def test_cal168_fails(self):
        """168h calibration window has 159 valid readings (needs >= 160)."""
        # [T0 - 168h, T0 - 72h): set 9 hours to NaN (leaves 24h and 72h intact, 168h has 159 valid)
        for h in range(73, 82):
            self.series[self.origin_dt - timedelta(hours=h)] = np.nan
        gates = evaluate_target_eligibility_gates(self.series, self.origin_dt)
        self.assertTrue(gates["cal24_pass"])
        self.assertTrue(gates["cal72_pass"])
        self.assertFalse(gates["cal168_pass"])
        self.assertFalse(gates["cohort_pass"])

    def test_cal336_fails(self):
        """336h calibration window has 319 valid readings (needs >= 320)."""
        # [T0 - 336h, T0 - 168h): set 17 hours to NaN (leaves 24h, 72h, 168h intact, 336h has 319 valid)
        for h in range(169, 186):
            self.series[self.origin_dt - timedelta(hours=h)] = np.nan
        gates = evaluate_target_eligibility_gates(self.series, self.origin_dt)
        self.assertTrue(gates["cal24_pass"])
        self.assertTrue(gates["cal72_pass"])
        self.assertTrue(gates["cal168_pass"])
        self.assertFalse(gates["cal336_pass"])
        self.assertFalse(gates["cohort_pass"])

    def test_forecast_gt_fails(self):
        """Forecast window has 134 valid readings (needs >= 135)."""
        # [T0, T0 + 168h): set 34 hours to NaN (leaves 134 valid readings)
        for h in range(34):
            self.series[self.origin_dt + timedelta(hours=h)] = np.nan
        gates = evaluate_target_eligibility_gates(self.series, self.origin_dt)
        self.assertTrue(gates["cal24_pass"])
        self.assertTrue(gates["cal72_pass"])
        self.assertTrue(gates["cal168_pass"])
        self.assertTrue(gates["cal336_pass"])
        self.assertFalse(gates["fc80_pass"])
        self.assertFalse(gates["cohort_pass"])

    def test_negative_readings_treated_as_invalid(self):
        """Negative readings (e.g. -1.0) must be treated as invalid readings."""
        # Replace 2 hours in 24h window with -5.0 (leaves 22 non-negative readings)
        for h in range(1, 3):
            self.series[self.origin_dt - timedelta(hours=h)] = -5.0
        gates = evaluate_target_eligibility_gates(self.series, self.origin_dt)
        self.assertFalse(gates["cal24_pass"])
        self.assertFalse(gates["cohort_pass"])


class TestPipelineCLI(unittest.TestCase):
    def test_missing_dataset_clean_exit(self):
        """Verifies that missing datasets trigger clean sys.exit(1) without NameError."""
        import sys
        from unittest.mock import patch
        import src.pipeline

        test_args = ["pipeline.py", "--electricity", "nonexistent_elec.csv", "--metadata", "nonexistent_meta.csv"]
        with patch.object(sys, "argv", test_args):
            with self.assertRaises(SystemExit) as cm:
                src.pipeline.main()
            self.assertEqual(cm.exception.code, 1)


if __name__ == "__main__":
    unittest.main()
