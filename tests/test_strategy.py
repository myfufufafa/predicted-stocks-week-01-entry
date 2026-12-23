import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from strategy import plan_orders, slice_notional, staged_fraction

PRICES = {"SPY": 600.0, "AAPL": 250.0, "NVDA": 180.0}


class StagingTest(unittest.TestCase):
    def test_first_session_builds_half(self):
        self.assertEqual(staged_fraction(0, 0.0), 0.5)

    def test_second_session_completes(self):
        self.assertEqual(staged_fraction(1, 0.0), 1.0)

    def test_down_week_freezes_buying(self):
        self.assertEqual(staged_fraction(2, -0.03), 0.0)


class PlanTest(unittest.TestCase):
    def test_opening_book_is_half_target(self):
        orders = plan_orders(100000, {}, PRICES, 0, 0.0)
        total = sum(n for _, side, n in orders if side == "buy")
        self.assertAlmostEqual(total, 15000.0)
        self.assertEqual({s for s, _, _ in orders}, {"SPY", "AAPL", "NVDA"})

    def test_full_book_respects_gross_cap(self):
        orders = plan_orders(100000, {}, PRICES, 1, 0.0)
        total = sum(n for _, side, n in orders if side == "buy")
        self.assertLessEqual(total, 30000.0)

    def test_no_churn_when_on_target(self):
        positions = {"SPY": (16000 / 600, 600.0), "AAPL": (28.0, 250.0),
                     "NVDA": (7000 / 180, 180.0)}
        self.assertEqual(plan_orders(100000, positions, PRICES, 2, 0.0), [])

    def test_trim_after_drop(self):
        positions = {"NVDA": (10.0, 200.0)}
        orders = plan_orders(100000, positions, PRICES, 2, 0.0)
        sells = [o for o in orders if o[0] == "NVDA" and o[1] == "sell"]
        self.assertEqual(len(sells), 1)
        self.assertAlmostEqual(sells[0][2], 900.0)

    def test_final_session_flattens(self):
        positions = {"SPY": (10.0, 590.0), "AAPL": (4.0, 240.0)}
        orders = plan_orders(100000, positions, PRICES, 4, 0.01,
                             final_session=True)
        self.assertTrue(all(side == "sell" for _, side, _ in orders))
        self.assertEqual(len(orders), 2)

    def test_missing_price_skips_symbol(self):
        orders = plan_orders(100000, {}, {"SPY": 600.0}, 1, 0.0)
        self.assertEqual([s for s, _, _ in orders], ["SPY"])

    def test_zero_equity_no_orders(self):
        self.assertEqual(plan_orders(0, {}, PRICES, 0, 0.0), [])


class SliceTest(unittest.TestCase):
    def test_slices_sum_back(self):
        parts = slice_notional(10000.0, 3)
        self.assertAlmostEqual(sum(parts), 10000.0)
        self.assertEqual(len(parts), 3)

    def test_bad_slice_count(self):
        with self.assertRaises(ValueError):
            slice_notional(100.0, 0)


if __name__ == "__main__":
    unittest.main()
