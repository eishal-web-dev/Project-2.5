"""Single contiguous blackout with the frozen Experiment 22 edge receiver."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import csv,sys
import numpy as np
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'22_recovery'))
from edge import edge_channel,edge_receive,e,N

def trial(seed):
    rng=np.random.default_rng(seed+100000)
    text=e.GREETING if seed==55020 else ' '.join(
        ''.join(rng.choice(list('ABCDEFGHIJKLMNOPQRSTUVWXYZ'),4)) for _ in range(4))
    u=np.random.default_rng(seed+200000).random()
    for key,rx,start,_ in edge_channel(text,seed):
        if key=='no_outage':
            clean=rx
        if key=='noise':
            noise=rx
    rows=[]
    for loss in (75,80,85,90,100):
        size=round(N*loss/100)
        pos=int(u*(N-size+1))
        a=start+pos
        x=clean.copy()
        x[a:a+size]=noise[a:a+size]
        if loss==100:
            assert np.array_equal(x,noise)
        result,est=edge_receive(x)
        rows.append(dict(seed=seed,loss_pct=loss,gap_start=pos,gap_samples=size,
            expected=text if loss<100 else '',decoded=result,acquired=int(est is not None),
            timing_ms='' if est is None or loss==100 else (est*120-start)/48))
    return rows

if __name__=='__main__':
    with ThreadPoolExecutor(5) as pool,(root/'trials.csv').open('w',newline='') as fp:
        for i,rows in enumerate(pool.map(trial,range(55000,55021))):
            if i==0:
                w=csv.DictWriter(fp,fieldnames=rows[0])
                w.writeheader()
            w.writerows(rows)
            fp.flush()
            print(i+1,[r['loss_pct'] for r in rows if r['decoded']],flush=True)
