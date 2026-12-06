"""Сводные показатели исторической проверки и оценка запаса к линии закрытия."""

from dataclasses import dataclass
from typing import Iterable, Sequence

from .margin import fair_odds


@dataclass(frozen=True)
class BacktestSummary:
    total_matches: int
    wins: int
    half_wins: int
    pushes: int
    half_losses: int
    losses: int
    net_units: float
    yield_all_pct: float
    yield_resolved_pct: float
    winrate_all_pct: float
    winrate_resolved_pct: float


def closing_line_edge(entry_odds: float, closing_market_odds: Sequence[float], outcome_index: int = 0, method: str = "power") -> float:
    """
    Возвращает относительный запас коэффициента входа к очищенной от маржи линии закрытия
    в долях единицы (например, 0.0294 соответствует +2,94%).
    """
    if entry_odds <= 1.0:
        raise ValueError("Коэффициент входа должен быть больше 1.0")
    fair_closing = fair_odds(closing_market_odds, method=method)[outcome_index]
    return (float(entry_odds) / fair_closing) - 1.0


def summarize_records(records: Iterable[tuple[str, float]]) -> BacktestSummary:
    """Формирует раздельную статистику по всем матчам и по разрешившимся исходам без полных возвратов."""
    wins = half_wins = pushes = half_losses = losses = 0
    net_units = 0.0

    for status, pnl in records:
        net_units += float(pnl)
        if status == "win":
            wins += 1
        elif status == "half_win":
            half_wins += 1
        elif status == "push":
            pushes += 1
        elif status == "half_loss":
            half_losses += 1
        elif status == "loss":
            losses += 1
        else:
            raise ValueError(f"Неизвестный статус исхода: {status}")

    total = wins + half_wins + pushes + half_losses + losses
    resolved = total - pushes
    positive = wins + half_wins
    return BacktestSummary(
        total_matches=total,
        wins=wins,
        half_wins=half_wins,
        pushes=pushes,
        half_losses=half_losses,
        losses=losses,
        net_units=round(net_units, 4),
        yield_all_pct=round((net_units / total * 100.0) if total else 0.0, 2),
        yield_resolved_pct=round((net_units / resolved * 100.0) if resolved else 0.0, 2),
        winrate_all_pct=round((positive / total * 100.0) if total else 0.0, 2),
        winrate_resolved_pct=round((positive / resolved * 100.0) if resolved else 0.0, 2),
    )
