from pathlib import Path
import csv
root=Path(__file__).resolve().parent
rows=[]
for name in ('trials','order_only'):
    with (root/(name+'.csv')).open() as f:
        rows.extend(csv.DictReader(f))
assert len(rows)==231
assert len({r['expected'] for r in rows if r['expected']})==21
with (root/'summary.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['loss_pct','filter_hz','method','exact_of_20','wrong_of_20','blank_of_20','greeting_or_noise'])
    for loss,width in [(0,0),(50,0),(60,0),(60,40),(100,0)]:
        matches=[r for r in rows if int(r['loss'])==loss and int(r['width'])==width]
        for seed in range(51000,51021):
            assert len({(r['expected'],r['pos']) for r in matches if int(r['seed'])==seed})==1
        for method in (['old','order_only','new'] if (loss,width)==(60,0) else ['old','new']):
            group=[r for r in matches if r['method']==method]
            assert [int(r['seed']) for r in group]==list(range(51000,51021))
            assert all(bool(r['expected'])==(loss<100) for r in group)
            scores=['blank' if not r['result'] else 'exact' if r['result']==r['expected'] else 'wrong' for r in group]
            greeting=scores.pop()
            w.writerow([loss,width,method,*[scores.count(key) for key in ('exact','wrong','blank')],greeting])
print((root/'summary.csv').read_text())
