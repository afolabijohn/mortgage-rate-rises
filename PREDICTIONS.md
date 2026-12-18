# Predictions, written before the analysis was run

Committed before `run_analysis.py` existed, so the git history shows these came first.
`run_analysis.py` scores each one and writes the outcome to `results/predictions.csv`.

**What I had already seen.** While checking the download I printed each series' highest
and lowest value since January 2021: Bank Rate peaked at 5.25% (first reached in
August 2023, the September monthly average shows it in full), 2-year fixes at 75% loan-to-value peaked
at 6.22% in July 2023 and were lowest at 1.20% in September 2021, and 5-year fixes ran
from 1.28% (September 2021) to 5.71% (July 2023). I had not computed any payment or
remortgage figure.

## The example borrower

A £200,000 repayment mortgage over 25 years. This is an example, not a claim about the
typical UK mortgage; the page lets readers change it.

**Remortgage shock**: a borrower fixes at the average quoted rate in one month. When the
fix ends (24 months later for a 2-year fix, 60 for a 5-year fix), they move to that month's
average quoted rate for a new fix of the same length, on what they still owe, over the
years left. The shock is the new monthly payment minus the old one. If the rate were
unchanged the payment would be exactly the same, so the shock comes only from the rate.

## Predictions

1. **A 1 point rise costs between £100 and £130 a month** on the example loan, at every
   starting rate from 1% to 6%.
2. **The worst 2-year remortgage shock adds more than £400 a month.**
3. **The worst 5-year remortgage shock falls in 2026**: people who fixed for five years at
   the 2021 lows are coming off now.
4. **Remortgaging off a 2-year fix raised the payment in fewer than half of the months**
   since the data allows it (January 1997).
5. **In November 2026, someone ending a 5-year fix faces a bigger rise than someone
   ending a 2-year fix.**
