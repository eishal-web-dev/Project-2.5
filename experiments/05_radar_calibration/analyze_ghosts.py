import numpy as np
from scipy.signal import find_peaks, correlate
from scipy.ndimage import gaussian_filter1d
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent

data = np.load(
    root.parent/"04_multi_echo/radar_candidate.npz"
)

p = data["power"]
d = data["delays"]
f = data["frequencies"]

mask = (d >= 2.4555) & (d <= 2.4565)

profile = np.mean(p[:,mask],axis=1)
profile = gaussian_filter1d(profile,3)

db = 10*np.log10(
    np.maximum(profile/profile.max(),1e-12)
)

df = f[1]-f[0]

peaks,_ = find_peaks(
    db,
    prominence=3,
    distance=round(2/df)
)

print("DETECTED DOPPLER PEAKS")

for i in peaks:
    print(f"{f[i]:.4f} Hz: {db[i]:.2f} dB")

print("\nPEAK SPACING")
print(np.diff(f[peaks]))

a = db-np.mean(db)

ac = correlate(a,a,mode="full")
ac = ac[len(a)-1:]
ac = ac/ac[0]

lags = np.arange(len(ac))*df

pk,_ = find_peaks(ac,prominence=0.03)

print("\nREPEATING STRUCTURE CANDIDATES")

for i in pk:
    if 2 <= lags[i] <= 20:
        print(f"{lags[i]:.4f} Hz: {ac[i]:.4f}")

fig,ax = plt.subplots(figsize=(12,5))

ax.plot(f,db)
ax.scatter(f[peaks],db[peaks],color="red")
ax.set_xlabel("Residual Doppler (Hz)")
ax.set_ylabel("Relative power (dB)")
ax.set_title("Project 2.5 - Ghost Echo Analysis")
ax.grid(alpha=0.3)

fig.tight_layout()
fig.savefig(root/"ghost_analysis.png",dpi=180)

print("\nSaved ghost_analysis.png")
