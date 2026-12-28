"""Blind linear drift search with adaptive Morse slicing. Input is real 48 kHz."""
import numpy as np
from scipy.fft import fft, fftfreq, next_fast_len
from scipy.optimize import minimize
from benchmark import alphabet, fs, N

def track(rx, timing=False):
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
        return '',None
    def mix(params):
        df,dr=params
        return z*np.exp(-2j*np.pi*((carrier+df/T)*t+.5*(rate+dr/T**2)*t*t))
    fit=minimize(lambda v:-abs(mix(v).sum()),[0.,0.],method='Powell',
                 bounds=[(-.65,.65),(-3,3)],tol=1e-5)
    rate+=fit.x[1]/T**2
    y=mix([fit.x[0],0])
    y=(y*np.exp(-1j*np.angle(y.sum()))).real
    w=N//m
    blocks=[y[i:i+(len(y)-i)//w*w].reshape(-1,w).sum(axis=1) for i in range(w)]
    v=max(blocks,key=np.var)
    if timing:
        from timing import parse
        return parse(v),rate
    # Estimate a smooth amplitude envelope from squared on/off samples.
    from scipy.ndimage import gaussian_filter1d
    sigma=np.std(z.imag)*np.sqrt(w)
    rms=np.sqrt(np.maximum(gaussian_filter1d(v*v,3)-sigma**2,0))
    threshold=np.maximum(.68*rms,.35*np.percentile(v,85))
    bits=''.join(np.where(v>threshold,'1','0')).strip('0')
    words=[]
    for word in bits.split('00000'):
        letters=[]
        for letter in word.strip('0').split('00'):
            code=''.join('-' if len(run)>1 else '.' for run in letter.split('0') if run)
            if code:
                letters.append(alphabet.get(code,'?'))
        words.append(''.join(letters))
    return ' '.join(words),rate
