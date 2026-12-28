import csv
import numpy as np
import combined_test as sim
from hybrid_receiver import hybrid
from math_control import control

pairs = []
results = []

def compare(rx):
    t,a,f,h,start = hybrid(rx)
    t2,m,mf,c,_ = control(rx)

    assert t == t2

    pairs.append((c,mf))
    return t,a,f,h,start

sim.hybrid = compare

with open("controlled_results.csv","w",newline="") as fp:
    writer = None

    for j in range(100):

        sim.base = 700000 + 20*(j//20)

        pairs.clear()
        rows = sim.trial(j%20,j%5)

        assert len(rows)==len(pairs)

        for r,(c,mf) in zip(rows,pairs):

            expected = r["expected"]

            r["control"] = c
            r["control_fusion"] = mf
            r["control_ok"] = int(c==expected)
            r["control_false"] = int(
                bool(c) and c!=expected
            )

        if writer is None:
            writer = csv.DictWriter(
                fp,fieldnames=rows[0].keys()
            )
            writer.writeheader()

        writer.writerows(rows)
        fp.flush()
        results.extend(rows)

        print(
            "Transmission",j+1,"/100",
            "| Completed:",len(results),
            flush=True
        )

print("\nFINAL CONTROLLED RESULTS")

for mode in ("direct","lunar"):

    print("\nMODE:",mode)

    subset = [r for r in results if r["mode"]==mode]

    for snr in (-15,-20,-25):
        for loss in (0,50,75,80):

            group = [
                r for r in subset
                if r["snr"]==snr and r["loss"]==loss
            ]

            def total(key):
                return sum(r[key] for r in group)

            print(
                f"SNR {snr} | Loss {loss}% | "
                f"Original {total('math_ok')} | "
                f"Control {total('control_ok')} | "
                f"Hybrid {total('hybrid_ok')} | "
                f"Control false {total('control_false')} | "
                f"Hybrid false {total('false')}"
            )

    print("\nTOTALS:",mode)

    for key in (
        "math_ok","control_ok","hybrid_ok",
        "control_false","false"
    ):
        print(key,sum(r[key] for r in subset))
