"""Paired erasure experiments using the Experiment 16 channel and synchronizer."""
from pathlib import Path
import sys, csv, types
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy.ndimage import gaussian_filter1d
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'16_blind'))
import experiment as e
import coding as c

G=(0o171,0o133,0o165,0o117)
out=np.array([[(reg&g).bit_count()%2 for g in G] for reg in range(128)])
signs=2*out[(c.prev<<1)+(c.states[:,None]&1)]-1
# Reuse the original trellis search with four output metrics per state.
viterbi4=types.FunctionType(c.viterbi.__code__,dict(vars(c),signs=signs))

def faster(text):
    reg=0
    stream=[]
    for bit in c.bits(text.ljust(e.CAP)):
        reg=((reg<<1)|int(bit))&127
        stream.extend(out[reg])
    bits=np.array(stream)[c.interleave(len(stream))]
    def gate(a,n):
        return np.repeat(np.column_stack([1-a,a]).ravel(),n)
    marks=np.r_[gate(e.SYNC[0],e.H),gate(bits,e.H//2),gate(e.SYNC[1],e.H)]
    return 2*10**(-23/20)*marks*np.sin(2*np.pi*700*np.arange(len(marks))/e.fs)

channel4=types.FunctionType(e.channel.__code__,dict(vars(e),transmit=faster))

def decode4(metric):
    raw=viterbi4(metric[np.argsort(c.interleave(len(metric)))].reshape(-1,4))
    s=''.join(map(str,raw[:-6]))
    try:
        msg=''.join(c.ALPHABET[int(s[i:i+5],2)] for i in range(0,len(s)-16,5))
    except IndexError:
        return ''
    return msg.rstrip() if c.crc_hqx(msg.encode(),65535)==int(s[-16:],2) else ''

def decode(rx,fast):
    y=e.acquire(rx)
    if y is None:
        return '','',None
    original,start=e.blind(e.softbits(y))
    half=e.K//2 if fast else e.K
    first=start+31*2*e.K
    z=y[first:first+2*e.K*e.L].reshape(-1,2,half).sum(axis=2)
    soft=z[:,1]-z[:,0]
    # Manchester has one active half per bit. Use total local energy as a
    # proxy for reliability, with no access to true outages or bit labels.
    total=z.sum(axis=1)
    gain=gaussian_filter1d(total,1.25 if fast else .75)
    weight=np.clip(gain/max(np.percentile(gain,85),1e-10),0,1.3)
    if fast:
        return decode4(soft),decode4(soft*weight),start
    return original,c.decode(soft*weight,'fec').rstrip(),start

def test(seed):
    rng=np.random.default_rng(seed+100000)
    msg=e.GREETING if seed==49020 else ' '.join(''.join(rng.choice(list('ABCDEFGHIJKLMNOPQRSTUVWXYZ'),4)) for _ in range(4))
    ranks=np.random.default_rng(seed+200000).permutation(100)
    n=e.FRAME*2*e.H
    edges=np.rint(np.linspace(0,n,101)).astype(int)
    rows=[]
    for fast,channel in enumerate((e.channel,channel4)):
        data={case:(rx,start) for case,rx,start,_ in channel(msg,seed)}
        clean,start=data['no_outage']
        noise,_=data['noise']
        if fast:
            assert start==old_start and np.array_equal(noise,old_noise)
        else:
            old_start,old_noise=start,noise
        for loss in (0,40,50,60,100):
            rx=clean.copy()
            for j in np.flatnonzero(ranks<loss):
                sl=slice(start+edges[j],start+edges[j+1])
                rx[sl]=noise[sl]
            raw,weighted,est=decode(rx,fast)
            rows.append(dict(seed=seed,rate='1/4' if fast else '1/2',loss=loss,
                text=msg if loss<100 else '',raw=raw,weighted=weighted,
                timing_ms='' if est is None else (est*120-start)/48))
    return rows

if __name__=='__main__':
    assert decode4((np.sign(np.diff(abs(faster(e.GREETING).reshape(-1,1440)).sum(1)[124:-124].reshape(-1,2),axis=1))).ravel())==e.GREETING
    with ThreadPoolExecutor(4) as pool,(root/'trials.csv').open('w',newline='') as fp:
        for i,rows in enumerate(pool.map(test,range(49000,49021))):
            if not i:
                writer=csv.DictWriter(fp,fieldnames=rows[0])
                writer.writeheader()
            writer.writerows(rows)
            fp.flush()
            print(i+1,flush=True)
