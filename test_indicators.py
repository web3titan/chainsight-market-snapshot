"""Offline unit tests for indicators.py (no network needed).

Run: python3 -m unittest test_indicators -v
"""
import unittest

import indicators


class TestAverages(unittest.TestCase):
    def test_sma(self):
        self.assertEqual(indicators.sma([1, 2, 3, 4, 5], 3), [2.0, 3.0, 4.0])

    def test_ema_seeded_with_first_value(self):
        out = indicators.ema([10.0, 10.0, 10.0], 5)
        self.assertEqual(out, [10.0, 10.0, 10.0])

    def test_ema_moves_toward_price(self):
        out = indicators.ema([0.0] * 10 + [100.0], 5)
        self.assertGreater(out[-1], 0.0)
        self.assertLess(out[-1], 100.0)


class TestMomentum(unittest.TestCase):
    def test_rsi_all_gains_is_100(self):
        closes = [float(i) for i in range(1, 40)]
        self.assertEqual(indicators.rsi(closes), 100.0)

    def test_rsi_midrange(self):
        closes = [100 + (5 if i % 2 else -5) for i in range(60)]
        value = indicators.rsi(closes)
        self.assertGreater(value, 30)
        self.assertLess(value, 70)

    def test_macd_flat_series_is_zero(self):
        line, signal, hist = indicators.macd([50.0] * 80)
        self.assertAlmostEqual(line, 0.0)
        self.assertAlmostEqual(signal, 0.0)
        self.assertAlmostEqual(hist, 0.0)


class TestVolatilityAndLevels(unittest.TestCase):
    def test_bollinger_flat_series(self):
        upper, mid, lower = indicators.bollinger([10.0] * 30)
        self.assertEqual((upper, mid, lower), (10.0, 10.0, 10.0))

    def test_atr_constant_range(self):
        highs = [11.0] * 30
        lows = [9.0] * 30
        closes = [10.0] * 30
        self.assertAlmostEqual(indicators.atr(highs, lows, closes), 2.0)

    def test_pivot_levels_ordering(self):
        p = indicators.pivot_levels(high=110, low=90, close=100)
        self.assertEqual(p["pivot"], 100.0)
        self.assertLess(p["s3"], p["s2"])
        self.assertLess(p["s2"], p["s1"])
        self.assertLess(p["s1"], p["pivot"])
        self.assertLess(p["pivot"], p["r1"])
        self.assertLess(p["r1"], p["r2"])
        self.assertLess(p["r2"], p["r3"])

    def test_trend_label(self):
        self.assertEqual(indicators.trend_label(120, 110, 100), "uptrend")
        self.assertEqual(indicators.trend_label(80, 90, 100), "downtrend")
        self.assertEqual(indicators.trend_label(105, 110, 100), "mixed")


if __name__ == "__main__":
    unittest.main()
