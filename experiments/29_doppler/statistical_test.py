import csv
from scipy.stats import binomtest

with open("independent_validation.csv") as f:
    rows = list(csv.DictReader(f))

def successes(power):
    return {
        int(r["seed"])
        for r in rows
        if float(r["amplitude"]) == power
        and int(r["loss_pct"]) == 75
        and r["weighted"]
        and r["weighted"] == r["expected"]
    }

baseline = successes(0.25)
optimized = successes(0.15)

gained = optimized - baseline
lost = baseline - optimized

print("Original recoveries:", len(baseline))
print("Optimized recoveries:", len(optimized))
print("New successes:", sorted(gained))
print("Lost successes:", sorted(lost))

n = len(gained) + len(lost)

p = binomtest(len(gained), n, 0.5).pvalue if n else 1

ci = binomtest(len(optimized), 50).proportion_ci()

print("Paired p-value:", round(p, 5))
print("95% recovery confidence interval:",
      round(ci.low*100, 2), "%",
      "to", round(ci.high*100, 2), "%")
