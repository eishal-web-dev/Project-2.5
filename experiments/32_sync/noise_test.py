"""Paired blackout test with shared timing and two combining rules."""
import sys,csv
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'25_adaptive'))
from oracle_receiver import receive
from transmitter import transmit
sys.path.insert(0,str(root.parent/'24_fading'))
import replay
from replay import np,e,names,hilbert,edge_tx,N

def trial(i, channel):
    seed=base+i
    name=names[channel]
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

    rows = []
    size = round(N*0.80)


    seconds = 4.632
    pos = round(seconds*e.fs)

    for scale in (1.0,0.8,0.6,0.4,0.2,0.0):

        background = noise*scale
        rx = background.copy()
        rx[start:start+N] += signal

        gap = start+pos
        rx[gap:gap+size] = background[gap:gap+size]

        result,est = receive(rx,gap_start=seconds)

        rows.append(dict(
            seed=seed,
            channel=name,
            noise=scale,
            expected=msg,
            recovered=result,
            correct=int(result==msg),
            false=int(bool(result) and result!=msg),
            timing_ms=(est*120-start)/48
        ))

    return rows


if __name__ == "__main__":
    base = 90000
    results = []

    with open(root/"noise_results.csv","w",newline="") as f:
        writer = None

        for channel in range(5):
            for i in range(20):
                rows = trial(i,channel)
                results.extend(rows)

                if writer is None:
                    writer = csv.DictWriter(
                        f,fieldnames=rows[0].keys()
                    )
                    writer.writeheader()

                writer.writerows(rows)
                f.flush()

                print(names[channel],base+i,
                      [r["noise"] for r in rows
                       if r["correct"]],flush=True)

    print("\nFINAL NOISE RESULTS")

    for scale in (1.0,0.8,0.6,0.4,0.2,0.0):
        group = [r for r in results if r["noise"]==scale]

        correct = sum(r["correct"] for r in group)
        false = sum(r["false"] for r in group)

        print(f"Noise {scale} | Recovery {correct}/100 | False {false}")
