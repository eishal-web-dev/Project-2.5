import csv
import sweep

results = []

with open("validation_100.csv","w",newline="") as f:
    writer = None

    for base in (70000,71000,72000,73000):
        sweep.base = base

        for i in range(25):
            rows = sweep.trial(i)

            if writer is None:
                writer = csv.DictWriter(
                    f,fieldnames=rows[0].keys()
                )
                writer.writeheader()

            writer.writerows(rows)
            f.flush()
            results.extend(rows)

            print(
                base+i,
                [r["loss_pct"] for r in rows
                 if r["weighted"] and
                 r["weighted"] == r["expected"]],
                flush=True
            )

print("\nFINAL INDEPENDENT RESULTS")

for loss in (0,25,50,60,75,80,100):
    group = [
        r for r in results
        if r["loss_pct"] == loss
    ]

    correct = sum(
        bool(r["weighted"])
        and r["weighted"] == r["expected"]
        for r in group
    )

    false = sum(
        bool(r["weighted"])
        and r["weighted"] != r["expected"]
        for r in group
    )

    print(f"Loss {loss}% | Exact {correct}/100 | False {false}")
