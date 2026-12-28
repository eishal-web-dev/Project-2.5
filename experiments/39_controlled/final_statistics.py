import csv
import numpy as np
from collections import defaultdict
from scipy.stats import binomtest

with open("controlled_results.csv") as f:
    rows = list(csv.DictReader(f))

groups = defaultdict(list)

for r in rows:
    if r["mode"]=="lunar":
        groups[r["seed"]].append(
            int(r["hybrid_ok"])-int(r["control_ok"])
        )

assert len(groups)==100
assert all(len(v)==12 for v in groups.values())

d = np.array([np.mean(v) for v in groups.values()])

wins = int(sum(d>0))
losses = int(sum(d<0))
ties = int(sum(d==0))

p = binomtest(
    wins,wins+losses,0.5
).pvalue if wins+losses else 1

rng = np.random.default_rng(39001)

samples = rng.choice(
    d,size=(20000,len(d)),replace=True
).mean(axis=1)

low,high = np.percentile(samples,[2.5,97.5])

print("\nFINAL SCIENTIFIC STATISTICS")
print("Independent transmission seeds:",len(d))
print("Hybrid wins:",wins)
print("Control wins:",losses)
print("Ties:",ties)
print("Paired sign-test p-value:",p)
print("Improvement:",round(d.mean()*100,3),"pp")
print("95% bootstrap interval:",
      round(low*100,3),"to",
      round(high*100,3),"pp")

print("\nBACKGROUND-SPECIFIC RESULTS")

for segment in (4,64,124,184):
    subset = [
        r for r in rows
        if r["mode"]=="lunar"
        and int(r["segment"])==segment
    ]

    control = sum(int(r["control_ok"]) for r in subset)
    hybrid = sum(int(r["hybrid_ok"]) for r in subset)

    print(
        "Segment:",segment,
        "| Control:",control,
        "| Hybrid:",hybrid,
        "| Net gain:",hybrid-control
    )
