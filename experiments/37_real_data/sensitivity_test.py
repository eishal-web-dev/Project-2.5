import numpy as np
import csv
from hybrid_receiver import hybrid
from transmitter import transmit,e

rng = np.random.default_rng(37001)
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

    noise_rms = np.sqrt(
        np.mean(background[start:end]**2)
    )

    for snr in (-24,-25,-26,-27,-28,-29,-30):

        rx = background.copy()

        rx[start:end] += (
            signal*noise_rms*10**(snr/20)
        )

        t,a,f,h,est = hybrid(rx)

        results.append(dict(
            trial=i,
            segment=segment,
            snr=snr,
            expected=message,
            traditional=t,
            ai=a,
            fusion=f,
            recovered=h,
            correct=int(h==message),
            false=int(bool(h) and h!=message)
        ))

    print("Message",i+1,"/20 completed",flush=True)

with open("sensitivity_results.csv","w",newline="") as fp:
    w = csv.DictWriter(fp,fieldnames=results[0].keys())
    w.writeheader()
    w.writerows(results)

print("\nFINAL SENSITIVITY RESULTS")

for snr in (-24,-25,-26,-27,-28,-29,-30):
    group = [r for r in results if r["snr"]==snr]

    print(
        "SNR:",snr,
        "| Traditional:",sum(r["traditional"]==r["expected"] for r in group),
        "| AI:",sum(r["ai"]==r["expected"] for r in group),
        "| Hybrid:",sum(r["correct"] for r in group),
        "| False:",sum(r["false"] for r in group)
    )
