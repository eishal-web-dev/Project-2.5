import numpy as np
from scipy.fft import fft, ifft
from scipy.ndimage import uniform_filter
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
data = root/"data"

fs = 250000
n = 60*fs
offset = 3.44
start = round(offset*fs)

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

raw = np.memmap(
    root.parent/"04_multi_echo/data/tx.sigmf-data",
    dtype="<i2", mode="r"
).reshape(-1,2)

x = (
    raw[:n,0].astype(np.float32)
    + 1j*raw[:n,1].astype(np.float32)
)
del raw
x /= np.sqrt(np.mean(abs(x)**2))

y = load("wsrt0",start,n)

t = (start+np.arange(n,dtype=np.float64))/fs

phase = 2*np.pi*(
    (1165.7279619415172)*t
    +0.5*(-0.16082670201240987)*t*t
)

y *= np.exp(-1j*phase).astype(np.complex64)

del phase,t

print("Computing full-period FFTs",flush=True)

X = fft(x,workers=2)
X = X.conj()
Y = fft(y,workers=2)

del x,y

freqs = np.arange(-20,20.01,0.5)
delays = offset+np.arange(10001)/fs-1

power = np.zeros(
    (len(freqs),len(delays)),
    dtype=np.float32
)

for i,f in enumerate(freqs):

    bins = round(f*60)

    z = np.roll(Y,-bins)
    z *= X

    c = ifft(z,workers=2,overwrite_x=True)

    power[i] = abs(c[:len(delays)])**2

    del c,z

    print(
        f"Processed {i+1}/{len(freqs)}: {f:+.1f} Hz",
        flush=True
    )

noise = np.median(
    power[:,(delays>=2.448)&(delays<=2.452)]
)

smooth = uniform_filter(power,size=(1,5))

db = 10*np.log10(
    np.maximum(smooth/noise,1e-12)
)

mask = np.ones(len(delays),dtype=bool)

fig,ax = plt.subplots(figsize=(12,9))

im = ax.imshow(
    db[:,mask].T,
    origin="lower",aspect="auto",
    extent=[
        freqs[0],freqs[-1],
        delays[mask][0],delays[mask][-1]
    ],
    cmap="viridis",vmin=0,vmax=35
)

ax.set_xlabel("Residual Doppler (Hz)")
ax.set_ylabel("Candidate lunar delay (s)")
ax.set_title(
    "Project 2.5 - Independent Recording Validation"
)

fig.colorbar(im,label="Power above background (dB)")
fig.tight_layout()

fig.savefig(
    root/"independent_radar.png",dpi=220
)

np.savez_compressed(
    root/"independent_radar.npz",
    power=power,
    delays=delays,
    frequencies=freqs
)

print("SUCCESS: Full-period radar map generated.")
