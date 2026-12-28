from fresh import fresh_trial
import sys
import csv,types
from concurrent.futures import ThreadPoolExecutor
from adaptive import receive,replay,root

def run(i):
    pairs=[]
    def compare(x):
        original,t0=replay.edge_receive(x)
        result,t1=receive(x)
        pairs.append((original,t0,t1))
        return result,t1
    # Reuse Experiment 24's exact simulator. Only the receiver callback changes.
    trial=types.FunctionType(replay.trial.__code__,dict(vars(replay),edge_receive=compare))
    rows=fresh_trial(i,compare) if '--fresh' in sys.argv else trial(i)
    for row,(original,t0,t1) in zip(rows,pairs,strict=True):
        row['original']=original
        row['original_ms']='' if t0 is None or row['mode']=='noise' else round(row['timing_ms']+(t0-t1)*2.5,6)
    return rows

if __name__=='__main__':
    with ThreadPoolExecutor(4) as pool,(root/('fresh.csv' if '--fresh' in sys.argv else 'trials.csv')).open('w',newline='') as fp:
        for i,rows in enumerate(pool.map(run,range(25))):
            if i==0:
                w=csv.DictWriter(fp,fieldnames=rows[0])
                w.writeheader()
            w.writerows(rows)
            fp.flush()
            print(i,[(r['mode'],round(r['timing_ms'],2)) for r in rows[:3] if not r['decoded']],flush=True)
