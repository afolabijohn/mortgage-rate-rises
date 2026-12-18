"""Produce every number the README and the explainer page quote.

    python run_analysis.py

Reads data/boe_rates.csv (saved by download_data.py) and writes results/:
  point_rise_costs.csv      extra monthly cost of a 1 point rise, by starting rate
  shocks_2-year.csv, shocks_5-year.csv   the remortgage shock for every month a fix ended
  predictions.csv           each prediction in PREDICTIONS.md, scored
  results.md                the same, as readable tables
  explainer.json            the data the explainer page draws
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from mortgage.analysis import (FIXES, LOAN, YEARS, biggest_monthly_jumps, cycle_peaks,
                               point_rise_costs, remortgage_shocks)
from mortgage.data import load

OUT = Path(__file__).parent / "results"


def pounds(x: float) -> str:
    return f"£{x:,.0f}"


def score(costs: pd.DataFrame, shocks: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Each prediction in PREDICTIONS.md, held or not, with the evidence."""
    whole = costs[costs.rate.isin([1, 2, 3, 4, 5, 6])]
    s2, s5 = shocks["2-year"], shocks["5-year"]
    w2, w5 = s2.loc[s2.change.idxmax()], s5.loc[s5.change.idxmax()]
    latest = s2.month.iloc[-1]
    n2 = s2.set_index("month").loc[latest, "change"]
    n5 = s5.set_index("month").loc[latest, "change"]
    rose = (s2.change > 0).mean()
    rows = [
        ("point_rise", whole.extra.between(100, 130).all(),
         f"from {pounds(whole.extra.min())} (at {whole.rate[whole.extra.idxmin()]:g}%) "
         f"to {pounds(whole.extra.max())} (at {whole.rate[whole.extra.idxmax()]:g}%) a month"),
        ("worst_2_year", w2.change > 400,
         f"{pounds(w2.change)} a month, fix ending {w2.month} ({w2.old_rate:.2f}% to {w2.new_rate:.2f}%)"),
        ("worst_5_year_in_2026", w5.month.startswith("2026"),
         f"fix ending {w5.month}: {pounds(w5.change)} a month ({w5.old_rate:.2f}% to {w5.new_rate:.2f}%)"),
        ("mostly_falls", rose < 0.5, f"payment rose in {rose:.0%} of {len(s2)} months"),
        ("five_worse_now", n5 > n2, f"{latest}: 5-year {pounds(n5)} vs 2-year {pounds(n2)} a month"),
    ]
    return pd.DataFrame(rows, columns=["key", "held", "evidence"])


def explainer(rates: pd.DataFrame, costs: pd.DataFrame, shocks: dict[str, pd.DataFrame]) -> dict:
    """Everything the page draws, rounded to what a reader needs."""
    def series(col):
        return [None if pd.isna(v) else round(float(v), 2) for v in rates[col]]
    return {
        "loan": LOAN, "years": YEARS,
        "months": [str(m) for m in rates.index],
        "rates": {c: series(c) for c in ["bank_rate", "fix2_75", "fix5_75"]},
        "shocks": {k: {"months": s.month.tolist(), "change": [round(float(x)) for x in s.change],
                       "old": [round(float(x), 2) for x in s.old_rate], "new": [round(float(x), 2) for x in s.new_rate]}
                   for k, s in shocks.items()},
        "point": [[float(r), round(float(e), 2)] for r, e in zip(costs.rate, costs.extra)],
    }


def main() -> None:
    rates = load()
    OUT.mkdir(exist_ok=True)
    costs = point_rise_costs()
    shocks = {k: remortgage_shocks(rates, col, m) for k, (col, m) in FIXES.items()}
    preds = score(costs, shocks)
    jumps = biggest_monthly_jumps(rates)
    peaks = cycle_peaks(rates)

    costs.round(4).to_csv(OUT / "point_rise_costs.csv", index=False)
    for k, s in shocks.items():
        s.round(4).to_csv(OUT / f"shocks_{k}.csv", index=False)
    preds.to_csv(OUT / "predictions.csv", index=False)
    jumps.to_csv(OUT / "biggest_jumps.csv", index=False)
    peaks.round(4).to_csv(OUT / "cycle_peaks.csv", index=False)
    (OUT / "explainer.json").write_text(json.dumps(explainer(rates, costs, shocks), separators=(",", ":")) + "\n")

    def table(df):
        cols = list(df.columns)
        lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
        lines += ["| " + " | ".join(str(v) for v in row) + " |" for row in df.itertuples(index=False)]
        return "\n".join(lines)

    whole = costs[costs.rate.isin([1, 2, 3, 4, 5, 6])].assign(
        payment=lambda d: d.payment.map(pounds), payment_plus_1=lambda d: d.payment_plus_1.map(pounds),
        extra=lambda d: d.extra.map(pounds), extra_pct=lambda d: d.extra_pct.map("{:.1%}".format))
    worst = {k: s.sort_values("change", ascending=False).head(5)[["month", "started", "old_rate", "new_rate", "change"]]
             .assign(change=lambda d: d.change.map(pounds)) for k, s in shocks.items()}
    md = [
        "# Results", "",
        f"Data: {rates.index[0]} to {rates.index[-1]}. Example loan: {pounds(LOAN)} repayment mortgage over {YEARS} years.", "",
        "## What a 1 point rise costs", "", table(whole), "",
        *[part for k in shocks for part in (f"## Worst remortgage shocks, {k} fix", "", table(worst[k]), "")],
        f"Remortgaging off a 2-year fix raised the payment in {(shocks['2-year'].change > 0).mean():.0%} "
        f"of {len(shocks['2-year'])} months; off a 5-year fix in {(shocks['5-year'].change > 0).mean():.0%} "
        f"of {len(shocks['5-year'])} months.", "",
        "## Biggest one-month rises in the 2-year fixed rate", "", table(jumps), "",
        "## The latest cycle (from January 2021)", "", table(peaks.round(2)), "",
        "## Predictions (written before this was run; see PREDICTIONS.md)", "",
        table(preds.assign(held=preds.held.map({True: "Held", False: "Did not hold"}))), "",
    ]
    (OUT / "results.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
