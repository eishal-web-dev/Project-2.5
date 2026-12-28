"""Audit trial coverage and calculate per-condition outcomes."""
from pathlib import Path
import csv
root=Path(__file__).resolve().parent
with (root/'trials.csv').open() as f:
    rows=list(csv.DictReader(f))
assert len(rows)==252
assert len({r['expected'] for r in rows if r['expected']})==21
for seed in range(50000,50021):
    sub=[r for r in rows if int(r['seed'])==seed]
    assert len({r['expected'] for r in sub if r['expected']})==1
    for loss in (0,50,60,100):
        group=[r for r in sub if int(r['loss_pct'])==loss]
        assert [r['band_hz'] for r in group]==['baseline','80','40']
        assert len({r['gap_start_sample'] for r in group})==1
        for r in group:
            assert bool(r['expected'])==(loss!=100)
            size=int(r['gap_samples'])
            assert size==2223360*loss//100
            assert 0<=int(r['gap_start_sample'])<=2223360-size
with (root/'summary.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['loss_pct','band_hz','scoring','exact_nonempty_of_20',
                'wrong_nonempty_of_20','blank_of_20','greeting_or_noise_result'])
    for loss in (0,50,60,100):
        for band in ('baseline','80','40'):
            sub=[r for r in rows if int(r['loss_pct'])==loss and r['band_hz']==band]
            assert [int(r['seed']) for r in sub]==list(range(50000,50021))
            for key in ('raw','weighted'):
                def outcome(r):
                    if not r[key]:
                        return 'blank'
                    return 'exact' if r[key]==r['expected'] else 'wrong'
                scores=list(map(outcome,sub))
                last=scores.pop()
                w.writerow([loss,band,key,*[scores.count(s) for s in ('exact','wrong','blank')],last])
for band in ('baseline','80','40'):
    noise=[r for r in rows if r['loss_pct']=='100' and r['band_hz']==band]
    print(band,'noise locks',sum(int(r['acquired']) for r in noise),'of',len(noise))
