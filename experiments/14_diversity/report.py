import csv
from pathlib import Path
with Path(__file__).with_name('results.csv').open() as fp:
    rows=list(csv.DictReader(fp))
assert len(rows)==60
assert len({r['text'] for r in rows if r['text']})==20
for case in ['fade','combined','noise']:
    sample=[r for r in rows if r['case']==case]
    assert len({r['seed'] for r in sample})==20
    print(case,{key:sum(r[key]==r['text'] for r in sample) for key in ('previous','adaptive','triple')})
with Path(__file__).with_name('check.csv').open() as fp:
    checks=list(csv.DictReader(fp))
assert len(checks)==42
for fixed in ['False','True']:
    sample=[r for r in checks if r['same_channel']==fixed]
    assert len(sample)==21
    print('fixed', fixed, {key:sum(r[key]==r['text'] for r in sample[:-1]) for key in ('previous','adaptive','triple')})
    print('greeting',sample[-1])
