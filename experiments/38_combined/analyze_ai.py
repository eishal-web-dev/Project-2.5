import csv

with open("ai_benchmark.csv") as f:
    rows = list(csv.DictReader(f))

both = 0
traditional_only = 0
ai_only = 0
neither = 0
hybrid = 0
false = 0

for r in rows:
    t = r["traditional"]
    a = r["ai"]
    expected = r["expected"]

    if t == expected and a == expected:
        both += 1
    elif t == expected:
        traditional_only += 1
    elif a == expected:
        ai_only += 1
        print("AI UNIQUE RECOVERY:",
              r["seed"],r["noise"],a)
    else:
        neither += 1

    result = t or a

    hybrid += int(result == expected)
    false += int(bool(result) and result != expected)

print("\nFINAL ANALYSIS")
print("Both successful:",both)
print("Traditional only:",traditional_only)
print("AI only:",ai_only)
print("Both failed:",neither)
print("Hybrid recovery:",hybrid,"/",len(rows))
print("Hybrid false decodes:",false)
