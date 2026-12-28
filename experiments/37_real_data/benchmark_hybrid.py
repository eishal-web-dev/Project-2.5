import csv
import blind_noise_test as sim
from hybrid_receiver import hybrid

pairs = []
results = []

def compare(rx):
    t,a,f,h,start = hybrid(rx)
    pairs.append((t,a,f,h))
    return h,start

sim.receive = compare

with open("hybrid_results.csv","w",newline="") as fp:
    writer = None

    for channel in range(5):
        sim.base = 400000 + channel*20

        for i in range(20):
            pairs.clear()
            rows = sim.trial(i,channel)

            assert len(rows)==len(pairs)

            for r,(t,a,f,h) in zip(rows,pairs):
                expected = r["expected"]

                r["traditional"] = t
                r["ai"] = a
                r["fusion"] = f
                r["hybrid"] = h

                r["traditional_ok"] = int(t==expected)
                r["ai_ok"] = int(a==expected)
                r["previous_ok"] = int((t or a)==expected)
                r["fusion_ok"] = int(f==expected)
                r["hybrid_ok"] = int(h==expected)
                r["hybrid_false"] = int(
                    bool(h) and h!=expected
                )

            if writer is None:
                writer = csv.DictWriter(
                    fp,fieldnames=rows[0].keys()
                )
                writer.writeheader()

            writer.writerows(rows)
            fp.flush()
            results.extend(rows)

            print("Channel",channel+1,
                  "Trial",i+1,"/20",flush=True)

print("\nFINAL HYBRID RESULTS")

for scale in (1.0,0.8,0.6,0.4,0.2,0.0):
    group = [r for r in results if r["noise"]==scale]

    def total(key):
        return sum(r[key] for r in group)

    print(
        f"Noise {scale} | "
        f"Math {total('traditional_ok')} | "
        f"AI {total('ai_ok')} | "
        f"Previous {total('previous_ok')} | "
        f"Hybrid {total('hybrid_ok')} | "
        f"False {total('hybrid_false')}"
    )

print("\nTOTAL RECOVERIES")

for key in (
    "traditional_ok",
    "ai_ok",
    "previous_ok",
    "fusion_ok",
    "hybrid_ok",
    "hybrid_false"
):
    print(key,sum(r[key] for r in results))
