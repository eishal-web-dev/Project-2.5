"""Paired blackout test with shared timing and two combining rules."""
import sys,csv
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'25_adaptive'))
from hybrid_receiver import hybrid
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


    segment = (4,64,124,184)[i%4]

    background = np.load(
        root.parent/"37_real_data"/
        f"wsrt_background_{segment}.npy"
    ).astype(np.float64)

    assert len(background)==58*e.fs

    bg_rms = np.sqrt(
        np.mean(background[start:start+N]**2)
    )

    reference_rms = np.sqrt(np.mean(x.real**2))

    rows = []

    for mode,wave in (
        ("direct",x.real),
        ("lunar",signal)
    ):
        for snr in (-15,-20,-25):

            amplitude = (
                bg_rms*10**(snr/20)/reference_rms
            )

            actual_snr = 20*np.log10(
                np.sqrt(np.mean(wave**2))
                *amplitude/bg_rms
            )

            for loss in (0,50,75,80):

                damaged = wave.copy()

                size = round(N*loss/100)
                pos = (N-size)//2

                damaged[pos:pos+size] = 0

                rx = background.copy()
                rx[start:start+N] += damaged*amplitude

                traditional,ai,fusion,result,est = hybrid(rx)

                rows.append(dict(
                    seed=seed,
                    channel=name,
                    segment=segment,
                    mode=mode,
                    snr=snr,
                    measured_snr=actual_snr,
                    loss=loss,
                    expected=msg,
                    traditional=traditional,
                    ai=ai,
                    fusion=fusion,
                    recovered=result,
                    math_ok=int(traditional==msg),
                    ai_ok=int(ai==msg),
                    hybrid_ok=int(result==msg),
                    false=int(bool(result) and result!=msg)
                ))

    return rows


if __name__=="__main__":
    base = 600000
    results = []

    with open(root/"combined_results.csv",
              "w",newline="") as fp:

        writer = None

        for i in range(20):
            rows = trial(i,i%5)

            if writer is None:
                writer = csv.DictWriter(
                    fp,fieldnames=rows[0].keys()
                )
                writer.writeheader()

            writer.writerows(rows)
            fp.flush()
            results.extend(rows)

            print("Transmission",i+1,
                  "/20 completed",flush=True)

    print("\nFINAL COMBINED RESULTS")

    for mode in ("direct","lunar"):
        print("\nMODE:",mode)

        for snr in (-15,-20,-25):
            for loss in (0,50,75,80):

                group = [
                    r for r in results
                    if r["mode"]==mode
                    and r["snr"]==snr
                    and r["loss"]==loss
                ]

                def total(key):
                    return sum(r[key] for r in group)

                print(
                    f"SNR {snr} | Loss {loss}% | "
                    f"Math {total('math_ok')}/20 | "
                    f"AI {total('ai_ok')}/20 | "
                    f"Hybrid {total('hybrid_ok')}/20 | "
                    f"False {total('false')}"
                )
