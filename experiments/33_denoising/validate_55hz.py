import csv
import blind_noise_test as sim
from receiver_baseline import receive as baseline
from receiver_tunable import receive
from functools import partial
filtered = partial(receive, cutoff=55)

sim.base = 120000
results = []
pairs = []

def compare(rx):
    old, old_start = baseline(rx)
    new, new_start = filtered(rx)
    pairs.append((old,new))
    return new,new_start

sim.receive = compare

with open("validation_55hz.csv","w",newline="") as f:
    writer = None

    for channel in range(5):
        sim.base = 120000 + channel*20
        for i in range(20):
            pairs.clear()
            rows = sim.trial(i,channel)

            assert len(rows) == len(pairs)

            for r,(old,new) in zip(rows,pairs):
                expected = r["expected"]

                r["baseline"] = old
                r["filtered"] = new
                r["old_correct"] = int(old==expected)
                r["new_correct"] = int(new==expected)
                r["old_false"] = int(bool(old) and old!=expected)
                r["new_false"] = int(bool(new) and new!=expected)

            if writer is None:
                writer = csv.DictWriter(
                    f,fieldnames=rows[0].keys()
                )
                writer.writeheader()

            writer.writerows(rows)
            f.flush()
            results.extend(rows)

            print(sim.names[channel],i+1,"/20",flush=True)

print("\nFINAL FILTER COMPARISON")

for scale in (1.0,0.8,0.6,0.4,0.2,0.0):
    group = [r for r in results if r["noise"]==scale]

    old = sum(r["old_correct"] for r in group)
    new = sum(r["new_correct"] for r in group)
    false = sum(r["new_false"] for r in group)

    print(
        f"Noise {scale} | Original {old}/100 | "
        f"Filtered {new}/100 | False {false}"
    )
