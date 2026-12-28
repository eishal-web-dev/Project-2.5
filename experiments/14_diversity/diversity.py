"""Blind linear drift search with adaptive Morse slicing. Input is real 48 kHz."""
import numpy as np
from scipy.fft import fft, fftfreq, next_fast_len
from scipy.optimize import minimize
from benchmark import alphabet, fs, N

def acquire(rx):
    m=120
    a=rx[:len(rx)//m*m]
    t=np.arange(len(a))/fs
    z=(a*np.exp(-2j*np.pi*700*t)).reshape(-1,m).mean(axis=1)
    t=(np.arange(len(z))-(len(z)-1)/2)*m/fs
    T=len(z)*m/fs
    nfft=next_fast_len(2*len(z))
    f=fftfreq(nfft,m/fs)
    indices=np.flatnonzero(abs(f)<=50)
    best=-1
    for slope in np.linspace(-.22,.22,int(np.ceil(.44*T*T/3))+1):
        spec=abs(fft(z*np.exp(-1j*np.pi*slope*t*t),nfft))[indices]
        k=spec.argmax()
        if spec[k]>best:
            best=spec[k]
            carrier=f[indices[k]]
            rate=slope
    if best < 5*np.linalg.norm(z):
        return None
    def mix(params):
        df,dr=params
        return z*np.exp(-2j*np.pi*((carrier+df/T)*t+.5*(rate+dr/T**2)*t*t))
    fit=minimize(lambda v:-abs(mix(v).sum()),[0.,0.],method='Powell',
                 bounds=[(-.65,.65),(-3,3)],tol=1e-5)
    rate+=fit.x[1]/T**2
    y=mix([fit.x[0],0])
    y=(y*np.exp(-1j*np.angle(y.sum()))).real
    w=N//m
    return y

def parse(cost):
    # Dynamic programming over Morse letters with arbitrary word lengths.
    codes={c:'0'.join('111' if s=='-' else '1' for s in seq)
           for seq,c in alphabet.items()}
    scores={c:np.correlate(cost,np.array(list(bits),float),'valid')
            for c,bits in codes.items()}
    best=[(0.,'','')]*(len(cost)+1)
    for start in range(len(cost)):
        prev,word,bits=min([(0.,'','')]+[
            (best[start-gap][0],best[start-gap][1]+sep,best[start-gap][2]+'0'*gap)
            for gap,sep in [(3,''),(7,' ')] if start>=gap and best[start-gap][0]<0])
        if not bits:
            bits='0'*start
        for c,code in codes.items():
            end=start+len(code)
            if end<=len(cost):
                val=prev+scores[c][start]
                if val<best[end][0]:
                    best[end]=(val,word+c,bits+code)
    _,text,bits=min(best)
    return text,np.array(list(bits.ljust(len(cost),'0')),float)

def combine(samples):
    # Aligned frames with independent carrier estimation and common dot clock.
    samples=[v for v in samples if v is not None]
    if not samples:
        return ''
    y=np.array(samples)
    w=N//120
    def clock(i):
        return y[:,i:i+(y.shape[1]-i)//w*w].reshape(len(y),-1,w).sum(2)
    v=max((clock(i) for i in range(w)),key=lambda x:np.var(x.sum(0)))
    phase=np.arange(v.shape[1])*2*np.pi*.12*.25
    design=np.column_stack([np.ones(len(phase)),np.sin(phase),np.cos(phase)])
    marks=(v.mean(0)>.45*np.percentile(v.mean(0),85)).astype(float)
    for _ in range(4):
        # Estimate each path's amplitude and fade phase from provisional marks.
        coef=np.linalg.lstsq(design*marks[:,None],v.T,rcond=None)[0]
        gain=np.maximum((design@coef).T,0)
        cost=np.sum(gain*(.5*gain-v),axis=0)
        text,new=parse(cost)
        if np.array_equal(new,marks):
            break
        marks=new
    return text
