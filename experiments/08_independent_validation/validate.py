import numpy as np
import json
from pathlib import Path

p = Path(__file__).resolve().parent

pred = json.loads(
    (p/"predictions.json").read_text()
)

a = np.load(p/"independent_radar.npz")

power = a["power"]
delays = a["delays"]
freqs = a["frequencies"]

expected = pred["predicted_initial_delay_s"]
depth = pred["predicted_lunar_delay_depth_s"]

region = (
    (delays[None,:] >= expected-0.0005)
    & (delays[None,:] <= expected+depth+0.0005)
    & (abs(freqs[:,None]) <= 12)
)

i,j = np.unravel_index(
    np.argmax(np.where(region,power,-np.inf)),
    power.shape
)

noise = np.median(
    power[:,(delays>=2.448)&(delays<=2.452)]
)

result = {
    "predicted_delay_s": float(expected),
    "measured_peak_delay_s": float(delays[j]),
    "peak_delay_residual_ms":
        float((delays[j]-expected)*1000),
    "residual_doppler_hz": float(freqs[i]),
    "peak_above_background_db":
        float(10*np.log10(power[i,j]/noise)),
    "manual_doppler_adjustment_hz": 0,
    "doppler_grid_spacing_hz": 0.5,
    "assumed_transmission_offset_s": 1.0,
    "validation_type":
        "Separate recording, same observing campaign"
}

print(json.dumps(result,indent=2))

(p/"validation_results.json").write_text(
    json.dumps(result,indent=2)
)

print("SUCCESS: Numerical validation saved.")
