"""Experiment 20. Same energy, frame length, code, noise and propagation."""
import csv,sys,types
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import butter,sosfiltfilt
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'18_recovery'))
import test_link as link
from test_link import e,c
N=e.FRAME*2*e.H
M=12
# A layer visits every trellis step once. Disperse neighboring steps in time.
def order(stride):
    steps=np.arange(162)*stride%162
    perm=np.concatenate([4*steps+g for g in (0,1,2,3)])
    assert np.array_equal(np.sort(perm),np.arange(648))
    return perm

def coverage(p,marker):
    # One payload symbol per 60 ms. Count uncovered trellis steps.
    slots=np.r_[np.arange(2*marker,2*marker+324),np.arange(772-2*marker-324,772-2*marker)]
    lost=[]
    for a in range(772-464+1):
        visible=(slots<a)|(slots>=a+464)
        lost.append(162-len(np.unique(p[visible]//4)))
    return max(lost)

# Choose a stride with broad separation of nearby trellis steps, no trial data.
def spread(s):
    d=(np.arange(1,7)*pow(s,-1,162))%162
    return int(np.minimum(d,162-d).min())
stride=max((s for s in range(1,162) if np.gcd(s,162)==1),key=spread)
P=order(stride)
orig=c.interleave(648)
def transmit(text):
    old=link.faster(text).reshape(772,-1)
    payload=old[62:-62][np.argsort(orig)[P]]
    k=2*M
    return np.concatenate([old[:k],payload[:324],old[k:62],old[-62:-k],
                           payload[324:],old[-k:]]).ravel()
channel=types.FunctionType(e.channel.__code__,dict(vars(e),transmit=transmit))

def receive(rx):
    y=e.acquire(rx)
    if y is None:
        return '',None
    v=e.softbits(y)
    score=np.zeros(len(y)-772*e.K+1)
    for offset,marker in [(0,e.SYNC[0,:M]),(386-M,e.SYNC[1,-M:])]:
        for i,sign in enumerate(2*marker-1):
            j=(offset+i)*2*e.K
            score+=sign*v[j:j+len(score)]
    start=int(score.argmax())
    z=y[start:start+772*e.K].reshape(772,2,e.K//2).sum(axis=2)
    blocks=[z[2*M:2*M+324],z[-2*M-324:-2*M]]
    power=np.concatenate([gaussian_filter1d(b.sum(axis=1),1.25) for b in blocks])
    w=np.clip(power/max(np.percentile(power,85),1e-10),0,1.3)
    soft=np.diff(np.vstack(blocks),axis=1).ravel()*w
    return link.decode4(soft[np.argsort(P)[orig]]),start

def trial(seed):
    rng=np.random.default_rng(seed+100000)
    text=e.GREETING if seed==51020 else ' '.join(
        ''.join(rng.choice(list('ABCDEFGHIJKLMNOPQRSTUVWXYZ'),4)) for _ in range(4))
    u=np.random.default_rng(seed+200000).random()
    rows=[]
    for method,model in [('old',link.channel4),('new',channel)]:
        for key,rx,start,_ in model(text,seed):
            if key=='no_outage':
                clean=rx
            if key=='noise':
                noise=rx
        if method=='old':
            prev,t0=noise,start
        else:
            assert np.array_equal(prev,noise) and start==t0
        for loss,width in [(60,0),(60,40),(50,0),(0,0),(100,0)]:
            size=round(N*loss/100)
            pos=int(u*(N-size+1)) if size else 0
            a=start+pos
            x=clean.copy()
            x[a:a+size]=noise[a:a+size]
            if width:
                x=sosfiltfilt(butter(4,[680,720],fs=e.fs,btype='bandpass',output='sos'),x)
            if method=='old':
                _,result,est=link.decode(x,True)
            else:
                result,est=receive(x)
            rows.append(dict(seed=seed,method=method,loss=loss,width=width,pos=pos,
                expected=text if loss<100 else '',result=result,
                timing_ms='' if est is None or loss==100 else (est*120-start)/48))
    return rows

if __name__=='__main__':
    print('stride',stride,'worst uncovered old, reordered, relocated, combined',
          *(coverage(p,m) for m in [31,M] for p in [orig,P]),flush=True)
    x=transmit(e.GREETING)
    assert len(x)==N and np.isclose(x@x,link.faster(e.GREETING)@link.faster(e.GREETING))
    assert receive(np.pad(x,(48000,48000)))[0]==e.GREETING
    with ThreadPoolExecutor(4) as pool,(root/'trials.csv').open('w',newline='') as fp:
        for i,rows in enumerate(pool.map(trial,range(51000,51021))):
            if i==0:
                w=csv.DictWriter(fp,fieldnames=rows[0])
                w.writeheader()
            w.writerows(rows)
            fp.flush()
            print(i+1,[r['method'] for r in rows if r['loss']==60 and r['result']],flush=True)
