import numpy as np
from scipy.signal import correlate
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
FS = 250000

def load(name):
    return np.memmap(
        ROOT / f"data/{name}.sigmf-data",
        dtype="<i2", mode="r"
    ).reshape(-1,2)

def segment(x, start, end):
    a = x[round(start*FS):round(end*FS)]
    return (a[:,0].astype(np.float32)
            + 1j*a[:,1].astype(np.float32))

tx = load("tx")
rx = load("wsrt0")

results = []

fig, axes = plt.subplots(2, 2, figsize=(14,9))

for i, ax in enumerate(axes.flat):

    start = 10 + 60*i
    reference = segment(tx, start, start+2)

    lo, hi = 3.43, 3.49
    y = segment(rx, start+lo, start+hi+2)

    t = np.arange(len(y))/FS
    n = len(reference)

    energy = np.concatenate(
        ([0], np.cumsum(abs(y)**2,
                        dtype=np.float64))
    )

    denominator = (
        (energy[n:]-energy[:-n])
        * np.sum(abs(reference)**2)
    )

    predicted = 1248.025 - 0.15934*(start+lo)
    freqs = np.arange(predicted-30,
                      predicted+30.01, 0.5)

    scores = []

    for f in freqs:
        phase = 2*np.pi*(f*t-0.5*0.15934*t*t)
        corrected = y*np.exp(-1j*phase)

        c = correlate(corrected, reference,
                      mode="valid", method="fft")

        scores.append(
            abs(c)**2 /
            np.maximum(denominator,1)
        )

    scores = np.asarray(scores)
    delays = lo-1+np.arange(scores.shape[1])/FS

    k,j = np.unravel_index(
        scores.argmax(), scores.shape
    )

    result = {
        "period": i+1,
        "delay_s": float(delays[j]),
        "doppler_hz": float(freqs[k]),
        "peak": float(scores.max()),
        "median": float(np.median(scores))
    }

    results.append(result)
    print(result, flush=True)

    db = 10*np.log10(
        np.maximum(scores/scores.max(),1e-12)
    )

    im = ax.imshow(
        db, origin="lower", aspect="auto",
        extent=[delays[0],delays[-1],
                freqs[0],freqs[-1]],
        cmap="inferno", vmin=-30,vmax=0
    )

    ax.set_title(f"Period {i+1}")
    ax.set_xlabel("Candidate delay (s)")
    ax.set_ylabel("Doppler (Hz)")

fig.suptitle(
    "Project 2.5 - Westerbork radar acquisition"
)

fig.tight_layout()
fig.savefig(ROOT/"wsrt_acquisition.png",dpi=180)

import json
(ROOT/"wsrt_results.json").write_text(
    json.dumps(results,indent=2)
)

print("Saved Westerbork acquisition results.")
