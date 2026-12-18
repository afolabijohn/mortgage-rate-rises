"""Download the Bank of England rate series and save them to data/boe_rates.csv.

    python download_data.py

Run once; everything else reads the saved copy, so the results do not change
when the Bank publishes a new month. Re-run to refresh, then re-run the analysis.
"""
from datetime import date

from mortgage.data import DATA, download

if __name__ == "__main__":
    df = download(date.today())
    df.to_csv(DATA, index=False)
    (DATA.parent / "SOURCE.md").write_text(
        f"# Data source\n\n`boe_rates.csv` was downloaded from the Bank of England Database on "
        f"{date.today():%d %B %Y} by `download_data.py`. It runs from {df.month.iloc[0]} to {df.month.iloc[-1]}.\n\n"
        "| Column | Series | What it is |\n|---|---|---|\n"
        "| bank_rate | IUMABEDR | Monthly average of official Bank Rate |\n"
        "| fix2_75 | IUMBV34 | Average quoted rate on new 2-year fixed mortgages, 75% loan-to-value |\n"
        "| fix3_75 | IUMBV37 | The same for 3-year fixes |\n"
        "| fix5_75 | IUMBV42 | The same for 5-year fixes |\n"
        "| fix2_90 | IUMB482 | The same for 2-year fixes at 90% loan-to-value (from May 2008) |\n\n"
        "Source: Bank of England Database. Contains public sector information licensed under the "
        "Open Government Licence v3.0.\n")
    print(f"Saved {len(df)} months, {df.month.iloc[0]} to {df.month.iloc[-1]}, to {DATA}")
