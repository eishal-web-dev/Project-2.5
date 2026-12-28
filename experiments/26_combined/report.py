"""Check pairings, count exact decodes, and distinguish timing from text recovery."""
import csv
from pathlib import Path
root=Path(__file__).resolve().parent
with (root/'trials.csv').open() as f:
    rows=list(csv.DictReader(f))
losses=[0,25,50,60,75,80,100]
maps=['18_15_53','18_59_33','19_39_49','20_26_57','21_37_58']
assert len(rows)==175
assert len({r['expected'] for r in rows if r['expected']})==21
for i in range(25):
    sub=[r for r in rows if int(r['seed'])==58000+i]
    assert [int(r['loss_pct']) for r in sub]==losses
    assert len({r['expected'] for r in sub[:-1]})==1
    for r in sub:
        loss=int(r['loss_pct'])
        a,n=int(r['gap_start']),int(r['gap_samples'])
        assert r['map']==maps[i%5]
        assert n==round(2223360*loss/100) and 0<=a<=2223360-n
        if loss>25:
            assert a<=left and a+n>=right
        left,right=a,a+n
        assert bool(r['expected'])==(loss!=100)
        if i>=20 and loss!=100:
            assert r['expected']=="HI, I'M EISHAL FROM PAKISTAN"

with (root/'summary.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['loss_pct','seconds','receiver','random_exact_20','greeting_exact_5',
                'blank_25','wrong_25','timing_within_5ms_25','blank_despite_close_timing'])
    for loss in losses:
        sub=[r for r in rows if int(r['loss_pct'])==loss]
        assert [int(r['seed']) for r in sub]==list(range(58000,58025))
        for key in ('original','adaptive'):
            s=['blank' if not r[key] else 'exact' if r[key]==r['expected'] else 'wrong' for r in sub]
            close=[bool(r[key+'_ms']) and abs(float(r[key+'_ms']))<=5 for r in sub]
            w.writerow([loss,int(sub[0]['gap_samples'])/48000,key,s[:20].count('exact'),
                        s[20:].count('exact'),s.count('blank'),s.count('wrong'),
                        sum(close) if loss<100 else '',
                        sum(ok and v=='blank' for ok,v in zip(close,s)) if loss<100 else ''])
print((root/'summary.csv').read_text())
