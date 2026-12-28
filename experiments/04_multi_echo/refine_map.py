import numpy as np
from pathlib import Path
from scipy.ndimage import uniform_filter
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
data = np.load(root/"radar_candidate.npz")

p = data["power"]
d = data["delays"]
f = data["frequencies"]

# Select the physical lunar delay region.
dm = (d >= 2.454) & (d <= 2.4695)
fm = (f >= -22) & (f <= 12)

region = p[np.ix_(fm,dm)]

# Average neighbouring power measurements.
smooth = uniform_filter(region,size=(12,8))

# Estimate background from an earlier delay region.
noise = np.median(
    p[:,(d>=2.442)&(d<=2.450)]
)

db = 10*np.log10(
    np.maximum(smooth/noise,1e-12)
)

fig,ax = plt.subplots(figsize=(12,9))

im = ax.imshow(
    db.T,
    origin="lower",
    aspect="auto",
    extent=[
        f[fm][0],f[fm][-1],
        d[dm][0],d[dm][-1]
    ],
    cmap="viridis",
    vmin=0,
    vmax=35
)

ax.set_xlabel("Residual Doppler (Hz)")
ax.set_ylabel("Candidate echo delay (s)")
ax.set_title(
    "Project 2.5 - Lunar Delay-Doppler Reconstruction"
)

fig.colorbar(im,label="Power above background (dB)")
fig.tight_layout()

fig.savefig(
    root/"lunar_radar_refined.png",
    dpi=220
)

print("Background power:",noise)
print("Maximum dB:",db.max())
print("Saved lunar_radar_refined.png")
