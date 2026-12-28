from pathlib import Path
import csv
root=Path(__file__).resolve().parent
with (root/'trials.csv').open() as fp:
    trials=list(csv.DictReader(fp))
assert len(trials)==210
assert len({r['text'] for r in trials if r['text']})==21
with (root/'summary.csv').open('w',newline='') as fp:
    writer=csv.writer(fp)
    writer.writerow(['loss_pct','rate','scoring','exact_of_20','wrong_nonempty','greeting_exact'])
    for loss in (0,40,50,60,100):
        for rate in ('1/2','1/4'):
            group=[r for r in trials if int(r['loss'])==loss and r['rate']==rate]
            assert [int(r['seed']) for r in group]==list(range(49000,49021))
            greeting=group.pop()
            for key in ('raw','weighted'):
                exact=sum(r[key]==r['text'] for r in group)
                wrong=sum(bool(r[key]) and r[key]!=r['text'] for r in group)
                writer.writerow([loss,rate,key,exact,wrong,int(greeting[key]==greeting['text'])])
