from astroquery.jplhorizons import Horizons
from astropy.time import Time
from pathlib import Path
import json

C = 299792.458
AU = 149597870.7
MOON_RADIUS = 1737.4
FREQ = 1299.650e6

# Approximate Dwingeloo observatory coordinates.
station = {
    "lon": 6.396,
    "lat": 52.812,
    "elevation": 0.015,
    "body": 399
}

observations = [
    ("2026-10-24T18:11:27", 2.47152, 2528),
    ("2026-10-24T18:12:27", 2.47192, 2522)
]

epochs = Time([o[0] for o in observations], scale="utc")

query = Horizons(
    id="301",
    location=station,
    epochs=epochs.jd.tolist()
)

print("Requesting NASA JPL Horizons ephemeris...")
eph = query.ephemerides()

out = Path(__file__).resolve().parent
eph.write(out / "jpl_ephemeris.ecsv",
          format="ascii.ecsv", overwrite=True)

results = []

for obs, row in zip(observations, eph):
    utc, measured_delay, measured_doppler = obs

    distance = float(row["delta"]) * AU
    radial_velocity = float(row["delta_rate"])

    centre_delay = 2 * distance / C
    surface_delay = 2 * (distance - MOON_RADIUS) / C
    doppler = -2 * FREQ * radial_velocity / C

    result = {
        "utc_approx": utc,
        "moon_centre_distance_km": distance,
        "radial_velocity_km_s": radial_velocity,
        "predicted_centre_delay_s": centre_delay,
        "predicted_near_surface_delay_s": surface_delay,
        "measured_delay_s": measured_delay,
        "delay_residual_ms":
            (measured_delay - surface_delay) * 1000,
        "predicted_doppler_hz": doppler,
        "measured_doppler_hz": measured_doppler,
        "doppler_residual_hz":
            measured_doppler - doppler
    }

    results.append(result)
    print(json.dumps(result, indent=2))

report = {
    "source": "NASA JPL Horizons",
    "target": "Moon (301)",
    "station": station,
    "frequency_hz": FREQ,
    "model": "Approximate monostatic spherical Moon",
    "limitations": [
        "Approximate station coordinates",
        "Representative receive-window timestamps",
        "Uncalibrated instrumental latency",
        "No full retarded-time propagation solution",
        "Lunar surface scattering and rotation not modelled"
    ],
    "results": results
}

(out / "results.json").write_text(
    json.dumps(report, indent=2)
)

print("\nSaved JPL ephemeris and comparison results.")
