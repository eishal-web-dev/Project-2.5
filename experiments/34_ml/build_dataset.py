import numpy as np
import blind_noise_test as sim
from features import extract_features
from softcode import encode

X = []
Y = []
groups = []
features = []

def capture(rx):
    data, start = extract_features(rx, cutoff=55)
    features.append(data)
    return "", start

sim.receive = capture

for channel in range(5):
    sim.base = 200000 + channel*20

    for i in range(20):
        features.clear()
        rows = sim.trial(i,channel)

        assert len(rows) == len(features)

        for row, data in zip(rows,features):
            truth = encode(row["expected"])

            X.append(data)
            Y.append(truth)

            groups.append(
                np.full(len(truth),row["seed"])
            )

        print(
            "Channel:",channel+1,
            "Transmission:",i+1,
            "/20",flush=True
        )

X = np.vstack(X)
Y = np.concatenate(Y)
groups = np.concatenate(groups)

assert len(X) == len(Y)
assert np.isfinite(X).all()

np.savez_compressed(
    "training_data.npz",
    X=X,
    Y=Y,
    groups=groups
)

print("\nAI DATASET READY")
print("Training examples:",len(Y))
print("Features per example:",X.shape[1])
print("Unique transmission seeds:",len(np.unique(groups)))
