import numpy as np
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent

with np.load(
    root.parent/"05_radar_calibration/full_period_radar.npz"
) as a:
    power = a["power"]
    delays = a["delays"]
    freqs = a["frequencies"]

D, F = np.meshgrid(delays, freqs)

# Approximate lunar geometry
tau0 = 2.455885
depth = 0.011590685
fmax = 11.0
margin = 0.0005

u = np.clip(F/fmax,-1,1)

boundary = tau0 + depth*(1-np.sqrt(1-u*u))

mask = (
    (np.abs(F) <= fmax)
    & (D >= boundary-margin)
    & (D <= tau0+depth+margin)
)

background = np.median(power)
db = 10*np.log10(
    np.maximum(power,1e-30)/max(background,1e-30)
)

selected = np.ma.masked_where(~mask,db)

fig, axes = plt.subplots(1,2,figsize=(15,8))

for ax, data, title in [
    (axes[0],db,"Original reconstruction"),
    (axes[1],selected,"Physics-constrained selection")
]:
    im = ax.pcolormesh(
        freqs,delays,data.T,
        shading="auto",
        cmap="viridis",
        vmin=0,vmax=35
    )
    ax.set_title(title)
    ax.set_xlabel("Residual Doppler (Hz)")
    ax.set_ylabel("Delay (s)")
    fig.colorbar(im,ax=ax,label="Power above median (dB)")

fig.suptitle("Project 2.5 - Physics-constrained lunar radar")
fig.tight_layout()

fig.savefig(
    root/"physics_reconstruction.png",
    dpi=220
)

idx = np.unravel_index(
    np.argmax(np.where(mask,power,-np.inf)),
    power.shape
)

results = {
    "assumed_near_surface_delay_s":tau0,
    "assumed_lunar_depth_s":depth,
    "assumed_doppler_half_width_hz":fmax,
    "selected_peak_delay_s":float(delays[idx[1]]),
    "selected_peak_doppler_hz":float(freqs[idx[0]]),
    "selected_peak_above_median_db":float(db[idx]),
    "retained_grid_fraction":float(mask.mean())
}

(root/"reconstruction_results.json").write_text(
    json.dumps(results,indent=2)
)

print(json.dumps(results,indent=2))
print("SUCCESS: Physics-constrained reconstruction generated.")
