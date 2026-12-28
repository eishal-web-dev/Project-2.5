from pathlib import Path
import csv
root=Path(__file__).resolve().parent
def read(path):
    with path.open() as fp:
        return list(csv.DictReader(fp))
previous=read(root.parent/'24_fading/trials.csv')
modes=['flat','amplitude','complex','noise']
texts=set()
with (root/'summary.csv').open('w',newline='') as fp:
    w=csv.writer(fp)
    w.writerow(['set','mode','decoder','exact_random','exact_greeting','blank_total','wrong_total'])
    for name,base in [('trials',56000),('fresh',57000)]:
        rows=read(root/(name+'.csv'))
        assert len(rows)==100
        for j,r in enumerate(rows):
            i=j//4
            p=previous[j]
            assert int(r['seed'])==base+i and r['mode']==modes[j%4] and r['map']==p['map']
            if base==56000:
                assert r['expected']==p['expected'] and r['original']==p['decoded']
            if r['mode']=='noise':
                assert not r['expected']
            else:
                assert r['expected']==rows[i*4]['expected']
                if i<20:
                    texts.add(r['expected'])
                else:
                    assert r['expected']=="HI, I'M EISHAL FROM PAKISTAN"
        for mode in modes:
            sub=[r for r in rows if r['mode']==mode]
            for key in ('original','decoded'):
                scores=['blank' if not r[key] else 'exact' if r[key]==r['expected'] else 'wrong' for r in sub]
                w.writerow([name,mode,key,scores[:20].count('exact'),scores[20:].count('exact'),
                            scores.count('blank'),scores.count('wrong')])
assert len(texts)==40
print((root/'summary.csv').read_text())
