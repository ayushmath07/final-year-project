"""Replay frozen awards and compute fractional credit under uniform ties."""
import pandas as pd
from experiments.state_paths import OUT


def audit():
    seen = set()
    results = []
    for cohort, file in [('awards','frozen'), ('later','second'), ('early','blind')]:
        labels = pd.read_csv(OUT / f'{cohort}.csv')
        scores = pd.read_csv(OUT / f'{file}.csv')
        keys = ['origin', 'year', 'candidate']
        joined = labels.merge(scores, on=keys, how='left', validate='1:1')
        assert joined.pearson_rank.notna().all()
        if cohort == 'early':
            joined.to_csv(OUT / 'early_joined.csv', index=False)
        for row in joined.itertuples():
            sub = scores[(scores.origin == row.origin) & (scores.year == row.year)]
            for col in scores.filter(regex='_rank$'):
                method = col[:-5]
                values = sub[method].round(12)
                value = values[sub.candidate == row.candidate].item()
                for k in [10, 25]:
                    results.append(dict(cohort=cohort, year=row.year, origin=row.origin,
                        candidate=row.candidate, slots=k, method=method, n=len(sub),
                        supplemental=row.source in (4,16), repeat=(row.origin,row.candidate) in seen,
                        hit=int(getattr(row,col)<=k),
                        uniform=min(1,max(0,k-(values>value).sum())/(values==value).sum())))
        seen.update(zip(labels.origin,labels.candidate))
    frame = pd.DataFrame(results)
    frame.to_csv(OUT / 'audit.csv',index=False)
    for g in [frame,frame[~frame.repeat & ~frame.supplemental]]:
        print(g.groupby(['cohort','supplemental','slots','method'])[['hit','uniform']].sum())


if __name__ == '__main__':
    audit()
