"""Validate pairings, report exact matches and count fully visible payload slots."""
from pathlib import Path
import csv
root=Path(__file__).resolve().parent
with (root/'trials.csv').open() as f:
    rows=list(csv.DictReader(f))
losses=(60,65,70,75,80,100)
assert len(rows)==252
assert len({r['expected'] for r in rows if r['expected']})==21
slots=list(range(24,348))+list(range(424,748))
def intact(row):
    a=int(row['gap_start'])
    b=a+int(row['gap_samples'])
    return sum((j+1)*2880<=a or j*2880>=b for j in slots)
for seed in range(52000,52021):
    sub=[r for r in rows if int(r['seed'])==seed]
    assert len({r['expected'] for r in sub if r['expected']})==1
    for loss in losses:
        pair=[r for r in sub if int(r['loss_pct'])==loss]
        assert [r['added_filter_hz'] for r in pair]==['0','40']
        assert len({(r['gap_start'],r['gap_samples'],r['expected']) for r in pair})==1
        r=pair[0]
        assert bool(r['expected'])==(loss<100)
        a=int(r['gap_start'])
        n=int(r['gap_samples'])
        assert n==round(2223360*loss/100) and 0<=a<=2223360-n
        if loss!=60:
            assert a<=left and a+n>=right
        left,right=a,a+n

def outcome(r):
    if not r['decoded']:
        return 'blank'
    return 'exact' if r['decoded']==r['expected'] else 'wrong'

with (root/'summary.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['loss_pct','gap_s','filter_hz','exact_20','wrong_20','blank_20',
                'greeting_or_noise','acquired_21','min_intact_21','max_intact_21'])
    for loss in losses:
        for width in (0,40):
            sub=[r for r in rows if int(r['loss_pct'])==loss and int(r['added_filter_hz'])==width]
            assert [int(r['seed']) for r in sub]==list(range(52000,52021))
            scores=list(map(outcome,sub[:-1]))
            visible=list(map(intact,sub))
            w.writerow([loss,int(sub[0]['gap_samples'])/48000,width,
                *[scores.count(k) for k in ('exact','wrong','blank')],outcome(sub[-1]),
                sum(int(r['acquired']) for r in sub),min(visible),max(visible)])
print((root/'summary.csv').read_text())
