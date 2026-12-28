"""Power shaping and phase reversal, evaluated independently on fresh seeds."""
from test75 import *
import test75 as first

def edge_tx(text):
    wave=first.transmit(text)
    # Reverse phase in the formerly silent half for additional contrast.
    carrier=2*10**(-23/20)*np.sin(2*np.pi*700*np.arange(N)/e.fs)
    for start in (M*2*e.H,N//2+19*2*e.H):
        sl=slice(start,start+648*e.H//2)
        wave[sl]=(1.35*wave[sl]-.4*carrier[sl])/np.hypot(.95,.4)
    wave[N//4:-N//4]*=.25
    return wave*np.sqrt(2/(1+.25**2))

edge_channel=types.FunctionType(e.channel.__code__,dict(vars(e),transmit=edge_tx))

def edge_receive(rx):
    y=e.acquire(rx)
    if y is None:
        return '',None
    v=e.softbits(y)
    score=np.zeros(len(y)-772*e.K+1)
    for offset,marker in [(0,e.SYNC[0,:M]),(386-M,e.SYNC[1,-M:])]:
        for i,sign in enumerate(2*marker-1):
            j=(offset+i)*2*e.K
            score+=sign*v[j:j+len(score)]
    start=int(score.argmax())
    z=y[start:start+772*e.K].reshape(1544,2,e.K//4).sum(axis=2)
    blocks=np.stack([z[4*M:4*M+648],z[-4*M-648:-4*M]])
    diff=blocks[:,:,1]-blocks[:,:,0]
    # Estimate local signal power from contrast after subtracting noise floor.
    power=gaussian_filter1d(diff**2,4,axis=1)
    w=np.sqrt(np.maximum(power-12/120,0))
    soft=(diff*w).sum(axis=0)
    return link.decode4(soft[np.argsort(old.P)[old.orig]]),start

if __name__=='__main__':
    x=edge_tx(e.GREETING)
    base=old.transmit(e.GREETING)
    print('energy ratio',x@x/(base@base),'peak power ratio',max(abs(x))**2/max(abs(base))**2,flush=True)
    assert np.isclose(x@x,base@base,rtol=1e-10)
    assert edge_receive(np.pad(x,(48000,48000)))[0]==e.GREETING
    trial=types.FunctionType(first.trial.__code__,dict(vars(first),channel=edge_channel,receive=edge_receive))
    with ThreadPoolExecutor(5) as pool,(root/'edge.csv').open('w',newline='') as fp:
        for i,rows in enumerate(pool.map(trial,range(54000,54021))):
            if i==0:
                w=csv.DictWriter(fp,fieldnames=rows[0])
                w.writeheader()
            for r in rows:
                if r['method']=='double':
                    r['method']='edge'
            w.writerows(rows)
            fp.flush()
            print(i+1,[(r['method'],r['width']) for r in rows if r['loss']==75 and r['result']],flush=True)
