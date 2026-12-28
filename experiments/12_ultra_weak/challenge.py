"""Fresh paired 3 dB challenge. Run after benchmark.py."""
from benchmark import ROOT, encode, fs, baseline, coherent
from concurrent.futures import ThreadPoolExecutor
from scipy.signal import hilbert
import numpy as np
import csv

def test(i):
    rng = np.random.default_rng(34000+i)
    text = ' '.join(''.join(rng.choice(list('ABCDEFGHIJKLMNOPQRSTUVWXYZ'),4)) for _ in range(4))
    x = hilbert(encode(text))
    d, lag = rng.uniform(-15,15),rng.uniform(2.4,2.7)
    s = (x*np.exp(2j*np.pi*d*np.arange(x.size)/fs)).real
    signal = np.pad(s,(round(fs*lag),fs))
    noise = rng.normal(0,10*np.sqrt(np.mean(s*s)),len(signal))
    row = dict(trial=i,text=text,doppler=d,delay=lag)
    for db in [20,23]:
        rx = noise+signal*10**((20-db)/20)
        for method in [baseline,coherent]:
            row[method.__name__+'_'+str(db)] = method(rx)
    return row

if __name__ == '__main__':
    with ThreadPoolExecutor(3) as pool:
        rows = list(pool.map(test,range(30)))
    with (ROOT/'challenge.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    for key in list(rows[0])[4:]:
        print(key,sum(r[key]==r['text'] for r in rows),'/30')
