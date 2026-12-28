import csv

with open("controlled_channels.csv") as f:
    rows = list(csv.DictReader(f))

for loss in (75,80):
    print("\nBLACKOUT:",loss,"%")

    successes = []

    for r in rows:
        if int(r["loss_pct"]) != loss:
            continue

        if r["weighted"] and r["weighted"] == r["expected"]:
            successes.append(r)

            if loss == 80:
                print("\nChannel:",r["map"])
                print("Seed:",r["seed"])
                print("Message:",r["expected"])
                print("Recovered:",r["weighted"])
                print("Gap start:",
                      round(int(r["gap_start"])/48000,3),
                      "seconds")
                print("Timing error:",r["timing_ms"],"ms")

    print("Total successes:",len(successes))

    seeds = sorted(set(r["seed"] for r in successes))
    print("Unique successful seeds:",len(seeds))
    print("Seeds:",seeds)

    for seed in seeds:
        count = sum(r["seed"] == seed for r in successes)
        print("Seed",seed,"succeeded on",count,"channels")
