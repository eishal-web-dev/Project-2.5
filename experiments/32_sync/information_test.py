import numpy as np
from softcode import encode, decode, list_decode

rng = np.random.default_rng(32001)

positions = [
    0,1,2,3,4,4.632,5,6,7,8,8.463,9,9.264
]

# Payload symbol centre times
times = np.r_[
    1.44 + (np.arange(648)+0.5)*0.03,
    25.44 + (np.arange(648)+0.5)*0.03
]

messages = [
    ' '.join(
        ''.join(rng.choice(
            list("ABCDEFGHIJKLMNOPQRSTUVWXYZ"),4
        )) for _ in range(4)
    )
    for _ in range(20)
]

for pos in positions:
    end = pos + 37.056
    surviving = (times < pos) | (times >= end)

    standard = 0
    advanced = 0

    for msg in messages:
        bits = encode(msg)
        metrics = 2.0*bits-1
        metrics[~surviving] = 0

        result = decode(metrics)
        standard += result == msg

        if not result:
            result = list_decode(metrics,k=8)

        advanced += result == msg

    print(
        f"Start {pos:6.3f}s | "
        f"Surviving bits {surviving.sum()} | "
        f"Standard {standard}/20 | "
        f"List {advanced}/20"
    )
