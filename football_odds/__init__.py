"""Инструменты расчёта футбольных коэффициентов, маржи, фор, тоталов и исторических выборок."""

from .margin import compute_overround, fair_odds, remove_margin_power, remove_margin_proportional
from .settlement import settle_european_handicap, settle_handicap, settle_total
from .backtest import BacktestSummary, closing_line_edge, summarize_records

__all__ = [
    "BacktestSummary",
    "closing_line_edge",
    "compute_overround",
    "fair_odds",
    "remove_margin_power",
    "remove_margin_proportional",
    "settle_european_handicap",
    "settle_handicap",
    "settle_total",
    "summarize_records",
]
