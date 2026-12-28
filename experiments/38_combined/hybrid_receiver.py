import numpy as np
import joblib
from features import extract_features
from receiver_tunable import receive
from softcode import decode, list_decode

model = joblib.load("lunar_ai_v1.joblib")

def normalize(x):
    return x/(np.sqrt(np.mean(x*x))+1e-12)

def hybrid(rx):
    traditional,start = receive(rx,cutoff=55)

    X,_ = extract_features(rx,cutoff=55)

    p = model.predict_proba(X)[:,1]
    p = np.clip(p,0.0001,0.9999)

    neural = np.log(p/(1-p))
    ai = decode(neural)

    mathematical = X[:,-3]
    reliability = X[:,-5]

    neural_soft = normalize(neural)
    math_soft = normalize(mathematical)

    candidates = []

    for alpha in (0.25,0.50,0.75):
        combined = (
            alpha*neural_soft +
            (1-alpha)*math_soft
        )

        candidates.append(combined)
        candidates.append(combined*reliability)

    votes = {}

    for candidate in candidates:
        result = list_decode(candidate,k=8)

        if result:
            votes[result] = votes.get(result,0)+1

    fusion = ""

    if len(votes)==1:
        message,count = next(iter(votes.items()))
        if count>=2:
            fusion = message

    previous = traditional or ai
    final = previous or fusion

    return traditional, ai, fusion, final, start

if __name__=="__main__":
    from transmitter import transmit,e

    rx = np.pad(transmit(e.GREETING),(48000,48000))

    t,a,f,h,_ = hybrid(rx)

    print("Original:",e.GREETING)
    print("Traditional:",t)
    print("AI:",a)
    print("Fusion:",f)
    print("Final:",h)

    assert h == e.GREETING

    rng = np.random.default_rng(35001)
    noise = rng.standard_normal(58*e.fs)

    assert hybrid(noise)[3] == ""

    print("Hybrid receiver validation PASSED")
