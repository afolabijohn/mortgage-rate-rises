"""The mortgage arithmetic, checked against independent values."""
import pandas as pd
import pytest

from mortgage.analysis import remortgage_shocks
from mortgage.payments import balance_after, monthly_payment


def test_payment_matches_a_published_example():
    # £200,000 over 25 years at 5%: £1,169.18 a month on standard mortgage calculators.
    assert monthly_payment(200_000, 5, 25) == pytest.approx(1169.18, abs=0.01)


def test_zero_rate_is_just_the_loan_split_into_months():
    assert monthly_payment(120_000, 0, 10) == 1000


def test_balance_matches_paying_month_by_month():
    owed, p = 200_000.0, monthly_payment(200_000, 4.5, 25)
    for _ in range(24):
        owed = owed * (1 + 0.045 / 12) - p
    assert balance_after(200_000, 4.5, 25, 24) == pytest.approx(owed)
    assert balance_after(200_000, 4.5, 25, 300) == pytest.approx(0, abs=1e-6)  # repaid on time


def test_same_rate_after_a_fix_means_the_same_payment():
    # PREDICTIONS.md relies on this: the shock comes only from the change in rate.
    owed = balance_after(200_000, 3.7, 25, 60)
    assert monthly_payment(owed, 3.7, 20) == pytest.approx(monthly_payment(200_000, 3.7, 25))


def test_shock_uses_the_rate_from_when_the_fix_started():
    months = pd.period_range("2020-01", periods=25, freq="M")
    rates = pd.DataFrame({"fix2_75": [2.0] + [9.0] * 23 + [5.0]}, index=months)
    s = remortgage_shocks(rates, "fix2_75", 24)
    assert len(s) == 1 and s.started[0] == "2020-01" and (s.old_rate[0], s.new_rate[0]) == (2.0, 5.0)
    owed = balance_after(200_000, 2.0, 25, 24)
    assert s.change[0] == pytest.approx(monthly_payment(owed, 5.0, 23) - monthly_payment(200_000, 2.0, 25))
