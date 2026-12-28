"""Five-bit text, CRC-16 and a terminated rate-1/2 convolutional code."""
from binascii import crc_hqx
import numpy as np

ALPHABET=" ABCDEFGHIJKLMNOPQRSTUVWXYZ,'"
G=(0o171,0o133)
OUT=np.array([[(r&g).bit_count()%2 for g in G] for r in range(128)])
states=np.arange(64)
prev=np.column_stack([states>>1,(states>>1)+32])
signs=2*OUT[(prev<<1)+(states[:,None]&1)]-1

def bits(text):
    s=''.join(format(ALPHABET.index(c),'05b') for c in text)
    return np.array(list(s+format(crc_hqx(text.encode(),65535),'016b')+'000000'),int)

def interleave(n):
    return np.random.default_rng(1515).permutation(n)

def encode(text,mode):
    seq=bits(text)
    reg=0
    pairs=[]
    for b in seq:
        reg=((reg<<1)|int(b))&127
        pairs.append(OUT[reg] if mode=='fec' else [b,b])
    a=np.ravel(pairs)
    return a[interleave(len(a))]

def viterbi(metrics):
    score=np.full(64,-np.inf)
    score[0]=0
    history=[]
    for pair in metrics:
        values=score[prev]+signs@pair
        choice=values.argmax(axis=1)
        history.append(prev[states,choice])
        score=values[states,choice]
    state=0
    output=[]
    for step in reversed(history):
        output.append(state&1)
        state=step[state]
    return output[::-1]

def decode(soft,mode):
    metrics=soft[np.argsort(interleave(len(soft)))].reshape(-1,2)
    raw=viterbi(metrics) if mode=='fec' else (metrics.sum(axis=1)>0).astype(int)
    s=''.join(map(str,raw[:-6]))
    try:
        msg=''.join(ALPHABET[int(s[i:i+5],2)] for i in range(0,len(s)-16,5))
    except IndexError:
        return ''
    return msg if crc_hqx(msg.encode(),65535)==int(s[-16:],2) else ''

if __name__=='__main__':
    for text in [ALPHABET,"HI, I'M EISHAL FROM PAKISTAN"]:
        for mode in ('fec','repeat'):
            soft=2*encode(text,mode)-1
            assert decode(soft,mode)==text
            if mode=='fec':
                for stride in (41,17):
                    damaged=soft.copy()
                    damaged[::stride]*=-1
                    ok=decode(damaged,mode)==text
                    print(len(text),stride,ok)
                    if stride==41:
                        assert ok
    print('Round trips verified. See corruption outcomes above.')
