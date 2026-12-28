import numpy as np
from scipy.signal import resample_poly, correlate
def measure(x):
 fs=12500
 a=resample_poly(x[23*250000:27*250000],1,20)
 b=resample_poly(x[271*25000:288*25000],1,20)
 scores=[]
 for df in range(2400,2601,2):
  y=b*np.exp(-2j*np.pi*df*np.arange(len(b))/fs)
  score=0
  for i in range(0,len(b),1250):
   v=y[i:i+1250]
   r=correlate(a,v,'valid')
   score+=abs(r[i+int(1.2*fs):i+int(1.9*fs)+1][::-1])**2/(np.vdot(v,v).real*np.mean(abs(a)**2)*len(v))
  scores.append(score/17)
 s=np.array(scores)
 k,j=np.unravel_index(s.argmax(),s.shape)
 return s[k],2400+2*k,2.2+j/fs

from pathlib import Path
from urllib.request import urlretrieve
import json
import matplotlib.pyplot as plt
URL = 'https://data.camras.nl/moon_radar_2026/2026-10-24_eme/'
def read(t):
    stem = f'dwingeloo_moon_2026_10_24_18_{t}_59_1299.650MHz_0.25Msps_ci16_le.sigmf-'
    for ext in ('meta','data'):
        path = Path(t+'.'+ext)
        if not path.exists():
            urlretrieve(URL+stem+ext, path)
    meta = json.loads(Path(t+'.meta').read_text())['global']
    assert meta['core:sample_rate']==250000 and meta['core:datatype']=='ci16_le'
    x = np.fromfile(t+'.data','<i2').astype('f').view('F')
    assert len(x)==250000*(17 if t=='01' else 33)
    return x

if __name__=='__main__':
    x=read('01').reshape(-1,2500)
    direct=abs(x.mean(1))
    shifted=abs(x@np.exp(-2j*np.pi*2575*np.arange(2500)/250000))/2500
    end1=(np.where(direct>20000)[0][-1]+1)/100
    end2=(np.where(shifted>200)[0][-1]+1)/100
    print('CW end times (s)',end1,end2,'difference', round(end2-end1,2))
    fig,ax=plt.subplots(figsize=(10,5))
    for t,color in [('10','#006a76'),('11','#c34821')]:
        x=read(t)
        s,f,d=measure(x)
        lag=2.2+np.arange(len(s))/12500
        print(t,'offset Hz',f,'delay s',round(d,5),'score',round(s.max(),4))
        ax.plot(lag,s,label=f'18:{t}:59 UTC   /   {f} Hz',color=color)
    ax.set(xlabel='Delay (seconds)',ylabel='Mean match score',xlim=(2.2,2.9),ylim=(0,1))
    ax.legend(frameon=False)
    ax.spines[['top','right']].set_visible(False)
    ax.grid(alpha=.16)
    ax.set_title('Project 2.5    /    Two Dwingeloo recordings peak near 2.47 seconds',loc='left',pad=15)
    fig.text(.08,.025,'CAMRAS   •   24 October 2026   /   Q65   /   Each curve uses its best frequency offset. Timing is uncalibrated.',fontsize=9)
    fig.tight_layout(rect=(0,.065,1,1))
    fig.savefig('delay.png',dpi=160)
