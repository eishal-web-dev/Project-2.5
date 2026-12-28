"""Check energy, duration, payload decoding and the front/back sync markers."""
from test_link import e,faster,decode4,np
for msg in (e.GREETING,'TEST ONE','BACK TO EARTH'):
    old=e.transmit(msg)
    new=faster(msg)
    assert len(old)==len(new)==2223360
    assert np.isclose(new@new,old@old,rtol=1e-10)
    marker=31*2*e.H
    assert np.array_equal(old[:marker],new[:marker])
    assert np.array_equal(old[-marker:],new[-marker:])
    halves=abs(new[marker:-marker]).reshape(-1,2,e.H//2).sum(axis=2)
    assert decode4(halves[:,1]-halves[:,0])==msg
print('Energy, duration, markers and noiseless decoding verified')
