import numpy as np
import json
from pathlib import Path

root = Path(__file__).resolve().parent

q = 2707
N = 3000000
chip_rate = 50000
T = 60

observed_delay = 2.478168 - 2.456032
observed_doppler = 11.0 - (-0.5)

print("Observed delay shift:", observed_delay*1000, "ms")
print("Observed Doppler shift:", observed_doppler, "Hz")

candidates = []

for k in range(-2000,2001):

    delay = k/chip_rate

    bins = (q*k + N//2)%N - N//2

    for sign in [-1,1]:

        doppler = sign*bins/T

        if abs(doppler) <= 30:

            candidates.append({
                "chip_shift": k,
                "delay_ms": delay*1000,
                "doppler_hz": doppler,
                "delay_difference_ms":
                    abs(delay-observed_delay)*1000,
                "doppler_difference_hz":
                    abs(doppler-observed_doppler)
            })

candidates.sort(
    key=lambda a: a["delay_difference_ms"]
)

print("\nNEAREST MATHEMATICAL CANDIDATES")

for a in candidates[:10]:
    print(a)

(root/"zc_ambiguity_results.json").write_text(
    json.dumps(candidates,indent=2)
)

print("\nSaved zc_ambiguity_results.json")
