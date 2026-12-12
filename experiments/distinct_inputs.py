"""Two unseen 2022 reporting transitions for deduplicating portfolio evidence."""
from experiments.conversion_inputs import acquire, build, panel, OUT as PREVIOUS
from experiments.conversion_rank import cohort

OUT = PREVIOUS.with_name("distinct")
PERIODS = {"march": ("20211231", "20220331"), "september": ("20220630", "20220930")}
ARCHIVES = ("2022q1", "2022q2", "2022q3", "2022q4")


if __name__ == "__main__":
    dates = PERIODS["march"]+PERIODS["september"]
    acquire(OUT, dates, ARCHIVES)
    build(OUT, dates)
    for label, pair in PERIODS.items():
        managers, counts = panel(pair)
        cases, universe = cohort(counts)
        print(label,len(managers),len(counts),len(universe),cases.kind.value_counts().to_dict())
        if not len(cases) or not len(universe):
            raise ValueError("Missing report coverage")
