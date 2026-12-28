"""Validate pairs and measure waveform tradeoffs for the greeting."""
from edge import root,old,first,edge_tx,np,e,csv,N

def outcome(r):
    if not r['result']:
        return 'blank'
    return 'exact' if r['result']==r['expected'] else 'wrong'

def report(path,seed,method):
    with (root/path).open() as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==168
    assert len({r['expected'] for r in rows if r['expected']})==21
    for loss,width in [(0,0),(75,0),(75,40),(100,0)]:
        pairs=[r for r in rows if int(r['loss'])==loss and int(r['width'])==width]
        for i in range(seed,seed+21):
            group=[r for r in pairs if int(r['seed'])==i]
            assert [r['method'] for r in group]==['old',method]
            pos=int(np.random.default_rng(i+200000).random()*(N-round(N*loss/100)+1)) if loss else 0
            assert all(int(r['pos'])==pos for r in group)
            assert group[0]['expected']==group[1]['expected']
            assert bool(group[0]['expected'])==(loss!=100)
            if i==seed+20 and loss<100:
                assert group[0]['expected']==e.GREETING
        for label in ('old',method):
            sub=sorted((r for r in pairs if r['method']==label),key=lambda r:int(r['seed']))
            scores=list(map(outcome,sub[:-1]))
            yield [seed,label,loss,width,*[scores.count(k) for k in ('exact','wrong','blank')],outcome(sub[-1])]

if __name__=='__main__':
    base=old.transmit(e.GREETING)
    for tx in (old.transmit,first.transmit,edge_tx):
        x=tx(e.GREETING)
        assert len(x)==N and np.isclose(x@x,base@base,rtol=1e-10)
        f=np.fft.rfftfreq(N,1/e.fs)
        p=abs(np.fft.rfft(x))**2
        order=np.argsort(abs(f-700))
        k=np.searchsorted(np.cumsum(p[order]),.95*p.sum())
        print(tx.__name__,'peak power ratio',np.max(x*x)/np.max(base*base),
              '95% centered width Hz',2*abs(f[order[k]]-700))
    data=list(report('trials.csv',53000,'double'))+list(report('edge.csv',54000,'edge'))
    with (root/'summary.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['first_seed','method','loss_pct','filter_hz','exact_20','wrong_20','blank_20','greeting_or_noise'])
        w.writerows(data)
    print((root/'summary.csv').read_text())
