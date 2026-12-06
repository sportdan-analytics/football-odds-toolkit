import unittest

from football_odds import (
    closing_line_edge,
    compute_overround,
    fair_odds,
    remove_margin_power,
    remove_margin_proportional,
    settle_european_handicap,
    settle_handicap,
    settle_total,
    summarize_records,
)


class FootballOddsToolkitTests(unittest.TestCase):
    def test_margin_1x2(self):
        odds = [1.52, 4.30, 6.50]
        self.assertAlmostEqual(compute_overround(odds), 0.0443, places=4)
        prop = remove_margin_proportional(odds)
        pwr = remove_margin_power(odds)
        self.assertAlmostEqual(sum(prop), 1.0, places=9)
        self.assertAlmostEqual(sum(pwr), 1.0, places=9)
        # Степенной метод сильнее корректирует длинный коэффициент аутсайдера
        self.assertGreater(pwr[0], prop[0])
        self.assertLess(pwr[2], prop[2])
        f_pwr = fair_odds(odds, method="power")
        self.assertAlmostEqual(f_pwr[0], 1.553, places=2)
        self.assertAlmostEqual(f_pwr[2], 7.147, places=2)

    def test_integer_and_quarter_totals(self):
        self.assertEqual(settle_total(2, 2.0, 1.95, "over"), ("push", 0.0))
        self.assertEqual(settle_total(3, 2.0, 1.95, "over"), ("win", 0.95))
        self.assertEqual(settle_total(1, 2.0, 1.95, "over"), ("loss", -1.0))

        # ТБ 2,25 при 2 голах: половина возврат (ТБ 2,0), половина проигрыш (ТБ 2,5) -> -0,5
        status_225, pnl_225 = settle_total(2, 2.25, 2.00, "over")
        self.assertEqual(status_225, "half_loss")
        self.assertAlmostEqual(pnl_225, -0.5)

        # ТБ 1,75 при 2 голах: половина выигрыш (ТБ 1,5), половина возврат (ТБ 2,0) -> +0,45
        status_175, pnl_175 = settle_total(2, 1.75, 1.90, "over")
        self.assertEqual(status_175, "half_win")
        self.assertAlmostEqual(pnl_175, 0.45)

    def test_handicaps_and_summary(self):
        self.assertEqual(settle_handicap(1, 1, 0.0, 1.85, "home"), ("push", 0.0))
        self.assertEqual(settle_handicap(2, 1, -1.0, 2.05, "home"), ("push", 0.0))
        self.assertEqual(settle_european_handicap(2, 1, 0, 1, "X", 3.60), ("win", 2.60))

        summary = summarize_records([("win", 0.95), ("push", 0.0), ("loss", -1.0), ("win", 1.05)])
        self.assertEqual(summary.total_matches, 4)
        self.assertEqual(summary.pushes, 1)
        self.assertAlmostEqual(summary.net_units, 1.0)
        self.assertAlmostEqual(summary.winrate_all_pct, 50.0)
        self.assertAlmostEqual(summary.winrate_resolved_pct, 66.67, places=2)

    def test_closing_edge(self):
        edge = closing_line_edge(2.05, [1.90, 1.90], outcome_index=0, method="proportional")
        # Справедливый КФ закрытия при 1,90 / 1,90 равен 2,00 -> запас +2,5%
        self.assertAlmostEqual(edge, 0.025, places=6)


if __name__ == "__main__":
    unittest.main()
