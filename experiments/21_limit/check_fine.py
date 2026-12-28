import csv
from pathlib import Path
root=Path(__file__).resolve().parent
with (root/'fine.csv').open() as f:
    data=list(csv.DictReader(f))
assert len(data)==84
with (root/'trials.csv').open() as f:
    base=[r for r in csv.DictReader(f) if r['added_filter_hz']=='0']
for seed in range(52000,52021):
    paired=sorted([r for r in data+base if int(r['seed'])==seed and 65<=int(r['loss_pct'])<=70],key=lambda r:int(r['loss_pct']))
    assert [int(r['loss_pct']) for r in paired]==list(range(65,71))
    assert len({r['expected'] for r in paired})==1
    for left,right in zip(paired,paired[1:]):
        assert int(left['gap_start'])>=int(right['gap_start'])
        assert int(left['gap_start'])+int(left['gap_samples'])<=int(right['gap_start'])+int(right['gap_samples'])
for loss in range(66,70):
    group=[r for r in data if int(r['loss_pct'])==loss]
    assert all(r['decoded'] in ('',r['expected']) for r in group)
    print(loss,sum(bool(r['decoded']) for r in group[:-1]),group[-1]['decoded'] or 'blank')
