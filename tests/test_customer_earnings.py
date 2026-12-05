import numpy as np
import pandas as pd
import pytest

pytest.importorskip("duckdb")
from experiments import customer_earnings_windows as experiment


def test_response_sign_and_complete_event_coverage():
    origin = np.array([1.,2.,-3.])
    response = np.array([[1.,3.],[2.,0.],[-5.,np.nan]])
    result = experiment.window_scores(origin,response,np.array([0,2]))
    assert result[0] == 3
    assert np.isnan(result[1])


def test_calendar_excludes_pilot_estimates_and_repeated_quarters(tmp_path, monkeypatch):
    dates = pd.to_datetime(["2025-01-15","2025-04-15","2025-07-15","2025-10-15"])
    symbols = ["PILOT","VALID","EST","DUP"]
    records = [dict(customer=s,date=d,eps="($1.20)",fiscal_quarter=q,surprise=-2.)
               for s in symbols for q,d in enumerate(dates)]
    records[-1]["fiscal_quarter"] = 2
    records[8]["eps"] = "N/A"
    pd.DataFrame(records).to_csv(tmp_path/"nasdaq_origin_earnings_2025.csv",index=False)
    monkeypatch.setattr(experiment,"DATA",tmp_path)
    monkeypatch.setattr(experiment,"OUT",tmp_path)
    kept = experiment.replication_calendar(symbols,pd.DataFrame({"customer":"PILOT","date":dates}),
                                            pd.DataFrame(1.,index=dates,columns=symbols))
    assert kept.customer.tolist() == ["VALID"]*4
