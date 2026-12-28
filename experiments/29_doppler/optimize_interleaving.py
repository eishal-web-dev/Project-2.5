import csv
import numpy as np
import sweep
import softcode

original = softcode.P.copy()
sweep.base = 61000
results = []

try:
    for seed in (28004, 29001, 29002, 29003, 29004, 29005):
        rng = np.random.default_rng(seed)

        softcode.P = np.concatenate([
            rng.permutation(np.arange(lane,1296,8))
            for lane in range(8)
        ])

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
            seed=seed,
            recovered=correct,
            false=false
        )

        results.append(result)
        print(result, flush=True)

        with open("interleaving_results.csv","w") as f:
            w = csv.DictWriter(f,fieldnames=result.keys())
            w.writeheader()
            w.writerows(results)

finally:
    softcode.P = original

results.sort(key=lambda r: (r["false"],-r["recovered"]))
print("\nBEST:",results[0])
