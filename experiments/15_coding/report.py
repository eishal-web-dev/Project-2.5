import csv
from pathlib import Path
from statistics import mean
with Path(__file__).with_name('results.csv').open() as fp:
    rows=list(csv.DictReader(fp))
assert len(rows)==63
for case in ('combined','blackout','noise'):
    group=[r for r in rows if r['case']==case]
    sample=group[:-1]
    assert len(set(r['seed'] for r in group))==21
    if case!='noise':
        assert len(set(r['text'] for r in sample))==20
    print(case, 'exact, rejected, wrong nonempty')
    for key in ('morse','repeat','fec'):
        print(key,sum(r[key]==r['text'] for r in sample),
              sum(not r[key] and bool(r['text']) for r in sample),
              sum(bool(r[key]) and r[key]!=r['text'] for r in sample))
    print(group[-1])
print('Mean seconds',*[mean(float(r[k]) for r in sample) for k in ('morse_seconds','binary_seconds')])
