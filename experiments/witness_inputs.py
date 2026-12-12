"""Disjoint reporting transitions for the anonymous transfer test."""
from experiments.conversion_inputs import acquire, build, panel, OUT as PREVIOUS
from experiments.conversion_rank import cohort

OUT = PREVIOUS.with_name("witnesses")
PERIODS = {"march": ("20241231", "20250331"), "september": ("20250630", "20250930")}
ARCHIVES = ("01dec2024-28feb2025", "01mar2025-31may2025",
            "01jun2025-31aug2025", "01sep2025-30nov2025")


if __name__ == "__main__":
    dates = PERIODS["march"]+PERIODS["september"]
    acquire(OUT, dates, ARCHIVES)
    build(OUT, dates)
    for label, pair in PERIODS.items():
        managers, counts = panel(pair)
        cases, universe = cohort(counts)
        print(label,len(managers),len(counts),len(universe),cases.kind.value_counts().to_dict())
