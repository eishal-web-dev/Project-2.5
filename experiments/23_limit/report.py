from pathlib import Path
import csv
root=Path(__file__).resolve().parent
with (root/'trials.csv').open() as fp:
    rows=list(csv.DictReader(fp))
losses=[75,80,85,90,100]
assert len(rows)==105
assert len({r['expected'] for r in rows if r['expected']})==21
for seed in range(55000,55021):
    group=[r for r in rows if int(r['seed'])==seed]
    assert [int(r['loss_pct']) for r in group]==losses
    assert len({r['expected'] for r in group[:-1]})==1
    for r in group:
        loss=int(r['loss_pct'])
        a,n=int(r['gap_start']),int(r['gap_samples'])
        assert n==round(2223360*loss/100) and 0<=a<=2223360-n
        if loss>75:
            assert a<=left and a+n>=right
        left,right=a,a+n
        assert bool(r['expected'])==(loss!=100)

def score(r):
    if not r['decoded']:
        return 'blank'
    return 'exact' if r['expected']==r['decoded'] else 'wrong'

with (root/'summary.csv').open('w',newline='') as fp:
    w=csv.writer(fp)
    w.writerow(['loss_pct','gap_s','exact_20','blank_20','wrong_20','greeting_or_noise','acquired_21'])
    for loss in losses:
        group=[r for r in rows if int(r['loss_pct'])==loss]
        assert [int(r['seed']) for r in group]==list(range(55000,55021))
        scores=list(map(score,group[:-1]))
        w.writerow([loss,int(group[0]['gap_samples'])/48000,
                    *[scores.count(k) for k in ('exact','blank','wrong')],
                    score(group[-1]),sum(int(r['acquired']) for r in group)])
print((root/'summary.csv').read_text())
