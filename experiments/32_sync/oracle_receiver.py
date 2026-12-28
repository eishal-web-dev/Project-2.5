"""Blind synchronization and reliability-ranked RS decoding."""
from transmitter import e, M, N, transmit
from softcode import decode, list_decode
import numpy as np
from scipy.ndimage import gaussian_filter1d

def receive(rx, tracking=4, smoothing=2, gap_start=None):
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

    # Estimate local phase rotation
    rotation = pilot[:,1:] * pilot[:,:-1].conj()

    smooth = (
        gaussian_filter1d(rotation.real, tracking, axis=1)
        + 1j*gaussian_filter1d(rotation.imag, tracking, axis=1)
    )

    omega = np.angle(smooth)
    omega = np.pad(omega, ((0,0),(1,0)), mode="edge")

    phase = np.cumsum(omega, axis=1)
    derotated = pilot * np.exp(-1j*phase)

    adaptive_ref = (
        gaussian_filter1d(derotated.real, smoothing, axis=1)
        + 1j*gaussian_filter1d(derotated.imag, smoothing, axis=1)
    ) * np.exp(1j*phase)

    adaptive = (
        difference * adaptive_ref.conj()
    ).real

    candidates = [
        (adaptive*weight).ravel(),
        (adaptive*reliability**2).ravel(),
        (coherent*weight).ravel(),
        (coherent*reliability**2).ravel(),
        (soft*weight).ravel(),
        metrics,
        (confidence*weight).ravel(),
        (soft*reliability**2).ravel(),
        confidence.ravel(),
        soft.ravel()
    ]

    for scale in (0.5, 1, 2, 8):
        smooth = (
            gaussian_filter1d(rotation.real, scale, axis=1)
            + 1j*gaussian_filter1d(rotation.imag, scale, axis=1)
        )

        omega = np.pad(
            np.angle(smooth),
            ((0,0),(1,0)),
            mode="edge"
        )

        phase = np.cumsum(omega, axis=1)
        corrected = pilot*np.exp(-1j*phase)

        ref = (
            gaussian_filter1d(corrected.real, 2, axis=1)
            + 1j*gaussian_filter1d(corrected.imag, 2, axis=1)
        )*np.exp(1j*phase)

        tracked = (difference*ref.conj()).real

        candidates.extend([
            (tracked*weight).ravel(),
            (tracked*reliability**2).ravel()
        ])

    for scale in (0.5, 1, 2, 8):
        smooth = (
            gaussian_filter1d(rotation.real, scale, axis=1)
            + 1j*gaussian_filter1d(rotation.imag, scale, axis=1)
        )

        omega = np.pad(
            np.angle(smooth),
            ((0,0),(1,0)),
            mode="edge"
        )

        phase = np.cumsum(omega, axis=1)
        corrected = pilot*np.exp(-1j*phase)

        ref = (
            gaussian_filter1d(corrected.real, 2, axis=1)
            + 1j*gaussian_filter1d(corrected.imag, 2, axis=1)
        )*np.exp(1j*phase)

        tracked = (difference*ref.conj()).real

        candidates.extend([
            (tracked*weight).ravel(),
            (tracked*reliability**2).ravel()
        ])

    # Estimate phase change within each signal half
    frame = z[start:start+772*e.K].reshape(1544,2,6)

    payload = np.stack([
        frame[48:696],
        frame[-696:-48]
    ])

    adjacent = (
        payload[:,:,:,1:]
        * payload[:,:,:,:-1].conj()
    ).sum(axis=(2,3))

    local_rotation = (
        gaussian_filter1d(adjacent.real, 8, axis=1)
        + 1j*gaussian_filter1d(adjacent.imag, 8, axis=1)
    )

    omega_local = np.angle(local_rotation)

    corrected = (
        payload * np.exp(
            -1j*omega_local[:,:,None,None]
            * np.arange(12).reshape(2,6)
        )
    ).sum(axis=-1)

    corrected_diff = corrected[:,:,1]-corrected[:,:,0]
    corrected_pilot = corrected[:,:,1]+corrected[:,:,0]

    corrected_ref = (
        gaussian_filter1d(corrected_pilot.real,1,axis=1)
        + 1j*gaussian_filter1d(corrected_pilot.imag,1,axis=1)
    )

    corrected_soft = (
        corrected_diff*corrected_ref.conj()
    ).real

    candidates.insert(0,(corrected_soft*weight).ravel())
    candidates.insert(1,(corrected_soft*reliability**2).ravel())

    # Normalize and combine soft evidence
    normalized = np.stack([
        c / (np.sqrt(np.mean(c**2)) + 1e-15)
        for c in candidates
    ])

    fused_mean = np.mean(normalized, axis=0)
    fused_median = np.median(normalized, axis=0)

    agreement = np.abs(
        np.mean(np.sign(normalized), axis=0)
    )

    fused_agreement = fused_mean * agreement

    candidates.extend([
        fused_mean,
        fused_median,
        fused_agreement
    ])

    if gap_start is not None:
        times = np.r_[
            1.44 + (np.arange(648)+0.5)*0.03,
            25.44 + (np.arange(648)+0.5)*0.03
        ]

        missing = (
            (times >= gap_start)
            & (times < gap_start+37.056)
        )

        candidates = [
            np.where(missing,0.0,c)
            for c in candidates
        ]

    for candidate in candidates:
        result = decode(candidate)
        if result:
            return result,start

    from collections import Counter

    votes = Counter()
    seen = set()

    for candidate in candidates:
        key = np.asarray(candidate).tobytes()

        if key in seen:
            continue

        seen.add(key)

        result = list_decode(candidate, k=8)

        if result:
            votes[result] += 1

    if len(votes) == 1:
        message, count = votes.most_common(1)[0]

        if count >= 2:
            return message,start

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
