"""Paired simulation with random phase, not a recorded channel replay."""
import sys,csv
from concurrent.futures import ThreadPoolExecutor
from model import root,names,np
from scipy.signal import hilbert
sys.path.insert(0,str(root.parent/'22_recovery'))
from edge import edge_tx,edge_receive,e,N

def trial(i):
    seed=56000+i
    name=names[i%5]
    rng=np.random.default_rng(seed)
    msg=e.GREETING if i>=20 else ' '.join(''.join(rng.choice(list('ABCDEFGHIJKLMNOPQRSTUVWXYZ'),4)) for _ in range(4))
    x=hilbert(edge_tx(msg))
    w=np.loadtxt(root/(name+'.csv'),delimiter=',')
    assert np.isclose(w.sum(),1) and w.min()>=0
    freq=np.arange(-12,12.01,.5)+rng.uniform(-.25,.25,w.shape)
    phase=rng.uniform(0,2*np.pi,w.shape)
    t=np.arange(N)/e.fs
    grid=np.arange(N//120+1)/400
    h=np.zeros((12,len(grid)),complex)
    for k in range(12):
        for a,f,p in zip(np.sqrt(w[k]),freq[k],phase[k]):
            h[k]+=a*np.exp(1j*(2*np.pi*f*grid+p))
    env=np.sqrt(np.sum(abs(h)**2,axis=0))
    z=np.zeros_like(x)
    for k in range(12):
        lag=k*48
        z[lag:]+=x[:N-lag]*np.interp(t[lag:],grid,h[k])
    rotation=np.exp(2j*np.pi*(rng.uniform(-15,15)*t+.5*rng.uniform(-.165,-.092)*t*t))
    start=int(rng.integers(e.fs//2,10*e.fs))
    noise=rng.standard_normal(58*e.fs)
    rows=[]
    for mode in ('flat','amplitude','complex','noise'):
        rx=noise.copy()
        if mode!='noise':
            s={'flat':x,'complex':z,'amplitude':x}[mode]
            y=(s*rotation).real
            if mode=='amplitude':
                y*=np.interp(t,grid,env)
            rx[start:start+N]+=y
        result,est=edge_receive(rx)
        rows.append(dict(seed=seed,map=name,mode=mode,expected=msg if mode!='noise' else '',
            decoded=result,acquired=int(est is not None),timing_ms='' if est is None or mode=='noise' else (est*120-start)/48))
    return rows

if __name__=='__main__':
    with ThreadPoolExecutor(4) as pool,(root/'trials.csv').open('w',newline='') as fp:
        for i,rows in enumerate(pool.map(trial,range(25))):
            if not i:
                w=csv.DictWriter(fp,fieldnames=rows[0])
                w.writeheader()
            w.writerows(rows)
            fp.flush()
            print(i,[r['mode'] for r in rows if r['decoded']],flush=True)
