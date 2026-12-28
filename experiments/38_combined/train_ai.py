import numpy as np
import joblib
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import accuracy_score, log_loss

print("Loading lunar signal dataset...",flush=True)

data = np.load("training_data.npz")

X = data["X"]
Y = data["Y"]
groups = data["groups"]

test = ((groups-200000)%20)>=16
train = ~test

assert not set(groups[train]) & set(groups[test])

print("Training examples:",train.sum())
print("Testing examples:",test.sum())
print("Training seeds:",len(np.unique(groups[train])))
print("Testing seeds:",len(np.unique(groups[test])))

model = make_pipeline(
    StandardScaler(),
    MLPClassifier(
        hidden_layer_sizes=(64,32,16),
        activation="relu",
        solver="adam",
        batch_size=1024,
        learning_rate_init=0.001,
        max_iter=40,
        random_state=34001,
        verbose=True
    )
)

print("\nTRAINING PROJECT 2.5 AI...",flush=True)

model.fit(X[train],Y[train])

prob = model.predict_proba(X[test])[:,1]
pred = (prob>=0.5).astype(int)

accuracy = accuracy_score(Y[test],pred)
loss = log_loss(Y[test],prob)

joblib.dump(model,"lunar_ai_v1.joblib")

print("\nAI TRAINING COMPLETED")
print("Bit accuracy:",round(accuracy*100,3),"%")
print("Log loss:",round(loss,6))
print("Model saved: lunar_ai_v1.joblib")
