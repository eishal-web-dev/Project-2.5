import numpy as np
import csv
from hybrid_receiver import hybrid
from transmitter import transmit,e

rng = np.random.default_rng(37002)
results = []

for i in range(20):

    message = ''.join(
        rng.choice(list("ABCDEFGHIJKLMNOPQRSTUVWXYZ"),28)
    )

    signal = transmit(message)
    signal /= np.sqrt(np.mean(signal**2))

    segment = (4,64,124,184)[i%4]

    background = np.load(
        f"wsrt_background_{segment}.npy"
    ).astype(np.float64)

    start = int(rng.integers(e.fs,10*e.fs))
    end = start+len(signal)

    rms = np.sqrt(np.mean(background[start:end]**2))

    for snr in (-10,-15,-20,-25):
        for loss in (0,25,50,60,75,80):

            damaged = signal.copy()
            size = round(len(signal)*loss/100)
            pos = (len(signal)-size)//2

            damaged[pos:pos+size] = 0

            rx = background.copy()
            rx[start:end] += damaged*rms*10**(snr/20)

            t,a,f,h,est = hybrid(rx)

            results.append(dict(
                trial=i,
                segment=segment,
                snr=snr,
                loss=loss,
                expected=message,
                traditional=t,
                ai=a,
                fusion=f,
                hybrid=h,
                math_ok=int(t==message),
                ai_ok=int(a==message),
                hybrid_ok=int(h==message),
                false=int(bool(h) and h!=message)
            ))

    print("Message",i+1,"/20 completed",flush=True)

with open("real_blackout_results.csv","w",newline="") as fp:
    w = csv.DictWriter(fp,fieldnames=results[0].keys())
    w.writeheader()
    w.writerows(results)

print("\nFINAL REAL BACKGROUND BLACKOUT RESULTS")

for snr in (-10,-15,-20,-25):
    print("\nSNR:",snr,"dB")

    for loss in (0,25,50,60,75,80):
        group = [
            r for r in results
            if r["snr"]==snr and r["loss"]==loss
        ]

        def total(key):
            return sum(r[key] for r in group)

        print(
            f"Loss {loss}% | "
            f"Math {total('math_ok')}/20 | "
            f"AI {total('ai_ok')}/20 | "
            f"Hybrid {total('hybrid_ok')}/20 | "
            f"False {total('false')}"
        )
