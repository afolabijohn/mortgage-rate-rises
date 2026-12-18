"""Bank of England interest rate data: download once, then read the saved copy.

Source: Bank of England Database. Contains public sector information licensed
under the Open Government Licence v3.0.
"""
from __future__ import annotations

import io
import urllib.request
from datetime import date
from pathlib import Path

import pandas as pd

DATA = Path(__file__).parent.parent / "data" / "boe_rates.csv"

# Series code -> column name. Monthly figures, in percent.
SERIES = {
    "IUMABEDR": "bank_rate",     # monthly average of official Bank Rate
    "IUMBV34": "fix2_75",        # average quoted rate, 2-year fixed mortgage, 75% loan-to-value
    "IUMBV37": "fix3_75",        # same, 3-year fixed
    "IUMBV42": "fix5_75",        # same, 5-year fixed
    "IUMB482": "fix2_90",        # same, 2-year fixed at 90% loan-to-value (from May 2008)
}
URL = ("https://www.bankofengland.co.uk/boeapps/database/_iadb-fromshowcolumns.asp?csv.x=yes"
       "&Datefrom=01/Jan/1995&Dateto={to}&SeriesCodes={codes}&CSVF=TN&UsingCodes=Y&VPD=Y&VFD=N")


def download(to: date) -> pd.DataFrame:
    """Fetch every series up to the end of the month `to` falls in."""
    url = URL.format(to=to.strftime("%d/%b/%Y"), codes=",".join(SERIES))
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research script)"})
    with urllib.request.urlopen(req, timeout=120) as r:
        raw = pd.read_csv(io.BytesIO(r.read()), na_values=[".."])  # ".." = no figure that month
    raw["DATE"] = pd.to_datetime(raw["DATE"], format="%d %b %Y")
    wide = raw.rename(columns=SERIES).rename(columns={"DATE": "month"})
    wide["month"] = wide["month"].dt.to_period("M").astype(str)
    missing = set(SERIES.values()) - set(wide.columns)
    if missing:
        raise ValueError(f"The download is missing {sorted(missing)}")
    return wide[["month", *SERIES.values()]]


def load() -> pd.DataFrame:
    """The saved copy, one row per month, indexed by pandas monthly period."""
    df = pd.read_csv(DATA)
    df.index = pd.PeriodIndex(df.pop("month"), freq="M")
    return df
