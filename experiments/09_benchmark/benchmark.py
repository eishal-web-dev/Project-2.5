import numpy as np
import json
import csv
from pathlib import Path
from scipy.fft import fft, ifft
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
predictions = json.loads(
    (root/"predictions_all.json").read_text()
)

out = root/"results"
out.mkdir(exist_ok=True)

def load(path, start, n):
    raw = np.memmap(
        path, dtype="<i2", mode="r"
    ).reshape(-1,2)

    a = raw[start:start+n]

    if len(a) != n:
        raise ValueError("Incomplete recording")

    return (
        a[:,0].astype(np.float32)
        + 1j*a[:,1].astype(np.float32)
    )

def process(p):
    name = p["dataset"]
    fs = int(p["sample_rate"])
    n = p["reference"]["period_samples"]
    period = n/fs

    predicted = p["predicted_delay_s"]
    tx_offset = p["metadata_tx_offset_s"]
    depth = p["lunar_depth_s"]

    start = round(
        (tx_offset + predicted - 0.005)*fs
    )

    x = load(
        root.parent/p["reference"]["path"],
        0,n
    )

    y = load(
        root/"data"/name/"wsrt0.sigmf-data",
        start,n
    )

    x /= np.sqrt(np.mean(abs(x)**2))

    t = (start+np.arange(n,dtype=np.float64))/fs

    phase = 2*np.pi*(
        p["predicted_doppler_hz"]*t
        + 0.5*p["doppler_drift_hz_s"]*t*t
    )

    y *= np.exp(-1j*phase).astype(np.complex64)

    del t,phase

    X = fft(x,workers=2).conj()
    Y = fft(y,workers=2)

    del x,y

    freqs = np.arange(-12,12.01,0.5)
    width = round(0.04*fs)+1

    delays = (
        start/fs + np.arange(width)/fs
        - tx_offset
    )

    power = np.zeros(
        (len(freqs),width),
        dtype=np.float32
    )

    for i,f in enumerate(freqs):
        bins = round(f*period)
        z = np.roll(Y,-bins)
        z *= X

        c = ifft(z,workers=2,overwrite_x=True)
        power[i] = abs(c[:width])**2

        del c,z

        if i%10 == 0:
            print(
                name,i+1,"/",len(freqs),
                flush=True
            )

    del X,Y

    physical = (
        (delays >= predicted-0.001)
        & (delays <= predicted+depth)
    )

    background = (
        (delays >= predicted-0.0045)
        & (delays <= predicted-0.002)
    )

    noise = float(np.median(power[:,background]))

    region = power[:,physical]
    i,j = np.unravel_index(
        np.argmax(region),region.shape
    )

    measured = float(delays[physical][j])
    residual = (measured-predicted)*1000
    doppler = float(freqs[i])

    peak_db = float(
        10*np.log10(region[i,j]/max(noise,1e-30))
    )

    result = {
        "dataset":name,
        "period_s":period,
        "predicted_delay_s":predicted,
        "measured_delay_s":measured,
        "delay_residual_ms":residual,
        "residual_doppler_hz":doppler,
        "peak_above_background_db":peak_db,
        "manual_doppler_adjustment_hz":0,
        "status":(
            "PASS" if abs(residual)<=1
            and abs(doppler)<=2 else "FAIL"
        )
    }

    db = 10*np.log10(
        np.maximum(power/max(noise,1e-30),1e-12)
    )

    fig,ax = plt.subplots(figsize=(10,7))

    im = ax.imshow(
        db.T,origin="lower",aspect="auto",
        extent=[
            freqs[0],freqs[-1],
            delays[0],delays[-1]
        ],
        cmap="viridis",vmin=0,vmax=40
    )

    ax.axhline(
        predicted,color="white",
        linestyle="--",label="Predicted near surface"
    )

    ax.axhline(
        predicted+depth,color="orange",
        linestyle="--",label="Predicted limb delay"
    )

    ax.set_xlabel("Residual Doppler (Hz)")
    ax.set_ylabel("Propagation delay (s)")
    ax.set_title("Project 2.5 - "+name)
    ax.legend(loc="upper right")

    fig.colorbar(im,label="Power above background (dB)")
    fig.tight_layout()

    fig.savefig(out/f"{name}.png",dpi=180)
    plt.close(fig)

    np.savez_compressed(
        out/f"{name}.npz",
        power=power,delays=delays,
        frequencies=freqs
    )

    return result

results = []

for p in predictions:
    print("\nPROCESSING:",p["dataset"],flush=True)

    try:
        result = process(p)
    except Exception as e:
        result = {
            "dataset":p["dataset"],
            "status":"ERROR",
            "error":str(e)
        }

    results.append(result)

    print(json.dumps(result,indent=2),flush=True)

    (out/"benchmark_results.json").write_text(
        json.dumps(results,indent=2)
    )

fields = list(dict.fromkeys(
    k for r in results for k in r
))

with (out/"benchmark_results.csv").open("w") as f:
    writer = csv.DictWriter(f,fieldnames=fields)
    writer.writeheader()
    writer.writerows(results)

passed = sum(r["status"]=="PASS" for r in results)

print("\nFINAL BENCHMARK")
print("Passed:",passed,"/",len(predictions))
print("Manual Doppler adjustments: NONE")
print("Results saved:",out)
