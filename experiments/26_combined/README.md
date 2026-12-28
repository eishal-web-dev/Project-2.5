# Experiment 26 — Overlapping echoes and one continuous blackout

The adaptive decoder recovered every message without a blackout. At 60% missing time it recovered two random texts and one greeting. Even at 75% loss it estimated all 25 start times within 5 ms, yet returned no text. Close timing alone did not ensure recovery.

| Gap fraction | Missing seconds | Adaptive exact random | Adaptive exact greeting |
|---|---:|---:|---:|
| 0% | 0 | 20/20 | 5/5 |
| 25% | 11.58 | 14/20 | 1/5 |
| 50% | 23.16 | 9/20 | 1/5 |
| 60% | 27.792 | 2/20 | 1/5 |
| 75% | 34.74 | 0/20 | 0/5 |
| 80% | 37.056 | 0/20 | 0/5 |

The Experiment 22 receiver returned blank on every trial. Neither receiver returned an incorrect nonempty message. Both returned blank on all 25 noise controls. The same greeting trial (seed 58023) succeeded at 25%, 50% and 60%.

## Method and limitations

Both frozen receivers process identical samples. The Experiment 22 waveform passes through the Experiment 24 simulated complex channel with power weights estimated from five archived CAMRAS radar plots. Phases, drift, offsets and noise are simulated. This test includes no live radio transmission or added narrowband filter.

Seeds 58000–58019 generate 20 random texts, four per map. Seeds 58020–58024 carry the same greeting once per map. A uniform draw per seed sets the relative start within the allowed gap range. Longer blackouts contain shorter ones. The gap removes all paths together after propagation while leaving noise unchanged. Rows share channel draws within a seed. Loss measures time in a 46.32 s frame. The transmitter concentrates energy at the edges, so the energy lost varies with position.

The adaptive receiver sums the two copies' symbol scores even when one contains only noise. A follow-up could test whether estimating local reliability before combining helps. The present experiment cannot isolate that mechanism.

## Reproduce

Use NumPy 2.3.5 and SciPy 1.17.0 with sibling experiments intact. First generate the weights with Experiment 24 model.py as described in its README. From this directory run

    OPENBLAS_NUM_THREADS=1 python sweep.py
    python report.py

The sweep writes trials.csv. Gap positions and lengths are 48 kHz sample counts from frame start. The report checks 175 paired inputs, map assignments, nested gaps and expected messages before writing summary.csv. Timing within 5 ms is a descriptive diagnostic.
