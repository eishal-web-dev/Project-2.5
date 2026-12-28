from pathlib import Path
import csv
import statistics as st
with Path(__file__).with_name('results.csv').open() as fp:
    rows=list(csv.DictReader(fp))
assert len(rows)==63
for case in ('no_outage','outage','noise'):
    group=[r for r in rows if r['case']==case]
    assert len(set(r['seed'] for r in group))==21
    sample=group[:-1]
    print(case)
    if case=='noise':
        print('Blank',sum(not r['blind'] for r in sample))
        continue
    assert len(set(r['expected'] for r in sample))==20
    for key in ['blind','known']:
        exact=[r[key]==r['expected'] for r in sample]
        print(key,'exact',sum(exact),'blank',sum(not r[key] for r in sample))
    errors=[abs(float(r['error_ms'])) for r in sample if r['error_ms']]
    if errors:
        print('Timing count, median and maximum absolute ms',len(errors),st.median(errors),max(errors))
    loss=[float(r['outage_fraction']) for r in sample]
    print('Loss min mean max',min(loss),st.mean(loss),max(loss))
    print('Greeting',group[-1])
