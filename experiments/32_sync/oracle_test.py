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

    positions = [
        0, 1, 2, 3, 4, 4.632,
        5, 6, 7, 8, 8.463, 9, 9.264
    ]

    for seconds in positions:
        pos = round(seconds*e.fs)
        assert pos+size <= N

        rx = noise.copy()
        rx[start:start+N] += signal

        a = start+pos
        rx[a:a+size] = noise[a:a+size]

        result,est = receive(rx, gap_start=seconds)

        rows.append(dict(
            seed=seed,
            channel=name,
            position=seconds,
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

    with open(root/"oracle_results.csv","w",newline="") as f:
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

                print(
                    names[channel],base+i,
                    [r["position"] for r in rows if r["correct"]],
                    flush=True
                )

    print("\nFINAL BLACKOUT POSITION RESULTS")

    for pos in sorted(set(r["position"] for r in results)):
        group = [r for r in results if r["position"]==pos]

        correct = sum(r["correct"] for r in group)
        false = sum(r["false"] for r in group)

        print(
            f"Start {pos:6.3f}s | "
            f"Recovered {correct}/{len(group)} | "
            f"False {false}"
        )
