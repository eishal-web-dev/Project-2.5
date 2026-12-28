"""Rate-1/8 soft-decision convolutional coding."""
import numpy as np
from binascii import crc_hqx

ALPHABET = " ABCDEFGHIJKLMNOPQRSTUVWXYZ,'"
CAP = 28

G = (0o171, 0o133, 0o165, 0o117,
     0o127, 0o155, 0o147, 0o135)

OUT = np.array([
    [(r & g).bit_count() % 2 for g in G]
    for r in range(128)
])

states = np.arange(64)
prev = np.column_stack([states >> 1,
                        (states >> 1) + 32])
signs = 2*OUT[(prev << 1)+(states[:,None]&1)]-1

rng = np.random.default_rng(28004)
P = np.concatenate([
    rng.permutation(np.arange(lane,1296,8))
    for lane in range(8)
])

def encode(text):
    text = text.ljust(CAP)
    if len(text) != CAP:
        raise ValueError("Message too long")

    raw = ''.join(
        format(ALPHABET.index(c),'05b') for c in text
    )
    raw += format(crc_hqx(text.encode(),65535),'016b')
    raw += '000000'

    reg = 0
    output = []
    for bit in raw:
        reg = ((reg << 1)|int(bit))&127
        output.extend(OUT[reg])

    return np.array(output,dtype=np.uint8)[P]

def decode(soft):
    metrics = np.asarray(soft)[np.argsort(P)].reshape(-1,8)
    score = np.full(64,-np.inf)
    score[0] = 0
    history = []

    for block in metrics:
        values = score[prev]+signs@block
        choice = values.argmax(axis=1)
        history.append(prev[states,choice])
        score = values[states,choice]

    state = 0
    output = []

    for step in reversed(history):
        output.append(state&1)
        state = step[state]

    return check(output)

def check(output):
    raw = ''.join(map(str,output[::-1][:-6]))

    try:
        text = ''.join(
            ALPHABET[int(raw[i:i+5],2)]
            for i in range(0,140,5)
        )
        if crc_hqx(text.encode(),65535)==int(raw[140:],2):
            return text.rstrip()
    except (IndexError,ValueError):
        pass

    return ""

if __name__ == "__main__":
    text = "HI, I'M EISHAL FROM PAKISTAN"
    bits = encode(text)
    assert len(bits)==1296
    assert decode(2.0*bits-1)==text

    rng = np.random.default_rng(28005)

    for loss in (0,25,50,60,75,80,100):
        success = 0

        for _ in range(100):
            soft = 2.0*bits-1
            soft += rng.normal(0,.7,len(bits))
            n = round(len(bits)*loss/100)
            start = int(rng.integers(0,len(bits)-n+1))
            soft[start:start+n] = 0
            success += decode(soft)==text

        print(f"Loss {loss:3}% | Recovery {success}/100")

def list_decode(soft, k=8):
    metrics = np.asarray(soft)[np.argsort(P)].reshape(-1,8)

    score = np.full((64,k), -np.inf)
    score[0,0] = 0
    history = []

    for block in metrics:
        values = score[prev] + (signs @ block)[:,:,None]
        values = values.reshape(64,2*k)

        order = np.argsort(
            -values, axis=1, kind="stable"
        )[:,:k]

        history.append(order)
        score = np.take_along_axis(
            values, order, axis=1
        )

    valid = set()

    for rank in range(k):
        state = 0
        output = []

        for step in reversed(history):
            output.append(state & 1)
            branch, rank = divmod(
                int(step[state,rank]), k
            )
            state = int(prev[state,branch])

        msg = check(output)

        if msg:
            valid.add(msg)

    return valid.pop() if len(valid)==1 else ""
