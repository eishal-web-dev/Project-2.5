import csv
import numpy as np
import sweep
from functools import partial
from transmitter import transmit, e

reference = transmit(e.GREETING, middle_power=0.25)
results = []

for power in (0.25, 0.15, 0.10):
    sweep.transmit = partial(transmit, middle_power=power)

    x = sweep.transmit(e.GREETING)
    energy = (x@x)/(reference@reference)
    peak = np.max(abs(x))**2/np.max(abs(reference))**2

    assert np.isclose(energy, 1)
    assert len(x) == len(reference)

    rows = []

    for base in (63000, 64000):
        sweep.base = base

        for i in range(25):
            batch = sweep.trial(i)
            for r in batch:
                r["amplitude"] = power
            rows.extend(batch)
            print(power, base+i, "completed", flush=True)

    results.extend(rows)

    print("\nAMPLITUDE:", power)
    print("Energy ratio:", round(energy,5))
    print("Peak power ratio:", round(peak,5))

    for loss in (0,25,50,60,75,80,100):
        group = [r for r in rows if r["loss_pct"] == loss]

        correct = sum(
            bool(r["weighted"])
            and r["weighted"] == r["expected"]
            for r in group
        )

        false = sum(
            bool(r["weighted"])
            and r["weighted"] != r["expected"]
            for r in group
        )

        print(f"Loss {loss}% | Exact {correct}/50 | False {false}")

    with open("independent_validation.csv","w",newline="") as f:
        w = csv.DictWriter(f,fieldnames=results[0].keys())
        w.writeheader()
        w.writerows(results)

print("\nVALIDATION COMPLETED")
