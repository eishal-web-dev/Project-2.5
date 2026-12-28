import numpy as np
import json
from pathlib import Path
from astroquery.jplhorizons import Horizons
from astropy.time import Time, TimeDelta

root = Path(__file__).resolve().parent

C = 299792.458
AU = 149597870.7
R = 1737.4
FREQ = 1299.650e6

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

start = Time("2026-10-24T21:04:55",scale="utc")

seconds = np.arange(0,241,30)
epochs = start + TimeDelta(seconds,format="sec")

tables = {}

for name, station in stations.items():

    print("Querying JPL Horizons:",name,flush=True)

    eph = Horizons(
        id="301",
        location=station,
        epochs=epochs.jd.tolist()
    ).ephemerides()

    eph.write(
        root/f"{name}_ephemeris.ecsv",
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
doppler = -FREQ*velocity/C

slope, intercept = np.polyfit(seconds,doppler,1)

results = {
    "recording_start_utc":start.isot,
    "model":"Approximate bistatic spherical Moon",
    "stations":stations,
    "predicted_initial_delay_s":float(delay[0]),
    "predicted_initial_doppler_hz":float(intercept),
    "predicted_doppler_drift_hz_s":float(slope),
    "predicted_lunar_delay_depth_s":2*R/C,
    "fit_max_error_hz":float(
        np.max(abs(doppler-(intercept+slope*seconds)))
    ),
    "predictions":[
        {
            "seconds":int(t),
            "delay_s":float(d),
            "doppler_hz":float(f)
        }
        for t,d,f in zip(seconds,delay,doppler)
    ]
}

(root/"predictions.json").write_text(
    json.dumps(results,indent=2)
)

print(json.dumps(results,indent=2))
print("SUCCESS: Bistatic predictions generated.")
