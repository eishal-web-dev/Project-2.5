import numpy as np
import json
from pathlib import Path
from scipy.signal import resample_poly
from hybrid_receiver import hybrid
from transmitter import e

root = Path("../04_multi_echo/data")

raw = np.memmap(
    root/"wsrt0.sigmf-data",
    dtype="<i2",
    mode="r"
).reshape(-1,2)

fs = 250000
assert e.fs == 48000

results = []

for start in (4,64,124,184):

    block = raw[start*fs:(start+58)*fs]

    x = block[:,0].astype(np.float64)
    x -= x.mean()

    audio = resample_poly(x,24,125)

    assert len(audio)==58*e.fs
    assert np.isfinite(audio).all()
    assert audio.std()>0

    audio /= audio.std()

    traditional,ai,fusion,final,est = hybrid(audio)

    result = dict(
        start_seconds=start,
        duration=58,
        traditional=traditional,
        neural=ai,
        fusion=fusion,
        final=final,
        false_acceptance=int(bool(final))
    )

    results.append(result)

    print("\nREAL RECORDING SEGMENT:",start)
    print("Traditional:",repr(traditional))
    print("AI:",repr(ai))
    print("Fusion:",repr(fusion))
    print("Final:",repr(final))

    np.save(f"wsrt_background_{start}.npy",
            audio.astype(np.float32))

Path("real_background_results.json").write_text(
    json.dumps(results,indent=2)
)

print("\nREAL TELESCOPE CONTROL RESULTS")
print("Segments tested:",len(results))
print("Total seconds:",len(results)*58)
print("False acceptances:",
      sum(r["false_acceptance"] for r in results))
