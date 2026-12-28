"""Experiment 16. Fixed-size frames, unknown arrival, no received-power scaling."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import sys,csv
import numpy as np
from scipy.signal import hilbert
root=Path(__file__).resolve().parent
sys.path[:0]=[str(root.parent/d) for d in ('12_ultra_weak','14_diversity','15_coding')]
from diversity import acquire
from benchmark import fs
import coding

CAP=28
K=24 # 60 ms in 400 Hz baseband
H=2880
L=2*(5*CAP+22)
SYNC=np.random.default_rng(1600).integers(2,size=(2,31))
FRAME=L+SYNC.size
GREETING="HI, I'M EISHAL FROM PAKISTAN"

def transmit(text):
    assert 0<len(text)<=CAP
    bits=np.r_[SYNC[0],coding.encode(text.ljust(CAP),'fec'),SYNC[1]]
    gate=np.repeat(np.column_stack([1-bits,bits]).ravel(),H)
    return 2*10**(-23/20)*gate*np.sin(2*np.pi*700*np.arange(len(gate))/fs)

def channel(text,seed):
    rng=np.random.default_rng(seed)
    x=transmit(text)
    assert np.isclose(np.mean(x*x),10**(-23/10))
    t=np.arange(len(x))/fs
    a=hilbert(x)
    z=a.copy()
    for ms,amp,shift in [(3,.3,1.2),(9,.18,-3.1)]:
        k=round(ms*fs*.001)
        z[k:]+=amp*a[:-k]*np.exp(1j*(rng.uniform(0,2*np.pi)+2*np.pi*shift*t[k:]))
    f=rng.uniform(-15,15)
    rate=rng.uniform(-.165,-.092)
    s=(z*np.exp(2j*np.pi*(f*t+.5*rate*t*t))).real
    s*=1+.6*np.cos(.5*np.pi*t+rng.uniform(0,2*np.pi))
    start=int(rng.integers(fs//2,10*fs))
    noise=rng.standard_normal(58*fs)
    mask=np.zeros(len(s),bool)
    pos=rng.uniform(0,3)
    while pos<len(t)/fs:
        end=pos+rng.uniform(.25,1.75)
        mask[round(pos*fs):round(end*fs)]=True
        pos=end+rng.uniform(1,5)
    for case in ('no_outage','outage','noise'):
        rx=noise.copy()
        if case=='outage':
            s[mask]=0
        if case!='noise':
            rx[start:start+len(s)]+=s
        yield case,rx,start,float(mask.mean()) if case=='outage' else 0

def softbits(y):
    a=np.r_[0,np.cumsum(y)]
    return a[2*K:]-2*a[K:-K]+a[:-2*K]

def decode(v,start):
    metric=v[start+31*2*K:start+(31+L)*2*K:2*K]
    return coding.decode(metric,'fec').rstrip()

def blind(v):
    # Joint marker score across every valid arrival time; no CRC-guided retries.
    n=len(v)-(FRAME-1)*2*K
    score=np.zeros(n)
    for offset,marker in zip((0,31+L),SYNC):
        for i,sign in enumerate(2*marker-1):
            j=(offset+i)*2*K
            score+=sign*v[j:j+n]
    start=int(score.argmax())
    return decode(v,start),start

def trial(seed):
    rng=np.random.default_rng(seed+100000)
    text=GREETING if seed==47020 else ' '.join(''.join(rng.choice(list('ABCDEFGHIJKLMNOPQRSTUVWXYZ'),4)) for _ in range(4))
    rows=[]
    for case,rx,start,loss in channel(text,seed):
        y=acquire(rx)
        known=found=''
        peak=None
        if y is not None:
            v=softbits(y)
            found,peak=blind(v)
            if case!='noise':
                known=decode(v,round(start/120))
        active=case!='noise'
        rows.append(dict(seed=seed,case=case,expected=text if active else '',
            outage_fraction=loss,start_s=start/fs if active else '',
            estimated_s=peak/400 if peak is not None else '',
            error_ms=(peak/400-start/fs)*1000 if active and peak is not None else '',
            blind=found,known=known))
    return rows

if __name__=='__main__':
    with ThreadPoolExecutor(4) as pool,(root/'results.csv').open('w',newline='') as fp:
        for i,rows in enumerate(pool.map(trial,range(47000,47021))):
            if i==0:
                writer=csv.DictWriter(fp,fieldnames=rows[0])
                writer.writeheader()
            writer.writerows(rows)
            fp.flush()
            print(i+1,flush=True)
