"""Paired blackout test with shared timing and two combining rules."""
import sys,csv
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'25_adaptive'))
from receiver import receive
from transmitter import transmit
sys.path.insert(0,str(root.parent/'24_fading'))
import replay
from replay import np,e,names,hilbert,edge_tx,N

def trial(i):
    seed=base+i
    name=names[i%5]
    rng=np.random.default_rng(seed)
    msg=e.GREETING if i>=20 else ' '.join(''.join(rng.choice(list('ABCDEFGHIJKLMNOPQRSTUVWXYZ'),4)) for _ in range(4))
    x=hilbert(transmit(msg))
    w=np.loadtxt(replay.root/(name+'.csv'),delimiter=',')
    assert np.isclose(w.sum(),1) and w.min()>=0
    freq=np.arange(-12,12.01,.5)+rng.uniform(-.25,.25,w.shape)
    phase=rng.uniform(0,2*np.pi,w.shape)
    t=np.arange(N)/e.fs
    grid=np.arange(N//120+1)/400
    h=np.zeros((12,len(grid)),complex)
    for k in range(12):
        for a,f,p in zip(np.sqrt(w[k]),freq[k],phase[k]):
            h[k]+=a*np.exp(1j*(2*np.pi*f*grid+p))
    z=np.zeros_like(x)
    for k in range(12):
        lag=k*48
        z[lag:]+=x[:N-lag]*np.interp(t[lag:],grid,h[k])
    rotation=np.exp(2j*np.pi*(rng.uniform(-15,15)*t+.5*rng.uniform(-.165,-.092)*t*t))
    start=int(rng.integers(e.fs//2,10*e.fs))
    noise=rng.standard_normal(58*e.fs)
    signal=(z*rotation).real
    u=np.random.default_rng(seed+200000).random()
    rows=[]
    for loss in (0,):
        size=round(N*loss/100)
        pos=int(u*(N-size+1)) if size else 0
        rx=noise.copy()
        rx[start:start+N]+=signal
        a=start+pos
        rx[a:a+size]=noise[a:a+size]
        if loss==100:
            assert np.array_equal(rx,noise)
        row=dict(seed=seed,map=name,loss_pct=loss,gap_start=pos,gap_samples=size,
                 expected=msg if loss<100 else '')
        weighted,est=receive(rx, msg if loss==0 else None)
        row.update(weighted=weighted,
                   timing_ms='' if loss==100 else (est*120-start)/48)
        rows.append(row)
    return rows

if __name__=='__main__':
    base=59000 if '--fresh' in sys.argv else 58000
    path=root/('fresh.csv' if base==59000 else 'diagnostic.csv')
    with ThreadPoolExecutor(4) as pool,path.open('w',newline='') as fp:
        for i,rows in enumerate(pool.map(trial,range(1))):
            if i==0:
                w=csv.DictWriter(fp,fieldnames=rows[0])
                w.writeheader()
            w.writerows(rows)
            fp.flush()
            print(i,[r['loss_pct'] for r in rows if r['weighted']],flush=True)
