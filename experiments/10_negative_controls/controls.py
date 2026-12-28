import numpy as np
import json
import csv
from pathlib import Path
from scipy.fft import fft, ifft

root = Path(__file__).resolve().parent
bench = root.parent/"09_benchmark"

protocol = json.loads(
    (root/"protocol.json").read_text()
)

predictions = json.loads(
    (bench/"predictions_all.json").read_text()
)

rng = np.random.default_rng(
    protocol["random_seed"]
)

out = root/"results"
out.mkdir(exist_ok=True)

def load(path,start,n):
    raw = np.memmap(
        path,dtype="<i2",mode="r"
    ).reshape(-1,2)

    a = raw[start:start+n]

    if len(a)!=n:
        raise ValueError("Incomplete recording")

    return (
        a[:,0].astype(np.float32)
        + 1j*a[:,1].astype(np.float32)
    )

def run_control(p,mode):
    name = p["dataset"]
    fs = int(p["sample_rate"])
    n = p["reference"]["period_samples"]
    period = n/fs

    predicted = p["predicted_delay_s"]
    offset = p["metadata_tx_offset_s"]

    start = round(
        (offset+predicted-0.005)*fs
    )

    ref = root.parent/p["reference"]["path"]

    rx = bench/"data"/name/"wsrt0.sigmf-data"

    if mode=="wrong_zadoff_chu_reference":
        if period==60:
            ref = bench/"data/reference/tx30.sigmf-data"
        else:
            ref = root.parent/"04_multi_echo/data/tx.sigmf-data"

    if mode=="random_reference":
        x = rng.standard_normal(n,dtype=np.float32)
        x = x.astype(np.complex64)
        x.imag = rng.standard_normal(n,dtype=np.float32)
    else:
        x = load(ref,0,n)

    x /= np.sqrt(np.mean(abs(x)**2))

    if mode=="noise_only":
        baseline = load(rx,244*fs,fs)
        sigma = np.sqrt(np.mean(abs(baseline)**2)/2)

        y = rng.standard_normal(n,dtype=np.float32)
        y = y.astype(np.complex64)
        y.imag = rng.standard_normal(n,dtype=np.float32)
        y *= sigma

        del baseline
    else:
        y = load(rx,start,n)

    doppler = p["predicted_doppler_hz"]

    if mode=="wrong_doppler_prediction":
        doppler += 100.0

    t = (start+np.arange(n,dtype=np.float64))/fs

    phase = 2*np.pi*(
        doppler*t
        + 0.5*p["doppler_drift_hz_s"]*t*t
    )

    y *= np.exp(-1j*phase).astype(np.complex64)

    del phase,t

    X = fft(x,workers=2).conj()
    Y = fft(y,workers=2)

    del x,y

    freqs = np.arange(-12,12.01,0.5)
    width = round(0.04*fs)+1

    delays = (
        start/fs + np.arange(width)/fs
        - offset
    )

    power = np.zeros(
        (len(freqs),width),
        dtype=np.float32
    )

    for i,f in enumerate(freqs):
        z = np.roll(Y,-round(f*period))
        z *= X

        c = ifft(z,workers=2,overwrite_x=True)

        power[i] = abs(c[:width])**2

        del c,z

    del X,Y

    physical = (
        (delays>=predicted-0.001)
        & (delays<=predicted+p["lunar_depth_s"])
    )

    background = (
        (delays>=predicted-0.0045)
        & (delays<=predicted-0.002)
    )

    noise = float(np.median(power[:,background]))

    region = power[:,physical]

    i,j = np.unravel_index(
        np.argmax(region),region.shape
    )

    measured = float(delays[physical][j])
    residual = (measured-predicted)*1000
    residual_doppler = float(freqs[i])

    peak_db = float(
        10*np.log10(
            region[i,j]/max(noise,1e-30)
        )
    )

    detected = bool(
        abs(residual)
        <= protocol["maximum_delay_residual_ms"]
        and abs(residual_doppler)
        <= protocol["maximum_doppler_residual_hz"]
        and peak_db
        >= protocol["provisional_minimum_peak_above_background_db"]
    )

    expected = mode=="correct_reference"

    return {
        "dataset":name,
        "control":mode,
        "period_s":period,
        "delay_residual_ms":residual,
        "residual_doppler_hz":residual_doppler,
        "peak_above_background_db":peak_db,
        "detected":detected,
        "expected_detection":expected,
        "status":"PASS" if detected==expected else "FAIL"
    }

results = []

for p in predictions:
    for mode in protocol["controls"]:

        print(
            "\nTEST:",p["dataset"],mode,
            flush=True
        )

        try:
            result = run_control(p,mode)
        except Exception as e:
            result = {
                "dataset":p["dataset"],
                "control":mode,
                "status":"ERROR",
                "error":str(e)
            }

        results.append(result)

        print(json.dumps(result,indent=2),flush=True)

        (out/"control_results.json").write_text(
            json.dumps(results,indent=2)
        )

fields = list(dict.fromkeys(
    k for r in results for k in r
))

with (out/"control_results.csv").open("w") as f:
    writer = csv.DictWriter(f,fieldnames=fields)
    writer.writeheader()
    writer.writerows(results)

tp = sum(
    r.get("detected")==True
    and r.get("expected_detection")==True
    for r in results
)

fp = sum(
    r.get("detected")==True
    and r.get("expected_detection")==False
    for r in results
)

tn = sum(
    r.get("detected")==False
    and r.get("expected_detection")==False
    for r in results
)

fn = sum(
    r.get("detected")==False
    and r.get("expected_detection")==True
    for r in results
)

summary = {
    "total_tests":len(results),
    "true_positives":tp,
    "true_negatives":tn,
    "false_positives":fp,
    "false_negatives":fn,
    "errors":sum(r["status"]=="ERROR" for r in results),
    "observed_false_positive_rate":fp/(fp+tn) if fp+tn else None,
    "observed_sensitivity":tp/(tp+fn) if tp+fn else None
}

(out/"summary.json").write_text(
    json.dumps(summary,indent=2)
)

print("\nFINAL CONTROL RESULTS")
print(json.dumps(summary,indent=2))
