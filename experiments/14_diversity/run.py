"""Equal received energy stress test. Run from this folder."""
from pathlib import Path
import sys, csv
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy.signal import hilbert
root=Path(__file__).resolve().parent
sys.path[:0]=[str(root.parent/f) for f in ('12_ultra_weak','13_channel')]
from benchmark import encode,fs
from tracker import track
from diversity import acquire,combine

def trial(seed, repeat=False, personal=False, combined_only=False):
    rng=np.random.default_rng(seed)
    message=' '.join(''.join(rng.choice(list('ABCDEFGHIJKLMNOPQRSTUVWXYZ'),4)) for _ in range(4))
    if personal:
        message="HI, I'M EISHAL FROM PAKISTAN"
    x=hilbert(encode(message))
    t=np.arange(len(x))/fs
    pad=(round(fs*rng.uniform(2.4,2.7)),fs)
    rows=[]
    for case in ['fade','combined','noise']:
        if combined_only and case!='combined':
            continue
        frames=[]
        for j in range(3):
            if j==0:
                state=rng.bit_generator.state
            saved=rng.bit_generator.state
            if repeat:
                rng.bit_generator.state=state
            freq=rng.uniform(-15,15)
            rate=rng.uniform(-.165,-.092) if case=='combined' else 0
            signal=x.copy()
            if case=='combined':
                for ms,amp,df in [(3,.30,1.2),(9,.18,-3.1)]:
                    k=round(ms*.001*fs)
                    signal[k:]+=amp*x[:-k]*np.exp(1j*(rng.uniform(0,2*np.pi)+2*np.pi*df*t[k:]))
            s=(signal*np.exp(2j*np.pi*(freq*t+.5*rate*t*t))).real
            s*=1+.6*np.cos(2*np.pi*.25*t+rng.uniform(0,2*np.pi))
            s*=10**(-23/20)/np.sqrt(np.mean(s*s))
            s=np.pad(s,pad)
            if case=='noise':
                s.fill(0)
            if repeat and j:
                rng.bit_generator.state=saved
            noise=rng.standard_normal(len(s))
            if j==0:
                rx=s+noise
                old=track(rx,timing=True)[0]
                single=combine([acquire(rx)])
            frames.append(acquire(noise+s/np.sqrt(3)))
        rows.append(dict(seed=seed,case=case,text=message if case!='noise' else '',
                         previous=old,adaptive=single,triple=combine(frames),
                         acquired=sum(v is not None for v in frames)))
    return rows

if __name__=='__main__':
    with ThreadPoolExecutor(4) as pool,(root/'results.csv').open('w',newline='') as fp:
        for i,rows in enumerate(pool.map(trial,range(44000,44020))):
            if not i:
                writer=csv.DictWriter(fp,fieldnames=rows[0])
                writer.writeheader()
            writer.writerows(rows)
            fp.flush()
            print(i+1,flush=True)
