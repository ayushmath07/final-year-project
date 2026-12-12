"""Recompute every ranking and join offline without overwriting the source archive."""
import shutil
import tempfile
from pathlib import Path

import pandas as pd
from pandas.testing import assert_frame_equal
from experiments import contract_flows as source
from experiments import flow_report
from experiments.flow_audit import audit
from experiments.flow_support import robustness
from experiments.flow_rank import rank, evaluate


def replay():
    original = source.OUT
    with tempfile.TemporaryDirectory() as folder:
        dest = Path(folder)
        for path in original.glob("flows_*.csv.gz"):
            shutil.copy(path,dest)
        source.OUT = flow_report.OUT = dest
        try:
            for year in [2021,2023,2025]:
                rank(year)
                evaluate(year)
                robustness(year)
                audit(year)
            flow_report.report([2023,2025])
            outputs = [p for p in dest.glob("*.csv*") if not p.name.startswith("flows_")]
            assert len(outputs)==15
            for p in outputs:
                assert_frame_equal(pd.read_csv(p),pd.read_csv(original/p.name),
                                   check_exact=False,rtol=1e-10,atol=1e-10)
            print("Verified",len(outputs),"tables")
        finally:
            source.OUT = flow_report.OUT = original


if __name__ == "__main__":
    replay()
