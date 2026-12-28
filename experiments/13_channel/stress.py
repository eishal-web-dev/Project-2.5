"""Paired synthetic channel stress tests of the frozen Experiment 12 decoder."""
import sys, csv, argparse
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy.signal import hilbert
root = Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'12_ultra_weak'))
from benchmark import encode, coherent, fs

def simulate(seed):
    rng = np.random.default_rng(seed)
    text = ' '.join(''.join(rng.choice(list('ABCDEFGHIJKLMNOPQRSTUVWXYZ'),4)) for _ in range(4))
    x = hilbert(encode(text))
    t = np.arange(len(x))/fs
    lag = rng.uniform(2.4,2.7)
    freq = rng.uniform(-15,15)
    slope = rng.uniform(-.165,-.092)
    theta, phi, psi = rng.uniform(0,2*np.pi,3)
    fade = 1+.6*np.cos(2*np.pi*.25*t+theta)
    echo = x.copy()
    for ms,amp,df,phase in [(3,.30,1.2,phi),(9,.18,-3.1,psi)]:
        k = round(ms*.001*fs)
        echo[k:] += amp*x[:-k]*np.exp(1j*(phase+2*np.pi*df*t[k:]))
    pad = (round(lag*fs),fs)
    noise = rng.standard_normal(len(x)+sum(pad))
    for case in ['steady','drift','fade','scatter','combined','noise']:
        signal = echo if case in ('scatter','combined') else x
        rate = slope if case in ('drift','combined') else 0.
        z = (signal*np.exp(2j*np.pi*(freq*t+.5*rate*t*t))).real
        if case in ('fade','combined'):
            z *= fade
        z *= 10**(-23/20)/np.sqrt(np.mean(z*z))
        rx = noise.copy() if case=='noise' else noise+np.pad(z,pad)
        yield dict(seed=seed,case=case,text='' if case=='noise' else text,
                   drift='' if case=='noise' else rate),rx

def trial(seed):
    rows = []
    for r,rx in simulate(seed):
        r['frozen'] = coherent(rx)
        if args.track or args.timing:
            from tracker import track
            r['tracking'],r['estimated_rate'] = track(rx, args.timing)
        rows.append(r)
    return rows

if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--track',action='store_true')
    parser.add_argument('--timing',action='store_true')
    args = parser.parse_args()
    first = 43200 if args.timing else 43100 if args.track else 43000
    dest = 'timing.csv' if args.timing else 'paired.csv' if args.track else 'frozen.csv'
    with ThreadPoolExecutor(4) as pool, (root/dest).open('w',newline='') as fp:
        for i,rows in enumerate(pool.map(trial,range(first,first+20))):
            if i==0:
                writer=csv.DictWriter(fp,fieldnames=rows[0])
                writer.writeheader()
            writer.writerows(rows)
            fp.flush()
            print(i+1, [sum(r[key]==r['text'] for r in rows) for key in (['frozen','tracking'] if args.track or args.timing else ['frozen'])],flush=True)
