import numpy as np
import json
import hashlib
from pathlib import Path
from datetime import datetime
from astroquery.jplhorizons import Horizons
from astropy.time import Time, TimeDelta

root = Path(__file__).resolve().parent

C = 299792.458
AU = 149597870.7
R = 1737.4

stations = {
    "dwingeloo": {
        "lon": 6.396,
        "lat": 52.812,
        "elevation": 0.015,
        "body": 399
    },
    "westerbork": {
        "lon": 6.604,
        "lat": 52.915,
        "elevation": 0.015,
        "body": 399
    }
}

refs = [
    root.parent/"04_multi_echo/data/tx.sigmf-meta",
    root/"data/reference/tx30.sigmf-meta"
]

references = {}

for ref in refs:
    g = json.loads(ref.read_text())["global"]
    raw = ref.with_suffix(".sigmf-data")

    with raw.open("rb") as f:
        digest = hashlib.file_digest(f,"sha512").hexdigest()

    assert digest == g["core:sha512"], f"Checksum failed: {raw}"

    references[g["core:description"]] = {
        "path": str(raw.relative_to(root.parent)),
        "period_samples": int(g["tx:period_samples"]),
        "root": int(g["zc:root"]),
        "chip_rate": int(g["zc:chip_rate"]),
        "period_s": g["tx:period_samples"]/g["core:sample_rate"]
    }

    print("Reference verified:",raw.name,flush=True)

results = []

for meta in sorted((root/"data").glob("*/wsrt0.sigmf-meta")):

    m = json.loads(meta.read_text())
    g = m["global"]
    c = m["captures"][0]

    desc = g["core:description"].split(";")
    waveform = desc[0].removesuffix(".sigmf-meta")

    ref = references[waveform]

    start = Time(c["core:datetime"],scale="utc")
    freq = float(c["core:frequency"])

    tx_offset = float(desc[2]) - start.unix

    seconds = np.arange(0,241,30)
    epochs = start + TimeDelta(seconds,format="sec")

    tables = {}

    print("\nDATASET:",meta.parent.name,flush=True)

    for name, station in stations.items():

        print("Querying JPL:",name,flush=True)

        eph = Horizons(
            id="301",
            location=station,
            epochs=epochs.jd.tolist()
        ).ephemerides()

        eph.write(
            meta.parent/f"{name}_ephemeris.ecsv",
            format="ascii.ecsv",
            overwrite=True
        )

        tables[name] = eph

    tx = tables["dwingeloo"]
    rx = tables["westerbork"]

    distance = (
        np.asarray(tx["delta"],dtype=float)
        + np.asarray(rx["delta"],dtype=float)
    )*AU

    velocity = (
        np.asarray(tx["delta_rate"],dtype=float)
        + np.asarray(rx["delta_rate"],dtype=float)
    )

    delay = (distance-2*R)/C
    doppler = -freq*velocity/C

    slope,intercept = np.polyfit(seconds,doppler,1)

    result = {
        "dataset":meta.parent.name,
        "utc":start.isot,
        "reference":ref,
        "frequency_hz":freq,
        "sample_rate":g["core:sample_rate"],
        "metadata_tx_offset_s":tx_offset,
        "predicted_delay_s":float(delay[0]),
        "predicted_doppler_hz":float(intercept),
        "doppler_drift_hz_s":float(slope),
        "lunar_depth_s":2*R/C,
        "fit_max_error_hz":float(
            np.max(abs(doppler-(intercept+slope*seconds)))
        )
    }

    results.append(result)

    print(json.dumps(result,indent=2),flush=True)

    (root/"predictions_all.json").write_text(
        json.dumps(results,indent=2)
    )

print("\nSUCCESS: All predictions saved.")
