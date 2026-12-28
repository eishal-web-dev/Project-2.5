import numpy as np
from scipy.fft import fft, ifft
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
data = root.parent/"04_multi_echo/data"

fs = 250000
n = 60*fs

def load(name,start,length):
    raw = np.memmap(
        data/f"{name}.sigmf-data",
        dtype="<i2",mode="r"
    ).reshape(-1,2)

    a = raw[start:start+length]

    return (
        a[:,0].astype(np.float32)
        + 1j*a[:,1].astype(np.float32)
    )

x = load("tx",0,n)
x /= np.sqrt(np.mean(abs(x)**2))

offset = 3.44
start = round(offset*fs)

y = load("wsrt0",start,n)

t = (start+np.arange(n,dtype=np.float64))/fs

phase = 2*np.pi*(
    (1248.025-5.2667)*t
    -0.5*0.15934*t*t
)

y *= np.exp(-1j*phase).astype(np.complex64)

del phase,t

print("Computing reference FFT",flush=True)
X = fft(x,workers=2)

print("Computing received FFT",flush=True)
Y = fft(y,workers=2)

Y *= X.conj()
c = ifft(Y,workers=2)

power = abs(c[:10001])**2
delays = offset+np.arange(len(power))/fs-1

mask = (delays>=2.454)&(delays<=2.4695)

indices = np.flatnonzero(mask)
peak = indices[np.argmax(power[mask])]

noise = np.median(
    power[(delays>=2.440)&(delays<=2.450)]
)

db = 10*np.log10(
    np.maximum(power/noise,1e-12)
)

print("Physical-region peak delay:",delays[peak])
print("Peak above background dB:",db[peak])

fig,ax = plt.subplots(figsize=(12,6))

ax.plot(delays,db,linewidth=0.8)
ax.axvspan(2.456,2.468,color="green",alpha=0.12)
ax.set_xlabel("Candidate lunar delay (s)")
ax.set_ylabel("Power above background (dB)")
ax.set_title("Project 2.5 - Full-period lunar echo slice")
ax.grid(alpha=0.3)

fig.tight_layout()
fig.savefig(root/"real_full_period.png",dpi=180)

np.savez_compressed(
    root/"real_full_period.npz",
    delays=delays,power=power
)

print("Saved real_full_period.png")
