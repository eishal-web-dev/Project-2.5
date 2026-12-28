"""Summarize paired results, excluding the separate greeting from group counts."""
import csv
from pathlib import Path
from statistics import mean
root=Path(__file__).resolve().parent
with (root/'trials.csv').open() as f:
    rows=list(csv.DictReader(f))
levels=[0,10,20,25,30,35,40,50,60,70,80]
assert len(rows)==231
assert len(set(r['text'] for r in rows))==21
for seed in range(48000,48021):
    g=[r for r in rows if int(r['seed'])==seed]
    assert [int(r['loss_pct']) for r in g]==levels
    losses=[float(r['energy_loss_pct']) for r in g]
    assert losses==sorted(losses)
    for r in g:
        assert int(r['exact'])==(r['text']==r['blind'])
        assert int(r['known_exact'])==(r['text']==r['known'])
with (root/'summary.csv').open('w',newline='') as fp:
    for i,pct in enumerate(levels):
        s=[r for r in rows if int(r['loss_pct'])==pct]
        greeting=s.pop()
        assert greeting['seed']=='48020'
        row=dict(loss_pct=pct,exact=sum(int(r['exact']) for r in s),
                 known_exact=sum(int(r['known_exact']) for r in s),
                 no_carrier=sum(r['acquired']=='0' for r in s),
                 start_off_over_30ms=sum(abs(float(r['start_error_ms']))>30 for r in s if r['start_error_ms']),
                 rescued_by_timing=sum(r['known_exact']=='1' and r['exact']=='0' for r in s),
                 wrong_text=sum(bool(r['blind']) and r['blind']!=r['text'] for r in s),
                 mean_energy_loss_pct=round(mean(float(r['energy_loss_pct']) for r in s),2),
                 greeting_exact=int(greeting['exact']))
        if not i:
            writer=csv.DictWriter(fp,fieldnames=row)
            writer.writeheader()
        writer.writerow(row)
