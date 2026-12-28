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
    ).reshape(-1, 2)

def segment(x, start, end):
    a = x[round(start*FS):round(end*FS)]
    return (a[:,0].astype(np.float32)
            + 1j*a[:,1].astype(np.float32))

tx = load("tx")
rx = load("rx")

reference = segment(tx, 239, 239.5)
freqs = np.arange(1190, 1231, 0.5)

def scan(start, end):
    y = segment(rx, start, end)
    t = np.arange(len(y))/FS

    energy = np.concatenate(
        ([0], np.cumsum(abs(y)**2, dtype=np.float64))
    )
    n = len(reference)
    window_energy = energy[n:] - energy[:-n]
    ref_energy = np.sum(abs(reference)**2)

    scores = []

    for f in freqs:
        corrected = y*np.exp(-2j*np.pi*f*t)
        c = correlate(corrected, reference,
                      mode="valid", method="fft")
        score = abs(c)**2 / np.maximum(
            window_energy*ref_energy, 1
        )
        scores.append(score)

    scores = np.asarray(scores)
    times = start + np.arange(scores.shape[1])/FS

    return times, scores

times, scores = scan(242.44, 242.99)
control_times, control = scan(244.44, 244.99)

k,j = np.unravel_index(scores.argmax(), scores.shape)

print("Best receive time:", times[j])
print("Recording-relative offset:", times[j]-239)
print("Delay assuming 1s TX offset:", times[j]-240)
print("Best Doppler:", freqs[k])
print("Peak normalized power:", scores.max())
print("Control maximum:", control.max())
print("Control median:", np.median(control))
print("Peak/control maximum ratio:",
      scores.max()/control.max())

fig, ax = plt.subplots(figsize=(12,6))

power = 10*np.log10(
    np.maximum(scores, 1e-15)
)

im = ax.imshow(
    power,
    origin="lower",
    aspect="auto",
    extent=[times[0]-240, times[-1]-240,
            freqs[0], freqs[-1]],
    cmap="inferno"
)

ax.axvline(2.455658, color="cyan",
           linestyle="--", label="JPL prediction")

ax.set_xlabel("Delay assuming 1s TX offset (s)")
ax.set_ylabel("Doppler (Hz)")
ax.set_title("Project 2.5 - Unclipped echo acquisition")
ax.legend()

fig.colorbar(im, label="Normalized match power (dB)")
fig.tight_layout()
fig.savefig(ROOT / "physical_match.png", dpi=180)

print("Saved physical_match.png")
