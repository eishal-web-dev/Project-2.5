import sweep
import csv
from itertools import product
from functools import partial
from receiver import receive

sweep.base = 60000
results = []

for tracking, smoothing in product(
    (1,2,4,8), (1,2,4)
):
    sweep.receive = partial(
        receive,
        tracking=tracking,
        smoothing=smoothing
    )

    rows = []
    for i in range(10):
        rows.extend(sweep.trial(i))

    correct = sum(
        int(r["loss_pct"]) == 75
        and bool(r["weighted"])
        and r["weighted"] == r["expected"]
        for r in rows
    )

    false = sum(
        bool(r["weighted"])
        and r["weighted"] != r["expected"]
        for r in rows
    )

    result = dict(
        tracking=tracking,
        smoothing=smoothing,
        recovered=correct,
        false=false
    )

    results.append(result)
    print(result, flush=True)

    with open("optimization.csv","w") as f:
        w = csv.DictWriter(f,fieldnames=result.keys())
        w.writeheader()
        w.writerows(results)

results.sort(
    key=lambda r: (r["false"],-r["recovered"])
)

print("\nBEST SETTINGS:",results[0])
