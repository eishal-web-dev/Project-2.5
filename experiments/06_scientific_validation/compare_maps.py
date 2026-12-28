import numpy as np
import json
from pathlib import Path

root = Path(__file__).resolve().parent

files = {
    "original": root.parent / "04_multi_echo/radar_candidate.npz",
    "improved": root.parent / "05_radar_calibration/full_period_radar.npz"
}

results = {}

for name, path in files.items():

    with np.load(path) as data:
        p = data["power"]
        d = data["delays"]
        f = data["frequencies"]

    # Align the approximate Doppler reference.
    if name == "original":
        f = f + 5.2667

    # Common frequency coverage.
    fm = (f >= -12) & (f <= 12)

    # Match the improved algorithm's frequency grid.
    target = np.arange(-12, 12.01, 0.5)
    idx = np.array([
        np.argmin(abs(f-v)) for v in target
    ])

    p = p[idx]

    main = (d >= 2.4555) & (d <= 2.4565)
    ghost = (d >= 2.4775) & (d <= 2.4795)
    background = (d >= 2.448) & (d <= 2.452)

    main_peak = float(np.max(p[:, main]))
    ghost_peak = float(np.max(p[:, ghost]))
    noise = float(np.median(p[:, background]))

    ratio = float(10*np.log10(ghost_peak/main_peak))
    contrast = float(10*np.log10(main_peak/noise))

    results[name] = {
        "ghost_relative_to_main_db": ratio,
        "main_peak_above_background_db": contrast,
        "frequency_bins": len(target)
    }

    print("\nALGORITHM:", name)
    print("Ghost relative to main:", ratio, "dB")
    print("Main above background:", contrast, "dB")

improvement = (
    results["original"]["ghost_relative_to_main_db"]
    - results["improved"]["ghost_relative_to_main_db"]
)

results["estimated_ghost_suppression_db"] = improvement

print("\nESTIMATED GHOST SUPPRESSION:", improvement, "dB")

(root/"comparison_results.json").write_text(
    json.dumps(results, indent=2)
)

print("Saved comparison_results.json")
