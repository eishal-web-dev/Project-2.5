import numpy as np
import csv
from hybrid_receiver import hybrid
from transmitter import transmit,e

message = "HI, I'M EISHAL FROM PAKISTAN"

signal = transmit(message)
signal = signal/np.sqrt(np.mean(signal**2))

results = []

for segment in (4,64,124,184):

    background = np.load(
        f"wsrt_background_{segment}.npy"
    ).astype(np.float64)

    start = 5*e.fs
    end = start+len(signal)

    assert end <= len(background)

    noise_rms = np.sqrt(
        np.mean(background[start:end]**2)
    )

    for snr in (0,-5,-10,-15,-20,-25,-30,-35):

        amplitude = noise_rms*10**(snr/20)

        rx = background.copy()
        rx[start:end] += signal*amplitude

        traditional,ai,fusion,final,est = hybrid(rx)

        results.append(dict(
            segment=segment,
            snr_db=snr,
            expected=message,
            traditional=traditional,
            ai=ai,
            fusion=fusion,
            recovered=final,
            correct=int(final==message),
            false=int(bool(final) and final!=message)
        ))

        print(
            "Segment:",segment,
            "| SNR:",snr,
            "| Recovered:",repr(final),
            flush=True
        )

with open("real_injection_results.csv","w",newline="") as f:
    writer = csv.DictWriter(
        f,fieldnames=results[0].keys()
    )
    writer.writeheader()
    writer.writerows(results)

print("\nFINAL REAL INJECTION RESULTS")

for snr in (0,-5,-10,-15,-20,-25,-30,-35):
    group = [r for r in results if r["snr_db"]==snr]

    print(
        f"SNR {snr} dB | "
        f"Recovered {sum(r['correct'] for r in group)}/4 | "
        f"False {sum(r['false'] for r in group)}"
    )
