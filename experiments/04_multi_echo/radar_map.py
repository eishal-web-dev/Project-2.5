import numpy as np
from scipy.signal import correlate
from scipy.fft import fft, fftshift, fftfreq
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
FS = 250000
BLOCK = 5000
DT = BLOCK / FS
N = 3000

def load(name):
    return np.memmap(
        ROOT / f"data/{name}.sigmf-data",
        dtype="<i2", mode="r"
    ).reshape(-1, 2)

def read(x, start, length):
    a = x[start:start+length]
    return (a[:,0].astype(np.float32)
            + 1j*a[:,1].astype(np.float32))

tx = load("tx")
rx = load("wsrt0")

lo = round(3.44 * FS)
hi = round(3.48 * FS)
width = hi-lo+1

matrix = np.zeros((N,width), dtype=np.complex64)

for i in range(N):
    start = i*BLOCK
    reference = read(tx,start,BLOCK)

    shift = round(-0.00000095*start)
    rstart = start+lo+shift

    y = read(rx,rstart,BLOCK+width-1)
    t = (rstart+np.arange(len(y)))/FS

    phase = 2*np.pi*(
        1248.025*t-0.5*0.15934*t*t
    )

    corrected = y*np.exp(-1j*phase)

    c = correlate(
        corrected,reference,
        mode="valid",method="fft"
    )

    matrix[i] = c/np.sum(abs(reference)**2)

    if i%300 == 0:
        print(f"Processed {i}/{N} blocks",flush=True)

window = np.hanning(N).astype(np.float32)

spectrum = fftshift(
    fft(matrix*window[:,None],axis=0,workers=2),
    axes=0
)

power = abs(spectrum)**2
freqs = fftshift(fftfreq(N,DT))
delays = (lo+np.arange(width))/FS-1

db = 10*np.log10(
    np.maximum(power/power.max(),1e-12)
)

k,j = np.unravel_index(power.argmax(),power.shape)

print("Strongest candidate delay:",delays[j])
print("Residual Doppler:",freqs[k])
print("Peak/median dB:",
      10*np.log10(power.max()/np.median(power)))

fig,ax = plt.subplots(figsize=(12,8))

im = ax.imshow(
    db.T,origin="lower",aspect="auto",
    extent=[
        freqs[0],freqs[-1],
        delays[0]*1000,delays[-1]*1000
    ],
    cmap="inferno",vmin=-35,vmax=0
)

ax.set_xlabel("Residual Doppler (Hz)")
ax.set_ylabel("Candidate delay (ms)")
ax.set_title("Project 2.5 - Westerbork radar map")

fig.colorbar(im,label="Relative power (dB)")
fig.tight_layout()

fig.savefig(ROOT/"lunar_radar_candidate.png",dpi=180)

np.savez_compressed(
    ROOT/"radar_candidate.npz",
    power=power,
    delays=delays,
    frequencies=freqs
)

print("SUCCESS: Radar candidate image generated.")
