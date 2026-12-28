from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import csv,sys
import numpy as np
from scipy.signal import hilbert
import coding
root=Path(__file__).resolve().parent
sys.path[:0]=[str(root.parent/f) for f in ('12_ultra_weak','14_diversity')]
from benchmark import encode,fs
from diversity import acquire,combine

def binary(text,mode):
    marks=coding.encode(text,mode)
    gate=np.repeat(np.column_stack([1-marks,marks]).ravel(),2880)
    return gate*np.sin(2*np.pi*700*np.arange(len(gate))/fs)

def channel(audio,seed,case,energy):
    rng=np.random.default_rng(seed)
    t=np.arange(len(audio))/fs
    x=hilbert(audio)
    z=x.copy()
    for ms,amp,df in [(3,.30,1.2),(9,.18,-3.1)]:
        k=round(ms*.001*fs)
        z[k:]+=amp*x[:-k]*np.exp(1j*(rng.uniform(0,2*np.pi)+2*np.pi*df*t[k:]))
    f=rng.uniform(-15,15)
    drift=rng.uniform(-.165,-.092)
    y=(z*np.exp(2j*np.pi*(f*t+.5*drift*t*t))).real
    y*=1+.6*np.cos(.5*np.pi*t+rng.uniform(0,2*np.pi))
    if case=='blackout':
        y[(t+rng.uniform(0,4))%4<1]=0
    if case=='noise':
        y.fill(0)
    else:
        y*=np.sqrt(energy/np.sum(y*y))
    return np.pad(y,(round(fs*2.5),fs))

def trial(seed):
    rng=np.random.default_rng(seed)
    text=' '.join(''.join(rng.choice(list('ABCDEFGHIJKLMNOPQRSTUVWXYZ'),4)) for _ in range(4))
    if seed==46020:
        text="HI, I'M EISHAL FROM PAKISTAN"
    morse=encode(text)
    energy=len(morse)*10**(-23/10)
    rows=[]
    for case in ('combined','blackout','noise'):
        def receive(audio,copies):
            s=channel(audio,seed+1000,case,energy/copies)
            noise=np.random.default_rng(seed+2000)
            return [acquire(s+noise.standard_normal(len(s))) for _ in range(copies)]
        row=dict(seed=seed,case=case,text='' if case=='noise' else text,
                 morse_seconds=3*len(morse)/fs,morse=combine(receive(morse,3)))
        for mode in ('repeat','fec'):
            audio=binary(text,mode)
            y=receive(audio,1)[0]
            row['binary_seconds']=len(audio)/fs
            row[mode]=''
            if y is not None:
                # Known frame start and length, 2.5 ms per sample from acquire.
                halves=y[1000:1000+len(audio)//120].reshape(-1,2,24).sum(axis=2)
                row[mode]=coding.decode(halves[:,1]-halves[:,0],mode)
        rows.append(row)
    return rows

if __name__=='__main__':
    with ThreadPoolExecutor(4) as pool,(root/'results.csv').open('w',newline='') as fp:
        for i,rows in enumerate(pool.map(trial,range(46000,46021))):
            if not i:
                writer=csv.DictWriter(fp,fieldnames=rows[0])
                writer.writeheader()
            writer.writerows(rows)
            fp.flush()
            print(i+1,flush=True)
