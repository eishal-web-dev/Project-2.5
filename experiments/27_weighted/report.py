"""Check prior results and tabulate paired wins and losses."""
import csv
from pathlib import Path
root=Path(__file__).resolve().parent
def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))
prior=read(root.parent/'26_combined/trials.csv')
levels=[0,25,50,60,75,80,100]
messages=set()
out=[]
for name,base in [('trials',58000),('fresh',59000)]:
    rows=read(root/(name+'.csv'))
    assert len(rows)==len(prior)==175
    for j,(r,p) in enumerate(zip(rows,prior)):
        i=j//7
        assert int(r['seed'])==base+i and r['map']==p['map']
        loss=int(r['loss_pct'])
        assert loss==levels[j%7]
        a,n=int(r['gap_start']),int(r['gap_samples'])
        assert n==round(2223360*loss/100) and 0<=a<=2223360-n
        if loss>25:
            assert a<=left and a+n>=right
        left,right=a,a+n
        if base==58000:
            for key in ('seed','map','expected','adaptive','gap_start','gap_samples'):
                assert r[key]==p[key],(j,key)
            assert r['timing_ms']==p['adaptive_ms']
        if loss==100:
            assert not r['expected']
        else:
            assert r['expected']==rows[7*i]['expected'] and r['expected']
            if i<20:
                messages.add(r['expected'])
            else:
                assert r['expected']=="HI, I'M EISHAL FROM PAKISTAN"
    for loss in levels:
        sub=[r for r in rows if int(r['loss_pct'])==loss]
        def exact(key):
            return [bool(r['expected']) and r[key]==r['expected'] for r in sub]
        a,b=exact('adaptive'),exact('weighted')
        wrong=[sum(bool(r[k]) and r[k]!=r['expected'] for r in sub) for k in ('adaptive','weighted')]
        out.append([name,loss,sum(a[:20]),sum(b[:20]),sum(a[20:]),sum(b[20:]),
                    sum(y and not x for x,y in zip(a,b)),sum(x and not y for x,y in zip(a,b)),*wrong])
assert len(messages)==40
with (root/'summary.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['set','loss_pct','base_random','weighted_random','base_greeting','weighted_greeting',
                'gained_25','lost_25','wrong_base','wrong_weighted'])
    w.writerows(out)
print((root/'summary.csv').read_text())
