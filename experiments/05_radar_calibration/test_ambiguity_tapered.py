import numpy as np
from scipy.signal import correlate, find_peaks
from scipy.fft import fft, fftshift, fftfreq
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
fs = 250000
block = 2500
n = 6000
width = 501
injected_delay = 250
injected_doppler = -5.2667

raw = np.memmap(
    root.parent/"04_multi_echo/data/tx.sigmf-data",
    dtype="<i2",mode="r"
).reshape(-1,2)

def read(start,length):
    a = raw[start:start+length]
    return (a[:,0].astype(np.float32)
            + 1j*a[:,1].astype(np.float32))

matrix = np.zeros((n,width),dtype=np.complex64)

for i in range(n):
    start = i*block + width

    ref = read(start,block)
    ref = ref * np.hanning(block).astype(np.float32)

    y = read(
        start-injected_delay,
        block+width-1
    )

    t = (start+np.arange(len(y)))/fs

    y = y*np.exp(
        2j*np.pi*injected_doppler*t
    )

    c = correlate(
        y,ref,mode="valid",method="fft"
    )

    matrix[i] = c/np.sum(abs(ref)**2)

    if i%500 == 0:
        print(f"Processed {i}/{n}",flush=True)

spec = fftshift(
    fft(matrix*np.hanning(n)[:,None],axis=0),
    axes=0
)

power = abs(spec)**2
f = fftshift(fftfreq(n,block/fs))
delay = (np.arange(width)-injected_delay)/fs

db = 10*np.log10(
    np.maximum(power/power.max(),1e-12)
)

mask = np.ones(power.shape,dtype=bool)
mask[np.ix_(
    abs(f-injected_doppler)<0.1,
    abs(delay)<0.00004
)] = False

print("Maximum secondary peak dB:",
      10*np.log10(power[mask].max()/power.max()))

k,j = np.unravel_index(
    power.argmax(),power.shape
)

print("Injected Doppler:",injected_doppler)
print("Recovered Doppler:",f[k])
print("Recovered delay error:",delay[j])

fig,ax = plt.subplots(figsize=(12,7))

im = ax.imshow(
    db.T,origin="lower",aspect="auto",
    extent=[f[0],f[-1],
            delay[0]*1000,delay[-1]*1000],
    cmap="inferno",vmin=-50,vmax=0
)

ax.set_xlabel("Doppler (Hz)")
ax.set_ylabel("Relative delay (ms)")
ax.set_title("Single Synthetic Echo - Ambiguity Test")

fig.colorbar(im,label="Relative power (dB)")
fig.tight_layout()
fig.savefig(root/"synthetic_ambiguity_tapered.png",dpi=180)

print("Saved synthetic_ambiguity_tapered.png")
