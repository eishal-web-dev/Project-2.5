import csv

with open("position_results.csv") as f:
    rows = list(csv.DictReader(f))

for r in rows:
    if int(r["false"]):
        print("\nINCORRECT MESSAGE DETECTED")
        print("Seed:",r["seed"])
        print("Channel:",r["channel"])
        print("Blackout start:",r["position"])
        print("Original:",repr(r["expected"]))
        print("Recovered:",repr(r["recovered"]))
        print("Timing error:",r["timing_ms"],"ms")

        original = r["expected"]
        recovered = r["recovered"]

        differences = sum(
            a != b for a,b in zip(original,recovered)
        ) + abs(len(original)-len(recovered))

        print("Character differences:",differences)

print("\nCorrect:",sum(int(r["correct"]) for r in rows))
print("Incorrect:",sum(int(r["false"]) for r in rows))
print("Total:",len(rows))
