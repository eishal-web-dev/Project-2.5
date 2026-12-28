import numpy as np
import joblib
from features import extract_features
from softcode import decode

model = joblib.load("lunar_ai_v1.joblib")

def receive_ai(rx):
    features, start = extract_features(rx, cutoff=55)

    probabilities = model.predict_proba(features)[:,1]

    probabilities = np.clip(
        probabilities, 0.0001, 0.9999
    )

    metrics = np.log(
        probabilities/(1-probabilities)
    )

    message = decode(metrics)

    return message, start

if __name__ == "__main__":
    from transmitter import transmit,e

    x = transmit(e.GREETING)
    rx = np.pad(x,(48000,48000))

    result,_ = receive_ai(rx)

    print("Expected:",e.GREETING)
    print("AI recovered:",result)
    print("Exact match:",result==e.GREETING)

    rng = np.random.default_rng(34002)
    noise = rng.standard_normal(58*e.fs)

    result,_ = receive_ai(noise)
    print("Noise control passed:",result=="")
