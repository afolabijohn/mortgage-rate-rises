# What does a 1% rate rise do to a monthly mortgage payment?

**[Read the plain-English explanation, with a calculator and interactive charts](https://afolabijohn.github.io/mortgage.html)**

On a £200,000 repayment mortgage over 25 years, a 1 point rise adds about £100 a month: £94 when rates are low (1% to 2%), £125 when they are high (6% to 7%). But people coming off a fixed rate rarely face just 1 point. Using over 30 years of Bank of England data, this project works out what really happened to the monthly payment of everyone whose fix ended.

## Results

From `python run_analysis.py`; the full tables are in [`results/results.md`](results/results.md).

| Example loan: £200,000 over 25 years | Extra a month |
|---|---|
| A 1 point rise, 4% to 5% | £114 |
| Off a 2-year fix in August 2023 (1.23% to 6.18%) | £491 |
| Off a 5-year fix in October 2026 (1.30% to 5.20%) | £326 |

- **Most of the time, coming off a fix made mortgages cheaper.** Off a 2-year fix the payment rose in 31% of 359 months; off a 5-year fix, in 28% of 323.
- **Fixed rates move before Bank Rate.** The biggest one-month jump in 2-year fixes was 1.82 points in October 2022, while Bank Rate's monthly average rose 0.33. Fixes peaked in July 2023, before Bank Rate's monthly average peaked in September 2023.
- **It isn't over.** People who fixed for five years at the 2021 lows are coming off now: in November 2026 that meant £308 a month more, against £84 off a 2-year fix.

### Predictions

I wrote five predictions in [`PREDICTIONS.md`](PREDICTIONS.md) and committed them before writing the analysis. `run_analysis.py` scores them.

| Prediction | Outcome |
|---|---|
| A 1 point rise costs £100 to £130 a month, from any rate between 1% and 6% | Did not hold: £94 at 1% |
| The worst rise off a 2-year fix is more than £400 a month | Held: £491 |
| The worst rise off a 5-year fix comes in 2026 | Held, narrowly: £326 in October 2026 against £322 in July 2023 |
| Coming off a 2-year fix raised the payment in fewer than half the months | Held: 31% |
| In November 2026, ending a 5-year fix costs more than ending a 2-year fix | Held: £308 against £84 |

## How it works

- `download_data.py` saves five monthly series from the Bank of England Database to `data/boe_rates.csv` ([details](data/SOURCE.md)). Everything else reads that saved copy, so the results don't change when the Bank publishes a new month.
- `mortgage/payments.py` is the repayment mortgage formula: the fixed monthly payment that clears the loan at the end of the term, and what is still owed after a number of payments.
- `mortgage/analysis.py` works out the remortgage shock. A borrower fixes at the average quoted rate one month. When the fix ends, they move to the rate on offer then, on what they still owe, over the years left. If the rate were unchanged, the payment would stay exactly the same (a test checks this), so the shock comes only from the rate.
- `run_analysis.py` writes every number above to `results/`, scores the predictions, and exports the data the explainer page draws.

## Running it

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python run_analysis.py      # uses the saved data
.venv/bin/python -m pytest -q
.venv/bin/python download_data.py     # optional: refresh the data, then re-run the analysis
```

## Limitations

- **These are average advertised rates for borrowers with a 25% deposit**, not what every borrower paid. With a 10% deposit, 2-year fixes peaked higher, at 6.57% in August 2023.
- **The £200,000 mortgage is an example.** The shock scales with the loan.
- **It assumes everyone remortgaged straight away** onto the same length of fix. Some moved to their lender's variable rate or paid fees, which this leaves out.
- **Prediction 3 held by £4 a month**, so I wouldn't lean on it.

## Data

Source: Bank of England Database. Contains public sector information licensed under the Open Government Licence v3.0.
