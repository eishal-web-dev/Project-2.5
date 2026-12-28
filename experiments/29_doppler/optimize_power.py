import csv
import sweep
from functools import partial
from transmitter import transmit

sweep.base = 62000
results = []

for power in (0.10,0.15,0.20,0.25,0.35,0.45):
    sweep.transmit = partial(
        transmit, middle_power=power
    )

    rows = []
    for i in range(10):
        rows.extend(sweep.trial(i))

    result = dict(amplitude=power)

    for loss in (0,25,50,60,75,80):
        result[f"loss_{loss}"] = sum(
            int(r["loss_pct"]) == loss
            and bool(r["weighted"])
            and r["weighted"] == r["expected"]
            for r in rows
        )

    result["false"] = sum(
        bool(r["weighted"])
        and r["weighted"] != r["expected"]
        for r in rows
    )

    results.append(result)
    print(result, flush=True)

    with open("power_results.csv","w") as f:
        w = csv.DictWriter(f,fieldnames=result.keys())
        w.writeheader()
        w.writerows(results)

results.sort(
    key=lambda r: (
        r["false"],
        -r["loss_75"],
        -r["loss_60"]
    )
)

print("\nBEST:",results[0])
