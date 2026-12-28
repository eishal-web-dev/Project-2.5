# Experiment 23 — Single blackout limits

The unchanged Experiment 22 edge-weighted receiver recovered the greeting through 37.056 seconds of missing signal in a 46.32 second simulated frame. A 39.372 second gap produced a blank greeting. No messages were transmitted over radio.

| Time lost | Gap (s) | Exact random texts | Separate greeting |
|---|---:|---:|---|
| 75% | 34.740 | 20/20 | Exact |
| 80% | 37.056 | 16/20 | Exact |
| 85% | 39.372 | 1/20 | Blank |
| 90% | 41.688 | 0/20 | Blank |

The receiver returned blank on all 21 noise-only controls. Every unsuccessful trial produced a blank. Signal acquisition triggered in all signal-present trials, even at 90% loss. This does not imply correct timing or text.

## Method

Seeds 55000 through 55019 each generate four groups of four random letters. Seed 55020 carries the greeting. The signal passes through the simulated Experiment 16 channel with Experiment 22 encoding. The receiver gets samples only, without an added bandwidth filter. Each seed uses a single random relative position within the valid range of gap starts. Increasing loss expands the gap around the previous one. Noise continues throughout. Conditions share messages, arrival times and noise, so they are paired. Trial positions are relative to frame start in 48 kHz samples.

This design concentrates power near the edges. The percentage measures erased time, not energy. These small-sample results apply to single gaps contained in the frame. They do not establish a universal threshold or real lunar link performance. Experiment 22 measured higher peak power and wider bandwidth and found no successful 75% decodes with its added 40 Hz filter.

## Reproduce

From this directory with sibling experiments intact, NumPy 2.3.5 and SciPy 1.17.0, run

    OPENBLAS_NUM_THREADS=1 python sweep.py
    python report.py

The first command writes trials.csv. The second audits the 105 rows, checks that gaps are nested and regenerates summary.csv.
