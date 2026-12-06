"""Расчёт маржи и очищенных вероятностей исходов футбольной линии."""

from typing import Sequence


def _validate_odds(odds: Sequence[float]) -> list[float]:
    values = [float(k) for k in odds]
    if len(values) < 2:
        raise ValueError("Рынок должен содержать минимум два взаимоисключающих исхода")
    if any(k <= 1.0 for k in values):
        raise ValueError("Все коэффициенты рынка должны быть строго больше 1.0")
    return values


def compute_overround(odds: Sequence[float]) -> float:
    """Возвращает суммарную маржу рынка в долях единицы (например, 0.0443 для 4,43%)."""
    values = _validate_odds(odds)
    return sum(1.0 / k for k in values) - 1.0


def remove_margin_proportional(odds: Sequence[float]) -> list[float]:
    """Пропорциональное снятие маржи со всех исходов рынка."""
    values = _validate_odds(odds)
    inv = [1.0 / k for k in values]
    total = sum(inv)
    return [p / total for p in inv]


def remove_margin_power(odds: Sequence[float], tol: float = 1e-12) -> list[float]:
    """Степенное снятие маржи с учётом повышенной наценки на высоких коэффициентах."""
    values = _validate_odds(odds)
    inv = [1.0 / k for k in values]
    if sum(inv) <= 1.0:
        return remove_margin_proportional(values)

    low, high = 1.0, 5.0
    while sum(p ** high for p in inv) > 1.0:
        high *= 2.0

    for _ in range(60):
        mid = 0.5 * (low + high)
        current = sum(p ** mid for p in inv)
        if abs(current - 1.0) <= tol:
            low = high = mid
            break
        if current > 1.0:
            low = mid
        else:
            high = mid

    exponent = 0.5 * (low + high)
    probs = [p ** exponent for p in inv]
    norm = sum(probs)
    return [p / norm for p in probs]


def fair_odds(odds: Sequence[float], method: str = "power") -> list[float]:
    """Возвращает очищенные справедливые коэффициенты выбранным методом ('power' или 'proportional')."""
    if method == "power":
        probs = remove_margin_power(odds)
    elif method == "proportional":
        probs = remove_margin_proportional(odds)
    else:
        raise ValueError("Метод должен быть 'power' или 'proportional'")
    return [1.0 / p for p in probs]
