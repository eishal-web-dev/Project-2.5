# Experiment 27 — Weighting repeated symbols during blackouts

At 60% missing time, local weighting recovered nine of 20 fresh random messages, up from five using equal weights. At 75% and 80%, both receivers returned blank on every trial.

| Single gap | Earlier random, equal → weighted | Fresh random, equal → weighted | Fresh greeting, equal → weighted |
|---|---:|---:|---:|
| None | 20 → 20 | 20 → 20 | 5 → 5 |
| 25% | 14 → 16 | 16 → 16 | 2 → 3 |
| 50% | 9 → 13 | 8 → 12 | 0 → 3 |
| 60% | 2 → 9 | 5 → 9 | 0 → 1 |
| 75% | 0 → 0 | 0 → 0 | 0 → 0 |
| 80% | 0 → 0 | 0 → 0 | 0 → 0 |

Weighting lost one previously correct decode at 50% loss in the earlier set and gained seven there across random and greeting cases. Neither method produced incorrect nonempty text. All 50 paired noise controls returned blank.

## Method

The two receivers share Experiment 25 timing, symbol energy differences and decoding. The new rule estimates the noise floor from the first 0.4 seconds of each recording. The simulated frame starts at least 0.5 seconds in, so this assumes a quiet lead-in. For each payload copy independently, smooth the sum of the two half-symbol energies with a Gaussian of standard deviation five symbols. Subtract the expected noise contribution and floor at zero. The weight is excess energy divided by excess plus noise. Apply it before summing the two copies. The receiver gets no outage locations or channel coefficients.

Experiment 26 seeds 58000–58024 are paired with their archived baseline results. Fresh seeds 59000–59024 change the texts, noise, phase, drift and gap placement. The final five seeds per set carry the greeting once per map. Gaps grow around the same relative position for each seed. Loss means missing time in a 46.32 s frame. Conditions share inputs, and both sets use the same five CAMRAS-derived power maps with simulated phases. This is a simulation without a live lunar transmission. A short quiet lead-in and the lack of extra bandwidth filtering limit generalization.

## Reproduce

Use the sibling experiment directories. Generate Experiment 24 weights with its model.py first. With NumPy 2.3.5 and SciPy 1.17.0, run from here

    OPENBLAS_NUM_THREADS=1 python sweep.py
    OPENBLAS_NUM_THREADS=1 python sweep.py --fresh
    python report.py

The report checks 350 paired inputs including the original 175 baseline texts, timing estimates and gap positions against Experiment 26. It checks 40 unique random texts and outputs summary.csv. The adaptive column is equal weighting. The weighted column uses local estimates. Timing errors are milliseconds. Gap starts and lengths are in 48 kHz samples.
