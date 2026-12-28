import csv
from collections import defaultdict

with open("validation_100.csv") as f:
    rows = list(csv.DictReader(f))

groups = defaultdict(list)

for r in rows:
    groups[r["map"]].append(r)

for name, group in sorted(groups.items()):
    print("\nCHANNEL:", name)

    for loss in (0,25,50,60,75,80):
        subset = [
            r for r in group
            if int(r["loss_pct"]) == loss
        ]

        correct = sum(
            bool(r["weighted"])
            and r["weighted"] == r["expected"]
            for r in subset
        )

        print(
            f"Loss {loss}% | "
            f"Recovery {correct}/{len(subset)} | "
            f"{100*correct/len(subset):.1f}%"
        )
