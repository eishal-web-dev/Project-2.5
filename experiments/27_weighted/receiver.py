"""Local phase reference from the two halves of each Manchester symbol."""
from pathlib import Path
import sys
import numpy as np
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/"24_fading"))
import replay
from edge import e,M,old,link

def paired(rx):
    # Preserve complex phase at 400 samples per second.
    t=np.arange(len(rx))/e.fs
    z=(rx*np.exp(-2j*np.pi*700*t)).reshape(-1,120).mean(1)
    # Marker correlation with phase-insensitive energy in 15 ms windows.
    a=np.r_[0,np.cumsum(z)]
    v=abs(a[6:]-a[:-6])**2
    v=np.r_[v,np.zeros(5)]
    metric=e.softbits(v)
    score=np.zeros(len(z)-772*e.K+1)
    for offset,marker in [(0,e.SYNC[0,:M]),(386-M,e.SYNC[1,-M:])]:
        for i,sign in enumerate(2*marker-1):
            j=(offset+i)*2*e.K
            score+=sign*metric[j:j+len(score)]
    start=int(score.argmax())+3
    # Refine timing by maximizing contrast over the repeated payload.
    def halves(s):
        frame=z[s:s+772*e.K].reshape(1544,2,6)
        return np.stack([frame[48:696],frame[-696:-48]]).sum(axis=-1)
    def contrast(s):
        b=halves(s)
        return np.mean(abs(abs(b[:,:,1])**2-abs(b[:,:,0])**2))
    start=max(range(max(0,start-6),min(len(score),start+7)),key=contrast)
    b=halves(start)
    pilot=b[:,:,1]+b[:,:,0]
    diff=b[:,:,1]-b[:,:,0]
    scores=(diff*pilot.conj()).real
    # Estimate the summed noise energy in a pair of 6-sample integrals.
    # Each complex sample averages 120 real audio samples.
    floor=12*np.var(rx[:int(.4*e.fs)])/120
    power=np.sum(abs(b)**2,axis=2)
    from scipy.ndimage import gaussian_filter1d
    strength=gaussian_filter1d(power,5,axis=1)
    excess=np.maximum(strength-floor,0)
    weight=excess/(excess+floor+1e-15)
    def decode(metrics):
        return link.decode4(metrics.sum(0)[np.argsort(old.P)[old.orig]])
    return decode(scores),decode(scores*weight),start
