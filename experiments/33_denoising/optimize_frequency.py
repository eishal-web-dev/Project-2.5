import csv
import blind_noise_test as sim
from functools import partial
from receiver_tunable import receive

sim.base = 110000
results = []

for cutoff in (45,55,65,75,85,95,110):

    sim.receive = partial(receive, cutoff=cutoff)
    rows = []

    for channel in range(5):
        for i in range(5):
            rows.extend(sim.trial(i,channel))

    result = {"cutoff":cutoff}

    for noise in (1.0,0.8,0.6,0.4,0.2,0.0):
        group = [
            r for r in rows
            if r["noise"] == noise
        ]

        result[f"noise_{noise}"] = sum(
            r["correct"] for r in group
        )

    result["false"] = sum(
        r["false"] for r in rows
    )

    results.append(result)
    print(result,flush=True)

    with open("frequency_search.csv","w",newline="") as f:
        w = csv.DictWriter(f,fieldnames=result.keys())
        w.writeheader()
        w.writerows(results)

results.sort(key=lambda r:(
    r["false"],
    -r["noise_1.0"],
    -r["noise_0.8"],
    -r["noise_0.6"],
    -r["noise_0.4"]
))

print("\nBEST CANDIDATE:",results[0])
