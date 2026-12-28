"""Exploratory follow-up on the same seeds, standard receiver only."""
import csv
from sweep import root,channel,receive,N,ThreadPoolExecutor
with (root/'trials.csv').open() as f:
    rows=[r for r in csv.DictReader(f) if r['added_filter_hz']=='0']

def refine(seed):
    group={int(r['loss_pct']):r for r in rows if int(r['seed'])==seed}
    text=group[65]['expected']
    import numpy as np
    u=np.random.default_rng(seed+200000).random()
    for key,rx,start,_ in channel(text,seed):
        if key=='no_outage':
            clean=rx
        if key=='noise':
            noise=rx
    out=[]
    for loss in range(66,70):
        size=round(N*loss/100)
        pos=int(u*(N-size+1))
        assert int(group[70]['gap_start'])<=pos<=int(group[65]['gap_start'])
        assert all((pos+size-int(group[p]['gap_start'])-int(group[p]['gap_samples']))*(loss-p)>=0 for p in (65,70))
        a=start+pos
        x=clean.copy()
        x[a:a+size]=noise[a:a+size]
        result,est=receive(x)
        out.append(dict(group[65],loss_pct=loss,gap_start=pos,gap_samples=size,
            decoded=result,acquired=int(est is not None),
            timing_ms='' if est is None else (est*120-start)/48))
    return out

if __name__=='__main__':
    assert len(rows)==126
    with ThreadPoolExecutor(5) as pool,(root/'fine.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0])
        w.writeheader()
        for group in pool.map(refine,range(52000,52021)):
            w.writerows(group)
