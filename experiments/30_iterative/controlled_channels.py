import csv
import sweep

channels = list(sweep.names)
original = sweep.names
sweep.base = 80000

try:
    with open("controlled_channels.csv","w",newline="") as f:
        writer = None

        for channel in channels:
            sweep.names = [channel]*5
            rows = []

            for i in range(20):
                batch = sweep.trial(i)
                rows.extend(batch)

                if writer is None:
                    writer = csv.DictWriter(
                        f,fieldnames=batch[0].keys()
                    )
                    writer.writeheader()

                writer.writerows(batch)
                f.flush()

                print(channel,i+1,"/20",flush=True)

            print("\nCHANNEL:",channel)

            for loss in (0,25,50,60,75,80,100):
                group = [
                    r for r in rows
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

                print(
                    f"Loss {loss}% | "
                    f"Exact {correct}/20 | False {false}"
                )
finally:
    sweep.names = original

print("\nCONTROLLED COMPARISON COMPLETE")
