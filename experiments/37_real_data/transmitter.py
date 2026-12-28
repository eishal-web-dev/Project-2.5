"""Reed-Solomon lunar waveform transmitter."""
import sys
from pathlib import Path
import numpy as np

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parent / "22_recovery"))

from edge import e, M, N, edge_tx
from softcode import encode

def transmit(text, middle_power=0.25):
    bits = encode(text)

    def gate(a, n):
        return np.repeat(
            np.column_stack([1-a, a]).ravel(), n
        )

    marks = np.r_[
        gate(e.SYNC[0,:M], e.H),
        gate(bits[:648], e.H//4),
        gate(np.r_[e.SYNC[0,M:], e.SYNC[1,:-M]], e.H),
        gate(bits[648:], e.H//4),
        gate(e.SYNC[1,-M:], e.H)
    ]

    carrier = 2*10**(-23/20)*np.sin(
        2*np.pi*700*np.arange(N)/e.fs
    )

    wave = marks * carrier

    for start in (M*2*e.H, N//2+19*2*e.H):
        sl = slice(start, start+648*e.H//2)
        wave[sl] = (
            1.35*wave[sl]-.4*carrier[sl]
        )/np.hypot(.95,.4)

    wave[N//4:-N//4] *= middle_power

    reference = edge_tx(text)
    wave *= np.sqrt(
        (reference @ reference)/(wave @ wave)
    )

    assert len(wave) == N
    return wave

if __name__ == "__main__":
    x = transmit(e.GREETING)
    ref = edge_tx(e.GREETING)

    print("Samples:", len(x))
    print("Duration:", len(x)/e.fs, "seconds")
    print("Energy ratio:", (x@x)/(ref@ref))
    print("Peak power ratio:",
          max(abs(x))**2/max(abs(ref))**2)

    assert np.isclose(x@x, ref@ref)
    print("Transmitter validation PASSED")
