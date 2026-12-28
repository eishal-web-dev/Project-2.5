import numpy as np
from scipy.fft import fft, ifft
from pathlib import Path
import json

root = Path(__file__).resolve().parent
fs = 250000
n = 60*fs

raw = np.memmap(
    root.parent/"04_multi_echo/data/tx.sigmf-data",
    dtype="<i2",mode="r"
).reshape(-1,2)

x = (
    raw[:n,0].astype(np.float32)
    + 1j*raw[:n,1].astype(np.float32)
)

print("Computing reference FFT...",flush=True)

X = fft(x,workers=2)
del x

ref = X.conj()
results = []

for f in [0,10.733333333,-10.733333333,11.5,-11.5]:

    bins = round(f*60)

    z = np.roll(X,-bins)
    z *= ref

    c = ifft(z,workers=2,overwrite_x=True)
    power = abs(c)**2

    if f == 0:
        baseline = float(power[0])

    peak = int(np.argmax(power))
    signed = peak if peak < n//2 else peak-n

    result = {
        "doppler_hz": bins/60,
        "peak_delay_ms": signed/fs*1000,
        "relative_power_db": float(
            10*np.log10(power[peak]/baseline)
        )
    }

    results.append(result)
    print(result,flush=True)

    del c,z,power

(root/"verified_ambiguity.json").write_text(
    json.dumps(results,indent=2)
)

print("Waveform ambiguity verification completed.")
