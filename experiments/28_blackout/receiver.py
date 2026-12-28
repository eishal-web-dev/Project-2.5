"""Blind synchronization and reliability-ranked RS decoding."""
from transmitter import e, M, N, transmit
from softcode import decode
import numpy as np
from scipy.ndimage import gaussian_filter1d

def receive(rx):
    t = np.arange(len(rx))/e.fs
    z = (rx*np.exp(-2j*np.pi*700*t)).reshape(-1,120).mean(1)

    a = np.r_[0,np.cumsum(z)]
    v = abs(a[6:]-a[:-6])**2
    v = np.r_[v,np.zeros(5)]
    metric = e.softbits(v)

    score = np.zeros(len(z)-772*e.K+1)

    for offset,marker in [
        (0,e.SYNC[0,:M]),
        (386-M,e.SYNC[1,-M:])
    ]:
        for i,sign in enumerate(2*marker-1):
            j = (offset+i)*2*e.K
            score += sign*metric[j:j+len(score)]

    start = int(score.argmax())+3

    def halves(s):
        frame = z[s:s+772*e.K].reshape(1544,2,6)
        return np.stack([
            frame[48:696],
            frame[-696:-48]
        ]).sum(axis=-1)

    def contrast(s):
        b = halves(s)
        return np.mean(abs(abs(b[:,:,1])**2-abs(b[:,:,0])**2))

    start = max(
        range(max(0,start-6),min(len(score),start+7)),
        key=contrast
    )

    b = halves(start)
    soft = abs(b[:,:,1])**2-abs(b[:,:,0])**2

    floor = 12*np.var(rx[:int(.4*e.fs)])/120
    power = np.sum(abs(b)**2,axis=2)
    strength = gaussian_filter1d(power,5,axis=1)
    excess = np.maximum(strength-floor,0)
    weight = excess/(excess+floor+1e-15)

    confidence = soft / (power + floor + 1e-15)
    local = gaussian_filter1d(power, 16, axis=1)
    reliability = np.clip(
        (local-floor)/(local+floor+1e-15), 0, 1
    )
    metrics = (confidence*reliability**2).ravel()
    difference = b[:,:,1] - b[:,:,0]
    pilot = b[:,:,1] + b[:,:,0]

    phase_ref = (
        gaussian_filter1d(pilot.real, 1, axis=1)
        + 1j*gaussian_filter1d(pilot.imag, 1, axis=1)
    )

    coherent = (
        difference * phase_ref.conj()
    ).real

    candidates = [
        (coherent*weight).ravel(),
        (coherent*reliability**2).ravel(),
        (soft*weight).ravel(),
        metrics,
        (confidence*weight).ravel(),
        (soft*reliability**2).ravel(),
        confidence.ravel(),
        soft.ravel()
    ]

    for candidate in candidates:
        result = decode(candidate)
        if result:
            return result,start

    return "",start


if __name__ == "__main__":
    rng = np.random.default_rng(28003)
    x = transmit(e.GREETING)
    rx = np.pad(x,(48000,48000))
    result,start = receive(rx)

    print("Expected:",e.GREETING)
    print("Recovered:",result)
    assert result == e.GREETING

    noise = rng.standard_normal(58*e.fs)
    result,_ = receive(noise)
    assert result == ""
    print("Noise control PASSED")
    print("Receiver validation PASSED")
