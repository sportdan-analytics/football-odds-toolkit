"""Unit tests for `football_odds.calibration` (stdlib unittest)."""

from __future__ import annotations

import unittest

from football_odds.calibration import (
    OddsTick,
    brier_score,
    ev_with_push,
    filter_prekickoff_ticks,
    poisson_1x2_probs,
    ranked_probability_score_1x2,
    remove_margin_multiplicative,
    remove_margin_power,
)


class CalibrationTests(unittest.TestCase):
    def test_prekickoff_filter_blocks_inplay_leakage(self) -> None:
        ko_ts = 1_765_000_000
        ticks = [
            OddsTick(ts=ko_ts - 7200, odds=1.42),
            OddsTick(ts=ko_ts - 60, odds=1.35),   # exact boundary -> kept
            OddsTick(ts=ko_ts - 59, odds=1.36),   # inside 60s freeze -> dropped
            OddsTick(ts=ko_ts + 2400, odds=4.80), # in-play drift -> dropped
        ]
        clean = filter_prekickoff_ticks(ticks, kickoff_ts=ko_ts, cutoff_sec=60)
        self.assertEqual([t.odds for t in clean], [1.42, 1.35])

    def test_power_devig_reduces_longshot_more_than_multiplicative(self) -> None:
        odds_1x2 = [1.35, 5.20, 9.00]
        p_mult = remove_margin_multiplicative(odds_1x2)
        p_pow = remove_margin_power(odds_1x2)
        self.assertAlmostEqual(sum(p_mult), 1.0, places=9)
        self.assertAlmostEqual(sum(p_pow), 1.0, places=9)
        self.assertGreater(p_pow[0], p_mult[0])
        self.assertLess(p_pow[2], p_mult[2])

    def test_rps_respects_ordinal_distance(self) -> None:
        rps_near = ranked_probability_score_1x2([0.20, 0.70, 0.10], result_index=0)
        rps_far = ranked_probability_score_1x2([0.20, 0.10, 0.70], result_index=0)
        self.assertLess(rps_near, rps_far)
        self.assertAlmostEqual(ranked_probability_score_1x2([1.0, 0.0, 0.0], 0), 0.0, places=12)

    def test_dixon_coles_negative_rho_increases_low_score_draw_mass(self) -> None:
        _, draw_indep, _ = poisson_1x2_probs(1.35, 1.15, rho=0.0)
        p1, draw_dc, p2 = poisson_1x2_probs(1.35, 1.15, rho=-0.11)
        self.assertAlmostEqual(p1 + draw_dc + p2, 1.0, places=9)
        self.assertGreater(draw_dc, draw_indep)

    def test_ev_with_push_on_integer_total(self) -> None:
        ev = ev_with_push(p_win=0.45, p_push=0.25, odds=1.90)
        self.assertAlmostEqual(ev, 0.105, places=9)
        self.assertAlmostEqual(brier_score(0.6, 1), 0.16, places=9)


if __name__ == "__main__":
    unittest.main()
