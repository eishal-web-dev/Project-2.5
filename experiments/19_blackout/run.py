"""Single burst erasure and fixed receiver passband, Experiment 18 decoder."""
import csv,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from scipy.signal import butter,sosfiltfilt
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'18_recovery'))
from test_link import channel4,decode,e

def trial(seed):
    rng=np.random.default_rng(seed+100000)
    text=e.GREETING if seed==50020 else ' '.join(
        ''.join(rng.choice(list('ABCDEFGHIJKLMNOPQRSTUVWXYZ'),4)) for _ in range(4))
    data={}
    for key,rx,start,_ in channel4(text,seed):
        if key!='outage':
            data[key]=rx
    n=e.FRAME*2*e.H
    u=np.random.default_rng(seed+200000).random()
    rows=[]
    for loss in (0,50,60,100):
        size=round(n*loss/100)
        pos=int(u*(n-size+1)) if size else 0
        a=start+pos
        x=data['no_outage'].copy()
        x[a:a+size]=data['noise'][a:a+size]
        if loss==100:
            assert np.array_equal(x,data['noise'])
        for width in (0,80,40):
            y=x
            if width:
                sos=butter(4,[700-width/2,700+width/2],fs=e.fs,btype='bandpass',output='sos')
                y=sosfiltfilt(sos,x)
            raw,weighted,est=decode(y,True)
            rows.append(dict(seed=seed,loss_pct=loss,band_hz=width or 'baseline',
                gap_start_sample=pos,gap_samples=size,expected=text if loss<100 else '',
                raw=raw,weighted=weighted,acquired=int(est is not None),
                timing_error_ms='' if est is None or loss==100 else (est*120-start)/48))
    return rows

if __name__=='__main__':
    with ThreadPoolExecutor(4) as pool,(root/'trials.csv').open('w',newline='') as fp:
        for i,rows in enumerate(pool.map(trial,range(50000,50021))):
            if i==0:
                w=csv.DictWriter(fp,fieldnames=rows[0])
                w.writeheader()
            w.writerows(rows)
            fp.flush()
            print(i+1,flush=True)
