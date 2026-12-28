import numpy as np
from scipy.signal import correlate
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
FS = 250000

tx = np.memmap(
    ROOT / "data/tx.sigmf-data",
    dtype="<i2", mode="r"
).reshape(-1, 2)

rx = np.memmap(
    ROOT / "data/rx.sigmf-data",
    dtype="<i2", mode="r"
).reshape(-1, 2)

def complex_samples(x):
    return (x[:, 0].astype(np.float32)
            + 1j * x[:, 1].astype(np.float32))

# Use a 0.25-second reference segment.
start = 5 * FS
length = FS // 4

reference = complex_samples(
    tx[start:start + length]
)

# Search around the nominal start and lunar delay.
lo = int(0.5 * FS)
hi = int(5.0 * FS)

received = complex_samples(
    rx[start + lo:start + hi + length]
)

t = np.arange(len(received)) / FS

frequencies = np.arange(1210, 1281, 2)
delays = (lo + np.arange(hi-lo+1)) / FS

scores = []

for f in frequencies:
    corrected = received * np.exp(-2j*np.pi*f*t)
    corr = correlate(
        corrected, reference,
        mode="valid", method="fft"
    )
    scores.append(np.abs(corr)**2)

scores = np.asarray(scores)
k, j = np.unravel_index(
    np.argmax(scores), scores.shape
)

print("Best total offset:", delays[j], "s")
print("Best Doppler:", frequencies[k], "Hz")

power = 10*np.log10(
    np.maximum(scores / scores.max(), 1e-12)
)

fig, ax = plt.subplots(figsize=(12, 6))
im = ax.imshow(
    power, aspect="auto", origin="lower",
    extent=[delays[0], delays[-1],
            frequencies[0], frequencies[-1]],
    cmap="inferno", vmin=-35, vmax=0
)

ax.set_xlabel("Recording-relative offset (s)")
ax.set_ylabel("Doppler (Hz)")
ax.set_title("Project 2.5 - Preliminary radar acquisition")
fig.colorbar(im, label="Relative power (dB)")
fig.tight_layout()
fig.savefig(ROOT / "acquisition.png", dpi=180)

np.savez_compressed(
    ROOT / "acquisition.npz",
    delays=delays,
    frequencies=frequencies,
    power=power
)

print("Saved acquisition.png and acquisition.npz")
