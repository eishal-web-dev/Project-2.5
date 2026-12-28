import csv
import numpy as np
from collections import defaultdict
from scipy.stats import binomtest

with open("scientific_results.csv") as f:
    rows = list(csv.DictReader(f))

groups = defaultdict(list)

for r in rows:
    groups[r["seed"]].append(
        int(r["hybrid_ok"]) - int(r["control_ok"])
    )

assert len(groups) == 100
assert all(len(v)==6 for v in groups.values())

differences = np.array([
    np.mean(v) for v in groups.values()
])

wins = int(np.sum(differences>0))
losses = int(np.sum(differences<0))
ties = int(np.sum(differences==0))

p = binomtest(
    wins,wins+losses,0.5
).pvalue if wins+losses else 1.0

rng = np.random.default_rng(36001)

bootstrap = rng.choice(
    differences,
    size=(10000,len(differences)),
    replace=True
).mean(axis=1)

low,high = np.percentile(bootstrap,[2.5,97.5])

print("\nSCIENTIFIC SIGNIFICANCE RESULTS")
print("Seeds favouring AI:",wins)
print("Seeds favouring control:",losses)
print("Tied seeds:",ties)
print("Paired sign-test p-value:",p)
print("Improvement:",round(differences.mean()*100,3),
      "percentage points")
print("95% bootstrap confidence interval:",
      round(low*100,3),"to",
      round(high*100,3),"percentage points")
