import numpy as np
import joblib
from features import extract_features
from receiver_tunable import receive
from softcode import decode, list_decode



def normalize(x):
    return x/(np.sqrt(np.mean(x*x))+1e-12)

def control(rx):
    traditional,start = receive(rx,cutoff=55)

    X,_ = extract_features(rx,cutoff=55)

    # Mathematical reference instead of AI predictions
    neural = X[:,-2]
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

