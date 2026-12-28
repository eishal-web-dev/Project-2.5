import csv
import blind_noise_test as sim
from receiver_tunable import receive
from ai_receiver import receive_ai

pairs = []
results = []

def compare(rx):
    original,_ = receive(rx,cutoff=55)
    ai,start = receive_ai(rx)
    pairs.append((original,ai))
    return ai,start

sim.receive = compare

with open("ai_benchmark.csv","w",newline="") as f:
    writer = None

    for channel in range(5):
        sim.base = 300000 + channel*20

        for i in range(20):
            pairs.clear()
            rows = sim.trial(i,channel)

            assert len(rows)==len(pairs)

            for r,(original,ai) in zip(rows,pairs):
                expected = r["expected"]

                r["traditional"] = original
                r["ai"] = ai
                r["traditional_correct"] = int(original==expected)
                r["ai_correct"] = int(ai==expected)
                r["traditional_false"] = int(
                    bool(original) and original!=expected
                )
                r["ai_false"] = int(
                    bool(ai) and ai!=expected
                )

            if writer is None:
                writer = csv.DictWriter(
                    f,fieldnames=rows[0].keys()
                )
                writer.writeheader()

            writer.writerows(rows)
            f.flush()
            results.extend(rows)

            print("Channel",channel+1,
                  "Test",i+1,"/20",flush=True)

print("\nFINAL AI COMPARISON")

for scale in (1.0,0.8,0.6,0.4,0.2,0.0):
    group = [r for r in results if r["noise"]==scale]

    old = sum(r["traditional_correct"] for r in group)
    ai = sum(r["ai_correct"] for r in group)
    false = sum(r["ai_false"] for r in group)

    print(
        f"Noise {scale} | Traditional {old}/100 | "
        f"AI {ai}/100 | AI False {false}"
    )
