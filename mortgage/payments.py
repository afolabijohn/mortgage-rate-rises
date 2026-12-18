"""Repayment mortgage arithmetic.

A repayment mortgage charges interest monthly at a twelfth of the annual rate and
has a fixed monthly payment that clears the loan exactly at the end of the term.
This is how UK lenders quote repayment mortgages (some use daily interest, which
changes the payment by pennies, not pounds).
"""
from __future__ import annotations


def monthly_payment(loan: float, annual_rate_pct: float, years: int) -> float:
    """The fixed monthly payment that repays `loan` over `years` at `annual_rate_pct`."""
    n = years * 12
    r = annual_rate_pct / 100 / 12
    if r == 0:
        return loan / n
    return loan * r / (1 - (1 + r) ** -n)


def balance_after(loan: float, annual_rate_pct: float, years: int, months_paid: int) -> float:
    """What is still owed after `months_paid` payments."""
    r = annual_rate_pct / 100 / 12
    p = monthly_payment(loan, annual_rate_pct, years)
    if r == 0:
        return loan - p * months_paid
    grown = (1 + r) ** months_paid
    return loan * grown - p * (grown - 1) / r
