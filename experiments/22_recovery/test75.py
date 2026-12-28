"""Experiment 22. Duplicate the entire coded payload around a central marker."""
import csv,sys,types
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy.signal import butter,sosfiltfilt
from scipy.ndimage import gaussian_filter1d
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'20_burst'))
import run as old
from run import e,N,link,M

def transmit(text):
    # Preserve the old markers. Re-key the carrier for 15 ms half pulses.
    bits=link.c.bits(text.ljust(e.CAP))
    reg=0
    outputs=[]
    for b in bits:
        reg=((reg<<1)|int(b))&127
        outputs.extend(link.out[reg])
    payload=np.array(outputs)[old.P]
    def gate(a,n):
        return np.repeat(np.column_stack([1-a,a]).ravel(),n)
    copy=gate(payload,e.H//4)
    center=gate(np.r_[e.SYNC[0,M:],e.SYNC[1,:-M]],e.H)
    marks=np.r_[gate(e.SYNC[0,:M],e.H),copy,center,copy,gate(e.SYNC[1,-M:],e.H)]
    return 2*10**(-23/20)*marks*np.sin(2*np.pi*700*np.arange(N)/e.fs)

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
    z=y[start:start+772*e.K].reshape(1544,2,e.K//4).sum(axis=2)
    blocks=np.stack([z[4*M:4*M+648],z[-4*M-648:-4*M]])
    power=gaussian_filter1d(blocks.sum(axis=2),2.5,axis=1)
    w=np.clip(power/max(np.percentile(power,85),1e-10),0,1.3)
    soft=((blocks[:,:,1]-blocks[:,:,0])*w).sum(axis=0)
    return link.decode4(soft[np.argsort(old.P)[old.orig]]),start

sos=butter(4,[680,720],fs=e.fs,btype='bandpass',output='sos')
def trial(seed):
    rng=np.random.default_rng(seed+100000)
    text=e.GREETING if seed in (53020,54020) else ' '.join(
        ''.join(rng.choice(list('ABCDEFGHIJKLMNOPQRSTUVWXYZ'),4)) for _ in range(4))
    u=np.random.default_rng(seed+200000).random()
    rows=[]
    for method,model,decoder in [('old',old.channel,old.receive),('double',channel,receive)]:
        for key,rx,start,_ in model(text,seed):
            if key=='no_outage':
                clean=rx
            if key=='noise':
                noise=rx
        if method=='old':
            prev,t0=noise,start
        else:
            assert np.array_equal(prev,noise) and start==t0
        for loss,width in [(75,0),(75,40),(0,0),(100,0)]:
            size=round(N*loss/100)
            pos=int(u*(N-size+1)) if size else 0
            a=start+pos
            x=clean.copy()
            x[a:a+size]=noise[a:a+size]
            if width:
                x=sosfiltfilt(sos,x)
            result,est=decoder(x)
            rows.append(dict(seed=seed,method=method,loss=loss,width=width,pos=pos,
                expected=text if loss<100 else '',result=result,
                timing_ms='' if est is None or loss==100 else (est*120-start)/48))
    return rows

if __name__=='__main__':
    x=transmit(e.GREETING)
    assert len(x)==N and np.isclose(x@x,old.transmit(e.GREETING)@old.transmit(e.GREETING))
    assert receive(np.pad(x,(48000,48000)))[0]==e.GREETING
    with ThreadPoolExecutor(5) as pool,(root/'trials.csv').open('w',newline='') as fp:
        for i,rows in enumerate(pool.map(trial,range(53000,53021))):
            if i==0:
                w=csv.DictWriter(fp,fieldnames=rows[0])
                w.writeheader()
            w.writerows(rows)
            fp.flush()
            print(i+1,[(r['method'],r['width']) for r in rows if r['loss']==75 and r['result']],flush=True)
