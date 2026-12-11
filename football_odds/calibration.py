"""Pure-Python probability calibration, pre-kickoff tick filtering, Dixon-Coles Poisson grid, and push-aware EV.

Zero third-party dependencies (Python >= 3.10 standard library only).
"""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Iterable, Sequence


@dataclass(frozen=True)
class OddsTick:
    """Single timestamped market quote in Unix seconds."""

    ts: int
    odds: float


def filter_prekickoff_ticks(
    ticks: Iterable[OddsTick],
    kickoff_ts: int,
    cutoff_sec: int = 60,
) -> list[OddsTick]:
    """Return chronologically sorted valid pre-kickoff ticks strictly at `ts <= kickoff_ts - cutoff_sec`.

    Prevents in-play look-ahead leakage when computing closing odds (`kf_close`) and CLV.
    """
    if cutoff_sec < 0:
        raise ValueError("cutoff_sec must be non-negative")
    limit_ts = kickoff_ts - cutoff_sec
    clean = [t for t in ticks if t.ts <= limit_ts and t.odds > 1.0 and math.isfinite(t.odds)]
    clean.sort(key=lambda t: t.ts)
    return clean


def remove_margin_multiplicative(odds: Sequence[float]) -> list[float]:
    """Proportional (basic) margin removal: `p_i = (1 / o_i) / sum(1 / o_j)`."""
    if len(odds) < 2:
        raise ValueError("At least two mutually exclusive outcomes are required")
    inv = []
    for o in odds:
        if not math.isfinite(o) or o <= 1.0:
            raise ValueError(f"Invalid decimal odds: {o!r}")
        inv.append(1.0 / o)
    overround = sum(inv)
    return [x / overround for x in inv]


def remove_margin_power(
    odds: Sequence[float],
    tol: float = 1e-10,
    max_iter: int = 100,
) -> list[float]:
    """Power (logarithmic) de-vigging accounting for favorite-longshot bias.

    Solves `sum((1 / o_i) ** k) = 1` for `k > 0` via monotonic bisection.
    """
    if len(odds) < 2:
        raise ValueError("At least two mutually exclusive outcomes are required")
    inv = []
    for o in odds:
        if not math.isfinite(o) or o <= 1.0:
            raise ValueError(f"Invalid decimal odds: {o!r}")
        inv.append(1.0 / o)

    raw_sum = sum(inv)
    if abs(raw_sum - 1.0) <= tol:
        return [x / raw_sum for x in inv]

    lo, hi = 1e-4, 32.0
    for _ in range(max_iter):
        mid = 0.5 * (lo + hi)
        s = sum(x ** mid for x in inv)
        if abs(s - 1.0) <= tol:
            lo = hi = mid
            break
        if s > 1.0:
            lo = mid
        else:
            hi = mid

    k = 0.5 * (lo + hi)
    probs = [x ** k for x in inv]
    norm = sum(probs)
    return [p / norm for p in probs]


def brier_score(prob: float, outcome: int) -> float:
    """Binary Brier score `(p - y)^2` for a resolved outcome `y in {0, 1}`."""
    if not (0.0 <= prob <= 1.0):
        raise ValueError(f"Probability out of [0, 1]: {prob!r}")
    if outcome not in (0, 1):
        raise ValueError(f"Outcome must be 0 or 1, got {outcome!r}")
    diff = prob - float(outcome)
    return diff * diff


def ranked_probability_score_1x2(
    probs_1x2: Sequence[float],
    result_index: int,
) -> float:
    """Ranked Probability Score (RPS) for ordered football 1X2 outcomes.

    `probs_1x2` is `(p_home, p_draw, p_away)` and `result_index` is:
    - `0` for home win (`1`),
    - `1` for draw (`X`),
    - `2` for away win (`2`).
    Lower RPS indicates better calibrated ordinal probabilities.
    """
    if len(probs_1x2) != 3:
        raise ValueError("probs_1x2 must contain exactly 3 probabilities (1, X, 2)")
    if result_index not in (0, 1, 2):
        raise ValueError("result_index must be 0 (Home), 1 (Draw), or 2 (Away)")
    if any(p < -1e-12 or p > 1.0 + 1e-12 for p in probs_1x2):
        raise ValueError(f"Probabilities out of range: {probs_1x2!r}")
    total = sum(probs_1x2)
    if abs(total - 1.0) > 1e-6:
        raise ValueError(f"1X2 probabilities must sum to 1.0, got {total:.8f}")

    c_p1 = probs_1x2[0]
    c_p2 = probs_1x2[0] + probs_1x2[1]
    c_y1 = 1.0 if result_index == 0 else 0.0
    c_y2 = 1.0 if result_index in (0, 1) else 0.0
    return 0.5 * ((c_p1 - c_y1) ** 2 + (c_p2 - c_y2) ** 2)


def dixon_coles_tau(
    home_goals: int,
    away_goals: int,
    lambda_home: float,
    mu_away: float,
    rho: float,
) -> float:
    """Dixon & Coles (1997) low-score dependence factor `tau(x, y)` for `(0:0, 1:0, 0:1, 1:1)`."""
    if lambda_home <= 0.0 or mu_away <= 0.0:
        raise ValueError("Expected goal rates must be strictly positive")
    if home_goals == 0 and away_goals == 0:
        val = 1.0 - lambda_home * mu_away * rho
    elif home_goals == 0 and away_goals == 1:
        val = 1.0 + lambda_home * rho
    elif home_goals == 1 and away_goals == 0:
        val = 1.0 + mu_away * rho
    elif home_goals == 1 and away_goals == 1:
        val = 1.0 - rho
    else:
        val = 1.0
    return max(0.0, val)


def poisson_pmf(k: int, rate: float) -> float:
    """Poisson probability mass `P(X = k)`."""
    return math.exp(-rate) * (rate ** k) / math.factorial(k)


def poisson_1x2_probs(
    lambda_home: float,
    mu_away: float,
    rho: float = 0.0,
    max_goals: int = 10,
) -> tuple[float, float, float]:
    """Compute `(p_home, p_draw, p_away)` from a truncated bivariate Dixon-Coles Poisson grid."""
    if max_goals < 4:
        raise ValueError("max_goals must be >= 4")
    h_pmf = [poisson_pmf(i, lambda_home) for i in range(max_goals + 1)]
    a_pmf = [poisson_pmf(j, mu_away) for j in range(max_goals + 1)]

    p_home = 0.0
    p_draw = 0.0
    p_away = 0.0
    for i in range(max_goals + 1):
        for j in range(max_goals + 1):
            cell = h_pmf[i] * a_pmf[j] * dixon_coles_tau(i, j, lambda_home, mu_away, rho)
            if i > j:
                p_home += cell
            elif i == j:
                p_draw += cell
            else:
                p_away += cell
    norm = p_home + p_draw + p_away
    return (p_home / norm, p_draw / norm, p_away / norm)


def ev_with_push(p_win: float, p_push: float, odds: float) -> float:
    """Expected value per 1 unit stake on integer handicap/total lines where `p_push` refunds `1.00`.

    Correct formula: `EV = p_win * (odds - 1) - p_loss`, where `p_loss = 1 - p_win - p_push`.
    """
    if odds <= 1.0:
        raise ValueError(f"Decimal odds must exceed 1.0, got {odds!r}")
    if p_win < 0.0 or p_push < 0.0 or (p_win + p_push) > 1.0 + 1e-9:
        raise ValueError("Invalid win/push probabilities")
    p_loss = max(0.0, 1.0 - p_win - p_push)
    return p_win * (odds - 1.0) - p_loss
