"""Инструменты расчёта футбольных коэффициентов, маржи, фор, тоталов, калибровки вероятностей и выборок."""

from .margin import compute_overround, fair_odds, remove_margin_power, remove_margin_proportional
from .settlement import settle_european_handicap, settle_handicap, settle_total
from .backtest import BacktestSummary, closing_line_edge, summarize_records
from .calibration import (
    OddsTick,
    brier_score,
    dixon_coles_tau,
    ev_with_push,
    filter_prekickoff_ticks,
    poisson_1x2_probs,
    poisson_pmf,
    ranked_probability_score_1x2,
    remove_margin_multiplicative,
)

__all__ = [
    "BacktestSummary",
    "OddsTick",
    "brier_score",
    "closing_line_edge",
    "compute_overround",
    "dixon_coles_tau",
    "ev_with_push",
    "fair_odds",
    "filter_prekickoff_ticks",
    "poisson_1x2_probs",
    "poisson_pmf",
    "ranked_probability_score_1x2",
    "remove_margin_multiplicative",
    "remove_margin_power",
    "remove_margin_proportional",
    "settle_european_handicap",
    "settle_handicap",
    "settle_total",
    "summarize_records",
]
