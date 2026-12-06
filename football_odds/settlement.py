"""Точный расчёт целых, полуцелых и четвертных футбольных тоталов и фор."""


def _validate_quarter_step(line: float) -> int:
    quarters = round(float(line) * 4)
    if abs(float(line) * 4 - quarters) > 1e-6:
        raise ValueError("Значение линии должно быть кратно 0.25")
    return quarters


def _settle_single_half_step(diff_halves: int, odds: float) -> tuple[str, float]:
    if diff_halves > 0:
        return "win", odds - 1.0
    if diff_halves == 0:
        return "push", 0.0
    return "loss", -1.0


def settle_total(goals: int, line: float, odds: float, side: str = "over") -> tuple[str, float]:
    """
    Рассчитывает тотал больше ('over') или меньше ('under') на целых (.0),
    полуцелых (.5) и четвертных (.25, .75) линиях.
    """
    if odds <= 1.0:
        raise ValueError("Коэффициент должен быть больше 1.0")
    if side not in ("over", "under"):
        raise ValueError("Сторона тотала должна быть 'over' или 'under'")
    if goals < 0:
        raise ValueError("Количество голов не может быть отрицательным")

    q_line = _validate_quarter_step(line)
    q_goals = int(goals) * 4

    # Целые (.0) и полуцелые (.5) линии
    if q_line % 2 == 0:
        diff = (q_goals - q_line) if side == "over" else (q_line - q_goals)
        return _settle_single_half_step(diff, odds)

    # Четвертные азиатские линии (.25 и .75) делятся пополам на соседние полушаги
    lower_q = q_line - 1
    upper_q = q_line + 1
    _, pnl_a = _settle_single_half_step((q_goals - lower_q) if side == "over" else (lower_q - q_goals), odds)
    _, pnl_b = _settle_single_half_step((q_goals - upper_q) if side == "over" else (upper_q - q_goals), odds)
    pnl = 0.5 * (pnl_a + pnl_b)
    if pnl > 0:
        status = "win" if pnl_a > 0 and pnl_b > 0 else "half_win"
    elif pnl < 0:
        status = "loss" if pnl_a < 0 and pnl_b < 0 else "half_loss"
    else:
        status = "push"
    return status, round(pnl, 6)


def settle_handicap(home_goals: int, away_goals: int, handicap: float, odds: float, side: str = "home") -> tuple[str, float]:
    """
    Рассчитывает целую (.0), полуцелую (.5) и четвертную (.25, .75) фору
    для хозяев ('home') или гостей ('away').
    """
    if odds <= 1.0:
        raise ValueError("Коэффициент должен быть больше 1.0")
    if side not in ("home", "away"):
        raise ValueError("Сторона форы должна быть 'home' или 'away'")

    goal_diff = (int(home_goals) - int(away_goals)) if side == "home" else (int(away_goals) - int(home_goals))
    q_hcp = _validate_quarter_step(handicap)
    q_diff = goal_diff * 4

    if q_hcp % 2 == 0:
        return _settle_single_half_step(q_diff + q_hcp, odds)

    _, pnl_a = _settle_single_half_step(q_diff + (q_hcp - 1), odds)
    _, pnl_b = _settle_single_half_step(q_diff + (q_hcp + 1), odds)
    pnl = 0.5 * (pnl_a + pnl_b)
    if pnl > 0:
        status = "win" if pnl_a > 0 and pnl_b > 0 else "half_win"
    elif pnl < 0:
        status = "loss" if pnl_a < 0 and pnl_b < 0 else "half_loss"
    else:
        status = "push"
    return status, round(pnl, 6)


def settle_european_handicap(
    home_goals: int, away_goals: int, home_start: int, away_start: int, pick: str, odds: float
) -> tuple[str, float]:
    """
    Рассчитывает трёхисходный европейский гандикап без возвратов
    при заданном стартовом гандикапе home_start:away_start и выборе '1', 'X' или '2'.
    """
    if odds <= 1.0:
        raise ValueError("Коэффициент должен быть больше 1.0")
    if pick not in ("1", "X", "2"):
        raise ValueError("Исход европейского гандикапа должен быть '1', 'X' или '2'")

    adj_home = int(home_goals) + int(home_start)
    adj_away = int(away_goals) + int(away_start)
    actual = "1" if adj_home > adj_away else ("X" if adj_home == adj_away else "2")
    if pick == actual:
        return "win", odds - 1.0
    return "loss", -1.0
