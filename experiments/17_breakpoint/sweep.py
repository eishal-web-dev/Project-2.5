"""Experiment 17: paired blackout sweep using the frozen Experiment 16 receiver."""
from pathlib import Path
import csv, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'16_blind'))
import experiment as e

LEVELS = (0,10,20,25,30,35,40,50,60,70,80)
def sweep(seed):
    rng=np.random.default_rng(seed+100000)
    text=e.GREETING if seed==48020 else ' '.join(
        ''.join(rng.choice(list('ABCDEFGHIJKLMNOPQRSTUVWXYZ'),4)) for _ in range(4))
    # Experiment 16 uses identical noise for its signal and noise controls.
    captures={case:(rx,start) for case,rx,start,_ in e.channel(text,seed)}
    clean,start=captures['no_outage']
    noise,_=captures['noise']
    n=e.FRAME*2*e.H
    edges=np.rint(np.linspace(0,n,101)).astype(int)
    rank=np.random.default_rng(seed+200000).permutation(100)
    section=slice(start,start+n)
    energy=np.add.reduceat((clean[section]-noise[section])**2,edges[:-1])
    rows=[]
    for level in LEVELS:
        rx=clean.copy()
        lost=rank<level
        for j in np.flatnonzero(lost):
            sl=slice(start+edges[j],start+edges[j+1])
            rx[sl]=noise[sl]
        y=e.acquire(rx)
        found=known=''
        err=None
        if y is not None:
            v=e.softbits(y)
            found,peak=e.blind(v)
            known=e.decode(v,round(start/120))
            err=(peak*120-start)*1000/e.fs
        rows.append(dict(seed=seed,loss_pct=level,energy_loss_pct=100*energy[lost].sum()/energy.sum(),
                         text=text,blind=found,known=known,acquired=int(y is not None),
                         start_error_ms=err,exact=int(found==text),known_exact=int(known==text)))
    return rows

if __name__=='__main__':
    with ThreadPoolExecutor(4) as pool,(ROOT/'trials.csv').open('w',newline='') as fp:
        for i,rows in enumerate(pool.map(sweep,range(48000,48021))):
            if not i:
                writer=csv.DictWriter(fp,fieldnames=rows[0])
                writer.writeheader()
            writer.writerows(rows)
            fp.flush()
            print(rows[0]['seed'],[r['exact'] for r in rows],flush=True)
