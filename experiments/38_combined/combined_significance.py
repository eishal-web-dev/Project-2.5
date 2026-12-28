import csv
import numpy as np
from collections import defaultdict
from scipy.stats import binomtest

with open("combined_results.csv") as f:
    rows = list(csv.DictReader(f))

groups = defaultdict(list)

for r in rows:
    if r["mode"] != "lunar":
        continue

    groups[r["seed"]].append(
        int(r["hybrid_ok"])-int(r["math_ok"])
    )

assert len(groups)==20
assert all(len(v)==12 for v in groups.values())

d = np.array([np.mean(v) for v in groups.values()])

wins = int(sum(d>0))
losses = int(sum(d<0))
ties = int(sum(d==0))

p = binomtest(
    wins,wins+losses,0.5
).pvalue if wins+losses else 1

rng = np.random.default_rng(38001)

samples = rng.choice(
    d,size=(10000,len(d)),replace=True
).mean(axis=1)

low,high = np.percentile(samples,[2.5,97.5])

print("\nEXPERIMENT 38 STATISTICS")
print("Hybrid wins:",wins)
print("Traditional wins:",losses)
print("Ties:",ties)
print("P-value:",p)
print("Improvement:",round(d.mean()*100,3),"pp")
print("95% bootstrap interval:",
      round(low*100,3),"to",
      round(high*100,3),"pp")
