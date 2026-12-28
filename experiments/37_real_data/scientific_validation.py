import csv
import blind_noise_test as sim
from hybrid_receiver import hybrid
from math_control import control

pairs = []
results = []

def compare(rx):
    t,a,f,h,start = hybrid(rx)
    t2,m,mf,c,_ = control(rx)

    assert t == t2

    pairs.append((t,c,h,mf,f))
    return h,start

sim.receive = compare

with open("scientific_results.csv","w",newline="") as fp:
    writer = None

    for channel in range(5):
        sim.base = 500000 + channel*20

        for i in range(20):
            pairs.clear()
            rows = sim.trial(i,channel)

            assert len(rows)==len(pairs)

            for r,(t,c,h,mf,f) in zip(rows,pairs):
                expected = r["expected"]

                r["traditional"] = t
                r["math_control"] = c
                r["hybrid"] = h
                r["math_fusion"] = mf
                r["ai_fusion"] = f

                r["traditional_ok"] = int(t==expected)
                r["control_ok"] = int(c==expected)
                r["hybrid_ok"] = int(h==expected)

                r["control_false"] = int(
                    bool(c) and c!=expected
                )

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

print("\nFINAL SCIENTIFIC COMPARISON")

for scale in (1.0,0.8,0.6,0.4,0.2,0.0):
    group = [r for r in results if r["noise"]==scale]

    def total(key):
        return sum(r[key] for r in group)

    print(
        f"Noise {scale} | "
        f"Original {total('traditional_ok')} | "
        f"Math control {total('control_ok')} | "
        f"AI hybrid {total('hybrid_ok')} | "
        f"AI false {total('hybrid_false')}"
    )

print("\nFINAL TOTALS")

for key in (
    "traditional_ok",
    "control_ok",
    "hybrid_ok",
    "control_false",
    "hybrid_false"
):
    print(key,sum(r[key] for r in results))
