"""Choose the least-cost legal sequence of Morse letters and gaps."""
import numpy as np
from benchmark import alphabet

def parse(v):
    codes = {letter:'0'.join('111' if c=='-' else '1' for c in code)
             for code,letter in alphabet.items()}
    # A mark has cost threshold minus measured amplitude. Silence costs zero.
    from scipy.ndimage import maximum_filter1d, gaussian_filter1d
    hi=np.percentile(v,85)
    local=gaussian_filter1d(maximum_filter1d(v,5),1)
    threshold=np.clip(.44*local,.32*hi,.55*hi)
    by_letter={}
    for letter,code in codes.items():
        length=len(code)
        by_letter[letter]=np.correlate(threshold-v,np.array(list(code),float),'valid')
    # Prefix silence is free. Internal spaces must be 3 or 7 time units.
    best=[(float('inf'),'')]*(len(v)+1)
    for start in range(len(v)):
        prev,word=min([(0.,'')]+[(best[start-gap][0],best[start-gap][1]+space)
                              for gap,space in [(3,''),(7,' ')] if start>=gap])
        for letter,code in codes.items():
            end=start+len(code)
            if end<=len(v):
                candidate=prev+by_letter[letter][start]
                if candidate<best[end][0]:
                    best[end]=(candidate,word+letter)
    return min(best+[(0.,'')])[1]
