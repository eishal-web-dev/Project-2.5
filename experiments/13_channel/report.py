from pathlib import Path
from statistics import median
import csv
root=Path(__file__).resolve().parent
seen=set()
for name in ['frozen','paired','timing']:
    with (root/(name+'.csv')).open() as fp:
        rows=list(csv.DictReader(fp))
    assert len(rows)==120 and len(set((r['seed'],r['case']) for r in rows))==120
    print(name)
    for case in ['steady','drift','fade','scatter','combined','noise']:
        sample=[r for r in rows if r['case']==case]
        assert len(sample)==20
        if case=='steady':
            seen.update(r['text'] for r in sample)
        print(case, {key:sum(r['text']==r[key] for r in sample) for key in ['frozen','tracking'] if key in sample[0]})
        if name!='frozen' and case in ('drift','combined'):
            errors=[abs(float(r['drift'])-float(r['estimated_rate'])) for r in sample if r['estimated_rate']]
            print('rate estimates',len(errors),'median absolute error in Hz/s',median(errors))
assert len(seen)==60
