"""Hand-checked tests for the boycott analysis. Expected values are worked out
independently, not by calling the functions under test."""

import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))

import analysis  # noqa: E402
import fetch_data  # noqa: E402

QUARTERS = pd.date_range("2022-04-30", "2026-10-31", freq="QE-OCT")


class TestMethods(unittest.TestCase):
    def test_yoy_compares_same_quarter_last_year(self):
        frame = pd.DataFrame({"A": [100, 1, 1, 1, 110]})
        self.assertAlmostEqual(analysis.yoy(frame)["A"].iloc[4], 10.0)

    def test_market_per_day_uses_real_quarter_length(self):
        months = pd.date_range("2025-02-01", periods=3, freq="MS")  # 28 + 31 + 30 = 89 days
        census = pd.DataFrame({"x": [29000.0, 30000.0, 30000.0]}, index=months)
        self.assertAlmostEqual(analysis.market_per_day(census, ["x"]).iloc[0], 1.0)

    def test_trend_gap_recovers_planted_drop(self):
        n = np.arange(len(QUARTERS))
        season = np.where(QUARTERS.month == 1, 0.1, 0.0)
        drop = np.where(QUARTERS > "2025-01-31", np.log(0.95), 0.0)
        share = pd.Series(np.exp(2 - 0.002 * n + season + drop), QUARTERS)
        gap, yearly = analysis.trend_gap(share)
        self.assertAlmostEqual(gap[analysis.BOYCOTT].mean(), -5.0, places=6)
        self.assertAlmostEqual(yearly, 100 * (np.exp(-0.008) - 1), places=6)

    def test_did_removes_common_shock(self):
        shock = np.where(QUARTERS > "2025-01-31", 7.0, 0.0)
        own = np.where(QUARTERS > "2025-01-31", -3.0, 0.0)
        growth = pd.DataFrame({"TGT": 1 + shock + own, "A": 2 + shock, "B": 5 + shock}, index=QUARTERS)
        self.assertAlmostEqual(analysis.did(growth, "TGT", ["A", "B"], analysis.BOYCOTT), -3.0)

    def test_synthetic_weights_recover_known_mix(self):
        donors = np.random.default_rng(0).normal(size=(12, 3))
        w = analysis.synthetic_weights(donors @ [0.7, 0.3, 0.0], donors)
        np.testing.assert_allclose(w, [0.7, 0.3, 0.0], atol=1e-5)

    def test_event_study_finds_planted_jump(self):
        rng = np.random.default_rng(1)
        dates = pd.bdate_range("2023-01-02", periods=400)
        market = rng.normal(0, 0.01, 400)
        stock = 1.5 * market + rng.normal(0, 0.0001, 400)
        stock[300] -= 0.08
        prices = np.exp(pd.DataFrame({"TGT": stock, "SPY": market}, index=dates).cumsum())
        out = analysis.event_study(prices, dates[300], [["SPY"]])
        self.assertAlmostEqual(out["[0,+1]"]["car_pct"], -8.0, delta=0.1)


class TestData(unittest.TestCase):
    def test_fourth_quarter_is_year_minus_nine_months(self):
        rows = [("2024-02-04", "2025-02-01", 100e9), ("2024-02-04", "2024-11-02", 70e9)]
        units = [{"start": s, "end": e, "val": v, "filed": "2025-03-01"} for s, e, v in rows]
        out = fetch_data.quarterly_revenue({"Revenues": {"units": {"USD": units}}})
        value, days = out[pd.Timestamp("2025-02-01")]
        self.assertAlmostEqual(value, 30.0)
        self.assertEqual(days, 91)

    def test_target_revenue_matches_published_growth(self):
        # Target's own releases: FY2025 sales down 1.7%; Q3 2026 sales up 7.1%.
        per_day, _, _, _ = analysis.load()
        growth = analysis.yoy(per_day)["TGT"]
        self.assertAlmostEqual(growth["2026-10-31"], 7.1, delta=0.1)
        revenue = pd.read_csv(analysis.DATA / "revenue_quarterly_usd_bn.csv", index_col=0, parse_dates=True)["TGT"]
        change = revenue[analysis.BOYCOTT].sum() / revenue["2024-04-30":"2025-01-31"].sum() - 1
        self.assertAlmostEqual(100 * change, -1.7, delta=0.1)

    def test_comparable_sales_equal_traffic_times_ticket(self):
        comps = analysis.load()[3]
        implied = 100 * ((1 + comps["traffic"] / 100) * (1 + comps["avg_ticket"] / 100) - 1)
        self.assertLess((implied - comps["comp_sales"]).abs().max(), 0.2)


if __name__ == "__main__":
    unittest.main()
