import numpy as np
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent

with np.load(
    root.parent/"05_radar_calibration/full_period_radar.npz"
) as data:
    p = data["power"]
    d = data["delays"]
    f = data["frequencies"]

noise = np.median(
    p[:,(d>=2.448)&(d<=2.452)]
)

db = 10*np.log10(
    np.maximum(p/noise,1e-12)
)

for name,lo,hi in [
    ("Physical echo",2.4555,2.468),
    ("Early artifact",2.442,2.446),
    ("Late artifact",2.4775,2.4795)
]:
    idx = np.flatnonzero((d>=lo)&(d<=hi))
    i,j = np.unravel_index(
        p[:,idx].argmax(),
        (len(f),len(idx))
    )

    print("\nREGION:",name)
    print("Delay:",d[idx[j]])
    print("Doppler:",f[i])
    print("Power above background:",db[i,idx[j]])

fig,ax = plt.subplots(figsize=(12,9))

im = ax.imshow(
    db.T,
    origin="lower",
    aspect="auto",
    extent=[f[0],f[-1],d[0],d[-1]],
    cmap="viridis",
    vmin=0,vmax=55
)

ax.set_xlabel("Residual Doppler (Hz)")
ax.set_ylabel("Candidate delay (s)")
ax.set_title("Project 2.5 - Uncropped Radar Validation")

fig.colorbar(im,label="Power above background (dB)")
fig.tight_layout()
fig.savefig(root/"uncropped_radar.png",dpi=200)

print("\nSaved uncropped_radar.png")
