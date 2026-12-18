# Data source

`boe_rates.csv` was downloaded from the Bank of England Database on 18 December 2026 by `download_data.py`. It runs from 1995-01 to 2026-11.

| Column | Series | What it is |
|---|---|---|
| bank_rate | IUMABEDR | Monthly average of official Bank Rate |
| fix2_75 | IUMBV34 | Average quoted rate on new 2-year fixed mortgages, 75% loan-to-value |
| fix3_75 | IUMBV37 | The same for 3-year fixes |
| fix5_75 | IUMBV42 | The same for 5-year fixes |
| fix2_90 | IUMB482 | The same for 2-year fixes at 90% loan-to-value (from May 2008) |

Source: Bank of England Database. Contains public sector information licensed under the Open Government Licence v3.0.
