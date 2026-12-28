import csv

with open("hybrid_results.csv") as f:
    rows = list(csv.DictReader(f))

unique = []
seeds = set()

for r in rows:
    expected = r["expected"]

    if (
        r["traditional"] != expected
        and r["ai"] != expected
        and r["hybrid"] == expected
    ):
        unique.append(r)
        seeds.add(r["seed"])

        print(
            "RESCUED:",
            r["seed"],
            "| Noise:",r["noise"],
            "| Message:",expected
        )

print("\nHYBRID CONTRIBUTION")
print("Additional recoveries:",len(unique))
print("Distinct transmission seeds:",len(seeds))
print("Distinct messages:",
      len(set(r["expected"] for r in unique)))

for noise in (1.0,0.8,0.6,0.4,0.2,0.0):
    count = sum(
        float(r["noise"]) == noise
        for r in unique
    )
    print("Noise:",noise,"| Rescued:",count)

with open("hybrid_rescues.csv","w",newline="") as f:
    writer = csv.DictWriter(f,fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(unique)
