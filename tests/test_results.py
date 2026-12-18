"""The saved results must be reproducible, and the README must quote them correctly."""
import json
from pathlib import Path

import pandas as pd

import run_analysis

ROOT = Path(__file__).parent.parent
RESULTS = ROOT / "results"
README = (ROOT / "README.md").read_text()


def test_results_are_up_to_date(tmp_path, monkeypatch):
    # Re-run the whole analysis into a temporary folder; every file must come out identical.
    monkeypatch.setattr(run_analysis, "OUT", tmp_path)
    run_analysis.main()
    for f in RESULTS.iterdir():
        assert (tmp_path / f.name).read_text() == f.read_text(), f"run run_analysis.py: {f.name} is stale"


def test_readme_quotes_the_results():
    costs = pd.read_csv(RESULTS / "point_rise_costs.csv").set_index("rate")
    s2, s5 = (pd.read_csv(RESULTS / f"shocks_{k}.csv") for k in ("2-year", "5-year"))
    w2, w5 = s2.loc[s2.change.idxmax()], s5.loc[s5.change.idxmax()]
    second5 = s5.change.nlargest(2).iloc[1]
    jump = pd.read_csv(RESULTS / "biggest_jumps.csv").iloc[0]
    preds = pd.read_csv(RESULTS / "predictions.csv").set_index("key").held
    quoted = [
        f"£{costs.extra[1.0]:.0f} when rates are low", f"£{costs.extra[6.0]:.0f} when they are high",
        f"| A 1 point rise, 4% to 5% | £{costs.extra[4.0]:.0f} |",
        f"(1.23% to 6.18%) | £{w2.change:.0f} |", f"(1.30% to 5.20%) | £{w5.change:.0f} |",
        f"rose in {(s2.change > 0).mean():.0%} of {len(s2)} months", f"in {(s5.change > 0).mean():.0%} of {len(s5)}",
        f"{jump.rise:.2f} points in October 2022", f"rose {jump.bank_rate_change:.2f}",
        f"£{second5:.0f} in July 2023", f"held by £{w5.change - second5:.0f} a month",
    ]
    for text in quoted:
        assert text in README, text
    assert (w2.month, w5.month) == ("2023-08", "2026-10")
    peaks = pd.read_csv(RESULTS / "cycle_peaks.csv").set_index("series").first_month_at_peak
    assert (peaks.fix2_75, peaks.bank_rate) == ("2023-07", "2023-09")  # "Fixes peaked in July 2023, before ... September 2023"
    assert preds.to_dict() == {"point_rise": False, "worst_2_year": True, "worst_5_year_in_2026": True,
                               "mostly_falls": True, "five_worse_now": True}


def test_explainer_data_matches_the_results():
    data = json.loads((RESULTS / "explainer.json").read_text())
    s2 = pd.read_csv(RESULTS / "shocks_2-year.csv")
    assert data["shocks"]["2-year"]["change"] == [round(x) for x in s2.change]
