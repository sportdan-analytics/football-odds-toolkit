# football-odds-toolkit

**English** | [Русский](./README.ru.md)

Zero-dependency pure-Python library for working with historical football odds archives: margin removal, exact settlement of integer and quarter-goal Asian lines, and closing-line evaluation.

Built by **[Sportdan](https://sportdan.ru)** for reproducible backtesting on prematch and closing-line datasets.

## Problems Solved

Manual spreadsheet and script evaluations on historical football odds commonly suffer from three calculation errors:

1. **Raw `1 / odds` conversion without margin removal.** Market inverse probabilities sum above `100%`, and longshot prices carry disproportionately more overround than favorites.
2. **Binary grading of integer and quarter-goal lines (`goals > 2`).** Integer totals (`Over 2.0`, `Under 3.0`) and zero handicaps (`AH 0`) settle as a `1.00` push (`0.00` net return) when the match lands exactly on the line, while quarter lines (`.25`, `.75`) split into two adjacent half-step legs.
3. **Mixing opening and closing snapshots.** Filtering early signals on closing odds or selecting the maximum price across snapshots introduces look-ahead bias.

## Modules

- `football_odds.margin` — total market overround (`compute_overround`), proportional normalization (`remove_margin_proportional`), power-method de-vigging via binary search (`remove_margin_power`), and de-vigged fair prices (`fair_odds`).
- `football_odds.settlement` — exact settlement for whole (`.0`), half (`.5`), and quarter (`.25`, `.75`) totals (`settle_total`) and Asian handicaps (`settle_handicap`), plus three-way European handicap (`settle_european_handicap`).
- `football_odds.backtest` — entry price edge against the de-vigged closing market (`closing_line_edge`) and sample summary (`summarize_records`) reporting turnover return across both total entries and resolved non-push outcomes.
- `football_odds.calibration` — strict pre-kickoff tick filtering (`OddsTick`, `filter_prekickoff_ticks`) preventing in-play leakage into closing snapshots, ordinal `1X2` Ranked Probability Score (`ranked_probability_score_1x2`), binary Brier score (`brier_score`), Dixon-Coles low-score dependence grid (`dixon_coles_tau`, `poisson_1x2_probs`), and push-aware expected value on integer lines (`ev_with_push`).

## Quick Example

```python
from football_odds import (
    closing_line_edge,
    compute_overround,
    fair_odds,
    settle_total,
    summarize_records,
)

# 1. Remove bookmaker margin on a 1X2 market (1.52 / 4.30 / 6.50)
odds_1x2 = [1.52, 4.30, 6.50]
print(f"Market overround: {compute_overround(odds_1x2) * 100:.2f}%")  # 4.43%
print("Fair odds (power method):", [round(k, 3) for k in fair_odds(odds_1x2, method="power")])
# [1.553, 4.63, 7.147]

# 2. Settle integer and quarter-goal totals on a 2:0 final score
print(settle_total(goals=2, line=2.0, odds=1.95, side="over"))   # ('push', 0.0)
print(settle_total(goals=2, line=2.25, odds=2.00, side="over"))  # ('half_loss', -0.5)
print(settle_total(goals=2, line=1.75, odds=1.90, side="over"))  # ('half_win', 0.45)

# 3. Closing-line edge and sample summary
edge = closing_line_edge(entry_odds=2.05, closing_market_odds=[1.90, 1.90], outcome_index=0)
print(f"Edge vs. fair closing price: {edge * 100:+.2f}%")  # +2.50%

records = [
    settle_total(3, 2.0, 1.96, "over"),
    settle_total(2, 2.0, 1.94, "over"),
    settle_total(1, 2.0, 1.98, "over"),
]
summary = summarize_records(records)
print(summary)
```

## Running Tests

```bash
python -m unittest discover -s tests -v
```

## Reference Datasets & Guides

Full Russian documentation is available in **[README.ru.md](./README.ru.md)**.

- [Sportdan Historical Football Odds Archive](https://sportdan.ru/scanner/archive-lines) — separate opening, high, low, and closing snapshots across `1X2`, handicaps, totals, and BTTS with half-time and full-time scores.
- [Sportdan Prematch Line Scanner](https://sportdan.ru/scanner/prematch-lines) — prematch filtering by odds ranges and historical team statistics.
- Calculation reference guides (in Russian):
  - [Overround & Implied Probability](https://sportdan.ru/blog/marzha-bukmekera)
  - [Push (`1.00`) Settlement on Integer Lines](https://sportdan.ru/blog/vozvrat-v-stavkah)
  - [Quarter-Goal Asian Totals (`.25` / `.75`)](https://sportdan.ru/blog/aziatskiy-total)
  - [Asian Handicap Split Rules](https://sportdan.ru/blog/aziatskaya-fora)
  - [Three-Way European Handicap](https://sportdan.ru/blog/evropeyskiy-gandikap-v-stavkah)
  - [Odds Movement Charts & Closing Snapshots](https://sportdan.ru/blog/dvizhenie-koefficientov-na-grafike)

## License

MIT License — see [LICENSE](./LICENSE).
