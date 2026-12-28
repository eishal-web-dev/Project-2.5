"""Extract coarse, relative path weights from the archived Experiment 09 plots."""
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent
names=['18_15_53','18_59_33','19_39_49','20_26_57','21_37_58']
def extract(name):
    from PIL import Image
    from scipy.spatial import cKDTree
    from matplotlib import colormaps
    a=np.asarray(Image.open(root.parent/'09_benchmark/results'/(name+'.png')).convert('RGB'))
    assert a.shape==(1260,1800,3)
    # 40 ms plot height, surface line 5 ms from bottom, 49 Doppler columns.
    y=np.arange(66,1154)
    ms=(1154.5-y)*40/1090-5
    rgb=a[y,153:1448]
    dist,idx=cKDTree(colormaps['viridis'](np.arange(256))[:,:3]*255).query(rgb)
    power=np.where(dist<5,10**(idx*4/255)-1,np.nan)
    w=np.empty((12,49))
    for j in range(49):
        x=round((j+.5)*1295/49)
        p=np.nanmedian(power[:,x-9:x+10],axis=1)
        for k in range(12):
            w[k,j]=np.nansum(p[(ms>=k)&(ms<min(k+1,11.590685))])
    assert np.all(np.isfinite(w)) and w.sum()>0
    return w/w.sum()
if __name__=='__main__':
    import warnings
    warnings.filterwarnings('ignore',message='All-NaN slice encountered')
    for name in names:
        w=extract(name)
        np.savetxt(root/(name+'.csv'),w,delimiter=',',fmt='%.10g')
        print(name,w[0].sum(),w.sum(0).argmax()/2-12)
