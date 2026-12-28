from model import root,names
import csv
with (root/'trials.csv').open() as fp:
    data=list(csv.DictReader(fp))
assert len(data)==100
modes=['flat','amplitude','complex','noise']
for i in range(25):
    rows=[r for r in data if int(r['seed'])==56000+i]
    assert [r['mode'] for r in rows]==modes
    assert all(r['map']==names[i%5] for r in rows)
    assert len({r['expected'] for r in rows[:3]})==1 and not rows[-1]['expected']
assert len({r['expected'] for r in data if r['expected']})==21
with (root/'summary.csv').open('w',newline='') as fp:
    w=csv.writer(fp)
    w.writerow(['mode','group','exact','blank','wrong','acquired','timing_within_5ms'])
    for mode in modes:
        for greeting in (False,True):
            rows=[r for r in data if r['mode']==mode and (int(r['seed'])>=56020)==greeting]
            scores=['blank' if not r['decoded'] else 'exact' if r['decoded']==r['expected'] else 'wrong' for r in rows]
            w.writerow([mode,'greeting' if greeting else 'random',
                *[scores.count(k) for k in ('exact','blank','wrong')],
                sum(int(r['acquired']) for r in rows),
                sum(abs(float(r['timing_ms']))<=5 for r in rows if r['timing_ms']) if mode!='noise' else ''])
print((root/'summary.csv').read_text())
