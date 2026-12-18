"""The figures the README and the explainer page quote. Every function is pure:
rates in, numbers out, so each one can be tested on its own."""
from __future__ import annotations

import pandas as pd

from .payments import balance_after, monthly_payment

LOAN, YEARS = 200_000, 25  # the example borrower (see PREDICTIONS.md)
FIXES = {"2-year": ("fix2_75", 24), "5-year": ("fix5_75", 60)}


def point_rise_costs(loan: float = LOAN, years: int = YEARS, start: float = 1.0, stop: float = 6.0,
                     step: float = 0.25) -> pd.DataFrame:
    """Extra monthly cost of a 1 point rise, from each starting rate."""
    rows = []
    r = start
    while r <= stop + 1e-9:
        before, after = monthly_payment(loan, r, years), monthly_payment(loan, r + 1, years)
        rows.append({"rate": round(r, 2), "payment": before, "payment_plus_1": after,
                     "extra": after - before, "extra_pct": after / before - 1})
        r += step
    return pd.DataFrame(rows)


def remortgage_shocks(rates: pd.DataFrame, column: str, months: int,
                      loan: float = LOAN, years: int = YEARS) -> pd.DataFrame:
    """For each month a fix ends: the old rate, the new rate, and the change in payment.

    The borrower fixed `months` earlier at that month's average quoted rate, and moves
    to this month's rate on the balance left, over the years left."""
    s = rates[column].dropna()
    rows = []
    for end, new_rate in s.items():
        start = end - months
        if start not in s.index:
            continue
        old_rate = s[start]
        owed = balance_after(loan, old_rate, years, months)
        old = monthly_payment(loan, old_rate, years)
        new = monthly_payment(owed, new_rate, years - months // 12)
        rows.append({"month": str(end), "started": str(start), "old_rate": old_rate, "new_rate": new_rate,
                     "balance": owed, "old_payment": old, "new_payment": new, "change": new - old})
    return pd.DataFrame(rows)


def biggest_monthly_jumps(rates: pd.DataFrame, column: str = "fix2_75", n: int = 3) -> pd.DataFrame:
    """The largest one-month rises in a quoted rate, with what Bank Rate did that month."""
    d = rates[[column, "bank_rate"]].diff().dropna()
    top = d.sort_values(column, ascending=False).head(n)
    return pd.DataFrame({"month": top.index.astype(str), "rise": top[column].round(2),
                         "bank_rate_change": top["bank_rate"].round(2)})


def cycle_peaks(rates: pd.DataFrame, since: str = "2021-01") -> pd.DataFrame:
    """When each series peaked in the latest rate cycle (first month at its highest)."""
    d = rates.loc[since:]
    return pd.DataFrame({"series": d.columns, "peak": d.max().values,
                         "first_month_at_peak": d.idxmax().astype(str).values,
                         "low": d.min().values, "first_month_at_low": d.idxmin().astype(str).values})
