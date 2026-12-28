"""Change the payload order alone, keeping the original markers and receiver."""
import csv,types
from concurrent.futures import ThreadPoolExecutor
from run import root,link,e,np,N,P,orig

def reordered(text):
    old=link.faster(text).reshape(772,-1)
    old[62:-62]=old[62:-62][np.argsort(orig)[P]]
    return old.ravel()

def undo(soft):
    return link.decode4(soft[np.argsort(P)[orig]])

model=types.FunctionType(e.channel.__code__,dict(vars(e),transmit=reordered))
decoder=types.FunctionType(link.decode.__code__,dict(vars(link),decode4=undo))

def check(row):
    seed=int(row['seed'])
    for case,rx,start,_ in model(row['expected'],seed):
        if case=='no_outage':
            x=rx
        if case=='noise':
            a=start+int(row['pos'])
            stop=a+round(.6*N)
            x[a:stop]=rx[a:stop]
    _,result,est=decoder(x,True)
    return dict(row,method='order_only',result=result,
                timing_ms='' if est is None else (est*120-start)/48)

if __name__=='__main__':
    with (root/'trials.csv').open() as f:
        rows=[r for r in csv.DictReader(f) if r['method']=='old' and r['loss']=='60' and r['width']=='0']
    assert len(rows)==21
    with ThreadPoolExecutor(4) as pool,(root/'order_only.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0])
        w.writeheader()
        w.writerows(pool.map(check,rows))
