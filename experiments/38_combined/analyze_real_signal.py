import numpy as np
import json
from pathlib import Path
from scipy.signal import welch

root = Path("../04_multi_echo/data")
results = {}

for name in ("rx","wsrt0"):

    meta = json.loads(
        (root/f"{name}.sigmf-meta").read_text()
    )

    fs = int(meta["global"]["core:sample_rate"])

    raw = np.memmap(
        root/f"{name}.sigmf-data",
        dtype="<i2",
        mode="r"
    ).reshape(-1,2)

    print("\nTELESCOPE:",name.upper(),flush=True)

    powers = []
    spectra = []
    clipped = 0

    for i in range(len(raw)//fs):
        block = raw[i*fs:(i+1)*fs]

        x = (
            block[:,0].astype(np.float32)
            + 1j*block[:,1].astype(np.float32)
        )

        powers.append(float(np.mean(abs(x)**2)))

        clipped += int(np.count_nonzero(
            (block == -32768) | (block == 32767)
        ))

        f,p = welch(
            x,fs=fs,nperseg=8192,
            return_onesided=False
        )

        spectra.append(p)

    powers = np.array(powers)
    spectrum = np.mean(spectra,axis=0)

    peak = float(f[np.argmax(spectrum)])

    contrast = float(
        10*np.log10(
            spectrum.max()/(np.median(spectrum)+1e-20)
        )
    )

    result = {
        "samples":len(raw),
        "duration_seconds":len(raw)/fs,
        "mean_power":float(powers.mean()),
        "minimum_power":float(powers.min()),
        "maximum_power":float(powers.max()),
        "strongest_frequency_offset_hz":peak,
        "peak_to_median_spectrum_db":contrast,
        "clipped_components":clipped,
        "lowest_power_second":int(powers.argmin()),
        "highest_power_second":int(powers.argmax())
    }

    results[name] = result

    print(json.dumps(result,indent=2))

    np.savez_compressed(
        f"{name}_spectrum.npz",
        frequency=f,
        spectrum=spectrum,
        power=powers
    )

Path("real_signal_analysis.json").write_text(
    json.dumps(results,indent=2)
)

print("\nREAL SIGNAL ANALYSIS COMPLETED")
